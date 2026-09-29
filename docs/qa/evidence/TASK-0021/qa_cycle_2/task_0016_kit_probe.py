"""Independent real-Kit feature, regression, and adversarial probe for TASK-0016."""
from __future__ import annotations

import asyncio
import copy
import gc
import importlib
import importlib.util
import json
import os
import shutil
import traceback
from datetime import datetime, timezone
from pathlib import Path
from unittest import mock

import carb
import carb.input
import carb.settings
import omni.kit.app
import omni.timeline
import omni.ui as ui
import omni.usd


EXTENSION_ID = "llm_pda.simulator-0.8.0"
START_MARKER = "LLM_PDA_TASK0016 RUN_START"
END_MARKER = "LLM_PDA_TASK0016 RUN_END"


class ProbeFailure(RuntimeError):
    pass


def utc():
    return datetime.now(timezone.utc).isoformat()


def jsonable(value):
    if value is None or isinstance(value, (str, int, float, bool)):
        return value
    if isinstance(value, Path):
        return str(value)
    if isinstance(value, dict):
        return {str(key): jsonable(item) for key, item in value.items()}
    if isinstance(value, (list, tuple, set)):
        return [jsonable(item) for item in value]
    if hasattr(value, "value"):
        return jsonable(value.value)
    return str(value)


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(value, indent=2, sort_keys=True), encoding="utf-8")
    os.replace(temporary, path)


def check(evidence, name, passed, expected, observed):
    evidence["checks"].append(
        {
            "name": name,
            "status": "PASS" if passed else "FAIL",
            "expected": jsonable(expected),
            "observed": jsonable(observed),
            "timestamp_utc": utc(),
        }
    )
    if not passed:
        raise ProbeFailure(f"{name}: expected={expected!r}, observed={observed!r}")


def load_module(name, path):
    source = path.read_text(encoding="utf-8")
    source = source.rsplit("asyncio.ensure_future(main())", 1)[0]
    spec = importlib.util.spec_from_loader(name, loader=None, origin=str(path))
    module = importlib.util.module_from_spec(spec)
    module.__file__ = str(path)
    exec(compile(source, str(path), "exec"), module.__dict__)
    return module


def state_snapshot(editor):
    return jsonable(editor._capture_configuration_state())


def norm_path(value):
    return os.path.normcase(os.path.normpath(str(value)))


def picker_windows():
    return [
        window
        for window in ui.Workspace.get_windows()
        if getattr(window, "title", "") == "Experiment Configuration"
    ]


async def run_task16_tier3(evidence, settings, paths, base):
    await base.tier3(evidence, settings, paths)
    repo = paths["repo"]
    scene = paths["scene"]
    evidence_dir = paths["evidence"].parent
    se = importlib.import_module("llm_pda_simulator.scenario_editor")
    ec = importlib.import_module("llm_pda_simulator.experiment_configuration")
    rc = importlib.import_module("llm_pda_simulator.researcher_control")
    logger_module = importlib.import_module("llm_pda_simulator.experiment_logger")
    logger_module.EXPERIMENT_DIR = evidence_dir / "trial_data_task16"

    opened, stage = await base.open_scene(scene)
    check(evidence, "task16_scene_reopen", bool(opened[0] if isinstance(opened, tuple) else opened) and stage is not None, "accepted fixed scene open", opened)
    editors = base.find_editors(se.ScenarioEditor)
    check(evidence, "task16_single_editor", len(editors) == 1, 1, len(editors))
    editor = editors[0]
    check(
        evidence,
        "configuration_actions_and_status_runtime_surface",
        editor.configuration_status_label is not None
        and editor.configuration_status_label.text == "Configuration file: Not associated"
        and all(callable(getattr(editor, name, None)) for name in ("_on_load_configuration", "_on_save_configuration", "_on_save_configuration_as"))
        and not any(name in editor.__dict__ for name in ("scenario_path_model", "condition_path_model", "bundle_path_model", "configuration_path_model")),
        "three actions, read-only association status, no typed/legacy path surface",
        {"status": editor.configuration_status_label.text, "state_keys": sorted(editor.__dict__)},
    )

    pre_picker_state = state_snapshot(editor)
    editor._on_load_configuration()
    await base.updates(12)
    picker = editor._configuration_picker
    first_id = id(picker)
    current_dir = picker.get_current_directory() if picker is not None else None
    extension = picker.get_file_extension() if picker is not None else None
    editor._on_load_configuration()
    await base.updates(4)
    check(
        evidence,
        "native_picker_single_instance_start_directory_and_filter",
        picker is not None
        and picker.__class__.__module__.startswith("omni.kit.window.filepicker")
        and id(editor._configuration_picker) == first_id
        and len(picker_windows()) == 1
        and norm_path(current_dir) == norm_path(se.CONFIG_DIR)
        and str(extension).lower() == ".json",
        "one real native FilePickerDialog rooted at CONFIG_DIR with JSON extension",
        {"class": f"{picker.__class__.__module__}.{picker.__class__.__name__}" if picker else None, "windows": len(picker_windows()), "current_directory": current_dir, "extension": extension},
    )
    picker._on_key_pressed(int(carb.input.KeyboardInput.ESCAPE), 0, True)
    await base.updates(3)
    escape_state = state_snapshot(editor)
    editor._on_save_configuration_as()
    await base.updates(3)
    editor._configuration_picker._window.visible = False
    await base.updates(3)
    close_state = state_snapshot(editor)
    editor._on_configuration_picker_cancel()
    check(
        evidence,
        "picker_escape_window_close_cancel_are_state_safe",
        pre_picker_state == escape_state == close_state
        and editor._configuration_picker_mode is None
        and not editor._configuration_picker._window.visible,
        "Escape/window-close/cancel hide safely without changing the draft",
        {"escape_equal": pre_picker_state == escape_state, "close_equal": pre_picker_state == close_state, "visible": editor._configuration_picker._window.visible},
    )

    config_dir = evidence_dir / "configurations"
    config_dir.mkdir(parents=True, exist_ok=True)
    signatures = [record[0] for record in base.SIGNATURES]
    saved = []
    expected_controls = []
    for index, signature in enumerate(signatures):
        base.configure_editor(
            editor,
            trial=1650 + index,
            signature=signature,
            ego_lane=("left", "center", "right", "left", "center")[index],
            ego_speed=11.0 + index,
            ego_start_z=2.0 + index,
            automated=index % 2 == 0,
            lane_hold=index % 2 == 1,
            hazard_enabled=True,
            hazard_value=1.0 + index,
            hazard_speed=2.0 + index,
            hazard_rate=3.0 + index,
            tor_enabled=True,
            tor_value=2.0 + index,
            release=index % 2 == 0,
            end_enabled=True,
            end_delay=4.0 + index,
        )
        editor._loaded_scenario["random_seed"] = 5000 + index
        expected = editor._capture_configuration_state()["controls"]
        name = f"signature_{index}.json"
        target = config_dir / name
        if index == 0:
            editor._show_configuration_picker("save_as")
            await base.updates(3)
            editor._on_configuration_picker_apply(name, str(config_dir))
        else:
            editor._save_configuration_as_path(target)
        payload = ec.load_configuration(target, condition_dir=se.CONDITION_DIR)
        first_bytes = target.read_bytes()
        editor._on_save_configuration()
        second_bytes = target.read_bytes()
        check(
            evidence,
            f"save_signature_{index}_complete_canonical",
            payload["scenario"] == {"schema": ec.SCENARIO_CONTROLS_SCHEMA, **expected}
            and tuple(payload["condition"]["selection"].values()) == signature
            and payload["condition"]["snapshot"] == rc.resolve_saved_condition(*signature, condition_dir=se.CONDITION_DIR)
            and first_bytes == second_bytes
            and editor._associated_configuration_path == target.resolve(),
            "all controls/seed and exact installed Condition snapshot persist canonically for the modality signature",
            {"path": target, "seed": payload["scenario"]["random_seed"], "selection": payload["condition"]["selection"], "bytes_stable": first_bytes == second_bytes},
        )
        saved.append(target)
        expected_controls.append(expected)

    editor.participant_model.set_value("OPERATOR_KEEP")
    editor.session_model.set_value("SESSION_KEEP")
    editor.trial_number_model.set_value(1777)
    hydration_observed = []
    for index, target in enumerate(saved):
        if index == 0:
            editor._show_configuration_picker("load")
            await base.updates(2)
            editor._on_configuration_picker_apply(target.name, str(target.parent))
        else:
            editor._load_configuration_draft(target)
        payload = ec.load_configuration(target, condition_dir=se.CONDITION_DIR)
        captured = editor._capture_configuration_state()
        materialized = ec.materialize_scenario(payload, condition_dir=se.CONDITION_DIR)
        hydrated = (
            captured["controls"] == expected_controls[index]
            and captured["selection"] == payload["condition"]["selection"]
            and rc.extract_researcher_scenario_controls(editor._loaded_scenario) == rc.extract_researcher_scenario_controls(materialized)
            and editor._verified_condition_id == payload["condition"]["condition_id"]
            and editor._associated_configuration_path == target.resolve()
            and editor.participant_model.get_value_as_string() == "OPERATOR_KEEP"
            and editor.session_model.get_value_as_string() == "SESSION_KEEP"
            and editor.trial_number_model.get_value_as_int() == 1777
        )
        hydration_observed.append({"path": str(target), "hydrated": hydrated})
    check(evidence, "load_hydrates_every_field_all_signatures_preserves_run_identity", all(item["hydrated"] for item in hydration_observed), "every model/materialized scenario/Condition/path hydrates while participant/session/trial stay current", hydration_observed)

    source = saved[0]
    editor._load_configuration_draft(source)
    source_bytes = source.read_bytes()
    editor.ego_speed_model.set_value(editor.ego_speed_model.get_value_as_float() + 0.75)
    fork = config_dir / "fork.json"
    editor._save_configuration_as_path(fork)
    fork_before = fork.read_bytes()
    editor.ego_speed_model.set_value(editor.ego_speed_model.get_value_as_float() + 0.5)
    editor._on_save_configuration()
    fork_after = fork.read_bytes()
    editor._on_save_configuration()
    fork_repeat = fork.read_bytes()
    check(
        evidence,
        "load_edit_save_as_source_unchanged_save_association_exact",
        source.read_bytes() == source_bytes
        and fork_before != fork_after
        and fork_after == fork_repeat
        and editor._associated_configuration_path == fork.resolve()
        and editor.configuration_status_label.text.endswith(str(fork.resolve())),
        "Save As preserves source; Save changes only associated fork; repeated Save is byte-identical",
        {"source_unchanged": source.read_bytes() == source_bytes, "fork_changed": fork_before != fork_after, "repeat_stable": fork_after == fork_repeat, "status": editor.configuration_status_label.text},
    )

    def create_runtime_config(name, signature, speed, seed, *, events):
        base.configure_editor(
            editor,
            trial=1800 + seed,
            signature=signature,
            ego_speed=speed,
            ego_start_z=float(seed % 7),
            hazard_enabled=events,
            hazard_trigger="time",
            hazard_value=0.05,
            hazard_speed=3.0,
            hazard_rate=5.0,
            tor_enabled=events,
            tor_trigger="time",
            tor_value=0.12,
            release=True,
            end_enabled=events,
            end_delay=0.25,
        )
        editor._loaded_scenario["random_seed"] = seed
        payload = editor._current_configuration_payload()
        target = config_dir / name
        ec.save_configuration_as(target, payload, condition_dir=se.CONDITION_DIR)
        return target, payload

    config_a, payload_a = create_runtime_config("runtime_a.json", (False, False, False), 10.0, 6101, events=False)
    config_b, payload_b = create_runtime_config("runtime_b.json", (True, True, False), 8.0, 6102, events=True)
    config_c, payload_c = create_runtime_config("runtime_c.json", (False, True, False), 7.0, 6103, events=True)
    editor._load_configuration_draft(config_a)
    editor.trial_number_model.set_value(1810)
    editor._on_start()
    await base.updates(15)
    service = editor.manager
    runtime = base.manager_of(editor)
    active_a = copy.deepcopy(service.active_scenario)
    condition_a = runtime.condition_manager.active_condition["condition_id"]
    log_a = runtime.logger.csv_path
    time_before = service.trial_status()["time_s"]
    editor._load_configuration_draft(config_b)
    await base.updates(8)
    running_after = service.trial_status()
    check(
        evidence,
        "load_while_running_is_draft_only",
        editor.manager is service
        and base.manager_of(editor) is runtime
        and service.active_scenario == active_a
        and runtime.condition_manager.active_condition["condition_id"] == condition_a
        and runtime.logger.active
        and runtime.logger.csv_path == log_a
        and running_after["time_s"] > time_before
        and editor._associated_configuration_path == config_b.resolve(),
        "running world/Condition/log/manager continue unchanged while loaded draft becomes associated",
        {"time_before": time_before, "time_after": running_after["time_s"], "condition": runtime.condition_manager.active_condition["condition_id"], "log": runtime.logger.csv_path},
    )
    editor._on_reset_trial()
    await base.updates(5)
    reset_status = service.trial_status()
    check(evidence, "reset_after_running_load_restores_prior_applied_trial", str(reset_status["state"]) == "READY" and service.active_scenario == active_a and runtime.condition_manager.active_condition["condition_id"] == condition_a, "RESET restores previously applied A, not loaded draft B", {"state": reset_status["state"], "condition": runtime.condition_manager.active_condition["condition_id"]})
    editor.trial_number_model.set_value(1811)
    editor._on_start()
    await base.wait_for(lambda: str(service.trial_status()["state"]) == "COMPLETE", 600)
    await base.updates(3)
    final_b = service.trial_status()
    warning_b = final_b["hmi"].get("last_warning") or {}
    log_b = runtime.logger.last_saved_csv
    check(
        evidence,
        "next_start_applies_loaded_scenario_condition_events_hmi_and_log",
        rc.extract_researcher_scenario_controls(service.active_scenario) == payload_b["scenario"] | {"schema": payload_b["scenario"]["schema"]}
        if False else (
            rc.extract_researcher_scenario_controls(service.active_scenario) == {key: value for key, value in payload_b["scenario"].items() if key != "schema"}
            and runtime.condition_manager.active_condition["condition_id"] == "fixed_visual_audio"
            and set(final_b["events_fired"]) == {"lead_brake", "tor", "trial_end"}
            and tuple(warning_b.get("modalities") or ()) == ("visual_text", "auditory_tone")
            and log_b is not None
            and Path(log_b).exists()
        ),
        "next START applies exact loaded B controls and saved Condition through events/WarningPlan/HMI/logging",
        {"state": final_b["state"], "events": final_b["events_fired"], "condition": runtime.condition_manager.active_condition["condition_id"], "warning": warning_b, "log": log_b},
    )
    editor._on_reset_trial()
    await base.updates(4)
    applied_b = copy.deepcopy(service.active_scenario)
    editor._load_configuration_draft(config_c)
    check(evidence, "load_while_ready_is_draft_only", service.active_scenario == applied_b and runtime.condition_manager.active_condition["condition_id"] == "fixed_visual_audio", "READY load does not change applied B", {"state": service.trial_status()["state"], "condition": runtime.condition_manager.active_condition["condition_id"]})
    editor.trial_number_model.set_value(1812)
    editor._on_start()
    await base.wait_for(lambda: "tor" in service.trial_status()["events_fired"], 400)
    applied_c = service.active_scenario
    condition_c = runtime.condition_manager.active_condition["condition_id"]
    editor._on_abort()
    await base.updates(4)
    log_c = runtime.logger.last_saved_csv
    check(evidence, "ready_draft_applies_only_on_start_and_abort_finalizes_unique_log", rc.extract_researcher_scenario_controls(applied_c) == {key: value for key, value in payload_c["scenario"].items() if key != "schema"} and condition_c == "fixed_audio_only" and log_c is not None and str(log_c) != str(log_b) and not runtime.logger.active, "START applies C; ABORT safely finalizes a distinct log", {"condition": condition_c, "log_b": log_b, "log_c": log_c})

    old_editor = editor
    old_picker = editor._ensure_configuration_picker()
    editor._show_configuration_picker("load")
    await base.updates(4)
    ext_mgr = omni.kit.app.get_app().get_extension_manager()
    disabled = ext_mgr.set_extension_enabled_immediate(EXTENSION_ID, False)
    await base.updates(12)
    check(evidence, "disable_with_picker_visible_destroys_picker_and_all_owners", disabled is not False and old_editor._configuration_picker is None and old_picker._window is None and old_editor._ui_subscription is None and old_editor.manager is None, "visible picker destroyed before editor/manager/subscription release", {"picker_ref": old_editor._configuration_picker, "picker_window": old_picker._window, "subscription": old_editor._ui_subscription, "manager": old_editor.manager})
    enabled = ext_mgr.set_extension_enabled_immediate(EXTENSION_ID, True)
    await base.updates(15)
    gc.collect()
    se = importlib.import_module("llm_pda_simulator.scenario_editor")
    live = [value for value in base.find_editors(se.ScenarioEditor) if value is not old_editor and value._ui_subscription is not None]
    visible_windows = [window for window in ui.Workspace.get_windows() if getattr(window, "title", "") == "LLM-PDA Driving Simulator" and window.visible]
    check(evidence, "reenable_after_visible_picker_has_single_owner", enabled is not False and len(live) == 1 and len(visible_windows) == 1, "one new editor/window/update subscription", {"editors": len(live), "windows": len(visible_windows)})
    hidden_editor = live[0]
    hidden_picker = hidden_editor._ensure_configuration_picker()
    hidden_editor._show_configuration_picker("load")
    await base.updates(3)
    hidden_editor._on_configuration_picker_cancel()
    ext_mgr.set_extension_enabled_immediate(EXTENSION_ID, False)
    await base.updates(10)
    hidden_destroyed = hidden_editor._configuration_picker is None and hidden_picker._window is None and hidden_editor._ui_subscription is None
    ext_mgr.set_extension_enabled_immediate(EXTENSION_ID, True)
    await base.updates(15)
    gc.collect()
    final_se = importlib.import_module("llm_pda_simulator.scenario_editor")
    final_live = [value for value in base.find_editors(final_se.ScenarioEditor) if value._ui_subscription is not None]
    final_windows = [window for window in ui.Workspace.get_windows() if getattr(window, "title", "") == "LLM-PDA Driving Simulator" and window.visible]
    check(evidence, "disable_hidden_picker_repeat_cycle_cleanup", hidden_destroyed and len(final_live) == 1 and len(final_windows) == 1, "hidden picker destroyed and repeated cycle leaves one owner", {"hidden_destroyed": hidden_destroyed, "editors": len(final_live), "windows": len(final_windows)})


class FailingModelProxy:
    def __init__(self, wrapped):
        self.wrapped = wrapped
        self.failed = False

    def __getattr__(self, name):
        return getattr(self.wrapped, name)

    def set_value(self, value):
        if not self.failed:
            self.failed = True
            raise RuntimeError("injected setter failure")
        return self.wrapped.set_value(value)


async def run_task16_tier4(evidence, settings, paths, base):
    await base.tier4(evidence, settings, paths)
    scene = paths["scene"]
    evidence_dir = paths["evidence"].parent
    repo = paths["repo"]
    se = importlib.import_module("llm_pda_simulator.scenario_editor")
    ec = importlib.import_module("llm_pda_simulator.experiment_configuration")
    await base.open_scene(scene)
    gc.collect()
    editors = [value for value in base.find_editors(se.ScenarioEditor) if value._ui_subscription is not None]
    check(evidence, "task16_edge_single_editor", len(editors) == 1, 1, len(editors))
    editor = editors[0]
    base.configure_editor(editor, trial=1900, signature=(True, True, False), ego_speed=12.0, hazard_enabled=True, tor_enabled=True, end_enabled=True)
    editor._loaded_scenario["random_seed"] = 7001
    valid_payload = editor._current_configuration_payload()
    edge_dir = evidence_dir / "edge_cases"
    edge_dir.mkdir(parents=True, exist_ok=True)
    valid_path = edge_dir / "valid.json"
    ec.save_configuration_as(valid_path, valid_payload, condition_dir=se.CONDITION_DIR)
    editor._load_configuration_draft(valid_path)
    service = editor._ensure_manager()
    calls = {"prepare_trial": 0, "run": 0, "reset_trial": 0, "abort_trial": 0}
    originals = {}
    for name in tuple(calls):
        originals[name] = getattr(service, name)
        def wrapper(*args, _name=name, **kwargs):
            calls[_name] += 1
            return originals[_name](*args, **kwargs)
        setattr(service, name, wrapper)

    invalids = {}
    def add_json(name, payload):
        path = edge_dir / name
        path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
        invalids[name] = path

    future = copy.deepcopy(valid_payload); future["version"] = 2; add_json("future.json", future)
    unknown = copy.deepcopy(valid_payload); unknown["unexpected"] = 1; add_json("unknown.json", unknown)
    bad_range = copy.deepcopy(valid_payload); bad_range["scenario"]["hazard"]["rate_mps2"] = 0; add_json("bad_range.json", bad_range)
    impossible = copy.deepcopy(valid_payload); impossible["scenario"]["traffic"]["CenterFrontVehicle"].update({"placement_mode": "TTC", "placement_value": 3.0, "speed_mps": impossible["scenario"]["ego"]["target_speed_mps"]}); add_json("impossible_ttc.json", impossible)
    actor_set = copy.deepcopy(valid_payload); actor_set["scenario"]["traffic"].pop("CenterRearVehicle"); add_json("actor_set.json", actor_set)
    unsupported = copy.deepcopy(valid_payload); unsupported["condition"]["selection"] = {"visual": True, "audio": False, "tactile": True}; add_json("unsupported_modality.json", unsupported)
    mismatch = copy.deepcopy(valid_payload); mismatch["condition"]["snapshot"]["label"] = "edited"; add_json("condition_mismatch.json", mismatch)
    seed_bool = copy.deepcopy(valid_payload); seed_bool["scenario"]["random_seed"] = True; add_json("seed_bool.json", seed_bool)
    dormant = copy.deepcopy(valid_payload); dormant["scenario"]["traffic"]["CenterRearVehicle"].update({"enabled": False, "speed_mps": -1}); add_json("dormant_invalid.json", dormant)
    malformed = edge_dir / "malformed.json"; malformed.write_text("{bad", encoding="utf-8"); invalids[malformed.name] = malformed
    duplicate = edge_dir / "duplicate.json"; duplicate.write_text('{"schema":"a","schema":"b"}', encoding="utf-8"); invalids[duplicate.name] = duplicate
    bom = edge_dir / "bom.json"; bom.write_text("\ufeff{}", encoding="utf-8"); invalids[bom.name] = bom
    deep = edge_dir / "deep.json"; deep.write_text("[" * 1200 + "0" + "]" * 1200, encoding="utf-8"); invalids[deep.name] = deep
    huge = edge_dir / "huge.json"; huge.write_bytes(b" " * (ec.MAX_CONFIGURATION_BYTES + 1)); invalids[huge.name] = huge
    invalids["missing.json"] = edge_dir / "missing.json"

    invalid_results = []
    before = state_snapshot(editor)
    before_calls = dict(calls)
    for name, path in invalids.items():
        editor._configuration_picker_mode = "load"
        editor._on_configuration_picker_apply(path.name, str(path.parent))
        after = state_snapshot(editor)
        invalid_results.append({"name": name, "status": editor.status_label.text, "unchanged": after == before})
    runtime = base.manager_of(editor)
    check(
        evidence,
        "invalid_configuration_matrix_fails_closed_without_runtime_calls",
        all(item["unchanged"] and "Load Configuration failed:" in item["status"] for item in invalid_results)
        and calls == before_calls
        and (runtime is None or not runtime.logger.active)
        and not omni.timeline.get_timeline_interface().is_playing(),
        "missing/malformed/duplicate/BOM/deep/huge/future/unknown/range/TTC/actors/modalities/Condition/seed/dormant failures preserve draft/path and never prepare/run/reset/abort/log",
        {"results": invalid_results, "calls": calls},
    )

    fixture_dir = edge_dir / "condition_fixtures"
    fixture_dir.mkdir()
    for source in (repo / "conditions").glob("*.json"):
        shutil.copy2(source, fixture_dir / source.name)
    (fixture_dir / "fixed_visual_audio.json").unlink()
    old_condition_dir = se.CONDITION_DIR
    se.CONDITION_DIR = fixture_dir
    condition_before = state_snapshot(editor)
    editor._configuration_picker_mode = "load"
    editor._on_configuration_picker_apply(valid_path.name, str(valid_path.parent))
    missing_condition_status = editor.status_label.text
    se.CONDITION_DIR = old_condition_dir
    check(evidence, "missing_installed_condition_load_fails_closed", state_snapshot(editor) == condition_before and "Saved Condition file is missing" in missing_condition_status and calls == before_calls, "installed Condition disappearance blocks load with no mutation/runtime action", missing_condition_status)

    original_speed_model = editor.ego_speed_model
    proxy = FailingModelProxy(original_speed_model)
    editor.ego_speed_model = proxy
    setter_before = state_snapshot(editor)
    setter_error = None
    try:
        editor._load_configuration_draft(valid_path)
    except Exception as exc:
        setter_error = f"{type(exc).__name__}: {exc}"
    finally:
        editor.ego_speed_model = original_speed_model
    check(evidence, "real_kit_transactional_hydration_setter_failure_rolls_back", proxy.failed and setter_error is not None and state_snapshot(editor) == setter_before and calls == before_calls, "injected native-model setter exception restores every model/scenario/Condition/path", {"error": setter_error, "unchanged": state_snapshot(editor) == setter_before})

    editor._associated_configuration_path = None
    editor._on_save_configuration()
    await base.updates(3)
    no_assoc_picker = editor._configuration_picker_mode == "save_as" and editor._configuration_picker is not None and editor._configuration_picker._window.visible
    editor._on_configuration_picker_cancel()
    path_before = editor._associated_configuration_path
    bytes_before = valid_path.read_bytes()
    editor._configuration_picker_mode = "save_as"
    editor._on_configuration_picker_apply(valid_path.name, str(valid_path.parent))
    existing_status = editor.status_label.text
    cases = []
    for filename, dirname in (("", str(edge_dir)), ("nested/name.json", str(edge_dir)), ("wrong.txt", str(edge_dir)), ("remote.json", "omniverse://server/folder")):
        editor._configuration_picker_mode = "save_as"
        editor._on_configuration_picker_apply(filename, dirname)
        cases.append(editor.status_label.text)
    directory_path = edge_dir / "directory.json"; directory_path.mkdir()
    editor._configuration_picker_mode = "load"; editor._on_configuration_picker_apply(directory_path.name, str(edge_dir)); cases.append(editor.status_label.text)
    check(evidence, "picker_invalid_selection_and_existing_destination_fail_closed", no_assoc_picker and path_before is None and valid_path.read_bytes() == bytes_before and "already exists" in existing_status and all("failed:" in text for text in cases), "Save without association opens picker; empty/slashed/conflicting/remote/directory/existing selections fail without overwrite/association", {"no_assoc_picker": no_assoc_picker, "existing": existing_status, "cases": cases})

    editor._configuration_picker_mode = "save_as"
    editor._on_configuration_picker_apply("mixed.JSON", str(edge_dir))
    mixed_path = edge_dir / "mixed.JSON"
    mixed_ok = mixed_path.exists() and editor._associated_configuration_path == mixed_path.resolve()
    editor._configuration_picker_mode = "save_as"
    editor._on_configuration_picker_apply("no_extension", str(edge_dir))
    appended_path = edge_dir / "no_extension.json"
    check(evidence, "picker_mixed_case_and_missing_extension_semantics", mixed_ok and appended_path.exists() and editor._associated_configuration_path == appended_path.resolve(), "mixed-case .JSON accepted and missing extension appended", {"mixed": mixed_path.exists(), "appended": appended_path.exists(), "association": editor._associated_configuration_path})

    deleted_source = edge_dir / "deleted_source.json"
    ec.save_configuration_as(deleted_source, valid_payload, condition_dir=se.CONDITION_DIR)
    editor._load_configuration_draft(deleted_source)
    deleted_source.unlink()
    editor._on_save_configuration()
    recreated = deleted_source.exists() and editor._associated_configuration_path == deleted_source.resolve()
    missing_parent_file = edge_dir / "vanishing" / "source.json"
    missing_parent_file.parent.mkdir()
    ec.save_configuration_as(missing_parent_file, valid_payload, condition_dir=se.CONDITION_DIR)
    editor._load_configuration_draft(missing_parent_file)
    shutil.rmtree(missing_parent_file.parent)
    editor._on_save_configuration()
    missing_parent_status = editor.status_label.text
    check(evidence, "deleted_source_and_missing_parent_save_semantics", recreated and "folder does not exist" in missing_parent_status and editor._associated_configuration_path == missing_parent_file.resolve() and not missing_parent_file.parent.exists(), "Save recreates only exact associated deleted file; missing parent fails without false reassociation", {"recreated": recreated, "missing_parent_status": missing_parent_status, "association": editor._associated_configuration_path})

    atomic_target = edge_dir / "atomic.json"
    ec.save_configuration_as(atomic_target, valid_payload, condition_dir=se.CONDITION_DIR)
    original_atomic = atomic_target.read_bytes()
    stale = edge_dir / ".atomic.json.stale.tmp"; stale.write_text("keep", encoding="utf-8")
    replace_error = None
    with mock.patch.object(ec.os, "replace", side_effect=PermissionError("blocked")):
        try:
            ec.save_configuration(atomic_target, valid_payload, condition_dir=se.CONDITION_DIR)
        except Exception as exc:
            replace_error = str(exc)
    owned_temps = [path for path in edge_dir.glob(".atomic.json.*.tmp") if path != stale]
    partial = edge_dir / "partial.json"
    partial_error = None
    with mock.patch.object(ec, "_flush_and_sync", side_effect=OSError("disk full")):
        try:
            ec.save_configuration_as(partial, valid_payload, condition_dir=se.CONDITION_DIR)
        except Exception as exc:
            partial_error = str(exc)
    check(evidence, "atomic_io_failure_preserves_target_cleans_only_owned_partial", replace_error is not None and atomic_target.read_bytes() == original_atomic and stale.read_text(encoding="utf-8") == "keep" and not owned_temps and partial_error is not None and not partial.exists(), "replace/permission and interrupted write preserve original, clean own temp/partial, retain unrelated stale temp", {"replace_error": replace_error, "owned_temps": owned_temps, "partial_error": partial_error, "stale": stale.exists()})

    valid_edges = copy.deepcopy(valid_payload)
    for record in valid_edges["scenario"]["traffic"].values():
        record["enabled"] = False
    valid_edges["scenario"]["traffic"]["RightRearVehicle"]["placement_mode"] = "Absolute Z"
    valid_edges["scenario"]["traffic"]["RightRearVehicle"]["placement_value"] = -100.0
    valid_edges["scenario"]["hazard"]["trigger_value"] = 0.0
    valid_edges["scenario"]["tor"].update({"enabled": False, "trigger_value": 0.0})
    valid_edges["scenario"]["trial_end"]["enabled"] = True
    endpoints = []
    for seed in (0, 2**63 - 1):
        candidate = copy.deepcopy(valid_edges); candidate["scenario"]["random_seed"] = seed
        endpoints.append(ec.validate_configuration(candidate, condition_dir=se.CONDITION_DIR)["scenario"]["random_seed"])
    repeated = edge_dir / "repeat.json"
    ec.save_configuration_as(repeated, valid_edges, condition_dir=se.CONDITION_DIR)
    repeat_first = repeated.read_bytes()
    ec.save_configuration(repeated, valid_edges, condition_dir=se.CONDITION_DIR)
    repeat_second = repeated.read_bytes()
    check(evidence, "valid_edge_semantics_and_seed_endpoints", endpoints == [0, 2**63 - 1] and repeat_first == repeat_second, "all traffic/target disabled, negative Absolute-Z, zero hazard/TOR, auto-end with TOR disabled and seed endpoints validate canonically", {"seeds": endpoints, "bytes_stable": repeat_first == repeat_second})

    for name, original in originals.items():
        setattr(service, name, original)

    base.configure_editor(editor, trial=1950, signature=(True, True, False), tor_enabled=True, tor_value=0.05, end_enabled=False)
    editor._loaded_scenario["random_seed"] = 8101
    hmi_applied_payload = editor._current_configuration_payload()
    hmi_applied_path = edge_dir / "hmi_applied.json"
    ec.save_configuration_as(hmi_applied_path, hmi_applied_payload, condition_dir=se.CONDITION_DIR)
    base.configure_editor(editor, trial=1951, signature=(False, True, False), ego_speed=6.5, tor_enabled=False, end_enabled=False)
    editor._loaded_scenario["random_seed"] = 8102
    hmi_draft_payload = editor._current_configuration_payload()
    hmi_draft_path = edge_dir / "hmi_draft.json"
    ec.save_configuration_as(hmi_draft_path, hmi_draft_payload, condition_dir=se.CONDITION_DIR)
    editor._load_configuration_draft(hmi_applied_path)
    editor.trial_number_model.set_value(1950)
    editor._on_start()
    await base.wait_for(lambda: "tor" in editor.manager.trial_status()["events_fired"], 400)
    hmi_service = editor.manager
    hmi_runtime = base.manager_of(editor)
    applied_condition = hmi_runtime.condition_manager.active_condition["condition_id"]
    warning_before_load = copy.deepcopy(hmi_runtime.hmi.status().get("last_warning"))
    log_before_load = hmi_runtime.logger.csv_path
    editor._load_configuration_draft(hmi_draft_path)
    await base.updates(3)
    warning_after_load = copy.deepcopy(hmi_runtime.hmi.status().get("last_warning"))
    check(evidence, "load_during_active_hmi_audio_is_draft_only", editor.manager is hmi_service and base.manager_of(editor) is hmi_runtime and hmi_runtime.condition_manager.active_condition["condition_id"] == applied_condition and applied_condition == "fixed_visual_audio" and warning_before_load == warning_after_load and tuple((warning_after_load or {}).get("modalities") or ()) == ("visual_text", "auditory_tone") and hmi_runtime.logger.active and hmi_runtime.logger.csv_path == log_before_load and editor._associated_configuration_path == hmi_draft_path.resolve(), "loading during actual visual/audio HMI output preserves live Condition/HMI/log/world ownership and only changes the draft", {"condition": applied_condition, "warning": warning_after_load, "log": log_before_load, "association": editor._associated_configuration_path})
    editor._on_abort()
    await base.updates(4)

    context = omni.usd.get_context()
    await context.close_stage_async()
    await base.updates(20)
    editor._refresh_monitor()
    editor._load_configuration_draft(hmi_draft_path)
    no_stage_ok = editor.manager is None and editor.manager_stage is None and editor._associated_configuration_path == hmi_draft_path.resolve() and "Stage: NOT OPEN" in editor.monitor_label.text
    await context.new_stage_async()
    await base.updates(8)
    editor._load_configuration_draft(hmi_applied_path)
    wrong_stage_ok = editor.manager is None and editor.manager_stage is None and editor._associated_configuration_path == hmi_applied_path.resolve()
    await context.close_stage_async()
    await base.open_scene(scene)
    check(evidence, "load_without_stage_and_on_wrong_stage_remains_pure_draft", no_stage_ok and wrong_stage_ok, "valid loads hydrate with no/wrong stage without constructing manager, running, resetting or logging", {"no_stage": no_stage_ok, "wrong_stage": wrong_stage_ok})


async def main():
    settings = carb.settings.get_settings()
    evidence_path = Path(settings.get_as_string("/llmPdaTask16/evidencePath")).resolve()
    tier = int(settings.get_as_int("/llmPdaTask16/taskTier"))
    run_id = settings.get_as_string("/llmPdaTask16/runId")
    paths = {
        "evidence": evidence_path,
        "repo": Path(settings.get_as_string("/llmPdaTask16/repoRoot")).resolve(),
        "scene": Path(settings.get_as_string("/llmPdaTask16/scenePath")).resolve(),
        "extension": Path(settings.get_as_string("/llmPdaTask16/extensionRoot")).resolve(),
        "baseline_helper": Path(settings.get_as_string("/llmPdaTask16/baselineHelperPath")).resolve(),
    }
    base = load_module("task0015_runtime_probe", Path(settings.get_as_string("/llmPdaTask16/task15ProbePath")).resolve())
    evidence = {
        "schema": "llm_pda_task_0016_kit_probe_v1",
        "run_id": run_id,
        "tier": tier,
        "started_utc": utc(),
        "finished_utc": None,
        "status": "RUNNING",
        "checks": [],
        "cleanup": {},
        "exception": None,
    }
    exit_code = 1
    try:
        carb.log_info(f"{START_MARKER} run_id={run_id} tier={tier}")
        await base.updates(5)
        if tier == 3:
            await run_task16_tier3(evidence, settings, paths, base)
        elif tier == 4:
            await run_task16_tier4(evidence, settings, paths, base)
        else:
            raise ProbeFailure(f"Unsupported tier {tier}")
        evidence["status"] = "PASS"
        exit_code = 0
    except Exception as exc:
        evidence["status"] = "FAIL"
        evidence["exception"] = {"type": type(exc).__name__, "message": str(exc), "traceback": traceback.format_exc()}
        carb.log_error(f"LLM_PDA_TASK0016 PROBE_FAILURE run_id={run_id}: {traceback.format_exc()}")
    finally:
        try:
            timeline = omni.timeline.get_timeline_interface()
            timeline.stop()
            await base.updates(5)
            evidence["cleanup"]["timeline_stopped"] = not timeline.is_playing()
        except Exception as exc:
            evidence["cleanup"]["timeline_error"] = f"{type(exc).__name__}: {exc}"
        try:
            context = omni.usd.get_context()
            if context.get_stage() is not None:
                await context.close_stage_async()
                await base.updates(8)
            evidence["cleanup"]["stage_closed"] = context.get_stage() is None
        except Exception as exc:
            evidence["cleanup"]["stage_error"] = f"{type(exc).__name__}: {exc}"
        if not evidence["cleanup"].get("timeline_stopped") or not evidence["cleanup"].get("stage_closed"):
            evidence["status"] = "FAIL"
            exit_code = 1
        evidence["finished_utc"] = utc()
        write_json(evidence_path, evidence)
        carb.log_info(f"{END_MARKER} run_id={run_id} tier={tier} status={evidence['status']}")
        omni.kit.app.get_app().post_uncancellable_quit(exit_code)


asyncio.ensure_future(main())
