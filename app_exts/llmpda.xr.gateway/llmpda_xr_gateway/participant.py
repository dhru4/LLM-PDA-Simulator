"""Immutable, minimal observations and shared participant action admission.

Capture runs only on the owner thread. Projection is pure and safe to apply to
that cached observation on a transport worker; no service reference is retained.
"""
from dataclasses import dataclass
import hashlib
import json
from .protocol import FLAGS, ProtocolError, catalog_entry, compact, MAX_PAYLOAD, MAX_SEQUENCE

ACTIVE_TRIALS = frozenset({"AUTOMATED_DRIVING", "HAZARD", "TOR", "MANUAL_DRIVING"})
RESET_STATES = frozenset({"ARMED", "RUNNING", "FINALIZED", "ABORTED", "FAULTED"})
SELECT_STATES = frozenset({"EMPTY", "ARMED", "FINALIZED", "ABORTED"})
IDENTITY_KEYS = ("participant_id", "session_id", "trial_number", "condition_id", "condition_label")


def digest(value):
    raw = json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def entry(bundle):
    result = {"id": bundle.id, "label": bundle.label}
    if bundle.description is not None:
        result["description"] = bundle.description
    return result


def validate_catalog(bundles):
    if len(bundles) > 64 or len({x.id for x in bundles}) != len(bundles):
        raise ProtocolError()
    entries = [entry(x) for x in bundles]
    for value in entries:
        catalog_entry(value)
    # Every cursor is legal, so check each adjacent pair, not just even pages.
    for cursor in range(len(entries)):
        page = dict(entries=entries[cursor:cursor + 2], next_cursor=63, host_revision=MAX_SEQUENCE)
        if len(compact(page).encode("utf-8")) > MAX_PAYLOAD:
            raise ProtocolError("limit")


def context_matches(context, identity, condition):
    required = {"participant_id", "session_id", "trial_number", "condition_id"}
    if type(context) is not dict or not required <= set(context) or set(context) - set(IDENTITY_KEYS):
        return False
    actual = dict(zip(IDENTITY_KEYS, identity))
    for key in ("participant_id", "session_id", "condition_id"):
        # The public context stores these strings unchanged; never rewrite them.
        if not isinstance(context[key], str) or not context[key].strip() or context[key] != actual[key]:
            return False
    number = context["trial_number"]
    if type(number) is not int or number < 1 or type(actual["trial_number"]) is not int or number != actual["trial_number"]:
        return False
    if type(condition) is not dict or context["condition_id"] != condition.get("condition_id"):
        return False
    if "condition_label" in context:
        if not isinstance(context["condition_label"], str) or context["condition_label"] != actual["condition_label"] or context["condition_label"] != condition.get("label"):
            return False
    return True


@dataclass(frozen=True)
class Observation:
    available: bool = False
    coherent: bool = False
    runtime: str = "UNAVAILABLE"
    trial: str = ""
    logger_active: bool = False
    loaded: bool = False
    selected_id: str | None = None
    current: bool = False
    prepared: bool = False
    acknowledged: bool = False
    backend_ready: bool = False
    scene_ready: bool = False
    prepared_mode: bool = False
    identity_digest: str = ""
    permissions: frozenset = frozenset()
    selection_current: bool = False
    preparing: bool = False
    prepare_attempted: bool = False


def capture(service, runtime, selected, context, sources, preparation, artifact,
            source_current, context_current, permissions, *, prepare_attempted=False, version=2):
    raw = service.trial_status()
    # Restrict immediately; never cache/hash the raw HMI/logger/research snapshot.
    trial = raw["state"]
    active = raw["logger"]["active"]
    identity = tuple(raw.get(key) for key in IDENTITY_KEYS)
    del raw
    if type(trial) is not str or type(active) is not bool:
        raise ProtocolError("unavailable")
    known = ACTIVE_TRIALS | {"IDLE", "READY", "COMPLETE", "ABORTED"}
    if trial not in known:
        raise ProtocolError("unavailable")
    coherent = (
        (trial in ACTIVE_TRIALS and runtime == "RUNNING" and active) or
        (trial == "COMPLETE" and runtime in {"RUNNING", "FINALIZED"} and not active) or
        (trial == "ABORTED" and runtime in {"ABORTED", "RUNNING", "FAULTED"} and not active) or
        (trial == "READY" and runtime in {"ARMED", "FAULTED"} and not active) or
        (trial == "IDLE" and runtime in {"EMPTY", "LOADED", "VALIDATED", "PREFLIGHTED", "RESOLVED", "FAULTED"} and not active)
    )
    readiness = service.observe_readiness()
    backend = readiness["backend"]["status"] == "ready"
    scene = readiness["scene"]["status"] == "ready"
    loaded = (service.is_applied is True and type(sources.get("scenario")) is dict and
              service.active_scenario is not None and digest(service.active_scenario) == digest(sources["scenario"]))
    artifact_current = False
    if artifact is not None:
        try:
            inputs = artifact.input_copy()
            artifact.plan_copy()
            artifact_current = (digest(inputs["scenario"]) == digest(sources["scenario"]) and
                                digest(inputs["condition"]) == digest(sources["condition"]))
        except Exception:
            artifact_current = False
    mode = service.status().runtime_mode
    mode_current = selected is not None and getattr(mode, "value", mode) == selected.runtime_mode and service.warning_execution_mode == selected.warning_execution_mode
    current = bool(selected and source_current and context_current and mode_current and
                   context_matches(context, identity, sources.get("condition")))
    selection_current = bool(version == 4 and selected and source_current and context_current and mode_current and
                             context == json.loads(selected.context_json) and
                             context_matches(context, tuple(context.get(k) for k in IDENTITY_KEYS), sources.get("condition")))
    if artifact is not None and not artifact_current:
        current = False
    return Observation(True, coherent, runtime, trial, active, loaded,
                       selected.id if selected else None, current,
                       preparation.get("status") == "PREPARED" and artifact_current,
                       bool(selected and selected.warning_acknowledged), backend, scene,
                       service.warning_execution_mode == "PREPARED", digest(identity), frozenset(permissions),
                       selection_current, version == 4 and preparation.get("status") == "PREPARING", prepare_attempted)


def project(observation, *, connected, permissions, version=2):
    view = {key: False for key in FLAGS}
    if version == 4:
        view.update(prepareAllowed=False, preparing=False)
    view.update(connected=bool(connected), selected_id=None, reason="unavailable")
    if not connected or not observation.available:
        return view
    if not observation.coherent:
        view["reason"] = "invalid_state"
        return view
    allowed = frozenset(permissions) & observation.permissions
    view.update(scenarioLoaded=observation.loaded, selected_id=observation.selected_id if observation.current else None,
                running=observation.trial in ACTIVE_TRIALS,
                completed=observation.trial == "COMPLETE", aborted=observation.trial == "ABORTED",
                resetAllowed=observation.loaded and observation.runtime in RESET_STATES and "RESET" in allowed)
    if version == 4:
        view.update(selected_id=observation.selected_id if observation.selection_current else None,
                    preparing=observation.preparing, prepareAllowed=preparation_allowed(observation) and "PREPARE" in allowed)
    if observation.runtime != "ARMED" or observation.trial != "READY" or observation.logger_active:
        reason = "invalid_state"
    elif observation.selected_id is None:
        reason = "no_selection"
    elif not observation.current:
        reason = "stale"
    elif not observation.prepared_mode:
        reason = "not_ready"
    elif not observation.prepared:
        reason = "not_prepared"
    elif not (observation.loaded and observation.acknowledged and observation.backend_ready and observation.scene_ready):
        reason = "not_ready"
    else:
        view["ready"] = True
        view["startAllowed"] = "START" in allowed
        reason = "none" if view["startAllowed"] else "unauthorized"
    view["reason"] = reason
    return view


def preparation_allowed(observation):
    return (observation.available and observation.coherent and observation.runtime == "ARMED" and
            observation.trial == "READY" and not observation.logger_active and observation.loaded and
            observation.selection_current and observation.prepared_mode and observation.acknowledged and
            observation.backend_ready and observation.scene_ready and not observation.preparing and
            not observation.prepare_attempted)


def selection_allowed(observation):
    return (observation.available and observation.coherent and observation.runtime in SELECT_STATES and
            observation.trial in {"IDLE", "READY", "COMPLETE", "ABORTED"} and not observation.logger_active and
            observation.backend_ready and observation.scene_ready)
