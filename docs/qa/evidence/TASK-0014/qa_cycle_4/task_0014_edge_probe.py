"""Independent real-Kit acceptance and adversarial probe for TASK-0014."""
from __future__ import annotations

import asyncio
import json
import os
import traceback
from datetime import datetime, timezone
from pathlib import Path

import carb
import carb.settings
import omni.kit.app
import omni.timeline
import omni.usd


EXTENSION_ID = "llm_pda.simulator-0.8.0"
RUN_START = "LLM_PDA_TASK0014 RUN_START"
RUN_END = "LLM_PDA_TASK0014 RUN_END"


class ProbeFailure(RuntimeError):
    pass


def utc_now():
    return datetime.now(timezone.utc).isoformat()


def jsonable(value):
    if value is None or isinstance(value, (str, int, float, bool)):
        return value
    if isinstance(value, dict):
        return {str(k): jsonable(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [jsonable(v) for v in value]
    if hasattr(value, "to_dict"):
        return jsonable(value.to_dict())
    if hasattr(value, "value"):
        return jsonable(value.value)
    return str(value)


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(jsonable(value), indent=2, sort_keys=True), encoding="utf-8")
    os.replace(tmp, path)


def check(evidence, name, condition, expected, observed):
    evidence["checks"].append({
        "name": name,
        "status": "PASS" if condition else "FAIL",
        "expected": jsonable(expected),
        "observed": jsonable(observed),
        "timestamp_utc": utc_now(),
    })
    if not condition:
        raise ProbeFailure(f"{name}: expected={expected!r}, observed={observed!r}")


async def updates(count=3):
    app = omni.kit.app.get_app()
    for _ in range(count):
        await app.next_update_async()


def load_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def event_payload(path):
    return load_json(path)


def positions(manager):
    return {
        name: list(manager.world_adapter.read_actor(name).position_units)
        for name in sorted(manager.traffic)
        if manager.is_traffic_enabled(name)
    }


def close_manager(manager):
    if manager is None:
        return
    manager.shutdown()


def make_device(c, s, *, device_id, binding_id, policy, script, capacity=8, identity_char="a"):
    descriptor = c.DeviceDescriptor(
        c.DeviceIdentity(device_id, s.SimulatedInputAdapter.ADAPTER_ID, "sim", identity_char * 64),
        s.SimulatedInputAdapter.VERSION,
        c.Direction.INPUT,
        (c.ChannelDescriptor("x", "u"),),
        supported_loss_policies=(policy,),
        maximum_rate_hz=1000,
        minimum_latency_ns=0,
    )
    binding = c.ExplicitBinding(binding_id, f"cap.{binding_id}", descriptor, None, policy, capacity)
    return descriptor, binding, s.SimulatedInputAdapter(descriptor, script, seed=17)


def mapping(c, *, reset_epoch, connection_epoch, revision=1):
    return c.ClockMapping(
        c.ClockDomain.DEVICE,
        c.ClockDomain.SIMULATION,
        100,
        1_000,
        1,
        1,
        revision,
        connection_epoch,
        reset_epoch,
        0,
        10_000,
        0,
        3,
        0,
    )


async def new_manager(repo_root, data_root):
    from llm_pda_simulator import experiment_logger
    from llm_pda_simulator.scenario_manager import ScenarioManager

    experiment_logger.EXPERIMENT_DIR = data_root
    stage = omni.usd.get_context().get_stage()
    if stage is None:
        raise ProbeFailure("stage missing while constructing ScenarioManager")
    return ScenarioManager(stage)


async def tier3(evidence, repo_root, run_id):
    from llm_pda_simulator import device_contracts as c
    from llm_pda_simulator import simulated_device_adapter as s
    from llm_pda_simulator.device_hub import DeviceHub, DeviceHubError
    from llm_pda_simulator.runtime_mode import RuntimeMode

    scenario = load_json(repo_root / "scenarios" / "m8_condition_demo.json")
    ego_scenario = load_json(repo_root / "scenarios" / "ego_automation_test.json")
    condition = load_json(repo_root / "conditions" / "no_warning_control.json")
    data_root = Path(evidence["evidence_path"]).parent / "trial_data"
    managers = []
    timeline = omni.timeline.get_timeline_interface()
    try:
        manager = await new_manager(repo_root, data_root)
        managers.append(manager)
        ownership = {
            "manager_subscription": manager._subscription is not None,
            "hub_type": type(manager.device_hub).__name__,
            "hub_has_subscription": hasattr(manager.device_hub, "_subscription"),
            "hub_has_thread": hasattr(manager.device_hub, "_thread"),
        }
        check(evidence, "one_device_hub_no_new_subscription", ownership == {
            "manager_subscription": True,
            "hub_type": "DeviceHub",
            "hub_has_subscription": False,
            "hub_has_thread": False,
        }, "one manager subscription and callback-free DeviceHub", ownership)

        prepared = manager.prepare_trial(scenario, condition, runtime_mode=RuntimeMode.PARTICIPANT)
        check(evidence, "legacy_participant_prepare", bool(prepared[0]), True, prepared)
        initial = positions(manager)
        manager.run({
            "participant_id": "QA_TASK0014",
            "session_id": run_id,
            "condition_id": "no_warning_control",
            "trial_number": 1,
        })
        await updates(45)
        moved = positions(manager)
        deltas = {name: moved[name][2] - initial[name][2] for name in initial}
        status = manager.trial_status()
        legacy_ok = (
            status["runtime_mode"] == "PARTICIPANT"
            and status["automation_active"]
            and status["condition_id"] == "no_warning_control"
            and manager.device_hub.binding_provenance() == ()
            and len(deltas) == 5
            and all(delta > 0 for delta in deltas.values())
        )
        check(evidence, "legacy_participant_f1_f4_runtime_parity", legacy_ok,
              "Participant automation, five legacy actors moving, no device binding", {
                  "status": status, "traffic_delta_units": deltas,
                  "device_bindings": manager.device_hub.binding_provenance(),
              })
        manager.trigger_tor(manager.simulation_time, release_automation=True, reason="qa_tor")
        await updates(1)
        tor_status = manager.trial_status()
        tor_hmi = tor_status["hmi"]
        tor_warning = tor_hmi.get("last_warning") or {}
        check(evidence, "legacy_tor_manual_no_warning_parity",
              (not tor_status["automation_active"] and tor_status["state"] == "MANUAL_DRIVING"
               and tor_warning.get("presented") is False
               and tor_warning.get("modalities") == []),
              "TOR releases to MANUAL and no-warning condition stays silent", tor_status)
        before_reset_epoch = manager.device_hub.reset_epoch
        reset_result = manager.reset_trial()
        reset_positions = positions(manager)
        reset_error = {
            name: [reset_positions[name][i] - initial[name][i] for i in range(3)]
            for name in initial
        }
        reset_event_path = manager.logger.last_saved_events
        reset_payload = event_payload(reset_event_path)
        reset_ok = (
            reset_result is True
            and manager.device_hub.reset_epoch == before_reset_epoch + 1
            and manager.device_hub.drain() == ()
            and not manager.logger.active
            and reset_payload["final_state"] == "ABORTED"
            and reset_payload["final_reason"] == "researcher_reset_trial"
            and all(abs(v) <= 0.01 for values in reset_error.values() for v in values)
        )
        check(evidence, "reset_while_logging_deterministic_cleanup", reset_ok,
              "old log finalized, one reset epoch, empty hub, exact traffic reset", {
                  "reset_result": reset_result,
                  "before_epoch": before_reset_epoch,
                  "after_epoch": manager.device_hub.reset_epoch,
                  "reset_error_units": reset_error,
                  "events_path": str(reset_event_path),
                  "final_state": reset_payload.get("final_state"),
                  "final_reason": reset_payload.get("final_reason"),
              })
        close_manager(manager)
        managers.remove(manager)
        await updates(2)

        # Deterministic mapped sample, complete/finalize, reset, and repeat.
        manager = await new_manager(repo_root, data_root)
        managers.append(manager)
        script = (s.ScriptedSample(1, "x", "u", 100),)
        _, binding, adapter = make_device(
            c, s, device_id="sim.required", binding_id="required", policy=c.LossPolicy.ABORT,
            script=script,
        )
        manager.configure_device_hub((binding,), {"required": adapter}, host_clock=lambda: 5_000)
        prepared = manager.prepare_trial(ego_scenario, condition, runtime_mode=RuntimeMode.VALIDATION)
        check(evidence, "validation_device_prepare", bool(prepared[0]), True, prepared)
        sample_runs = []
        event_paths = []
        for trial_number in (2, 3):
            manager.run({
                "participant_id": "QA_TASK0014",
                "session_id": run_id,
                "condition_id": "no_warning_control",
                "trial_number": trial_number,
            })
            manager.device_hub.set_mapping(
                "required", mapping(c, reset_epoch=manager.device_hub.reset_epoch, connection_epoch=1)
            )
            await updates(3)
            sample_events = [item for item in manager.logger._events if item["event_type"] == "sample"]
            check(evidence, f"validation_sample_present_run_{trial_number}", len(sample_events) == 1,
                  1, sample_events)
            sample_runs.append(sample_events[0]["details"])
            manager.complete_trial(stop_timeline=False, reason="qa_complete")
            await updates(1)
            timeline.stop()
            await updates(1)
            event_paths.append(str(manager.logger.last_saved_events))
        deterministic_ok = (
            sample_runs[0]["value"] == sample_runs[1]["value"]
            and sample_runs[0]["source_timestamp_ns"] == sample_runs[1]["source_timestamp_ns"] == 100
            and all(item["mapped_timestamp_ns"] == 1_000 for item in sample_runs)
            and all(item["mapping_valid"] is True for item in sample_runs)
            and all(item["phase"] == "post_scenario_update_pre_log" for item in sample_runs)
            and event_paths[0] != event_paths[1]
        )
        check(evidence, "deterministic_simulated_run_reset_mapping_and_nonoverwrite", deterministic_ok,
              "identical seeded sample/mapping after reset and unique finalized paths", {
                  "samples": sample_runs, "event_paths": event_paths,
                  "hub_reset_epoch": manager.device_hub.reset_epoch,
              })
        close_manager(manager)
        managers.remove(manager)
        await updates(2)

        # Required loss must abort exactly once and preserve provenance.
        manager = await new_manager(repo_root, data_root)
        managers.append(manager)
        _, binding, adapter = make_device(
            c, s, device_id="sim.loss.required", binding_id="loss.required",
            policy=c.LossPolicy.ABORT,
            script=(s.ScriptedSample(1, "x", "u", 100, value=1),
                    s.ScriptedSample(2, "x", "u", 101, fault="disconnect")),
        )
        manager.configure_device_hub((binding,), {binding.binding_id: adapter}, host_clock=lambda: 9_000)
        prepared = manager.prepare_trial(ego_scenario, condition, runtime_mode=RuntimeMode.VALIDATION)
        check(evidence, "required_loss_prepare", bool(prepared[0]), True, prepared)
        manager.run({"participant_id":"QA_TASK0014","session_id":run_id,
                     "condition_id":"no_warning_control","trial_number":4})
        await updates(5)
        manager.device_hub.mark_lost(binding.binding_id)
        manager.device_hub.mark_lost(binding.binding_id)
        event_types = [item.event_type for item in manager.device_hub.events()]
        loss_payload = event_payload(manager.logger.last_saved_events)
        aborted_transitions = [item for item in manager.trial_state.history if str(item.get("state")) == "ABORTED"]
        required_ok = (
            not manager.logger.active and not timeline.is_playing()
            and event_types.count("device_loss") == 1
            and event_types.count("adapter_exception") == 1
            and len(aborted_transitions) == 1
            and loss_payload["final_state"] == "ABORTED"
        )
        check(evidence, "required_device_loss_aborts_once", required_ok,
              "one loss, one adapter exception, one ABORT transition/finalization", {
                  "hub_event_types": event_types,
                  "aborted_transitions": aborted_transitions,
                  "events_path": str(manager.logger.last_saved_events),
                  "final_state": loss_payload.get("final_state"),
              })
        close_manager(manager)
        managers.remove(manager)
        await updates(2)

        # Optional loss continues degraded and remains observable.
        manager = await new_manager(repo_root, data_root)
        managers.append(manager)
        _, binding, adapter = make_device(
            c, s, device_id="sim.loss.optional", binding_id="loss.optional",
            policy=c.LossPolicy.CONTINUE_DEGRADED,
            script=(s.ScriptedSample(1, "x", "u", 100, fault="disconnect"),),
        )
        manager.configure_device_hub((binding,), {binding.binding_id: adapter}, host_clock=lambda: 10_000)
        prepared = manager.prepare_trial(ego_scenario, condition, runtime_mode=RuntimeMode.VALIDATION)
        check(evidence, "optional_loss_prepare", bool(prepared[0]), True, prepared)
        manager.run({"participant_id":"QA_TASK0014","session_id":run_id,
                     "condition_id":"no_warning_control","trial_number":5})
        await updates(4)
        optional_events = [item.event_type for item in manager.device_hub.events()]
        optional_ok = (
            timeline.is_playing() and manager.logger.active
            and str(manager.trial_state.state) != "ABORTED"
            and optional_events.count("device_loss") == 1
        )
        check(evidence, "optional_loss_continue_degraded", optional_ok,
              "trial remains active with one observable loss", {
                  "timeline_playing": timeline.is_playing(), "logger_active": manager.logger.active,
                  "state": manager.trial_state.state, "hub_event_types": optional_events,
              })
        manager.abort_trial()
        manager.shutdown()
        await updates(5)
        first_shutdown = {
            "subscription": manager._subscription,
            "hub_closed": manager.device_hub.closed,
            "logger_active": manager.logger.active,
        }
        manager.shutdown()
        await updates(5)
        second_shutdown = {
            "subscription": manager._subscription,
            "hub_closed": manager.device_hub.closed,
            "logger_active": manager.logger.active,
        }
        check(evidence, "repeated_manager_shutdown_cleanup",
              first_shutdown == second_shutdown == {
                  "subscription": None, "hub_closed": True, "logger_active": False,
              },
              "stable released subscription, closed hub, inactive logger", {
                  "first": first_shutdown, "second": second_shutdown,
              })
        managers.remove(manager)
        await updates(3)

        # Reconnect advances identity-bound epoch and rejects mismatched identity.
        _, binding, adapter = make_device(
            c, s, device_id="sim.reconnect", binding_id="reconnect", policy=c.LossPolicy.ABORT,
            script=(),
        )
        hub = DeviceHub((binding,), {binding.binding_id: adapter})
        hub.connect()
        hub.mark_lost(binding.binding_id)
        hub.reconnect(binding.binding_id)
        connected_epochs = [item.connection_epoch for item in hub.events() if item.event_type == "connected"]
        other_descriptor, _, _ = make_device(
            c, s, device_id="sim.other", binding_id="other", policy=c.LossPolicy.ABORT,
            script=(), identity_char="b",
        )
        mismatch = None
        try:
            hub.reconnect(binding.binding_id, s.SimulatedInputAdapter(other_descriptor))
        except DeviceHubError as exc:
            mismatch = str(exc)
        hub.close(); hub.close()
        check(evidence, "reconnect_identity_and_shutdown", connected_epochs == [1, 2]
              and mismatch == "Reconnect identity mismatch." and hub.closed,
              "epochs [1,2], identity mismatch rejected, idempotent close", {
                  "connected_epochs": connected_epochs, "mismatch": mismatch, "closed": hub.closed,
              })

        # Extension lifecycle after all manager-owned callbacks have been released.
        app = omni.kit.app.get_app()
        ext = app.get_extension_manager()
        disable_result = ext.set_extension_enabled_immediate(EXTENSION_ID, False)
        await updates(3)
        disabled_state = not bool(ext.is_extension_enabled(EXTENSION_ID))
        reenable_result = ext.set_extension_enabled_immediate(EXTENSION_ID, True)
        await updates(3)
        reenabled_state = bool(ext.is_extension_enabled(EXTENSION_ID))
        check(evidence, "extension_reenable_after_manager_cleanup",
              disabled_state and reenabled_state,
              "disable and re-enable succeed after subscriptions/hubs close", {
                  "disabled_return": disable_result, "disabled_state": disabled_state,
                  "reenabled_return": reenable_result, "reenabled_state": reenabled_state,
              })
    finally:
        timeline.stop()
        for manager in reversed(managers):
            close_manager(manager)
        await updates(10)


async def tier4(evidence, repo_root, run_id):
    from llm_pda_simulator import device_contracts as c
    from llm_pda_simulator import simulated_device_adapter as s
    from llm_pda_simulator.device_hub import DeviceHub, DeviceHubError
    from llm_pda_simulator.experiment_logger import ExperimentLogger
    from llm_pda_simulator.platform_runtime import CommandRejectedError, PlatformRuntime
    from llm_pda_simulator.runtime_mode import RuntimeMode

    # Malformed identifiers/numbers and secret-like provenance fail closed.
    failures = []
    cases = (
        lambda: c.DeviceIdentity("bad id", s.SimulatedInputAdapter.ADAPTER_ID, "sim", "a" * 64),
        lambda: c.StepContext(True, 0, 0, "validation", 0),
        lambda: c.ExplicitBinding("b", "cap", object(), None, c.LossPolicy.ABORT, 0),
        lambda: ExperimentLogger._redact_device_payload({"api_token": "redacted-value"}),
    )
    for case in cases:
        try:
            case()
        except (ValueError, TypeError) as exc:
            failures.append(type(exc).__name__)
    check(evidence, "malformed_and_secret_values_fail_closed", len(failures) == len(cases),
          len(cases), failures)

    # Forged plan digest is rejected before arm side effects.
    class FakeManager:
        def prepare_trial(self, *args, **kwargs): return (True, [], [], {})
        def shutdown(self): pass
    runtime = PlatformRuntime.for_stage(object(), manager_factory=lambda stage: FakeManager())
    runtime.load(); runtime.select_runtime_mode(RuntimeMode.VALIDATION)
    runtime.validate(); runtime.preflight(); runtime.resolve("a" * 64, RuntimeMode.VALIDATION)
    forged = None
    try:
        runtime.arm("b" * 64, runtime_mode=RuntimeMode.VALIDATION)
    except CommandRejectedError as exc:
        forged = str(exc)
    runtime.shutdown()
    check(evidence, "forged_plan_digest_rejected", forged == "arm requires the exact resolved plan digest.",
          "exact digest rejection", forged)

    # Local deterministic batch adapter lets QA inject every provenance boundary.
    class BatchAdapter:
        def __init__(self, descriptor, samples=(), *, connect_error=None):
            self._descriptor = descriptor; self.samples = tuple(samples)
            self.binding = None; self.polled = False; self.closed = 0
            self.connect_error = connect_error
        @property
        def descriptor(self): return self._descriptor
        def configure(self, binding): self.binding = binding
        def connect(self):
            if self.connect_error: raise RuntimeError(self.connect_error)
            return c.DeviceHealth(self.binding.binding_id, c.LifecycleState.CONNECTED,
                                  c.HealthState.HEALTHY, 1, 0, "connected")
        def poll(self, context):
            if self.polled: return ()
            self.polled = True; return self.samples
        def reset(self, reset_epoch): self.polled = False
        def close(self): self.closed += 1

    descriptor, binding, _ = make_device(
        c, s, device_id="sim.batch", binding_id="batch", policy=c.LossPolicy.ABORT,
        script=(), capacity=16,
    )
    def sample(ts, seq, channel="x", unit="u", reset=0, conn=1, revision=None):
        return c.DeviceSample("batch", channel, unit, seq, ts, 5_000, seq, conn, reset, revision)
    batch = (
        sample(10, 1), sample(10, 1), sample(9, 2),
        sample(11, 3, channel="invalid.channel"),
        sample(12, 4, unit="invalid.unit"),
        sample(13, 5, reset=99),
        sample(14, 6, revision=2),
    )
    adapter = BatchAdapter(descriptor, batch)
    hub = DeviceHub((binding,), {"batch": adapter})
    hub.connect(); hub.set_mapping("batch", mapping(c, reset_epoch=0, connection_epoch=1))
    records = hub.update(c.StepContext(1, 1, 5_000, "validation", 0))
    rejected = [dict(item.details).get("reason") for item in hub.events() if item.event_type == "sample_rejected"]
    revision_records = [item for item in records if item["source_timestamp_ns"] == 14]
    expected_rejected = {"duplicate", "out_of_order", "invalid_channel", "invalid_unit", "reset_epoch_mismatch"}
    check(evidence, "invalid_order_epoch_and_revision_provenance",
          set(rejected) == expected_rejected and len(revision_records) == 1
          and revision_records[0]["mapping_valid"] is False
          and revision_records[0]["mapping_reason"] == "mapping_revision_mismatch",
          {"rejected": sorted(expected_rejected), "mapping_reason": "mapping_revision_mismatch"},
          {"rejected": rejected, "records": records})
    rollback = None
    try:
        hub.set_mapping("batch", mapping(c, reset_epoch=0, connection_epoch=1, revision=1))
    except DeviceHubError as exc:
        rollback = str(exc)
    check(evidence, "mapping_revision_rollback_rejected", rollback == "Mapping revisions must increase.",
          "Mapping revisions must increase.", rollback)
    hub.close()

    # Unmapped samples retain raw times and explicitly null mapped claims.
    descriptor, binding, _ = make_device(
        c, s, device_id="sim.unmapped", binding_id="unmapped", policy=c.LossPolicy.ABORT,
        script=(),
    )
    unmapped_sample = c.DeviceSample("unmapped", "x", "u", 7, 123, 456, 1, 1, 0)
    adapter = BatchAdapter(descriptor, (unmapped_sample,))
    hub = DeviceHub((binding,), {"unmapped": adapter})
    hub.connect(); unmapped = hub.update(c.StepContext(1, 9, 456, "validation", 0))[0]
    check(evidence, "unmapped_time_never_fabricated",
          unmapped["source_timestamp_ns"] == 123 and unmapped["host_receive_monotonic_ns"] == 456
          and unmapped["mapped_timestamp_ns"] is None and not unmapped["mapping_valid"]
          and unmapped["mapping_reason"] == "mapping_unavailable",
          "raw times retained and mapped values null", unmapped)
    hub.close()

    # Bounded burst has stable DROP_NEWEST counts and deterministic retained values across reset.
    burst_script = tuple(s.ScriptedSample(1, "x", "u", n, value=n) for n in range(1, 129))
    _, binding, adapter = make_device(
        c, s, device_id="sim.burst", binding_id="burst", policy=c.LossPolicy.ABORT,
        script=burst_script, capacity=8,
    )
    hub = DeviceHub((binding,), {"burst": adapter})
    hub.connect()
    first = hub.update(c.StepContext(1, 1, 1, "validation", 0)); first_drain = hub.drain()
    first_overflow = len([item for item in hub.events() if item.event_type == "overflow"])
    hub.reset()
    second = hub.update(c.StepContext(1, 1, 1, "validation", 1)); second_drain = hub.drain()
    second_overflow_total = len([item for item in hub.events() if item.event_type == "overflow"])
    burst_ok = (
        len(first) == len(first_drain) == len(second) == len(second_drain) == 8
        and first_overflow == 120 and second_overflow_total - first_overflow == 120
        and [item["value"] for item in first] == [item["value"] for item in second] == list(range(1, 9))
    )
    check(evidence, "bounded_maximum_burst_stable_drop_counts", burst_ok,
          "8 retained and 120 DROP_NEWEST per epoch", {
              "first_accepted": len(first), "second_accepted": len(second),
              "first_overflow": first_overflow,
              "second_overflow": second_overflow_total - first_overflow,
              "first_values": [item["value"] for item in first],
              "second_values": [item["value"] for item in second],
          })
    hub.close()

    # Adapter exception provenance and one-shot required loss.
    losses = []
    _, binding, adapter = make_device(
        c, s, device_id="sim.exception", binding_id="exception", policy=c.LossPolicy.ABORT,
        script=(s.ScriptedSample(1, "x", "u", 1, fault="exception"),),
    )
    hub = DeviceHub((binding,), {"exception": adapter}, loss_sink=losses.append)
    hub.connect(); hub.update(c.StepContext(1, 1, 1, "validation", 0))
    hub.mark_lost("exception"); hub.mark_lost("exception")
    kinds = [item.event_type for item in hub.events()]
    check(evidence, "adapter_exception_and_one_shot_abort_provenance",
          losses == ["exception"] and kinds.count("adapter_exception") == 1 and kinds.count("device_loss") == 1,
          "one exception, one loss, one abort signal", {"losses": losses, "events": kinds})
    hub.close()

    # Partial-connect rollback closes only the successfully connected prefix in reverse.
    d1, b1, _ = make_device(c, s, device_id="sim.partial.a", binding_id="a",
                            policy=c.LossPolicy.ABORT, script=(), identity_char="c")
    d2, b2, _ = make_device(c, s, device_id="sim.partial.b", binding_id="b",
                            policy=c.LossPolicy.ABORT, script=(), identity_char="d")
    a1 = BatchAdapter(d1); a2 = BatchAdapter(d2, connect_error="qa_connect_failure")
    hub = DeviceHub((b2, b1), {"a": a1, "b": a2})
    partial_error = None
    try:
        hub.connect()
    except RuntimeError as exc:
        partial_error = str(exc)
    partial_events = [item.event_type + ":" + item.binding_id for item in hub.events()]
    check(evidence, "partial_connect_reverse_rollback", partial_error == "qa_connect_failure"
          and a1.closed == 1 and a2.closed == 0 and partial_events[-1] == "connect_rollback:a",
          "connected prefix a closed once and rolled back", {
              "error": partial_error, "a_closed": a1.closed, "b_closed": a2.closed,
              "events": partial_events,
          })
    hub.close()

    # Loss/reset/finalize ordering: reset creates a new epoch and exactly one new loss signal.
    losses = []
    _, binding, adapter = make_device(c, s, device_id="sim.sequence", binding_id="sequence",
                                      policy=c.LossPolicy.ABORT, script=())
    hub = DeviceHub((binding,), {"sequence": adapter}, loss_sink=losses.append)
    hub.connect(); hub.mark_lost("sequence"); hub.mark_lost("sequence")
    hub.reset(); hub.mark_lost("sequence"); hub.mark_lost("sequence")
    epochs = [item.reset_epoch for item in hub.events() if item.event_type == "device_loss"]
    hub.close(); hub.close()
    check(evidence, "loss_reset_abort_finalize_cleanup_order", losses == ["sequence", "sequence"]
          and epochs == [0, 1] and hub.closed,
          "one loss per reset epoch and idempotent final close", {
              "losses": losses, "loss_epochs": epochs, "closed": hub.closed,
          })


async def u2_gui(evidence, repo_root, run_id):
    import gc, hashlib
    from llm_pda_simulator import scenario_editor as se, experiment_logger as el, paths as pp
    from llm_pda_simulator.study_workflow import inspect_recording, deployment_report
    folder = Path(evidence['evidence_path']).parent / 'u2_data'
    folder.mkdir(parents=True, exist_ok=True)
    prior_roots = (el.EXPERIMENT_DIR, se.EXPERIMENT_DIR, pp.EXPERIMENT_DIR)
    pp.EXPERIMENT_DIR = folder
    el.EXPERIMENT_DIR = folder
    se.EXPERIMENT_DIR = folder
    editors = [x for x in gc.get_objects() if isinstance(x, se.ScenarioEditor) and x.researcher_frame is not None]
    check(evidence, 'u2_actual_extension_gui_constructed', len(editors)==1, 'one actual extension ScenarioEditor', len(editors))
    editor = editors[0]
    editor.set_application_role('researcher')
    scenario = load_json(repo_root/'scenarios/m8_condition_demo.json')
    condition = load_json(repo_root/'conditions/no_warning_control.json')
    values = {
      'study': {'schema':'llm_pda_study_v1','study_id':'qa.u2','scenario_ids':[scenario['scenario_name']], 'condition_ids':[condition['condition_id']], 'required_capabilities':[], 'required_scene_roles':['ego_vehicle']},
      'scenario':scenario, 'condition':condition,
      'lab_profile':{'schema':'llm_pda_lab_profile_v1','profile_id':'qa.lab','capability_bindings':{}},
      'scene_manifest':{'schema':'llm_pda_scene_interface_manifest_v1','manifest_id':'qa.scene','role_paths':{'ego_vehicle':'/World/WizardVehicle1/Vehicle'}}}
    paths={}
    for name,value in values.items():
        path=folder/(name+'.json'); path.write_text(json.dumps(value,indent=2),encoding='utf-8'); paths[name]=path
        editor.study_source_models[name].set_value(str(path))
    original={name:path.read_bytes() for name,path in paths.items()}
    def action(name):
        editor._study_action(name)
        check(evidence,'u2_gui_'+name, not editor.study_status_label.text.startswith(name.upper()+' failed:'), 'callback succeeds',editor.study_status_label.text)
    try:
        action('select')
        service=editor.manager; workflow=editor.workflow
        check(evidence,'u2_one_manager_workflow_owner',workflow.service is service and service._runtime._manager._subscription is not None,'same service with one manager subscription',type(service).__name__)
        bundle=folder/'bundle.json'; editor.bundle_model.set_value(str(bundle)); action('save'); saved=bundle.read_bytes(); action('load')
        check(evidence,'u2_raw_source_roundtrip',dict(workflow.sources)==original and all(paths[n].read_bytes()==b for n,b in original.items()),'exact source bytes',workflow.provenance)
        for _ in range(2): action('validate'); action('preflight')
        check(evidence,'u2_definition_callbacks_pure',service.status().state.value=='empty','empty',service.status().to_dict())
        se._set_combo_index(editor.study_mode_combo,2); editor.study_seed_model.set_value(17); editor.study_plan_model.set_value('qa.u2.plan')
        editor.participant_model.set_value('QA_U2_PRIVATE'); editor.session_model.set_value(run_id); editor.trial_number_model.set_value(1)
        action('resolve'); plan=workflow.plan
        report=workflow.preflight(); check(evidence,'u2_actual_live_preflight',report['run_ready'],True,report)
        action('arm'); action('run'); await updates(12)
        check(evidence,'u2_exact_running_plan',service.armed_plan is plan and service.status().state.value=='running','same plan running',service.status().to_dict())
        before=plan.content_digest
        for name in ('select','load','save','resolve'):
            editor._study_action(name)
            check(evidence,'u2_frozen_'+name, editor.study_status_label.text.startswith(name.upper()+' failed:') and service.armed_plan.content_digest==before,'rejected without plan mutation',editor.study_status_label.text)
        for name in ('_on_start','_on_preview_condition','_on_save','_on_load','_on_save_condition','_on_load_condition','_on_next_trial'):
            getattr(editor,name)()
            check(evidence,'u2_frozen_legacy_'+name,service.armed_plan is plan and workflow.frozen,'plan remains unchanged',editor.status_label.text)
        for role in ('participant','observer'):
            editor.set_application_role(role)
            projection=workflow.projection()
            allowed={'view'} if role=='participant' else {'view','state'}
            check(evidence,'u2_actual_visibility_'+role,not editor.researcher_frame.visible and editor.readonly_frame.visible and set(projection)==allowed and editor.readonly_label.text==('' if role=='participant' else 'Observer'),'entire console/view selectors hidden, allowlisted view',{'researcher_visible':editor.researcher_frame.visible,'readonly_visible':editor.readonly_frame.visible,'label':editor.readonly_label.text,'projection':projection})
            for name in ('select','load','save','validate','preflight','resolve','arm','run','reset','abort','inspect','deployment'):
                editor._study_action(name)
                check(evidence,'u2_readonly_'+role+'_'+name,'Read-only application view.' in editor.study_status_label.text and service.armed_plan is plan,'command rejected',editor.study_status_label.text)
            for name in ('_on_start','_on_reset_trial','_on_abort','_on_preview_condition','_on_clear_hmi','_on_save','_on_load','_on_save_condition','_on_load_condition','_on_next_trial'):
                getattr(editor,name)()
                check(evidence,'u2_readonly_legacy_'+role+'_'+name,service.armed_plan is plan and service.status().state.value=='running','rejected, running exact plan',editor.status_label.text)
        editor.set_application_role('researcher')
        action('reset'); await updates(5)
        check(evidence,'u2_reset_keeps_exact_armed_plan',service.armed_plan is plan and service.status().state.value=='armed' and workflow.frozen,'same ARMED plan',service.status().to_dict())
        recorded=Path(service._runtime._manager.logger.last_saved_events); raw=recorded.read_bytes()
        editor.recording_model.set_value(str(recorded)); action('inspect'); report=inspect_recording(recorded)
        check(evidence,'u2_actual_reset_recording_readonly',report['ok'] and report['complete'] and report['sha256']==hashlib.sha256(raw).hexdigest() and recorded.read_bytes()==raw and report['control_reconstruction']=='unavailable','actual envelope/provenance, unchanged bytes, no reconstruction',report)
        action('run'); await updates(8); action('abort'); await updates(5)
        check(evidence,'u2_abort_authoring_and_logging',not workflow.frozen and service.status().state.value=='aborted' and not service._runtime._manager.logger.active,'ABORTED permits authoring, logger finalized',service.status().to_dict())
        action('select'); action('resolve'); action('abort')
        check(evidence,'u2_resolved_abort_recovery',service.status().state.value=='aborted' and not workflow.frozen,'compatibility RESOLVED abort recovers',service.status().to_dict())
        editor.saved_scene_model.set_value(str(repo_root/'scenes/highway_v4_physics.usda')); editor.saved_manifest_model.set_value(str(paths['scene_manifest'])); action('deployment')
        deployment=json.loads(editor.study_status_label.text)
        check(evidence,'u2_actual_saved_composition_deployment',all(v['status']=='ready' for v in deployment['checks'].values()),'local package/scene/storage ready',deployment)
        check(evidence,'u2_sources_and_bundle_unchanged',bundle.read_bytes()==saved and all(paths[n].read_bytes()==b for n,b in original.items()),'raw sources/bundle unchanged',True)
    finally:
        editor.set_application_role('researcher'); editor.shutdown(); omni.timeline.get_timeline_interface().stop(); await updates(8)
        el.EXPERIMENT_DIR, se.EXPERIMENT_DIR, pp.EXPERIMENT_DIR = prior_roots

async def u2_edges(evidence, repo_root, run_id):
    import hashlib
    from llm_pda_simulator import study_workflow as w, study_service as ss
    folder=Path(evidence['evidence_path']).parent/'edge_data'; folder.mkdir(parents=True,exist_ok=True)
    # Real-Kit imports with fresh pure application clients: errors cannot touch live candidate.
    service=ss.StudyService(); flow=w.StudyWorkflow(service,draft_location=folder,output_location=folder)
    for role in ('participant','observer'):
        flow.role=role
        for name in ('validate','preflight','arm','start','reset','abort'):
            rejected=False
            try: getattr(flow,name)()
            except PermissionError: rejected=True
            check(evidence,'u2_edge_readonly_'+role+'_'+name,rejected,'PermissionError',rejected)
    flow.role='researcher'
    bad=folder/'bad.json'; bad.write_text('{bad',encoding='utf-8'); raw=bad.read_bytes(); report=w.inspect_recording(bad)
    check(evidence,'u2_edge_malformed_recording',not report['ok'] and bad.read_bytes()==raw,'failed report, immutable source',report)
    incomplete=folder/'incomplete.json'; incomplete.write_text(json.dumps({'schema':'llmpda_trial_events_v1','events':[]}),encoding='utf-8')
    report=w.inspect_recording(incomplete)
    check(evidence,'u2_edge_incomplete_recording',report['ok'] and not report['complete'] and report['plan_digest'] is None and report['control_reconstruction']=='unavailable','incomplete/absent provenance explicit',report)
    check(evidence,'u2_edge_bad_storage',w.probe_location(bad)['status']=='failed' and w.probe_location(folder/'missing')['status']=='failed','failed existing-file/missing-directory storage',True)
    deployment=w.deployment_report(folder,repo_root/'scenes/highway_v4_physics.usda',bad,folder,folder,'0.8.0')
    check(evidence,'u2_edge_bad_deployment',deployment['checks']['package']['status']=='failed' and deployment['checks']['saved_scene']['status']=='failed','invalid package/manifest blocked',deployment)

async def full_foundation(evidence, repo_root, run_id):
    import importlib.util, math
    from llm_pda_simulator import scenario_model, experiment_logger as el
    from llm_pda_simulator.scenario_manager import ScenarioManager
    from llm_pda_simulator.actor_ownership import OwnershipError
    from llm_pda_simulator.world_port import AuthorizedWorldCommand, SetPositionCommand
    folder=Path(evidence['evidence_path']).parent/'foundation_data'; folder.mkdir(parents=True,exist_ok=True)
    el.EXPERIMENT_DIR=folder
    manager=ScenarioManager(omni.usd.get_context().get_stage())
    try:
        scenario=json.loads(json.dumps(scenario_model.DEFAULTS)); condition=load_json(repo_root/'conditions/no_warning_control.json')
        prepared=manager.prepare_trial(scenario,condition,runtime_mode='VALIDATION')
        check(evidence,'f3_six_actor_prepare',prepared[0] and len(manager.traffic)==6,'six deterministic actors',prepared)
        registry=manager.actor_ownership; initial=positions(manager); speeds={n:manager.active_scenario['traffic'][n]['speed_mps'] for n in initial}
        rejected=False
        try: registry.acquire('CenterFrontVehicle','perception','world')
        except OwnershipError: rejected=True
        check(evidence,'f3_perception_write_authority_rejected',rejected,'OwnershipError',rejected)
        manager.run({'participant_id':'QA_F3','session_id':run_id,'trial_number':301})
        async def advance(duration):
            start=manager.simulation_time
            for _ in range(900):
                await updates(1)
                if manager.simulation_time-start>=duration: return manager.simulation_time-start
            raise ProbeFailure('foundation simulation time failed to advance')
        elapsed=await advance(.55); later=positions(manager)
        errors={n:(later[n][2]-initial[n][2])*manager.meters_per_unit-speeds[n]*elapsed for n in initial}
        check(evidence,'f3_six_actor_numeric_displacement',all(abs(x)<.05 for x in errors.values()),'six displacement errors < 0.05 m',{'elapsed':elapsed,'errors_m':errors})
        name='CenterFrontVehicle'; start_time=manager.simulation_time; start_z=later[name][2]; speed=manager.traffic[name]['current_speed_mps']; target=2.; rate=3.
        manager.command_traffic_speed(name,target,rate,start_time); elapsed=await advance(.75)
        observed=(positions(manager)[name][2]-start_z)*manager.meters_per_unit; expected=speed*elapsed-.5*rate*elapsed**2
        check(evidence,'f3_numeric_speed_ramp',abs(observed-expected)<.05 and abs(manager.traffic[name]['current_speed_mps']-(speed-rate*elapsed))<.02,'analytic distance/speed parity',{'distance':observed,'expected':expected,'speed':manager.traffic[name]['current_speed_mps'],'elapsed':elapsed})
        lease=manager.traffic_provider._leases[name]; old_epoch=registry.epoch
        manager.reset_trial(); await updates(5); reset_positions=positions(manager)
        stale=False
        try: manager.world_adapter.commit((AuthorizedWorldCommand(lease,SetPositionCommand(tuple(reset_positions[name]))),))
        except OwnershipError: stale=True
        reset_error={n:[(reset_positions[n][i]-initial[n][i])*manager.meters_per_unit for i in range(3)] for n in initial}
        check(evidence,'f3_reset_deterministic_stale_lease_rejected',stale and registry.epoch==old_epoch+1 and all(abs(v)<.01 for vs in reset_error.values() for v in vs),'exact reset/next epoch/stale lease blocked',{'errors_m':reset_error,'stale':stale,'epoch':registry.epoch})
    finally:
        manager.shutdown(); omni.timeline.get_timeline_interface().stop(); await updates(10)
    settings=carb.settings.get_settings(); output=Path(evidence['evidence_path']).parent/'f4_regression.json'
    for key,value in {'evidencePath':output,'scenePath':repo_root/'scenes/highway_v4_physics.usda','extensionRoot':repo_root/'extension/llm_pda.simulator','conditionPath':repo_root/'conditions/no_warning_control.json','runId':run_id}.items():
        settings.set('/llmPdaF4/'+key,str(value))
    helper=Path(__file__).parent/'f4_regression_helper.py'; spec=importlib.util.spec_from_file_location('qa_f4_fresh',helper); module=importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
    result=await module._run(); report=load_json(output)
    for item in report['checks']: evidence['checks'].append({**item,'name':'f4_'+item['name']})
    check(evidence,'f4_full_all_modes_lifecycle_authority',result==0 and report['status']=='PASS','all current F4 accepted runtime checks PASS',{'status':report['status'],'exception':report['exception'],'checks':len(report['checks'])})

async def u2_live_edges(evidence,repo_root,run_id):
    import gc, hashlib
    from llm_pda_simulator import scenario_editor as se, experiment_logger as el, paths as pp
    folder=Path(evidence['evidence_path']).parent/'u2_live_edge_data'; folder.mkdir(parents=True,exist_ok=True)
    roots=(el.EXPERIMENT_DIR,se.EXPERIMENT_DIR,pp.EXPERIMENT_DIR); el.EXPERIMENT_DIR=se.EXPERIMENT_DIR=pp.EXPERIMENT_DIR=folder
    editors=[x for x in gc.get_objects() if isinstance(x,se.ScenarioEditor) and x.researcher_frame is not None]
    check(evidence,'u2_edge_one_actual_gui',len(editors)==1,'one actual extension GUI',len(editors)); editor=editors[0]; editor.set_application_role('researcher')
    try:
        scenario=load_json(repo_root/'scenarios/m8_condition_demo.json'); condition=load_json(repo_root/'conditions/no_warning_control.json')
        values={'study':{'schema':'llm_pda_study_v1','study_id':'qa.edges','scenario_ids':[scenario['scenario_name']],'condition_ids':[condition['condition_id']],'required_capabilities':[],'required_scene_roles':['ego_vehicle']},'scenario':scenario,'condition':condition,'lab_profile':{'schema':'llm_pda_lab_profile_v1','profile_id':'qa.edge.lab','capability_bindings':{}},'scene_manifest':{'schema':'llm_pda_scene_interface_manifest_v1','manifest_id':'qa.edge.scene','role_paths':{'ego_vehicle':'/World/WizardVehicle1/Vehicle'}}}
        paths={}
        def write_sources():
            for n,v in values.items():
                p=folder/(n+'.json'); p.write_text(json.dumps(v),encoding='utf-8'); paths[n]=p; editor.study_source_models[n].set_value(str(p))
        def good(action):
            editor._study_action(action); check(evidence,'u2_edge_callback_'+action,not editor.study_status_label.text.startswith(action.upper()+' failed:'),'callback succeeds',editor.study_status_label.text)
        def fails(action):
            editor._study_action(action); check(evidence,'u2_edge_reject_'+action,editor.study_status_label.text.startswith(action.upper()+' failed:'),'callback fails closed',editor.study_status_label.text)
        write_sources(); good('select'); workflow=editor.workflow; service=editor.manager; originals=dict(workflow.sources)
        paths['study'].write_text('{bad',encoding='utf-8'); fails('select'); check(evidence,'u2_edge_bad_source_transactional',dict(workflow.sources)==originals,'original draft unchanged',True); write_sources()
        bundle=folder/'new_bundle.json'; editor.bundle_model.set_value(str(bundle)); good('save'); raw=bundle.read_bytes(); fails('save'); check(evidence,'u2_edge_existing_bundle_never_overwritten',bundle.read_bytes()==raw,'exclusive save preserves existing bundle',True)
        payload=json.loads(raw); payload['sources']['study']['raw_hex']=b'{}'.hex(); tampered=folder/'tampered.json'; tampered.write_text(json.dumps(payload),encoding='utf-8'); editor.bundle_model.set_value(str(tampered)); fails('load'); check(evidence,'u2_edge_tamper_transactional',dict(workflow.sources)==originals,'digest failure preserves draft',True); editor.bundle_model.set_value(str(bundle))
        se._set_combo_index(editor.study_mode_combo,2); editor.study_seed_model.set_value(7); editor.study_plan_model.set_value('qa.edge.plan')
        values['scene_manifest']['role_paths']['ego_vehicle']='/World/Missing'; write_sources(); good('select'); good('resolve'); report=workflow.preflight(); check(evidence,'u2_edge_live_missing_selected_path',not report['run_ready'] and report['live']['scene']['status']=='failed','missing exact path blocks live readiness',report); fails('arm'); good('abort')
        values['scene_manifest']['role_paths']['ego_vehicle']='/World/WizardVehicle1/Vehicle'; values['condition']['decision']['provider_id']='qa.missing_provider'; write_sources(); good('select'); good('resolve'); report=workflow.preflight(); check(evidence,'u2_edge_unavailable_provider_no_fallback',not report['run_ready'] and report['live']['provider']['status']=='failed','missing requested provider blocks without fallback',report); fails('arm'); good('abort')
        values['condition']['decision']['provider_id']='fixed'; values['study']['required_capabilities']=['qa.required']; values['lab_profile']['capability_bindings']={'qa.required':'qa.explicit_device'}; write_sources(); good('select'); good('resolve'); report=workflow.preflight(); check(evidence,'u2_edge_device_readiness_truthful',not report['run_ready'] and report['live']['devices']['status']=='unavailable','required-device Studio readiness unavailable/blocking',report); fails('arm'); good('abort')
        values['study']['required_capabilities']=[]; values['lab_profile']['capability_bindings']={}; write_sources(); good('select'); good('resolve')
        other=folder/'other'; other.mkdir(); workflow.output_location=other; report=workflow.preflight(); check(evidence,'u2_edge_actual_logger_storage_mismatch',not report['run_ready'] and report['live']['output_storage']['status']=='failed','different output probe cannot establish logger readiness',report); fails('arm'); workflow.output_location=folder; good('abort')
        editor.participant_model.set_value('QA_U2_EDGE'); editor.session_model.set_value(run_id); editor.trial_number_model.set_value(401)
        for i in range(3):
            good('select'); good('resolve'); good('arm'); good('run'); await updates(8); plan=workflow.plan; before=positions(service._runtime._manager)
            good('reset'); await updates(4); check(evidence,'u2_edge_repeated_reset_'+str(i),service.armed_plan is plan and workflow.frozen and service.status().state.value=='armed','same plan ARMED, transient state cleared',service.status().to_dict()); good('abort'); check(evidence,'u2_edge_repeated_abort_'+str(i),not workflow.frozen and not service._runtime._manager.logger.active,'authoring restored and logging finalized',service.status().to_dict())
        old=service._runtime._manager; editor.shutdown(); check(evidence,'u2_edge_released_old_callbacks',old._subscription is None and old.actor_ownership.active_leases()==() and old.device_hub.closed,'all old manager owners released',{'subscription':old._subscription,'leases':old.actor_ownership.active_leases(),'hub_closed':old.device_hub.closed})
        ext=omni.kit.app.get_app().get_extension_manager(); ext.set_extension_enabled_immediate(EXTENSION_ID,False); await updates(3); ext.set_extension_enabled_immediate(EXTENSION_ID,True); await updates(3)
        import importlib
        current_editor_module = importlib.import_module('llm_pda_simulator.scenario_editor')
        new_editors=[x for x in gc.get_objects() if isinstance(x,current_editor_module.ScenarioEditor) and x.researcher_frame is not None and x is not editor and x._ui_subscription is not None]
        check(evidence,'u2_edge_reenable_one_new_gui',len(new_editors)==1 and old._subscription is None,'one new UI owner, old callbacks absent',len(new_editors))
    finally:
        editor.shutdown(); el.EXPERIMENT_DIR,se.EXPERIMENT_DIR,pp.EXPERIMENT_DIR=roots; omni.timeline.get_timeline_interface().stop(); await updates(8)

async def main():
    settings = carb.settings.get_settings()
    run_id = settings.get_as_string("/llmPdaQa/runId") or "missing-run-id"
    evidence_text = settings.get_as_string("/llmPdaQa/evidencePath")
    scene_text = settings.get_as_string("/llmPdaQa/scenePath")
    repo_text = settings.get_as_string("/llmPdaQa/repoRoot")
    tier = settings.get_as_int("/llmPdaQa/taskTier")
    evidence_path = Path(evidence_text) if evidence_text else None
    evidence = {
        "schema": "llm_pda_task_0014_kit_probe_v1",
        "run_id": run_id,
        "tier": tier,
        "started_utc": utc_now(),
        "finished_utc": None,
        "status": "RUNNING",
        "evidence_path": evidence_text,
        "checks": [],
        "exception": None,
        "cleanup": {},
    }
    exit_code = 1
    carb.log_info(f"{RUN_START} run_id={run_id} tier={tier}")
    try:
        if evidence_path is None or not scene_text or not repo_text or tier not in (3, 4):
            raise ProbeFailure("missing evidence, scene, repo, or tier setting")
        repo_root = Path(repo_text).resolve()
        app = omni.kit.app.get_app()
        ext = app.get_extension_manager()
        enabled_id = ext.get_enabled_extension_id("llm_pda.simulator")
        module = __import__("llm_pda_simulator.device_hub", fromlist=["DeviceHub"])
        module_path = Path(module.__file__).resolve()
        expected_root = (repo_root / "extension" / "llm_pda.simulator").resolve()
        provenance_ok = enabled_id == EXTENSION_ID and os.path.commonpath((str(module_path), str(expected_root))) == str(expected_root)
        check(evidence, "repository_extension_provenance", provenance_ok,
              {"enabled_id": EXTENSION_ID, "root": str(expected_root)},
              {"enabled_id": enabled_id, "module": str(module_path)})
        open_result = await omni.usd.get_context().open_stage_async(scene_text)
        check(evidence, "scene_open", bool(open_result and open_result[0]), True, open_result)
        await updates(5)
        stage = omni.usd.get_context().get_stage()
        check(evidence, "stage_identifier", stage is not None and Path(stage.GetRootLayer().identifier).resolve() == Path(scene_text).resolve(),
              str(Path(scene_text).resolve()), stage.GetRootLayer().identifier if stage else None)
        if tier == 3:
            await u2_gui(evidence, repo_root, run_id)
            await tier3(evidence, repo_root, run_id)
            await full_foundation(evidence, repo_root, run_id)
        else:
            await tier4(evidence, repo_root, run_id)
            await u2_edges(evidence, repo_root, run_id)
            await u2_live_edges(evidence, repo_root, run_id)
        evidence["status"] = "PASS"
        exit_code = 0
    except Exception as exc:
        evidence["status"] = "FAIL"
        evidence["exception"] = {
            "type": type(exc).__name__, "message": str(exc), "traceback": traceback.format_exc(),
        }
        carb.log_error(f"LLM_PDA_TASK0014 PROBE_FAILURE run_id={run_id}: {traceback.format_exc()}")
    finally:
        try:
            timeline = omni.timeline.get_timeline_interface(); timeline.stop()
            await updates(10)
            evidence["cleanup"]["timeline_stopped"] = not timeline.is_playing()
        except Exception as exc:
            evidence["cleanup"]["timeline_error"] = f"{type(exc).__name__}: {exc}"
        try:
            context = omni.usd.get_context()
            close_result = await context.close_stage_async() if context.get_stage() is not None else (True, "already closed")
            await updates(10)
            evidence["cleanup"]["stage_close_result"] = jsonable(close_result)
            evidence["cleanup"]["stage_closed"] = context.get_stage() is None
        except Exception as exc:
            evidence["cleanup"]["stage_close_error"] = f"{type(exc).__name__}: {exc}"
        if not evidence["cleanup"].get("timeline_stopped") or not evidence["cleanup"].get("stage_closed"):
            evidence["status"] = "FAIL"; exit_code = 1
        evidence["finished_utc"] = utc_now()
        if evidence_path is not None:
            write_json(evidence_path, evidence)
        carb.log_info(f"{RUN_END} run_id={run_id} tier={tier} status={evidence['status']}")
        omni.kit.app.get_app().post_uncancellable_quit(exit_code)


asyncio.ensure_future(main())





