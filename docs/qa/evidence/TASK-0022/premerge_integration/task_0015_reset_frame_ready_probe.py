"""Independent real-Kit acceptance probe for TASK-0015."""
from __future__ import annotations

import asyncio
import gc
import hashlib
import importlib
import importlib.util
import json
import os
import shutil
import time
import traceback
from datetime import datetime, timezone
from pathlib import Path

import carb
import carb.settings
import omni.kit.app
import omni.timeline
import omni.ui as ui
import omni.usd

EXTENSION_ID = "llm_pda.simulator-0.8.0"
START_MARKER = "LLM_PDA_TASK0015 RUN_START"
END_MARKER = "LLM_PDA_TASK0015 RUN_END"
TRAFFIC = ("CenterFrontVehicle", "CenterRearVehicle", "LeftFrontVehicle", "LeftRearVehicle", "RightFrontVehicle", "RightRearVehicle")
LANES = ("left", "center", "right")
RELATIONS = ("front", "rear")
PLACEMENTS = ("Gap", "TTC", "Absolute Z")
SIGNATURES = (
    ((False, False, False), "no_warning_control", ()),
    ((True, False, False), "fixed_visual_only", ("visual_text",)),
    ((False, True, False), "fixed_audio_only", ("auditory_tone",)),
    ((True, True, False), "fixed_visual_audio", ("visual_text", "auditory_tone")),
    ((False, False, True), "tactile_adapter_example", ("tactile",)),
)

class ProbeFailure(RuntimeError):
    pass

def utc():
    return datetime.now(timezone.utc).isoformat()

def jsonable(value):
    if value is None or isinstance(value, (str, int, float, bool)):
        return value
    if isinstance(value, dict):
        return {str(k): jsonable(v) for k, v in value.items()}
    if isinstance(value, (list, tuple, set)):
        return [jsonable(v) for v in value]
    if hasattr(value, "value"):
        return jsonable(value.value)
    if hasattr(value, "to_dict"):
        return jsonable(value.to_dict())
    return str(value)

def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(value, indent=2, sort_keys=True), encoding="utf-8")
    os.replace(tmp, path)

def check(evidence, name, passed, expected, observed):
    evidence["checks"].append({"name": name, "status": "PASS" if passed else "FAIL", "expected": jsonable(expected), "observed": jsonable(observed), "timestamp_utc": utc()})
    if not passed:
        raise ProbeFailure(f"{name}: expected={expected!r}, observed={observed!r}")

async def updates(count=3):
    for _ in range(count):
        await omni.kit.app.get_app().next_update_async()

async def wait_for(predicate, frames=600):
    for _ in range(frames):
        await omni.kit.app.get_app().next_update_async()
        value = predicate()
        if value:
            return value
    raise ProbeFailure("Timed out waiting for runtime state")

def set_combo(combo, choices, value):
    combo.model.get_item_value_model().set_value(int(tuple(choices).index(value)))

def manager_of(editor):
    return None if editor.manager is None else editor.manager._runtime._manager

def find_editors(editor_type):
    return [value for value in gc.get_objects() if isinstance(value, editor_type) and value.monitor_label is not None]

def find_active_editors_across_reload():
    """Count live UI owners even when Kit reloads ScenarioEditor as a new class."""
    return [value for value in gc.get_objects()
            if type(value).__module__ == "llm_pda_simulator.scenario_editor"
            and type(value).__name__ == "ScenarioEditor"
            and getattr(value, "_ui_subscription", None) is not None]

def positions(manager):
    return {name: list(manager.world_adapter.read_actor(name).position_units) for name in TRAFFIC if manager.traffic_provider.is_enabled(name)}

def set_modalities(editor, signature):
    for model, value in zip((editor.condition_visual_model, editor.condition_audio_model, editor.condition_tactile_model), signature):
        model.set_value(bool(value))
    editor._refresh_condition_status()

def configure_editor(editor, *, trial, signature=(False, False, False), disabled=(), ego_lane="center", ego_speed=20.0, ego_start_z=0.0, automated=True, lane_hold=True, hazard_enabled=False, hazard_trigger="time", hazard_value=0.05, hazard_target="CenterFrontVehicle", hazard_speed=3.0, hazard_rate=5.0, tor_enabled=False, tor_trigger="time", tor_value=0.12, release=True, end_enabled=False, end_delay=0.30, placement_mode="Absolute Z"):
    editor.participant_model.set_value("QA_TASK0015")
    editor.session_model.set_value("runtime")
    editor.trial_number_model.set_value(int(trial))
    editor.ego_start_z_model.set_value(float(ego_start_z))
    set_combo(editor.ego_lane_combo, LANES, ego_lane)
    editor.ego_speed_model.set_value(float(ego_speed))
    editor.ego_auto_model.set_value(bool(automated))
    editor.ego_lane_hold_model.set_value(bool(lane_hold))
    lanes = ("center", "center", "left", "left", "right", "right")
    relations = ("front", "rear", "front", "rear", "front", "rear")
    z_values = (60.0, -25.0, 80.0, -30.0, 100.0, -35.0)
    for index, name in enumerate(TRAFFIC):
        widgets = editor.vehicle_widgets[name]
        widgets["enabled_model"].set_value(name not in set(disabled))
        set_combo(widgets["lane_combo"], LANES, lanes[index])
        set_combo(widgets["relation_combo"], RELATIONS, relations[index])
        set_combo(widgets["placement_combo"], PLACEMENTS, placement_mode)
        value = z_values[index] if placement_mode == "Absolute Z" else 20.0 + index * 4.0
        widgets["placement_model"].set_value(float(value))
        widgets["speed_model"].set_value(float(12.0 + index))
    editor.hazard_enabled_model.set_value(bool(hazard_enabled))
    set_combo(editor.hazard_trigger_combo, ("time", "front_ttc_below"), hazard_trigger)
    editor.hazard_trigger_value_model.set_value(float(hazard_value))
    set_combo(editor.hazard_target_combo, TRAFFIC, hazard_target)
    editor.hazard_target_speed_model.set_value(float(hazard_speed))
    editor.hazard_rate_model.set_value(float(hazard_rate))
    editor.tor_enabled_model.set_value(bool(tor_enabled))
    set_combo(editor.tor_trigger_combo, ("time", "front_ttc_below"), tor_trigger)
    editor.tor_trigger_value_model.set_value(float(tor_value))
    editor.tor_release_model.set_value(bool(release))
    editor.end_enabled_model.set_value(bool(end_enabled))
    editor.end_time_model.set_value(float(end_delay))
    set_modalities(editor, signature)

async def open_scene(scene_path):
    context = omni.usd.get_context()
    result = await context.open_stage_async(str(scene_path))
    await updates(8)
    return result, context.get_stage()

async def tier3(evidence, settings, paths):
    repo, scene, evidence_dir, extension_root = paths["repo"], paths["scene"], paths["evidence"].parent, paths["extension"]
    app = omni.kit.app.get_app()
    ext_mgr = app.get_extension_manager()
    enabled_id = ext_mgr.get_enabled_extension_id("llm_pda.simulator")
    resolved_root = Path(ext_mgr.get_extension_path(enabled_id)).resolve()
    se = importlib.import_module("llm_pda_simulator.scenario_editor")
    logger_module = importlib.import_module("llm_pda_simulator.experiment_logger")
    logger_module.EXPERIMENT_DIR = evidence_dir / "trial_data"
    check(evidence, "repository_extension_provenance", enabled_id == EXTENSION_ID and resolved_root == extension_root and extension_root in Path(se.__file__).resolve().parents, {"id": EXTENSION_ID, "root": str(extension_root)}, {"id": enabled_id, "root": str(resolved_root), "module": se.__file__})
    opened, stage = await open_scene(scene)
    check(evidence, "fixed_scene_open", bool(opened[0] if isinstance(opened, tuple) else opened) and stage is not None, str(scene), {"result": opened, "stage": str(stage)})

    editors = find_editors(se.ScenarioEditor)
    windows = [w for w in ui.Workspace.get_windows() if getattr(w, "title", "") == "LLM-PDA Driving Simulator"]
    check(evidence, "actual_compact_single_panel_window", len(editors) == 1 and len(windows) == 1 and windows[0].visible, "one visible extension window and one constructed ScenarioEditor", {"editors": len(editors), "windows": len(windows)})
    editor = editors[0]
    required_models = (editor.participant_model, editor.session_model, editor.trial_number_model, editor.monitor_label, editor.ego_start_z_model, editor.hazard_enabled_model, editor.condition_visual_model, editor.condition_audio_model, editor.condition_tactile_model, editor.status_label)
    obsolete = {"researcher_frame", "participant_frame", "observer_frame", "study_workflow", "lab_profile_model", "scene_manifest_model", "scenario_path_model", "condition_path_model", "bundle_path_model", "random_seed_model"}
    check(evidence, "actual_ui_required_sections_six_actors_removed_surfaces", all(value is not None for value in required_models) and tuple(editor.vehicle_widgets) == TRAFFIC and editor._ui_subscription is not None and not (obsolete & set(editor.__dict__)), "required compact controls, six actors, one subscription, no obsolete surface state", {"vehicles": list(editor.vehicle_widgets), "subscription": editor._ui_subscription is not None, "obsolete_present": sorted(obsolete & set(editor.__dict__))})

    configure_editor(editor, trial=1501, ego_lane="left", ego_speed=8.0, ego_start_z=5.0)
    initial_paths = [stage.GetPrimAtPath(f"/World/DrivingDemo/{name}").IsValid() for name in TRAFFIC]
    editor._on_start(); await updates(12)
    manager = manager_of(editor)
    scenario = editor.manager.active_scenario if editor.manager else None
    configured_ok = manager is not None and scenario is not None and all(scenario["traffic"][name]["placement_mode"] == "Absolute Z" and scenario["traffic"][name]["speed_mps"] == 12.0 + index for index, name in enumerate(TRAFFIC))
    provider = manager.traffic_provider if manager else None
    start_positions = positions(manager); await updates(45); moved_positions = positions(manager)
    deltas = {name: moved_positions[name][2] - start_positions[name][2] for name in start_positions}
    check(evidence, "six_traffic_controls_apply_and_move_without_spawn", configured_ok and all(initial_paths) and len(provider.traffic) == 6 and len(deltas) == 6 and all(delta > 0 for delta in deltas.values()), "exact six stable actors use distinct configured values and deterministic kinematic motion", {"scenario_traffic": scenario["traffic"] if scenario else None, "deltas_units": deltas, "provider_actor_count": len(provider.traffic) if provider else None})
    status = editor.manager.trial_status()
    ego_prim = stage.GetPrimAtPath("/World/WizardVehicle1/Vehicle")
    check(evidence, "ego_physx_automation_controls", ego_prim.IsValid() and scenario["ego"]["start_z_m"] == 5.0 and scenario["ego"]["target_lane"] == "left" and scenario["ego"]["target_speed_mps"] == 8.0 and scenario["ego_reference_speed_mps"] == 8.0 and scenario["ego"]["lane_hold_enabled"] is True and status["automation_active"] is True, "real PhysX ego with exact exposed automation mapping", {"ego": scenario["ego"], "status": status})
    before_monitor = positions(manager); editor._refresh_monitor(); editor._refresh_monitor(); after_monitor = positions(manager); text = editor.monitor_label.text
    check(evidence, "authoritative_monitor_read_only", before_monitor == after_monitor and f"Ego speed: {float(status['ego_speed_mps']):.2f} m/s" in text and "Front gap / distance:" in text and "TTC:" in text and f"State: {status['state']}" in text and "Logging: ACTIVE" in text, "monitor mirrors authoritative status and does not mutate actors", {"text": text, "status": status})
    editor._on_abort(); await updates(4)

    configure_editor(editor, trial=1502, disabled=("CenterRearVehicle",), automated=False)
    editor._on_start(); await updates(10)
    manager = manager_of(editor); status = editor.manager.trial_status()
    disabled_prim = stage.GetPrimAtPath("/World/DrivingDemo/CenterRearVehicle")
    visibility = disabled_prim.GetAttribute("visibility").Get()
    check(evidence, "disabled_actor_hidden_nonowned_manual_start", manager is not None and not manager.traffic_provider.is_enabled("CenterRearVehicle") and visibility == "invisible" and status["automation_active"] is False and len(manager.traffic_provider.traffic) == 6, "disabled fixed actor hidden, not driven, no spawn, ego starts manual", {"visibility": visibility, "status": status, "traffic": manager.traffic_provider.traffic["CenterRearVehicle"]})
    editor._refresh_monitor()
    check(evidence, "monitor_unavailable_not_zero", "TTC: Unavailable" in editor.monitor_label.text, "non-closing/unavailable TTC is explicit", editor.monitor_label.text)
    editor._on_abort(); await updates(3)

    saved_logs = []
    for index, target in enumerate(TRAFFIC):
        release = index % 2 == 0
        configure_editor(editor, trial=1510 + index, hazard_enabled=True, hazard_target=target, tor_enabled=True, release=release, end_enabled=True, end_delay=0.35)
        editor._on_start(); manager = manager_of(editor)
        await wait_for(lambda: "tor" in editor.manager.trial_status()["events_fired"], 300)
        tor_status = editor.manager.trial_status(); tor_history = list(manager.event_scheduler.history)
        await wait_for(lambda: str(editor.manager.trial_status()["state"]) == "COMPLETE", 500); await updates(3)
        final = editor.manager.trial_status(); actor = manager.traffic_provider.traffic[target]; saved = manager.logger.last_saved_csv
        if saved: saved_logs.append(str(saved))
        observed = {"target": target, "release": release, "tor": tor_status, "history": tor_history, "final": final, "actor": dict(actor), "log": str(saved)}
        check(evidence, f"time_event_target_{target}", tor_status["automation_active"] is (not release) and {"lead_brake", "tor"}.issubset(set(tor_status["events_fired"])) and set(final["events_fired"]) == {"lead_brake", "tor", "trial_end"} and actor["motion_target_speed_mps"] == 3.0 and actor["motion_rate_mps2"] == 5.0 and str(final["state"]) == "COMPLETE" and saved is not None, "hazard/TOR/release/end and logging pass for each target", observed)
    check(evidence, "complete_logs_unique_nonoverwriting", len(saved_logs) == 6 and len(set(saved_logs)) == 6 and all(Path(p).exists() for p in saved_logs), "six unique complete run logs", saved_logs)

    configure_editor(editor, trial=1520, ego_speed=20.0, placement_mode="Gap", hazard_enabled=True, hazard_trigger="front_ttc_below", hazard_value=100.0, tor_enabled=True, tor_trigger="front_ttc_below", tor_value=100.0, end_enabled=False)
    editor.vehicle_widgets["CenterFrontVehicle"]["placement_model"].set_value(15.0)
    editor.vehicle_widgets["CenterFrontVehicle"]["speed_model"].set_value(5.0)
    editor._on_start(); await wait_for(lambda: "tor" in editor.manager.trial_status()["events_fired"], 400)
    manager = manager_of(editor); history = list(manager.event_scheduler.history)
    check(evidence, "ttc_triggered_hazard_and_tor", [record["id"] for record in history[:2]] == ["lead_brake", "tor"] and all(record["time_s"] >= 0 for record in history[:2]), "TTC path fires ordered hazard then TOR from perception", history)
    editor._on_abort(); await updates(3)

    for index, (signature, condition_id, expected_modalities) in enumerate(SIGNATURES):
        configure_editor(editor, trial=1530 + index, signature=signature, tor_enabled=True, tor_value=0.05, release=True, end_enabled=False)
        editor._on_start(); await wait_for(lambda: "tor" in editor.manager.trial_status()["events_fired"], 300)
        manager = manager_of(editor); status = editor.manager.trial_status(); warning = status["hmi"].get("last_warning") or {}; plan = warning.get("warning_plan") or {}; observed_modalities = tuple(warning.get("modalities") or ())
        tactile_ok = condition_id != "tactile_adapter_example" or warning.get("backend_status", {}).get("tactile") is False
        no_warning_ok = condition_id != "no_warning_control" or (warning.get("presented") is False and observed_modalities == ())
        check(evidence, f"saved_condition_{condition_id}", status["condition_id"] == condition_id and manager.condition_manager.active_condition["condition_id"] == condition_id and plan.get("provenance", {}).get("decision_provider") == "fixed" and observed_modalities == expected_modalities and tactile_ok and no_warning_ok, "exact saved Condition, fixed WarningPlan provenance, actual HMI/backend record", {"signature": signature, "condition_id": condition_id, "status": status, "warning": warning})
        editor._on_abort(); await updates(3)

    set_modalities(editor, (True, False, True))
    before_condition = manager_of(editor).condition_manager.active_condition["condition_id"]
    editor._on_start(); await updates(2); blocked_text = editor.status_label.text; current_manager = manager_of(editor)
    check(evidence, "unsupported_modality_blocks_no_fallback", "Unsupported warning-modality selection" in blocked_text and current_manager.condition_manager.active_condition["condition_id"] == before_condition and not current_manager.logger.active and not omni.timeline.get_timeline_interface().is_playing(), "unsupported selection blocks before run with exact previous Condition retained", blocked_text)

    configure_editor(editor, trial=1540, signature=(True, True, False), tor_enabled=True, tor_value=0.05, release=True, end_enabled=False)
    editor._on_start(); await wait_for(lambda: "tor" in editor.manager.trial_status()["events_fired"], 300)
    manager = manager_of(editor); applied_condition = manager.condition_manager.active_condition["condition_id"]
    expected_reset_positions = {
        name: [
            float(manager.traffic_provider.traffic[name]["start_x_units"]),
            float(manager.traffic_provider.traffic[name]["start_y_units"]),
            float(manager.traffic_provider.traffic[name]["start_z_units"]),
        ]
        for name in TRAFFIC if manager.traffic_provider.is_enabled(name)
    }
    editor._on_reset_trial(); await updates(4)
    reset = editor.manager.trial_status(); reset_positions = positions(manager); reset_events_path = manager.logger.last_saved_events; reset_payload = json.loads(Path(reset_events_path).read_text(encoding="utf-8"))
    check(evidence, "reset_during_hmi_deterministic_cleanup", str(reset["state"]) == "READY" and not manager.logger.active and manager.condition_manager.active_condition["condition_id"] == applied_condition and manager.hmi.status()["last_warning"] is None and all(abs(reset_positions[n][i] - expected_reset_positions[n][i]) <= 0.01 for n in expected_reset_positions for i in range(3)) and reset_payload["final_state"] == "ABORTED" and reset_payload["final_reason"] == "researcher_reset_trial", "reset clears outputs/state, preserves applied Condition, restores actors to authoritative applied starts, finalizes ABORTED", {"status": reset, "events": reset_payload, "expected_positions": expected_reset_positions, "positions": reset_positions})
    editor._on_start(); await updates(12); editor._on_abort(); await updates(3)
    abort_path = manager.logger.last_saved_events; abort_payload = json.loads(Path(abort_path).read_text(encoding="utf-8"))
    check(evidence, "reset_restart_abort_logging", abort_payload["final_state"] == "ABORTED" and abort_payload["final_reason"] == "researcher_abort" and str(abort_path) != str(reset_events_path), "RESET then START then ABORT creates distinct safe finalization", {"reset": str(reset_events_path), "abort": str(abort_path), "payload": abort_payload})

    if editor.manager is not None:
        editor.manager.shutdown(); editor.manager = None; editor.manager_stage = None
    helper_path = paths["baseline_helper"]; helper_hash = hashlib.sha256(helper_path.read_bytes()).hexdigest()
    spec = importlib.util.spec_from_file_location("task0015_f4_helper", helper_path); helper = importlib.util.module_from_spec(spec); spec.loader.exec_module(helper)
    f4_path = evidence_dir / "f4_regression.json"
    for key, value in {"/llmPdaF4/evidencePath": str(f4_path), "/llmPdaF4/scenePath": str(scene), "/llmPdaF4/extensionRoot": str(extension_root), "/llmPdaF4/conditionPath": str(repo / "conditions/no_warning_control.json"), "/llmPdaF4/runId": settings.get_as_string("/llmPdaTask15/runId")}.items(): settings.set_string(key, value)
    result = await helper._run(); report = json.loads(f4_path.read_text(encoding="utf-8"))
    check(evidence, "full_baseline_f4_runtime_regression", result == 0 and report["status"] == "PASS" and all(item["status"] == "PASS" for item in report["checks"]), "fresh full baseline helper run passes all checks", {"helper": str(helper_path), "sha256": helper_hash, "status": report["status"], "checks": len(report["checks"]), "exception": report.get("exception")})

async def tier4(evidence, settings, paths):
    scene, evidence_dir, extension_root = paths["scene"], paths["evidence"].parent, paths["extension"]
    se = importlib.import_module("llm_pda_simulator.scenario_editor")
    logger_module = importlib.import_module("llm_pda_simulator.experiment_logger")
    logger_module.EXPERIMENT_DIR = evidence_dir / "trial_data"
    opened, stage = await open_scene(scene)
    check(evidence, "edge_scene_open", bool(opened[0] if isinstance(opened, tuple) else opened) and stage is not None, str(scene), opened)
    editors = find_editors(se.ScenarioEditor); check(evidence, "edge_single_editor", len(editors) == 1, 1, len(editors)); editor = editors[0]

    blocked = []
    for index, signature in enumerate(((True, False, True), (False, True, True), (True, True, True))):
        configure_editor(editor, trial=1600 + index, signature=signature); editor._on_start(); await updates(2); blocked.append(editor.status_label.text)
    check(evidence, "all_unsupported_signatures_block", all("Unsupported warning-modality selection" in text for text in blocked), "visual+tactile, audio+tactile and all-three all block", blocked)

    fixture = evidence_dir / "condition_fixtures"
    if fixture.exists(): shutil.rmtree(fixture)
    fixture.mkdir(parents=True)
    for source in (paths["repo"] / "conditions").glob("*.json"): shutil.copy2(source, fixture / source.name)
    original_condition_dir = se.CONDITION_DIR; se.CONDITION_DIR = fixture
    try:
        (fixture / "fixed_visual_only.json").unlink()
        configure_editor(editor, trial=1610, signature=(True, False, False)); editor._on_start(); await updates(2); missing = editor.status_label.text
        shutil.copy2(fixture / "fixed_audio_only.json", fixture / "fixed_visual_only.json")
        editor._on_start(); await updates(2); mismatched = editor.status_label.text
    finally:
        se.CONDITION_DIR = original_condition_dir
    check(evidence, "missing_and_mismatched_condition_block", "is missing" in missing and "ID mismatch" in mismatched and (editor.manager is None or not manager_of(editor).logger.active), "missing/mismatched saved files block with no partial run", {"missing": missing, "mismatched": mismatched})

    configure_editor(editor, trial=1620)
    editor.participant_model.set_value(""); editor._on_start(); await updates(2); blank_participant = editor.status_label.text
    editor.participant_model.set_value("QA_TASK0015"); editor.session_model.set_value(""); editor._on_start(); await updates(2); blank_session = editor.status_label.text
    editor.session_model.set_value("runtime"); editor.trial_number_model.set_value(0); editor._on_start(); await updates(2); bad_trial = editor.status_label.text
    check(evidence, "invalid_identity_blocks_transactionally", "Participant ID" in blank_participant and "Session ID" in blank_session and "Trial number" in bad_trial and editor.manager is not None and not manager_of(editor).logger.active, "blank identities and trial<1 block before logging", {"participant": blank_participant, "session": blank_session, "trial": bad_trial})

    configure_editor(editor, trial=1621); editor.vehicle_widgets["CenterFrontVehicle"]["speed_model"].set_value(-1.0)
    editor._on_start(); await updates(3); invalid_speed = editor.status_label.text
    check(evidence, "invalid_numeric_blocks_no_partial_run", "Cannot start trial" in invalid_speed and not manager_of(editor).logger.active and not omni.timeline.get_timeline_interface().is_playing(), "negative speed validation blocks without partial runtime", invalid_speed)

    configure_editor(editor, trial=1622, placement_mode="TTC", ego_speed=10.0)
    editor.vehicle_widgets["CenterFrontVehicle"]["speed_model"].set_value(12.0)
    editor._on_start(); await updates(3); impossible_ttc = editor.status_label.text
    check(evidence, "nonclosing_ttc_placement_blocks", "Cannot start trial" in impossible_ttc and "closing" in impossible_ttc.lower() and not manager_of(editor).logger.active, "impossible TTC placement blocks explicitly", impossible_ttc)

    configure_editor(editor, trial=1630, signature=(True, True, False), tor_enabled=True, tor_value=0.05)
    editor._on_reset_trial(); await updates(3)
    manager = manager_of(editor); epoch0 = manager.actor_ownership.epoch
    editor._on_reset_trial(); editor._on_reset_trial(); await updates(3)
    check(evidence, "reset_before_start_and_repeated_reset", str(editor.manager.trial_status()["state"]) == "READY" and manager.actor_ownership.epoch == epoch0 + 2 and not manager.logger.active, "reset-before-start prepares once and repeated reset is deterministic", {"epoch0": epoch0, "epoch": manager.actor_ownership.epoch, "status": editor.manager.trial_status()})
    editor._on_start(); await wait_for(lambda: "tor" in editor.manager.trial_status()["events_fired"], 300)
    applied_speed = editor.manager.active_scenario["traffic"]["CenterFrontVehicle"]["speed_mps"]
    editor.vehicle_widgets["CenterFrontVehicle"]["speed_model"].set_value(applied_speed + 9.0)
    unchanged_running = editor.manager.active_scenario["traffic"]["CenterFrontVehicle"]["speed_mps"]
    editor._on_reset_trial(); await updates(3); unchanged_reset = editor.manager.active_scenario["traffic"]["CenterFrontVehicle"]["speed_mps"]
    editor._on_start(); await updates(5); changed_next_start = editor.manager.active_scenario["traffic"]["CenterFrontVehicle"]["speed_mps"]
    check(evidence, "draft_edits_apply_only_next_start", unchanged_running == applied_speed and unchanged_reset == applied_speed and changed_next_start == applied_speed + 9.0, "running/reset applied snapshot immutable; next START samples draft", {"applied": applied_speed, "running": unchanged_running, "reset": unchanged_reset, "next": changed_next_start})
    editor._on_abort(); editor._on_abort(); await updates(3); first_abort = manager.logger.last_saved_events
    editor._on_start(); await updates(8); editor._on_abort(); await updates(3); second_abort = manager.logger.last_saved_events
    check(evidence, "repeated_abort_and_abort_then_start", first_abort is not None and second_abort is not None and str(first_abort) != str(second_abort) and not manager.logger.active and not omni.timeline.get_timeline_interface().is_playing(), "repeated ABORT safe and ABORT->START produces new non-overwriting log", {"first": str(first_abort), "second": str(second_abort)})

    context = omni.usd.get_context(); old_manager = manager
    await context.close_stage_async(); await updates(20); editor._refresh_monitor()
    check(evidence, "stage_close_releases_manager", editor.manager is None and editor.manager_stage is None and "Stage: NOT OPEN" in editor.monitor_label.text and old_manager._subscription is None, "stage close releases old manager and reports no stage", {"monitor": editor.monitor_label.text, "subscription": old_manager._subscription})
    await context.new_stage_async(); await updates(8); editor._on_start(); await updates(3); wrong_stage = editor.status_label.text
    check(evidence, "wrong_stage_missing_prims_blocks", "failed" in wrong_stage.lower() and (editor.manager is None or not manager_of(editor).logger.active), "wrong/missing-prim stage blocks without run", wrong_stage)
    await context.close_stage_async(); await open_scene(scene); editor._refresh_monitor(); await updates(3)
    new_service = editor._ensure_manager(); new_manager = manager_of(editor)
    check(evidence, "stage_reopen_single_reconnect", new_service is editor.manager and new_manager is not old_manager and new_manager._subscription is not None, "one fresh manager after stage reopen", {"new_manager": id(new_manager), "old_manager": id(old_manager)})

    configure_editor(editor, trial=1640, signature=(True, False, False), tor_enabled=True, tor_value=0.05)
    editor._on_start(); await updates(8); active_manager = manager_of(editor); old_editor = editor
    ext_mgr = omni.kit.app.get_app().get_extension_manager(); disabled = ext_mgr.set_extension_enabled_immediate(EXTENSION_ID, False); await updates(12)
    shutdown_log = active_manager.logger.last_saved_events
    shutdown_payload = json.loads(Path(shutdown_log).read_text(encoding="utf-8")) if shutdown_log else {}
    check(evidence, "disable_during_run_full_shutdown", disabled is not False and old_editor._ui_subscription is None and old_editor.manager is None and active_manager._subscription is None and not active_manager.logger.active and not omni.timeline.get_timeline_interface().is_playing() and shutdown_payload.get("final_state") == "ABORTED" and shutdown_payload.get("final_reason") == "extension_shutdown", "disable releases UI/manager ownership, stops outputs/timeline, finalizes log", {"disable": disabled, "payload": shutdown_payload, "manager_subscription": active_manager._subscription})
    enabled = ext_mgr.set_extension_enabled_immediate(EXTENSION_ID, True); await updates(15); gc.collect()
    current_editor_type = importlib.import_module("llm_pda_simulator.scenario_editor").ScenarioEditor
    live = find_active_editors_across_reload()
    windows = [w for w in ui.Workspace.get_windows() if getattr(w, "title", "") == "LLM-PDA Driving Simulator" and w.visible]
    check(evidence, "reenable_no_duplicate_ui_or_callback", enabled is not False and ext_mgr.is_extension_enabled(EXTENSION_ID) and len(live) == 1 and len(windows) == 1 and live[0] is not old_editor and isinstance(live[0], current_editor_type), "one new current-generation editor, one visible window, one update subscription; no duplicate owners across reloads", {"enable": enabled, "editors": len(live), "windows": len(windows), "current_class": str(current_editor_type), "observed_class": str(type(live[0])) if live else None})
    for _ in range(2):
        ext_mgr.set_extension_enabled_immediate(EXTENSION_ID, False); await updates(8)
        ext_mgr.set_extension_enabled_immediate(EXTENSION_ID, True); await updates(12); gc.collect()
    final_editor_type = importlib.import_module("llm_pda_simulator.scenario_editor").ScenarioEditor
    final_live = find_active_editors_across_reload()
    final_windows = [w for w in ui.Workspace.get_windows() if getattr(w, "title", "") == "LLM-PDA Driving Simulator" and w.visible]
    check(evidence, "repeated_reenable_single_owner", len(final_live) == 1 and len(final_windows) == 1 and isinstance(final_live[0], final_editor_type), "repeated enable/disable leaves one current-generation UI/callback owner across all generations", {"editors": len(final_live), "windows": len(final_windows), "current_class": str(final_editor_type), "observed_class": str(type(final_live[0])) if final_live else None})

async def corrected_failure(evidence, settings, paths):
    scene, evidence_dir = paths["scene"], paths["evidence"].parent
    se = importlib.import_module("llm_pda_simulator.scenario_editor")
    logger_module = importlib.import_module("llm_pda_simulator.experiment_logger")
    logger_module.EXPERIMENT_DIR = evidence_dir / "trial_data"
    opened, stage = await open_scene(scene)
    check(evidence, "corrected_failure_scene_open", bool(opened[0] if isinstance(opened, tuple) else opened) and stage is not None, str(scene), opened)
    # Kit owns the next-frame observer; wait_for cancels its awaitable on timeout.
    # Keep no observer or subscription in this QA probe after completion/cancellation.
    context = omni.usd.get_context()
    frame_started = time.monotonic()
    frame_wait = asyncio.ensure_future(context.next_frame_async())
    try:
        await asyncio.wait_for(frame_wait, timeout=30.0)
    except asyncio.TimeoutError:
        elapsed_s = time.monotonic() - frame_started
        evidence["frame_readiness"] = {"status": "TIMEOUT", "wait_s": elapsed_s, "timeout_s": 30.0}
        check(evidence, "corrected_failure_frame_ready", False,
              "one completed USD frame within 30 seconds while the scene remains open",
              evidence["frame_readiness"])
    finally:
        if not frame_wait.done():
            frame_wait.cancel()
            try:
                await frame_wait
            except asyncio.CancelledError:
                pass
    elapsed_s = time.monotonic() - frame_started
    evidence["frame_readiness"] = {"status": "READY", "wait_s": elapsed_s, "timeout_s": 30.0}
    check(evidence, "corrected_failure_frame_ready", context.get_stage() is stage,
          "one completed USD frame within 30 seconds while the scene remains open",
          evidence["frame_readiness"])
    editors = find_editors(se.ScenarioEditor)
    check(evidence, "corrected_failure_single_actual_editor", len(editors) == 1, 1, len(editors))
    editor = editors[0]
    configure_editor(editor, trial=1700, signature=(True, True, False), tor_enabled=True, tor_value=0.05, release=True, end_enabled=False)
    editor._on_start()
    await wait_for(lambda: "tor" in editor.manager.trial_status()["events_fired"], 300)
    manager = manager_of(editor)
    applied_condition = manager.condition_manager.active_condition["condition_id"]
    expected_reset_positions = {
        name: [
            float(manager.traffic_provider.traffic[name]["start_x_units"]),
            float(manager.traffic_provider.traffic[name]["start_y_units"]),
            float(manager.traffic_provider.traffic[name]["start_z_units"]),
        ]
        for name in TRAFFIC if manager.traffic_provider.is_enabled(name)
    }
    moved_positions = positions(manager)
    editor._on_reset_trial(); await updates(4)
    reset = editor.manager.trial_status(); reset_positions = positions(manager)
    reset_events_path = manager.logger.last_saved_events
    reset_payload = json.loads(Path(reset_events_path).read_text(encoding="utf-8"))
    check(evidence, "reset_during_hmi_deterministic_cleanup", str(reset["state"]) == "READY" and not manager.logger.active and manager.condition_manager.active_condition["condition_id"] == applied_condition and manager.hmi.status()["last_warning"] is None and all(abs(reset_positions[n][i] - expected_reset_positions[n][i]) <= 0.01 for n in expected_reset_positions for i in range(3)) and reset_payload["final_state"] == "ABORTED" and reset_payload["final_reason"] == "researcher_reset_trial", "reset clears outputs/state, preserves applied Condition, restores actors to authoritative applied starts, finalizes ABORTED", {"status": reset, "events": reset_payload, "expected_positions": expected_reset_positions, "moved_positions_before_reset": moved_positions, "positions": reset_positions})

async def main():
    settings = carb.settings.get_settings()
    evidence_path = Path(settings.get_as_string("/llmPdaTask15/evidencePath")).resolve()
    tier = int(settings.get_as_int("/llmPdaTask15/taskTier")); run_id = settings.get_as_string("/llmPdaTask15/runId")
    paths = {"evidence": evidence_path, "repo": Path(settings.get_as_string("/llmPdaTask15/repoRoot")).resolve(), "scene": Path(settings.get_as_string("/llmPdaTask15/scenePath")).resolve(), "extension": Path(settings.get_as_string("/llmPdaTask15/extensionRoot")).resolve(), "baseline_helper": Path(settings.get_as_string("/llmPdaTask15/baselineHelperPath")).resolve()}
    evidence = {"schema": "llm_pda_task_0015_kit_probe_v1", "run_id": run_id, "tier": tier, "started_utc": utc(), "finished_utc": None, "status": "RUNNING", "checks": [], "cleanup": {}, "exception": None}
    exit_code = 1
    try:
        carb.log_info(f"{START_MARKER} run_id={run_id} tier={tier}"); await updates(5)
        if tier == 3: await corrected_failure(evidence, settings, paths)
        elif tier == 4: await tier4(evidence, settings, paths)
        else: raise ProbeFailure(f"Unsupported tier {tier}")
        evidence["status"] = "PASS"; exit_code = 0
    except Exception as exc:
        evidence["status"] = "FAIL"; evidence["exception"] = {"type": type(exc).__name__, "message": str(exc), "traceback": traceback.format_exc()}
        carb.log_error(f"LLM_PDA_TASK0015 PROBE_FAILURE run_id={run_id}: {traceback.format_exc()}")
    finally:
        try:
            timeline = omni.timeline.get_timeline_interface(); timeline.stop(); await updates(5); evidence["cleanup"]["timeline_stopped"] = not timeline.is_playing()
        except Exception as exc: evidence["cleanup"]["timeline_error"] = f"{type(exc).__name__}: {exc}"
        try:
            context = omni.usd.get_context()
            if context.get_stage() is not None: await context.close_stage_async(); await updates(8)
            evidence["cleanup"]["stage_closed"] = context.get_stage() is None
        except Exception as exc: evidence["cleanup"]["stage_error"] = f"{type(exc).__name__}: {exc}"
        if not evidence["cleanup"].get("timeline_stopped") or not evidence["cleanup"].get("stage_closed"): evidence["status"] = "FAIL"; exit_code = 1
        evidence["finished_utc"] = utc(); write_json(evidence_path, evidence)
        carb.log_info(f"{END_MARKER} run_id={run_id} tier={tier} status={evidence['status']}")
        omni.kit.app.get_app().post_uncancellable_quit(exit_code)

asyncio.ensure_future(main())
