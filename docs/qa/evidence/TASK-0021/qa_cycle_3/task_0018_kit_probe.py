from __future__ import annotations

import asyncio
import json
import os
import threading
import time
import traceback
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import carb
import omni.kit.app
import omni.timeline
import omni.ui as ui
import omni.usd


SCHEMA = "llm_pda_task_0018_kit_probe_v1"
EXTENSION_ID = "llm_pda.simulator-0.8.0"


def utc_now():
    from datetime import datetime, timezone
    return datetime.now(timezone.utc).isoformat()


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def record(evidence, name, passed, expected, observed):
    evidence["checks"].append({
        "name": name,
        "status": "PASS" if passed else "FAIL",
        "expected": expected,
        "observed": observed,
        "timestamp_utc": utc_now(),
    })
    if not passed:
        raise AssertionError(f"{name}: expected {expected!r}; observed {observed!r}")


async def updates(app, count=3):
    for _ in range(count):
        await app.next_update_async()


class CountingHandler(BaseHTTPRequestHandler):
    calls = 0

    def do_POST(self):
        type(self).calls += 1
        self.send_response(500)
        self.end_headers()

    def log_message(self, *_args):
        return


class Secret:
    def resolve(self, _reference):
        return "QA-CANARY-CREDENTIAL"


class EchoConnector:
    def __init__(self, contracts):
        self.contracts = contracts
        self.calls = 0
        self.closed = 0
        self.last_request = None

    def request(self, request_bytes, **_kwargs):
        self.calls += 1
        self.last_request = json.loads(request_bytes.decode("utf-8"))
        metadata = self.last_request["metadata"]
        response = {
            "schema": self.contracts.RESPONSE_SCHEMA,
            "request_id": metadata["request_id"],
            "correlation_id": metadata["correlation_id"],
            "epoch": metadata["epoch"],
            "trial_token": metadata["trial_token"],
            "provider_id": metadata["provider_id"],
            "connector_id": metadata["connector_id"],
            "model": metadata["model"],
            "config_digest": metadata["config_digest"],
            "condition_digest": metadata["condition_digest"],
            "selection_digest": metadata["selection_digest"],
            "proposal": {"message": {"text": "VALIDATED"}},
        }
        return self.contracts.ConnectorResult(
            True, json.dumps(response).encode("utf-8"), status_code=200
        )

    def close(self):
        self.closed += 1


async def wait_completion(app, provider, condition):
    for _ in range(240):
        completion = provider.poll(
            current_condition=condition,
            current_epoch=provider.epoch,
            current_trial_token=provider.trial_token,
            simulation_time_s=2.1,
        )
        if completion is not None or provider._pending is None:
            return completion
        await app.next_update_async()
        await asyncio.sleep(0.001)
    raise AssertionError("provider completion did not drain")


async def run():
    settings = carb.settings.get_settings()
    app = omni.kit.app.get_app()
    run_id = settings.get_as_string("/llmPdaQa/runId") or "missing"
    evidence_path = Path(settings.get_as_string("/llmPdaQa/evidencePath"))
    scene_path = Path(settings.get_as_string("/llmPdaQa/scenePath"))
    root = Path(settings.get_as_string("/llmPdaQa/repoRoot"))
    evidence = {
        "schema": SCHEMA,
        "run_id": run_id,
        "started_utc": utc_now(),
        "finished_utc": None,
        "status": "RUNNING",
        "checks": [],
        "exception": None,
    }
    context = omni.usd.get_context()
    window = None
    editor = None
    server = None
    server_thread = None
    provider = None
    original_secret = os.environ.get("LLM_PDA_EXTERNAL_API_KEY")
    exit_code = 1
    carb.log_info(f"LLM_PDA_TASK0018 RUN_START run_id={run_id}")
    try:
        opened = await context.open_stage_async(str(scene_path))
        record(evidence, "scene_open", bool(opened[0] if isinstance(opened, tuple) else opened), True, str(opened))
        await updates(app, 8)
        stage = context.get_stage()
        record(evidence, "stage_available", stage is not None, True, str(stage))
        ext = app.get_extension_manager()
        record(evidence, "repository_extension_enabled", ext.is_extension_enabled(EXTENSION_ID), True, ext.get_enabled_extension_id("llm_pda.simulator"))
        workspace_window = ui.Workspace.get_window("LLM-PDA Driving Simulator")
        record(evidence, "single_researcher_window_present", workspace_window is not None and workspace_window.visible, True, str(workspace_window))

        from llm_pda_simulator.scenario_editor import ScenarioEditor
        from llm_pda_simulator.researcher_external_llm import ResearcherExternalLLMBinding
        from llm_pda_simulator.external_llm_contracts import DataSourceDescriptor, ObservationContext
        from llm_pda_simulator.external_llm_sources import default_registry
        from llm_pda_simulator.experiment_configuration import (
            build_configuration, load_configuration, save_configuration_as,
        )
        from llm_pda_simulator.researcher_control import resolve_saved_condition
        from llm_pda_simulator.paths import CONDITION_DIR
        from llm_pda_simulator import condition_model
        from llm_pda_simulator import external_llm_connector as connector_module
        from llm_pda_simulator import external_llm_contracts as contracts
        from llm_pda_simulator import external_llm_provider as provider_module
        from llm_pda_simulator import warning_decision

        registry = default_registry()
        future = DataSourceDescriptor(
            "lab.future_sensor.v1", "llm_pda_observation_future_sensor_v1",
            ("novel_metric", "quality_score"),
        )
        descriptors = tuple(registry.descriptors()) + (future,)
        binding = ResearcherExternalLLMBinding(descriptors)
        window = ui.Window("TASK-0018 QA Panel", width=760, height=900, visible=False)
        with window.frame:
            with ui.ScrollingFrame():
                editor = ScenarioEditor()
                editor._external_binding = binding
                editor.build_ui()
        await updates(app, 3)
        expected_keys = sorted(
            f"{descriptor.source_id}.{field}"
            for descriptor in descriptors for field in descriptor.fields
        )
        actual_keys = sorted(editor.external_field_models)
        record(evidence, "registry_driven_current_and_future_checkboxes", actual_keys == expected_keys, expected_keys, actual_keys)
        record(evidence, "future_source_fallback_label", next(group for group in binding.groups() if group["source_id"] == future.source_id)["label"] == "Lab Future Sensor", "Lab Future Sensor", next(group for group in binding.groups() if group["source_id"] == future.source_id)["label"])
        record(evidence, "operational_read_influence_defaults_separate", (not editor.external_enabled_model.get_value_as_bool() and not editor.external_message_role_model.get_value_as_bool() and not editor.external_delivery_role_model.get_value_as_bool() and not any(model.get_value_as_bool() for model in editor.external_field_models.values())), "all false with independent models", {"enabled": editor.external_enabled_model.get_value_as_bool(), "message": editor.external_message_role_model.get_value_as_bool(), "delivery": editor.external_delivery_role_model.get_value_as_bool()})

        picker = editor._ensure_configuration_picker()
        record(evidence, "native_file_picker_available", picker is not None, True, type(picker).__name__)
        editor._on_configuration_picker_cancel()

        out_dir = evidence_path.parent
        v2_path = out_dir / "qa_v2_configuration.json"
        v1_path = out_dir / "qa_v1_configuration.json"
        for path in (v1_path, v2_path):
            if path.exists():
                path.unlink()
        editor.condition_visual_model.set_value(True)
        editor.external_enabled_model.set_value(True)
        editor.external_endpoint_model.set_value("http://127.0.0.1:1/decision")
        editor.external_model_model.set_value("qa-deployment")
        editor.external_timeout_model.set_value(0.25)
        editor.external_interval_model.set_value(0.5)
        selected = ("sim.ego.v1.speed_mps", "sim.automation.v1.active")
        for key in selected:
            editor.external_field_models[key].set_value(True)
        editor.external_message_role_model.set_value(True)
        editor.external_delivery_role_model.set_value(False)
        editor._save_configuration_as_path(v2_path)
        v2_text = v2_path.read_text(encoding="utf-8")
        forbidden = ("credential_ref", "Authorization", "api_key", "participant_id", "session_id", "provider_id", "connector_id")
        record(evidence, "v2_saved_without_secrets_or_session_identity", all(value not in v2_text for value in forbidden), list(forbidden), [value for value in forbidden if value in v2_text])
        editor.external_enabled_model.set_value(False)
        editor.external_endpoint_model.set_value("")
        editor.external_model_model.set_value("")
        for model in editor.external_field_models.values():
            model.set_value(False)
        editor.external_message_role_model.set_value(False)
        editor.external_delivery_role_model.set_value(True)
        editor._load_configuration_draft(v2_path)
        restored_v2 = {
            "enabled": editor.external_enabled_model.get_value_as_bool(),
            "endpoint": editor.external_endpoint_model.get_value_as_string(),
            "model": editor.external_model_model.get_value_as_string(),
            "selected": list(editor._selected_external_fields()),
            "message": editor.external_message_role_model.get_value_as_bool(),
            "delivery": editor.external_delivery_role_model.get_value_as_bool(),
        }
        record(evidence, "v2_load_restores_exact_operational_read_influence", restored_v2 == {"enabled": True, "endpoint": "http://127.0.0.1:1/decision", "model": "qa-deployment", "selected": sorted(selected), "message": True, "delivery": False}, "exact v2 state", restored_v2)

        base_condition = resolve_saved_condition(True, False, False, condition_dir=CONDITION_DIR)
        v1_payload = build_configuration(editor._read_scenario_draft(), base_condition, condition_dir=CONDITION_DIR)
        save_configuration_as(v1_path, v1_payload, condition_dir=CONDITION_DIR)
        editor._load_configuration_draft(v1_path)
        restored_v1 = {
            "enabled": editor.external_enabled_model.get_value_as_bool(),
            "selected": list(editor._selected_external_fields()),
            "message": editor.external_message_role_model.get_value_as_bool(),
            "delivery": editor.external_delivery_role_model.get_value_as_bool(),
        }
        record(evidence, "v1_load_clears_external_controls_without_defaults", restored_v1 == {"enabled": False, "selected": [], "message": False, "delivery": False}, "disabled/empty/false/false", restored_v1)
        record(evidence, "v1_v2_files_reload_valid", load_configuration(v1_path, condition_dir=CONDITION_DIR)["schema"].endswith("v1") and load_configuration(v2_path, condition_dir=CONDITION_DIR)["schema"].endswith("v2"), "v1 and v2", [load_configuration(v1_path, condition_dir=CONDITION_DIR)["schema"], load_configuration(v2_path, condition_dir=CONDITION_DIR)["schema"]])

        CountingHandler.calls = 0
        server = ThreadingHTTPServer(("127.0.0.1", 0), CountingHandler)
        server_thread = threading.Thread(target=server.serve_forever, name="TASK0018 QA HTTP", daemon=True)
        server_thread.start()
        endpoint = f"http://127.0.0.1:{server.server_port}/decision"
        editor.external_enabled_model.set_value(True)
        editor.external_endpoint_model.set_value(endpoint)
        editor.external_model_model.set_value("qa-readiness")
        os.environ.pop("LLM_PDA_EXTERNAL_API_KEY", None)
        editor._on_test_external_connection()
        missing_text = editor.external_readiness_label.text
        record(evidence, "missing_secret_readiness_no_network", "Error" in missing_text and CountingHandler.calls == 0, "sanitized Error and zero requests", {"label": missing_text, "network_calls": CountingHandler.calls})
        os.environ["LLM_PDA_EXTERNAL_API_KEY"] = "QA-READINESS-CANARY"
        editor._on_test_external_connection()
        ready_text = editor.external_readiness_label.text
        record(evidence, "present_secret_readiness_no_network", "Ready" in ready_text and "first authorized TOR" in ready_text and CountingHandler.calls == 0, "truthful Ready and zero requests", {"label": ready_text, "network_calls": CountingHandler.calls})
        editor.manager.disable_external_llm()

        transport = EchoConnector(contracts)
        ids = iter(f"qa-id-{index}" for index in range(1, 30))
        raw_config = {
            "schema": connector_module.CONFIG_SCHEMA,
            "provider_id": "external.test", "connector_id": "fixture-v1",
            "endpoint": "https://gateway.invalid/decision", "model": "qa-model",
            "timeout_s": 0.2, "minimum_interval_s": 0.001,
            "max_request_bytes": 16384, "max_response_bytes": 16384,
            "credential_ref": "env:QA_CANARY",
        }
        provider = provider_module.ExternalLLMProvider(
            raw_config, connector=transport, secret_provider=Secret(),
            registry=default_registry(), monotonic=time.monotonic,
            id_factory=lambda: next(ids), diagnostic_dir=out_dir,
            shutdown_margin_s=0.2,
        )
        active = condition_model.deep_copy_default_condition()
        active["condition_id"] = "external-condition"
        active["decision"].update({"provider_id": "external.test", "personalize_delivery": False, "personalize_message": True})
        active["extensions"]["llm_pda.external_context_v1"] = {"schema": contracts.SELECTION_SCHEMA, "sources": [{"source_id": "sim.ego.v1", "fields": ["lane", "speed_mps"]}]}
        active = condition_model.normalize_condition(active)
        base_plan = {
            "schema": warning_decision.WARNING_PLAN_SCHEMA, "condition_id": "external-condition",
            "created_utc": "qa", "simulation_time_s": 2.0, "source": "tor",
            "enabled": True, "message": {"enabled": True, "text": "FIXED"},
            "modalities": json.loads(json.dumps(condition_model.DEFAULT_CONDITION["warning"]["modalities"])),
            "provenance": {"decision_provider": "fixed", "delivery_source": "fixed", "message_source": "fixed", "personalize_delivery": False, "personalize_message": True},
        }
        for cycle, reason in enumerate(("reset", "abort", "complete"), start=1):
            if provider._last_submit_at is not None:
                remaining = provider.config.minimum_interval_s - (
                    time.monotonic() - provider._last_submit_at)
                if remaining > 0:
                    await asyncio.sleep(remaining + 0.01)
            provider.activate_trial()
            observation = ObservationContext.create(
                simulation_time_s=2.0, live_state_sequence=cycle,
                epoch=provider.epoch, trial_token=provider.trial_token,
                perception={"ego": {"lane": "center", "position_m": {"x": 0.0, "z": 1.0}, "heading_deg": 0.0, "speed_mps": 12.0, "longitudinal_speed_mps": 12.0, "lateral_speed_mps": 0.0, "motion_valid": True}},
                automation={}, trial={}, runtime={},
            )
            started = provider.begin(base_plan=base_plan, live_state=observation, condition=active, scopes={"delivery": False, "message": True})
            pending = provider.monitor_snapshot()
            completion = await wait_completion(app, provider, active)
            accepted = provider.monitor_snapshot()
            safe_text = json.dumps(accepted, sort_keys=True)
            provider.invalidate(reason, 3.0 + cycle)
            cleared = provider.monitor_snapshot()
            passed = (
                started and pending["last_result"]["status"] == "pending"
                and completion is not None and accepted["last_result"]["status"] == "accepted"
                and accepted["last_request"]["observations"]["sim.ego.v1"]["values"] == {"lane": "center", "speed_mps": 12.0}
                and all(token not in safe_text for token in ("credential_ref", "provider_id", "connector_id", "config_digest", "trial_token", "QA-CANARY"))
                and cleared["last_request"] is None and cleared["last_result"] is None
            )
            record(evidence, f"monitor_{reason}_cycle_{cycle}_redacted_and_cleared", passed, "pending -> accepted -> cleared with selected-only redacted view", {"pending": pending, "accepted": accepted, "cleared": cleared})
            # Respect the configured minimum-request interval so this probe
            # isolates lifecycle clearing from separately covered throttling.
            await asyncio.sleep(0.01)
        provider.shutdown(9.0)
        record(evidence, "disable_reenable_cleanup_no_worker_or_stale_view", not provider.worker_alive and provider.monitor_snapshot()["last_request"] is None and not [thread.name for thread in threading.enumerate() if thread.name == "LLM-PDA External Transport"], "no worker and no stale view", {"worker_alive": provider.worker_alive, "transport_closed": transport.closed, "remaining_workers": [thread.name for thread in threading.enumerate() if thread.name == "LLM-PDA External Transport"]})
        provider = None

        evidence["status"] = "PASS"
        exit_code = 0
    except Exception as exc:
        evidence["status"] = "FAIL"
        evidence["exception"] = {"type": type(exc).__name__, "message": str(exc), "traceback": traceback.format_exc()}
        carb.log_error(f"LLM_PDA_TASK0018 PROBE_FAILURE run_id={run_id}: {traceback.format_exc()}")
    finally:
        if provider is not None:
            try:
                provider.shutdown(99.0)
            except Exception:
                pass
        if editor is not None:
            try:
                editor.shutdown()
            except Exception:
                pass
        if window is not None:
            try:
                window.visible = False
            except Exception:
                pass
        if server is not None:
            server.shutdown()
            server.server_close()
        if server_thread is not None:
            server_thread.join(2.0)
        if original_secret is None:
            os.environ.pop("LLM_PDA_EXTERNAL_API_KEY", None)
        else:
            os.environ["LLM_PDA_EXTERNAL_API_KEY"] = original_secret
        try:
            omni.timeline.get_timeline_interface().stop()
            await updates(app, 3)
        except Exception:
            pass
        try:
            if context.get_stage() is not None:
                await context.close_stage_async()
        except Exception:
            pass
        evidence["finished_utc"] = utc_now()
        write_json(evidence_path, evidence)
        carb.log_info(f"LLM_PDA_TASK0018 RUN_END run_id={run_id} status={evidence['status']}")
        app.post_uncancellable_quit(exit_code)


asyncio.ensure_future(run())
