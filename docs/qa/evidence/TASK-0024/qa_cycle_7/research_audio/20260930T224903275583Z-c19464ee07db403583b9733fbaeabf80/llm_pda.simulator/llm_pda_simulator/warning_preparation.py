"""Pure, canonical warning preparation state and immutable execution artifact."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
import hashlib
import json
import math

from .condition_model import validate_condition
from .external_llm_contracts import canonical_json_bytes, canonical_digest
from .warning_decision import WARNING_PLAN_SCHEMA


STATES = frozenset({"NOT_PREPARED", "PREPARING", "PREPARED", "FAILED", "STALE"})


@dataclass(frozen=True)
class FrozenWarning:
    plan_bytes: bytes
    inputs_bytes: bytes
    plan_digest: str
    inputs_digest: str
    prepared_utc: str
    generation: int
    correlation_id: str | None

    def plan_copy(self):
        if hashlib.sha256(self.plan_bytes).hexdigest() != self.plan_digest:
            raise RuntimeError("Frozen warning plan digest mismatch.")
        return json.loads(self.plan_bytes)

    def input_copy(self):
        if hashlib.sha256(self.inputs_bytes).hexdigest() != self.inputs_digest:
            raise RuntimeError("Frozen warning input digest mismatch.")
        return json.loads(self.inputs_bytes)

    def audit(self):
        inputs = self.input_copy()
        plan = self.plan_copy()
        provenance = plan.get("provenance", {})
        return {
            "preparation_status": "PREPARED",
            "generation": self.generation,
            "correlation_id": self.correlation_id,
            "prepared_utc": self.prepared_utc,
            "plan_digest": self.plan_digest,
            "inputs_digest": self.inputs_digest,
            "condition_digest": canonical_digest(inputs["condition"]),
            "scenario_digest": canonical_digest(inputs["scenario"]),
            "preparation_context_digest": inputs.get("preparation_context_digest"),
            "profile_digest": inputs.get("profile_digest"),
            "library_digest": inputs.get("library_digest"),
            "provider_policy_digest": inputs.get("provider_policy_digest"),
            "requested_scopes": inputs.get("requested_scopes"),
            "message_stimulus_id": provenance.get("message_stimulus_id"),
            "delivery_stimulus_id": provenance.get("delivery_stimulus_id"),
        }


EXECUTION_MODES = frozenset({"PREPARED", "LIVE_EXTERNAL"})


@dataclass(frozen=True)
class WarningRevision:
    artifact: FrozenWarning
    number: int
    parent_plan_digest: str | None = None
    update_correlation_id: str | None = None
    request_digest: str | None = None
    disclosure_digest: str | None = None
    sample_manifest_digest: str | None = None

    def audit(self):
        return {**self.artifact.audit(), "revision": self.number,
                "parent_plan_digest": self.parent_plan_digest,
                "update_correlation_id": self.update_correlation_id,
                "update_request_digest": self.request_digest,
                "update_disclosure_digest": self.disclosure_digest,
                "update_sample_manifest_digest": self.sample_manifest_digest}


class RunningWarningSlot:
    """Owner-thread slot; each revision stores canonical immutable bytes."""

    def __init__(self, original: FrozenWarning, trial_identity):
        if not isinstance(original, FrozenWarning):
            raise ValueError("A prepared warning artifact is required.")
        original.plan_copy()
        original.input_copy()
        self.original = WarningRevision(original, 0)
        self.current = self.original
        self.trial_identity = tuple(trial_identity)
        self.accepting_updates = True
        self.pending_correlation_id = None
        self.last_update_outcome = "none_requested"

    def close_at_tor(self):
        if not self.accepting_updates:
            return False
        self.accepting_updates = False
        if self.pending_correlation_id is not None:
            self.last_update_outcome = "pending_at_tor"
        return True

    def restore_original(self):
        self.current = self.original
        self.accepting_updates = True
        self.pending_correlation_id = None
        self.last_update_outcome = "none_requested"

    def replace(self, plan, *, condition, available_provider_ids, parent_digest,
                correlation_id, request_digest, disclosure_digest, sample_manifest_digest):
        if (not self.accepting_updates or self.pending_correlation_id != correlation_id
                or self.current.artifact.plan_digest != parent_digest):
            raise RuntimeError("Warning update ownership or parent revision is stale.")
        validator = WarningPreparation()
        generation = validator.begin(self.original.artifact.input_copy())
        if not validator.finish(generation, plan, condition, available_provider_ids, correlation_id):
            raise ValueError("Warning replacement is incomplete or invalid.")
        validated = validator.prepared_warning()
        artifact = FrozenWarning(
            validated.plan_bytes, self.original.artifact.inputs_bytes,
            validated.plan_digest, self.original.artifact.inputs_digest,
            validated.prepared_utc, self.original.artifact.generation, correlation_id,
        )
        self.current = WarningRevision(
            artifact, self.current.number + 1, parent_digest, correlation_id,
            request_digest, disclosure_digest, sample_manifest_digest,
        )
        self.pending_correlation_id = None
        self.last_update_outcome = "replace"
        return self.current


def audit_warning_execution(revision, plan, hmi_record=None, failure_reason=None):
    """Compare the exact HMI input and reported backends with a frozen revision."""
    expected = revision.artifact.plan_digest
    try:
        input_digest = canonical_digest(plan)
    except (TypeError, ValueError):
        input_digest = None
    record = hmi_record if isinstance(hmi_record, dict) else {}
    try:
        returned_digest = canonical_digest(record.get("warning_plan"))
    except (TypeError, ValueError):
        returned_digest = None
    digest_match = input_digest == expected
    returned_match = returned_digest == input_digest
    modalities = plan.get("modalities", {}) if isinstance(plan, dict) else {}
    message = plan.get("message", {}) if isinstance(plan, dict) else {}
    requested = []
    if plan.get("enabled") if isinstance(plan, dict) else False:
        if modalities.get("visual_text", {}).get("enabled") and message.get("enabled"):
            requested.append("visual_text")
        if modalities.get("approved_audio", {}).get("enabled"):
            requested.append("approved_audio")
        elif modalities.get("auditory_tone", {}).get("enabled"):
            requested.append("auditory_tone")
        if modalities.get("tactile", {}).get("enabled"):
            requested.append("tactile")
    backend = record.get("backend_status") if isinstance(record.get("backend_status"), dict) else {}
    backend_complete = all(backend.get(name) is True for name in requested)
    if failure_reason:
        outcome = "failed"
        reason = str(failure_reason)[:160]
    elif not digest_match or not returned_match:
        outcome, reason = "failed", "plan_digest_mismatch"
    elif not isinstance(plan, dict) or not plan.get("enabled", False):
        outcome, reason = "not_applicable", None
    elif not requested:
        outcome, reason = "incomplete", "no_backend_requested"
    elif not backend_complete:
        outcome, reason = "incomplete", "backend_incomplete"
    else:
        outcome, reason = "execution_complete", None
    return {"execution_outcome": outcome, "failure_reason": reason,
            "sealed_plan_digest": expected, "hmi_input_digest": input_digest,
            "hmi_returned_plan_digest": returned_digest,
            "input_digest_matches_seal": digest_match,
            "returned_plan_matches_input": returned_match,
            "requested_backends": requested,
            "backend_status": {name: backend.get(name) for name in requested},
            "revision": revision.number,
            "parent_plan_digest": revision.parent_plan_digest}


class WarningPreparation:
    def __init__(self):
        self.generation = 0
        self.state = "NOT_PREPARED"
        self.reason = None
        self._inputs_bytes = None
        self._artifact = None

    def begin(self, inputs):
        self.generation += 1
        self._inputs_bytes = canonical_json_bytes(inputs)
        self._artifact = None
        self.state = "PREPARING"
        self.reason = None
        return self.generation

    def fail(self, reason):
        self._artifact = None
        self.state = "FAILED"
        self.reason = str(reason)[:160]

    def cancel_pending(self, reason):
        if self.state == "PREPARING":
            self.generation += 1
            self.fail(reason)

    def stale(self, reason):
        if self.state in ("PREPARING", "PREPARED"):
            self.generation += 1
            self._artifact = None
            self.state = "STALE"
            self.reason = str(reason)[:160]

    def check_current(self, inputs):
        if self._inputs_bytes is not None and canonical_json_bytes(inputs) != self._inputs_bytes:
            self.stale("preparation_inputs_changed")
        return self.state == "PREPARED"

    def finish(self, generation, plan, condition, available_provider_ids, correlation_id=None):
        if generation != self.generation or self.state != "PREPARING":
            return False
        if not isinstance(plan, dict) or plan.get("schema") != WARNING_PLAN_SCHEMA:
            self.fail("invalid_warning_plan")
            return False
        if plan.get("condition_id") != condition.get("condition_id"):
            self.fail("condition_mismatch")
            return False
        if (set(plan) != {"schema", "condition_id", "created_utc", "simulation_time_s",
                          "source", "enabled", "message", "modalities", "provenance"}
                or type(plan.get("enabled")) is not bool
                or not isinstance(plan.get("created_utc"), str)
                or not isinstance(plan.get("source"), str)
                or not isinstance(plan.get("simulation_time_s"), (int, float))
                or isinstance(plan.get("simulation_time_s"), bool)
                or not math.isfinite(float(plan["simulation_time_s"]))
                or not isinstance(plan.get("message"), dict)
                or type(plan["message"].get("enabled")) is not bool
                or not isinstance(plan["message"].get("text"), str)
                or not isinstance(plan.get("modalities"), dict)):
            self.fail("incomplete_warning_plan")
            return False
        modalities = plan["modalities"]
        for name in ("visual_text", "auditory_tone", "tactile"):
            if name not in modalities or not isinstance(modalities[name], dict) or type(modalities[name].get("enabled")) is not bool:
                self.fail("incomplete_warning_plan")
                return False
        if (plan["enabled"] and modalities["visual_text"]["enabled"]
                and plan["message"]["enabled"] and not plan["message"]["text"].strip()):
            self.fail("empty_visual_warning_message")
            return False
        approved_audio = modalities.get("approved_audio")
        if approved_audio is not None and not isinstance(approved_audio, dict):
            self.fail("incomplete_approved_audio")
            return False
        if approved_audio is not None and approved_audio.get("enabled"):
            if (not isinstance(approved_audio.get("path"), str)
                    or not isinstance(approved_audio.get("sha256"), str)
                    or len(approved_audio["sha256"]) != 64):
                self.fail("incomplete_approved_audio")
                return False
        provenance = plan.get("provenance")
        if isinstance(provenance, dict):
            ids = (provenance.get("message_stimulus_id"), provenance.get("delivery_stimulus_id"))
            if any(ids) and (not all(isinstance(value, str) and value for value in ids)
                            or not provenance.get("stimulus_library_digest")):
                self.fail("incomplete_stimulus_provenance")
                return False
        check = dict(condition)
        check["warning"] = {
            "enabled": plan.get("enabled"), "message": plan.get("message"),
            "modalities": plan.get("modalities"),
        }
        errors, _, _ = validate_condition(check, available_provider_ids=available_provider_ids)
        if errors or not isinstance(plan.get("provenance"), dict):
            self.fail("invalid_warning_plan")
            return False
        plan_bytes = canonical_json_bytes(plan)
        inputs_bytes = self._inputs_bytes
        self._artifact = FrozenWarning(
            plan_bytes, inputs_bytes, hashlib.sha256(plan_bytes).hexdigest(),
            hashlib.sha256(inputs_bytes).hexdigest(),
            datetime.now(timezone.utc).isoformat(timespec="milliseconds"),
            generation, correlation_id,
        )
        self.state = "PREPARED"
        self.reason = None
        return True

    def prepared_warning(self):
        return self._artifact if self.state == "PREPARED" else None

    def status(self):
        result = {"status": self.state, "generation": self.generation, "reason": self.reason}
        if self._artifact is not None:
            result.update(self._artifact.audit())
            result["status"] = self.state
        return result
