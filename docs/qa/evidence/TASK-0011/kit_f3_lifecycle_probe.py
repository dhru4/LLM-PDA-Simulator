"""Independent real-Kit F3 lifecycle/ownership/traffic acceptance probe."""
from __future__ import annotations

import asyncio
import importlib
import json
import math
import os
import traceback
from datetime import datetime, timezone
from pathlib import Path

import carb
import carb.settings
import omni.kit.app
import omni.usd


EXTENSION_ID = "llm_pda.simulator-0.8.0"
RUN_START = "LLM_PDA_F3_QA RUN_START"
RUN_END = "LLM_PDA_F3_QA RUN_END"
TRAFFIC_NAMES = (
    "CenterFrontVehicle", "CenterRearVehicle", "LeftFrontVehicle",
    "LeftRearVehicle", "RightFrontVehicle", "RightRearVehicle",
)


def _utc():
    return datetime.now(timezone.utc).isoformat()


def _jsonable(value):
    if value is None or isinstance(value, (str, int, float, bool)):
        return value
    if isinstance(value, dict):
        return {str(k): _jsonable(v) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [_jsonable(v) for v in value]
    if hasattr(value, "value"):
        return _jsonable(value.value)
    if hasattr(value, "to_dict"):
        return _jsonable(value.to_dict())
    return str(value)


def _write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(value, indent=2, sort_keys=True), encoding="utf-8")
    os.replace(tmp, path)


def _check(evidence, name, passed, expected, observed):
    evidence["checks"].append({
        "name": name, "status": "PASS" if passed else "FAIL",
        "expected": _jsonable(expected), "observed": _jsonable(observed),
        "timestamp_utc": _utc(),
    })
    if not passed:
        raise RuntimeError(f"{name} failed: {observed!r}")


async def _updates(app, count):
    for _ in range(count):
        await app.next_update_async()


async def _advance(app, manager, duration, maximum=900):
    start = float(manager.simulation_time)
    for _ in range(maximum):
        await app.next_update_async()
        elapsed = float(manager.simulation_time) - start
        if elapsed >= duration:
            return elapsed
    raise RuntimeError(f"manager failed to advance {duration}s")


def _positions(manager):
    return {
        name: list(manager.world_adapter.read_actor(name).position_units)
        for name in TRAFFIC_NAMES
    }


def _movement(initial, later, elapsed, speeds, meters_per_unit, tolerance_m=0.05):
    results = {}
    for name in TRAFFIC_NAMES:
        delta = [(later[name][i] - initial[name][i]) * meters_per_unit for i in range(3)]
        expected_z = speeds[name] * elapsed
        passed = abs(delta[0]) <= tolerance_m and abs(delta[1]) <= tolerance_m and math.isclose(delta[2], expected_z, abs_tol=tolerance_m)
        results[name] = {"passed": passed, "delta_m": delta, "expected_z_m": expected_z}
    return results


async def _run():
    settings = carb.settings.get_settings()
    app = omni.kit.app.get_app()
    evidence_path = Path(settings.get_as_string("/llmPdaF3/evidencePath"))
    scene_path = Path(settings.get_as_string("/llmPdaF3/scenePath")).resolve()
    extension_root = Path(settings.get_as_string("/llmPdaF3/extensionRoot")).resolve()
    scenario_path = Path(settings.get_as_string("/llmPdaF3/scenarioPath")).resolve()
    condition_path = Path(settings.get_as_string("/llmPdaF3/conditionPath")).resolve()
    run_id = settings.get_as_string("/llmPdaF3/runId")
    evidence = {"schema": "llm_pda_f3_kit_lifecycle_probe_v1", "run_id": run_id, "started_utc": _utc(), "finished_utc": None, "status": "RUNNING", "checks": [], "exception": None}
    exit_code = 1
    services = []
    try:
        carb.log_info(f"{RUN_START} run_id={run_id}")
        await _updates(app, 5)
        ext_mgr = app.get_extension_manager()
        enabled_id = ext_mgr.get_enabled_extension_id("llm_pda.simulator")
        resolved_root = Path(ext_mgr.get_extension_path(enabled_id)).resolve()
        module = importlib.import_module("llm_pda_simulator.omniverse_world_adapter")
        _check(evidence, "repository_extension_provenance", enabled_id == EXTENSION_ID and resolved_root == extension_root and extension_root in Path(module.__file__).resolve().parents, {"id": EXTENSION_ID, "root": str(extension_root)}, {"id": enabled_id, "root": str(resolved_root), "module": module.__file__})

        context = omni.usd.get_context()
        opened = await context.open_stage_async(str(scene_path))
        await _updates(app, 6)
        stage = context.get_stage()
        _check(evidence, "scene_open", bool(opened[0] if isinstance(opened, tuple) else opened) and stage is not None, True, opened)

        from llm_pda_simulator.actor_ownership import OwnershipError
        from llm_pda_simulator.platform_contracts import ConditionDefinition, LabProfile, ScenarioDefinition, SceneInterfaceManifest, StudyDefinition
        from llm_pda_simulator.platform_runtime import RuntimeState
        from llm_pda_simulator.scenario_model import DEFAULTS
        from llm_pda_simulator.study_service import StudyService
        from llm_pda_simulator.world_port import AuthorizedWorldCommand, SetPositionCommand

        # The accepted F2 file omits the later sixth actor by design. Use the
        # explicit current six-actor baseline for F3 numeric traffic coverage.
        raw_scenario = json.loads(json.dumps(DEFAULTS))
        raw_condition = json.loads(condition_path.read_text(encoding="utf-8"))
        scenario = ScenarioDefinition.from_mapping(raw_scenario)
        condition = ConditionDefinition.from_mapping(raw_condition)
        study = StudyDefinition("qa.f3.study", (scenario.scenario_id,), (condition.condition_id,), required_scene_roles=("ego_vehicle",))
        lab = LabProfile("qa.f3.lab", {})
        platform_scene = SceneInterfaceManifest("qa.f3.platform.scene", {"ego_vehicle": "/World/WizardVehicle1/Vehicle"})

        service = StudyService.for_stage(stage)
        services.append(service)
        manager = service._runtime._manager
        _check(evidence, "single_manager_and_f3_components", manager is not None and manager.traffic is manager.traffic_provider.traffic and len(manager.traffic) == 6, "one manager/adapter/registry/provider and six traffic", {"manager": type(manager).__name__, "adapter": type(manager.world_adapter).__name__, "registry": type(manager.actor_ownership).__name__, "provider": type(manager.traffic_provider).__name__, "traffic_count": len(manager.traffic)})

        report = manager.scene_verification
        resolved = {role.role_id: role.path for role in report.roles}
        required_ids = {"ego", "ego.camera", "ego.cabin", "ego.collision", *TRAFFIC_NAMES}
        _check(evidence, "manifest_exact_roles_and_units", report.ok and set(resolved) == required_ids and math.isclose(report.meters_per_unit, 0.01), {"roles": sorted(required_ids), "meters_per_unit": 0.01}, {"ok": report.ok, "roles": resolved, "meters_per_unit": report.meters_per_unit, "root": report.root_layer})

        registry = manager.actor_ownership
        registrations = registry.registrations()
        leases_before = registry.active_leases()
        owners = {r.actor_id: r.owner_id for r in registrations}
        _check(evidence, "ownership_registration_and_exclusivity", len(registrations) == 7 and len(leases_before) == 7 and owners.get("ego") == "legacy-ego-controller" and all(owners.get(n) == "deterministic-traffic" for n in TRAFFIC_NAMES), {"registrations": 7, "leases": 7, "ego": "legacy-ego-controller", "traffic": "deterministic-traffic"}, {"registrations": registrations, "leases": leases_before})
        rejected = False
        try:
            registry.acquire("CenterFrontVehicle", "perception", "world")
        except OwnershipError:
            rejected = True
        _check(evidence, "perception_and_duplicate_authority_rejected", rejected and registry.audit_events()[-1].action == "reject", True, {"rejected": rejected, "audit": registry.audit_events()[-1]})

        service.load(study, scenario, condition, lab, platform_scene)
        validation = service.validate(); preflight = service.preflight(); plan = service.resolve(seed=3003, plan_id="qa.f3.trial.001"); service.arm(plan.content_digest)
        prepared = service.prepare_trial(raw_scenario, raw_condition)
        _check(evidence, "f2_plan_and_f3_prepare", validation.ok and preflight.ok and prepared[0] is True and service.status().state is RuntimeState.ARMED, True, {"validation": validation, "preflight": preflight, "plan_digest": plan.content_digest, "prepared": prepared, "status": service.status()})

        initial = _positions(manager)
        speeds = {name: float(manager.active_scenario["traffic"][name]["speed_mps"]) for name in TRAFFIC_NAMES}
        service.start({"participant_id": "QA_F3", "session_id": run_id, "trial_number": 3003})
        elapsed = await _advance(app, manager, 0.55)
        later = _positions(manager)
        moves = _movement(initial, later, elapsed, speeds, manager.meters_per_unit)
        _check(evidence, "six_actor_numeric_movement", all(v["passed"] for v in moves.values()), "six exact kinematic displacements", {"elapsed_s": elapsed, "movement": moves, "automation_active": manager.ego_controller.automation_active})

        ramp_name = "CenterFrontVehicle"
        ramp_start_time = float(manager.simulation_time)
        ramp_start_pos = _positions(manager)[ramp_name][2]
        start_speed = float(manager.traffic[ramp_name]["current_speed_mps"])
        target_speed = 2.0; rate = 3.0
        manager.command_traffic_speed(ramp_name, target_speed, rate, ramp_start_time)
        ramp_elapsed = await _advance(app, manager, 0.75)
        ramp_end_pos = _positions(manager)[ramp_name][2]
        ramp_distance_m = (ramp_end_pos - ramp_start_pos) * manager.meters_per_unit
        expected_distance = start_speed * ramp_elapsed - 0.5 * rate * ramp_elapsed * ramp_elapsed
        expected_speed = start_speed - rate * ramp_elapsed
        observed_speed = float(manager.traffic[ramp_name]["current_speed_mps"])
        _check(evidence, "speed_ramp_numeric_parity", ramp_elapsed < (start_speed-target_speed)/rate and math.isclose(ramp_distance_m, expected_distance, abs_tol=0.05) and math.isclose(observed_speed, expected_speed, abs_tol=0.02), {"distance_m": expected_distance, "speed_mps": expected_speed}, {"elapsed_s": ramp_elapsed, "distance_m": ramp_distance_m, "speed_mps": observed_speed})

        old_epoch = registry.epoch
        old_lease = manager.traffic_provider._leases[ramp_name]
        reset_result = service.reset()
        await _updates(app, 4)
        reset_positions = _positions(manager)
        reset_errors = {name: [(reset_positions[name][i]-initial[name][i])*manager.meters_per_unit for i in range(3)] for name in TRAFFIC_NAMES}
        stale_rejected = False
        try:
            manager.world_adapter.commit((AuthorizedWorldCommand(old_lease, SetPositionCommand(tuple(reset_positions[ramp_name]))),))
        except OwnershipError:
            stale_rejected = True
        new_leases = registry.active_leases()
        release_tail = [e.actor_id for e in registry.audit_events() if e.action == "release"][-7:]
        expected_reverse = list(reversed(["ego", *TRAFFIC_NAMES]))
        _check(evidence, "reset_epoch_stale_rejection_and_reverse_release", reset_result is True and registry.epoch == old_epoch + 1 and len(new_leases) == 7 and stale_rejected and release_tail == expected_reverse and all(all(abs(x) <= 0.01 for x in err) for err in reset_errors.values()), {"epoch": old_epoch+1, "leases": 7, "reverse": expected_reverse, "reset_error_m": 0.01}, {"epoch": registry.epoch, "leases": new_leases, "stale_rejected": stale_rejected, "release_tail": release_tail, "reset_errors_m": reset_errors})

        service.start({"participant_id": "QA_F3", "session_id": run_id, "trial_number": 3004})
        restart_elapsed = await _advance(app, manager, 0.35)
        service.abort(); await _updates(app, 3)
        expected_events = ("load", "validate", "preflight", "resolve", "arm", "compatibility_prepare", "start", "reset", "start", "abort")
        _check(evidence, "restart_abort_and_f2_event_parity", service.status().state is RuntimeState.ABORTED and not manager.logger.active and tuple(e.command for e in service.events()) == expected_events, "restart then abort; exact F2 event order including requested compatibility prepare", {"elapsed_s": restart_elapsed, "runtime": service.status(), "manager": manager.trial_status(), "events": [e.command for e in service.events()]})

        service.shutdown(); service.shutdown()
        releases_final = [e.actor_id for e in registry.audit_events() if e.action == "release"][-7:]
        _check(evidence, "shutdown_reverse_release_and_no_stale_objects", registry.active_leases() == () and releases_final == expected_reverse and manager._subscription is None and service._runtime._manager is None, {"leases": 0, "reverse": expected_reverse, "subscription": None}, {"leases": registry.active_leases(), "release_tail": releases_final, "subscription": manager._subscription, "runtime_manager": service._runtime._manager})

        closed = await context.close_stage_async(); await _updates(app, 4)
        reopened = await context.open_stage_async(str(scene_path)); await _updates(app, 5)
        stage2 = context.get_stage(); service2 = StudyService.for_stage(stage2); services.append(service2); manager2 = service2._runtime._manager
        prepared2 = service2.prepare_trial(raw_scenario, raw_condition)
        service2.shutdown()
        _check(evidence, "stage_reopen_distinct_manager", bool(closed[0] if isinstance(closed, tuple) else closed) and bool(reopened[0] if isinstance(reopened, tuple) else reopened) and manager2 is not manager and prepared2[0] is True and manager2._subscription is None and manager2.actor_ownership.active_leases() == (), True, {"closed": closed, "reopened": reopened, "distinct": manager2 is not manager, "prepared": prepared2, "leases": manager2.actor_ownership.active_leases(), "subscription": manager2._subscription})

        ext_mgr.set_extension_enabled_immediate(EXTENSION_ID, False); await _updates(app, 4)
        disabled = not ext_mgr.is_extension_enabled(EXTENSION_ID)
        ext_mgr.set_extension_enabled_immediate(EXTENSION_ID, True); await _updates(app, 5)
        reenabled = ext_mgr.is_extension_enabled(EXTENSION_ID)
        _check(evidence, "extension_disable_reenable_no_duplicate_authority", disabled and reenabled and all(s.status().closed for s in services), {"disabled": True, "reenabled": True, "all_services_closed": True}, {"disabled": disabled, "reenabled": reenabled, "services": [s.status() for s in services]})

        evidence["status"] = "PASS"; exit_code = 0
    except Exception as exc:
        evidence["status"] = "FAIL"
        evidence["exception"] = {"type": type(exc).__name__, "message": str(exc), "traceback": traceback.format_exc()}
        carb.log_error(f"LLM_PDA_F3_QA FAILURE run_id={run_id}: {traceback.format_exc()}")
    finally:
        for service in services:
            try: service.shutdown()
            except Exception: pass
        try:
            context = omni.usd.get_context()
            if context.get_stage() is not None:
                await context.close_stage_async(); await _updates(app, 3)
        except Exception: pass
        evidence["finished_utc"] = _utc(); _write(evidence_path, evidence)
        carb.log_info(f"{RUN_END} run_id={run_id} status={evidence['status']}")
        app.post_uncancellable_quit(exit_code)


asyncio.ensure_future(_run())
