"""Independent real-Kit runtime acceptance probe for TASK-0017 QA cycle 10."""
from __future__ import annotations

import asyncio
import copy
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import threading
import time
import traceback
import zipfile

import carb
import carb.settings
import omni.kit.app
import omni.timeline
import omni.ui as ui
import omni.usd
from pxr import Usd, UsdGeom


EXTENSION_ID = "llm_pda.simulator-0.8.0"
CANARY = "TASK0017-CANARY-SECRET"
SCHEMA = "llm_pda_task_0017_kit_probe_cycle_10_v1"


class ProbeFailure(RuntimeError):
    pass


def utc_now():
    return datetime.now(timezone.utc).isoformat()


def write_json(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(path.suffix + ".tmp")
    temp.write_text(json.dumps(value, indent=2, sort_keys=True, default=str), encoding="utf-8")
    temp.replace(path)


def record(evidence, name, passed, expected, observed):
    evidence["checks"].append({
        "name": name,
        "status": "PASS" if passed else "FAIL",
        "expected": expected,
        "observed": observed,
        "timestamp_utc": utc_now(),
    })
    if not passed:
        raise ProbeFailure(f"{name} failed: observed={observed!r}")


async def updates(app, count=3):
    for _ in range(count):
        await app.next_update_async()


async def wait_for(app, predicate, *, updates_limit=240, sleep_s=0.0):
    for _ in range(updates_limit):
        if predicate():
            return True
        if sleep_s:
            await asyncio.sleep(sleep_s)
        await app.next_update_async()
    return bool(predicate())


def async_ok(value):
    return bool(value[0]) if isinstance(value, tuple) else bool(value)


def z_m(stage, prim_path, meters_per_unit):
    prim = stage.GetPrimAtPath(prim_path)
    matrix = UsdGeom.Xformable(prim).ComputeLocalToWorldTransform(Usd.TimeCode.Default())
    return float(matrix.ExtractTranslation()[2]) * float(meters_per_unit)


class CanarySecretProvider:
    def resolve(self, _reference):
        return CANARY


class FixtureConnector:
    """Deterministic injected transport; no network socket is ever opened."""

    def __init__(self, contracts):
        self.contracts = contracts
        self.calls = 0
        self.closed = 0
        self.requests = []
        self.mode = "valid_message"
        self.started = threading.Event()
        self.release = threading.Event()
        self.release.set()
        self.worker_thread_ids = []

    def arm(self, mode, *, delayed=False):
        self.mode = str(mode)
        self.started = threading.Event()
        self.release = threading.Event()
        if not delayed:
            self.release.set()

    def request(self, request_bytes, *, credential, timeout_s, max_response_bytes):
        self.calls += 1
        self.worker_thread_ids.append(threading.get_ident())
        request = json.loads(bytes(request_bytes).decode("utf-8"))
        self.requests.append(request)
        self.started.set()
        self.release.wait(max(1.0, float(timeout_s) * 5.0))
        if self.mode == "transport_error":
            return self.contracts.ConnectorResult(False, error_category="transport_error")
        if self.mode == "oversize":
            return self.contracts.ConnectorResult(False, error_category="response_too_large")
        if self.mode == "malformed":
            return self.contracts.ConnectorResult(True, b"{", status_code=200)
        metadata = request["metadata"]
        if self.mode == "valid_delivery":
            proposal = {"modalities": {"tactile": {"enabled": True, "intensity": 0.25}}}
        else:
            proposal = {
                "message": {"enabled": True, "text": "EXTERNAL VALIDATED"},
                "provider_metadata": {"response_id": "qa-response", "finish_reason": "fixture"},
            }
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
            "proposal": proposal,
        }
        if self.mode == "wrong_correlation":
            response["correlation_id"] = "wrong-correlation"
        elif self.mode == "wrong_id":
            response["request_id"] = "wrong-request-id"
        elif self.mode == "unauthorized":
            response["proposal"]["modalities"] = {"tactile": {"enabled": True}}
        elif self.mode == "world_command":
            response["proposal"]["world_command"] = {"brake": 1.0}
        elif self.mode == "secret_echo":
            response["proposal"]["message"]["text"] = credential
        payload = json.dumps(response, sort_keys=True, allow_nan=False).encode("utf-8")
        return self.contracts.ConnectorResult(True, payload, status_code=200)

    def close(self):
        self.closed += 1
        self.release.set()


class LoopbackGateway:
    """Deterministic localhost HTTP gateway for the real JsonHttpConnector."""

    def __init__(self, contracts):
        self.contracts = contracts
        self.requests = []
        self.headers = []
        self.started = threading.Event()
        self.release = threading.Event()
        owner = self

        class Handler(BaseHTTPRequestHandler):
            def do_POST(self):
                length = int(self.headers.get("Content-Length", "0"))
                payload = self.rfile.read(length)
                request = json.loads(payload.decode("utf-8"))
                owner.requests.append(request)
                owner.headers.append(dict(self.headers.items()))
                owner.started.set()
                owner.release.wait(2.5)
                metadata = request["metadata"]
                response = {
                    "schema": contracts.RESPONSE_SCHEMA,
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
                    "proposal": {
                        "message": {"enabled": True, "text": "EXTERNAL VALIDATED"},
                        "provider_metadata": {
                            "response_id": "qa-http-loopback",
                            "finish_reason": "fixture",
                        },
                    },
                }
                body = json.dumps(response, sort_keys=True, allow_nan=False).encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(body)))
                self.send_header("Connection", "close")
                self.end_headers()
                self.wfile.write(body)

            def log_message(self, _format, *_args):
                return

        self.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.server.daemon_threads = True
        self.thread = threading.Thread(
            target=self.server.serve_forever,
            name="TASK0017 QA HTTP Loopback",
            daemon=True,
        )

    @property
    def endpoint(self):
        return f"http://127.0.0.1:{self.server.server_port}/decision"

    def start(self):
        self.thread.start()

    def close(self):
        self.release.set()
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=2.0)


def provider_config(connector_module):
    return {
        "schema": connector_module.CONFIG_SCHEMA,
        "provider_id": "external.qa",
        "connector_id": "fixture-v1",
        "endpoint": "http://127.0.0.1/qa-only",
        "model": "deterministic-fixture",
        "timeout_s": 0.15,
        "minimum_interval_s": 0.001,
        "max_request_bytes": 65536,
        "max_response_bytes": 65536,
        "credential_ref": "env:TASK0017_QA_CANARY",
    }


def success_provider_config(connector_module):
    """QA-only valid-response budget; rejection fixtures keep the 0.15 s default."""
    value = provider_config(connector_module)
    value["timeout_s"] = 3.0
    return value


def external_condition(base, contracts, *, delivery=False, message=True, suffix="message"):
    value = copy.deepcopy(base)
    value["condition_id"] = f"external_qa_{suffix}"
    value["label"] = f"External QA {suffix}"
    value["description"] = "Deterministic QA-only external pipeline fixture."
    value["decision"] = {
        "provider_id": "external.qa",
        "personalize_delivery": bool(delivery),
        "personalize_message": bool(message),
    }
    value["extensions"]["llm_pda.external_context_v1"] = {
        "schema": contracts.SELECTION_SCHEMA,
        "sources": [
            {"source_id": "sim.ego.v1", "fields": ["lane", "speed_mps", "motion_valid"]},
            {"source_id": "sim.front_vehicle.v1", "fields": ["available", "gap_m", "closing_speed_mps", "ttc_s"]},
            {"source_id": "sim.automation.v1", "fields": ["active", "authority_source", "authority_epoch", "runtime_mode"]},
            {"source_id": "sim.takeover.v1", "fields": ["trial_state", "last_event", "events_fired"]},
        ],
    }
    return value


def no_event_scenario(scenario):
    value = copy.deepcopy(scenario)
    value["scenario_name"] = "task0017_qa_no_events"
    value["events"] = []
    return value


async def run_tier3(app, stage, root, evidence, modules):
    from llm_pda_simulator.scenario_editor import ScenarioEditor
    from llm_pda_simulator.researcher_external_llm import ResearcherExternalLLMBinding
    from llm_pda_simulator.external_llm_sources import default_registry
    from llm_pda_simulator.personalization_context import (
        PERSONALIZATION_SCHEMA, load_personalization_context,
        project_scenario_preparation,
    )
    ScenarioManager = modules["ScenarioManager"]
    contracts = modules["contracts"]
    connector_module = modules["connector"]
    scenario = json.loads((root / "scenarios" / "m8_condition_demo.json").read_text(encoding="utf-8"))
    fixed = json.loads((root / "conditions" / "fixed_visual_only.json").read_text(encoding="utf-8"))
    disabled = json.loads((root / "conditions" / "no_warning_control.json").read_text(encoding="utf-8"))
    # Separate the state/event invariant from physical TTC. The controlled
    # scenario exercises the actual scheduler -> ScenarioManager TOR ->
    # completion path with analytically ordered, schema-valid time triggers.
    baseline = copy.deepcopy(scenario)
    baseline["scenario_name"] = "task0017_qa_controlled_sequence"
    baseline["events"][0]["trigger"] = {"type": "time", "value": 0.5}
    baseline["events"][1]["trigger"] = {"type": "time", "value": 1.5}
    baseline["events"][2]["trigger"] = {
        "type": "after_event", "event_id": "tor", "value": 1.0,
    }

    # Independently exercise fresh real-PhysX perception/TTC with a stationary
    # lead at a bounded positive gap. Once ego speed exceeds 1.6 m/s the
    # initial 8 m gap is analytically below the 5 s TTC threshold.
    ttc_scenario = no_event_scenario(scenario)
    ttc_scenario["scenario_name"] = "task0017_qa_reachable_ttc"
    ttc_scenario["traffic"]["CenterFrontVehicle"]["placement_mode"] = "Gap"
    ttc_scenario["traffic"]["CenterFrontVehicle"]["placement_value"] = 8.0
    ttc_scenario["traffic"]["CenterFrontVehicle"]["speed_mps"] = 0.0
    no_events = no_event_scenario(scenario)
    binding = ResearcherExternalLLMBinding(default_registry().descriptors())
    ui_window = ui.Window("TASK-0019 QA prep selection", width=760, height=900, visible=False)
    editor = None
    try:
        with ui_window.frame:
            with ui.ScrollingFrame():
                editor = ScenarioEditor()
                editor._external_binding = binding
                editor.build_ui()
        await updates(app, 3)
        selected_prep_fields = (
            "prep.personalization.v1.profile_category_id",
            "prep.scenario.v1.scenario_digest",
        )
        record(evidence, "prep_descriptor_fields_visible_in_researcher_ui",
               all(field in editor.external_field_models for field in selected_prep_fields),
               list(selected_prep_fields), sorted(k for k in editor.external_field_models if k.startswith("prep.")))
        # TASK-0020 combined-build check: exercise the accepted v1 editor
        # association path before switching this same editor to v2 prep fields.
        from llm_pda_simulator import experiment_configuration as configuration
        run_dir = Path(evidence["evidence_path"]).parent
        v1_source = run_dir / "integrated_v1_source.json"
        v1_fork = run_dir / "integrated_v1_fork.json"
        editor.participant_model.set_value("QA-IDENTITY-LOCAL")
        editor.session_model.set_value("QA-SESSION-LOCAL")
        editor.trial_number_model.set_value(771)
        editor._save_configuration_as_path(v1_source)
        source_bytes = v1_source.read_bytes()
        editor._load_configuration_draft(v1_source)
        editor.ego_speed_model.set_value(editor.ego_speed_model.get_value_as_float() + 0.75)
        editor._save_configuration_as_path(v1_fork)
        fork_before = v1_fork.read_bytes()
        editor.ego_speed_model.set_value(editor.ego_speed_model.get_value_as_float() + 0.5)
        editor._on_save_configuration()
        fork_after = v1_fork.read_bytes()
        from llm_pda_simulator.scenario_editor import CONDITION_DIR
        source_payload = configuration.load_configuration(v1_source, condition_dir=CONDITION_DIR)
        fork_payload = configuration.load_configuration(v1_fork, condition_dir=CONDITION_DIR)
        record(evidence, "integrated_v1_load_edit_save_as_then_associated_save",
               source_bytes == v1_source.read_bytes()
               and fork_before != fork_after
               and source_payload["schema"] == configuration.SCHEMA
               and fork_payload["schema"] == configuration.SCHEMA
               and editor._associated_configuration_path == v1_fork.resolve()
               and editor.participant_model.get_value_as_string() == "QA-IDENTITY-LOCAL"
               and editor.session_model.get_value_as_string() == "QA-SESSION-LOCAL"
               and editor.trial_number_model.get_value_as_int() == 771
               and b"QA-IDENTITY-LOCAL" not in fork_after
               and b"QA-SESSION-LOCAL" not in fork_after,
               "v1 source unchanged; v1 associated fork changes on Save; local run identity excluded",
               {"source_stable": source_bytes == v1_source.read_bytes(),
                "fork_changed": fork_before != fork_after,
                "schemas": (source_payload["schema"], fork_payload["schema"]),
                "associated": str(editor._associated_configuration_path)})
        editor.condition_visual_model.set_value(True)
        editor.external_enabled_model.set_value(True)
        editor.external_endpoint_model.set_value("http://127.0.0.1:1/decision")
        editor.external_model_model.set_value("qa-deployment")
        editor.external_message_role_model.set_value(True)
        for field in selected_prep_fields:
            editor.external_field_models[field].set_value(True)
        config_path = Path(evidence["evidence_path"]).parent / "prep_selection_roundtrip.json"
        editor._save_configuration_as_path(config_path)
        for field in selected_prep_fields:
            editor.external_field_models[field].set_value(False)
        editor._load_configuration_draft(config_path)
        restored = tuple(editor._selected_external_fields())
        record(evidence, "prep_selection_saved_configuration_roundtrip",
               restored == tuple(sorted(selected_prep_fields)),
               sorted(selected_prep_fields), list(restored))
    finally:
        if editor is not None:
            editor.shutdown()
        ui_window.visible = False
    pre_threads = [t.name for t in threading.enumerate() if t.name == "LLM-PDA External Transport"]
    record(evidence, "pipeline_absent_has_zero_workers", len(pre_threads) == 0, 0, pre_threads)

    # Human-reviewed continuation 2: replay the previously failed selected
    # current-frame comparison first, with an independent expected snapshot
    # captured after the explicit read-only perception update and immediately
    # before synchronous trigger_tor. No Kit update/await occurs between them.
    focused_manager = ScenarioManager(stage)
    focused_fixture = FixtureConnector(contracts)
    focused_manager.configure_external_llm(
        success_provider_config(connector_module), connector=focused_fixture,
        secret_provider=CanarySecretProvider(), diagnostic_dir=Path(evidence["evidence_path"]).parent,
    )
    try:
        focused_condition = external_condition(
            fixed, contracts, delivery=False, message=True, suffix="current_frame_first",
        )
        focused_condition["extensions"]["llm_pda.external_context_v1"]["sources"].extend([
            {"source_id": "prep.personalization.v1", "fields": ["digest", "profile_category_id"]},
            {"source_id": "prep.scenario.v1", "fields": ["digest", "scenario_digest", "planned_hazards"]},
        ])
        profile_input = {
            "schema": PERSONALIZATION_SCHEMA, "profile_category_id": "category_A",
            "preferred_modality": "auditory", "visual_availability": "limited",
            "personalization_rule_version": "rules.v1",
        }
        expected_profile = load_personalization_context(profile_input)
        focused_scenario = copy.deepcopy(no_events)
        ok, errors, _warnings, _resolved = focused_manager.prepare_trial(
            focused_scenario, focused_condition, personalization_context=profile_input,
        )
        record(evidence, "current_frame_first_prepare", ok and not errors, True, {"ok": ok, "errors": errors})
        expected_scenario = project_scenario_preparation(focused_manager.active_scenario)
        profile_input["profile_category_id"] = "category_B"
        focused_scenario["scenario_name"] = "category_B"
        focused_fixture.arm("valid_message", delayed=True)
        focused_manager.run({"participant_id": "QA001", "session_id": "TASK0017", "trial_number": 200})
        await updates(app, 40)
        focused_world_before = {
            "ego": z_m(stage, "/World/WizardVehicle1/Vehicle", focused_manager.meters_per_unit),
            "front": z_m(stage, "/World/DrivingDemo/CenterFrontVehicle", focused_manager.meters_per_unit),
        }
        focused_manager.perception.update(0.001, focused_manager.simulation_time)
        expected_perception = copy.deepcopy(focused_manager.perception.snapshot())
        expected_automation = {
            "active": bool(focused_manager.ego_authority.automation_active),
            "authority_source": "automation" if focused_manager.ego_authority.automation_active else "manual",
            "authority_epoch": focused_manager.ego_authority.epoch,
            "runtime_mode": focused_manager.runtime_mode.value,
        }
        focused_world_after = {
            "ego": z_m(stage, "/World/WizardVehicle1/Vehicle", focused_manager.meters_per_unit),
            "front": z_m(stage, "/World/DrivingDemo/CenterFrontVehicle", focused_manager.meters_per_unit),
        }
        record(
            evidence, "current_frame_expected_snapshot_ready",
            expected_perception is not None and expected_perception.get("primary_front_hazard") is not None,
            "populated independent perception snapshot", expected_perception,
        )
        record(
            evidence, "current_frame_perception_read_only",
            focused_world_before == focused_world_after, focused_world_before, focused_world_after,
        )
        focused_trigger_start = time.perf_counter()
        focused_manager.trigger_tor(
            focused_manager.simulation_time, release_automation=True, reason="qa_external_current_frame_first",
        )
        focused_trigger_elapsed = time.perf_counter() - focused_trigger_start
        focused_started = await wait_for(app, lambda: focused_fixture.started.is_set(), updates_limit=60)
        record(
            evidence, "current_frame_begin_nonblocking",
            focused_started and focused_trigger_elapsed < 0.2,
            "worker starts and TOR returns under 0.2s",
            {"started": focused_started, "elapsed_s": focused_trigger_elapsed},
        )
        focused_request = focused_fixture.requests[-1]
        prep_profile = focused_request["observations"].get("prep.personalization.v1", {})
        prep_scenario = focused_request["observations"].get("prep.scenario.v1", {})
        prep_expected = {
            "profile_category_id": "category_A", "digest": expected_profile.digest,
        }
        scenario_expected = {
            "digest": expected_scenario.digest,
            "scenario_digest": expected_scenario.values()["scenario_digest"],
            "planned_hazards": [],
        }
        record(evidence, "selected_frozen_preparation_exact_fields_and_origin",
               prep_profile.get("values") == prep_expected
               and prep_scenario.get("values") == scenario_expected
               and all(sample.get("simulation_time_s") == 0.0
                       and sample.get("source_sequence") == 0
                       for sample in (prep_profile, prep_scenario)),
               {"profile": prep_expected, "scenario": scenario_expected, "origin": "0.0/0"},
               {"profile": prep_profile, "scenario": prep_scenario})
        request_text = json.dumps(focused_request, sort_keys=True)
        record(evidence, "preparation_request_excludes_identity_and_unselected_profile",
               all(token not in request_text for token in (
                   "QA001", "TASK0017", "category_B", "preferred_modality",
                   "visual_availability", "personalization_rule_version")),
               "identity and unselected profile values absent", {"request_bytes": len(request_text)})
        focused_ego = focused_request["observations"]["sim.ego.v1"]["values"]
        focused_front = focused_request["observations"]["sim.front_vehicle.v1"]["values"]
        focused_auto = focused_request["observations"]["sim.automation.v1"]["values"]
        focused_tor = focused_request["observations"]["sim.takeover.v1"]["values"]
        expected_ego = expected_perception["ego"]
        expected_front = expected_perception["primary_front_hazard"]

        def optional_close(actual, expected):
            if expected is None:
                return actual is None
            return actual is not None and abs(float(actual) - float(expected)) < 1e-6

        focused_match = (
            focused_ego["lane"] == expected_ego["lane"]
            and focused_ego["motion_valid"] is expected_ego["motion_valid"]
            and optional_close(focused_ego["speed_mps"], expected_ego["speed_mps"])
            and focused_front["available"] is True
            and optional_close(focused_front["gap_m"], expected_front["gap_m"])
            and optional_close(focused_front["closing_speed_mps"], expected_front["closing_speed_mps"])
            and optional_close(focused_front["ttc_s"], expected_front["ttc_s"])
            and focused_auto == expected_automation
            and focused_tor["events_fired"] == []
            and focused_tor["last_event"] == "qa_external_current_frame_first"
            and focused_tor["trial_state"] == "TOR"
        )
        focused_expected = {
            "ego": {
                "lane": expected_ego["lane"], "motion_valid": expected_ego["motion_valid"],
                "speed_mps": expected_ego["speed_mps"],
            },
            "front": {
                "available": True, "gap_m": expected_front["gap_m"],
                "closing_speed_mps": expected_front["closing_speed_mps"],
                "ttc_s": expected_front["ttc_s"],
            },
            "automation": expected_automation,
            "takeover": {
                "events_fired": [], "last_event": "qa_external_current_frame_first",
                "trial_state": "TOR",
            },
        }
        focused_observed = {
            "ego": focused_ego, "front": focused_front,
            "automation": focused_auto, "takeover": focused_tor,
        }
        # Preserve a visible nonblocking delay, but deliver comfortably inside
        # the explicit 3.0 s QA-only success timeout.
        await updates(app, 10)
        focused_fixture.release.set()
        focused_delivered = await wait_for(
            app, lambda: len(focused_manager.hmi.history) == 1,
            updates_limit=240, sleep_s=0.002,
        )
        focused_plan = (
            focused_manager.hmi.history[-1]["warning_plan"]
            if focused_manager.hmi.history else {}
        )
        record(
            evidence, "tor_releases_to_manual",
            not focused_manager.ego_authority.automation_active
            and str(focused_manager.trial_state.state) == "MANUAL_DRIVING",
            "manual authority after TOR",
            {
                "automation_active": focused_manager.ego_authority.automation_active,
                "state": str(focused_manager.trial_state.state),
            },
        )
        record(
            evidence, "message_only_exactly_one_plan_hmi",
            focused_delivered
            and len(focused_manager.hmi.history) == 1
            and focused_plan.get("message", {}).get("text") == "EXTERNAL VALIDATED"
            and focused_plan.get("provenance", {}).get("message_source") == "external.qa"
            and focused_plan.get("provenance", {}).get("delivery_source") == "fixed",
            "exactly one authorized message-only plan/HMI within 3.0 s success timeout",
            {"history_count": len(focused_manager.hmi.history), "plan": focused_plan},
        )
        record(
            evidence, "current_tor_frame_values", focused_match,
            focused_expected, focused_observed,
        )
        focused_manager.abort_trial()
        local_log = json.loads(Path(focused_manager.logger.last_saved_events).read_text(encoding="utf-8"))
        local_context = local_log.get("personalization_context")
        local_scenario = local_log.get("scenario_preparation")
        record(evidence, "trial_log_exact_separate_preparation_audit",
               local_context == expected_profile.audit()
               and local_scenario == expected_scenario.audit(),
               {"profile": expected_profile.audit(), "scenario": expected_scenario.audit()},
               {"profile": local_context, "scenario": local_scenario})
    finally:
        focused_fixture.release.set()
        focused_manager.shutdown()
    # Timeline stop is applied on Kit update; settle the isolated replay's
    # teardown before configuring the remaining acceptance manager.
    await updates(app, 3)

    manager = ScenarioManager(stage)
    fixture = FixtureConnector(contracts)
    manager.configure_external_llm(
        success_provider_config(connector_module), connector=fixture,
        secret_provider=CanarySecretProvider(), diagnostic_dir=Path(evidence["evidence_path"]).parent,
    )
    provider = manager.condition_manager.decision_manager.provider("external.qa")
    saved_files = []
    try:
        # Human-reviewed continuation: replay the exact failed TTC observation
        # first. An empty pre-first-frame snapshot means "not ready"; wait for
        # the first populated perception sample.
        ok, errors, _warnings, _resolved = manager.prepare_trial(ttc_scenario, fixed)
        record(evidence, "reachable_ttc_prepare", ok and not errors, True, {"ok": ok, "errors": errors})
        ttc_start_front = z_m(stage, "/World/DrivingDemo/CenterFrontVehicle", manager.meters_per_unit)
        ttc_start_ego = z_m(stage, "/World/WizardVehicle1/Vehicle", manager.meters_per_unit)
        manager.run({"participant_id": "QA001", "session_id": "TASK0017", "trial_number": 101})

        def ttc_reached():
            snapshot = manager.perception.snapshot()
            if snapshot is None:
                return False
            hazard = snapshot.get("primary_front_hazard") or {}
            ego = snapshot.get("ego") or {}
            return (
                ego.get("motion_valid") is True
                and hazard.get("gap_m") is not None
                and float(hazard["gap_m"]) > 0.0
                and hazard.get("closing_speed_mps") is not None
                and float(hazard["closing_speed_mps"]) > 0.0
                and hazard.get("ttc_s") is not None
                and 0.0 < float(hazard["ttc_s"]) <= 5.0
            )

        ttc_crossed = await wait_for(app, ttc_reached, updates_limit=360)
        ttc_snapshot = manager.perception.snapshot() or {}
        ttc_hazard = ttc_snapshot.get("primary_front_hazard") or {}
        ttc_end_front = z_m(stage, "/World/DrivingDemo/CenterFrontVehicle", manager.meters_per_unit)
        record(evidence, "real_kit_perception_ttc_crossing", ttc_crossed, "valid motion, positive gap/closing speed, 0 < TTC <= 5 s", {
            "ego": ttc_snapshot.get("ego"), "hazard": ttc_hazard,
            "front_start_z_m": ttc_start_front, "front_end_z_m": ttc_end_front,
            "simulation_time_s": manager.simulation_time,
        })
        record(evidence, "reachable_ttc_fixed_zero_network_hmi", fixture.calls == 0 and len(manager.hmi.history) == 0, "zero requests and zero HMI before TOR", {
            "network_calls": fixture.calls, "hmi_history": manager.hmi.history,
        })
        reset_ok = manager.reset_trial()
        await updates(app, 3)
        reset_world = {
            "ego_z_m": z_m(stage, "/World/WizardVehicle1/Vehicle", manager.meters_per_unit),
            "front_z_m": z_m(stage, "/World/DrivingDemo/CenterFrontVehicle", manager.meters_per_unit),
        }
        record(evidence, "baseline_reset_deterministic", reset_ok and str(manager.trial_state.state) == "READY" and abs(reset_world["ego_z_m"] - ttc_start_ego) <= 0.05 and abs(reset_world["front_z_m"] - ttc_start_front) <= 0.05 and len(manager.hmi.history) == 0 and not manager.event_scheduler.fired_ids and not manager.logger.active, "READY, initial ego/front transforms, empty HMI/events, finalized logger", {
            "reset_ok": reset_ok, "state": str(manager.trial_state.state),
            "expected_world": {"ego_z_m": ttc_start_ego, "front_z_m": ttc_start_front},
            "observed_world": reset_world, "hmi_history": manager.hmi.history,
            "fired_ids": sorted(manager.event_scheduler.fired_ids),
            "logger_active": manager.logger.active,
        })
        saved_files.extend([manager.logger.last_saved_csv, manager.logger.last_saved_events])

        ok, errors, _warnings, _resolved = manager.prepare_trial(baseline, fixed)
        record(evidence, "baseline_prepare", ok and not errors, True, {"ok": ok, "errors": errors})
        planned = manager._scenario_preparation_snapshot.values()["planned_hazards"]
        record(evidence, "pretrial_projection_of_enabled_hazard",
               len(planned) == 1
               and planned[0]["action_type"] == "traffic_speed_change"
               and planned[0]["trigger_type"] == "time"
               and planned[0]["trigger_value"] == 0.5
               and planned[0]["target_speed_mps"] == 3.0,
               "one approved hazard projected before START", planned)
        start_front = z_m(stage, "/World/DrivingDemo/CenterFrontVehicle", manager.meters_per_unit)
        manager.run({"participant_id": "QA001", "session_id": "TASK0017", "trial_number": 1})
        completed = await wait_for(
            app, lambda: (not manager.logger.active and str(manager.trial_state.state) == "COMPLETE"),
            updates_limit=300,
        )
        end_front = z_m(stage, "/World/DrivingDemo/CenterFrontVehicle", manager.meters_per_unit)
        states = [item["state"] for item in manager.trial_state.history]
        expected_states = ["READY", "AUTOMATED_DRIVING", "HAZARD", "TOR", "MANUAL_DRIVING", "COMPLETE"]
        record(evidence, "baseline_ttc_event_sequence", completed and states == expected_states and sorted(manager.event_scheduler.fired_ids) == ["lead_brake", "tor", "trial_end"], expected_states, {
            "state": str(manager.trial_state.state), "last_event": manager.trial_state.last_event,
            "states": states, "fired_ids": sorted(manager.event_scheduler.fired_ids),
            "event_history": manager.event_scheduler.history, "simulation_time_s": manager.simulation_time,
        })
        record(evidence, "baseline_traffic_kinematic_movement", end_front > start_front, "front traffic moves +Z", {"start_z_m": start_front, "end_z_m": end_front})
        record(evidence, "baseline_fixed_hmi_exactly_once", len(manager.hmi.history) == 1 and manager.hmi.history[0]["presented"], 1, manager.hmi.history)
        record(evidence, "fixed_condition_zero_network", fixture.calls == 0, 0, fixture.calls)
        record(evidence, "baseline_logger_finalized", manager.logger.last_saved_events is not None and Path(manager.logger.last_saved_events).is_file(), True, str(manager.logger.last_saved_events))
        saved_files.extend([manager.logger.last_saved_csv, manager.logger.last_saved_events])

        # TASK-0019 requires a new preparation to occur only while the Kit
        # timeline is idle. A completed trial finalizes logging but does not
        # itself imply the timeline has stopped.
        manager.timeline.stop()
        await updates(app, 3)
        no_warning_paths = []
        for repeat in range(2):
            manager.timeline.stop()
            await updates(app, 3)
            ok, errors, _warnings, _resolved = manager.prepare_trial(no_events, disabled)
            record(evidence, f"disabled_prepare_{repeat+1}", ok and not errors, True, {"ok": ok, "errors": errors})
            manager.run({"participant_id": "QA001", "session_id": "TASK0017", "trial_number": 2})
            await updates(app, 20)
            manager.trigger_tor(manager.simulation_time, release_automation=True, reason="qa_disabled_tor")
            await updates(app, 4)
            record(evidence, f"disabled_zero_network_{repeat+1}", fixture.calls == 0, 0, fixture.calls)
            record(evidence, f"disabled_zero_hmi_{repeat+1}", len(manager.hmi.history) == 1 and not manager.hmi.history[0]["presented"], "one explicit non-presented HMI record", manager.hmi.history)
            manager.abort_trial()
            no_warning_paths.append(str(manager.logger.last_saved_csv))
            saved_files.extend([manager.logger.last_saved_csv, manager.logger.last_saved_events])
        record(evidence, "logger_non_overwrite", len(set(no_warning_paths)) == 2, "two distinct paths", no_warning_paths)

        ext_message = external_condition(fixed, contracts, delivery=False, message=True, suffix="message")
        manager.timeline.stop()
        await updates(app, 3)
        ok, errors, _warnings, _resolved = manager.prepare_trial(no_events, ext_message)
        record(evidence, "external_message_prepare", ok and not errors, True, {"ok": ok, "errors": errors})
        fixture.arm("valid_message", delayed=True)
        manager.run({"participant_id": "QA001", "session_id": "TASK0017", "trial_number": 3})
        await updates(app, 40)
        world_before = {
            "ego": z_m(stage, "/World/WizardVehicle1/Vehicle", manager.meters_per_unit),
            "front": z_m(stage, "/World/DrivingDemo/CenterFrontVehicle", manager.meters_per_unit),
        }
        manager.perception.update(0.001, manager.simulation_time)
        expected_current_perception = copy.deepcopy(manager.perception.snapshot())
        world_after_perception = {
            "ego": z_m(stage, "/World/WizardVehicle1/Vehicle", manager.meters_per_unit),
            "front": z_m(stage, "/World/DrivingDemo/CenterFrontVehicle", manager.meters_per_unit),
        }
        record(evidence, "perception_read_only", world_before == world_after_perception, world_before, world_after_perception)
        hmi_before = len(manager.hmi.history)
        trigger_start = time.perf_counter()
        manager.trigger_tor(manager.simulation_time, release_automation=True, reason="qa_external_tor")
        trigger_elapsed = time.perf_counter() - trigger_start
        started = await wait_for(app, lambda: fixture.started.is_set(), updates_limit=60)
        record(evidence, "external_begin_nonblocking", started and trigger_elapsed < 0.2, "worker starts and TOR returns under 0.2s", {"started": started, "elapsed_s": trigger_elapsed})
        request = fixture.requests[-1]
        expected_sources = {"sim.ego.v1", "sim.front_vehicle.v1", "sim.automation.v1", "sim.takeover.v1"}
        expected_fields = {
            "sim.ego.v1": {"lane", "speed_mps", "motion_valid"},
            "sim.front_vehicle.v1": {"available", "gap_m", "closing_speed_mps", "ttc_s"},
            "sim.automation.v1": {"active", "authority_source", "authority_epoch", "runtime_mode"},
            "sim.takeover.v1": {"trial_state", "last_event", "events_fired"},
        }
        observed_fields = {sid: set(sample["values"]) for sid, sample in request["observations"].items()}
        separated = set(request) == {"schema", "metadata", "decision_context", "observations"}
        record(evidence, "request_schema_and_exact_selection", separated and set(request["observations"]) == expected_sources and observed_fields == expected_fields, {"sources": sorted(expected_sources), "fields": {k: sorted(v) for k,v in expected_fields.items()}}, {"top_keys": sorted(request), "sources": sorted(request["observations"]), "fields": {k: sorted(v) for k,v in observed_fields.items()}})
        serialized_request = json.dumps(request, sort_keys=True)
        record(evidence, "request_excludes_sensitive_unselected_data", all(token not in serialized_request for token in ("QA001", "TASK0017", CANARY, "credential", "endpoint")), "no participant/session/secret/credential/endpoint", {"bytes": len(serialized_request)})
        req_ego = request["observations"]["sim.ego.v1"]["values"]
        req_front = request["observations"]["sim.front_vehicle.v1"]["values"]
        req_auto = request["observations"]["sim.automation.v1"]["values"]
        req_tor = request["observations"]["sim.takeover.v1"]["values"]
        current_match = (
            abs(float(req_ego["speed_mps"]) - float(expected_current_perception["ego"]["speed_mps"])) < 1e-6
            and abs(float(req_front["gap_m"]) - float(expected_current_perception["primary_front_hazard"]["gap_m"])) < 1e-6
            and req_auto["active"] is True and str(req_tor["trial_state"]) == "TOR"
        )
        record(evidence, "current_tor_frame_values_full_path", current_match, "current ego/front plus pre-release AUTO and TOR state", {"ego": req_ego, "front": req_front, "automation": req_auto, "takeover": req_tor})
        delayed_start_time = float(manager.timeline.get_current_time())
        await updates(app, 15)
        delayed_end_time = float(manager.timeline.get_current_time())
        record(evidence, "delayed_response_does_not_stall_kit", delayed_end_time > delayed_start_time and len(manager.hmi.history) == hmi_before, "timeline advances and no HMI while pending", {"start": delayed_start_time, "end": delayed_end_time, "hmi_count": len(manager.hmi.history)})
        fixture.release.set()
        delivered = await wait_for(app, lambda: len(manager.hmi.history) == hmi_before + 1, updates_limit=240)
        await updates(app, 10)
        plan = manager.hmi.history[-1]["warning_plan"] if manager.hmi.history else {}
        record(evidence, "message_only_exactly_one_plan_hmi_full_path", delivered and len(manager.hmi.history) == hmi_before + 1 and plan.get("message", {}).get("text") == "EXTERNAL VALIDATED" and plan.get("provenance", {}).get("message_source") == "external.qa" and plan.get("provenance", {}).get("delivery_source") == "fixed", "exactly one authorized message-only plan/HMI", {"history_count": len(manager.hmi.history), "plan": plan})
        record(evidence, "tor_releases_to_manual_full_path", not manager.ego_authority.automation_active and str(manager.trial_state.state) == "MANUAL_DRIVING", "manual authority after TOR", {"automation_active": manager.ego_authority.automation_active, "state": str(manager.trial_state.state)})
        manager.complete_trial(stop_timeline=False, reason="qa_message_complete")
        await updates(app, 3)
        manager.timeline.stop()
        saved_files.extend([manager.logger.last_saved_csv, manager.logger.last_saved_events])
        event_payload = json.loads(Path(manager.logger.last_saved_events).read_text(encoding="utf-8"))
        event_types = [item.get("event_type") for item in event_payload.get("events", [])]
        record(evidence, "actual_plan_and_external_events_logged", "warning_plan" in event_types and "external_llm_accept" in event_types and "external_llm_plan" in event_types, ["warning_plan", "external_llm_accept", "external_llm_plan"], event_types)

        ext_delivery = external_condition(fixed, contracts, delivery=True, message=False, suffix="delivery")
        manager.timeline.stop()
        await updates(app, 3)
        ok, errors, _warnings, _resolved = manager.prepare_trial(no_events, ext_delivery)
        record(evidence, "external_delivery_prepare", ok and not errors, True, {"ok": ok, "errors": errors})
        fixture.arm("valid_delivery")
        manager.run({"participant_id": "QA001", "session_id": "TASK0017", "trial_number": 4})
        await updates(app, 25)
        manager.trigger_tor(manager.simulation_time, release_automation=True, reason="qa_delivery_tor")
        delivery_ok = await wait_for(app, lambda: len(manager.hmi.history) == 1, updates_limit=240)
        await updates(app, 8)
        delivery_plan = manager.hmi.history[-1]["warning_plan"] if manager.hmi.history else {}
        record(evidence, "delivery_only_exactly_one_plan_hmi", delivery_ok and len(manager.hmi.history) == 1 and delivery_plan.get("modalities", {}).get("tactile", {}).get("enabled") is True and delivery_plan.get("provenance", {}).get("delivery_source") == "external.qa" and delivery_plan.get("provenance", {}).get("message_source") == "fixed", "exactly one authorized delivery-only plan/HMI", {"history": manager.hmi.history})
        manager.abort_trial()
        saved_files.extend([manager.logger.last_saved_csv, manager.logger.last_saved_events])

        ext_shutdown = external_condition(fixed, contracts, delivery=False, message=True, suffix="shutdown")
        manager.timeline.stop()
        await updates(app, 3)
        ok, errors, _warnings, _resolved = manager.prepare_trial(no_events, ext_shutdown)
        record(evidence, "shutdown_trial_prepare", ok and not errors, True, {"ok": ok, "errors": errors})
        fixture.arm("valid_message", delayed=True)
        manager.run({"participant_id": "QA001", "session_id": "TASK0017", "trial_number": 5})
        await updates(app, 12)
        manager.trigger_tor(manager.simulation_time, release_automation=True, reason="qa_shutdown_tor")
        await wait_for(app, lambda: fixture.started.is_set(), updates_limit=60)
        shutdown_start = time.perf_counter()
        manager.shutdown()
        shutdown_elapsed = time.perf_counter() - shutdown_start
        record(evidence, "bounded_worker_join_target_kit", shutdown_elapsed <= 1.0 and not provider.worker_alive and fixture.closed >= 1, "join <= 1.0s, worker stopped, connector closed", {"elapsed_s": shutdown_elapsed, "worker_alive": provider.worker_alive, "connector_closed": fixture.closed})
        record(evidence, "manager_resources_released", manager._subscription is None and not manager.logger.active, "subscription None and logger inactive", {"subscription": str(manager._subscription), "logger_active": manager.logger.active})
        diagnostic = provider.diagnostic_path
        scan_paths = [Path(item) for item in saved_files if item] + ([Path(diagnostic)] if diagnostic else [])
        leaked = []
        for path in scan_paths:
            if path.is_file() and CANARY in path.read_text(encoding="utf-8", errors="ignore"):
                leaked.append(str(path))
        zip_path = root / "dist" / "llm_pda.simulator-0.8.0.zip"
        with zipfile.ZipFile(zip_path) as archive:
            for name in archive.namelist():
                if CANARY.encode("utf-8") in archive.read(name):
                    leaked.append(f"zip:{name}")
        record(evidence, "canary_secret_artifact_scan", not leaked and CANARY not in repr(provider.config) and CANARY not in json.dumps(provider.config.redacted_dict()), "no canary in participant/diagnostic/config/plan/ZIP artifacts", leaked)
    finally:
        if manager._subscription is not None:
            manager.shutdown()


async def run_rejection_case(app, manager, fixture, scenario, condition, mode, evidence):
    manager.timeline.stop()
    await updates(app, 3)
    ok, errors, _warnings, _resolved = manager.prepare_trial(scenario, condition)
    record(evidence, f"{mode}_prepare", ok and not errors, True, {"ok": ok, "errors": errors})
    # Gate every response until the read-only world baseline is captured.
    # The timeout case remains withheld through its independent 0.15 s deadline.
    fixture.arm(mode, delayed=True)
    calls_before = fixture.calls
    manager.run({"participant_id": "QA002", "session_id": "TASK0017", "trial_number": 10})
    await updates(app, 12)
    manager.timeline.stop()
    await updates(app, 3)
    world_before = {
        "ego": z_m(manager.stage, "/World/WizardVehicle1/Vehicle", manager.meters_per_unit),
        "front": z_m(manager.stage, "/World/DrivingDemo/CenterFrontVehicle", manager.meters_per_unit),
    }
    manager.trigger_tor(manager.simulation_time, release_automation=True, reason=f"qa_{mode}")
    await wait_for(app, lambda: fixture.started.is_set(), updates_limit=60)
    if mode == "timeout":
        for _ in range(25):
            await asyncio.sleep(0.01)
            await app.next_update_async()
    fixture.release.set()
    provider = manager.condition_manager.decision_manager.provider("external.qa")
    drained = await wait_for(
        app,
        lambda: provider._pending is None,
        updates_limit=240,
        sleep_s=0.002,
    )
    world_after = {
        "ego": z_m(manager.stage, "/World/WizardVehicle1/Vehicle", manager.meters_per_unit),
        "front": z_m(manager.stage, "/World/DrivingDemo/CenterFrontVehicle", manager.meters_per_unit),
    }
    request = fixture.requests[-1]
    correlation_id = request["metadata"]["correlation_id"]
    diagnostic_records = []
    if provider.diagnostic_path and Path(provider.diagnostic_path).is_file():
        diagnostic_records = [
            json.loads(line) for line in Path(provider.diagnostic_path).read_text(encoding="utf-8").splitlines()
            if line.strip()
        ]
    case_records = [
        item for item in diagnostic_records if item.get("correlation_id") == correlation_id
    ]
    malformed_validation = True
    if mode == "malformed":
        malformed_validation = (
            any(
                item.get("event_type") == "reject"
                and item.get("validation_code") == "Response is not strict UTF-8 JSON."
                for item in case_records
            )
            and not any(item.get("event_type") in {"timeout", "stale"} for item in case_records)
        )
    record(
        evidence, f"{mode}_rejected_no_hmi_world_mutation",
        drained and len(manager.hmi.history) == 0 and world_before == world_after
        and fixture.calls == calls_before + 1 and malformed_validation,
        "drained, zero HMI/world mutation, exactly one request; malformed is validation reject, not timeout",
        {
            "drained": drained, "hmi_count": len(manager.hmi.history),
            "world_before": world_before, "world_after": world_after,
            "call_delta": fixture.calls-calls_before,
            "correlation_id": correlation_id, "provider_events": case_records,
            "malformed_validation_rejection": malformed_validation,
        },
    )
    manager.abort_trial()


async def run_tier4(app, stage, root, evidence, modules):
    ScenarioManager = modules["ScenarioManager"]
    contracts = modules["contracts"]
    connector_module = modules["connector"]
    scenario = no_event_scenario(json.loads((root / "scenarios" / "m8_condition_demo.json").read_text(encoding="utf-8")))
    fixed = json.loads((root / "conditions" / "fixed_visual_only.json").read_text(encoding="utf-8"))
    condition = external_condition(fixed, contracts, delivery=False, message=True, suffix="edge")
    manager = ScenarioManager(stage)
    fixture = FixtureConnector(contracts)
    manager.configure_external_llm(provider_config(connector_module), connector=fixture, secret_provider=CanarySecretProvider(), diagnostic_dir=Path(evidence["evidence_path"]).parent)
    provider = manager.condition_manager.decision_manager.provider("external.qa")
    try:
        for mode in ("malformed", "oversize", "wrong_correlation", "wrong_id", "unauthorized", "world_command", "secret_echo", "transport_error", "timeout"):
            await run_rejection_case(app, manager, fixture, scenario, condition, mode, evidence)

        for repeat in range(3):
            for action in ("reset", "abort", "complete"):
                manager.timeline.stop()
                await updates(app, 3)
                ok, errors, _warnings, _resolved = manager.prepare_trial(scenario, condition)
                record(evidence, f"lifecycle_{repeat+1}_{action}_prepare", ok and not errors, True, {"ok": ok, "errors": errors})
                fixture.arm("valid_message", delayed=True)
                manager.run({"participant_id": "QA003", "session_id": "TASK0017", "trial_number": 20 + repeat})
                await updates(app, 8)
                manager.trigger_tor(manager.simulation_time, release_automation=True, reason=f"qa_{action}")
                await wait_for(app, lambda: fixture.started.is_set(), updates_limit=60)
                if action == "reset":
                    manager.reset_trial()
                elif action == "abort":
                    manager.abort_trial()
                else:
                    manager.complete_trial(stop_timeline=False, reason="qa_complete")
                    await updates(app, 2)
                    manager.timeline.stop()
                fixture.release.set()
                drained = await wait_for(app, lambda: provider._pending is None, updates_limit=240, sleep_s=0.002)
                record(evidence, f"lifecycle_{repeat+1}_{action}_late_rejected", drained and len(manager.hmi.history) == 0 and not manager.logger.active and provider.worker_alive, "late result rejected, no HMI, writer finalized, one owned worker remains", {"drained": drained, "hmi_count": len(manager.hmi.history), "logger_active": manager.logger.active, "worker_alive": provider.worker_alive})

        manager.timeline.stop()
        await updates(app, 3)
        ok, errors, _warnings, _resolved = manager.prepare_trial(scenario, condition)
        record(evidence, "throttle_prepare", ok and not errors, True, {"ok": ok, "errors": errors})
        fixture.arm("valid_message", delayed=True)
        manager.run({"participant_id": "QA004", "session_id": "TASK0017", "trial_number": 40})
        await updates(app, 8)
        manager.trigger_tor(manager.simulation_time, release_automation=True, reason="qa_throttle")
        await wait_for(app, lambda: fixture.started.is_set(), updates_limit=60)
        calls_before = fixture.calls
        # A second request attempt while the same provider owns one in-flight job must throttle.
        current = manager.perception.snapshot()
        epoch, token = manager.condition_manager.external_context_identity()
        context = contracts.ObservationContext.create(
            simulation_time_s=manager.simulation_time,
            live_state_sequence=999,
            epoch=epoch,
            trial_token=token,
            perception=current,
            automation={"active": False, "authority_source": "manual", "authority_epoch": manager.ego_authority.epoch},
            trial={"state": str(manager.trial_state.state), "last_event": manager.trial_state.last_event, "events_fired": sorted(manager.event_scheduler.fired_ids)},
            runtime={"runtime_mode": manager.runtime_mode.value},
        )
        base_plan = manager.condition_manager.decision_manager._base_plan(condition, manager.simulation_time, "qa_throttle")
        second = provider.begin(base_plan=base_plan, live_state=context, condition=condition, scopes={"delivery": False, "message": True})
        await updates(app, 5)
        record(evidence, "single_inflight_throttle", second is False and fixture.calls == calls_before, "second submission rejected without queue growth", {"second_result": second, "calls_before": calls_before, "calls_after": fixture.calls, "job_queue_size": provider._jobs.qsize()})
        fixture.release.set()
        await wait_for(app, lambda: provider._pending is None, updates_limit=240, sleep_s=0.002)
        manager.abort_trial()

        shutdown_start = time.perf_counter()
        manager.shutdown()
        shutdown_elapsed = time.perf_counter() - shutdown_start
        remaining_workers = [t.name for t in threading.enumerate() if t.name == "LLM-PDA External Transport"]
        record(evidence, "repeated_lifecycle_zero_resource_leaks", not remaining_workers and provider._diagnostic._stream is None and manager._subscription is None and not manager.logger.active and shutdown_elapsed <= 1.0, "zero worker/writer/subscription leaks after repeated cycles", {"workers": remaining_workers, "diagnostic_stream": str(provider._diagnostic._stream), "subscription": str(manager._subscription), "logger_active": manager.logger.active, "shutdown_elapsed_s": shutdown_elapsed})

        # A separate target-Kit manager uses a long minimum interval so a
        # completed first request deterministically exercises rate throttling,
        # independent of the already-proven single-in-flight rejection.
        omni.timeline.get_timeline_interface().stop()
        await updates(app, 8)
        rate_manager = ScenarioManager(stage)
        rate_fixture = FixtureConnector(contracts)
        rate_config = provider_config(connector_module)
        rate_config["minimum_interval_s"] = 60.0
        rate_manager.configure_external_llm(
            rate_config, connector=rate_fixture,
            secret_provider=CanarySecretProvider(),
            diagnostic_dir=Path(evidence["evidence_path"]).parent,
        )
        rate_provider = rate_manager.condition_manager.decision_manager.provider("external.qa")
        try:
            ok, errors, _warnings, _resolved = rate_manager.prepare_trial(scenario, condition)
            record(evidence, "rate_throttle_prepare", ok and not errors, True, {"ok": ok, "errors": errors})
            rate_fixture.arm("valid_message")
            rate_manager.run({"participant_id": "QA005", "session_id": "TASK0017", "trial_number": 50})
            await updates(app, 8)
            rate_manager.trigger_tor(rate_manager.simulation_time, release_automation=True, reason="qa_rate")
            first_delivered = await wait_for(
                app,
                lambda: rate_provider._pending is None and len(rate_manager.hmi.history) == 1,
                updates_limit=240,
                sleep_s=0.002,
            )
            current = rate_manager.perception.snapshot()
            epoch, token = rate_manager.condition_manager.external_context_identity()
            context = contracts.ObservationContext.create(
                simulation_time_s=rate_manager.simulation_time,
                live_state_sequence=1000,
                epoch=epoch,
                trial_token=token,
                perception=current,
                automation={
                    "active": False,
                    "authority_source": "manual",
                    "authority_epoch": rate_manager.ego_authority.epoch,
                },
                trial={
                    "state": str(rate_manager.trial_state.state),
                    "last_event": rate_manager.trial_state.last_event,
                    "events_fired": sorted(rate_manager.event_scheduler.fired_ids),
                },
                runtime={"runtime_mode": rate_manager.runtime_mode.value},
            )
            base_plan = rate_manager.condition_manager.decision_manager._base_plan(
                condition, rate_manager.simulation_time, "qa_rate_second",
            )
            calls_before = rate_fixture.calls
            second = rate_provider.begin(
                base_plan=base_plan, live_state=context, condition=condition,
                scopes={"delivery": False, "message": True},
            )
            await updates(app, 3)
            record(evidence, "minimum_interval_rate_throttle", first_delivered and second is False and rate_fixture.calls == calls_before, "first delivered; second rejected inside 60 s interval with no transport call", {
                "first_delivered": first_delivered, "second_result": second,
                "calls_before": calls_before, "calls_after": rate_fixture.calls,
            })
            rate_manager.abort_trial()
        finally:
            rate_manager.shutdown()
        rate_workers = [t.name for t in threading.enumerate() if t.name == "LLM-PDA External Transport"]
        record(evidence, "rate_throttle_manager_cleanup", not rate_workers and rate_provider._diagnostic._stream is None and rate_manager._subscription is None and not rate_manager.logger.active, "zero worker/writer/subscription leaks", {
            "workers": rate_workers, "diagnostic_stream": str(rate_provider._diagnostic._stream),
            "subscription": str(rate_manager._subscription), "logger_active": rate_manager.logger.active,
        })

        omni.timeline.get_timeline_interface().stop()
        await updates(app, 8)
        disable_manager = ScenarioManager(stage)
        disable_fixture = FixtureConnector(contracts)
        disable_manager.configure_external_llm(
            provider_config(connector_module), connector=disable_fixture,
            secret_provider=CanarySecretProvider(),
            diagnostic_dir=Path(evidence["evidence_path"]).parent,
        )
        disable_provider = disable_manager.condition_manager.decision_manager.provider("external.qa")
        ok, errors, _warnings, _resolved = disable_manager.prepare_trial(scenario, condition)
        record(evidence, "disable_stale_prepare", ok and not errors, True, {"ok": ok, "errors": errors})
        disable_fixture.arm("valid_message", delayed=True)
        disable_manager.run({"participant_id": "QA006", "session_id": "TASK0017", "trial_number": 60})
        await updates(app, 8)
        disable_manager.trigger_tor(disable_manager.simulation_time, release_automation=True, reason="qa_disable")
        disable_started = await wait_for(app, lambda: disable_fixture.started.is_set(), updates_limit=60)
        disable_shutdown_start = time.perf_counter()
        disable_manager.shutdown()
        disable_shutdown_elapsed = time.perf_counter() - disable_shutdown_start
        disable_fixture.release.set()

        ext = app.get_extension_manager()
        reenable_observations = []
        for repeat in range(3):
            ext.set_extension_enabled_immediate(EXTENSION_ID, False)
            await updates(app, 5)
            disabled = not ext.is_extension_enabled(EXTENSION_ID)
            ext.set_extension_enabled_immediate(EXTENSION_ID, True)
            await updates(app, 5)
            enabled = ext.is_extension_enabled(EXTENSION_ID)
            workers = [t.name for t in threading.enumerate() if t.name == "LLM-PDA External Transport"]
            reenable_observations.append({"repeat": repeat + 1, "disabled": disabled, "enabled": enabled, "external_workers": workers})
        record(evidence, "disable_reenable_inflight_late_rejected", disable_started and len(disable_manager.hmi.history) == 0 and not disable_provider.worker_alive and disable_fixture.closed >= 1 and disable_manager._subscription is None and not disable_manager.logger.active and disable_shutdown_elapsed <= 1.0, "in-flight response invalidated; zero HMI/worker/writer/subscription; bounded shutdown", {
            "started": disable_started, "hmi_count": len(disable_manager.hmi.history),
            "worker_alive": disable_provider.worker_alive, "connector_closed": disable_fixture.closed,
            "subscription": str(disable_manager._subscription),
            "logger_active": disable_manager.logger.active,
            "shutdown_elapsed_s": disable_shutdown_elapsed,
        })
        record(evidence, "extension_disable_reenable_three_cycles", all(item["disabled"] and item["enabled"] and not item["external_workers"] for item in reenable_observations), "three clean disable/re-enable cycles and zero external workers", reenable_observations)
    finally:
        if manager._subscription is not None:
            manager.shutdown()


async def run_tier4_remainder(app, stage, root, evidence, modules):
    """Resume cycle-9's verified checkpoint at its first unexecuted assertion."""
    ScenarioManager = modules["ScenarioManager"]
    contracts = modules["contracts"]
    connector_module = modules["connector"]
    scenario = no_event_scenario(json.loads((root / "scenarios" / "m8_condition_demo.json").read_text(encoding="utf-8")))
    fixed = json.loads((root / "conditions" / "fixed_visual_only.json").read_text(encoding="utf-8"))
    condition = external_condition(fixed, contracts, delivery=False, message=True, suffix="edge")

    # Authorized cycle-10 synchronization: ensure any prior Kit stop/teardown
    # has settled before the next isolated fixture is configured or started.
    timeline = omni.timeline.get_timeline_interface()
    timeline.stop()
    await updates(app, 8)

    rate_manager = ScenarioManager(stage)
    rate_fixture = FixtureConnector(contracts)
    rate_config = provider_config(connector_module)
    rate_config["minimum_interval_s"] = 60.0
    rate_manager.configure_external_llm(
        rate_config, connector=rate_fixture,
        secret_provider=CanarySecretProvider(),
        diagnostic_dir=Path(evidence["evidence_path"]).parent,
    )
    rate_provider = rate_manager.condition_manager.decision_manager.provider("external.qa")
    try:
        ok, errors, _warnings, _resolved = rate_manager.prepare_trial(scenario, condition)
        record(evidence, "rate_throttle_prepare", ok and not errors, True, {"ok": ok, "errors": errors})
        rate_fixture.arm("valid_message")
        rate_manager.run({"participant_id": "QA005", "session_id": "TASK0017", "trial_number": 50})
        await updates(app, 8)
        rate_manager.trigger_tor(rate_manager.simulation_time, release_automation=True, reason="qa_rate")
        first_delivered = await wait_for(
            app,
            lambda: rate_provider._pending is None and len(rate_manager.hmi.history) == 1,
            updates_limit=240,
            sleep_s=0.002,
        )
        current = rate_manager.perception.snapshot()
        epoch, token = rate_manager.condition_manager.external_context_identity()
        context = contracts.ObservationContext.create(
            simulation_time_s=rate_manager.simulation_time,
            live_state_sequence=1000,
            epoch=epoch,
            trial_token=token,
            perception=current,
            automation={
                "active": False,
                "authority_source": "manual",
                "authority_epoch": rate_manager.ego_authority.epoch,
            },
            trial={
                "state": str(rate_manager.trial_state.state),
                "last_event": rate_manager.trial_state.last_event,
                "events_fired": sorted(rate_manager.event_scheduler.fired_ids),
            },
            runtime={"runtime_mode": rate_manager.runtime_mode.value},
        )
        base_plan = rate_manager.condition_manager.decision_manager._base_plan(
            condition, rate_manager.simulation_time, "qa_rate_second",
        )
        calls_before = rate_fixture.calls
        second = rate_provider.begin(
            base_plan=base_plan, live_state=context, condition=condition,
            scopes={"delivery": False, "message": True},
        )
        await updates(app, 3)
        record(evidence, "minimum_interval_rate_throttle", first_delivered and second is False and rate_fixture.calls == calls_before, "first delivered; second rejected inside 60 s interval with no transport call", {
            "first_delivered": first_delivered, "second_result": second,
            "calls_before": calls_before, "calls_after": rate_fixture.calls,
        })
        rate_manager.abort_trial()
    finally:
        rate_manager.shutdown()

    timeline.stop()
    await updates(app, 8)
    rate_workers = [t.name for t in threading.enumerate() if t.name == "LLM-PDA External Transport"]
    record(evidence, "rate_throttle_manager_cleanup", not rate_workers and rate_provider._diagnostic._stream is None and rate_manager._subscription is None and not rate_manager.logger.active, "zero worker/writer/subscription leaks", {
        "workers": rate_workers, "diagnostic_stream": str(rate_provider._diagnostic._stream),
        "subscription": str(rate_manager._subscription), "logger_active": rate_manager.logger.active,
    })

    disable_manager = ScenarioManager(stage)
    disable_fixture = FixtureConnector(contracts)
    disable_manager.configure_external_llm(
        provider_config(connector_module), connector=disable_fixture,
        secret_provider=CanarySecretProvider(),
        diagnostic_dir=Path(evidence["evidence_path"]).parent,
    )
    disable_provider = disable_manager.condition_manager.decision_manager.provider("external.qa")
    ok, errors, _warnings, _resolved = disable_manager.prepare_trial(scenario, condition)
    record(evidence, "disable_stale_prepare", ok and not errors, True, {"ok": ok, "errors": errors})
    disable_fixture.arm("valid_message", delayed=True)
    disable_manager.run({"participant_id": "QA006", "session_id": "TASK0017", "trial_number": 60})
    await updates(app, 8)
    disable_manager.trigger_tor(disable_manager.simulation_time, release_automation=True, reason="qa_disable")
    disable_started = await wait_for(app, lambda: disable_fixture.started.is_set(), updates_limit=60)
    disable_shutdown_start = time.perf_counter()
    disable_manager.shutdown()
    disable_shutdown_elapsed = time.perf_counter() - disable_shutdown_start
    disable_fixture.release.set()

    timeline.stop()
    await updates(app, 8)
    ext = app.get_extension_manager()
    reenable_observations = []
    for repeat in range(3):
        ext.set_extension_enabled_immediate(EXTENSION_ID, False)
        await updates(app, 5)
        disabled = not ext.is_extension_enabled(EXTENSION_ID)
        ext.set_extension_enabled_immediate(EXTENSION_ID, True)
        await updates(app, 5)
        enabled = ext.is_extension_enabled(EXTENSION_ID)
        workers = [t.name for t in threading.enumerate() if t.name == "LLM-PDA External Transport"]
        reenable_observations.append({"repeat": repeat + 1, "disabled": disabled, "enabled": enabled, "external_workers": workers})
    record(evidence, "disable_reenable_inflight_late_rejected", disable_started and len(disable_manager.hmi.history) == 0 and not disable_provider.worker_alive and disable_fixture.closed >= 1 and disable_manager._subscription is None and not disable_manager.logger.active and disable_shutdown_elapsed <= 1.0, "in-flight response invalidated; zero HMI/worker/writer/subscription; bounded shutdown", {
        "started": disable_started, "hmi_count": len(disable_manager.hmi.history),
        "worker_alive": disable_provider.worker_alive, "connector_closed": disable_fixture.closed,
        "subscription": str(disable_manager._subscription),
        "logger_active": disable_manager.logger.active,
        "shutdown_elapsed_s": disable_shutdown_elapsed,
    })
    record(evidence, "extension_disable_reenable_three_cycles", all(item["disabled"] and item["enabled"] and not item["external_workers"] for item in reenable_observations), "three clean disable/re-enable cycles and zero external workers", reenable_observations)


async def run_http_loopback(app, stage, root, evidence, modules):
    """Exercise the real JsonHttpConnector against a deterministic local HTTP server."""
    from llm_pda_simulator.personalization_context import PERSONALIZATION_SCHEMA
    ScenarioManager = modules["ScenarioManager"]
    contracts = modules["contracts"]
    connector_module = modules["connector"]
    scenario = no_event_scenario(json.loads((root / "scenarios" / "m8_condition_demo.json").read_text(encoding="utf-8")))
    fixed = json.loads((root / "conditions" / "fixed_visual_only.json").read_text(encoding="utf-8"))
    condition = external_condition(fixed, contracts, delivery=False, message=True, suffix="http_loopback")
    condition["extensions"]["llm_pda.external_context_v1"]["sources"].extend([
        {"source_id": "prep.personalization.v1", "fields": ["digest", "profile_category_id"]},
        {"source_id": "prep.scenario.v1", "fields": ["scenario_digest"]},
    ])
    timeline = omni.timeline.get_timeline_interface()
    timeline.stop()
    await updates(app, 8)

    gateway = LoopbackGateway(contracts)
    gateway.start()
    manager = ScenarioManager(stage)
    config = success_provider_config(connector_module)
    config["connector_id"] = connector_module.JsonHttpConnector.CONNECTOR_ID
    config["endpoint"] = gateway.endpoint
    manager.configure_external_llm(
        config,
        secret_provider=CanarySecretProvider(),
        diagnostic_dir=Path(evidence["evidence_path"]).parent,
    )
    provider = manager.condition_manager.decision_manager.provider("external.qa")
    saved_files = []
    plan = {}
    try:
        record(
            evidence, "actual_json_http_connector_selected",
            type(provider._connector).__name__ == "JsonHttpConnector",
            "JsonHttpConnector", type(provider._connector).__name__,
        )
        ok, errors, _warnings, _resolved = manager.prepare_trial(
            scenario, condition, personalization_context={
                "schema": PERSONALIZATION_SCHEMA, "profile_category_id": "category_http",
                "workload_category": "medium",
            })
        record(evidence, "http_loopback_prepare", ok and not errors, True, {"ok": ok, "errors": errors})
        manager.run({"participant_id": "QA007", "session_id": "TASK0017", "trial_number": 70})
        await updates(app, 40)
        world_before = {
            "ego": z_m(stage, "/World/WizardVehicle1/Vehicle", manager.meters_per_unit),
            "front": z_m(stage, "/World/DrivingDemo/CenterFrontVehicle", manager.meters_per_unit),
        }
        manager.perception.update(0.001, manager.simulation_time)
        expected_perception = copy.deepcopy(manager.perception.snapshot())
        expected_automation = {
            "active": bool(manager.ego_authority.automation_active),
            "authority_source": "automation" if manager.ego_authority.automation_active else "manual",
            "authority_epoch": manager.ego_authority.epoch,
            "runtime_mode": manager.runtime_mode.value,
        }
        world_after = {
            "ego": z_m(stage, "/World/WizardVehicle1/Vehicle", manager.meters_per_unit),
            "front": z_m(stage, "/World/DrivingDemo/CenterFrontVehicle", manager.meters_per_unit),
        }
        record(
            evidence, "http_loopback_expected_snapshot_ready",
            expected_perception is not None and expected_perception.get("primary_front_hazard") is not None,
            "populated independent perception snapshot", expected_perception,
        )
        record(evidence, "http_loopback_perception_read_only", world_before == world_after, world_before, world_after)

        trigger_start = time.perf_counter()
        manager.trigger_tor(manager.simulation_time, release_automation=True, reason="qa_http_loopback_tor")
        trigger_elapsed = time.perf_counter() - trigger_start
        request_started = await wait_for(app, lambda: gateway.started.is_set(), updates_limit=120, sleep_s=0.002)
        record(
            evidence, "http_loopback_begin_nonblocking",
            request_started and trigger_elapsed < 0.2,
            "HTTP worker starts and TOR returns under 0.2s",
            {"started": request_started, "elapsed_s": trigger_elapsed},
        )
        request = gateway.requests[-1]
        expected_sources = {"sim.ego.v1", "sim.front_vehicle.v1", "sim.automation.v1", "sim.takeover.v1",
                            "prep.personalization.v1", "prep.scenario.v1"}
        expected_fields = {
            "sim.ego.v1": {"lane", "speed_mps", "motion_valid"},
            "sim.front_vehicle.v1": {"available", "gap_m", "closing_speed_mps", "ttc_s"},
            "sim.automation.v1": {"active", "authority_source", "authority_epoch", "runtime_mode"},
            "sim.takeover.v1": {"trial_state", "last_event", "events_fired"},
            "prep.personalization.v1": {"digest", "profile_category_id"},
            "prep.scenario.v1": {"scenario_digest"},
        }
        observed_fields = {sid: set(sample["values"]) for sid, sample in request["observations"].items()}
        separated = set(request) == {"schema", "metadata", "decision_context", "observations"}
        record(
            evidence, "http_loopback_schema_and_exact_selection",
            request["schema"] == contracts.REQUEST_SCHEMA and separated
            and set(request["observations"]) == expected_sources and observed_fields == expected_fields,
            {"sources": sorted(expected_sources), "fields": {k: sorted(v) for k, v in expected_fields.items()}},
            {"top_keys": sorted(request), "sources": sorted(request["observations"]), "fields": {k: sorted(v) for k, v in observed_fields.items()}},
        )
        serialized_request = json.dumps(request, sort_keys=True)
        record(evidence, "actual_http_prep_values_and_origin",
               request["observations"]["prep.personalization.v1"]["values"] == {
                   "digest": manager._personalization_snapshot.digest,
                   "profile_category_id": "category_http"}
               and request["observations"]["prep.scenario.v1"]["values"] == {
                   "scenario_digest": manager._scenario_preparation_snapshot.values()["scenario_digest"]}
               and all(request["observations"][sid]["simulation_time_s"] == 0.0
                       for sid in ("prep.personalization.v1", "prep.scenario.v1")),
               "selected pretrial values and 0.0 origin",
               {sid: request["observations"][sid] for sid in ("prep.personalization.v1", "prep.scenario.v1")})
        authorization = gateway.headers[-1].get("Authorization", "")
        record(
            evidence, "http_loopback_secret_header_boundary",
            authorization == "Bearer " + CANARY
            and all(token not in serialized_request for token in ("QA007", "TASK0017", CANARY, "credential", "endpoint")),
            "canary only in Authorization header; no participant/session/config secret in body",
            {"authorization_present": bool(authorization), "request_bytes": len(serialized_request)},
        )

        req_ego = request["observations"]["sim.ego.v1"]["values"]
        req_front = request["observations"]["sim.front_vehicle.v1"]["values"]
        req_auto = request["observations"]["sim.automation.v1"]["values"]
        req_tor = request["observations"]["sim.takeover.v1"]["values"]
        expected_ego = expected_perception["ego"]
        expected_front = expected_perception["primary_front_hazard"]

        def optional_close(actual, expected):
            if expected is None:
                return actual is None
            return actual is not None and abs(float(actual) - float(expected)) < 1e-6

        current_match = (
            req_ego["lane"] == expected_ego["lane"]
            and req_ego["motion_valid"] is expected_ego["motion_valid"]
            and optional_close(req_ego["speed_mps"], expected_ego["speed_mps"])
            and req_front["available"] is True
            and optional_close(req_front["gap_m"], expected_front["gap_m"])
            and optional_close(req_front["closing_speed_mps"], expected_front["closing_speed_mps"])
            and optional_close(req_front["ttc_s"], expected_front["ttc_s"])
            and req_auto == expected_automation
            and req_tor["events_fired"] == []
            and req_tor["last_event"] == "qa_http_loopback_tor"
            and req_tor["trial_state"] == "TOR"
        )
        record(
            evidence, "http_loopback_current_tor_frame_values", current_match,
            "independently captured current ego/front/automation plus TOR state",
            {"ego": req_ego, "front": req_front, "automation": req_auto, "takeover": req_tor},
        )
        delayed_start_time = float(manager.timeline.get_current_time())
        await updates(app, 15)
        delayed_end_time = float(manager.timeline.get_current_time())
        record(
            evidence, "http_loopback_delayed_response_does_not_stall_kit",
            delayed_end_time > delayed_start_time and len(manager.hmi.history) == 0,
            "timeline advances and no HMI while localhost response is gated",
            {"start": delayed_start_time, "end": delayed_end_time, "hmi_count": len(manager.hmi.history)},
        )
        gateway.release.set()
        delivered = await wait_for(
            app, lambda: provider._pending is None and len(manager.hmi.history) == 1,
            updates_limit=300, sleep_s=0.002,
        )
        await updates(app, 5)
        plan = manager.hmi.history[-1]["warning_plan"] if manager.hmi.history else {}
        record(
            evidence, "http_loopback_exactly_one_plan_hmi",
            delivered and len(gateway.requests) == 1 and len(manager.hmi.history) == 1
            and plan.get("message", {}).get("text") == "EXTERNAL VALIDATED"
            and plan.get("provenance", {}).get("message_source") == "external.qa"
            and plan.get("provenance", {}).get("delivery_source") == "fixed",
            "one HTTP request and exactly one authorized message-only plan/HMI",
            {"request_count": len(gateway.requests), "history_count": len(manager.hmi.history), "plan": plan},
        )
        manager.complete_trial(stop_timeline=False, reason="qa_http_loopback_complete")
        await updates(app, 3)
        manager.timeline.stop()
        await updates(app, 3)
        saved_files.extend([manager.logger.last_saved_csv, manager.logger.last_saved_events])
        event_payload = json.loads(Path(manager.logger.last_saved_events).read_text(encoding="utf-8"))
        event_types = [item.get("event_type") for item in event_payload.get("events", [])]
        record(
            evidence, "http_loopback_plan_and_events_logged",
            "warning_plan" in event_types and "external_llm_accept" in event_types and "external_llm_plan" in event_types,
            ["warning_plan", "external_llm_accept", "external_llm_plan"], event_types,
        )
        diagnostic = provider.diagnostic_path
        scan_paths = [Path(item) for item in saved_files if item] + ([Path(diagnostic)] if diagnostic else [])
        leaked = []
        for path in scan_paths:
            if path.is_file() and CANARY in path.read_text(encoding="utf-8", errors="ignore"):
                leaked.append(str(path))
        zip_path = root / "dist" / "llm_pda.simulator-0.8.0.zip"
        with zipfile.ZipFile(zip_path) as archive:
            for name in archive.namelist():
                if CANARY.encode("utf-8") in archive.read(name):
                    leaked.append(f"zip:{name}")
        record(
            evidence, "http_loopback_canary_artifact_scan",
            not leaked and CANARY not in repr(provider.config)
            and CANARY not in json.dumps(provider.config.redacted_dict()) and CANARY not in json.dumps(plan),
            "no canary in participant/diagnostic/config/plan/ZIP artifacts", leaked,
        )
    finally:
        gateway.release.set()
        if manager._subscription is not None:
            manager.shutdown()
        timeline.stop()
        await updates(app, 8)
        close_start = time.perf_counter()
        gateway.close()
        close_elapsed = time.perf_counter() - close_start
        remaining_workers = [t.name for t in threading.enumerate() if t.name == "LLM-PDA External Transport"]
        record(
            evidence, "http_loopback_bounded_cleanup",
            not provider.worker_alive and not remaining_workers and not gateway.thread.is_alive()
            and provider._diagnostic._stream is None and manager._subscription is None
            and not manager.logger.active and close_elapsed <= 2.0,
            "zero provider/server workers, writer, or subscription leaks",
            {
                "provider_worker_alive": provider.worker_alive,
                "provider_workers": remaining_workers,
                "server_thread_alive": gateway.thread.is_alive(),
                "diagnostic_stream": str(provider._diagnostic._stream),
                "subscription": str(manager._subscription),
                "logger_active": manager.logger.active,
                "server_close_elapsed_s": close_elapsed,
            },
        )


async def run_personalization_edges(app, stage, root, evidence, modules):
    from llm_pda_simulator.personalization_context import PERSONALIZATION_SCHEMA
    ScenarioManager = modules["ScenarioManager"]
    contracts = modules["contracts"]
    connector_module = modules["connector"]
    scenario = no_event_scenario(json.loads(
        (root / "scenarios" / "m8_condition_demo.json").read_text(encoding="utf-8")))
    fixed = json.loads((root / "conditions" / "fixed_visual_only.json").read_text(encoding="utf-8"))
    condition = external_condition(fixed, contracts, message=True, suffix="prep_edge")
    condition["extensions"]["llm_pda.external_context_v1"]["sources"] = [
        {"source_id": "prep.personalization.v1", "fields": ["digest", "profile_category_id"]},
    ]
    timeline = omni.timeline.get_timeline_interface()
    timeline.stop()
    await updates(app, 8)
    manager = ScenarioManager(stage)
    fixture = FixtureConnector(contracts)
    manager.configure_external_llm(
        success_provider_config(connector_module), connector=fixture,
        secret_provider=CanarySecretProvider(),
        diagnostic_dir=Path(evidence["evidence_path"]).parent,
    )
    try:
        raw_profile = {"schema": PERSONALIZATION_SCHEMA, "profile_category_id": "category_reset"}
        ok, errors, _warnings, _resolved = manager.prepare_trial(
            scenario, condition, personalization_context=raw_profile)
        record(evidence, "prep_edge_prepare", ok and not errors, True, {"ok": ok, "errors": errors})
        frozen_digest = manager._personalization_snapshot.digest
        original_name = manager.active_scenario["scenario_name"]
        manager.active_scenario["scenario_name"] = "qa_stale_mutation"
        stale_rejected = False
        try:
            manager.run({"participant_id": "QA019A", "session_id": "PREP", "trial_number": 19})
        except RuntimeError:
            stale_rejected = True
        record(evidence, "stale_preparation_rejected_before_start_effects",
               stale_rejected and not manager.logger.active and not timeline.is_playing(),
               "stale digest rejected; logger inactive; timeline stopped",
               {"rejected": stale_rejected, "logger_active": manager.logger.active,
                "timeline_playing": timeline.is_playing()})
        manager.active_scenario["scenario_name"] = original_name
        manager.run({"participant_id": "QA019A", "session_id": "PREP", "trial_number": 19})
        await updates(app, 8)
        active_rejected = False
        try:
            manager.load_personalization_context(
                {"schema": PERSONALIZATION_SCHEMA, "profile_category_id": "category_illegal"})
        except RuntimeError:
            active_rejected = True
        record(evidence, "active_profile_replacement_rejected", active_rejected, True, active_rejected)
        manager.reset_trial()
        first_log = Path(manager.logger.last_saved_events)
        first_audit = json.loads(first_log.read_text(encoding="utf-8"))["personalization_context"]
        record(evidence, "reset_retains_frozen_context_digest",
               manager._personalization_snapshot.digest == frozen_digest
               and first_audit["digest"] == frozen_digest,
               frozen_digest, {"prepared": manager._personalization_snapshot.digest,
                               "logged": first_audit["digest"]})
        raw_profile["profile_category_id"] = "category_mutated"
        manager.run({"participant_id": "QA019A", "session_id": "PREP", "trial_number": 19})
        await updates(app, 12)
        manager.trigger_tor(manager.simulation_time, release_automation=True, reason="qa_prep_rerun")
        sent = await wait_for(app, lambda: len(fixture.requests) == 1, updates_limit=120)
        request_values = fixture.requests[-1]["observations"]["prep.personalization.v1"]["values"] if sent else {}
        record(evidence, "rerun_uses_original_profile_digest",
               sent and request_values == {"digest": frozen_digest,
                                           "profile_category_id": "category_reset"},
               {"digest": frozen_digest, "profile_category_id": "category_reset"}, request_values)
        manager.abort_trial()
        second_log = Path(manager.logger.last_saved_events)
        second_audit = json.loads(second_log.read_text(encoding="utf-8"))["personalization_context"]
        record(evidence, "rerun_audit_nonoverwrite",
               first_log != second_log and second_audit == first_audit,
               "distinct event paths and identical profile audit",
               {"first": str(first_log), "second": str(second_log),
                "digest": second_audit["digest"]})
        timeline.stop()
        await updates(app, 5)
        ok, errors, _warnings, _resolved = manager.prepare_trial(scenario, condition)
        record(evidence, "new_preparation_clears_prior_profile",
               ok and not errors and manager._personalization_snapshot is None,
               "new preparation without inherited profile",
               {"ok": ok, "errors": errors, "profile": str(manager._personalization_snapshot)})
        manager.run({"participant_id": "QA019B", "session_id": "PREP", "trial_number": 20})
        await updates(app, 12)
        calls_before = fixture.calls
        manager.trigger_tor(manager.simulation_time, release_automation=True, reason="qa_prep_missing")
        await updates(app, 6)
        record(evidence, "selected_missing_profile_rejects_without_fallback",
               fixture.calls == calls_before and len(manager.hmi.history) == 0,
               "zero transport calls and zero HMI", {"calls_before": calls_before,
               "calls_after": fixture.calls, "hmi_history": manager.hmi.history})
        manager.abort_trial()
    finally:
        manager.shutdown()


async def run():
    settings = carb.settings.get_settings()
    app = omni.kit.app.get_app()
    run_id = settings.get_as_string("/llmPdaQa/runId") or "missing"
    evidence_path = Path(settings.get_as_string("/llmPdaQa/evidencePath"))
    scene_path = Path(settings.get_as_string("/llmPdaQa/scenePath"))
    root = Path(settings.get_as_string("/llmPdaQa/repoRoot"))
    tier = int(settings.get_as_int("/llmPdaQa/taskTier"))
    probe_mode = settings.get_as_string("/llmPdaQa/probeMode") or "default"
    evidence = {
        "schema": SCHEMA,
        "run_id": run_id,
        "tier": tier,
        "evidence_path": str(evidence_path),
        "started_utc": utc_now(),
        "finished_utc": None,
        "status": "RUNNING",
        "checks": [],
        "exception": None,
    }
    exit_code = 1
    carb.log_info(f"LLM_PDA_TASK0017 RUN_START run_id={run_id} tier={tier}")
    context = omni.usd.get_context()
    try:
        opened = await context.open_stage_async(str(scene_path))
        record(evidence, "scene_open", async_ok(opened), True, str(opened))
        await updates(app, 8)
        stage = context.get_stage()
        record(evidence, "stage_available", stage is not None, True, str(stage))
        ext = app.get_extension_manager()
        record(evidence, "repository_extension_enabled", ext.is_extension_enabled(EXTENSION_ID), True, ext.get_enabled_extension_id("llm_pda.simulator"))
        from llm_pda_simulator.scenario_manager import ScenarioManager
        from llm_pda_simulator import external_llm_contracts as contracts
        from llm_pda_simulator import external_llm_connector as connector_module
        modules = {"ScenarioManager": ScenarioManager, "contracts": contracts, "connector": connector_module}
        if tier == 3 and probe_mode == "http_loopback":
            await run_http_loopback(app, stage, root, evidence, modules)
        elif tier == 3:
            await run_tier3(app, stage, root, evidence, modules)
        elif tier == 4:
            await run_tier4(app, stage, root, evidence, modules)
            await run_personalization_edges(app, stage, root, evidence, modules)
        else:
            raise ProbeFailure(f"Unsupported tier: {tier}")
        evidence["status"] = "PASS"
        exit_code = 0
    except Exception as exc:
        evidence["status"] = "FAIL"
        evidence["exception"] = {"type": type(exc).__name__, "message": str(exc), "traceback": traceback.format_exc()}
        carb.log_error(f"LLM_PDA_TASK0017 PROBE_FAILURE run_id={run_id} tier={tier}: {traceback.format_exc()}")
    finally:
        try:
            timeline = omni.timeline.get_timeline_interface()
            timeline.stop()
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
        carb.log_info(f"LLM_PDA_TASK0017 RUN_END run_id={run_id} tier={tier} status={evidence['status']}")
        app.post_uncancellable_quit(exit_code)


asyncio.ensure_future(run())
