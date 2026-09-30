"""Pure exclusive ego-control authority around the accepted compatibility actuator."""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
import math
from typing import Any, ClassVar, Iterable, Mapping, Optional

from .runtime_mode import RuntimeMode


class EgoAuthorityError(RuntimeError):
    """Raised when an ego source or command fails closed."""


class EgoSourceCategory(str, Enum):
    MANUAL_KEYBOARD = "manual_keyboard"
    WHEEL_PEDALS = "wheel_pedals"
    AUTOMATION = "automation"
    SCRIPTED_QA = "scripted_qa"
    REPLAY = "replay"
    EXTERNAL_CONTROLLER = "external_controller"


class ControlFact(str, Enum):
    TAKEOVER_REQUEST_ISSUED = "takeover_request_issued"
    PHYSICAL_INPUT_DETECTED = "physical_input_detected"
    AUTHORITY_TRANSITION = "authority_transition"
    CONTROL_APPLIED = "control_applied"


@dataclass(frozen=True)
class EgoSourceDescriptor:
    source_id: str
    category: EgoSourceCategory
    label: str

    SCHEMA: ClassVar[str] = "llm_pda_ego_source_v1"
    VERSION: ClassVar[int] = 1

    def __post_init__(self) -> None:
        source_id = str(self.source_id).strip()
        label = str(self.label).strip()
        if not source_id or not label:
            raise ValueError("source_id and label must not be empty.")
        category = (
            self.category
            if isinstance(self.category, EgoSourceCategory)
            else EgoSourceCategory(str(self.category))
        )
        object.__setattr__(self, "source_id", source_id)
        object.__setattr__(self, "category", category)
        object.__setattr__(self, "label", label)


@dataclass(frozen=True)
class EgoSourceLease:
    source_id: str
    epoch: int
    token: str

    SCHEMA: ClassVar[str] = "llm_pda_ego_source_lease_v1"
    VERSION: ClassVar[int] = 1


@dataclass(frozen=True)
class EgoControlRequest:
    sequence: int
    source_id: str
    epoch: int
    operation: str
    time_s: float
    parameters: tuple[tuple[str, Any], ...] = ()

    SCHEMA: ClassVar[str] = "llm_pda_ego_control_request_v1"
    VERSION: ClassVar[int] = 1


@dataclass(frozen=True)
class AuthorizedEgoCommand:
    request: EgoControlRequest
    source_lease: EgoSourceLease

    SCHEMA: ClassVar[str] = "llm_pda_authorized_ego_command_v1"
    VERSION: ClassVar[int] = 1

    def __post_init__(self) -> None:
        if self.request.source_id != self.source_lease.source_id:
            raise ValueError("Request source must match its source lease.")
        if self.request.epoch != self.source_lease.epoch:
            raise ValueError("Request epoch must match its source lease.")


@dataclass(frozen=True)
class ControlProvenanceRecord:
    sequence: int
    fact: ControlFact
    runtime_mode: RuntimeMode
    source_id: str
    epoch: int
    time_s: float
    details: tuple[tuple[str, Any], ...] = ()

    SCHEMA: ClassVar[str] = "llm_pda_ego_control_provenance_v1"
    VERSION: ClassVar[int] = 1

    def to_dict(self) -> dict[str, Any]:
        return {
            "schema": self.SCHEMA,
            "sequence": self.sequence,
            "fact": self.fact.value,
            "runtime_mode": self.runtime_mode.value,
            "source_id": self.source_id,
            "epoch": self.epoch,
            "time_s": self.time_s,
            "details": dict(self.details),
        }


DEFAULT_EGO_SOURCES: tuple[EgoSourceDescriptor, ...] = (
    EgoSourceDescriptor("keyboard-manual", EgoSourceCategory.MANUAL_KEYBOARD, "Keyboard/manual"),
    EgoSourceDescriptor("wheel-pedals", EgoSourceCategory.WHEEL_PEDALS, "Wheel and pedals"),
    EgoSourceDescriptor("automation", EgoSourceCategory.AUTOMATION, "Scenario automation"),
    EgoSourceDescriptor("scripted-qa", EgoSourceCategory.SCRIPTED_QA, "Scripted QA"),
    EgoSourceDescriptor("replay", EgoSourceCategory.REPLAY, "Replay"),
    EgoSourceDescriptor(
        "external-controller",
        EgoSourceCategory.EXTERNAL_CONTROLLER,
        "Future external controller",
    ),
)


class EgoControlAuthority:
    """Authorize one source per epoch and delegate to one existing actuator."""

    SCHEMA: ClassVar[str] = "llm_pda_ego_control_authority_v1"
    VERSION: ClassVar[int] = 1
    OWNER_ID: ClassVar[str] = "ego-control-authority"
    ACTOR_ID: ClassVar[str] = "ego"
    MUTATION_SCOPE: ClassVar[str] = "ego_control"
    MANUAL_SOURCE_ID: ClassVar[str] = "keyboard-manual"
    AUTOMATION_SOURCE_ID: ClassVar[str] = "automation"

    def __init__(
        self,
        actuator: Any,
        runtime_mode: RuntimeMode | str,
        *,
        epoch: int = 0,
        sources: Iterable[EgoSourceDescriptor] = DEFAULT_EGO_SOURCES,
        actor_registry: Any = None,
        actor_authorization: Any = None,
    ) -> None:
        if actuator is None:
            raise ValueError("A compatibility actuator is required.")
        self._actuator = actuator
        self._runtime_mode = RuntimeMode.parse(runtime_mode)
        self._epoch = int(epoch)
        if self._epoch < 0:
            raise ValueError("epoch must be non-negative.")
        self._sources: dict[str, EgoSourceDescriptor] = {}
        self._healthy: dict[str, bool] = {}
        self._active_lease: Optional[EgoSourceLease] = None
        self._records: list[ControlProvenanceRecord] = []
        self._requests: list[EgoControlRequest] = []
        self._authorized_commands: list[AuthorizedEgoCommand] = []
        self._closed = False
        self._actor_registry = actor_registry
        self._actor_authorization = actor_authorization
        for descriptor in sources:
            self.register_source(descriptor)

    @property
    def runtime_mode(self) -> RuntimeMode:
        return self._runtime_mode

    @property
    def epoch(self) -> int:
        return self._epoch

    @property
    def active_source_id(self) -> Optional[str]:
        return self._active_lease.source_id if self._active_lease is not None else None

    @property
    def automation_active(self) -> bool:
        return bool(self._actuator.automation_active)

    def control_snapshot(self) -> Mapping[str, Any]:
        return self._actuator.control_snapshot()

    def register_source(self, descriptor: EgoSourceDescriptor) -> EgoSourceDescriptor:
        if self._closed:
            raise EgoAuthorityError("EgoControlAuthority is shut down.")
        if not isinstance(descriptor, EgoSourceDescriptor):
            raise TypeError("descriptor must be an EgoSourceDescriptor.")
        if descriptor.source_id in self._sources:
            raise EgoAuthorityError(f"Source {descriptor.source_id!r} is already registered.")
        self._sources[descriptor.source_id] = descriptor
        self._healthy[descriptor.source_id] = True
        return descriptor

    def sources(self) -> tuple[EgoSourceDescriptor, ...]:
        return tuple(self._sources.values())

    def set_source_health(self, source_id: str, healthy: bool) -> None:
        self._require_source(source_id)
        self._healthy[source_id] = bool(healthy)
        if not healthy and self.active_source_id == source_id:
            self._active_lease = None

    def configure_runtime_mode(self, runtime_mode: RuntimeMode | str) -> RuntimeMode:
        self._require_open()
        mode = RuntimeMode.parse(runtime_mode)
        if mode != self._runtime_mode and self._active_lease is not None:
            raise EgoAuthorityError("Runtime mode cannot change while a source is active.")
        self._runtime_mode = mode
        return mode

    def clear_source_authority(self) -> None:
        """Clear a prior run's source before an explicitly selected new run."""
        self._require_open()
        self._active_lease = None

    def _require_open(self) -> None:
        if self._closed:
            raise EgoAuthorityError("EgoControlAuthority is shut down.")

    def _require_source(self, source_id: str) -> EgoSourceDescriptor:
        self._require_open()
        source_id = str(source_id).strip()
        descriptor = self._sources.get(source_id)
        if descriptor is None:
            raise EgoAuthorityError(f"Source {source_id!r} is not registered.")
        if not self._healthy.get(source_id, False):
            raise EgoAuthorityError(f"Source {source_id!r} is not healthy.")
        return descriptor

    def _validate_lease(self, lease: EgoSourceLease) -> EgoSourceDescriptor:
        self._require_open()
        if not isinstance(lease, EgoSourceLease):
            raise EgoAuthorityError("An exact EgoSourceLease is required.")
        self._require_source(lease.source_id)
        if lease.epoch != self._epoch:
            raise EgoAuthorityError("The ego source lease is stale for the current epoch.")
        if self._active_lease != lease:
            raise EgoAuthorityError("The ego source lease is not the active authority.")
        return self._sources[lease.source_id]

    def _authorize_actor(self) -> None:
        if self._actor_registry is not None:
            if self._actor_authorization is None:
                raise EgoAuthorityError("The ego actor mutation lease is unavailable.")
            self._actor_registry.authorize(self._actor_authorization)

    def _record_actor_apply(self) -> None:
        if self._actor_registry is not None:
            self._actor_registry.record_apply(self._actor_authorization)

    @staticmethod
    def _time(value: Any) -> float:
        result = float(value)
        if not math.isfinite(result) or result < 0.0:
            raise ValueError("time_s must be finite and non-negative.")
        return result

    @staticmethod
    def _details(values: Mapping[str, Any]) -> tuple[tuple[str, Any], ...]:
        return tuple(sorted((str(key), value) for key, value in values.items()))

    def _record(
        self,
        fact: ControlFact,
        source_id: str,
        time_s: float,
        **details: Any,
    ) -> ControlProvenanceRecord:
        record = ControlProvenanceRecord(
            sequence=len(self._records) + 1,
            fact=fact,
            runtime_mode=self._runtime_mode,
            source_id=str(source_id),
            epoch=self._epoch,
            time_s=self._time(time_s),
            details=self._details(details),
        )
        self._records.append(record)
        return record

    def acquire(self, source_id: str, *, time_s: float = 0.0, reason: str = "acquire") -> EgoSourceLease:
        self._require_source(source_id)
        if self._active_lease is not None:
            raise EgoAuthorityError(
                f"Source {self._active_lease.source_id!r} already has active authority."
            )
        lease = EgoSourceLease(source_id, self._epoch, f"{self._epoch}:{source_id}")
        self._active_lease = lease
        self._record(
            ControlFact.AUTHORITY_TRANSITION,
            source_id,
            time_s,
            previous_source_id="",
            reason=str(reason),
        )
        return lease

    acquire_source = acquire

    def transition_to(
        self, source_id: str, *, time_s: float = 0.0, reason: str = "transition"
    ) -> EgoSourceLease:
        self._require_source(source_id)
        previous = self.active_source_id
        if previous == source_id:
            return self._active_lease  # type: ignore[return-value]
        self._active_lease = None
        lease = EgoSourceLease(source_id, self._epoch, f"{self._epoch}:{source_id}")
        self._active_lease = lease
        self._record(
            ControlFact.AUTHORITY_TRANSITION,
            source_id,
            time_s,
            previous_source_id=previous or "",
            reason=str(reason),
        )
        return lease

    def request_takeover(
        self,
        *,
        time_s: float,
        requested_source_id: str = MANUAL_SOURCE_ID,
        reason: str = "tor_triggered",
    ) -> ControlProvenanceRecord:
        self._require_source(requested_source_id)
        source_id = self.active_source_id or requested_source_id
        return self._record(
            ControlFact.TAKEOVER_REQUEST_ISSUED,
            source_id,
            time_s,
            requested_source_id=requested_source_id,
            reason=str(reason),
        )

    def record_physical_input(
        self,
        source_id: str,
        *,
        channel: str,
        value: float,
        threshold: float,
        time_s: float,
    ) -> ControlProvenanceRecord:
        self._require_source(source_id)
        return self._record(
            ControlFact.PHYSICAL_INPUT_DETECTED,
            source_id,
            time_s,
            channel=str(channel),
            value=float(value),
            threshold=float(threshold),
        )

    def request_command(
        self,
        lease: EgoSourceLease,
        operation: str,
        *,
        time_s: float,
        parameters: Optional[Mapping[str, Any]] = None,
    ) -> EgoControlRequest:
        self._validate_lease(lease)
        operation = str(operation).strip()
        if not operation:
            raise ValueError("operation must not be empty.")
        request = EgoControlRequest(
            sequence=len(self._requests) + 1,
            source_id=lease.source_id,
            epoch=self._epoch,
            operation=operation,
            time_s=self._time(time_s),
            parameters=self._details(parameters or {}),
        )
        self._requests.append(request)
        return request

    def authorize_command(
        self, request: EgoControlRequest, lease: EgoSourceLease
    ) -> AuthorizedEgoCommand:
        self._validate_lease(lease)
        if not isinstance(request, EgoControlRequest):
            raise EgoAuthorityError("An immutable EgoControlRequest is required.")
        if request.epoch != self._epoch:
            raise EgoAuthorityError("The ego control request is stale for the current epoch.")
        if request.source_id != lease.source_id:
            raise EgoAuthorityError("The request source does not own the active authority.")
        command = AuthorizedEgoCommand(request, lease)
        self._authorized_commands.append(command)
        return command

    def _apply(self, lease: EgoSourceLease, operation: str, time_s: float, call: Any) -> Any:
        request = self.request_command(lease, operation, time_s=time_s)
        self.authorize_command(request, lease)
        self._authorize_actor()
        result = call()
        self._record_actor_apply()
        self._record(ControlFact.CONTROL_APPLIED, lease.source_id, time_s, operation=operation)
        return result

    def reset(self, ego_config: Mapping[str, Any], *, time_s: float = 0.0) -> Any:
        self._require_open()
        self._authorize_actor()
        result = self._actuator.reset(ego_config)
        self._record_actor_apply()
        self._record(
            ControlFact.CONTROL_APPLIED,
            self.active_source_id or self.OWNER_ID,
            time_s,
            operation="reset",
        )
        return result

    def start_automation(self, ego_config: Mapping[str, Any], *, time_s: float = 0.0) -> Any:
        lease = self.transition_to(
            self.AUTOMATION_SOURCE_ID, time_s=time_s, reason="automation_start"
        )
        return self._apply(
            lease,
            "start_automation",
            time_s,
            lambda: self._actuator.start_automation(ego_config),
        )

    def release_to_manual(self, *, time_s: float = 0.0, reason: str = "manual_handoff") -> Any:
        lease = self.transition_to(self.MANUAL_SOURCE_ID, time_s=time_s, reason=reason)
        return self._apply(
            lease, "release_to_manual", time_s, self._actuator.release_to_manual
        )

    def update(self, dt: float, *, time_s: float) -> Any:
        self._require_open()
        if self.active_source_id != self.AUTOMATION_SOURCE_ID:
            return None
        lease = self._active_lease
        return self._apply(lease, "update", time_s, lambda: self._actuator.update(dt))

    def advance_epoch(self, epoch: Optional[int] = None) -> int:
        self._require_open()
        target = self._epoch + 1 if epoch is None else int(epoch)
        if target <= self._epoch:
            raise EgoAuthorityError("A reset epoch must advance monotonically.")
        self._epoch = target
        self._active_lease = None
        self._actor_authorization = None
        return self._epoch

    def bind_actor_authorization(self, authorization: Any) -> None:
        self._require_open()
        if authorization is None or int(authorization.epoch) != self._epoch:
            raise EgoAuthorityError("Actor authorization must match the current ego epoch.")
        self._actor_authorization = authorization

    def provenance_records(self) -> tuple[ControlProvenanceRecord, ...]:
        return tuple(self._records)

    def control_requests(self) -> tuple[EgoControlRequest, ...]:
        return tuple(self._requests)

    def authorized_commands(self) -> tuple[AuthorizedEgoCommand, ...]:
        return tuple(self._authorized_commands)

    def shutdown(self, *, time_s: float = 0.0) -> None:
        if self._closed:
            return
        try:
            self._authorize_actor()
            self._actuator.shutdown()
            self._record_actor_apply()
        finally:
            if self._actor_registry is not None and self._actor_authorization is not None:
                try:
                    self._actor_registry.release(self._actor_authorization)
                except Exception:
                    pass
            self._actor_authorization = None
            self._active_lease = None
            self._closed = True


__all__ = [
    "AuthorizedEgoCommand",
    "ControlFact",
    "ControlProvenanceRecord",
    "DEFAULT_EGO_SOURCES",
    "EgoAuthorityError",
    "EgoControlAuthority",
    "EgoControlRequest",
    "EgoSourceCategory",
    "EgoSourceDescriptor",
    "EgoSourceLease",
]
