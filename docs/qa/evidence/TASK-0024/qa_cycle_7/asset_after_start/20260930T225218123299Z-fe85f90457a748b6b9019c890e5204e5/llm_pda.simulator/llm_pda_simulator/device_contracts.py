"""Pure, vendor-neutral contracts for the U1 device boundary.

The module intentionally imports no Kit, transport, vendor, socket, or hardware
package.  All values crossing the boundary are immutable and JSON-canonical.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, field, is_dataclass
from enum import Enum
import hashlib
import json
import re
from typing import Any, Mapping, Optional, Protocol, Sequence, runtime_checkable


DEVICE_CONTRACT_SCHEMA = "llm_pda_device_contract_v1"
_ID_RE = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,127}\Z")
_HEX64_RE = re.compile(r"[0-9a-f]{64}\Z")


class DeviceContractError(ValueError):
    """Raised when a device boundary value is incomplete or unsafe."""


class Direction(str, Enum):
    INPUT = "input"
    OUTPUT = "output"
    BIDIRECTIONAL = "bidirectional"


class LifecycleState(str, Enum):
    DISCONNECTED = "disconnected"
    CONFIGURED = "configured"
    CONNECTED = "connected"
    DEGRADED = "degraded"
    FAULTED = "faulted"
    CLOSED = "closed"


class HealthState(str, Enum):
    HEALTHY = "healthy"
    DEGRADED = "degraded"
    LOST = "lost"
    FAULTED = "faulted"


class LossPolicy(str, Enum):
    ABORT = "abort"
    CONTINUE_DEGRADED = "continue_degraded"
    PAUSE = "pause"
    SAFE_OUTPUT_THEN_ABORT = "safe_output_then_abort"


class OverflowPolicy(str, Enum):
    DROP_NEWEST = "drop_newest"


class ClockDomain(str, Enum):
    DEVICE = "device"
    HOST_MONOTONIC = "host_monotonic"
    SIMULATION = "simulation"


class StepPhase(str, Enum):
    POST_SCENARIO_UPDATE_PRE_LOG = "post_scenario_update_pre_log"


def _id(value: Any, name: str) -> str:
    if not isinstance(value, str) or not _ID_RE.fullmatch(value):
        raise DeviceContractError(f"{name} must be a stable ID; got {value!r}.")
    return value


def _nonnegative_int(value: Any, name: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        raise DeviceContractError(f"{name} must be a non-negative integer.")
    return value


def _enum(value: Any, enum_type: type[Enum], name: str):
    try:
        return value if isinstance(value, enum_type) else enum_type(value)
    except (TypeError, ValueError) as exc:
        raise DeviceContractError(f"Invalid {name}: {value!r}.") from exc


def _json_value(value: Any) -> Any:
    if isinstance(value, Enum):
        return value.value
    if is_dataclass(value):
        return {key: _json_value(child) for key, child in asdict(value).items()}
    if isinstance(value, Mapping):
        if any(not isinstance(key, str) for key in value):
            raise DeviceContractError("Canonical mapping keys must be strings.")
        return {key: _json_value(value[key]) for key in sorted(value)}
    if isinstance(value, (tuple, list)):
        return [_json_value(child) for child in value]
    if value is None or isinstance(value, (str, bool, int)):
        return value
    raise DeviceContractError(f"Unsupported canonical value: {type(value).__name__}.")


class CanonicalDeviceContract:
    SCHEMA = DEVICE_CONTRACT_SCHEMA
    VERSION = 1

    def to_dict(self) -> dict[str, Any]:
        value = _json_value(self)
        value = {"schema": self.SCHEMA, **value}
        return value

    def canonical_json(self) -> str:
        return json.dumps(self.to_dict(), sort_keys=True, separators=(",", ":"))

    @property
    def content_digest(self) -> str:
        return hashlib.sha256(self.canonical_json().encode("utf-8")).hexdigest()


@dataclass(frozen=True)
class CalibrationReference(CanonicalDeviceContract):
    calibration_id: str
    revision: int
    digest_sha256: str

    def __post_init__(self) -> None:
        _id(self.calibration_id, "calibration_id")
        if _nonnegative_int(self.revision, "revision") < 1:
            raise DeviceContractError("calibration revision must be at least 1.")
        if not isinstance(self.digest_sha256, str) or not _HEX64_RE.fullmatch(self.digest_sha256):
            raise DeviceContractError("calibration digest_sha256 must be lowercase SHA-256.")


@dataclass(frozen=True)
class DeviceIdentity(CanonicalDeviceContract):
    device_id: str
    adapter_id: str
    model: str
    identity_hash: str

    def __post_init__(self) -> None:
        _id(self.device_id, "device_id")
        _id(self.adapter_id, "adapter_id")
        _id(self.model, "model")
        if not isinstance(self.identity_hash, str) or not _HEX64_RE.fullmatch(self.identity_hash):
            raise DeviceContractError("identity_hash must be a redacted lowercase SHA-256.")


@dataclass(frozen=True)
class ChannelDescriptor(CanonicalDeviceContract):
    channel_id: str
    unit: str

    def __post_init__(self) -> None:
        _id(self.channel_id, "channel_id")
        _id(self.unit, "unit")


@dataclass(frozen=True)
class DeviceDescriptor(CanonicalDeviceContract):
    identity: DeviceIdentity
    adapter_version: str
    direction: Direction
    channels: tuple[ChannelDescriptor, ...]
    clock_domain: ClockDomain = ClockDomain.DEVICE
    supported_loss_policies: tuple[LossPolicy, ...] = (LossPolicy.ABORT,)
    maximum_rate_hz: Optional[int] = None
    minimum_latency_ns: Optional[int] = None

    def __post_init__(self) -> None:
        if not isinstance(self.identity, DeviceIdentity):
            raise DeviceContractError("identity must be DeviceIdentity.")
        _id(self.adapter_version, "adapter_version")
        object.__setattr__(self, "direction", _enum(self.direction, Direction, "direction"))
        object.__setattr__(self, "clock_domain", _enum(self.clock_domain, ClockDomain, "clock_domain"))
        channels = tuple(self.channels)
        if not channels or any(not isinstance(item, ChannelDescriptor) for item in channels):
            raise DeviceContractError("channels must contain ChannelDescriptor values.")
        ids = [item.channel_id for item in channels]
        if len(ids) != len(set(ids)):
            raise DeviceContractError("descriptor channel IDs must be unique.")
        object.__setattr__(self, "channels", tuple(sorted(channels, key=lambda item: item.channel_id)))
        policies = tuple(_enum(item, LossPolicy, "loss policy") for item in self.supported_loss_policies)
        if not policies or len(policies) != len(set(policies)):
            raise DeviceContractError("supported_loss_policies must be non-empty and unique.")
        object.__setattr__(self, "supported_loss_policies", tuple(sorted(policies, key=lambda item: item.value)))
        if self.maximum_rate_hz is not None and _nonnegative_int(self.maximum_rate_hz, "maximum_rate_hz") < 1:
            raise DeviceContractError("maximum_rate_hz must be positive.")
        if self.minimum_latency_ns is not None:
            _nonnegative_int(self.minimum_latency_ns, "minimum_latency_ns")

    def redacted_dict(self) -> dict[str, Any]:
        return self.to_dict()


@dataclass(frozen=True)
class CapabilityRequirement(CanonicalDeviceContract):
    capability_id: str
    required: bool
    direction: Direction
    channels: tuple[ChannelDescriptor, ...]
    loss_policy: LossPolicy
    adapter_id: Optional[str] = None
    adapter_version: Optional[str] = None
    device_id: Optional[str] = None
    calibration: Optional[CalibrationReference] = None
    clock_domain: Optional[ClockDomain] = None
    required_rate_hz: Optional[int] = None
    maximum_latency_ns: Optional[int] = None

    def __post_init__(self) -> None:
        _id(self.capability_id, "capability_id")
        if not isinstance(self.required, bool):
            raise DeviceContractError("required must be boolean.")
        object.__setattr__(self, "direction", _enum(self.direction, Direction, "direction"))
        object.__setattr__(self, "loss_policy", _enum(self.loss_policy, LossPolicy, "loss_policy"))
        channels = tuple(self.channels)
        if not channels or any(not isinstance(item, ChannelDescriptor) for item in channels):
            raise DeviceContractError("requirement channels must be non-empty descriptors.")
        object.__setattr__(self, "channels", tuple(sorted(channels, key=lambda item: item.channel_id)))
        if self.adapter_id is not None:
            _id(self.adapter_id, "adapter_id")
        if self.adapter_version is not None:
            _id(self.adapter_version, "adapter_version")
        if self.device_id is not None:
            _id(self.device_id, "device_id")
        if self.calibration is not None and not isinstance(self.calibration, CalibrationReference):
            raise DeviceContractError("calibration must be CalibrationReference.")
        if self.clock_domain is not None:
            object.__setattr__(self, "clock_domain", _enum(self.clock_domain, ClockDomain, "clock_domain"))
        if self.required_rate_hz is not None and _nonnegative_int(self.required_rate_hz, "required_rate_hz") < 1:
            raise DeviceContractError("required_rate_hz must be positive.")
        if self.maximum_latency_ns is not None:
            _nonnegative_int(self.maximum_latency_ns, "maximum_latency_ns")
        if self.required and self.loss_policy is not LossPolicy.ABORT:
            raise DeviceContractError("U1 required capabilities support ABORT only.")
        if not self.required and self.loss_policy is not LossPolicy.CONTINUE_DEGRADED:
            raise DeviceContractError("U1 optional capabilities require CONTINUE_DEGRADED.")


@dataclass(frozen=True)
class ExplicitBinding(CanonicalDeviceContract):
    binding_id: str
    capability_id: str
    descriptor: DeviceDescriptor
    calibration: Optional[CalibrationReference]
    loss_policy: LossPolicy
    queue_capacity: int
    overflow_policy: OverflowPolicy = OverflowPolicy.DROP_NEWEST

    def __post_init__(self) -> None:
        _id(self.binding_id, "binding_id")
        _id(self.capability_id, "capability_id")
        if not isinstance(self.descriptor, DeviceDescriptor):
            raise DeviceContractError("descriptor must be DeviceDescriptor.")
        object.__setattr__(self, "loss_policy", _enum(self.loss_policy, LossPolicy, "loss_policy"))
        object.__setattr__(self, "overflow_policy", _enum(self.overflow_policy, OverflowPolicy, "overflow_policy"))
        if _nonnegative_int(self.queue_capacity, "queue_capacity") < 1:
            raise DeviceContractError("queue_capacity must be positive.")


@dataclass(frozen=True)
class ClockMapping(CanonicalDeviceContract):
    source_domain: ClockDomain
    target_domain: ClockDomain
    source_anchor_ns: int
    target_anchor_ns: int
    numerator: int
    denominator: int
    revision: int
    connection_epoch: int
    reset_epoch: int
    valid_from_ns: int
    valid_until_ns: int
    maximum_extrapolation_ns: int
    base_uncertainty_ns: int
    drift_uncertainty_ppb: int
    healthy: bool = True
    reason: str = "valid"

    def __post_init__(self) -> None:
        object.__setattr__(self, "source_domain", _enum(self.source_domain, ClockDomain, "source_domain"))
        object.__setattr__(self, "target_domain", _enum(self.target_domain, ClockDomain, "target_domain"))
        if self.source_domain is self.target_domain:
            raise DeviceContractError("mapping source and target domains must differ.")
        for name in ("revision", "connection_epoch", "reset_epoch", "maximum_extrapolation_ns", "base_uncertainty_ns", "drift_uncertainty_ppb"):
            _nonnegative_int(getattr(self, name), name)
        if self.revision < 1 or isinstance(self.numerator, bool) or not isinstance(self.numerator, int) or self.numerator <= 0:
            raise DeviceContractError("mapping numerator and revision must be positive.")
        if isinstance(self.denominator, bool) or not isinstance(self.denominator, int) or self.denominator <= 0:
            raise DeviceContractError("mapping denominator must be positive.")
        if self.valid_until_ns < self.valid_from_ns:
            raise DeviceContractError("valid_until_ns must not precede valid_from_ns.")
        _id(self.reason, "reason")


@dataclass(frozen=True)
class MappedTimestamp(CanonicalDeviceContract):
    source_timestamp_ns: int
    host_receive_monotonic_ns: int
    mapped_timestamp_ns: Optional[int]
    mapping_revision: Optional[int]
    uncertainty_ns: Optional[int]
    valid: bool
    reason: str

    def __post_init__(self) -> None:
        if isinstance(self.source_timestamp_ns, bool) or not isinstance(self.source_timestamp_ns, int):
            raise DeviceContractError("source_timestamp_ns must be an integer.")
        _nonnegative_int(self.host_receive_monotonic_ns, "host_receive_monotonic_ns")
        if self.valid:
            for name in ("mapped_timestamp_ns", "mapping_revision", "uncertainty_ns"):
                if getattr(self, name) is None:
                    raise DeviceContractError(f"valid mapped timestamp requires {name}.")
            _nonnegative_int(self.mapping_revision, "mapping_revision")
            _nonnegative_int(self.uncertainty_ns, "uncertainty_ns")
        elif any(value is not None for value in (self.mapped_timestamp_ns, self.mapping_revision, self.uncertainty_ns)):
            raise DeviceContractError("invalid mapped timestamp must not claim mapped values.")
        _id(self.reason, "reason")


@dataclass(frozen=True)
class DeviceSample(CanonicalDeviceContract):
    binding_id: str
    channel_id: str
    unit: str
    value: Any
    source_timestamp_ns: int
    host_receive_monotonic_ns: int
    adapter_sequence: int
    connection_epoch: int
    reset_epoch: int
    mapping_revision: Optional[int] = None

    def __post_init__(self) -> None:
        _id(self.binding_id, "binding_id")
        _id(self.channel_id, "channel_id")
        _id(self.unit, "unit")
        _json_value(self.value)
        for name in ("host_receive_monotonic_ns", "adapter_sequence", "connection_epoch", "reset_epoch"):
            _nonnegative_int(getattr(self, name), name)
        if isinstance(self.source_timestamp_ns, bool) or not isinstance(self.source_timestamp_ns, int):
            raise DeviceContractError("source_timestamp_ns must be an integer.")


@dataclass(frozen=True)
class DeviceHealth(CanonicalDeviceContract):
    binding_id: str
    lifecycle: LifecycleState
    health: HealthState
    connection_epoch: int
    reset_epoch: int
    reason: str

    def __post_init__(self) -> None:
        _id(self.binding_id, "binding_id")
        object.__setattr__(self, "lifecycle", _enum(self.lifecycle, LifecycleState, "lifecycle"))
        object.__setattr__(self, "health", _enum(self.health, HealthState, "health"))
        _nonnegative_int(self.connection_epoch, "connection_epoch")
        _nonnegative_int(self.reset_epoch, "reset_epoch")
        _id(self.reason, "reason")


@dataclass(frozen=True)
class DeviceProvenance(CanonicalDeviceContract):
    binding_id: str
    adapter_id: str
    adapter_version: str
    identity_hash: str
    connection_epoch: int
    reset_epoch: int
    health: HealthState
    loss_policy: LossPolicy

    def __post_init__(self) -> None:
        _id(self.binding_id, "binding_id")
        _id(self.adapter_id, "adapter_id")
        _id(self.adapter_version, "adapter_version")
        if not isinstance(self.identity_hash, str) or not _HEX64_RE.fullmatch(self.identity_hash):
            raise DeviceContractError("identity_hash must be a redacted lowercase SHA-256.")
        _nonnegative_int(self.connection_epoch, "connection_epoch")
        _nonnegative_int(self.reset_epoch, "reset_epoch")
        object.__setattr__(self, "health", _enum(self.health, HealthState, "health"))
        object.__setattr__(self, "loss_policy", _enum(self.loss_policy, LossPolicy, "loss_policy"))


@dataclass(frozen=True)
class StepContext(CanonicalDeviceContract):
    step: int
    simulation_time_ns: int
    host_monotonic_ns: int
    runtime_mode: str
    reset_epoch: int
    phase: StepPhase = StepPhase.POST_SCENARIO_UPDATE_PRE_LOG

    def __post_init__(self) -> None:
        for name in ("step", "simulation_time_ns", "host_monotonic_ns", "reset_epoch"):
            _nonnegative_int(getattr(self, name), name)
        _id(self.runtime_mode, "runtime_mode")
        object.__setattr__(self, "phase", _enum(self.phase, StepPhase, "phase"))


@runtime_checkable
class DeviceAdapter(Protocol):
    @property
    def descriptor(self) -> DeviceDescriptor: ...
    def configure(self, binding: ExplicitBinding) -> None: ...
    def connect(self) -> DeviceHealth: ...
    def poll(self, context: StepContext) -> Sequence[DeviceSample]: ...
    def reset(self, reset_epoch: int) -> None: ...
    def close(self) -> None: ...


__all__ = [name for name in globals() if not name.startswith("_")]
