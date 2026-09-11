"""Focused real-Kit reproduction of F4 canonical manual-start behavior."""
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


def _utc():
    return datetime.now(timezone.utc).isoformat()


def _write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(value, indent=2, sort_keys=True, default=str), encoding="utf-8")
    os.replace(tmp, path)


async def _updates(app, count):
    for _ in range(count):
        await app.next_update_async()


async def _run():
    app = omni.kit.app.get_app()
    settings = carb.settings.get_settings()
    run_id = settings.get_as_string("/llmPdaF4Repro/runId")
    evidence_path = Path(settings.get_as_string("/llmPdaF4Repro/evidencePath")).resolve()
    scene_path = Path(settings.get_as_string("/llmPdaF4Repro/scenePath")).resolve()
    extension_root = Path(settings.get_as_string("/llmPdaF4Repro/extensionRoot")).resolve()
    condition_path = Path(settings.get_as_string("/llmPdaF4Repro/conditionPath")).resolve()
    evidence = {"schema":"llm_pda_f4_manual_start_repro_v1","run_id":run_id,"started_utc":_utc(),"status":"RUNNING","observed":{},"exception":None}
    exit_code = 1
    service = None
    try:
        carb.log_info(f"LLM_PDA_F4_MANUAL_REPRO RUN_START run_id={run_id}")
        ext_mgr = app.get_extension_manager()
        enabled_id = ext_mgr.get_enabled_extension_id("llm_pda.simulator")
        resolved_root = Path(ext_mgr.get_extension_path(enabled_id)).resolve()
        module = importlib.import_module("llm_pda_simulator.scenario_manager")
        provenance = enabled_id == "llm_pda.simulator-0.8.0" and resolved_root == extension_root and extension_root in Path(module.__file__).resolve().parents
        opened = await omni.usd.get_context().open_stage_async(str(scene_path))
        await _updates(app, 6)
        from llm_pda_simulator import experiment_logger as logger_module
        from llm_pda_simulator.platform_contracts import ConditionDefinition, LabProfile, ScenarioDefinition, SceneInterfaceManifest, StudyDefinition
        from llm_pda_simulator.runtime_mode import RuntimeMode
        from llm_pda_simulator.scenario_model import DEFAULTS, normalize_scenario
        from llm_pda_simulator.study_service import StudyService
        logger_module.EXPERIMENT_DIR = evidence_path.parent / "experiment_data"
        raw = json.loads(json.dumps(DEFAULTS))
        raw["ego"]["automated_on_run"] = False
        condition_raw = json.loads(condition_path.read_text(encoding="utf-8"))
        scenario = ScenarioDefinition.from_mapping(raw)
        condition = ConditionDefinition.from_mapping(condition_raw)
        study = StudyDefinition("qa.f4.manual.repro",(scenario.scenario_id,),(condition.condition_id,),required_scene_roles=("ego_vehicle",))
        lab = LabProfile("qa.f4.manual.lab", {})
        scene = SceneInterfaceManifest("qa.f4.manual.scene", {"ego_vehicle":"/World/WizardVehicle1/Vehicle"})
        service = StudyService.for_stage(omni.usd.get_context().get_stage())
        manager = service._runtime._manager
        service.load(study, scenario, condition, lab, scene)
        service.select_runtime_mode(RuntimeMode.PARTICIPANT)
        validation = service.validate(); preflight = service.preflight()
        plan = service.resolve(seed=4212, plan_id="qa.f4.manual.repro")
        service.arm(plan.content_digest)
        plan_manual = bool(plan.scenario_snapshot["ego"]["automated_on_run"])
        manager_manual = bool(manager.active_scenario["ego"]["automated_on_run"])
        direct_normalized = bool(normalize_scenario(plan.scenario_snapshot)["ego"]["automated_on_run"])
        service.start({"participant_id":"QA_F4","session_id":run_id,"trial_number":4212,"condition_id":condition_raw["condition_id"]})
        await _updates(app, 2)
        controls = dict(manager.ego_authority.control_snapshot())
        observed = {
            "repository_provenance": provenance,
            "scene_open": bool(opened[0] if isinstance(opened, tuple) else opened),
            "runtime_mode": service.status().runtime_mode.value,
            "validation_ok": validation.ok,
            "preflight_ok": preflight.ok,
            "plan_snapshot_automated_on_run": plan_manual,
            "plan_snapshot_type": type(plan.scenario_snapshot).__name__,
            "normalize_plan_snapshot_automated_on_run": direct_normalized,
            "manager_active_automated_on_run": manager_manual,
            "active_source": manager.ego_authority.active_source_id,
            "automation_active": manager.ego_authority.automation_active,
            "controls": controls,
        }
        evidence["observed"] = observed
        passed = provenance and observed["scene_open"] and not plan_manual and not manager_manual and observed["active_source"] == "keyboard-manual" and not observed["automation_active"] and all(abs(float(v)) <= 1e-8 for v in controls.values())
        evidence["status"] = "PASS" if passed else "FAIL"
        evidence["expected"] = {"plan_snapshot_automated_on_run":False,"manager_active_automated_on_run":False,"active_source":"keyboard-manual","automation_active":False,"all_controls":0.0}
        exit_code = 0 if passed else 1
        if not passed:
            carb.log_error(f"LLM_PDA_F4_MANUAL_REPRO FAILURE run_id={run_id}: expected manual start, observed {observed}")
    except Exception as exc:
        evidence["status"] = "TEST_ERROR"
        evidence["exception"] = {"type":type(exc).__name__,"message":str(exc),"traceback":traceback.format_exc()}
        carb.log_error(f"LLM_PDA_F4_MANUAL_REPRO TEST_ERROR run_id={run_id}: {traceback.format_exc()}")
    finally:
        if service is not None:
            try: service.shutdown()
            except Exception: pass
        try:
            context = omni.usd.get_context()
            if context.get_stage() is not None:
                await context.close_stage_async(); await _updates(app, 3)
        except Exception: pass
        evidence["finished_utc"] = _utc()
        _write(evidence_path, evidence)
        carb.log_info(f"LLM_PDA_F4_MANUAL_REPRO RUN_END run_id={run_id} status={evidence['status']}")
        app.post_uncancellable_quit(exit_code)


asyncio.ensure_future(_run())
