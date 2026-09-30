"""Pure immutable contracts for the external LLM decision boundary.

This module intentionally has no Kit, USD, UI, logger, or network imports.
"""
from __future__ import annotations

import copy
from dataclasses import dataclass, field
import hashlib
import json
import math
from types import MappingProxyType
from typing import Any, Mapping, Protocol, runtime_checkable


REQUEST_SCHEMA = "llm_pda_llm_request_v1"
RESPONSE_SCHEMA = "llm_pda_llm_response_v1"
SELECTION_SCHEMA = "llm_pda_external_context_v1"
EVENT_SCHEMA = "llm_pda_llm_event_v1"

MAX_JSON_DEPTH = 12
MAX_STRING_CHARS = 4096


def _validate_json_value(value: Any, *, path: str = "$", depth: int = 0) -> None:
    if depth > MAX_JSON_DEPTH:
        raise ValueError(f"JSON value exceeds maximum depth at {path}.")
    if value is None or isinstance(value, bool):
        return
    if isinstance(value, int) and not isinstance(value, bool):
        return
    if isinstance(value, float):
        if not math.isfinite(value):
            raise ValueError(f"Non-finite number at {path}.")
        return
    if isinstance(value, str):
        if len(value) > MAX_STRING_CHARS:
            raise ValueError(f"String is too large at {path}.")
        return
    if isinstance(value, (list, tuple)):
        for index, child in enumerate(value):
            _validate_json_value(child, path=f"{path}[{index}]", depth=depth + 1)
        return
    if isinstance(value, Mapping):
        for key, child in value.items():
            if not isinstance(key, str) or not key:
                raise ValueError(f"JSON object key must be a non-empty string at {path}.")
            _validate_json_value(child, path=f"{path}.{key}", depth=depth + 1)
        return
    raise ValueError(f"Unsupported JSON value at {path}: {type(value).__name__}.")


def defensive_json_copy(value: Any) -> Any:
    _validate_json_value(value)
    return copy.deepcopy(value)


def canonical_json_bytes(value: Any, *, max_bytes: int | None = None) -> bytes:
    _validate_json_value(value)
    payload = json.dumps(
        value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False
    ).encode("utf-8")
    if max_bytes is not None and len(payload) > int(max_bytes):
        raise ValueError(f"Canonical JSON exceeds {int(max_bytes)} bytes.")
    return payload


def canonical_digest(value: Any) -> str:
    return hashlib.sha256(canonical_json_bytes(value)).hexdigest()


def _freeze_mapping(value: Mapping[str, Any]) -> tuple[tuple[str, Any], ...]:
    copied = defensive_json_copy(dict(value))
    return tuple((key, copied[key]) for key in sorted(copied))


def _thaw_mapping(value: tuple[tuple[str, Any], ...]) -> dict[str, Any]:
    return {key: copy.deepcopy(child) for key, child in value}


@dataclass(frozen=True)
class DataSourceDescriptor:
    source_id: str
    schema: str
    fields: tuple[str, ...]

    def __post_init__(self) -> None:
        source_id = str(self.source_id).strip()
        schema = str(self.schema).strip()
        fields = tuple(str(item).strip() for item in self.fields)
        if not source_id or not schema:
            raise ValueError("Data source ID and schema are required.")
        if not fields or any(not item for item in fields) or len(set(fields)) != len(fields):
            raise ValueError("Data source fields must be unique non-empty names.")
        object.__setattr__(self, "source_id", source_id)
        object.__setattr__(self, "schema", schema)
        object.__setattr__(self, "fields", tuple(sorted(fields)))


@dataclass(frozen=True)
class ObservationContext:
    simulation_time_s: float
    live_state_sequence: int
    epoch: int
    trial_token: str
    _perception: tuple[tuple[str, Any], ...] = field(repr=False)
    _automation: tuple[tuple[str, Any], ...] = field(repr=False)
    _trial: tuple[tuple[str, Any], ...] = field(repr=False)
    _runtime: tuple[tuple[str, Any], ...] = field(repr=False)
    _personalization: tuple[tuple[str, Any], ...] | None = field(default=None, repr=False)
    _scenario_preparation: tuple[tuple[str, Any], ...] | None = field(default=None, repr=False)

    @classmethod
    def create(
        cls, *, simulation_time_s: float, live_state_sequence: int, epoch: int,
        trial_token: str, perception: Mapping[str, Any], automation: Mapping[str, Any],
        trial: Mapping[str, Any], runtime: Mapping[str, Any],
        personalization: Mapping[str, Any] | None = None,
        scenario_preparation: Mapping[str, Any] | None = None,
    ) -> "ObservationContext":
        sim_time = float(simulation_time_s)
        if not math.isfinite(sim_time) or sim_time < 0.0:
            raise ValueError("Observation simulation time must be finite and non-negative.")
        if int(live_state_sequence) < 0 or int(epoch) < 0:
            raise ValueError("Observation sequence and epoch must be non-negative.")
        token = str(trial_token).strip()
        if not token:
            raise ValueError("Observation trial token is required.")
        return cls(
            sim_time, int(live_state_sequence), int(epoch), token,
            _freeze_mapping(perception), _freeze_mapping(automation),
            _freeze_mapping(trial), _freeze_mapping(runtime),
            _freeze_mapping(personalization) if personalization is not None else None,
            _freeze_mapping(scenario_preparation) if scenario_preparation is not None else None,
        )

    @property
    def perception(self) -> Mapping[str, Any]:
        return MappingProxyType(_thaw_mapping(self._perception))

    @property
    def automation(self) -> Mapping[str, Any]:
        return MappingProxyType(_thaw_mapping(self._automation))

    @property
    def trial(self) -> Mapping[str, Any]:
        return MappingProxyType(_thaw_mapping(self._trial))

    @property
    def runtime(self) -> Mapping[str, Any]:
        return MappingProxyType(_thaw_mapping(self._runtime))

    @property
    def personalization(self) -> Mapping[str, Any] | None:
        return MappingProxyType(_thaw_mapping(self._personalization)) if self._personalization is not None else None

    @property
    def scenario_preparation(self) -> Mapping[str, Any] | None:
        return MappingProxyType(_thaw_mapping(self._scenario_preparation)) if self._scenario_preparation is not None else None


@dataclass(frozen=True)
class ObservationSample:
    source_id: str
    schema: str
    simulation_time_s: float
    source_sequence: int
    _values: tuple[tuple[str, Any], ...] = field(repr=False)

    def __post_init__(self) -> None:
        if not str(self.source_id).strip() or not str(self.schema).strip():
            raise ValueError("Observation sample identity is required.")
        if not math.isfinite(float(self.simulation_time_s)) or float(self.simulation_time_s) < 0.0:
            raise ValueError("Observation sample time must be finite and non-negative.")
        if int(self.source_sequence) < 0:
            raise ValueError("Observation sample sequence must be non-negative.")

    @classmethod
    def create(
        cls, descriptor: DataSourceDescriptor, simulation_time_s: float,
        source_sequence: int, values: Mapping[str, Any],
    ) -> "ObservationSample":
        value_keys = set(values)
        declared = set(descriptor.fields)
        undeclared = sorted(value_keys.difference(declared))
        if undeclared:
            raise ValueError("Source returned undeclared fields: " + ", ".join(undeclared))
        return cls(
            descriptor.source_id, descriptor.schema, float(simulation_time_s),
            int(source_sequence), _freeze_mapping(values),
        )

    @property
    def values(self) -> Mapping[str, Any]:
        return MappingProxyType(_thaw_mapping(self._values))

    def selected(self, fields: tuple[str, ...]) -> "ObservationSample":
        available = dict(self._values)
        unknown = sorted(set(fields).difference(available))
        if unknown:
            raise ValueError("Selected fields unavailable from source: " + ", ".join(unknown))
        descriptor = DataSourceDescriptor(self.source_id, self.schema, tuple(fields))
        return ObservationSample.create(
            descriptor, self.simulation_time_s, self.source_sequence,
            {name: available[name] for name in fields},
        )

    def to_dict(self) -> dict[str, Any]:
        return {
            "schema": self.schema,
            "simulation_time_s": self.simulation_time_s,
            "source_sequence": self.source_sequence,
            "values": _thaw_mapping(self._values),
        }


@runtime_checkable
class DataSource(Protocol):
    @property
    def descriptor(self) -> DataSourceDescriptor: ...
    def collect(self, context: ObservationContext) -> ObservationSample: ...


@dataclass(frozen=True)
class LLMRequestV1:
    _metadata: tuple[tuple[str, Any], ...] = field(repr=False)
    _decision_context: tuple[tuple[str, Any], ...] = field(repr=False)
    _observations: tuple[tuple[str, Any], ...] = field(repr=False)

    @classmethod
    def create(
        cls, metadata: Mapping[str, Any], decision_context: Mapping[str, Any],
        observations: Mapping[str, Any],
    ) -> "LLMRequestV1":
        return cls(
            _freeze_mapping(metadata), _freeze_mapping(decision_context),
            _freeze_mapping(observations),
        )

    def to_dict(self) -> dict[str, Any]:
        return {
            "schema": REQUEST_SCHEMA,
            "metadata": _thaw_mapping(self._metadata),
            "decision_context": _thaw_mapping(self._decision_context),
            "observations": _thaw_mapping(self._observations),
        }

    def canonical_bytes(self, max_bytes: int | None = None) -> bytes:
        return canonical_json_bytes(self.to_dict(), max_bytes=max_bytes)

    @property
    def digest(self) -> str:
        return canonical_digest(self.to_dict())


@dataclass(frozen=True)
class ConnectorResult:
    ok: bool
    response_bytes: bytes = field(default=b"", repr=False)
    status_code: int | None = None
    error_category: str | None = None

    def __post_init__(self) -> None:
        object.__setattr__(self, "response_bytes", bytes(self.response_bytes))
        if self.ok and self.error_category is not None:
            raise ValueError("Successful connector result cannot include an error category.")
        if not self.ok and not str(self.error_category or "").strip():
            raise ValueError("Failed connector result requires a sanitized error category.")


@dataclass(frozen=True)
class DecisionProposalV1:
    _message: tuple[tuple[str, Any], ...] | None = field(default=None, repr=False)
    _modalities: tuple[tuple[str, Any], ...] | None = field(default=None, repr=False)
    _provider_metadata: tuple[tuple[str, Any], ...] | None = field(default=None, repr=False)

    @classmethod
    def create(cls, *, message=None, modalities=None, provider_metadata=None):
        return cls(
            _freeze_mapping(message) if message is not None else None,
            _freeze_mapping(modalities) if modalities is not None else None,
            _freeze_mapping(provider_metadata) if provider_metadata is not None else None,
        )

    def to_dict(self) -> dict[str, Any]:
        result = {}
        if self._message is not None:
            result["message"] = _thaw_mapping(self._message)
        if self._modalities is not None:
            result["modalities"] = _thaw_mapping(self._modalities)
        if self._provider_metadata is not None:
            result["provider_metadata"] = _thaw_mapping(self._provider_metadata)
        return result


@runtime_checkable
class LLMConnector(Protocol):
    def request(
        self, request_bytes: bytes, *, credential: str, timeout_s: float,
        max_response_bytes: int,
    ) -> ConnectorResult: ...
    def close(self) -> None: ...


@runtime_checkable
class SecretProvider(Protocol):
    def resolve(self, credential_ref: str) -> str: ...


_LLM_EVENT_TYPES = frozenset({
    "submit", "reject", "throttle", "receive", "timeout", "error",
    "stale", "cancel", "accept", "plan", "shutdown", "disclosure_committed",
    "resolution_rejected", "resolution_accepted", "hmi_execution",
})
_LLM_RESEARCH_CLAIM_KEYS = frozenset({
    "generation_id", "policy_version", "policy_digest", "knowledge_base_version",
    "knowledge_base_digest", "prompt_version", "prompt_digest", "instruction_version",
    "instruction_digest", "model", "deployment_id", "stimulus_library_version",
    "stimulus_library_digest", "provider_response_id", "finish_reason",
})


@dataclass(frozen=True)
class LLMEventRecord:
    event_type: str
    simulation_time_s: float
    correlation_id: str | None = None
    epoch: int | None = None
    source_fields: tuple[str, ...] = ()
    condition_digest: str | None = None
    selection_digest: str | None = None
    config_digest: str | None = None
    request_bytes: int | None = None
    response_bytes: int | None = None
    latency_ms: float | None = None
    error_category: str | None = None
    validation_code: str | None = None
    binding_digest: str | None = None
    catalog_digest: str | None = None
    library_digest: str | None = None
    preparation_digest: str | None = None
    request_digest: str | None = None
    disclosure_digest: str | None = None
    message_stimulus_id: str | None = None
    delivery_stimulus_id: str | None = None
    selected_wav_sha256: str | None = None
    research_claims: tuple[tuple[str, str], ...] = ()
    sample_digests: tuple[tuple[str, str], ...] = ()
    hmi_presented: bool | None = None
    message_text_rendered: bool | None = None
    approved_audio_playback_call_succeeded: bool | None = None

    def __post_init__(self) -> None:
        if self.event_type not in _LLM_EVENT_TYPES:
            raise ValueError(f"Unknown external LLM event type: {self.event_type!r}.")
        if not math.isfinite(float(self.simulation_time_s)):
            raise ValueError("External LLM event time must be finite.")
        for name in ("latency_ms",):
            value = getattr(self, name)
            if value is not None and not math.isfinite(float(value)):
                raise ValueError(f"External LLM event {name} must be finite.")
        for name in ("request_bytes", "response_bytes"):
            value = getattr(self, name)
            if value is not None and int(value) < 0:
                raise ValueError(f"External LLM event {name} must be non-negative.")
        object.__setattr__(self, "source_fields", tuple(sorted(str(x) for x in self.source_fields)))
        claims = tuple(sorted((str(key), str(value)) for key, value in self.research_claims))
        if len(claims) > 16 or len({key for key, _ in claims}) != len(claims) or any(
            key not in _LLM_RESEARCH_CLAIM_KEYS or len(value) > 256 for key, value in claims
        ):
            raise ValueError("Research claims exceed event bounds.")
        object.__setattr__(self, "research_claims", claims)
        sample_digests = tuple(sorted((str(key), str(value)) for key, value in self.sample_digests))
        if len(sample_digests) > 32 or any(len(key) > 128 or len(value) != 64
                                             or any(ch not in "0123456789abcdef" for ch in value)
                                             for key, value in sample_digests):
            raise ValueError("Research sample digests exceed event bounds.")
        object.__setattr__(self, "sample_digests", sample_digests)
        for name in ("hmi_presented", "message_text_rendered", "approved_audio_playback_call_succeeded"):
            value = getattr(self, name)
            if value is not None and type(value) is not bool:
                raise ValueError(f"External LLM event {name} must be boolean.")

    def to_dict(self) -> dict[str, Any]:
        result = {"schema": EVENT_SCHEMA, "event_type": self.event_type,
                  "simulation_time_s": round(float(self.simulation_time_s), 6)}
        for name in (
            "correlation_id", "epoch", "condition_digest", "selection_digest",
            "config_digest", "request_bytes", "response_bytes", "latency_ms",
            "error_category", "validation_code",
            "binding_digest", "catalog_digest", "library_digest", "preparation_digest",
            "request_digest", "disclosure_digest", "message_stimulus_id",
            "delivery_stimulus_id", "selected_wav_sha256",
            "hmi_presented", "message_text_rendered", "approved_audio_playback_call_succeeded",
        ):
            value = getattr(self, name)
            if value is not None:
                result[name] = value
        if self.source_fields:
            result["source_fields"] = list(self.source_fields)
        if self.research_claims:
            result["research_claims"] = dict(self.research_claims)
        if self.sample_digests:
            result["sample_digests"] = dict(self.sample_digests)
        return result


__all__ = [
    "ConnectorResult", "DataSource", "DataSourceDescriptor", "DecisionProposalV1",
    "EVENT_SCHEMA", "LLMConnector", "LLMEventRecord", "LLMRequestV1",
    "ObservationContext", "ObservationSample", "REQUEST_SCHEMA", "RESPONSE_SCHEMA",
    "SELECTION_SCHEMA", "SecretProvider", "canonical_digest", "canonical_json_bytes",
    "defensive_json_copy",
]
