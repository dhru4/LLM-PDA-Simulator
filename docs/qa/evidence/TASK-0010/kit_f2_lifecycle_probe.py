"""Independent real-Kit lifecycle probe for TASK-0010 F2 QA cycle 1."""
from __future__ import annotations

import asyncio
import importlib
import json
import os
import traceback
from datetime import datetime, timezone
from pathlib import Path

import carb
import carb.settings
import omni.kit.app
import omni.usd


EXTENSION_ID = "llm_pda.simulator-0.8.0"
RUN_MARKER = "LLM_PDA_F2_QA RUN_START"
END_MARKER = "LLM_PDA_F2_QA RUN_END"


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _jsonable(value):
    if value is None or isinstance(value, (str, int, float, bool)):
        return value
    if isinstance(value, dict):
        return {str(key): _jsonable(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [_jsonable(item) for item in value]
    if hasattr(value, "value"):
        return _jsonable(value.value)
    if hasattr(value, "to_dict"):
        return _jsonable(value.to_dict())
    return str(value)


def _write(path: Path, value: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(value, indent=2, sort_keys=True), encoding="utf-8")
    os.replace(temporary, path)


def _check(evidence: dict, name: str, passed: bool, expected, observed) -> None:
    evidence["checks"].append(
        {
            "name": name,
            "status": "PASS" if passed else "FAIL",
            "expected": _jsonable(expected),
            "observed": _jsonable(observed),
            "timestamp_utc": _utc_now(),
        }
    )
    if not passed:
        raise RuntimeError(f"{name} failed: {observed!r}")


async def _updates(app, count: int) -> None:
    for _ in range(count):
        await app.next_update_async()


async def _run() -> None:
    settings = carb.settings.get_settings()
    app = omni.kit.app.get_app()
    evidence_path = Path(settings.get_as_string("/llmPdaF2/evidencePath"))
    scene_path = Path(settings.get_as_string("/llmPdaF2/scenePath")).resolve()
    extension_root = Path(settings.get_as_string("/llmPdaF2/extensionRoot")).resolve()
    scenario_path = Path(settings.get_as_string("/llmPdaF2/scenarioPath")).resolve()
    condition_path = Path(settings.get_as_string("/llmPdaF2/conditionPath")).resolve()
    run_id = settings.get_as_string("/llmPdaF2/runId")
    evidence = {
        "schema": "llm_pda_f2_kit_lifecycle_probe_v1",
        "run_id": run_id,
        "started_utc": _utc_now(),
        "finished_utc": None,
        "status": "RUNNING",
        "checks": [],
        "exception": None,
    }
    exit_code = 1
    services = []
    try:
        carb.log_info(f"{RUN_MARKER} run_id={run_id}")
        await _updates(app, 5)
        extension_manager = app.get_extension_manager()
        enabled_id = extension_manager.get_enabled_extension_id("llm_pda.simulator")
        resolved_root = Path(extension_manager.get_extension_path(enabled_id)).resolve()
        module = importlib.import_module("llm_pda_simulator.study_service")
        module_path = Path(module.__file__).resolve()
        _check(
            evidence,
            "repository_extension_provenance",
            enabled_id == EXTENSION_ID
            and resolved_root == extension_root
            and extension_root in module_path.parents,
            {"enabled_id": EXTENSION_ID, "root": str(extension_root)},
            {"enabled_id": enabled_id, "root": str(resolved_root), "module": str(module_path)},
        )

        context = omni.usd.get_context()
        opened = await context.open_stage_async(str(scene_path))
        await _updates(app, 5)
        stage = context.get_stage()
        _check(evidence, "saved_scene_open", bool(opened[0] if isinstance(opened, tuple) else opened) and stage is not None, True, opened)

        from llm_pda_simulator.platform_contracts import (
            ConditionDefinition,
            LabProfile,
            ScenarioDefinition,
            SceneInterfaceManifest,
            StudyDefinition,
        )
        from llm_pda_simulator.platform_runtime import RuntimeState
        from llm_pda_simulator.study_service import StudyService

        raw_scenario = json.loads(scenario_path.read_text(encoding="utf-8"))
        raw_condition = json.loads(condition_path.read_text(encoding="utf-8"))
        scenario = ScenarioDefinition.from_mapping(raw_scenario)
        condition = ConditionDefinition.from_mapping(raw_condition)
        study = StudyDefinition(
            "qa.f2.study",
            (scenario.scenario_id,),
            (condition.condition_id,),
            required_scene_roles=("ego_vehicle",),
        )
        lab = LabProfile("qa.f2.lab", {})
        scene_manifest = SceneInterfaceManifest(
            "qa.f2.scene", {"ego_vehicle": "/World/WizardVehicle1/Vehicle"}
        )

        service = StudyService.for_stage(stage)
        services.append(service)
        first_manager = service._runtime._manager
        _check(evidence, "lazy_gui_compatible_service_creation", first_manager is not None, "one attached ScenarioManager", type(first_manager).__name__)
        service.load(study, scenario, condition, lab, scene_manifest)
        validation = service.validate()
        preflight = service.preflight()
        plan = service.resolve(seed=2002, plan_id="qa.f2.trial.001")
        armed = service.arm(plan.content_digest)
        _check(
            evidence,
            "exact_f1_plan_prepare_and_arm",
            validation.ok and preflight.ok and armed is plan and service.status().state is RuntimeState.ARMED,
            {"digest": plan.content_digest, "state": "armed"},
            {"validation": validation, "preflight": preflight, "digest": armed.content_digest, "status": service.status()},
        )

        service.start({"participant_id": "QA_F2", "session_id": "KIT", "trial_number": 2002})
        await _updates(app, 12)
        running_runtime = service.status()
        running_manager = service.trial_status()
        _check(
            evidence,
            "start_update_status_parity",
            running_runtime.state is RuntimeState.RUNNING
            and str(running_manager["state"]) in ("AUTOMATED_DRIVING", "TrialState.AUTOMATED_DRIVING")
            and first_manager.logger.active,
            {"runtime": "running", "manager": "AUTOMATED_DRIVING", "logger_active": True},
            {"runtime": running_runtime, "manager": running_manager, "logger_active": first_manager.logger.active},
        )

        reset_result = service.reset()
        await _updates(app, 5)
        reset_runtime = service.status()
        reset_manager = service.trial_status()
        _check(
            evidence,
            "deterministic_reset_epoch_cleanup",
            reset_result is True
            and reset_runtime.state is RuntimeState.ARMED
            and reset_runtime.epoch == 1
            and str(reset_manager["state"]) in ("READY", "TrialState.READY")
            and not first_manager.logger.active,
            {"result": True, "runtime": "armed", "epoch": 1, "manager": "READY", "logger_active": False},
            {"result": reset_result, "runtime": reset_runtime, "manager": reset_manager, "logger_active": first_manager.logger.active},
        )

        service.start({"participant_id": "QA_F2", "session_id": "KIT", "trial_number": 2003})
        await _updates(app, 8)
        service.abort()
        await _updates(app, 4)
        aborted_runtime = service.status()
        aborted_manager = service.trial_status()
        _check(
            evidence,
            "restart_abort_status_log_parity",
            aborted_runtime.state is RuntimeState.ABORTED
            and str(aborted_manager["state"]) in ("ABORTED", "TrialState.ABORTED")
            and not first_manager.logger.active,
            {"runtime": "aborted", "manager": "ABORTED", "logger_active": False},
            {"runtime": aborted_runtime, "manager": aborted_manager, "logger_active": first_manager.logger.active},
        )

        events = service.events()
        sequences = [event.sequence for event in events]
        _check(
            evidence,
            "ordered_immutable_lifecycle_events",
            isinstance(events, tuple)
            and sequences == list(range(1, len(events) + 1))
            and tuple(event.command for event in events)
            == ("load", "validate", "preflight", "resolve", "arm", "start", "reset", "start", "abort"),
            "ordered immutable tuple with exact command trace",
            {"type": type(events).__name__, "sequences": sequences, "commands": [event.command for event in events]},
        )

        service.shutdown()
        service.shutdown()
        _check(
            evidence,
            "idempotent_service_cleanup",
            service.status().closed
            and service._runtime._manager is None
            and first_manager._subscription is None,
            "closed, manager detached, update subscription released",
            {"status": service.status(), "manager": service._runtime._manager, "subscription": first_manager._subscription},
        )

        closed = await context.close_stage_async()
        await _updates(app, 4)
        reopened = await context.open_stage_async(str(scene_path))
        await _updates(app, 5)
        second_stage = context.get_stage()
        second_service = StudyService.for_stage(second_stage)
        services.append(second_service)
        second_manager = second_service._runtime._manager
        prepared = second_service.prepare_trial(raw_scenario, raw_condition)
        second_service.shutdown()
        _check(
            evidence,
            "stage_recreation_releases_old_and_owns_one_new_manager",
            bool(closed[0] if isinstance(closed, tuple) else closed)
            and bool(reopened[0] if isinstance(reopened, tuple) else reopened)
            and second_manager is not first_manager
            and prepared[0] is True
            and second_manager._subscription is None,
            "old manager released; one distinct recreated manager prepared and released",
            {"closed": closed, "reopened": reopened, "distinct": second_manager is not first_manager, "prepared": prepared[0], "subscription": second_manager._subscription},
        )

        extension_manager.set_extension_enabled_immediate(EXTENSION_ID, False)
        await _updates(app, 4)
        disabled = not extension_manager.is_extension_enabled(EXTENSION_ID)
        extension_manager.set_extension_enabled_immediate(EXTENSION_ID, True)
        await _updates(app, 5)
        reenabled = extension_manager.is_extension_enabled(EXTENSION_ID)
        _check(
            evidence,
            "extension_disable_reenable_no_stale_service",
            disabled and reenabled and all(service.status().closed for service in services),
            {"disabled": True, "reenabled": True, "all_test_services_closed": True},
            {"disabled": disabled, "reenabled": reenabled, "services": [service.status() for service in services]},
        )

        evidence["status"] = "PASS"
        exit_code = 0
    except Exception as exc:
        evidence["status"] = "FAIL"
        evidence["exception"] = {
            "type": type(exc).__name__,
            "message": str(exc),
            "traceback": traceback.format_exc(),
        }
        carb.log_error(f"LLM_PDA_F2_QA FAILURE run_id={run_id}: {traceback.format_exc()}")
    finally:
        for service in services:
            try:
                service.shutdown()
            except Exception:
                pass
        try:
            context = omni.usd.get_context()
            if context.get_stage() is not None:
                await context.close_stage_async()
                await _updates(app, 3)
        except Exception:
            pass
        evidence["finished_utc"] = _utc_now()
        _write(evidence_path, evidence)
        carb.log_info(f"{END_MARKER} run_id={run_id} status={evidence['status']}")
        app.post_uncancellable_quit(exit_code)


asyncio.ensure_future(_run())
