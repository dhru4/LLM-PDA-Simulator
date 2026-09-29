"""Independent real-Kit F4 runtime-mode and ego-authority acceptance probe."""
from __future__ import annotations

import asyncio
import csv
from dataclasses import FrozenInstanceError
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
RUN_START = "LLM_PDA_F4_QA RUN_START"
RUN_END = "LLM_PDA_F4_QA RUN_END"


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
        "name": name,
        "status": "PASS" if passed else "FAIL",
        "expected": _jsonable(expected),
        "observed": _jsonable(observed),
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


async def _run():
    settings = carb.settings.get_settings()
    app = omni.kit.app.get_app()
    evidence_path = Path(settings.get_as_string("/llmPdaF4/evidencePath")).resolve()
    scene_path = Path(settings.get_as_string("/llmPdaF4/scenePath")).resolve()
    extension_root = Path(settings.get_as_string("/llmPdaF4/extensionRoot")).resolve()
    condition_path = Path(settings.get_as_string("/llmPdaF4/conditionPath")).resolve()
    run_id = settings.get_as_string("/llmPdaF4/runId")
    evidence = {
        "schema": "llm_pda_f4_kit_lifecycle_probe_v1",
        "run_id": run_id,
        "started_utc": _utc(),
        "finished_utc": None,
        "status": "RUNNING",
        "checks": [],
        "exception": None,
    }
    exit_code = 1
    services = []
    try:
        carb.log_info(f"{RUN_START} run_id={run_id}")
        await _updates(app, 5)
        ext_mgr = app.get_extension_manager()
        enabled_id = ext_mgr.get_enabled_extension_id("llm_pda.simulator")
        resolved_root = Path(ext_mgr.get_extension_path(enabled_id)).resolve()
        module = importlib.import_module("llm_pda_simulator.ego_control_authority")
        _check(
            evidence,
            "repository_extension_provenance",
            enabled_id == EXTENSION_ID
            and resolved_root == extension_root
            and extension_root in Path(module.__file__).resolve().parents,
            {"id": EXTENSION_ID, "root": str(extension_root)},
            {"id": enabled_id, "root": str(resolved_root), "module": module.__file__},
        )

        context = omni.usd.get_context()
        opened = await context.open_stage_async(str(scene_path))
        await _updates(app, 6)
        stage = context.get_stage()
        _check(
            evidence,
            "saved_highway_scene_open",
            bool(opened[0] if isinstance(opened, tuple) else opened) and stage is not None,
            True,
            opened,
        )

        from llm_pda_simulator import experiment_logger as logger_module
        from llm_pda_simulator.actor_ownership import OwnershipError
        from llm_pda_simulator.ego_control_authority import EgoAuthorityError
        from llm_pda_simulator.platform_contracts import (
            ConditionDefinition,
            LabProfile,
            ScenarioDefinition,
            SceneInterfaceManifest,
            StudyDefinition,
        )
        from llm_pda_simulator.platform_runtime import CommandRejectedError, RuntimeState
        from llm_pda_simulator.runtime_mode import RuntimeMode
        from llm_pda_simulator.scenario_model import DEFAULTS
        from llm_pda_simulator.study_service import StudyService

        output_root = evidence_path.parent / "experiment_data"
        output_root.mkdir(parents=True, exist_ok=True)
        logger_module.EXPERIMENT_DIR = output_root

        raw_condition = json.loads(condition_path.read_text(encoding="utf-8"))
        raw_auto = json.loads(json.dumps(DEFAULTS))
        raw_manual = json.loads(json.dumps(DEFAULTS))
        raw_manual["ego"]["automated_on_run"] = False

        def definitions(raw_scenario, mode):
            scenario = ScenarioDefinition.from_mapping(raw_scenario)
            condition = ConditionDefinition.from_mapping(raw_condition)
            study = StudyDefinition(
                f"qa.f4.{mode.value.lower()}.study",
                (scenario.scenario_id,),
                (condition.condition_id,),
                required_scene_roles=("ego_vehicle",),
            )
            lab = LabProfile(f"qa.f4.{mode.value.lower()}.lab", {})
            scene = SceneInterfaceManifest(
                f"qa.f4.{mode.value.lower()}.scene",
                {"ego_vehicle": "/World/WizardVehicle1/Vehicle"},
            )
            return study, scenario, condition, lab, scene

        service = StudyService.for_stage(stage)
        services.append(service)
        manager = service._runtime._manager
        _check(
            evidence,
            "single_manager_authority_and_actor_lease",
            manager is not None
            and manager.ego_authority._actuator is manager.ego_controller
            and len([r for r in manager.actor_ownership.registrations() if r.actor_id == "ego"]) == 1
            and len([l for l in manager.actor_ownership.active_leases() if l.actor_id == "ego"]) == 1
            and [r.owner_id for r in manager.actor_ownership.registrations() if r.actor_id == "ego"] == ["ego-control-authority"],
            "one ScenarioManager, one EgoControlAuthority, one compatibility actuator, one current ego actor lease",
            {
                "manager": type(manager).__name__,
                "authority": type(manager.ego_authority).__name__,
                "actuator": type(manager.ego_controller).__name__,
                "registrations": manager.actor_ownership.registrations(),
                "leases": manager.actor_ownership.active_leases(),
            },
        )

        mode_results = []
        saved_files = []
        first_saved = None
        first_saved_bytes = None
        select_required = False
        for index, mode in enumerate(RuntimeMode):
            raw = raw_manual if mode is RuntimeMode.PARTICIPANT else raw_auto
            defs = definitions(raw, mode)
            service.load(*defs)
            validation = service.validate()
            preflight = service.preflight()
            if index == 0:
                try:
                    service.resolve(seed=4100, plan_id="qa.f4.explicit")
                except RuntimeError:
                    select_required = True
            service.select_runtime_mode(mode)
            plan = service.resolve(seed=4100, plan_id="qa.f4.mode")
            alternate = next(item for item in RuntimeMode if item is not mode)
            rejected_resolved = False
            try:
                service.select_runtime_mode(alternate)
            except CommandRejectedError:
                rejected_resolved = True
            service.arm(plan.content_digest)
            rejected_armed = False
            try:
                service.select_runtime_mode(alternate)
            except CommandRejectedError:
                rejected_armed = True
            context_record = {
                "participant_id": "QA_F4",
                "session_id": run_id,
                "trial_number": 4100,
                "condition_id": raw_condition["condition_id"],
            }
            service.start(context_record)
            rejected_running = False
            try:
                service.select_runtime_mode(alternate)
            except CommandRejectedError:
                rejected_running = True

            detail = {
                "mode": mode.value,
                "plan_digest": plan.content_digest,
                "plan_schema": plan.SCHEMA,
                "runtime_status": service.status(),
                "rejected_resolved": rejected_resolved,
                "rejected_armed": rejected_armed,
                "rejected_running": rejected_running,
            }

            if mode is RuntimeMode.AUTHORING:
                await _advance(app, manager, 0.12)
                before = manager.ego_authority.active_source_id
                manager.trigger_tor(manager.simulation_time, release_automation=False, reason="qa_tor_no_release")
                await _updates(app, 2)
                detail["tor_without_release"] = {
                    "source_before": before,
                    "source_after": manager.ego_authority.active_source_id,
                    "state": manager.trial_state.state,
                    "pending_manual": manager._pending_manual_after_tor,
                }
                service.finalize(
                    time_s=manager.simulation_time,
                    reason="qa_authoring_complete",
                    stop_timeline=False,
                )
            elif mode is RuntimeMode.PARTICIPANT:
                await _updates(app, 2)
                controls = manager.ego_authority.control_snapshot()
                detail["manual_start"] = {
                    "source": manager.ego_authority.active_source_id,
                    "automation": manager.ego_authority.automation_active,
                    "controls": controls,
                }
                service.abort()
            elif mode is RuntimeMode.VALIDATION:
                manager.timeline.stop()
                ego_cfg = manager.active_scenario["ego"]
                expected_accel = min(
                    float(ego_cfg.get("max_throttle", 0.65)),
                    float(ego_cfg.get("speed_feedforward", 0.12))
                    + float(ego_cfg.get("speed_kp_throttle", 0.06))
                    * float(ego_cfg.get("target_speed_mps", 0.0)),
                )
                manager.ego_authority.update(0.1, time_s=0.1)
                numeric = manager.ego_authority.control_snapshot()
                zero_before = dict(numeric)
                manager.ego_authority.update(0.0, time_s=0.1)
                zero_after = dict(manager.ego_authority.control_snapshot())
                physical_source_before = manager.ego_authority.active_source_id
                manager.ego_authority.record_physical_input(
                    manager.ego_authority.MANUAL_SOURCE_ID,
                    channel="steer",
                    value=0.2,
                    threshold=0.05,
                    time_s=0.1,
                )
                manager._flush_ego_provenance()
                physical_source_after = manager.ego_authority.active_source_id
                old_epoch = manager.ego_authority.epoch
                old_source_lease = manager.ego_authority._active_lease
                old_request = manager.ego_authority.request_command(
                    old_source_lease, "qa_stale_probe", time_s=0.1
                )
                old_actor_lease = manager._ego_ownership_lease
                immutable = False
                try:
                    old_request.operation = "changed"
                except FrozenInstanceError:
                    immutable = True
                manager.timeline.play()
                await _advance(app, manager, 0.12)
                service.reset()
                reset_epoch = manager.ego_authority.epoch
                stale_source_rejected = False
                try:
                    manager.ego_authority.authorize_command(old_request, old_source_lease)
                except EgoAuthorityError:
                    stale_source_rejected = True
                stale_actor_rejected = False
                try:
                    manager.actor_ownership.authorize(old_actor_lease)
                except OwnershipError:
                    stale_actor_rejected = True
                current_ego_leases = [
                    lease for lease in manager.actor_ownership.active_leases()
                    if lease.actor_id == "ego"
                ]
                service.start(context_record)
                restart_epoch = manager.ego_authority.epoch
                await _advance(app, manager, 0.12)
                tor_time = float(manager.simulation_time)
                manager.trigger_tor(tor_time, release_automation=True, reason="qa_tor_release")
                immediate_state = manager.trial_state.state
                immediate_source = manager.ego_authority.active_source_id
                await _updates(app, 1)
                next_frame_state = manager.trial_state.state
                manager.ego_controller.steer_attr.Set(0.2)
                await _updates(app, 2)
                post_input_source = manager.ego_authority.active_source_id
                service.abort()
                detail["numeric_automation"] = {
                    "expected_accelerator": expected_accel,
                    "observed": numeric,
                    "zero_dt_unchanged": zero_before == zero_after,
                }
                detail["physical_evidence_no_implicit_transfer"] = {
                    "before": physical_source_before,
                    "after": physical_source_after,
                    "after_actual_input": post_input_source,
                }
                detail["reset_epoch"] = {
                    "old": old_epoch,
                    "reset": reset_epoch,
                    "restart": restart_epoch,
                    "source_stale_rejected": stale_source_rejected,
                    "actor_stale_rejected": stale_actor_rejected,
                    "current_ego_leases": current_ego_leases,
                    "request_immutable": immutable,
                }
                detail["tor_one_frame"] = {
                    "immediate_state": immediate_state,
                    "next_frame_state": next_frame_state,
                    "immediate_source": immediate_source,
                }
            else:
                await _advance(app, manager, 0.10)
                service.finalize(
                    time_s=manager.simulation_time,
                    reason="qa_replay_complete",
                    stop_timeline=False,
                )

            # Canonical finalize is applied at the manager's next update so
            # the last sample and terminal event retain accepted frame order.
            await _updates(app, 3)
            saved_csv = Path(manager.logger._last_saved_csv)
            saved_events = Path(manager.logger._last_saved_events)
            saved_files.append((saved_csv, saved_events))
            if first_saved is None:
                first_saved = (saved_csv, saved_events)
                first_saved_bytes = (saved_csv.read_bytes(), saved_events.read_bytes())
            mode_results.append(detail)
            if manager.timeline.is_playing():
                manager.timeline.stop()
                await _updates(app, 2)

        _check(
            evidence,
            "four_modes_select_freeze_and_persist",
            len(mode_results) == 4
            and [item["mode"] for item in mode_results] == [m.value for m in RuntimeMode]
            and mode_results[0]["plan_schema"] == "llm_pda_resolved_trial_plan_v2"
            and select_required
            and all(item["rejected_resolved"] and item["rejected_armed"] and item["rejected_running"] for item in mode_results)
            and all(item["runtime_status"].runtime_mode.value == item["mode"] for item in mode_results),
            "AUTHORING/PARTICIPANT/VALIDATION/REPLAY explicitly selected before resolve and frozen through run",
            {"select_required": select_required, "modes": mode_results},
        )

        authoring = mode_results[0]["tor_without_release"]
        participant = mode_results[1]["manual_start"]
        validation_detail = mode_results[2]
        numeric = validation_detail["numeric_automation"]
        reset = validation_detail["reset_epoch"]
        tor = validation_detail["tor_one_frame"]
        physical = validation_detail["physical_evidence_no_implicit_transfer"]
        _check(
            evidence,
            "automation_manual_tor_and_epoch_numeric_parity",
            authoring["source_before"] == "automation"
            and authoring["source_after"] == "automation"
            and not authoring["pending_manual"]
            and participant["source"] == "keyboard-manual"
            and not participant["automation"]
            and all(abs(float(value)) <= 1e-8 for value in participant["controls"].values())
            and math.isclose(float(numeric["observed"]["accelerator"]), float(numeric["expected_accelerator"]), abs_tol=1e-6)
            and math.isclose(float(numeric["observed"]["brake0"]), 0.0, abs_tol=1e-8)
            and numeric["zero_dt_unchanged"]
            and reset["reset"] == reset["old"] + 1
            and reset["restart"] == reset["reset"] + 1
            and reset["source_stale_rejected"]
            and reset["actor_stale_rejected"]
            and reset["request_immutable"]
            and len(reset["current_ego_leases"]) == 1
            and tor["immediate_state"] == "TOR"
            and tor["next_frame_state"] == "MANUAL_DRIVING"
            and tor["immediate_source"] == "keyboard-manual"
            and physical["before"] == physical["after"] == "automation"
            and physical["after_actual_input"] == "keyboard-manual",
            "unchanged automation/manual/TOR behavior, exact numeric controls, one-frame TOR, current epoch and no implicit transfer",
            {"authoring": authoring, "participant": participant, "validation": validation_detail},
        )

        unregistered_rejected = False
        conflict_rejected = False
        # Load a new armed run to exercise actual live fail-closed source acquisition.
        defs = definitions(raw_auto, RuntimeMode.VALIDATION)
        service.load(*defs)
        service.select_runtime_mode(RuntimeMode.VALIDATION)
        service.validate(); service.preflight()
        plan = service.resolve(seed=4101, plan_id="qa.f4.adversarial")
        service.arm(plan.content_digest)
        service.start({"participant_id":"QA_F4","session_id":run_id,"trial_number":4101,"condition_id":raw_condition["condition_id"]})
        try:
            manager.ego_authority.acquire("missing-source")
        except EgoAuthorityError:
            unregistered_rejected = True
        try:
            manager.ego_authority.acquire("keyboard-manual")
        except EgoAuthorityError:
            conflict_rejected = True
        service.abort()
        _check(
            evidence,
            "authority_fail_closed_adversarial",
            unregistered_rejected and conflict_rejected,
            "unregistered and conflicting sources rejected",
            {"unregistered_rejected": unregistered_rejected, "conflict_rejected": conflict_rejected},
        )

        latest_events = Path(manager.logger._last_saved_events)
        latest_csv = Path(manager.logger._last_saved_csv)
        payloads = [json.loads(events.read_text(encoding="utf-8")) for _, events in saved_files]
        validation_payloads = [p for p in payloads if p.get("runtime_mode") == "VALIDATION"]
        facts = {
            event["event_type"]
            for payload in validation_payloads
            for event in payload.get("events", [])
            if event["event_type"] in {
                "takeover_request_issued", "physical_input_detected",
                "authority_transition", "control_applied",
            }
        }
        all_fact_events = [
            event for payload in validation_payloads for event in payload.get("events", [])
            if event["event_type"] in facts
        ]
        first_input = [
            event for payload in validation_payloads for event in payload.get("events", [])
            if event["event_type"] == "first_driver_input"
        ]
        with saved_files[0][0].open("r", encoding="utf-8", newline="") as stream:
            csv_header = next(csv.reader(stream))
        first_unchanged = (
            first_saved[0].read_bytes() == first_saved_bytes[0]
            and first_saved[1].read_bytes() == first_saved_bytes[1]
        )
        _check(
            evidence,
            "persisted_provenance_legacy_csv_condition_and_nonoverwrite",
            facts == {
                "takeover_request_issued", "physical_input_detected",
                "authority_transition", "control_applied",
            }
            and all(
                {"runtime_mode", "source_id", "epoch", "time_s"}.issubset(event["details"])
                for event in all_fact_events
            )
            and bool(first_input)
            and all("takeover_response_time_s" in item["details"] for item in first_input)
            and len(csv_header) == len(manager.logger.fieldnames)
            and csv_header == manager.logger.fieldnames
            and all("condition_snapshot" in payload for payload in payloads)
            and first_unchanged
            and len({str(csv_path) for csv_path, _ in saved_files}) == len(saved_files),
            "four persisted provenance facts; first-input response; unchanged legacy CSV; Condition snapshot; no overwrite",
            {
                "facts": sorted(facts),
                "fact_event_count": len(all_fact_events),
                "first_input": first_input,
                "csv_columns": csv_header,
                "saved_files": saved_files,
                "first_unchanged": first_unchanged,
                "latest_csv": latest_csv,
                "latest_events": latest_events,
            },
        )

        registry = manager.actor_ownership
        service.shutdown(); service.shutdown()
        _check(
            evidence,
            "shutdown_cleanup_idempotent",
            registry.active_leases() == ()
            and manager._subscription is None
            and service._runtime._manager is None
            and service.status().closed,
            "zero actor leases, no subscription/manager, idempotent closed service",
            {"leases": registry.active_leases(), "subscription": manager._subscription, "runtime_manager": service._runtime._manager, "status": service.status()},
        )

        closed = await context.close_stage_async(); await _updates(app, 4)
        reopened = await context.open_stage_async(str(scene_path)); await _updates(app, 5)
        stage2 = context.get_stage()
        service2 = StudyService.for_stage(stage2); services.append(service2)
        manager2 = service2._runtime._manager
        manager2.timeline.stop()
        await _updates(app, 3)
        prepared2 = service2.prepare_trial(raw_auto, raw_condition, runtime_mode=RuntimeMode.PARTICIPANT)
        service2.shutdown()
        _check(
            evidence,
            "stage_reopen_distinct_manager_no_stale_authority",
            bool(closed[0] if isinstance(closed, tuple) else closed)
            and bool(reopened[0] if isinstance(reopened, tuple) else reopened)
            and manager2 is not manager
            and prepared2[0] is True
            and manager2._subscription is None
            and manager2.actor_ownership.active_leases() == (),
            True,
            {"closed": closed, "reopened": reopened, "distinct": manager2 is not manager, "prepared": prepared2, "subscription": manager2._subscription, "leases": manager2.actor_ownership.active_leases()},
        )

        ext_mgr.set_extension_enabled_immediate(EXTENSION_ID, False); await _updates(app, 4)
        disabled = not ext_mgr.is_extension_enabled(EXTENSION_ID)
        ext_mgr.set_extension_enabled_immediate(EXTENSION_ID, True); await _updates(app, 5)
        reenabled = ext_mgr.is_extension_enabled(EXTENSION_ID)
        _check(
            evidence,
            "extension_disable_reenable_no_duplicate_or_stale_runtime",
            disabled and reenabled and all(service.status().closed for service in services),
            {"disabled": True, "reenabled": True, "all_services_closed": True},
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
        carb.log_error(f"LLM_PDA_F4_QA FAILURE run_id={run_id}: {traceback.format_exc()}")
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
        evidence["finished_utc"] = _utc()
        _write(evidence_path, evidence)
        carb.log_info(f"{RUN_END} run_id={run_id} status={evidence['status']}")
        return exit_code



