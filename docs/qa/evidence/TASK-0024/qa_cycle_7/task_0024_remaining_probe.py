"""Independent QA-only Kit feature probe for pretrial warning preparation."""
import asyncio
import copy
from datetime import datetime, timezone
import hashlib
import gc
import json
import importlib
from pathlib import Path
import shutil
import threading
import time
import traceback

import carb
import carb.settings
import omni.kit.app
import omni.usd
from pxr import Usd, UsdGeom

SUPPORTED_MODES = frozenset({
    "fixed", "disabled", "external", "research", "research_audio", "asset_after_start",
    "fixed_visual_audio", "fixed_audio_only", "regression", "ui", "live", "outage",
    "edge_stale", "edge_external", "research_edge", "asset_edge", "repeat_tor",
    "backend_after_start", "update_keep", "update_replace", "update_invalid",
    "update_pending", "update_late", "update_cutoff", "update_timeout",
    "update_outage", "update_disclosure_failure", "update_duplicate",
    "update_reset", "update_abort", "update_complete", "update_sequential",
    "update_traffic_unavailable", "update_unauthorized_scope", "reenable",
})


def record(evidence, name, passed, observed):
    evidence["checks"].append({"name": name, "status": "PASS" if passed else "FAIL",
                               "observed": observed,
                               "timestamp_utc": datetime.now(timezone.utc).isoformat()})
    if not passed:
        raise AssertionError(f"{name}: {observed!r}")


def position_z_m(stage, path, meters_per_unit):
    prim = stage.GetPrimAtPath(path)
    matrix = UsdGeom.Xformable(prim).ComputeLocalToWorldTransform(Usd.TimeCode.Default())
    return float(matrix.ExtractTranslation()[2]) * float(meters_per_unit)


class Secret:
    def __init__(self):
        self.available = True

    def resolve(self, _reference):
        if not self.available:
            raise RuntimeError("QA credential intentionally unavailable")
        return "TASK23_QA_SECRET"


class Connector:
    def __init__(self, contracts):
        self.contracts = contracts
        self.calls = 0
        self.requests = []
        self.started = threading.Event()
        self.release = threading.Event()
        self.disclosure_reader = None
        self.disclosure_at_submit = None
        self.mode = "valid"
        self.update_action = "keep"
        self.update_release = threading.Event()
        self.update_started = threading.Event()
        self.update_calls = 0
        self.update_disclosure_at_submit = None
        self.update_responded = threading.Event()
        self.update_responded_at = None

    def request(self, request_bytes, *, credential, timeout_s, max_response_bytes):
        self.calls += 1
        request = json.loads(bytes(request_bytes).decode("utf-8"))
        self.requests.append(request)
        if request["metadata"].get("mode") == "PREPARED_UPDATE":
            self.update_calls += 1
            if self.disclosure_reader is not None:
                self.update_disclosure_at_submit = self.disclosure_reader()
            self.update_started.set()
            self.update_release.wait(timeout=max(2.0, float(timeout_s) * 2))
            response = {"schema": "llm_pda_warning_update_response_v1",
                        "metadata": request["metadata"],
                        "result": ({"action": "replace", "message_stimulus_id": "m2"}
                                   if self.update_action == "replace" else
                                   {"action": "keep"})}
            if self.update_action == "invalid":
                response["result"] = {"action": "replace", "message_stimulus_id": "unapproved"}
            self.update_responded_at = time.monotonic()
            self.update_responded.set()
            return self.contracts.ConnectorResult(True, json.dumps(response).encode("utf-8"), status_code=200)
        if self.disclosure_reader is not None:
            self.disclosure_at_submit = self.disclosure_reader()
        self.started.set()
        self.release.wait(timeout=max(2.0, float(timeout_s) * 2))
        metadata = request["metadata"]
        research = "binding_digest" in metadata
        keys = ("request_id", "correlation_id", "epoch", "trial_token", "provider_id",
                "connector_id", "model", "config_digest", "condition_digest", "selection_digest")
        if research:
            keys += ("binding_digest", "catalog_digest", "library_id", "library_version",
                     "library_digest", "preparation_digest")
        selected = ({"delivery_stimulus_id": "tone"} if self.mode == "asset_delivery"
                    else {"message_stimulus_id": "m1"})
        response = {"schema": ("llm_pda_llm_research_response_v1" if research
                               else self.contracts.RESPONSE_SCHEMA),
                    **{key: metadata[key] for key in keys},
                    "proposal": (selected if research else
                                 {"message": {"enabled": True, "text": "QA PREPARED WARNING"},
                                  "provider_metadata": {"response_id": "task23-qa", "finish_reason": "fixture"}})}
        if self.mode == "wrong_id":
            response["request_id"] = "wrong-request-id"
        if self.mode == "oversize":
            return self.contracts.ConnectorResult(False, error_category="response_too_large")
        return self.contracts.ConnectorResult(True, json.dumps(response).encode("utf-8"), status_code=200)

    def close(self):
        self.release.set()
        self.update_release.set()


async def run():
    settings = carb.settings.get_settings()
    run_id = settings.get_as_string("/llmPdaTask23/runId")
    evidence_path = Path(settings.get_as_string("/llmPdaTask23/evidencePath"))
    scene = Path(settings.get_as_string("/llmPdaTask23/scenePath"))
    root = Path(settings.get_as_string("/llmPdaTask23/repoRoot"))
    mode = settings.get_as_string("/llmPdaTask23/mode")
    if mode not in SUPPORTED_MODES:
        raise ValueError(f"Unsupported QA mode: {mode}")
    is_update = mode.startswith("update_")
    evidence = {"schema": "llm_pda_task_0023_kit_qa_v1", "run_id": run_id,
                "mode": mode, "scene": str(scene), "status": "RUNNING", "checks": []}
    app = omni.kit.app.get_app()
    context = omni.usd.get_context()
    manager = None
    connector = None
    prior_data_root = None
    logger_module = None
    exit_code = 1
    carb.log_info(f"LLM_PDA_TASK0023 RUN_START run_id={run_id} mode={mode}")
    try:
        opened = await context.open_stage_async(str(scene))
        if isinstance(opened, tuple):
            opened = opened[0]
        for _ in range(3):
            await app.next_update_async()
        stage = context.get_stage()
        record(evidence, "scene_open", bool(opened) and stage is not None, bool(opened))
        frame_started = time.monotonic()
        try:
            await asyncio.wait_for(context.next_frame_async(), timeout=30.0)
        except asyncio.TimeoutError:
            record(evidence, "first_usd_frame_ready", False,
                   {"status": "TIMEOUT", "elapsed_s": time.monotonic() - frame_started,
                    "timeout_s": 30.0, "stage_open": context.get_stage() is stage})
        record(evidence, "first_usd_frame_ready", context.get_stage() is stage
               and stage.GetPseudoRoot().IsValid(),
               {"status": "READY", "elapsed_s": time.monotonic() - frame_started,
                "timeout_s": 30.0, "stage_open": context.get_stage() is stage})
        from llm_pda_simulator.scenario_manager import ScenarioManager
        from llm_pda_simulator import experiment_logger as logger_module
        from llm_pda_simulator import external_llm_contracts as contracts
        from llm_pda_simulator import external_llm_connector as connector_module
        from llm_pda_simulator import warning_preparation as wp
        prior_data_root = logger_module.EXPERIMENT_DIR
        logger_module.EXPERIMENT_DIR = evidence_path.parent / "participant_data"
        if mode == "reenable":
            import omni.ui as ui
            from llm_pda_simulator.scenario_editor import ScenarioEditor
            ext = app.get_extension_manager()
            ext_id = "llm_pda.simulator-0.8.0"
            observations = []
            for repeat in range(2):
                ext.set_extension_enabled_immediate(ext_id, False)
                for _ in range(8):
                    await app.next_update_async()
                disabled = not ext.is_extension_enabled(ext_id)
                ext.set_extension_enabled_immediate(ext_id, True)
                for _ in range(12):
                    await app.next_update_async()
                gc.collect()
                current_editor_class = importlib.import_module(
                    "llm_pda_simulator.scenario_editor").ScenarioEditor
                active_editors = [value for value in gc.get_objects()
                                  if isinstance(value, current_editor_class)
                                  and getattr(value, "_ui_subscription", None) is not None]
                visible_windows = [window for window in ui.Workspace.get_windows()
                                   if getattr(window, "title", "") == "LLM-PDA Driving Simulator"
                                   and window.visible]
                observations.append({"repeat": repeat + 1, "disabled": disabled,
                                     "enabled": ext.is_extension_enabled(ext_id),
                                     "active_editors": len(active_editors),
                                     "visible_windows": len(visible_windows)})
                record(evidence, "extension_reenable_single_ui_and_callback_" + str(repeat + 1),
                       disabled and ext.is_extension_enabled(ext_id)
                       and len(active_editors) == 1 and len(visible_windows) == 1,
                       observations[-1])
            evidence["reenable_observations"] = observations
            evidence["status"] = "PASS"
            exit_code = 0
            return
        if mode == "ui":
            import omni.ui as ui
            from llm_pda_simulator.scenario_editor import ScenarioEditor
            ui_window = ui.Window("TASK-0023 QA Researcher Panel", width=800, height=900,
                                  visible=False)
            editor = ScenarioEditor()
            with ui_window.frame:
                with ui.ScrollingFrame():
                    editor.build_ui()
            editor.participant_model.set_value("QA23")
            editor.session_model.set_value(run_id)
            editor._on_prepare_warning()
            for _ in range(3):
                await app.next_update_async()
            prepared = editor.manager.preparation_status() if editor.manager else {}
            record(evidence, "panel_prepare_before_start",
                   prepared.get("status") == "PREPARED"
                   and editor.preparation_label.text.startswith("Warning: PREPARED"),
                   {"preparation": prepared,
                    "label": editor.preparation_label.text,
                    "status": editor.status_label.text})
            digest = editor.manager.prepared_warning().plan_digest
            editor._on_start()
            for _ in range(3):
                await app.next_update_async()
            record(evidence, "panel_start_reuses_prepared_identity",
                   editor.manager.prepared_warning().plan_digest == digest
                   and editor.status_label.text.startswith("Trial 1 started"),
                   {"status": editor.status_label.text,
                    "preparation": editor.manager.preparation_status()})
            editor._on_reset_trial()
            for _ in range(3):
                await app.next_update_async()
            record(evidence, "panel_reset_keeps_prepared_identity",
                   editor.manager.prepared_warning().plan_digest == digest,
                   editor.manager.preparation_status())
            evidence["status"] = "PASS"
            exit_code = 0
            return
        manager = ScenarioManager(stage)
        scenario = json.loads((root / "scenarios" / "m8_condition_demo.json").read_text(encoding="utf-8"))
        scenario["scenario_name"] = "task0023_qa_pretrial"
        if mode == "regression":
            scenario["events"][0]["trigger"] = {"type": "time", "value": 0.3}
            scenario["events"][1]["trigger"] = {"type": "time", "value": 1.0}
            scenario["events"][2]["trigger"] = {"type": "after_event", "event_id": "tor", "value": 0.5}
        else:
            scenario["events"] = []
        condition = json.loads((root / "conditions" / "fixed_visual_only.json").read_text(encoding="utf-8"))
        if mode in ("fixed_visual_audio", "fixed_audio_only"):
            condition = json.loads((root / "conditions" / (mode + ".json")).read_text(encoding="utf-8"))
        if mode == "disabled":
            condition = json.loads((root / "conditions" / "no_warning_control.json").read_text(encoding="utf-8"))
        if mode in ("external", "research", "research_audio", "asset_after_start", "research_edge", "asset_edge", "edge_external", "outage", "live") or is_update:
            connector = Connector(contracts)
            config = {"schema": connector_module.CONFIG_SCHEMA, "provider_id": "external.qa",
                      "connector_id": "fixture-v1", "endpoint": "http://127.0.0.1/qa-only",
                      "model": "deterministic-fixture", "timeout_s": 3.0,
                      "minimum_interval_s": 0.001, "max_request_bytes": 65536,
                      "max_response_bytes": 65536,
                      "credential_ref": "env:TASK23_QA_CANARY"}
            secret = Secret()
            manager.configure_external_llm(config, connector=connector, secret_provider=secret,
                                           diagnostic_dir=evidence_path.parent)
            condition["condition_id"] = "external_qa_task23"
            condition["decision"] = {"provider_id": "external.qa",
                                      "personalize_delivery": mode in ("asset_edge", "research_audio", "asset_after_start"),
                                      "personalize_message": mode not in ("asset_edge", "research_audio", "asset_after_start")}
            condition["extensions"]["llm_pda.external_context_v1"] = {
                "schema": contracts.SELECTION_SCHEMA,
                "sources": ([{"source_id": "sim.front_vehicle.v1", "fields": ["available", "gap_m"]}]
                            if is_update else
                            [{"source_id": "sim.ego.v1", "fields": ["lane", "speed_mps"]}])}
        ok, errors, warnings, _ = manager.prepare_trial(
            scenario, condition,
            warning_execution_mode="LIVE_EXTERNAL" if mode == "live" else "PREPARED")
        record(evidence, "trial_loaded_idle", ok and not errors and not manager.timeline.is_playing(),
               {"ok": ok, "errors": errors, "warnings": warnings})
        initial = manager.preparation_status()
        record(evidence, "initial_not_prepared", initial["status"] == "NOT_PREPARED", initial)
        if mode == "regression":
            paths = ("/World/WizardVehicle1/Vehicle",
                     "/World/DrivingDemo/CenterFrontVehicle")
            world_before = [position_z_m(stage, path, manager.meters_per_unit) for path in paths]
            manager.perception.update(0.001, 0.0)
            world_after = [position_z_m(stage, path, manager.meters_per_unit) for path in paths]
            record(evidence, "perception_read_only_world", world_before == world_after,
                   {"before": world_before, "after": world_after})
        if mode in ("external", "research", "research_audio", "asset_after_start", "research_edge", "asset_edge", "edge_external", "outage", "live") or is_update:
            manager.perception.update(0.001, 0.0)
            evidence["preparation_perception"] = manager.perception.snapshot()
        if mode in ("research", "research_audio", "asset_after_start", "research_edge", "asset_edge") or is_update:
            from llm_pda_simulator import warning_stimuli as ws
            from llm_pda_simulator import research_selection as rs
            original_stimuli_root = ws.PACKAGE_STIMULI_ROOT
            stimulus_root = (ws.PACKAGE_STIMULI_ROOT if mode in ("research_audio", "asset_after_start")
                             else evidence_path.parent / "qa_stimuli")
            library_folder = stimulus_root / "qa23"
            if mode not in ("research_audio", "asset_after_start"):
                library_folder.mkdir(parents=True, exist_ok=True)
            library = {"schema": ws.SCHEMA, "library_id": "qa23", "version": "1",
                       "messages": [{"id": "m1", "text": "QA APPROVED PREPARED WARNING",
                                     "approval_state": "approved"},
                                    {"id": "m2", "text": "QA APPROVED UPDATED WARNING",
                                     "approval_state": "approved"}],
                       "deliveries": [{"id": "d1", "approval_state": "approved",
                                       "visual_text": {"enabled": True, "duration_s": 2.0},
                                       "tone": {"enabled": False, "frequency_hz": 700.0,
                                                "duration_ms": 100, "intensity": 0.5},
                                       "speech": {"enabled": False, "voice": None, "engine": None,
                                                  "rate": 0, "volume": 50},
                                       "audio_order": None, "gap_ms": 0}], "assets": []}
            if mode in ("asset_edge", "research_audio", "asset_after_start"):
                qa_asset_fixture = (root / "docs/qa/evidence/TASK-0021/qa_cycle_3/isolated"
                                    / "llm_pda.simulator/stimuli/qa_fixture")
                if mode == "asset_edge":
                    shutil.copytree(qa_asset_fixture, stimulus_root / "qa_fixture")
                else:
                    expected_package = evidence_path.parent / "llm_pda.simulator"
                    record(evidence, "synthetic_audio_in_qa_package_root",
                           Path(ws.__file__).resolve().is_relative_to(expected_package.resolve())
                           and stimulus_root.resolve() == (expected_package / "stimuli").resolve()
                           and (stimulus_root / "qa_fixture/assets/tone.wav").is_file(),
                           {"module": str(Path(ws.__file__).resolve()),
                            "stimulus_root": str(stimulus_root),
                            "expected_package": str(expected_package)})
                library = json.loads((stimulus_root / "qa_fixture/library.json").read_text(encoding="utf-8"))
                library_folder = stimulus_root / "qa_fixture"
                connector.mode = "asset_delivery"
            else:
                (library_folder / "library.json").write_text(json.dumps(library), encoding="utf-8")
            ws.PACKAGE_STIMULI_ROOT = stimulus_root
            snapshot = ws.load_warning_stimulus_library(library["library_id"])
            binding = {"schema": rs.BINDING_SCHEMA, "library_id": library["library_id"],
                       "library_version": library["version"], "library_digest": snapshot.digest,
                       "personalization_kind": "qa_opaque", "catalog_id": "qa_catalog",
                       "eligible_message_ids": (["qa_message"] if mode in ("asset_edge", "research_audio", "asset_after_start") else ["m1", "m2"]),
                       "eligible_delivery_ids": (["tone"] if mode in ("asset_edge", "research_audio", "asset_after_start") else ["d1"]),
                       "baseline_message_id": ("qa_message" if mode in ("asset_edge", "research_audio", "asset_after_start") else None),
                       "baseline_delivery_id": (None if mode in ("asset_edge", "research_audio", "asset_after_start") else "d1"),
                       "provider_id": "external.qa", "model": "deterministic-fixture",
                       "deployment_id": "qa_deployment", "expected_artifacts": {}}
            manager.load_research_selection_binding(binding)
            connector.disclosure_reader = lambda: json.loads(manager.logger.events_path.read_text(encoding="utf-8"))
        identity = {"participant_id": "QA23", "session_id": run_id, "trial_number": 1}
        if mode == "live":
            record(evidence, "live_mode_does_not_require_preparation",
                   manager.warning_execution_mode == "LIVE_EXTERNAL"
                   and manager.preparation_status()["status"] == "NOT_PREPARED",
                   manager.preparation_status())
            manager.run(identity)
            await asyncio.wait_for(app.next_update_async(), timeout=30.0)
            record(evidence, "live_start_no_prepared_slot", manager.timeline.is_playing()
                   and manager._running_warning is None, manager.warning_execution_mode)
            manager.trigger_tor(manager.simulation_time, reason="qa_live_tor")
            for _ in range(100):
                if connector.started.is_set():
                    break
                await app.next_update_async()
            record(evidence, "live_tor_submits_only_in_live_mode",
                   connector.started.is_set() and connector.calls == 1
                   and not manager.ego_authority.automation_active,
                   {"calls": connector.calls, "authority": manager.ego_authority.control_snapshot()})
            connector.release.set()
            for _ in range(200):
                if any(x["event_type"] == "warning_plan" for x in manager.logger._events):
                    break
                await app.next_update_async()
            manager.reset_trial()
            live_log = json.loads(manager.logger._last_saved_events.read_text(encoding="utf-8"))
            live_warnings = [x for x in live_log["events"] if x["event_type"] == "warning_plan"]
            record(evidence, "live_completion_logged_without_prepared_fallback",
                   live_log["warning_execution"]["mode"] == "LIVE_EXTERNAL"
                   and len(live_warnings) == 1
                   and live_warnings[0]["details"]["warning_plan"]["message"]["text"]
                   == "QA PREPARED WARNING",
                   {"warning_execution": live_log["warning_execution"],
                    "warning_count": len(live_warnings)})
            evidence["status"] = "PASS"
            exit_code = 0
            return
        if mode == "edge_stale":
            record(evidence, "unprepared_start_rejected", _start_blocked(manager),
                   manager.preparation_status())
            first = manager.prepare_warning(identity)
            record(evidence, "edge_initial_fixed_prepared", first["status"] == "PREPARED", first)
            original_text = manager.condition_manager.active_condition["warning"]["message"]["text"]
            manager.condition_manager.active_condition["warning"]["message"]["text"] = "QA CHANGED"
            record(evidence, "changed_condition_stale_and_start_blocked",
                   manager.preparation_status()["status"] == "STALE" and _start_blocked(manager),
                   manager.preparation_status())
            manager.condition_manager.active_condition["warning"]["message"]["text"] = original_text
            record(evidence, "explicit_reprepare_after_condition_change",
                   manager.prepare_warning()["status"] == "PREPARED", manager.preparation_status())
            manager.load_personalization_context({"schema": "llm_pda_personalization_context_v1",
                                                  "profile_category_id": "qa_group"})
            record(evidence, "changed_profile_stale_and_start_blocked",
                   manager.preparation_status()["status"] == "STALE" and _start_blocked(manager),
                   manager.preparation_status())
            record(evidence, "explicit_reprepare_after_profile_change",
                   manager.prepare_warning()["status"] == "PREPARED", manager.preparation_status())
            manager.active_scenario["scenario_name"] = "task0023_qa_scenario_changed"
            record(evidence, "changed_scenario_stale_and_start_blocked",
                   manager.preparation_status()["status"] == "STALE" and _start_blocked(manager),
                   manager.preparation_status())
            evidence["status"] = "PASS"
            exit_code = 0
            return
        if mode == "edge_external":
            record(evidence, "unprepared_start_rejected", _start_blocked(manager),
                   manager.preparation_status())
            pending = manager.prepare_warning(identity)
            record(evidence, "edge_pending_preparation", pending["status"] == "PREPARING", pending)
            for _ in range(100):
                if connector.started.is_set():
                    break
                await app.next_update_async()
            record(evidence, "edge_provider_request_started", connector.started.is_set(), connector.calls)
            manager.reset_trial()
            record(evidence, "reset_cancels_inflight", manager.preparation_status()["status"] != "PREPARED"
                   and manager.prepared_warning() is None, manager.preparation_status())
            connector.release.set()
            for _ in range(30):
                await app.next_update_async()
            record(evidence, "late_completion_cannot_restore_artifact", manager.prepared_warning() is None,
                   manager.preparation_status())
            manager.perception.update(0.001, 0.0)
            connector.started.clear()
            connector.mode = "wrong_id"
            status = manager.prepare_warning()
            record(evidence, "wrong_id_request_submitted", status["status"] == "PREPARING", status)
            for _ in range(200):
                if manager.preparation_status()["status"] != "PREPARING":
                    break
                await app.next_update_async()
            record(evidence, "wrong_id_fails_without_fallback", manager.preparation_status()["status"]
                   == "FAILED" and manager.prepared_warning() is None,
                   manager.preparation_status())
            connector.mode = "oversize"
            status = manager.prepare_warning()
            record(evidence, "oversize_request_submitted", status["status"] == "PREPARING", status)
            for _ in range(200):
                if manager.preparation_status()["status"] != "PREPARING":
                    break
                await app.next_update_async()
            record(evidence, "oversize_fails_without_fallback", manager.preparation_status()["status"]
                   == "FAILED" and manager.prepared_warning() is None,
                   manager.preparation_status())
            connector.mode = "valid"
            status = manager.prepare_warning()
            for _ in range(200):
                if manager.preparation_status()["status"] != "PREPARING":
                    break
                await app.next_update_async()
            record(evidence, "recovery_explicit_reprepare", manager.preparation_status()["status"]
                   == "PREPARED", manager.preparation_status())
            manager.disable_external_llm()
            record(evidence, "provider_policy_change_stale", manager.preparation_status()["status"]
                   == "STALE" and _start_blocked(manager), manager.preparation_status())
            manager.configure_external_llm(config, connector=connector, secret_provider=Secret(),
                                           diagnostic_dir=evidence_path.parent)
            connector.release = threading.Event()
            connector.started.clear()
            pending = manager.prepare_warning()
            for _ in range(100):
                if connector.started.is_set():
                    break
                await app.next_update_async()
            record(evidence, "abort_cycle_request_started", pending["status"] == "PREPARING"
                   and connector.started.is_set(), pending)
            manager.abort_trial()
            connector.release.set()
            for _ in range(30):
                await app.next_update_async()
            record(evidence, "abort_cancels_inflight_late_result",
                   manager.preparation_status()["status"] == "FAILED"
                   and manager.preparation_status()["reason"] == "trial_abort"
                   and manager.prepared_warning() is None,
                   manager.preparation_status())
            evidence["status"] = "PASS"
            exit_code = 0
            return
        status = manager.prepare_warning(identity)
        record(evidence, "preparation_does_not_start_timeline", not manager.timeline.is_playing(), status)
        if mode in ("fixed", "fixed_visual_audio", "fixed_audio_only", "disabled"):
            record(evidence, "local_preparation_creates_no_provisional_event_file",
                   manager.logger.events_path is None, manager.logger.events_path)
        if mode in ("external", "research", "research_audio", "asset_after_start", "research_edge", "asset_edge", "outage") or is_update:
            record(evidence, "external_preparing", status["status"] == "PREPARING", status)
            for _ in range(150):
                if connector.started.is_set():
                    break
                await app.next_update_async()
            record(evidence, "request_before_start", connector.started.is_set() and connector.calls == 1
                   and not manager.timeline.is_playing(), {"calls": connector.calls})
            if mode in ("research", "research_audio", "asset_after_start", "research_edge", "asset_edge") or is_update:
                disclosure = connector.disclosure_at_submit
                reserved_path = manager.logger.events_path
                record(evidence, "disclosure_durable_before_submit",
                       disclosure is not None and disclosure["events"][0]["event_type"]
                       == "research_disclosure",
                       disclosure["events"][0] if disclosure else None)
            record(evidence, "start_blocked_while_preparing", _start_blocked(manager),
                   manager.preparation_status())
            connector.release.set()
            for _ in range(200):
                if manager.preparation_status()["status"] != "PREPARING":
                    break
                await app.next_update_async()
        status = manager.preparation_status()
        record(evidence, "prepared_before_start", status["status"] == "PREPARED"
               and not manager.timeline.is_playing(), status)
        if mode == "outage":
            secret.available = False
            readiness = manager.condition_manager.provider_readiness("external.qa")
            record(evidence, "credential_outage_after_preparation",
                   readiness["status"] == "failed"
                   and manager.preparation_status()["status"] == "PREPARED", readiness)
        artifact = manager.prepared_warning()
        plan = artifact.plan_copy()
        record(evidence, "canonical_frozen_digest", artifact.plan_digest == wp.canonical_digest(plan)
               and bool(artifact.audit().get("condition_digest"))
               and bool(artifact.audit().get("scenario_digest")), artifact.audit())
        plan["message"]["text"] = "MUTATED QA COPY"
        record(evidence, "returned_copy_isolated", artifact.plan_copy()["message"]["text"]
               != "MUTATED QA COPY", artifact.plan_copy()["message"]["text"])
        if mode == "asset_edge":
            audio_path = library_folder / "assets/tone.wav"
            original_asset = audio_path.read_bytes()
            audio_path.write_bytes(original_asset[:-1] + bytes([original_asset[-1] ^ 1]))
            record(evidence, "post_preparation_asset_tamper_blocks_start",
                   manager.preparation_status()["status"] == "STALE"
                   and manager.prepared_warning() is None
                   and _start_blocked(manager), manager.preparation_status())
            evidence["status"] = "PASS"
            exit_code = 0
            return
        if mode in ("external", "research", "research_audio", "asset_after_start", "research_edge", "outage") or is_update:
            expected_text = ("Synthetic warning test cue." if mode in ("research_audio", "asset_after_start") else
                             "QA APPROVED PREPARED WARNING" if mode in ("research", "research_edge") or is_update
                             else "QA PREPARED WARNING")
            record(evidence, "external_prepared_message", artifact.plan_copy()["message"]["text"]
                   == expected_text, artifact.plan_copy()["message"]["text"])
            if mode in ("research", "research_audio", "asset_after_start", "research_edge") or is_update:
                audit = artifact.audit()
                record(evidence, "approved_id_and_library_frozen",
                       audit["message_stimulus_id"] == ("qa_message" if mode in ("research_audio", "asset_after_start") else "m1")
                       and audit["delivery_stimulus_id"] == ("tone" if mode in ("research_audio", "asset_after_start") else "d1")
                       and audit["library_digest"] == snapshot.digest, audit)
            request_text = json.dumps(connector.requests[0], sort_keys=True)
            record(evidence, "request_excludes_identity", "QA23" not in request_text
                   and run_id not in request_text, len(request_text))
            if not is_update:
                sample = connector.requests[0]["observations"]["sim.ego.v1"]
                ego_snapshot = evidence["preparation_perception"]["ego"]
                record(evidence, "selected_pretrial_ego_values_frozen",
                       sample["values"] == {"lane": ego_snapshot["lane"],
                                            "speed_mps": ego_snapshot["speed_mps"]}
                       and sample["simulation_time_s"] == 0.0,
                       sample)
        else:
            record(evidence, "fixed_no_external_request", connector is None, None)
        if mode == "disabled":
            record(evidence, "disabled_warning_frozen", artifact.plan_copy()["enabled"] is False,
                   artifact.plan_copy())
        plan_digest = artifact.plan_digest
        if mode == "research_edge":
            manager.set_experiment_context({"participant_id": "QA_DIFFERENT"})
            record(evidence, "changed_pretrial_log_identity_blocks_start", _start_blocked(manager),
                   manager.preparation_status())
            manager.set_experiment_context({"participant_id": "QA23"})
        manager.run()
        for _ in range(3):
            await app.next_update_async()
        record(evidence, "start_adopts_plan", manager.timeline.is_playing()
               and manager.prepared_warning().plan_digest == plan_digest,
               manager.preparation_status())
        if mode == "regression":
            record(evidence, "physx_automation_active_before_tor",
                   manager.ego_authority.automation_active, manager.ego_authority.control_snapshot())
        if mode in ("research", "research_audio", "asset_after_start", "research_edge") or is_update:
            record(evidence, "start_adopts_disclosure_file", manager.logger.events_path.exists()
                   and manager.logger.events_path == reserved_path,
                   str(manager.logger.events_path))
        request_count = connector.calls if connector else 0
        if mode == "asset_after_start":
            audio_path = library_folder / "assets/tone.wav"
            original_asset_after_start = audio_path.read_bytes()
            audio_path.write_bytes(original_asset_after_start[:-1] +
                                   bytes([original_asset_after_start[-1] ^ 1]))
            record(evidence, "approved_audio_removed_after_start",
                   manager._running_warning.current.artifact.plan_digest == plan_digest
                   and hashlib.sha256(audio_path.read_bytes()).hexdigest() !=
                   hashlib.sha256(original_asset_after_start).hexdigest(),
                   {"path": str(audio_path), "sealed_digest": plan_digest})
        if mode == "backend_after_start":
            original_visual_present = manager.hmi.visual.present
            manager.hmi.visual.present = lambda *_args: False
        if is_update:
            original_digest = manager._running_warning.current.artifact.plan_digest
            record(evidence, "start_sealed_revision_zero",
                   manager._running_warning.current.number == 0
                   and original_digest == plan_digest,
                   manager._running_warning.current.audit())
            if mode in ("update_traffic_unavailable", "update_unauthorized_scope"):
                if mode == "update_traffic_unavailable":
                    original_snapshot = manager.perception.snapshot
                    sampled = copy.deepcopy(original_snapshot())
                    sampled.pop("primary_front_hazard", None)
                    manager.perception.snapshot = lambda: sampled
                    try:
                        negative = manager.request_warning_traffic_update()
                    finally:
                        manager.perception.snapshot = original_snapshot
                    rejected = negative == {"status": "rejected",
                                            "reason": "selected_traffic_unavailable"}
                else:
                    decision = manager.condition_manager.active_condition["decision"]
                    original_decision = copy.deepcopy(decision)
                    decision["personalize_message"] = False
                    decision["personalize_delivery"] = False
                    try:
                        try:
                            manager.request_warning_traffic_update()
                        except RuntimeError as exc:
                            negative = str(exc)
                        else:
                            negative = None
                    finally:
                        decision.clear()
                        decision.update(original_decision)
                    rejected = negative == "Update requires an authorized external warning binding."
                record(evidence, "unavailable_or_unauthorized_update_rejected_before_submit",
                       rejected and connector.update_calls == 0
                       and manager._running_warning.current.number == 0,
                       {"mode": mode, "result": negative, "update_calls": connector.update_calls})
                manager.trigger_tor(manager.simulation_time, reason="qa_negative_update_tor")
                negative_hmi = copy.deepcopy(manager.hmi.last_warning)
                record(evidence, "negative_update_tor_uses_original_without_transport",
                       connector.calls == request_count
                       and manager._running_warning.current.artifact.plan_digest == original_digest
                       and wp.canonical_digest(negative_hmi["warning_plan"]) == original_digest
                       and not manager.ego_authority.automation_active,
                       {"calls": connector.calls, "digest": original_digest})
                manager.reset_trial()
                negative_path = manager.logger._last_saved_events
                negative_payload = json.loads(negative_path.read_text(encoding="utf-8"))
                negative_warnings = [x for x in negative_payload["events"]
                                     if x["event_type"] == "warning_plan"]
                negative_disclosures = [x for x in negative_payload["events"]
                                        if x["event_type"] == "research_disclosure"]
                record(evidence, "negative_update_participant_log_exact",
                       len(negative_warnings) == 1 and len(negative_disclosures) == 1
                       and negative_warnings[0]["details"]["preparation"]["plan_digest"] == original_digest,
                       {"event_file": str(negative_path),
                        "warning_count": len(negative_warnings),
                        "disclosure_count": len(negative_disclosures)})
                evidence["status"] = "PASS"
                exit_code = 0
                return
            connector.update_action = ("invalid" if mode == "update_invalid" else
                                       "keep" if mode == "update_keep" else "replace")
            if mode == "update_outage":
                secret.available = False
            if mode == "update_disclosure_failure":
                original_disclosure_sink = manager.logger.record_research_disclosure
                manager.logger.record_research_disclosure = lambda *_args: False
            try:
                update = manager.request_warning_traffic_update()
            finally:
                if mode == "update_disclosure_failure":
                    manager.logger.record_research_disclosure = original_disclosure_sink
            if mode == "update_disclosure_failure":
                record(evidence, "active_disclosure_failure_blocks_transport",
                       update == {"status": "rejected", "reason": "disclosure_commit_failed"}
                       and connector.update_calls == 0 and manager._running_warning.current.number == 0,
                       {"result": update, "calls": connector.update_calls})
                manager.trigger_tor(manager.simulation_time, reason="qa_disclosure_failure_tor")
            else:
                record(evidence, "explicit_selected_traffic_update_queued",
                       update["status"] == "pending" and manager._running_warning.pending_correlation_id,
                       update)
                if mode == "update_duplicate":
                    try:
                        manager.request_warning_traffic_update()
                    except RuntimeError as exc:
                        duplicate_rejected = str(exc) == "A running prepared pre-TOR trial is required for an update."
                    else:
                        duplicate_rejected = False
                    record(evidence, "duplicate_update_rejected_without_second_transport",
                           duplicate_rejected and connector.update_calls <= 1,
                           {"rejected": duplicate_rejected, "calls": connector.update_calls})
                if mode == "update_outage":
                    for _ in range(200):
                        if manager._running_warning.pending_correlation_id is None:
                            break
                        await app.next_update_async()
                    record(evidence, "update_credential_outage_preserves_revision",
                           manager._running_warning.last_update_outcome == "transport_error"
                           and manager._running_warning.current.number == 0
                           and connector.update_calls == 0,
                           {"outcome": manager._running_warning.last_update_outcome,
                            "calls": connector.update_calls})
                    manager.trigger_tor(manager.simulation_time, reason="qa_update_outage_tor")
                else:
                    for _ in range(100):
                        if connector.update_started.is_set():
                            break
                        await app.next_update_async()
                    record(evidence, "update_transport_started", connector.update_started.is_set()
                           and connector.update_calls == 1, connector.update_calls)
                    active_disclosure = connector.update_disclosure_at_submit
                    observations = connector.requests[-1]["observations"]
                    record(evidence, "selected_only_durable_active_disclosure_before_submit",
                           active_disclosure is not None
                           and any(x["event_type"] == "research_disclosure" and
                                   x["details"]["request_digest"] == update["request_digest"]
                                   for x in active_disclosure["events"])
                           and set(observations) == {"sim.front_vehicle.v1"}
                           and set(observations["sim.front_vehicle.v1"]["values"]) == {"available", "gap_m"},
                           {"disclosure": active_disclosure["events"][-1] if active_disclosure else None,
                            "observations": observations})
                    if mode in ("update_reset", "update_abort", "update_complete"):
                        lifecycle_at = time.monotonic()
                        if mode == "update_reset":
                            manager.reset_trial()
                        elif mode == "update_abort":
                            manager.abort_trial()
                        else:
                            manager.complete_trial()
                            immediate_path = manager.logger._last_saved_events
                            record(evidence, "off_frame_complete_finalizes_event_file_immediately",
                                   immediate_path is not None and immediate_path.is_file()
                                   and not manager.logger.active,
                                   {"event_file": str(immediate_path),
                                    "logger_active": manager.logger.active})
                        connector.update_release.set()
                        lifecycle_deadline = time.monotonic() + 5.0
                        while not connector.update_responded.is_set() and time.monotonic() < lifecycle_deadline:
                            await asyncio.sleep(0.01)
                        record(evidence, "lifecycle_response_observed_after_invalidation",
                               connector.update_responded.is_set()
                               and connector.update_responded_at >= lifecycle_at,
                               {"mode": mode, "lifecycle_at": lifecycle_at,
                                "response_at": connector.update_responded_at})
                        for _ in range(12):
                            await app.next_update_async()
                        lifecycle_path = manager.logger._last_saved_events
                        lifecycle_payload = (json.loads(lifecycle_path.read_text(encoding="utf-8"))
                                             if lifecycle_path is not None and lifecycle_path.exists() else None)
                        lifecycle_outcomes = ([x["details"].get("outcome")
                                               for x in lifecycle_payload["events"]
                                               if x["event_type"] == "warning_update"]
                                              if lifecycle_payload is not None else [])
                        record(evidence, "pending_lifecycle_cancels_update_without_warning",
                               manager._running_warning is None
                               and lifecycle_payload is not None
                               and not manager.logger.active
                               and lifecycle_payload.get("final_state") == (
                                   "COMPLETE" if mode == "update_complete" else "ABORTED")
                               and not any(x["event_type"] == "warning_plan"
                                           for x in lifecycle_payload["events"])
                               and "replace" not in lifecycle_outcomes
                               and "keep" not in lifecycle_outcomes,
                               {"mode": mode, "logger_active": manager.logger.active,
                                "event_file": str(lifecycle_path),
                                "final_state": (lifecycle_payload.get("final_state")
                                                if lifecycle_payload else None),
                                "update_outcomes": lifecycle_outcomes,
                                "update_responded": connector.update_responded.is_set()})
                        evidence["status"] = "PASS"
                        exit_code = 0
                        return
                    if mode in ("update_pending", "update_late", "update_cutoff"):
                        if mode == "update_cutoff":
                            # Hold only the QA probe's routine drain callback while
                            # the worker response becomes ready. TOR itself remains
                            # the production method and sees an unchanged revision.
                            original_update_drain = manager._drain_warning_update
                            manager._drain_warning_update = lambda: None
                            connector.update_release.set()
                            active_update_provider = manager.condition_manager.decision_manager.provider(
                                "external.qa")
                            deadline = time.monotonic() + 5.0
                            while ((not connector.update_responded.is_set()
                                    or active_update_provider._results.empty())
                                   and time.monotonic() < deadline):
                                await asyncio.sleep(0.01)
                            record(evidence, "same_frame_response_ready_before_tor",
                                   connector.update_responded.is_set()
                                   and not active_update_provider._results.empty()
                                   and manager._running_warning.current.number == 0
                                   and manager._running_warning.pending_correlation_id is not None,
                                   {"response_at": connector.update_responded_at,
                                    "provider_result_queued": not active_update_provider._results.empty(),
                                    "revision": manager._running_warning.current.number})
                        response_ready_at_tor = connector.update_responded.is_set()
                        tor_at = time.monotonic()
                        manager.trigger_tor(manager.simulation_time, reason="qa_pending_update_tor")
                        record(evidence, "pending_at_tor_sealed_revision",
                               manager._running_warning.current.number == 0
                               and manager._running_warning.current.artifact.plan_digest == original_digest
                               and manager._running_warning.last_update_outcome == "pending_at_tor",
                               {"mode": mode, "revision": manager._running_warning.current.audit(),
                                "outcome_at_tor": manager._running_warning.last_update_outcome})
                        if mode == "update_cutoff":
                            manager._drain_warning_update = original_update_drain
                        if mode == "update_late":
                            connector.update_release.set()
                            deadline = time.monotonic() + 5.0
                            while not connector.update_responded.is_set() and time.monotonic() < deadline:
                                await asyncio.sleep(0.01)
                            record(evidence, "response_observed_after_tor",
                                   connector.update_responded.is_set()
                                   and connector.update_responded_at >= tor_at,
                                   {"tor_at": tor_at, "response_at": connector.update_responded_at})
                        if mode in ("update_late", "update_cutoff"):
                            manager._drain_warning_update()
                            record(evidence, "post_tor_update_cancelled_without_acceptance",
                                   manager._running_warning.pending_correlation_id is None
                                   and manager._running_warning.current.number == 0
                                   and manager._running_warning.current.artifact.plan_digest == original_digest
                                   and any(x["event_type"] == "warning_update" and
                                           x["details"].get("outcome") == "pending_cancelled_after_tor"
                                           for x in manager.logger._events)
                                   and not any(x["event_type"] == "warning_update" and
                                               x["details"].get("outcome") in ("replace", "keep")
                                               for x in manager.logger._events),
                                   {"mode": mode, "outcome": manager._running_warning.last_update_outcome})
                        record(evidence, "cutoff_response_order_distinct",
                               (not response_ready_at_tor if mode in ("update_pending", "update_late")
                                else response_ready_at_tor and connector.update_responded_at <= tor_at),
                               {"mode": mode, "ready_at_tor": response_ready_at_tor,
                                "response_at": connector.update_responded_at, "tor_at": tor_at})
                    elif mode == "update_timeout":
                        active_update_provider = manager.condition_manager.decision_manager.provider(
                            "external.qa")
                        original_monotonic = active_update_provider._monotonic
                        update_deadline = active_update_provider._update_pending.deadline
                        forced_now = update_deadline + 0.001
                        try:
                            active_update_provider._monotonic = lambda: forced_now
                            manager._drain_warning_update()
                        finally:
                            active_update_provider._monotonic = original_monotonic
                        record(evidence, "controlled_update_deadline_only_after_prepared_start",
                               active_update_provider.config.timeout_s == 3.0
                               and forced_now > update_deadline
                               and not connector.update_responded.is_set(),
                               {"configured_timeout_s": active_update_provider.config.timeout_s,
                                "update_deadline": update_deadline, "forced_poll_time": forced_now})
                        record(evidence, "update_timeout_preserves_revision",
                               manager._running_warning.pending_correlation_id is None
                               and manager._running_warning.last_update_outcome == "timeout"
                               and manager._running_warning.current.number == 0,
                               {"outcome": manager._running_warning.last_update_outcome,
                                "revision": manager._running_warning.current.audit()})
                        connector.update_release.set()
                        manager.trigger_tor(manager.simulation_time, reason="qa_update_timeout_tor")
                    else:
                        connector.update_release.set()
                        for _ in range(200):
                            if manager._running_warning.pending_correlation_id is None:
                                break
                            await app.next_update_async()
                        slot = manager._running_warning
                        expected_number = 1 if mode in ("update_replace", "update_duplicate", "update_sequential") else 0
                        record(evidence, "update_outcome_and_revision",
                               slot.pending_correlation_id is None
                               and slot.current.number == expected_number
                               and slot.last_update_outcome == ("replace" if expected_number == 1
                                                                else "reject" if mode == "update_invalid" else "keep")
                               and (slot.current.artifact.plan_digest != original_digest
                                    if expected_number == 1 else
                                    slot.current.artifact.plan_digest == original_digest),
                               {"outcome": slot.last_update_outcome, "revision": slot.current.audit()})
                        if mode == "update_sequential":
                            first_digest = slot.current.artifact.plan_digest
                            first_update_calls = connector.update_calls
                            connector.update_started.clear()
                            second = manager.request_warning_traffic_update()
                            for _ in range(200):
                                if slot.pending_correlation_id is None:
                                    break
                                await app.next_update_async()
                            second_disclosure = connector.update_disclosure_at_submit
                            second_request = connector.requests[-1]
                            record(evidence, "sequential_second_replace_and_parent_lineage",
                                   second["status"] == "pending"
                                   and connector.update_calls == first_update_calls + 1
                                   and second_disclosure is not None
                                   and any(x["event_type"] == "research_disclosure"
                                           and x["details"].get("request_digest") == second["request_digest"]
                                           for x in second_disclosure["events"])
                                   and set(second_request["observations"]) == {"sim.front_vehicle.v1"}
                                   and set(second_request["observations"]["sim.front_vehicle.v1"]["values"])
                                   == {"available", "gap_m"}
                                   and slot.current.number == 2
                                   and slot.current.parent_plan_digest == first_digest
                                   and slot.current.artifact.plan_digest != first_digest
                                   and slot.last_update_outcome == "replace",
                                   {"second": second, "revision": slot.current.audit(),
                                    "calls": connector.update_calls})
                        manager.trigger_tor(manager.simulation_time, reason="qa_updated_tor")
            request_count = connector.calls
        if mode == "regression":
            for _ in range(300):
                if manager.trial_state.state == "COMPLETE":
                    break
                await app.next_update_async()
            record(evidence, "scheduled_traffic_tor_end",
                   {"lead_brake", "tor", "trial_end"} <= set(manager.event_scheduler.fired_ids),
                   {"fired": sorted(manager.event_scheduler.fired_ids),
                    "time_s": manager.simulation_time, "state": str(manager.trial_state.state)})
            record(evidence, "takeover_releases_physx_automation",
                   not manager.ego_authority.automation_active,
                   manager.ego_authority.control_snapshot())
            progressed = [position_z_m(stage, path, manager.meters_per_unit) for path in paths]
            record(evidence, "physx_ego_and_kinematic_traffic_progressed",
                   progressed[0] > world_before[0] and progressed[1] > world_before[1],
                   {"before": world_before, "after": progressed})
        elif not is_update:
            manager.trigger_tor(manager.simulation_time, reason="qa_explicit_tor")
        if mode == "repeat_tor":
            before_repeat = {"hmi": len(manager.hmi.history),
                             "plan": sum(x["event_type"] == "warning_plan" for x in manager.logger._events),
                             "update": sum(x["event_type"] == "warning_update" for x in manager.logger._events)}
            manager.trigger_tor(manager.simulation_time, reason="qa_repeated_tor")
            after_repeat = {"hmi": len(manager.hmi.history),
                            "plan": sum(x["event_type"] == "warning_plan" for x in manager.logger._events),
                            "update": sum(x["event_type"] == "warning_update" for x in manager.logger._events)}
            record(evidence, "repeat_tor_one_warning_and_update_audit",
                   before_repeat == after_repeat == {"hmi": 1, "plan": 1, "update": 1}
                   and not manager.ego_authority.automation_active,
                   {"before": before_repeat, "after": after_repeat,
                    "authority": manager.ego_authority.control_snapshot()})
        executed_revision = (manager._running_warning.current if manager._running_warning is not None
                             else None)
        expected_plan = (executed_revision.artifact.plan_copy() if executed_revision is not None
                         else artifact.plan_copy())
        expected_digest = wp.canonical_digest(expected_plan)
        expected_revision_number = executed_revision.number if executed_revision is not None else 0
        hmi_at_tor = copy.deepcopy(manager.hmi.last_warning)
        authority_at_tor = {"automation_active": bool(manager.ego_authority.automation_active),
                            "source_id": manager.ego_authority.active_source_id,
                            "controls": manager.ego_authority.control_snapshot()}
        record(evidence, "sealed_revision_reaches_exact_hmi_input",
               (executed_revision is not None or mode == "regression")
               and expected_digest == (executed_revision.artifact.plan_digest
                                       if executed_revision is not None else plan_digest)
               and hmi_at_tor is not None
               and wp.canonical_digest(hmi_at_tor["warning_plan"]) == expected_digest,
               {"digest": expected_digest, "revision": expected_revision_number,
                "hmi": hmi_at_tor})
        if mode == "asset_after_start":
            audio_path.write_bytes(original_asset_after_start)
        if mode == "backend_after_start":
            manager.hmi.visual.present = original_visual_present
        record(evidence, "tor_executes_frozen_plan_without_request",
               (connector.calls if connector else 0) == request_count
               and manager.prepared_warning().plan_digest == plan_digest,
               {"calls": request_count, "digest": plan_digest})
        manager.reset_trial()
        log_path = manager.logger._last_saved_events
        payload = json.loads(log_path.read_text(encoding="utf-8"))
        warnings = [item for item in payload["events"] if item["event_type"] == "warning_plan"]
        if mode in ("update_pending", "update_late", "update_cutoff"):
            update_outcomes = [item["details"].get("outcome") for item in payload["events"]
                               if item["event_type"] == "warning_update"]
            expected_cancel = mode in ("update_late", "update_cutoff")
            record(evidence, "participant_event_distinguishes_pending_and_late_cancel",
                   update_outcomes.count("pending_at_tor") == 1
                   and ("pending_cancelled_after_tor" in update_outcomes) == expected_cancel
                   and "replace" not in update_outcomes and "keep" not in update_outcomes
                   and len(warnings) == 1
                   and warnings[0]["details"]["preparation"]["revision"] == 0,
                   {"mode": mode, "outcomes": update_outcomes, "file": str(log_path)})
        tor_release_events = [item for item in payload["events"]
                              if item["event_type"] == "authority_transition"
                              and item["details"].get("details", {}).get("reason") == "tor_release"
                              and item["details"].get("source_id") == "keyboard-manual"]
        record(evidence, "takeover_release_observed_before_reset_and_in_file",
               not authority_at_tor["automation_active"] and bool(tor_release_events),
               {"at_tor": authority_at_tor, "event_count": len(tor_release_events)})
        record(evidence, "one_truthful_warning_execution_logged", len(warnings) == 1
               and warnings[0]["details"]["warning_plan"] == expected_plan
               and warnings[0]["details"]["preparation"]["plan_digest"] == expected_digest
               and warnings[0]["details"]["preparation"]["revision"] == expected_revision_number
               and warnings[0]["details"]["hmi_execution"] == hmi_at_tor
               and warnings[0]["details"]["execution"]["sealed_plan_digest"] == expected_digest
               and warnings[0]["details"]["execution"]["hmi_input_digest"] == expected_digest
               and warnings[0]["details"]["execution"]["hmi_returned_plan_digest"] == expected_digest
               and warnings[0]["details"]["execution"]["backend_status"] == {
                   name: hmi_at_tor["backend_status"].get(name)
                   for name in warnings[0]["details"]["execution"]["requested_backends"]},
               {"count": len(warnings), "path": str(log_path),
                "hmi": warnings[0]["details"]["hmi_execution"] if warnings else None})
        if mode in ("fixed_visual_audio", "fixed_audio_only"):
            execution = warnings[0]["details"]["execution"]
            expected_backends = ({"visual_text", "auditory_tone"}
                                 if mode == "fixed_visual_audio" else {"auditory_tone"})
            record(evidence, "fixed_audio_backends_truthful",
                   execution["execution_outcome"] == "execution_complete"
                   and set(execution["requested_backends"]) == expected_backends
                   and all(execution["backend_status"].get(name) is True
                   for name in expected_backends), execution)
        if mode in ("asset_after_start", "backend_after_start"):
            execution = warnings[0]["details"]["execution"]
            backend = "approved_audio" if mode == "asset_after_start" else "visual_text"
            hmi = warnings[0]["details"]["hmi_execution"]
            record(evidence, "post_start_backend_failure_truthfully_logged",
                   execution["execution_outcome"] == "incomplete"
                   and execution["failure_reason"] == "backend_incomplete"
                   and execution["backend_status"].get(backend) is False
                   and hmi["backend_status"].get(backend) is False
                   and (hmi["audio_failure_category"] == "asset_verification_failed"
                        if mode == "asset_after_start" else hmi["message_text_rendered"] is False)
                   and execution["sealed_plan_digest"] == expected_digest
                   and execution["hmi_input_digest"] == expected_digest
                   and execution["hmi_returned_plan_digest"] == expected_digest,
                   {"execution": execution, "hmi": hmi})
        if mode in ("research", "research_audio", "asset_after_start", "research_edge") or is_update:
            record(evidence, "disclosure_preserved_and_nonoverwritten",
                   payload["events"][0]["event_type"] == "research_disclosure"
                   and log_path == reserved_path,
                   {"path": str(log_path), "first_event": payload["events"][0]["event_type"]})
        record(evidence, "reset_retains_prepared_artifact", manager.preparation_status()["status"]
               == "PREPARED" and manager.prepared_warning().plan_digest == plan_digest,
               manager.preparation_status())
        if mode == "research_edge":
            library_file = library_folder / "library.json"
            original_library = library_file.read_bytes()
            changed_library = copy.deepcopy(library)
            changed_library["messages"][0]["text"] += " changed"
            library_file.write_text(json.dumps(changed_library), encoding="utf-8")
            record(evidence, "same_version_library_edit_stales_plan",
                   manager.preparation_status()["status"] == "STALE"
                   and _start_blocked(manager), manager.preparation_status())
            library_file.write_bytes(original_library)
            for _ in range(3):
                await app.next_update_async()
            manager.load_research_selection_binding(binding)
            old_calls = connector.calls
            original_sink = manager.logger.record_pretrial_research_disclosure
            manager.logger.record_pretrial_research_disclosure = lambda *_args: False
            try:
                status = manager.prepare_warning()
            finally:
                manager.logger.record_pretrial_research_disclosure = original_sink
            record(evidence, "disclosure_commit_failure_blocks_submit",
                   status["status"] == "FAILED" and connector.calls == old_calls
                   and manager.prepared_warning() is None,
                   {"status": status, "transport_calls": connector.calls})
            all_research_files = sorted(log_path.parent.glob("*_events.json"))
            provisional_files = [path for path in all_research_files if path != log_path]
            provisional_payload = (json.loads(provisional_files[0].read_text(encoding="utf-8"))
                                   if len(provisional_files) == 1 else None)
            record(evidence, "failed_second_disclosure_leaves_distinct_provisional_file",
                   len(all_research_files) == 2 and provisional_payload is not None
                   and provisional_payload.get("provisional") is True
                   and provisional_payload.get("started_utc") is None
                   and provisional_payload.get("events") == []
                   and "final_state" not in provisional_payload
                   and all(provisional_payload.get(key) == payload.get(key)
                           for key in ("participant_id", "session_id", "trial_number",
                                       "condition_id", "scenario_name")),
                   {"finalized": str(log_path),
                    "provisional": str(provisional_files[0]) if provisional_files else None})
        evidence["status"] = "PASS"
        exit_code = 0
    except Exception as exc:
        evidence["status"] = "FAIL"
        evidence["exception"] = {"type": type(exc).__name__, "message": str(exc),
                                 "traceback": traceback.format_exc()}
        carb.log_error(f"LLM_PDA_TASK0023 PROBE_FAILURE run_id={run_id}: {traceback.format_exc()}")
    finally:
        if connector is not None:
            connector.close()  # Explicitly release both blocked QA transports.
            evidence["connector_cleanup_release_set"] = (connector.release.is_set()
                                                         and connector.update_release.is_set())
        if manager is not None and "original_update_drain" in locals():
            manager._drain_warning_update = original_update_drain
        if "audio_path" in locals() and "original_asset_after_start" in locals():
            audio_path.write_bytes(original_asset_after_start)
        if manager is not None and "original_visual_present" in locals():
            manager.hmi.visual.present = original_visual_present
        if manager is not None:
            manager.shutdown()
        if mode == "ui" and "editor" in locals():
            editor.shutdown()
            ui_window.visible = False
        if (mode in ("research", "research_audio", "asset_after_start", "research_edge", "asset_edge") or is_update) and "original_stimuli_root" in locals():
            ws.PACKAGE_STIMULI_ROOT = original_stimuli_root
        if logger_module is not None and prior_data_root is not None:
            logger_module.EXPERIMENT_DIR = prior_data_root
        if context.get_stage() is not None:
            try:
                await context.close_stage_async()
            except Exception:
                pass
        evidence["connector_request_count"] = connector.calls if connector is not None else 0
        evidence["connector_update_request_count"] = connector.update_calls if connector is not None else 0
        evidence["connector_request_modes"] = ([item.get("metadata", {}).get("mode")
                                                 for item in connector.requests]
                                                if connector is not None else [])
        evidence["finished_utc"] = datetime.now(timezone.utc).isoformat()
        evidence_path.parent.mkdir(parents=True, exist_ok=True)
        evidence_path.write_text(json.dumps(evidence, indent=2, sort_keys=True, default=str) + "\n",
                                 encoding="utf-8")
        carb.log_info(f"LLM_PDA_TASK0023 RUN_END run_id={run_id} status={evidence['status']}")
        app.post_uncancellable_quit(exit_code)


def _start_blocked(manager):
    try:
        manager.run()
    except (RuntimeError, ValueError) as exc:
        return (str(exc) in {
            "Warning must be prepared and current before START.",
            "Research selection binding is stale; rebind before START.",
            "Pretrial participant log identity changed before START.",
            "Prepared scenario context is missing or stale.",
            "Approved waveform digest mismatch",
        } and not manager.logger.active)
    return False


asyncio.ensure_future(run())
