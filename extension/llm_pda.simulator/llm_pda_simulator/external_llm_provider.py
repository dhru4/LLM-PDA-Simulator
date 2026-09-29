"""Single-worker external decision coordinator and strict response gate."""
from __future__ import annotations

import copy
from dataclasses import dataclass
import json
import math
from pathlib import Path
import queue
import threading
import time
import uuid
from typing import Any, Mapping

from .external_llm_connector import (
    EnvironmentSecretProvider,
    JsonHttpConnector,
    ProviderConfig,
    decode_json_object,
    parse_provider_config,
)
from .external_llm_contracts import (
    DecisionProposalV1,
    LLMEventRecord,
    ObservationContext,
    RESPONSE_SCHEMA,
    canonical_digest,
)
from .external_llm_sources import (
    DataSourceRegistry,
    build_request,
    default_registry,
    parse_selection,
    selection_digest,
)


_SENTINEL = object()
_RESPONSE_KEYS = frozenset({
    "schema", "request_id", "correlation_id", "epoch", "trial_token",
    "provider_id", "connector_id", "model", "config_digest", "condition_digest",
    "selection_digest", "proposal",
})
_MESSAGE_KEYS = frozenset({"enabled", "text"})
_MODALITY_KEYS = {
    "visual_text": frozenset({"enabled", "duration_s"}),
    "auditory_tone": frozenset({"enabled", "frequency_hz", "duration_ms", "intensity"}),
    "tactile": frozenset({"enabled", "intensity", "duration_ms", "pattern"}),
}
_METADATA_KEYS = frozenset({"response_id", "finish_reason"})


@dataclass(frozen=True)
class ExternalDecisionCompletion:
    provider_id: str
    base_plan: dict[str, Any]
    condition: dict[str, Any]
    scopes: dict[str, bool]
    proposal: DecisionProposalV1
    correlation_id: str
    epoch: int
    trial_token: str
    condition_digest: str
    selection_digest: str
    source_fields: tuple[str, ...]


@dataclass
class _Pending:
    request_id: str
    correlation_id: str
    epoch: int
    trial_token: str
    condition_digest: str
    selection_digest: str
    base_plan: dict[str, Any]
    condition: dict[str, Any]
    scopes: dict[str, bool]
    source_fields: tuple[str, ...]
    submitted_at: float
    deadline: float
    request_size: int
    timed_out: bool = False


@dataclass(frozen=True)
class _Job:
    request_bytes: bytes
    credential_ref: str


@dataclass(frozen=True)
class _WorkerResult:
    connector_result: Any


class _DiagnosticWriter:
    def __init__(self, directory: Path | None, id_factory) -> None:
        self._directory = Path(directory) if directory is not None else None
        self._id_factory = id_factory
        self._stream = None
        self.path = None

    def write(self, record: LLMEventRecord) -> None:
        if self._directory is None:
            return
        if self._stream is None:
            self._directory.mkdir(parents=True, exist_ok=True)
            for _ in range(100):
                token = str(self._id_factory()).replace("/", "_").replace("\\", "_")
                candidate = self._directory / f"external_llm_{token}.ndjson"
                try:
                    self._stream = candidate.open("x", encoding="utf-8")
                    self.path = candidate
                    break
                except FileExistsError:
                    continue
            if self._stream is None:
                raise RuntimeError("Could not reserve a unique external LLM diagnostic file.")
        self._stream.write(json.dumps(record.to_dict(), sort_keys=True, allow_nan=False) + "\n")
        self._stream.flush()

    def close(self) -> None:
        if self._stream is not None:
            self._stream.close()
            self._stream = None


class ExternalLLMProvider:
    """Own one finite-timeout transport worker; all state integration stays on caller thread."""

    def __init__(
        self, raw_config: Mapping[str, Any] | ProviderConfig, *,
        registry: DataSourceRegistry | None = None, connector=None, secret_provider=None,
        monotonic=None, id_factory=None, diagnostic_dir: Path | None = None,
        shutdown_margin_s: float = 0.5,
    ) -> None:
        self.config = raw_config if isinstance(raw_config, ProviderConfig) else parse_provider_config(raw_config)
        self.provider_id = self.config.provider_id
        self.registry = registry or default_registry()
        self._connector = connector or JsonHttpConnector(self.config)
        self._secret_provider = secret_provider or EnvironmentSecretProvider()
        self._monotonic = monotonic or time.monotonic
        self._id_factory = id_factory or (lambda: uuid.uuid4().hex)
        self._diagnostic = _DiagnosticWriter(diagnostic_dir, self._id_factory)
        self._shutdown_margin_s = max(0.05, float(shutdown_margin_s))
        self._jobs = queue.Queue(maxsize=1)
        self._results = queue.Queue(maxsize=1)
        self._events = []
        self._last_request_snapshot = None
        self._last_result_snapshot = None
        self._pending: _Pending | None = None
        self._epoch = 0
        self._trial_token = None
        self._last_submit_at = None
        self._accepting = True
        self._worker = threading.Thread(
            target=self._worker_main, name="LLM-PDA External Transport", daemon=False
        )
        self._worker.start()

    def __repr__(self) -> str:
        return (
            f"ExternalLLMProvider(provider_id={self.provider_id!r}, "
            f"config_digest={self.config.config_digest!r}, accepting={self._accepting!r})"
        )

    @property
    def epoch(self) -> int:
        return self._epoch

    @property
    def trial_token(self) -> str | None:
        return self._trial_token

    @property
    def worker_alive(self) -> bool:
        return self._worker is not None and self._worker.is_alive()

    @property
    def diagnostic_path(self):
        return self._diagnostic.path

    def _event(self, event_type, simulation_time_s, pending=None, **kwargs):
        pending = pending or self._pending
        record = LLMEventRecord(
            event_type=event_type, simulation_time_s=float(simulation_time_s),
            correlation_id=getattr(pending, "correlation_id", None),
            epoch=getattr(pending, "epoch", self._epoch),
            source_fields=getattr(pending, "source_fields", ()),
            condition_digest=getattr(pending, "condition_digest", None),
            selection_digest=getattr(pending, "selection_digest", None),
            config_digest=self.config.config_digest,
            **kwargs,
        )
        self._events.append(record)
        self._update_monitor_from_event(record)
        try:
            self._diagnostic.write(record)
        except (OSError, RuntimeError, ValueError):
            # Operational audit failure must not alter authorization or cleanup.
            pass
        return record

    def _update_monitor_from_event(self, record):
        if (
            record.epoch is not None
            and int(record.epoch) != self._epoch
            and record.event_type != "shutdown"
        ):
            # Late completions remain auditable events, but a lifecycle-invalid
            # trial must never repopulate the researcher view after it is cleared.
            return
        statuses = {
            "submit": "pending",
            "reject": "validation_rejected",
            "throttle": "throttled",
            "receive": "received",
            "timeout": "timeout",
            "error": "error",
            "stale": "stale",
            "cancel": "cancelled",
            "accept": "accepted",
            "plan": "applied",
            "shutdown": "shutdown",
        }
        status = statuses.get(record.event_type)
        if status is None:
            return
        result = {
            "status": status,
            "simulation_time_s": round(float(record.simulation_time_s), 6),
        }
        for name in (
            "correlation_id", "request_bytes", "response_bytes", "latency_ms",
            "error_category", "validation_code",
        ):
            value = getattr(record, name)
            if value is not None:
                result[name] = copy.deepcopy(value)
        self._last_result_snapshot = result

    def clear_monitor_snapshots(self):
        self._last_request_snapshot = None
        self._last_result_snapshot = None

    def monitor_snapshot(self):
        readiness = self.readiness()
        safe_readiness = {"status": str(readiness.get("status", "failed"))}
        if readiness.get("reason") is not None:
            safe_readiness["reason"] = str(readiness["reason"])
        return copy.deepcopy({
            "enabled": bool(self._accepting),
            "readiness": safe_readiness,
            "last_request": self._last_request_snapshot,
            "last_result": self._last_result_snapshot,
        })

    def drain_events(self) -> tuple[LLMEventRecord, ...]:
        result = tuple(self._events)
        self._events.clear()
        return result

    def validate_condition(self, condition: Mapping[str, Any]) -> list[str]:
        try:
            selection = parse_selection(condition.get("extensions") or {})
            self.registry.validate_selection(selection)
        except ValueError as exc:
            return [str(exc)]
        return []

    def readiness(self) -> dict[str, Any]:
        if not self._accepting or not self.worker_alive:
            return {"status": "failed", "reason": "worker_unavailable"}
        try:
            secret = self._secret_provider.resolve(self.config.credential_ref)
            if not isinstance(secret, str) or not secret:
                raise RuntimeError("Credential is unavailable.")
        except Exception:
            return {"status": "failed", "reason": "credential_unavailable"}
        return {
            "status": "ready", "provider_id": self.provider_id,
            "config_digest": self.config.config_digest,
        }

    def activate_trial(self) -> tuple[int, str]:
        if not self._accepting:
            raise RuntimeError("External provider is shut down.")
        self.clear_monitor_snapshots()
        self._epoch += 1
        self._trial_token = "trial-" + str(self._id_factory())
        return self._epoch, self._trial_token

    def invalidate(self, reason="reset", simulation_time_s=0.0) -> None:
        old = self._pending
        self._epoch += 1
        self._trial_token = None
        if old is not None:
            self._event("cancel", simulation_time_s, old, validation_code=str(reason))
        self.clear_monitor_snapshots()

    def begin(self, *, base_plan, live_state, condition, scopes):
        if not isinstance(live_state, ObservationContext):
            raise RuntimeError("External provider requires a frozen ObservationContext.")
        now = float(self._monotonic())
        if not self._accepting or not self.worker_alive:
            self._event("reject", live_state.simulation_time_s, validation_code="provider_closed")
            return False
        if self._pending is not None:
            self._event("throttle", live_state.simulation_time_s, validation_code="one_in_flight")
            return False
        if self._last_submit_at is not None and now - self._last_submit_at < self.config.minimum_interval_s:
            self._event("throttle", live_state.simulation_time_s, validation_code="minimum_interval")
            return False
        if live_state.epoch != self._epoch or live_state.trial_token != self._trial_token:
            self._event("reject", live_state.simulation_time_s, validation_code="trial_ownership")
            return False
        try:
            selection = parse_selection(condition.get("extensions") or {})
            samples = self.registry.collect(live_state, selection)
        except Exception:
            self._event("reject", live_state.simulation_time_s, validation_code="selection_or_source")
            return False
        request_id = str(self._id_factory())
        correlation_id = str(self._id_factory())
        try:
            condition_hash = canonical_digest(condition)
            selection_hash = selection_digest(selection)
        except ValueError:
            self._event("reject", live_state.simulation_time_s, validation_code="condition_or_selection_digest")
            return False
        metadata = {
            "request_id": request_id, "correlation_id": correlation_id,
            "epoch": self._epoch, "trial_token": self._trial_token,
            "sequence": live_state.live_state_sequence,
            "provider_id": self.provider_id, "connector_id": self.config.connector_id,
            "model": self.config.model, "config_digest": self.config.config_digest,
            "condition_digest": condition_hash, "selection_digest": selection_hash,
            "simulation_time_s": live_state.simulation_time_s,
            "live_state_sequence": live_state.live_state_sequence,
            "timeout_s": self.config.timeout_s,
        }
        try:
            request = build_request(
                metadata=metadata, base_plan=base_plan, scopes=scopes, samples=samples
            )
            request_bytes = request.canonical_bytes(self.config.max_request_bytes)
        except ValueError:
            self._event("reject", live_state.simulation_time_s, validation_code="request_invalid")
            return False
        source_fields = tuple(
            f"{item.source_id}.{field}" for item in selection for field in item.fields
        )
        pending = _Pending(
            request_id, correlation_id, self._epoch, self._trial_token, condition_hash,
            selection_hash, copy.deepcopy(base_plan), copy.deepcopy(condition),
            {"delivery": bool(scopes.get("delivery")), "message": bool(scopes.get("message"))},
            source_fields, now, now + self.config.timeout_s, len(request_bytes),
        )
        self._pending = pending
        request_view = request.to_dict()
        metadata_view = request_view.get("metadata") or {}
        self._last_request_snapshot = {
            "schema": request_view.get("schema"),
            "correlation_id": correlation_id,
            "sequence": metadata_view.get("sequence"),
            "simulation_time_s": metadata_view.get("simulation_time_s"),
            "live_state_sequence": metadata_view.get("live_state_sequence"),
            "model": self.config.model,
            "source_fields": list(source_fields),
            "decision_context": copy.deepcopy(request_view.get("decision_context")),
            "observations": copy.deepcopy(request_view.get("observations")),
            "request_bytes": len(request_bytes),
        }
        try:
            self._jobs.put_nowait(_Job(request_bytes, self.config.credential_ref))
        except queue.Full:
            self._pending = None
            self._event("reject", live_state.simulation_time_s, pending, validation_code="worker_queue_full")
            return False
        self._last_submit_at = now
        self._event("submit", live_state.simulation_time_s, pending, request_bytes=len(request_bytes))
        return True

    def _worker_main(self) -> None:
        while True:
            job = self._jobs.get()
            if job is _SENTINEL:
                return
            try:
                credential = self._secret_provider.resolve(job.credential_ref)
                if not isinstance(credential, str) or not credential:
                    raise RuntimeError("Credential unavailable.")
                result = self._connector.request(
                    job.request_bytes, credential=credential,
                    timeout_s=self.config.timeout_s,
                    max_response_bytes=self.config.max_response_bytes,
                )
                secret_echo = False
                if result.ok:
                    decoded = result.response_bytes.decode("utf-8", errors="ignore")
                    secret_echo = credential in decoded
                    if not secret_echo:
                        try:
                            expanded = json.dumps(
                                json.loads(decoded), ensure_ascii=False, sort_keys=True
                            )
                            secret_echo = credential in expanded
                        except (json.JSONDecodeError, TypeError, ValueError):
                            pass
                if secret_echo:
                    from .external_llm_contracts import ConnectorResult
                    result = ConnectorResult(False, error_category="secret_echo")
            except Exception:
                from .external_llm_contracts import ConnectorResult
                result = ConnectorResult(False, error_category="connector_exception")
            self._results.put(_WorkerResult(result))

    def poll(
        self, *, current_condition: Mapping[str, Any], current_epoch: int,
        current_trial_token: str | None, simulation_time_s: float,
    ) -> ExternalDecisionCompletion | None:
        pending = self._pending
        if pending is None:
            return None
        now = float(self._monotonic())
        try:
            worker_result = self._results.get_nowait()
        except queue.Empty:
            if now > pending.deadline and not pending.timed_out:
                pending.timed_out = True
                self._event(
                    "timeout", simulation_time_s, pending,
                    latency_ms=round((now - pending.submitted_at) * 1000.0, 3),
                    validation_code="deadline_exceeded",
                )
            return None

        self._pending = None
        result = worker_result.connector_result
        latency_ms = round((now - pending.submitted_at) * 1000.0, 3)
        response_size = len(result.response_bytes)
        if pending.timed_out or now > pending.deadline:
            self._event("stale", simulation_time_s, pending, response_bytes=response_size,
                        latency_ms=latency_ms, validation_code="deadline_exceeded")
            return None
        try:
            current_hash = canonical_digest(current_condition)
        except ValueError:
            current_hash = "invalid"
        if (
            current_epoch != pending.epoch or current_epoch != self._epoch
            or current_trial_token != pending.trial_token or self._trial_token != pending.trial_token
            or current_hash != pending.condition_digest
        ):
            self._event("stale", simulation_time_s, pending, response_bytes=response_size,
                        latency_ms=latency_ms, validation_code="current_trial_mismatch")
            return None
        if not result.ok:
            self._event("error", simulation_time_s, pending, response_bytes=response_size,
                        latency_ms=latency_ms, error_category=result.error_category)
            return None
        self._event("receive", simulation_time_s, pending, response_bytes=response_size,
                    latency_ms=latency_ms)
        try:
            raw = decode_json_object(result.response_bytes)
            proposal = self._validate_response(raw, pending)
        except ValueError as exc:
            self._event("reject", simulation_time_s, pending, response_bytes=response_size,
                        latency_ms=latency_ms, validation_code=str(exc))
            return None
        self._event("accept", simulation_time_s, pending, response_bytes=response_size,
                    latency_ms=latency_ms)
        if self._last_result_snapshot is not None:
            self._last_result_snapshot["proposal"] = proposal.to_dict()
        return ExternalDecisionCompletion(
            self.provider_id, copy.deepcopy(pending.base_plan), copy.deepcopy(pending.condition),
            dict(pending.scopes), proposal, pending.correlation_id, pending.epoch,
            pending.trial_token, pending.condition_digest, pending.selection_digest,
            pending.source_fields,
        )

    def _validate_response(self, raw, pending) -> DecisionProposalV1:
        if set(raw) != _RESPONSE_KEYS:
            raise ValueError("response_fields")
        expected = {
            "schema": RESPONSE_SCHEMA, "request_id": pending.request_id,
            "correlation_id": pending.correlation_id, "epoch": pending.epoch,
            "trial_token": pending.trial_token, "provider_id": self.provider_id,
            "connector_id": self.config.connector_id, "model": self.config.model,
            "config_digest": self.config.config_digest,
            "condition_digest": pending.condition_digest,
            "selection_digest": pending.selection_digest,
        }
        if any(raw.get(key) != value for key, value in expected.items()):
            raise ValueError("response_correlation")
        proposal = raw.get("proposal")
        if not isinstance(proposal, dict) or not proposal or not set(proposal).issubset(
            {"message", "modalities", "provider_metadata"}
        ):
            raise ValueError("proposal_fields")
        message = proposal.get("message")
        modalities = proposal.get("modalities")
        metadata = proposal.get("provider_metadata")
        if not pending.scopes["message"] and "message" in proposal:
            raise ValueError("unauthorized_message_scope")
        if not pending.scopes["delivery"] and "modalities" in proposal:
            raise ValueError("unauthorized_delivery_scope")
        if pending.scopes["message"] and (
            "message" not in proposal
            or not isinstance(message, dict)
            or not message
        ):
            raise ValueError("missing_message_scope_output")
        if pending.scopes["delivery"] and (
            "modalities" not in proposal
            or not isinstance(modalities, dict)
            or not modalities
        ):
            raise ValueError("missing_delivery_scope_output")
        if "message" in proposal:
            self._validate_message(message)
        if "modalities" in proposal:
            self._validate_modalities(modalities)
        if "provider_metadata" in proposal:
            self._validate_metadata(metadata)
        return DecisionProposalV1.create(
            message=message, modalities=modalities, provider_metadata=metadata
        )

    @staticmethod
    def _validate_message(value):
        if value is None:
            return
        if not isinstance(value, dict) or not value or not set(value).issubset(_MESSAGE_KEYS):
            raise ValueError("message_fields")
        if "enabled" in value and type(value["enabled"]) is not bool:
            raise ValueError("message_enabled_type")
        if "text" in value and (not isinstance(value["text"], str) or len(value["text"]) > 1024):
            raise ValueError("message_text_type")

    @staticmethod
    def _validate_modalities(value):
        if value is None:
            return
        if not isinstance(value, dict) or not value or not set(value).issubset(_MODALITY_KEYS):
            raise ValueError("modality_fields")
        for name, config in value.items():
            if not isinstance(config, dict) or not config or not set(config).issubset(_MODALITY_KEYS[name]):
                raise ValueError("modality_config_fields")
            for key, item in config.items():
                if key == "enabled" and type(item) is not bool:
                    raise ValueError("modality_enabled_type")
                if key in {"duration_s", "frequency_hz", "duration_ms", "intensity"}:
                    if isinstance(item, bool) or not isinstance(item, (int, float)) or not math.isfinite(float(item)):
                        raise ValueError("modality_numeric_type")
                if key == "pattern" and (not isinstance(item, str) or len(item) > 128):
                    raise ValueError("modality_pattern_type")
            if "duration_s" in config and float(config["duration_s"]) < 0:
                raise ValueError("modality_duration")
            if "duration_ms" in config and float(config["duration_ms"]) < 0:
                raise ValueError("modality_duration")
            if "intensity" in config and not (0.0 <= float(config["intensity"]) <= 1.0):
                raise ValueError("modality_intensity")
            if "frequency_hz" in config and not (100.0 <= float(config["frequency_hz"]) <= 5000.0):
                raise ValueError("modality_frequency")

    @staticmethod
    def _validate_metadata(value):
        if value is None:
            return
        if not isinstance(value, dict) or not set(value).issubset(_METADATA_KEYS):
            raise ValueError("provider_metadata_fields")
        if any(not isinstance(item, str) or len(item) > 256 for item in value.values()):
            raise ValueError("provider_metadata_type")

    def mark_plan(self, completion, simulation_time_s):
        self._event("plan", simulation_time_s, completion, validation_code="accepted_plan")

    def shutdown(self, simulation_time_s=0.0) -> None:
        if self._worker is None:
            return
        self._accepting = False
        self.invalidate("shutdown", simulation_time_s)
        self._connector.close()
        try:
            self._jobs.put(_SENTINEL, timeout=self._shutdown_margin_s)
        except queue.Full as exc:
            raise RuntimeError(
                "DESIGN_BLOCKER: external transport queue did not accept bounded shutdown."
            ) from exc
        self._worker.join(self.config.timeout_s + self._shutdown_margin_s)
        if self._worker.is_alive():
            raise RuntimeError(
                "DESIGN_BLOCKER: external transport worker did not join within the approved bound."
            )
        if self._pending is not None:
            self.poll(
                current_condition={}, current_epoch=self._epoch,
                current_trial_token=None, simulation_time_s=simulation_time_s,
            )
            self._pending = None
        self._event("shutdown", simulation_time_s, validation_code="joined")
        self._worker = None
        self._diagnostic.close()
        self.clear_monitor_snapshots()


__all__ = ["ExternalDecisionCompletion", "ExternalLLMProvider"]
