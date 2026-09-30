"""Single-owner deterministic lifecycle and ingestion for U1 devices."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Callable, Mapping, Optional

from .device_contracts import (
    DeviceAdapter,
    DeviceSample,
    ExplicitBinding,
    HealthState,
    LossPolicy,
    OverflowPolicy,
    StepContext,
)
from .time_mapping import map_timestamp


class DeviceHubError(RuntimeError):
    pass


@dataclass(frozen=True)
class DeviceHubEvent:
    sequence: int
    event_type: str
    binding_id: str
    reset_epoch: int
    connection_epoch: int
    details: tuple[tuple[str, Any], ...] = ()

    def to_dict(self) -> dict[str, Any]:
        return {
            "schema": "llm_pda_device_time_event_v1",
            "sequence": self.sequence,
            "event_type": self.event_type,
            "binding_id": self.binding_id,
            "reset_epoch": self.reset_epoch,
            "connection_epoch": self.connection_epoch,
            "details": dict(self.details),
        }


class DeviceHub:
    """Own adapters exactly once; it creates no callback, thread, or I/O."""

    def __init__(
        self,
        bindings: tuple[ExplicitBinding, ...] = (),
        adapters: Optional[Mapping[str, DeviceAdapter]] = None,
        *,
        mappings: Optional[Mapping[str, Any]] = None,
        event_sink: Optional[Callable[[DeviceHubEvent], None]] = None,
        loss_sink: Optional[Callable[[str], None]] = None,
    ) -> None:
        self._closed = False
        self._configured = False
        self._connected: list[str] = []
        self._bindings = {item.binding_id: item for item in bindings}
        if len(self._bindings) != len(bindings):
            raise DeviceHubError("Duplicate binding ownership.")
        self._adapters = dict(adapters or {})
        if set(self._adapters) != set(self._bindings):
            raise DeviceHubError("Each binding requires exactly one adapter.")
        if len({id(value) for value in self._adapters.values()}) != len(self._adapters):
            raise DeviceHubError("An adapter instance cannot own multiple bindings.")
        identities = [item.descriptor.identity.identity_hash for item in bindings]
        if len(identities) != len(set(identities)):
            raise DeviceHubError("A device identity cannot own multiple bindings.")
        device_ids = [item.descriptor.identity.device_id for item in bindings]
        if len(device_ids) != len(set(device_ids)):
            raise DeviceHubError("A stable device ID cannot own multiple bindings.")
        capabilities = [item.capability_id for item in bindings]
        if len(capabilities) != len(set(capabilities)):
            raise DeviceHubError("A capability cannot have multiple binding owners.")
        for binding_id, adapter in self._adapters.items():
            if adapter.descriptor != self._bindings[binding_id].descriptor:
                raise DeviceHubError(f"Adapter descriptor mismatch for {binding_id!r}.")
        self._mappings = dict(mappings or {})
        if any(key not in self._bindings for key in self._mappings):
            raise DeviceHubError("A mapping references an unknown binding.")
        self._event_sink = event_sink
        self._loss_sink = loss_sink
        self._events: list[DeviceHubEvent] = []
        self._queues = {key: [] for key in self._bindings}
        self._last_order: dict[tuple[str, str], tuple[int, int]] = {}
        self._ingress_sequence = 0
        self._connection_epochs = {key: 0 for key in self._bindings}
        self._reset_epoch = 0
        self._lost_once: set[str] = set()

    @property
    def reset_epoch(self) -> int:
        return self._reset_epoch

    @property
    def closed(self) -> bool:
        return self._closed

    def events(self) -> tuple[DeviceHubEvent, ...]:
        return tuple(self._events)

    def binding_provenance(self) -> tuple[dict[str, Any], ...]:
        return tuple(
            {
                "binding_id": item.binding_id,
                "capability_id": item.capability_id,
                "adapter_id": item.descriptor.identity.adapter_id,
                "adapter_version": item.descriptor.adapter_version,
                "device_id": item.descriptor.identity.device_id,
                "identity_hash": item.descriptor.identity.identity_hash,
                "calibration": item.calibration.to_dict() if item.calibration else None,
                "loss_policy": item.loss_policy.value,
                "overflow_policy": item.overflow_policy.value,
                "queue_capacity": item.queue_capacity,
            }
            for item in (self._bindings[key] for key in sorted(self._bindings))
        )

    def _record(self, event_type: str, binding_id: str, **details: Any) -> DeviceHubEvent:
        event = DeviceHubEvent(
            len(self._events) + 1,
            event_type,
            binding_id,
            self._reset_epoch,
            self._connection_epochs.get(binding_id, 0),
            tuple(sorted(details.items())),
        )
        self._events.append(event)
        if self._event_sink is not None:
            self._event_sink(event)
        return event

    def configure(self) -> None:
        if self._closed:
            raise DeviceHubError("DeviceHub is closed.")
        if self._configured:
            return
        for binding_id in sorted(self._bindings):
            self._adapters[binding_id].configure(self._bindings[binding_id])
            self._record("configured", binding_id)
        self._configured = True

    def connect(self) -> None:
        self.configure()
        newly_connected: list[str] = []
        try:
            for binding_id in sorted(self._bindings):
                if binding_id in self._connected:
                    continue
                health = self._adapters[binding_id].connect()
                if health.health not in (HealthState.HEALTHY, HealthState.DEGRADED):
                    raise DeviceHubError(f"Connection failed for {binding_id!r}: {health.reason}")
                self._connection_epochs[binding_id] += 1
                newly_connected.append(binding_id)
                self._connected.append(binding_id)
                self._record("connected", binding_id, health=health.health.value)
        except Exception:
            for binding_id in reversed(newly_connected):
                try:
                    self._adapters[binding_id].close()
                finally:
                    self._connected.remove(binding_id)
                    self._record("connect_rollback", binding_id)
            raise

    def set_mapping(self, binding_id: str, mapping: Any) -> None:
        if binding_id not in self._bindings:
            raise DeviceHubError(f"Unknown binding {binding_id!r}.")
        previous = self._mappings.get(binding_id)
        if previous is not None and mapping.revision <= previous.revision:
            raise DeviceHubError("Mapping revisions must increase.")
        if mapping.reset_epoch != self._reset_epoch:
            raise DeviceHubError("Mapping reset epoch does not match the hub.")
        if mapping.connection_epoch != self._connection_epochs[binding_id]:
            raise DeviceHubError("Mapping connection epoch does not match the hub.")
        self._mappings[binding_id] = mapping
        self._record("mapping", binding_id, revision=mapping.revision, healthy=mapping.healthy)

    def update(self, context: StepContext) -> tuple[dict[str, Any], ...]:
        if self._closed:
            return ()
        if context.reset_epoch != self._reset_epoch:
            raise DeviceHubError("StepContext reset epoch does not match the hub.")
        accepted: list[tuple[tuple[Any, ...], dict[str, Any]]] = []
        for binding_id in sorted(self._connected):
            binding = self._bindings[binding_id]
            adapter = self._adapters[binding_id]
            try:
                polled = tuple(adapter.poll(context))
            except Exception as exc:
                reason = "disconnected" if type(exc).__name__ == "SimulatedDeviceDisconnected" else "adapter_exception"
                self._record("adapter_exception", binding_id, reason=type(exc).__name__)
                self._handle_loss(binding_id, reason)
                continue
            for sample in polled:
                self._ingress_sequence += 1
                reason = self._validate_sample(binding, sample)
                if reason:
                    self._record("sample_rejected", binding_id, reason=reason)
                    continue
                queue = self._queues[binding_id]
                if len(queue) >= binding.queue_capacity:
                    if binding.overflow_policy is not OverflowPolicy.DROP_NEWEST:
                        raise DeviceHubError("Unsupported overflow policy.")
                    self._record("overflow", binding_id, policy=binding.overflow_policy.value)
                    continue
                order_key = (sample.source_timestamp_ns, sample.adapter_sequence)
                self._last_order[(binding_id, sample.channel_id)] = order_key
                mapped = map_timestamp(
                    sample.source_timestamp_ns,
                    sample.host_receive_monotonic_ns,
                    self._mappings.get(binding_id),
                    connection_epoch=sample.connection_epoch,
                    reset_epoch=sample.reset_epoch,
                    expected_revision=sample.mapping_revision,
                )
                record = {
                    "event_type": "sample",
                    "binding_id": binding_id,
                    "channel_id": sample.channel_id,
                    "unit": sample.unit,
                    "value": sample.value,
                    "source_timestamp_ns": sample.source_timestamp_ns,
                    "host_receive_monotonic_ns": sample.host_receive_monotonic_ns,
                    "mapped_timestamp_ns": mapped.mapped_timestamp_ns,
                    "mapping_revision": mapped.mapping_revision,
                    "mapping_uncertainty_ns": mapped.uncertainty_ns,
                    "mapping_valid": mapped.valid,
                    "mapping_reason": mapped.reason,
                    "simulation_step": context.step,
                    "simulation_time_ns": context.simulation_time_ns,
                    "phase": context.phase.value,
                    "reset_epoch": sample.reset_epoch,
                    "connection_epoch": sample.connection_epoch,
                    "adapter_sequence": sample.adapter_sequence,
                    "ingress_sequence": self._ingress_sequence,
                }
                queue.append(record)
                key = (sample.reset_epoch, sample.connection_epoch, sample.source_timestamp_ns, sample.channel_id, sample.adapter_sequence, self._ingress_sequence)
                accepted.append((key, record))
        accepted.sort(key=lambda item: item[0])
        return tuple(record for _, record in accepted)

    def _validate_sample(self, binding: ExplicitBinding, sample: DeviceSample) -> Optional[str]:
        if not isinstance(sample, DeviceSample):
            return "invalid_sample_type"
        if sample.binding_id != binding.binding_id:
            return "binding_mismatch"
        if sample.reset_epoch != self._reset_epoch:
            return "reset_epoch_mismatch"
        if sample.connection_epoch != self._connection_epochs[binding.binding_id]:
            return "connection_epoch_mismatch"
        channels = {item.channel_id: item.unit for item in binding.descriptor.channels}
        if sample.channel_id not in channels:
            return "invalid_channel"
        if sample.unit != channels[sample.channel_id]:
            return "invalid_unit"
        previous = self._last_order.get((binding.binding_id, sample.channel_id))
        current = (sample.source_timestamp_ns, sample.adapter_sequence)
        if previous is not None:
            if current == previous:
                return "duplicate"
            if current < previous:
                return "out_of_order"
        return None

    def _handle_loss(self, binding_id: str, reason: str) -> None:
        if binding_id in self._lost_once:
            return
        self._lost_once.add(binding_id)
        binding = self._bindings[binding_id]
        self._record("device_loss", binding_id, reason=reason, policy=binding.loss_policy.value)
        if binding.loss_policy is LossPolicy.ABORT and self._loss_sink is not None:
            self._loss_sink(binding_id)

    def mark_lost(self, binding_id: str, reason: str = "disconnected") -> None:
        if binding_id not in self._bindings:
            raise DeviceHubError(f"Unknown binding {binding_id!r}.")
        self._handle_loss(binding_id, reason)

    def reconnect(self, binding_id: str, adapter: Optional[DeviceAdapter] = None) -> None:
        if self._closed or binding_id not in self._bindings:
            raise DeviceHubError(f"Unknown or closed binding {binding_id!r}.")
        old = self._adapters[binding_id]
        candidate = adapter or old
        if candidate.descriptor.identity != self._bindings[binding_id].descriptor.identity:
            raise DeviceHubError("Reconnect identity mismatch.")
        if adapter is not None and adapter is not old:
            if any(adapter is value for key, value in self._adapters.items() if key != binding_id):
                raise DeviceHubError("Reconnect adapter is already owned.")
            old.close()
            candidate.configure(self._bindings[binding_id])
            self._adapters[binding_id] = candidate
        health = candidate.connect()
        if health.health not in (HealthState.HEALTHY, HealthState.DEGRADED):
            raise DeviceHubError(f"Reconnect failed for {binding_id!r}: {health.reason}")
        self._connection_epochs[binding_id] += 1
        self._lost_once.discard(binding_id)
        self._mappings.pop(binding_id, None)
        self._queues[binding_id].clear()
        for key in [key for key in self._last_order if key[0] == binding_id]:
            self._last_order.pop(key, None)
        self._record("connected", binding_id, health=health.health.value, reconnect=True)

    def drain(self, binding_id: Optional[str] = None) -> tuple[dict[str, Any], ...]:
        names = [binding_id] if binding_id is not None else sorted(self._queues)
        result = []
        for name in names:
            result.extend(self._queues[name])
            self._queues[name].clear()
        return tuple(result)

    def reset(self) -> None:
        if self._closed:
            return
        self._reset_epoch += 1
        self._mappings.clear()
        self._last_order.clear()
        self._lost_once.clear()
        for queue in self._queues.values():
            queue.clear()
        for binding_id in sorted(self._bindings):
            self._adapters[binding_id].reset(self._reset_epoch)
            self._record("reset", binding_id)

    def close(self) -> None:
        if self._closed:
            return
        self._closed = True
        for binding_id in reversed(self._connected):
            try:
                self._adapters[binding_id].close()
            finally:
                self._record("closed", binding_id)
        self._connected.clear()
        self._adapters.clear()
        self._mappings.clear()
        for queue in self._queues.values():
            queue.clear()


__all__ = ["DeviceHub", "DeviceHubError", "DeviceHubEvent"]
