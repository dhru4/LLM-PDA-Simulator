"""Read-only runtime evidence helper for TASK-0003 traffic validation.

The snapshot function is intended to run inside Kit. All evidence evaluation
functions are pure Python so their count, overlap, movement, and reset logic can
be validated offline without importing Omniverse.
"""
from __future__ import annotations

import asyncio
import json
import math
import os
import traceback
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


SCHEMA = "llm_pda_task_0003_traffic_evidence_v2"
EGO_PATH = "/World/WizardVehicle1/Vehicle"
NEW_TRAFFIC_PATH = "/World/DrivingDemo/CenterRearVehicle"
TRAFFIC_PATHS = (
    "/World/DrivingDemo/CenterFrontVehicle",
    NEW_TRAFFIC_PATH,
    "/World/DrivingDemo/LeftFrontVehicle",
    "/World/DrivingDemo/LeftRearVehicle",
    "/World/DrivingDemo/RightFrontVehicle",
    "/World/DrivingDemo/RightRearVehicle",
)
TRAFFIC_NAMES = (
    "CenterFrontVehicle",
    "CenterRearVehicle",
    "LeftFrontVehicle",
    "LeftRearVehicle",
    "RightFrontVehicle",
    "RightRearVehicle",
)
PATH_TO_NAME = dict(zip(TRAFFIC_PATHS, TRAFFIC_NAMES))
BASELINE_TRAFFIC_COUNT = 5
EXPECTED_TRAFFIC_COUNT = 6
SAMPLE_DURATION_S = 0.5
MAX_UPDATE_COUNT = 600


class ProbeFailure(RuntimeError):
    """Required TASK-0003 runtime evidence was not obtained."""


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _jsonable(value: Any) -> Any:
    if value is None or isinstance(value, (str, int, float, bool)):
        return value
    if isinstance(value, dict):
        return {str(key): _jsonable(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [_jsonable(item) for item in value]
    return str(value)


def _write_evidence(path: Path, evidence: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(evidence, indent=2, sort_keys=True), encoding="utf-8")
    os.replace(temporary, path)


def _async_result_succeeded(result: Any) -> bool:
    if isinstance(result, tuple):
        return bool(result and result[0])
    return bool(result)


def collision_aabb_from_root(
    root_xyz_m: tuple[float, float, float],
    dimensions_m: tuple[float, float, float] = (1.8, 1.2, 4.2),
) -> dict[str, list[float]]:
    """Return the expected traffic collision AABB from its ground-level root."""
    x, y, z = (float(value) for value in root_xyz_m)
    width, height, length = (float(value) for value in dimensions_m)
    return {
        "min": [x - width / 2.0, y, z - length / 2.0],
        "max": [x + width / 2.0, y + height, z + length / 2.0],
    }


def aabbs_intersect(first: dict[str, list[float]], second: dict[str, list[float]]) -> bool:
    """Treat positive-volume intersection as overlap; touching faces are allowed."""
    return all(
        first["min"][axis] < second["max"][axis]
        and second["min"][axis] < first["max"][axis]
        for axis in range(3)
    )


def movement_check(
    initial_xyz_m: list[float],
    later_xyz_m: list[float],
    delta_time_s: float,
    speed_mps: float,
    tolerance_m: float = 0.05,
) -> dict[str, Any]:
    observed = [float(later_xyz_m[i]) - float(initial_xyz_m[i]) for i in range(3)]
    expected_z = float(delta_time_s) * float(speed_mps)
    passed = (
        delta_time_s > 0.0
        and expected_z > 0.0
        and abs(observed[0]) <= tolerance_m
        and abs(observed[1]) <= tolerance_m
        and math.isclose(observed[2], expected_z, abs_tol=tolerance_m)
    )
    return {
        "passed": passed,
        "delta_time_s": float(delta_time_s),
        "speed_mps": float(speed_mps),
        "expected_displacement_m": [0.0, 0.0, expected_z],
        "observed_displacement_m": observed,
        "tolerance_m": float(tolerance_m),
    }


def reset_check(
    initial_xyz_m: list[float],
    reset_xyz_m: list[float],
    tolerance_m: float = 0.01,
) -> dict[str, Any]:
    error = [float(reset_xyz_m[i]) - float(initial_xyz_m[i]) for i in range(3)]
    return {
        "passed": all(abs(value) <= tolerance_m for value in error),
        "reset_error_m": error,
        "tolerance_m": float(tolerance_m),
    }


def evaluate_run(
    initial: dict[str, dict[str, Any]],
    later: dict[str, dict[str, Any]],
    reset: dict[str, dict[str, Any]],
    delta_time_s: float,
    speeds_mps: dict[str, float],
) -> dict[str, Any]:
    """Build fail-closed numeric evidence from three runtime snapshots."""
    initial_traffic = {path: initial[path] for path in TRAFFIC_PATHS if path in initial}
    missing = [
        path for path in (EGO_PATH, *TRAFFIC_PATHS)
        if path not in initial or (path != EGO_PATH and (path not in later or path not in reset))
    ]
    overlaps = []
    actors = [(EGO_PATH, initial.get(EGO_PATH))] + list(initial_traffic.items())
    for index, (first_path, first) in enumerate(actors):
        if not first or not first.get("world_aabb_m"):
            continue
        for second_path, second in actors[index + 1:]:
            if second and second.get("world_aabb_m") and aabbs_intersect(
                first["world_aabb_m"], second["world_aabb_m"]
            ):
                overlaps.append([first_path, second_path])

    movement = {}
    resets = {}
    for path in TRAFFIC_PATHS:
        if path not in initial or path not in later or path not in reset or path not in speeds_mps:
            continue
        movement[path] = movement_check(
            initial[path]["world_position_m"], later[path]["world_position_m"],
            delta_time_s, speeds_mps[path],
        )
        resets[path] = reset_check(
            initial[path]["world_position_m"], reset[path]["world_position_m"]
        )

    count_ok = len(initial_traffic) == EXPECTED_TRAFFIC_COUNT
    passed = (
        not missing
        and count_ok
        and not overlaps
        and len(movement) == EXPECTED_TRAFFIC_COUNT
        and all(check["passed"] for check in movement.values())
        and len(resets) == EXPECTED_TRAFFIC_COUNT
        and all(check["passed"] for check in resets.values())
    )
    return {
        "schema": SCHEMA,
        "passed": passed,
        "traffic_count": {
            "baseline": BASELINE_TRAFFIC_COUNT,
            "observed": len(initial_traffic),
            "expected": EXPECTED_TRAFFIC_COUNT,
            "delta": len(initial_traffic) - BASELINE_TRAFFIC_COUNT,
            "passed": count_ok,
        },
        "missing_paths": missing,
        "overlaps": overlaps,
        "movement": movement,
        "reset": resets,
    }


def evaluate_lifecycle(
    initial: dict[str, dict[str, Any]],
    later: dict[str, dict[str, Any]],
    reset: dict[str, dict[str, Any]],
    restart_later: dict[str, dict[str, Any]],
    first_delta_time_s: float,
    restart_delta_time_s: float,
    speeds_mps: dict[str, float],
    direct_traffic_root_paths: list[str],
    initial_manager_count: int,
    reconnect_manager_count: int,
    automation_observed: tuple[bool, bool],
) -> dict[str, Any]:
    """Evaluate the complete prepare/run/reset/restart/reconnect evidence."""
    core = evaluate_run(initial, later, reset, first_delta_time_s, speeds_mps)
    representation = {}
    restart = {}
    for path in TRAFFIC_PATHS:
        sample = initial.get(path, {})
        representation[path] = {
            "passed": (
                sample.get("type_name") == "Xform"
                and sample.get("rigid_body") is True
                and sample.get("rigid_body_enabled") is True
                and sample.get("kinematic_enabled") is True
                and sample.get("collision_enabled") is True
                and sample.get("collision_envelope_valid") is True
                and sample.get("collision_envelope_enabled") is True
            ),
            "observed": _jsonable(sample),
        }
        if path in reset and path in restart_later and path in speeds_mps:
            restart[path] = movement_check(
                reset[path]["world_position_m"],
                restart_later[path]["world_position_m"],
                restart_delta_time_s,
                speeds_mps[path],
            )

    observed_roots = sorted(str(path) for path in direct_traffic_root_paths)
    expected_roots = sorted(TRAFFIC_PATHS)
    duplicate_check = {
        "passed": (
            observed_roots == expected_roots
            and initial_manager_count == EXPECTED_TRAFFIC_COUNT
            and reconnect_manager_count == EXPECTED_TRAFFIC_COUNT
        ),
        "expected_paths": expected_roots,
        "observed_paths": observed_roots,
        "initial_manager_count": int(initial_manager_count),
        "reconnect_manager_count": int(reconnect_manager_count),
    }
    automation_check = {
        "passed": automation_observed == (True, True),
        "first_run": bool(automation_observed[0]),
        "restart": bool(automation_observed[1]),
    }
    restart_complete = (
        len(restart) == EXPECTED_TRAFFIC_COUNT
        and all(check["passed"] for check in restart.values())
    )
    representation_complete = (
        len(representation) == EXPECTED_TRAFFIC_COUNT
        and all(check["passed"] for check in representation.values())
    )
    return {
        **core,
        "passed": (
            core["passed"]
            and representation_complete
            and restart_complete
            and duplicate_check["passed"]
            and automation_check["passed"]
        ),
        "representation": representation,
        "restart_movement": restart,
        "restart_delta_time_s": float(restart_delta_time_s),
        "duplicate_check": duplicate_check,
        "automation": automation_check,
    }


async def _advance_manager(
    manager: Any,
    update_once: Any,
    duration_s: float,
    max_updates: int,
) -> float:
    start_time = float(manager.simulation_time)
    for _ in range(int(max_updates)):
        await update_once()
        elapsed = float(manager.simulation_time) - start_time
        if elapsed >= float(duration_s):
            return elapsed
    raise ProbeFailure(
        f"ScenarioManager did not advance {duration_s:.3f}s within {max_updates} Kit updates"
    )


async def execute_manager_lifecycle(
    *,
    manager_factory: Any,
    stage: Any,
    raw_scenario: dict[str, Any],
    raw_condition: dict[str, Any],
    update_once: Any,
    snapshotter: Any,
    traffic_root_counter: Any,
    run_id: str,
    sample_duration_s: float = SAMPLE_DURATION_S,
    max_updates: int = MAX_UPDATE_COUNT,
) -> dict[str, Any]:
    """Own one manager at a time and emit one fail-closed lifecycle record."""
    evidence: dict[str, Any] = {
        "schema": SCHEMA,
        "run_id": str(run_id),
        "started_utc": _utc_now(),
        "finished_utc": None,
        "status": "RUNNING",
        "passed": False,
        "phases": [],
        "exception": None,
        "cleanup": {"passed": True, "errors": []},
    }
    manager = None
    reconnect_manager = None
    try:
        manager = manager_factory(stage)
        initial_manager_count = len(manager.traffic)
        ok, errors, warnings, resolved = manager.prepare_trial(raw_scenario, raw_condition)
        if not ok:
            raise ProbeFailure(f"Default prepare failed: errors={errors!r}, warnings={warnings!r}")
        initial = snapshotter(stage)
        speeds = {
            path: float(manager.active_scenario["traffic"][PATH_TO_NAME[path]]["speed_mps"])
            for path in TRAFFIC_PATHS
        }
        evidence["phases"].append({
            "name": "prepare_default",
            "status": "PASS",
            "warnings": _jsonable(warnings),
            "resolved": _jsonable(resolved),
            "snapshot": _jsonable(initial),
        })

        first_context = {
            "participant_id": "QA_TASK_0003",
            "session_id": str(run_id),
            "condition_id": raw_condition.get("condition_id", "no_warning_control"),
            "trial_number": 1,
        }
        manager.run(experiment_context=first_context)
        first_delta = await _advance_manager(
            manager, update_once, sample_duration_s, max_updates
        )
        automation_first = bool(manager.ego_controller.automation_active)
        first_control = _jsonable(manager.ego_controller.control_snapshot())
        manager.timeline.stop()
        await update_once()
        later = snapshotter(stage)
        evidence["phases"].append({
            "name": "first_movement",
            "status": "PASS",
            "manager_delta_time_s": first_delta,
            "automation_active": automation_first,
            "ego_control": first_control,
            "snapshot": _jsonable(later),
        })

        if not manager.reset_trial():
            raise ProbeFailure("ScenarioManager reset_trial returned false")
        reset = snapshotter(stage)
        reset_state_ok = (
            not bool(manager.timeline.is_playing())
            and math.isclose(float(manager.simulation_time), 0.0, abs_tol=1e-9)
        )
        if not reset_state_ok:
            raise ProbeFailure("Reset did not leave a stopped timeline and zero manager time")
        evidence["phases"].append({
            "name": "reset",
            "status": "PASS",
            "timeline_playing": bool(manager.timeline.is_playing()),
            "manager_time_s": float(manager.simulation_time),
            "snapshot": _jsonable(reset),
        })

        restart_context = dict(first_context, trial_number=2)
        manager.run(experiment_context=restart_context)
        restart_delta = await _advance_manager(
            manager, update_once, sample_duration_s, max_updates
        )
        automation_restart = bool(manager.ego_controller.automation_active)
        restart_control = _jsonable(manager.ego_controller.control_snapshot())
        manager.timeline.stop()
        await update_once()
        restart_later = snapshotter(stage)
        evidence["phases"].append({
            "name": "restart_movement",
            "status": "PASS",
            "manager_delta_time_s": restart_delta,
            "automation_active": automation_restart,
            "ego_control": restart_control,
            "snapshot": _jsonable(restart_later),
        })

        if not manager.reset_trial():
            raise ProbeFailure("Final reset_trial returned false")
        manager.shutdown()
        manager = None

        reconnect_manager = manager_factory(stage)
        reconnect_manager_count = len(reconnect_manager.traffic)
        reconnect_ok, reconnect_errors, reconnect_warnings, _ = reconnect_manager.prepare_trial(
            raw_scenario, raw_condition
        )
        if not reconnect_ok:
            raise ProbeFailure(
                f"Reconnect prepare failed: errors={reconnect_errors!r}, "
                f"warnings={reconnect_warnings!r}"
            )
        direct_roots = traffic_root_counter(stage)
        evidence["phases"].append({
            "name": "reconnect_duplicate_count",
            "status": "PASS",
            "direct_traffic_root_paths": _jsonable(direct_roots),
            "manager_count": reconnect_manager_count,
        })
        reconnect_manager.shutdown()
        reconnect_manager = None

        evaluated = evaluate_lifecycle(
            initial,
            later,
            reset,
            restart_later,
            first_delta,
            restart_delta,
            speeds,
            direct_roots,
            initial_manager_count,
            reconnect_manager_count,
            (automation_first, automation_restart),
        )
        evidence.update(evaluated)
        evidence["status"] = "PASS" if evidence["passed"] else "FAIL"
    except Exception as exc:
        evidence["status"] = "FAIL"
        evidence["passed"] = False
        evidence["exception"] = {
            "type": type(exc).__name__,
            "message": str(exc),
            "traceback": traceback.format_exc(),
        }
    finally:
        for owned_manager in (manager, reconnect_manager):
            if owned_manager is None:
                continue
            try:
                owned_manager.shutdown()
            except Exception as exc:
                evidence["cleanup"]["passed"] = False
                evidence["cleanup"]["errors"].append(
                    f"{type(exc).__name__}: {exc}"
                )
        if not evidence["cleanup"]["passed"]:
            evidence["status"] = "FAIL"
            evidence["passed"] = False
        evidence["finished_utc"] = _utc_now()
    return evidence


def collect_stage_snapshot(stage: Any) -> dict[str, dict[str, Any]]:
    """Collect composed runtime path/type/physics/position/AABB evidence in Kit."""
    from pxr import Usd, UsdGeom, UsdPhysics  # type: ignore

    cache = UsdGeom.BBoxCache(
        Usd.TimeCode.Default(),
        [UsdGeom.Tokens.default_, UsdGeom.Tokens.guide],
        useExtentsHint=False,
        ignoreVisibility=True,
    )
    snapshot = {}
    for path in (EGO_PATH, *TRAFFIC_PATHS):
        prim = stage.GetPrimAtPath(path)
        if not prim.IsValid():
            continue
        matrix = UsdGeom.Xformable(prim).ComputeLocalToWorldTransform(Usd.TimeCode.Default())
        translation = matrix.ExtractTranslation()
        bound = cache.ComputeWorldBound(prim).ComputeAlignedRange()
        minimum = bound.GetMin()
        maximum = bound.GetMax()
        collider = stage.GetPrimAtPath(f"{path}/CollisionEnvelope")
        snapshot[path] = {
            "type_name": prim.GetTypeName(),
            "world_position_m": [float(translation[i]) / 100.0 for i in range(3)],
            "world_aabb_m": {
                "min": [float(minimum[i]) / 100.0 for i in range(3)],
                "max": [float(maximum[i]) / 100.0 for i in range(3)],
            },
            "rigid_body": prim.HasAPI(UsdPhysics.RigidBodyAPI),
            "rigid_body_enabled": bool(prim.GetAttribute("physics:rigidBodyEnabled").Get()),
            "kinematic_enabled": bool(prim.GetAttribute("physics:kinematicEnabled").Get()),
            "collision_enabled": bool(prim.GetAttribute("physics:collisionEnabled").Get()),
            "collision_envelope_valid": collider.IsValid(),
            "collision_envelope_enabled": bool(
                collider.IsValid() and collider.GetAttribute("physics:collisionEnabled").Get()
            ),
        }
    return snapshot


def count_direct_traffic_roots(stage: Any) -> list[str]:
    """Return direct DrivingDemo children using the traffic controller schemas."""
    from pxr import UsdPhysics  # type: ignore

    driving_demo = stage.GetPrimAtPath("/World/DrivingDemo")
    if not driving_demo.IsValid():
        return []
    return sorted(
        str(prim.GetPath())
        for prim in driving_demo.GetChildren()
        if prim.HasAPI(UsdPhysics.RigidBodyAPI)
        and prim.HasAPI(UsdPhysics.CollisionAPI)
    )


async def _run_runtime_probe() -> None:
    import carb  # type: ignore
    import carb.settings  # type: ignore
    import omni.kit.app  # type: ignore
    import omni.usd  # type: ignore

    settings = carb.settings.get_settings()
    app = omni.kit.app.get_app()
    run_id = settings.get_as_string("/llmPdaQa/runId") or "missing-run-id"
    evidence_path_text = settings.get_as_string("/llmPdaQa/evidencePath")
    scene_path_text = settings.get_as_string("/llmPdaQa/scenePath")
    evidence_path = Path(evidence_path_text) if evidence_path_text else None
    evidence = None
    try:
        from llm_pda_simulator import experiment_logger as logger_module  # type: ignore
        from llm_pda_simulator.condition_model import DEFAULT_CONDITION  # type: ignore
        from llm_pda_simulator.scenario_manager import ScenarioManager  # type: ignore
        from llm_pda_simulator.scenario_model import DEFAULTS  # type: ignore

        if evidence_path is None:
            raise ProbeFailure("Missing /llmPdaQa/evidencePath")
        if not scene_path_text:
            raise ProbeFailure("Missing /llmPdaQa/scenePath")
        logger_module.EXPERIMENT_DIR = evidence_path.parent / "experiment_data"
        usd_context = omni.usd.get_context()
        open_result = await usd_context.open_stage_async(scene_path_text)
        if not _async_result_succeeded(open_result):
            raise ProbeFailure(f"Could not open TASK-0003 scene: {open_result!r}")
        for _ in range(5):
            await app.next_update_async()
        stage = usd_context.get_stage()
        if stage is None:
            raise ProbeFailure("TASK-0003 scene open completed without a stage")
        evidence = await execute_manager_lifecycle(
            manager_factory=ScenarioManager,
            stage=stage,
            raw_scenario=DEFAULTS,
            raw_condition=DEFAULT_CONDITION,
            update_once=app.next_update_async,
            snapshotter=collect_stage_snapshot,
            traffic_root_counter=count_direct_traffic_roots,
            run_id=run_id,
        )
    except Exception as exc:
        evidence = {
            "schema": SCHEMA,
            "run_id": str(run_id),
            "started_utc": _utc_now(),
            "finished_utc": _utc_now(),
            "status": "FAIL",
            "passed": False,
            "phases": [],
            "exception": {
                "type": type(exc).__name__,
                "message": str(exc),
                "traceback": traceback.format_exc(),
            },
            "cleanup": {"passed": False, "errors": ["orchestration_not_started"]},
        }
    exit_code = 0 if evidence.get("status") == "PASS" and evidence.get("passed") else 1
    if evidence_path is not None:
        try:
            _write_evidence(evidence_path, evidence)
        except Exception:
            exit_code = 1
            carb.log_error(
                "LLM_PDA_TASK_0003 EVIDENCE_WRITE_FAILURE " + traceback.format_exc()
            )
    carb.log_info(
        f"LLM_PDA_TASK_0003 RUN_END run_id={run_id} "
        f"status={evidence.get('status')} evidence={evidence_path_text or 'MISSING'}"
    )
    app.post_uncancellable_quit(exit_code)


def main() -> None:
    asyncio.ensure_future(_run_runtime_probe())



if __name__ == "__main__":
    main()
