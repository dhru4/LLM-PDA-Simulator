"""Independent QA-only Kit feature probe for pretrial warning preparation."""
import asyncio
import copy
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import threading
import traceback

import carb
import carb.settings
import omni.kit.app
import omni.usd


def record(evidence, name, passed, observed):
    evidence["checks"].append({"name": name, "status": "PASS" if passed else "FAIL",
                               "observed": observed,
                               "timestamp_utc": datetime.now(timezone.utc).isoformat()})
    if not passed:
        raise AssertionError(f"{name}: {observed!r}")


class Secret:
    def resolve(self, _reference):
        return "TASK23_QA_SECRET"


class Connector:
    def __init__(self, contracts):
        self.contracts = contracts
        self.calls = 0
        self.requests = []
        self.started = threading.Event()
        self.release = threading.Event()

    def request(self, request_bytes, *, credential, timeout_s, max_response_bytes):
        self.calls += 1
        request = json.loads(bytes(request_bytes).decode("utf-8"))
        self.requests.append(request)
        self.started.set()
        self.release.wait(timeout=max(2.0, float(timeout_s) * 2))
        metadata = request["metadata"]
        response = {"schema": self.contracts.RESPONSE_SCHEMA,
                    **{key: metadata[key] for key in (
                        "request_id", "correlation_id", "epoch", "trial_token",
                        "provider_id", "connector_id", "model", "config_digest",
                        "condition_digest", "selection_digest")},
                    "proposal": {"message": {"enabled": True, "text": "QA PREPARED WARNING"},
                                 "provider_metadata": {"response_id": "task23-qa", "finish_reason": "fixture"}}}
        return self.contracts.ConnectorResult(True, json.dumps(response).encode("utf-8"), status_code=200)

    def close(self):
        self.release.set()


async def run():
    settings = carb.settings.get_settings()
    run_id = settings.get_as_string("/llmPdaTask23/runId")
    evidence_path = Path(settings.get_as_string("/llmPdaTask23/evidencePath"))
    scene = Path(settings.get_as_string("/llmPdaTask23/scenePath"))
    root = Path(settings.get_as_string("/llmPdaTask23/repoRoot"))
    mode = settings.get_as_string("/llmPdaTask23/mode")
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
        from llm_pda_simulator.scenario_manager import ScenarioManager
        from llm_pda_simulator import experiment_logger as logger_module
        from llm_pda_simulator import external_llm_contracts as contracts
        from llm_pda_simulator import external_llm_connector as connector_module
        from llm_pda_simulator import warning_preparation as wp
        prior_data_root = logger_module.EXPERIMENT_DIR
        logger_module.EXPERIMENT_DIR = evidence_path.parent / "participant_data"
        manager = ScenarioManager(stage)
        scenario = json.loads((root / "scenarios" / "m8_condition_demo.json").read_text(encoding="utf-8"))
        scenario["scenario_name"] = "task0023_qa_pretrial"
        scenario["events"] = []
        condition = json.loads((root / "conditions" / "fixed_visual_only.json").read_text(encoding="utf-8"))
        if mode == "external":
            connector = Connector(contracts)
            config = {"schema": connector_module.CONFIG_SCHEMA, "provider_id": "external.qa",
                      "connector_id": "fixture-v1", "endpoint": "http://127.0.0.1/qa-only",
                      "model": "deterministic-fixture", "timeout_s": 3.0,
                      "minimum_interval_s": 0.001, "max_request_bytes": 65536,
                      "max_response_bytes": 65536,
                      "credential_ref": "env:TASK23_QA_CANARY"}
            manager.configure_external_llm(config, connector=connector, secret_provider=Secret(),
                                           diagnostic_dir=evidence_path.parent)
            condition["condition_id"] = "external_qa_task23"
            condition["decision"] = {"provider_id": "external.qa", "personalize_delivery": False,
                                      "personalize_message": True}
            condition["extensions"]["llm_pda.external_context_v1"] = {
                "schema": contracts.SELECTION_SCHEMA,
                "sources": [{"source_id": "sim.ego.v1", "fields": ["lane", "speed_mps"]}]}
        ok, errors, warnings, _ = manager.prepare_trial(scenario, condition)
        record(evidence, "trial_loaded_idle", ok and not errors and not manager.timeline.is_playing(),
               {"ok": ok, "errors": errors, "warnings": warnings})
        initial = manager.preparation_status()
        record(evidence, "initial_not_prepared", initial["status"] == "NOT_PREPARED", initial)
        identity = {"participant_id": "QA23", "session_id": run_id, "trial_number": 1}
        status = manager.prepare_warning(identity)
        record(evidence, "preparation_does_not_start_timeline", not manager.timeline.is_playing(), status)
        if mode == "external":
            record(evidence, "external_preparing", status["status"] == "PREPARING", status)
            for _ in range(150):
                if connector.started.is_set():
                    break
                await app.next_update_async()
            record(evidence, "request_before_start", connector.started.is_set() and connector.calls == 1
                   and not manager.timeline.is_playing(), {"calls": connector.calls})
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
        artifact = manager.prepared_warning()
        plan = artifact.plan_copy()
        record(evidence, "canonical_frozen_digest", artifact.plan_digest == wp.canonical_digest(plan)
               and bool(artifact.audit().get("condition_digest"))
               and bool(artifact.audit().get("scenario_digest")), artifact.audit())
        plan["message"]["text"] = "MUTATED QA COPY"
        record(evidence, "returned_copy_isolated", artifact.plan_copy()["message"]["text"]
               != "MUTATED QA COPY", artifact.plan_copy()["message"]["text"])
        if mode == "external":
            record(evidence, "external_prepared_message", artifact.plan_copy()["message"]["text"]
                   == "QA PREPARED WARNING", artifact.plan_copy()["message"]["text"])
            request_text = json.dumps(connector.requests[0], sort_keys=True)
            record(evidence, "request_excludes_identity", "QA23" not in request_text
                   and run_id not in request_text, len(request_text))
        else:
            record(evidence, "fixed_no_external_request", connector is None, None)
        plan_digest = artifact.plan_digest
        manager.run()
        record(evidence, "start_adopts_plan", manager.timeline.is_playing()
               and manager.prepared_warning().plan_digest == plan_digest,
               manager.preparation_status())
        request_count = connector.calls if connector else 0
        manager.trigger_tor(manager.simulation_time, reason="qa_explicit_tor")
        record(evidence, "tor_executes_frozen_plan_without_request",
               (connector.calls if connector else 0) == request_count
               and manager.prepared_warning().plan_digest == plan_digest,
               {"calls": request_count, "digest": plan_digest})
        manager.reset_trial()
        record(evidence, "reset_retains_prepared_artifact", manager.preparation_status()["status"]
               == "PREPARED" and manager.prepared_warning().plan_digest == plan_digest,
               manager.preparation_status())
        evidence["status"] = "PASS"
        exit_code = 0
    except Exception as exc:
        evidence["status"] = "FAIL"
        evidence["exception"] = {"type": type(exc).__name__, "message": str(exc),
                                 "traceback": traceback.format_exc()}
        carb.log_error(f"LLM_PDA_TASK0023 PROBE_FAILURE run_id={run_id}: {traceback.format_exc()}")
    finally:
        if connector is not None:
            connector.release.set()
        if manager is not None:
            manager.shutdown()
        if logger_module is not None and prior_data_root is not None:
            logger_module.EXPERIMENT_DIR = prior_data_root
        if context.get_stage() is not None:
            try:
                await context.close_stage_async()
            except Exception:
                pass
        evidence["finished_utc"] = datetime.now(timezone.utc).isoformat()
        evidence_path.parent.mkdir(parents=True, exist_ok=True)
        evidence_path.write_text(json.dumps(evidence, indent=2, sort_keys=True, default=str) + "\n",
                                 encoding="utf-8")
        carb.log_info(f"LLM_PDA_TASK0023 RUN_END run_id={run_id} status={evidence['status']}")
        app.post_uncancellable_quit(exit_code)


def _start_blocked(manager):
    try:
        manager.run()
    except RuntimeError:
        return not manager.timeline.is_playing()
    return False


asyncio.ensure_future(run())
