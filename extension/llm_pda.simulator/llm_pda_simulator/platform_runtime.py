"""Pure lifecycle boundary around the current ScenarioManager implementation."""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Any, Callable, ClassVar, Optional

from .runtime_mode import RuntimeMode


class RuntimeState(str, Enum):
    EMPTY = "empty"
    LOADED = "loaded"
    VALIDATED = "validated"
    PREFLIGHTED = "preflighted"
    RESOLVED = "resolved"
    ARMED = "armed"
    RUNNING = "running"
    FINALIZED = "finalized"
    ABORTED = "aborted"
    FAULTED = "faulted"


class CommandRejectedError(RuntimeError):
    """Raised when a lifecycle command is not legal in the current state."""


class UnsupportedCommandError(CommandRejectedError):
    """Raised for deliberately unsupported lifecycle commands."""


@dataclass(frozen=True)
class RuntimeEvent:
    sequence: int
    epoch: int
    command: str
    previous_state: RuntimeState
    state: RuntimeState
    details: tuple[tuple[str, str], ...] = ()

    SCHEMA: ClassVar[str] = "llm_pda_runtime_event_v1"
    VERSION: ClassVar[int] = 1

    def to_dict(self) -> dict[str, Any]:
        return {
            "schema": self.SCHEMA,
            "sequence": self.sequence,
            "epoch": self.epoch,
            "command": self.command,
            "previous_state": self.previous_state.value,
            "state": self.state.value,
            "details": dict(self.details),
        }


@dataclass(frozen=True)
class CommandReceipt:
    command: str
    sequence: int
    epoch: int
    state: RuntimeState

    SCHEMA: ClassVar[str] = "llm_pda_command_receipt_v1"
    VERSION: ClassVar[int] = 1

    def to_dict(self) -> dict[str, Any]:
        return {
            "schema": self.SCHEMA,
            "command": self.command,
            "sequence": self.sequence,
            "epoch": self.epoch,
            "state": self.state.value,
        }


@dataclass(frozen=True)
class RuntimeStatus:
    state: RuntimeState
    epoch: int
    event_sequence: int
    plan_digest: Optional[str]
    runtime_mode: Optional[RuntimeMode]
    manager_attached: bool
    closed: bool

    SCHEMA: ClassVar[str] = "llm_pda_runtime_status_v2"
    VERSION: ClassVar[int] = 2

    def to_dict(self) -> dict[str, Any]:
        return {
            "schema": self.SCHEMA,
            "state": self.state.value,
            "epoch": self.epoch,
            "event_sequence": self.event_sequence,
            "plan_digest": self.plan_digest,
            "runtime_mode": self.runtime_mode.value if self.runtime_mode else None,
            "manager_attached": self.manager_attached,
            "closed": self.closed,
        }


def _default_manager_factory(stage: Any) -> Any:
    # Kept lazy so importing this boundary offline never imports Kit/Omniverse.
    from .scenario_manager import ScenarioManager

    return ScenarioManager(stage)


class PlatformRuntime:
    """Own one compatibility manager and enforce the F2 lifecycle state machine."""

    def __init__(
        self,
        stage: Any = None,
        *,
        manager_factory: Optional[Callable[[Any], Any]] = None,
    ) -> None:
        self._state = RuntimeState.EMPTY
        self._epoch = 0
        self._events: list[RuntimeEvent] = []
        self._plan_digest: Optional[str] = None
        self._runtime_mode: Optional[RuntimeMode] = None
        self._closed = False
        self._manager = None
        if stage is not None:
            factory = manager_factory or _default_manager_factory
            self._manager = factory(stage)

    @classmethod
    def for_stage(
        cls,
        stage: Any,
        *,
        manager_factory: Optional[Callable[[Any], Any]] = None,
    ) -> "PlatformRuntime":
        if stage is None:
            raise RuntimeError("No USD stage is currently open.")
        return cls(stage, manager_factory=manager_factory)

    def _require_open(self) -> None:
        if self._closed:
            raise CommandRejectedError("PlatformRuntime is shut down.")

    def _require_manager(self) -> Any:
        self._require_open()
        if self._manager is None:
            raise CommandRejectedError("This command requires an attached runtime manager.")
        return self._manager

    def _accept(
        self,
        command: str,
        state: RuntimeState,
        *,
        details: tuple[tuple[str, str], ...] = (),
    ) -> CommandReceipt:
        previous = self._state
        self._state = state
        event = RuntimeEvent(
            sequence=len(self._events) + 1,
            epoch=self._epoch,
            command=command,
            previous_state=previous,
            state=state,
            details=tuple(sorted(details)),
        )
        self._events.append(event)
        return CommandReceipt(command, event.sequence, self._epoch, state)

    def _require_state(self, command: str, allowed: tuple[RuntimeState, ...]) -> None:
        self._require_open()
        if self._state not in allowed:
            names = ", ".join(state.value for state in allowed)
            raise CommandRejectedError(
                f"{command} is not legal from {self._state.value}; expected: {names}."
            )

    def load(self) -> CommandReceipt:
        self._require_state(
            "load", (RuntimeState.EMPTY, RuntimeState.FINALIZED, RuntimeState.ABORTED)
        )
        self._plan_digest = None
        self._runtime_mode = None
        return self._accept("load", RuntimeState.LOADED)

    def select_runtime_mode(self, runtime_mode: RuntimeMode | str) -> RuntimeMode:
        self._require_open()
        if self._state in (
            RuntimeState.RESOLVED,
            RuntimeState.ARMED,
            RuntimeState.RUNNING,
            RuntimeState.FAULTED,
        ):
            raise CommandRejectedError(
                f"runtime mode is frozen while the runtime is {self._state.value}."
            )
        try:
            mode = RuntimeMode.parse(runtime_mode)
        except ValueError as exc:
            raise CommandRejectedError(str(exc)) from exc
        self._runtime_mode = mode
        return mode

    def validate(self) -> CommandReceipt:
        self._require_state("validate", (RuntimeState.LOADED,))
        return self._accept("validate", RuntimeState.VALIDATED)

    def preflight(self) -> CommandReceipt:
        self._require_state("preflight", (RuntimeState.VALIDATED,))
        return self._accept("preflight", RuntimeState.PREFLIGHTED)

    def resolve(self, plan_digest: str, runtime_mode: RuntimeMode | str) -> CommandReceipt:
        self._require_state("resolve", (RuntimeState.PREFLIGHTED,))
        try:
            mode = RuntimeMode.parse(runtime_mode)
        except ValueError as exc:
            raise CommandRejectedError(str(exc)) from exc
        if self._runtime_mode is None:
            raise CommandRejectedError("Select an explicit runtime mode before resolution.")
        if mode != self._runtime_mode:
            raise CommandRejectedError("Resolved plan mode does not match the selected runtime mode.")
        self._plan_digest = str(plan_digest)
        return self._accept(
            "resolve",
            RuntimeState.RESOLVED,
            details=(("plan_digest", self._plan_digest), ("runtime_mode", mode.value)),
        )

    def arm(
        self,
        plan_digest: str,
        *,
        runtime_mode: RuntimeMode | str,
        raw_scenario: Any = None,
        raw_condition: Any = None,
        device_plan: Any = None,
    ) -> CommandReceipt:
        self._require_state("arm", (RuntimeState.RESOLVED,))
        if plan_digest != self._plan_digest:
            raise CommandRejectedError("arm requires the exact resolved plan digest.")
        try:
            mode = RuntimeMode.parse(runtime_mode)
        except ValueError as exc:
            raise CommandRejectedError(str(exc)) from exc
        if mode != self._runtime_mode:
            raise CommandRejectedError("arm requires the exact resolved runtime mode.")
        if (raw_scenario is None) != (raw_condition is None):
            raise CommandRejectedError(
                "arm requires both scenario and condition snapshots together."
            )
        if self._manager is not None and raw_scenario is not None:
            prepare_kwargs = {"runtime_mode": mode}
            if device_plan is not None:
                prepare_kwargs["device_plan"] = device_plan
            result = self._manager.prepare_trial(
                raw_scenario, raw_condition, **prepare_kwargs
            )
            if not result[0]:
                raise CommandRejectedError(
                    "The compatibility manager rejected the resolved trial plan: "
                    + "; ".join(str(value) for value in result[1])
                )
        return self._accept(
            "arm",
            RuntimeState.ARMED,
            details=(("plan_digest", str(plan_digest)), ("runtime_mode", mode.value)),
        )

    def start(self, experiment_context: Optional[dict[str, Any]] = None) -> CommandReceipt:
        self._require_state("start", (RuntimeState.ARMED,))
        manager = self._require_manager()
        try:
            manager.run(experiment_context=experiment_context)
        except Exception:
            self._accept("start_fault", RuntimeState.FAULTED)
            raise
        return self._accept("start", RuntimeState.RUNNING)

    def configure_devices(self, bindings, adapters, *, mappings=None, host_clock=None) -> None:
        """Configure the manager-owned U1 hub before runtime resolution/arming."""
        self._require_state(
            "configure_devices",
            (RuntimeState.EMPTY, RuntimeState.LOADED, RuntimeState.VALIDATED, RuntimeState.PREFLIGHTED),
        )
        manager = self._require_manager()
        manager.configure_device_hub(
            bindings, adapters, mappings=mappings, host_clock=host_clock
        )

    def pause(self) -> None:
        self._require_open()
        raise UnsupportedCommandError(
            "pause is unsupported; no trial-time or timeline semantics are approved."
        )

    def reset(self) -> tuple[Any, CommandReceipt]:
        self._require_state(
            "reset",
            (
                RuntimeState.ARMED,
                RuntimeState.RUNNING,
                RuntimeState.FINALIZED,
                RuntimeState.ABORTED,
                RuntimeState.FAULTED,
            ),
        )
        manager = self._require_manager()
        result = manager.reset_trial()
        if result is False:
            raise CommandRejectedError("The compatibility manager rejected reset.")
        self._epoch += 1
        return result, self._accept("reset", RuntimeState.ARMED)

    def abort(self) -> CommandReceipt:
        self._require_state(
            "abort",
            (RuntimeState.ARMED, RuntimeState.RUNNING, RuntimeState.FINALIZED),
        )
        self._require_manager().abort_trial()
        return self._accept("abort", RuntimeState.ABORTED)

    def finalize(self, **kwargs: Any) -> CommandReceipt:
        self._require_state("finalize", (RuntimeState.RUNNING,))
        self._require_manager().complete_trial(**kwargs)
        return self._accept("finalize", RuntimeState.FINALIZED)

    def compatibility_prepare(
        self,
        raw_scenario: Any,
        raw_condition: Any = None,
        *,
        runtime_mode: RuntimeMode | str = RuntimeMode.PARTICIPANT,
        warning_execution_mode: str = "PREPARED",
    ) -> Any:
        manager = self._require_manager()
        mode = RuntimeMode.parse(runtime_mode)
        if self._state == RuntimeState.RUNNING and mode != self._runtime_mode:
            raise CommandRejectedError("runtime mode cannot change while a trial is running.")
        self._runtime_mode = mode
        if warning_execution_mode == "PREPARED":
            result = manager.prepare_trial(raw_scenario, raw_condition, runtime_mode=mode)
        else:
            result = manager.prepare_trial(raw_scenario, raw_condition, runtime_mode=mode,
                                           warning_execution_mode=warning_execution_mode)
        if result[0]:
            self._plan_digest = None
            self._accept("compatibility_prepare", RuntimeState.ARMED)
        return result

    def compatibility_load_personalization_context(self, raw_context: Any) -> str:
        self._require_state("load_personalization_context", (RuntimeState.ARMED, RuntimeState.FINALIZED, RuntimeState.ABORTED))
        return self._require_manager().load_personalization_context(raw_context)

    def compatibility_start(self, experiment_context: Optional[dict[str, Any]] = None) -> Any:
        self._require_state("start", (RuntimeState.ARMED,))
        manager = self._require_manager()
        try:
            result = manager.run(experiment_context=experiment_context)
        except Exception:
            self._accept("start_fault", RuntimeState.FAULTED)
            raise
        self._accept("compatibility_start", RuntimeState.RUNNING)
        return result

    def compatibility_reset(self) -> Any:
        result, _ = self.reset()
        return result

    def compatibility_abort(self) -> Any:
        manager = self._require_manager()
        result = manager.abort_trial()
        self._accept("compatibility_abort", RuntimeState.ABORTED)
        return result

    def compatibility_finalize(self, **kwargs: Any) -> Any:
        manager = self._require_manager()
        result = manager.complete_trial(**kwargs)
        self._accept("compatibility_finalize", RuntimeState.FINALIZED)
        return result

    def compatibility_validate_condition(self, raw_condition: Any) -> Any:
        return self._require_manager().validate_condition(raw_condition)

    def compatibility_preview_condition(self, raw_condition: Any) -> Any:
        return self._require_manager().preview_condition(raw_condition)

    def compatibility_clear_hmi(self) -> Any:
        return self._require_manager().clear_hmi()

    def compatibility_trial_status(self) -> Any:
        return self._require_manager().trial_status()

    def compatibility_is_applied(self) -> bool:
        return bool(self._require_manager().is_applied)

    def compatibility_active_scenario(self) -> Any:
        return self._require_manager().active_scenario

    def compatibility_invalidate_prepared_trial(self) -> None:
        self._require_manager().is_applied = False

    def status(self) -> RuntimeStatus:
        return RuntimeStatus(
            state=self._state,
            epoch=self._epoch,
            event_sequence=len(self._events),
            plan_digest=self._plan_digest,
            runtime_mode=self._runtime_mode,
            manager_attached=self._manager is not None,
            closed=self._closed,
        )

    def events(self) -> tuple[RuntimeEvent, ...]:
        return tuple(self._events)

    def shutdown(self) -> None:
        if self._closed:
            return
        self._closed = True
        manager = self._manager
        self._manager = None
        if manager is not None:
            manager.shutdown()


__all__ = [
    "CommandReceipt",
    "CommandRejectedError",
    "PlatformRuntime",
    "RuntimeEvent",
    "RuntimeMode",
    "RuntimeState",
    "RuntimeStatus",
    "UnsupportedCommandError",
]
