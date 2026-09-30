"""Deterministic in-process input adapter used only for U1 validation."""
from __future__ import annotations

from dataclasses import dataclass
import random
from typing import Any, Optional

from .device_contracts import (
    DeviceDescriptor,
    DeviceHealth,
    DeviceSample,
    ExplicitBinding,
    HealthState,
    LifecycleState,
    StepContext,
)


@dataclass(frozen=True)
class ScriptedSample:
    release_step: int
    channel_id: str
    unit: str
    source_timestamp_ns: int
    value: Any = None
    fault: Optional[str] = None


class SimulatedDeviceDisconnected(RuntimeError):
    pass


class SimulatedInputAdapter:
    ADAPTER_ID = "simulated.input.v1"
    VERSION = "1.0.0"

    def __init__(self, descriptor: DeviceDescriptor, script=(), *, seed: int = 0) -> None:
        if descriptor.identity.adapter_id != self.ADAPTER_ID:
            raise ValueError("Simulated adapter requires simulated.input.v1 identity.")
        self._descriptor = descriptor
        self._script = tuple(sorted(tuple(script), key=lambda item: (item.release_step, item.source_timestamp_ns, item.channel_id)))
        if any(not isinstance(item, ScriptedSample) for item in self._script):
            raise TypeError("script must contain ScriptedSample values.")
        if isinstance(seed, bool) or not isinstance(seed, int) or seed < 0:
            raise ValueError("seed must be a non-negative integer.")
        self._seed = seed
        self._random = random.Random(seed)
        self._binding: Optional[ExplicitBinding] = None
        self._cursor = 0
        self._sequence = 0
        self._reset_epoch = 0
        self._connection_epoch = 0
        self._connected = False
        self._closed = False

    @property
    def descriptor(self) -> DeviceDescriptor:
        return self._descriptor

    def configure(self, binding: ExplicitBinding) -> None:
        if self._closed:
            raise RuntimeError("adapter is closed.")
        if binding.descriptor != self._descriptor:
            raise ValueError("binding descriptor mismatch.")
        self._binding = binding

    def connect(self) -> DeviceHealth:
        if self._binding is None or self._closed:
            raise RuntimeError("configure before connect.")
        self._connected = True
        self._connection_epoch += 1
        return DeviceHealth(self._binding.binding_id, LifecycleState.CONNECTED, HealthState.HEALTHY, self._connection_epoch, self._reset_epoch, "connected")

    def poll(self, context: StepContext):
        if not self._connected or self._closed:
            return ()
        result = []
        while self._cursor < len(self._script) and self._script[self._cursor].release_step <= context.step:
            item = self._script[self._cursor]
            self._cursor += 1
            if item.fault == "exception":
                raise RuntimeError("scripted_adapter_exception")
            if item.fault == "disconnect":
                self._connected = False
                raise SimulatedDeviceDisconnected("scripted_disconnect")
            self._sequence += 1
            timestamp = item.source_timestamp_ns
            sequence = self._sequence
            reset_epoch = self._reset_epoch
            connection_epoch = self._connection_epoch
            channel = item.channel_id
            unit = item.unit
            if item.fault == "duplicate" and result:
                result.append(result[-1])
                continue
            if item.fault == "out_of_order":
                timestamp -= 1
            elif item.fault == "stale":
                reset_epoch = max(0, reset_epoch - 1)
            elif item.fault == "invalid_channel":
                channel = "invalid.channel"
            elif item.fault == "invalid_unit":
                unit = "invalid.unit"
            value = item.value if item.value is not None else self._random.randrange(0, 2**31)
            result.append(DeviceSample(
                binding_id=self._binding.binding_id,
                channel_id=channel,
                unit=unit,
                value=value,
                source_timestamp_ns=timestamp,
                host_receive_monotonic_ns=context.host_monotonic_ns,
                adapter_sequence=sequence,
                connection_epoch=connection_epoch,
                reset_epoch=reset_epoch,
            ))
        return tuple(result)

    def reset(self, reset_epoch: int) -> None:
        self._reset_epoch = reset_epoch
        self._cursor = 0
        self._sequence = 0
        self._random = random.Random(self._seed)

    def close(self) -> None:
        self._connected = False
        self._closed = True


__all__ = ["ScriptedSample", "SimulatedDeviceDisconnected", "SimulatedInputAdapter"]
