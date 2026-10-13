"""Kit-thread-only facade over a borrowed StudyService. Never owns its lifecycle."""
from dataclasses import dataclass
import hashlib
import json
from .protocol import COMMANDS, ID, OUTCOMES, ProtocolError, matches, profile, commands_for, lifecycle_commands_for
from . import participant


# The simulator's existing RuntimeState values are lowercase. Wire labels are
# a separate frozen contract; translate only these exact supported values.
RUNTIME_STATE_LABELS = {
    "empty": "EMPTY",
    "loaded": "LOADED",
    "validated": "VALIDATED",
    "preflighted": "PREFLIGHTED",
    "resolved": "RESOLVED",
    "armed": "ARMED",
    "running": "RUNNING",
    "finalized": "FINALIZED",
    "aborted": "ABORTED",
    "faulted": "FAULTED",
}


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)


def digest(value):
    return hashlib.sha256(canonical(value).encode("utf-8")).hexdigest()


def token(value):
    return getattr(value, "value", value)


def state_label(value):
    try:
        return RUNTIME_STATE_LABELS[token(value)]
    except (KeyError, TypeError):
        raise ProtocolError("unavailable") from None


@dataclass(frozen=True)
class Bundle:
    id: str
    label: str
    scenario_json: str
    condition_json: str
    runtime_mode: str
    warning_execution_mode: str
    context_json: str
    warning_acknowledged: bool
    description: str | None = None

    @classmethod
    def from_local(cls, value):
        required = {"id", "label", "scenario", "condition", "runtime_mode",
                    "warning_execution_mode", "context", "warning_acknowledged"}
        if set(value) not in (required, required | {"description"}) or not matches(ID, value["id"]):
            raise ProtocolError()
        if not isinstance(value["label"], str) or not 1 <= len(value["label"]) <= 80:
            raise ProtocolError()
        if "description" in value and not isinstance(value["description"], str):
            raise ProtocolError()
        if value["runtime_mode"] not in {"AUTHORING", "PARTICIPANT", "VALIDATION", "REPLAY"} or value["warning_execution_mode"] not in {"PREPARED", "LIVE_EXTERNAL"}:
            raise ProtocolError()
        if type(value["warning_acknowledged"]) is not bool:
            raise ProtocolError()
        if any(type(value[k]) is not dict for k in ("scenario", "condition", "context")):
            raise ProtocolError()
        return cls(value["id"], value["label"], canonical(value["scenario"]),
                   canonical(value["condition"]), value["runtime_mode"],
                   value["warning_execution_mode"], canonical(value["context"]),
                   value["warning_acknowledged"], value.get("description"))


class Host:
    def __init__(self, accessor, *, protocol_version=1):
        self.protocol_version = profile(protocol_version)
        self.audit_ready = False
        self.audit_failed = False
        self.participant_observation = participant.Observation()
        self.accessor = accessor
        self.service = self.stage = None
        self.catalog = ()
        self.context_supplier = None
        self.permission_policy = lambda: frozenset()
        self.revision = 0
        self.selected = None
        self.selection_sources = self.selection_context = None
        self.prepare_attempted = False
        self.observation = self.boundary = None
        self.snapshot = self._unavailable()

    def _unavailable(self):
        return dict(host_revision=self.revision, state="UNAVAILABLE", epoch=0,
                    selected_id=None, ready=False)

    def bind_host(self, existing_service, stage_identity, approved_catalog, context_supplier, permission_policy):
        service, stage = self.accessor()
        if existing_service is None or stage_identity is None or service is not existing_service or stage is not stage_identity:
            raise ProtocolError("unavailable")
        if len(approved_catalog) > 64 or any(not isinstance(x, Bundle) for x in approved_catalog):
            raise ProtocolError()
        if len({x.id for x in approved_catalog}) != len(approved_catalog):
            raise ProtocolError()
        if self.protocol_version >= 2:
            participant.validate_catalog(approved_catalog)
        self.service, self.stage = service, stage
        self.catalog = tuple(approved_catalog)
        self.context_supplier, self.permission_policy = context_supplier, permission_policy
        self.selected = None
        self.observation = self.boundary = None
        self.revision += 1
        self.observe()

    def _read(self):
        service, stage = self.accessor()
        if service is None or service is not self.service or stage is None or stage is not self.stage:
            raise ProtocolError("unavailable")
        status = service.status()
        if status.closed:
            raise ProtocolError("unavailable")
        state = state_label(status.state)
        permissions = frozenset(self.permission_policy())
        if not permissions <= commands_for(self.protocol_version):
            raise ProtocolError("unavailable")
        context = self.context_supplier(self.selected) if self.selected else None
        sources = service.warning_preparation_sources()
        source_digest = digest(sources)
        context_digest = digest(context)
        preparation = service.preparation_status()
        artifact = service.prepared_warning()
        artifact_key = None if artifact is None else (id(artifact), artifact.inputs_digest, artifact.plan_digest)
        boundary = (id(service), id(stage), status.epoch, status.event_sequence,
                    source_digest, context_digest, tuple(sorted(permissions)),
                    token(status.runtime_mode), service.warning_execution_mode, bool(service.is_applied))
        observation = (boundary, state, status.plan_digest, preparation.get("status"),
                       preparation.get("generation"), artifact_key)
        if self.protocol_version >= 2:
            self.participant_observation = participant.capture(
                service, state, self.selected, context, sources, preparation, artifact,
                source_digest == self.selection_sources, context_digest == self.selection_context, permissions,
                prepare_attempted=self.prepare_attempted if self.protocol_version == 4 else False,
                version=self.protocol_version)
            # Local preparation can populate previously empty public identity.
            # Reobserve/revise without retiring the approved selection/session.
            observation += (self.participant_observation,)
        return status, preparation, artifact, context, source_digest, context_digest, permissions, boundary, observation

    def _ready(self, status, preparation, artifact, source_digest, context_digest):
        selected = self.selected
        if (selected is None or state_label(status.state) != "ARMED" or not self.service.is_applied or
                token(status.runtime_mode) != selected.runtime_mode or
                self.service.warning_execution_mode != selected.warning_execution_mode or
                source_digest != self.selection_sources or context_digest != self.selection_context or
                not selected.warning_acknowledged):
            return False
        if selected.warning_execution_mode == "PREPARED":
            if preparation.get("status") != "PREPARED" or artifact is None:
                return False
            # Check the frozen artifact's own integrity without transmitting its inputs.
            artifact.input_copy()
            artifact.plan_copy()
        return True

    def observe(self, *, owned=False):
        """Returns True only when external ownership/lifecycle changes require reenrollment."""
        try:
            status, preparation, artifact, context, sd, cd, permissions, boundary, observation = self._read()
            changed = self.observation is not None and observation != self.observation
            rotate = not owned and self.boundary is not None and boundary != self.boundary
            if rotate:
                self.selected = None
                self.selection_sources = self.selection_context = None
                status, preparation, artifact, context, sd, cd, permissions, boundary, observation = self._read()
            if changed:
                self.revision += 1
            self.observation, self.boundary = observation, boundary
            self.snapshot = dict(host_revision=self.revision, state=state_label(status.state),
                                 epoch=status.epoch, selected_id=self.selected.id if self.selected else None,
                                 ready=(participant.project(self.participant_observation, connected=True, permissions=permissions)["ready"]
                                        if self.protocol_version >= 2 else self._ready(status, preparation, artifact, sd, cd)))
            return rotate
        except Exception:
            rotate = self.observation is not None
            if rotate:
                self.revision += 1
            self.selected = None
            self.observation = self.boundary = None
            self.participant_observation = participant.Observation()
            self.snapshot = self._unavailable()
            return rotate

    def execute(self, message, *, session_valid=False, session_permissions=frozenset(), audit_permitted=False):
        """Caller must observe immediately before this method on the Kit thread."""
        if message.version != self.protocol_version:
            raise ProtocolError()
        if self.protocol_version >= 3:
            if message.type in lifecycle_commands_for(self.protocol_version) | {"select"} and self.audit_failed:
                raise ProtocolError("audit_failed")
            if message.type in lifecycle_commands_for(self.protocol_version) and (not self.audit_ready or not audit_permitted):
                raise ProtocolError("audit_unavailable")
        if self.protocol_version >= 2:
            return self._execute_participant(message, session_valid, session_permissions)
        kind = message.type
        if self.snapshot["state"] == "UNAVAILABLE":
            raise ProtocolError("unavailable")
        if kind not in frozenset(self.permission_policy()):
            raise ProtocolError("unauthorized")
        if kind == "status":
            return dict(self.snapshot)
        if kind == "catalog":
            cursor = message.payload["cursor"]
            entries = self.catalog[cursor:cursor + 2]
            return dict(entries=[dict(id=x.id, label=x.label) for x in entries],
                        next_cursor=cursor + 2 if cursor + 2 < len(self.catalog) else None,
                        host_revision=self.revision)
        if message.payload["host_revision"] != self.revision:
            raise ProtocolError("stale")
        try:
            if kind == "select":
                if self.snapshot["state"] == "RUNNING":
                    raise ProtocolError("rejected")
                bundle = next((x for x in self.catalog if x.id == message.payload["selection_id"]), None)
                if bundle is None:
                    raise ProtocolError("rejected")
                self.selected = None
                result = self.service.prepare_trial(json.loads(bundle.scenario_json), json.loads(bundle.condition_json),
                                                    runtime_mode=bundle.runtime_mode,
                                                    warning_execution_mode=bundle.warning_execution_mode)
                if not result or result[0] is not True:
                    raise ProtocolError("rejected")
                self.selected = bundle
                self.selection_sources = digest(self.service.warning_preparation_sources())
                self.selection_context = digest(self.context_supplier(bundle))
            elif kind == "START":
                if not self.snapshot["ready"]:
                    raise ProtocolError("not_ready")
                self.service.start(self.context_supplier(self.selected))
            elif kind == "RESET":
                if self.service.reset() is False:
                    raise ProtocolError("rejected")
                self.selected = None
            elif kind == "ABORT":
                self.service.abort()
                self.selected = None
            else:
                raise ProtocolError()
        except Exception as exc:
            self.observe(owned=True)
            # Failed preparation can partly change authoritative state.
            if kind == "select":
                self.selected = None
                self.revision += 1
                self.observe(owned=True)
            raise ProtocolError(exc.code if isinstance(exc, ProtocolError) else "rejected") from None
        self.revision += 1
        self.observe(owned=True)
        return dict(self.snapshot)

    def participant_status(self, session_valid, session_permissions):
        view = participant.project(self.participant_observation, connected=session_valid,
                                   permissions=session_permissions, version=self.protocol_version)
        if self.protocol_version >= 3 and (not self.audit_ready or self.audit_failed):
            view["startAllowed"] = view["resetAllowed"] = False
            if self.protocol_version == 4: view["prepareAllowed"] = False
            if view["connected"]: view["reason"] = "not_ready"
        return view

    def _participant_result(self, kind, session_valid, session_permissions):
        return dict(outcome=OUTCOMES[kind], host_revision=self.revision,
                    status=self.participant_status(session_valid, session_permissions))

    def _execute_participant(self, message, session_valid, session_permissions):
        kind = message.type
        permissions = frozenset(self.permission_policy()) & frozenset(session_permissions)
        if not session_valid or kind not in permissions:
            raise ProtocolError("unauthorized")
        if kind == "status":
            return self._participant_result(kind, session_valid, session_permissions)
        if not self.participant_observation.available:
            raise ProtocolError("unavailable")
        if kind == "catalog":
            cursor = message.payload["cursor"]
            return dict(entries=[participant.entry(x) for x in self.catalog[cursor:cursor + 2]],
                        next_cursor=cursor + 2 if cursor + 2 < len(self.catalog) else None,
                        host_revision=self.revision)
        if message.payload["host_revision"] != self.revision:
            raise ProtocolError("stale")
        view = self.participant_status(session_valid, session_permissions)
        if kind == "select":
            bundle = next((x for x in self.catalog if x.id == message.payload["selection_id"]), None)
            if bundle is None:
                raise ProtocolError("unknown_selection")
            if not participant.selection_allowed(self.participant_observation):
                raise ProtocolError("invalid_state")
        elif kind == "PREPARE" and (self.protocol_version != 4 or not view["prepareAllowed"]):
            raise ProtocolError("not_ready")
        elif kind == "START" and not view["startAllowed"]:
            raise ProtocolError("not_ready")
        elif kind == "RESET" and not view["resetAllowed"]:
            raise ProtocolError("invalid_state")
        elif kind == "ABORT" and (not self.participant_observation.coherent or
                                  self.participant_observation.runtime not in {"ARMED", "RUNNING", "FINALIZED"}):
            raise ProtocolError("invalid_state")
        elif kind not in lifecycle_commands_for(self.protocol_version) | {"select"}:
            raise ProtocolError()
        try:
            if kind == "select":
                # Each admitted selection reprepares once, including the same ID.
                self.selected = None
                self.selection_sources = self.selection_context = None
                result = self.service.prepare_trial(json.loads(bundle.scenario_json), json.loads(bundle.condition_json),
                                                    runtime_mode=bundle.runtime_mode,
                                                    warning_execution_mode=bundle.warning_execution_mode)
                if not result or result[0] is not True:
                    raise ProtocolError("load_failed")
                self.selected = bundle
                self.selection_sources = digest(self.service.warning_preparation_sources())
                self.selection_context = digest(self.context_supplier(bundle))
                self.prepare_attempted = False
            elif kind == "PREPARE":
                self.prepare_attempted = True
                result = self.service.prepare_warning(self.context_supplier(self.selected))
                if type(result) is not dict or result.get("status") not in {"PREPARED", "PREPARING"}:
                    raise ProtocolError("rejected")
            elif kind == "START":
                self.service.start(self.context_supplier(self.selected))
            elif kind == "RESET":
                if self.service.reset() is False:
                    raise ProtocolError("rejected")
                self.selected = None
                self.selection_sources = self.selection_context = None
            elif kind == "ABORT":
                self.service.abort()
                self.selected = None
                self.selection_sources = self.selection_context = None
        except Exception:
            if kind == "select":
                self.selected = None
                self.selection_sources = self.selection_context = None
            self.revision += 1
            self.observe(owned=True)
            raise ProtocolError("load_failed" if kind == "select" else "rejected") from None
        self.revision += 1
        self.observe(owned=True)
        return self._participant_result("status" if kind == "PREPARE" else kind, session_valid, session_permissions)
