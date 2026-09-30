"""Executable offline seams for the prepared warning execution boundary."""
from __future__ import annotations

import ast
import json
import os
from pathlib import Path
import tempfile
import threading
from types import MethodType, SimpleNamespace
import unittest
from unittest import mock

from _bootstrap import MODULE_DIR, import_pure

cm = import_pure("condition_model")
wd = import_pure("warning_decision")
wp = import_pure("warning_preparation")
contracts = import_pure("warning_update_contracts")
rs = import_pure("research_selection")
sources = import_pure("external_llm_sources")
external = import_pure("external_llm_contracts")
provider_module = import_pure("external_llm_provider")
connector_module = import_pure("external_llm_connector")
logger_module = import_pure("experiment_logger")
state_module = import_pure("trial_state")
scheduler_module = import_pure("event_scheduler")


def _method(name, namespace):
    tree = ast.parse((MODULE_DIR / "scenario_manager.py").read_text(encoding="utf-8"))
    owner = next(node for node in tree.body if isinstance(node, ast.ClassDef)
                 and node.name == "ScenarioManager")
    method = next(node for node in owner.body if isinstance(node, ast.FunctionDef)
                  and node.name == name)
    exec(compile(ast.Module(body=[method], type_ignores=[]), "scenario_manager.py", "exec"), namespace)
    return namespace[name]


def _condition(enabled=True):
    value = cm.deep_copy_default_condition()
    value["condition_id"] = "prepared-fixture"
    value["warning"]["enabled"] = enabled
    value["warning"]["modalities"]["visual_text"]["enabled"] = enabled
    return cm.normalize_condition(value)


def _artifact(enabled=True):
    condition = _condition(enabled)
    preparation = wp.WarningPreparation()
    generation = preparation.begin({"condition": condition, "scenario": {"scenario_name": "fixture"}})
    plan = wd.WarningDecisionManager().build_plan(condition, {}, 0.0, "preparation")
    assert preparation.finish(generation, plan, condition, {"fixed"})
    return preparation.prepared_warning(), condition


class PreparedWarningExecutionTests(unittest.TestCase):
    def _completion_owner(self, *, pending_update=False, scheduled=False):
        logger = logger_module.ExperimentLogger()
        logger.start_trial(
            {"participant_id": "P001", "session_id": "S001",
             "condition_id": "prepared-fixture", "trial_number": 1},
            {"scenario_name": "completion-fixture", "events": []},
            _condition(), "fixture.usda",
        )
        trial = state_module.TrialStateMachine()
        trial.start(0.0)
        scheduler = scheduler_module.EventScheduler()
        if scheduled:
            scheduler.reset([{"id": "end", "enabled": True,
                              "trigger": {"type": "time", "value": 2.1},
                              "action": {"type": "end_trial", "stop_timeline": True}}])
        timeline_state = {"playing": True}
        timeline = SimpleNamespace(
            is_playing=lambda: timeline_state["playing"],
            stop=lambda: timeline_state.__setitem__("playing", False),
        )
        invalidations = []
        provider_events = []
        def invalidate(reason, when):
            invalidations.append((reason, when))
            if pending_update:
                provider_events.append(external.LLMEventRecord(
                    "cancel", when, correlation_id="pending-update",
                    validation_code=reason,
                ))
        def flush_events():
            while provider_events:
                logger.record_external_llm_event(provider_events.pop(0))
        owner = SimpleNamespace(
            _running_warning=SimpleNamespace(pending_correlation_id="pending-update")
                if pending_update else None,
            _live_external_pending=False, simulation_time=2.0,
            ego_authority=SimpleNamespace(
                release_to_manual=lambda **_: None,
                control_snapshot=lambda: {}, automation_active=False,
                update=lambda *_, **__: None),
            _flush_ego_provenance=lambda: None,
            hmi=SimpleNamespace(clear_active_outputs=lambda: None,
                                update=lambda *_: None),
            trial_state=trial, condition_manager=SimpleNamespace(invalidate_external=invalidate),
            _flush_external_events=flush_events,
            _pending_manual_after_tor=False, _pending_log_finalize=None,
            _scheduler_updating=False,
            timeline=timeline, perception=SimpleNamespace(
                snapshot=lambda: {}, update=lambda *_: {}),
            _sync_live_state=lambda *_: None,
            logger=logger, event_scheduler=scheduler,
            _drain_external_decision=lambda: None,
            traffic_provider=SimpleNamespace(step=lambda *_: None),
            _device_step=0, _host_monotonic_ns=lambda: 10,
            runtime_mode=SimpleNamespace(value="PARTICIPANT"),
            device_hub=SimpleNamespace(reset_epoch=0, update=lambda *_: (), drain=lambda: None),
            _device_abort_pending=None,
        )
        owner._finalize_pending_log = MethodType(_method("_finalize_pending_log", {}), owner)
        owner.complete_trial = MethodType(_method("complete_trial", {}), owner)
        owner._on_update = MethodType(_method("_on_update", {
            "StepContext": lambda **fields: fields,
        }), owner)
        return owner, invalidations, timeline_state

    def _running_owner(self, *, enabled=True, hmi=None):
        artifact, condition = _artifact(enabled)
        calls = []
        slot = wp.RunningWarningSlot(artifact, ("P", "S", condition["condition_id"], 1))
        def present(plan, time_s):
            calls.append(("hmi", wp.canonical_digest(plan)))
            if hmi is not None:
                return hmi(plan, time_s)
            backends = {"visual_text": True} if enabled else {}
            return {"warning_plan": plan, "backend_status": backends}
        owner = SimpleNamespace(
            warning_execution_mode="PREPARED", _running_warning=slot,
            trial_state=SimpleNamespace(tor=lambda *_: calls.append(("tor",))),
            ego_authority=SimpleNamespace(
                request_takeover=lambda **_: calls.append(("takeover",)),
                release_to_manual=lambda **_: calls.append(("release",))),
            _flush_ego_provenance=lambda: None,
            hmi=SimpleNamespace(present_warning_plan=present),
            logger=SimpleNamespace(active=True,
                record_warning_update=lambda *a: calls.append(("update_log", a[1])),
                record_warning_plan=lambda *a: calls.append(("warning_log", a[-1]))),
            _pending_manual_after_tor=False,
        )
        return owner, calls, condition

    def _start_owner(self, status="PREPARED"):
        artifact, condition = _artifact()
        calls = []
        scenario = {"scenario_name": "fixture", "ego": {"automated_on_run": True}}
        owner = SimpleNamespace(
            is_applied=True, active_scenario=scenario,
            _scenario_preparation_snapshot=SimpleNamespace(digest="scene", audit=lambda: {}),
            warning_execution_mode="PREPARED", experiment_context={
                "participant_id": "P", "session_id": "S", "condition_id": condition["condition_id"],
                "trial_number": 1},
            _validate_research_binding_current=lambda **kw: calls.append(("binding", kw)),
            preparation_status=lambda: {"status": status}, prepared_warning=lambda: artifact,
            logger=SimpleNamespace(_reserved_identity=None, start_trial=lambda **kw: calls.append(("log", kw))),
            condition_manager=SimpleNamespace(active_condition=condition),
            reset_all=lambda **kw: calls.append(("reset", kw)),
            ego_authority=SimpleNamespace(start_automation=lambda *a, **kw: calls.append(("vehicle",)),
                                          release_to_manual=lambda *a, **kw: None),
            trial_state=SimpleNamespace(start=lambda *a, **kw: calls.append(("state",)),
                                        snapshot=lambda: {}),
            timeline=SimpleNamespace(play=lambda: calls.append(("play",))),
            _sync_live_state=lambda *_: None,
            device_hub=SimpleNamespace(binding_provenance=lambda: {}, connect=lambda: None),
            _device_plan_snapshot=None, _personalization_snapshot=None,
            runtime_mode=SimpleNamespace(value="PARTICIPANT"),
            _flush_ego_provenance=lambda: None,
        )
        return owner, calls, artifact

    def test_start_requires_current_prepared_warning(self):
        run = _method("run", {
            "project_scenario_preparation": lambda _: SimpleNamespace(digest="scene"),
            "RunningWarningSlot": wp.RunningWarningSlot,
            "omni": SimpleNamespace(usd=SimpleNamespace(get_context=lambda: SimpleNamespace(
                get_stage_url=lambda: "fixture.usda"))),
        })
        for status in ("NOT_PREPARED", "PREPARING", "FAILED", "STALE"):
            with self.subTest(status=status):
                owner, calls, _ = self._start_owner(status)
                with self.assertRaisesRegex(RuntimeError, "prepared and current"):
                    run(owner)
                self.assertNotIn(("vehicle",), calls)
                self.assertFalse(any(item[0] in ("reset", "play") for item in calls))
        owner, calls, artifact = self._start_owner()
        run(owner)
        self.assertEqual(owner._running_warning.original.artifact.plan_digest, artifact.plan_digest)
        self.assertLess(calls.index(("reset", {"preserve_warning": True})), calls.index(("vehicle",)))

    def test_prepared_tor_uses_sealed_plan_without_provider(self):
        tor = _method("trigger_tor", {"audit_warning_execution": wp.audit_warning_execution})
        owner, calls, _ = self._running_owner()
        owner.prepared_warning = lambda: self.fail("TOR rechecked mutable preparation")
        owner.condition_manager = SimpleNamespace(poll_external=lambda *_: self.fail("provider poll"),
                                                  build_warning_plan=lambda *_: self.fail("provider build"))
        tor(owner, 5.0)
        self.assertTrue(any(item[0] == "hmi" for item in calls))
        self.assertEqual(calls[-1], ("release",))
        self.assertFalse(owner._running_warning.accepting_updates)

    def test_repeated_prepared_tor_presents_once_and_releases_each_time(self):
        tor = _method("trigger_tor", {"audit_warning_execution": wp.audit_warning_execution})
        owner, calls, _ = self._running_owner()
        tor(owner, 5.0)
        tor(owner, 5.1)
        self.assertEqual(sum(item[0] == "hmi" for item in calls), 1)
        self.assertEqual(sum(item[0] == "warning_log" for item in calls), 1)
        self.assertEqual(sum(item[0] == "update_log" for item in calls), 1)
        self.assertEqual(sum(item[0] == "takeover" for item in calls), 2)
        self.assertEqual(sum(item[0] == "release" for item in calls), 2)

    def test_pending_update_cutoff_logs_cancellation_without_claiming_late_response(self):
        class Provider:
            def __init__(self):
                self.calls = []
            def invalidate(self, reason, time_s):
                self.calls.append(("invalidate", reason, time_s))
            def poll_update(self, **_):
                self.calls.append(("poll",))
                raise AssertionError("A closed gate must not poll the provider.")
        provider = Provider()
        owner, _, condition = self._running_owner()
        slot = owner._running_warning
        sealed_digest = slot.current.artifact.plan_digest
        slot.pending_correlation_id = "pending-id"
        slot.close_at_tor()
        events = []
        owner.simulation_time = 5.1
        owner.condition_manager = SimpleNamespace(active_condition=condition,
            decision_manager=SimpleNamespace(provider=lambda _: provider))
        owner.logger = SimpleNamespace(record_warning_update=lambda _time, outcome:
            events.append(outcome))
        owner._flush_external_events = lambda: None
        drain = _method("_drain_warning_update", {"ExternalLLMProvider": Provider})
        drain(owner)
        self.assertEqual(events, ["pending_cancelled_after_tor"])
        self.assertEqual(provider.calls, [("invalidate", "pending_cancelled_after_tor", 5.1)])
        self.assertIsNone(slot.pending_correlation_id)
        self.assertEqual(slot.current.artifact.plan_digest, sealed_digest)

    def test_service_outage_after_preparation_keeps_frozen_plan(self):
        condition = _condition()
        condition["decision"].update({"provider_id": "external.test", "personalize_message": True})
        condition["extensions"]["llm_pda.external_context_v1"] = {
            "schema": sources.SELECTION_SCHEMA,
            "sources": [{"source_id": "sim.lane_context.v1",
                         "fields": ["center_front_gap_m"]}],
        }
        condition = cm.normalize_condition(condition)
        selection_hash = sources.selection_digest(sources.parse_selection(condition["extensions"]))
        snapshot = SimpleNamespace(library_id="fixture", digest="b" * 64)
        binding = SimpleNamespace(condition_digest=external.canonical_digest(condition),
                                  selection_digest=selection_hash, preparation_digest="scene",
                                  personalization_digest=None, library_snapshot=snapshot)
        provider = SimpleNamespace(_research_binding=binding,
                                   readiness=lambda: self.fail("outage must not block prepared START"))
        owner = SimpleNamespace(
            _research_rebind_required=False, _research_binding=binding,
            condition_manager=SimpleNamespace(active_condition=condition,
                decision_manager=SimpleNamespace(provider=lambda _: provider)),
            _scenario_preparation_snapshot=SimpleNamespace(digest="scene"),
            _personalization_snapshot=None,
        )
        validate = _method("_validate_research_binding_current", {
            "parse_selection": sources.parse_selection,
            "selection_digest": sources.selection_digest,
            "canonical_digest": external.canonical_digest,
            "load_warning_stimulus_library": lambda _: snapshot,
        })
        validate(owner, require_provider_ready=False)
        tor = _method("trigger_tor", {"audit_warning_execution": wp.audit_warning_execution})
        owner, calls, _ = self._running_owner()
        before = owner._running_warning.current.artifact.plan_digest
        owner._validate_research_binding_current = lambda **_: self.fail("TOR readiness check")
        owner.preparation_status = lambda: self.fail("TOR status check")
        tor(owner, 5.0)
        self.assertIn(("hmi", before), calls)
        self.assertEqual(owner._running_warning.current.artifact.plan_digest, before)

    def test_explicit_live_mode_is_isolated(self):
        tor = _method("trigger_tor", {"audit_warning_execution": wp.audit_warning_execution})
        owner, calls, _ = self._running_owner()
        owner.warning_execution_mode = "LIVE_EXTERNAL"
        owner._trigger_live_external_warning = lambda _: calls.append(("live",))
        tor(owner, 5.0)
        self.assertIn(("live",), calls)
        self.assertFalse(any(item[0] == "hmi" for item in calls))
        self.assertTrue(owner._running_warning.accepting_updates)

    def test_traffic_update_keep_and_replace_before_tor(self):
        class Binding:
            scopes = (("message", True), ("delivery", False))
            def document(self):
                return {"eligible_message_ids": ["approved_message"],
                        "eligible_delivery_ids": ["approved_delivery"],
                        "baseline_message_id": "approved_message",
                        "baseline_delivery_id": "approved_delivery",
                        "expected_artifacts": {}, "model": "model", "deployment_id": "deployment",
                        "library_version": "v1", "library_digest": "a" * 64}
        metadata = {key: "a" * 64 for key in (
            "config_digest", "condition_digest", "selection_digest", "traffic_selection_digest",
            "binding_digest", "catalog_digest", "library_digest", "base_plan_digest")}
        metadata.update({"mode": "PREPARED_UPDATE", "request_id": "request-1",
                         "correlation_id": "correlation-1", "trial_token": "trial-1",
                         "provider_id": "provider", "connector_id": "connector", "model": "model",
                         "epoch": 1, "sequence": 3, "base_revision": 0,
                         "live_state_sequence": 3, "simulation_time_s": 2.0, "timeout_s": 1.0})
        response = {"schema": contracts.RESPONSE_SCHEMA,
                    "metadata": metadata, "result": {"action": "keep"}}
        self.assertEqual(contracts.validate_warning_update_response(
            response, expected_metadata=metadata, binding=Binding()).action, "keep")
        response["result"] = {"action": "replace", "message_stimulus_id": "approved_message"}
        self.assertEqual(contracts.validate_warning_update_response(
            response, expected_metadata=metadata, binding=Binding()).action, "replace")
        response["result"]["message_stimulus_id"] = "unapproved_message"
        with self.assertRaisesRegex(ValueError, "catalog"):
            contracts.validate_warning_update_response(response, expected_metadata=metadata,
                                                       binding=Binding())
        artifact, condition = _artifact()
        slot = wp.RunningWarningSlot(artifact, ("P", "S", condition["condition_id"], 1))
        baseline = slot.current.artifact.plan_digest
        slot.pending_correlation_id = "keep-id"
        slot.pending_correlation_id = None  # validated keep commits no revision
        slot.last_update_outcome = "keep"
        self.assertEqual(slot.current.artifact.plan_digest, baseline)
        self.assertEqual(slot.current.number, 0)
        slot.pending_correlation_id = "replace-id"
        changed = slot.current.artifact.plan_copy()
        changed["message"]["text"] = "APPROVED REPLACEMENT"
        revision = slot.replace(
            changed, condition=condition, available_provider_ids={"fixed"},
            parent_digest=baseline, correlation_id="replace-id",
            request_digest="a" * 64, disclosure_digest="b" * 64,
            sample_manifest_digest="c" * 64,
        )
        self.assertEqual(revision.number, 1)
        self.assertNotEqual(revision.artifact.plan_digest, baseline)
        self.assertEqual(slot.original.artifact.plan_digest, baseline)

    def test_selected_traffic_disclosure_precedes_update_submit(self):
        # The transport is only handed a selected sample after the sink commits.
        class Binding:
            scopes = (("message", True), ("delivery", False))
            def document(self):
                return {"eligible_message_ids": ["approved_message"],
                        "eligible_delivery_ids": ["approved_delivery"],
                        "baseline_message_id": "approved_message",
                        "baseline_delivery_id": "approved_delivery"}
        class Sample:
            def to_dict(self):
                return {"schema": "selected-traffic", "simulation_time_s": 2.0,
                        "source_sequence": 3, "values": {"center_front_gap_m": 12.0}}
        selection = (sources.SourceSelection("sim.lane_context.v1", ("center_front_gap_m",)),)
        metadata = {key: "a" * 64 for key in (
            "config_digest", "condition_digest", "selection_digest", "traffic_selection_digest",
            "binding_digest", "catalog_digest", "library_digest", "base_plan_digest")}
        metadata.update({"mode": "PREPARED_UPDATE", "request_id": "request-1",
                         "correlation_id": "correlation-1", "trial_token": "trial-1",
                         "provider_id": "provider", "connector_id": "connector", "model": "model",
                         "epoch": 1, "sequence": 3, "base_revision": 0,
                         "live_state_sequence": 3, "simulation_time_s": 2.0, "timeout_s": 1.0})
        request = contracts.build_warning_update_request(
            metadata=metadata, binding=Binding(),
            samples={"sim.lane_context.v1": Sample()}, selection=selection)
        self.assertEqual(set(request.to_dict()["observations"]), {"sim.lane_context.v1"})
        disclosure = contracts.create_update_disclosure(request)
        record = rs.validate_research_disclosure(disclosure)
        self.assertEqual(record["request_digest"], request.digest)
        self.assertEqual(record["observations"]["sim.lane_context.v1"]["fields"],
                         ["center_front_gap_m"])
        active = _condition()
        active["decision"].update({"provider_id": "external.test", "personalize_message": True})
        active["extensions"]["llm_pda.external_context_v1"] = {
            "schema": sources.SELECTION_SCHEMA,
            "sources": [{"source_id": "sim.lane_context.v1",
                         "fields": ["center_front_gap_m"]}],
        }
        active = cm.normalize_condition(active)
        binding = rs.ResearchBinding(
            _document_bytes=json.dumps({**Binding().document(), "expected_artifacts": {},
                "model": "model", "deployment_id": "deployment", "library_version": "v1",
                "library_digest": "a" * 64}).encode("utf-8"),
            digest="a" * 64, catalog_digest="a" * 64,
            library_snapshot=SimpleNamespace(digest="a" * 64),
            condition_digest=external.canonical_digest(active),
            selection_digest=sources.selection_digest(sources.parse_selection(active["extensions"])),
            preparation_digest="a" * 64, personalization_digest=None,
            scopes=(("message", True), ("delivery", False)),
        )
        with tempfile.TemporaryDirectory() as directory:
            disclosure_path = Path(directory) / "selected.json"
            called = threading.Event()
            class Connector:
                def request(self, request_bytes, **_):
                    self.assertion = json.loads(disclosure_path.read_text(encoding="utf-8"))
                    self.sent = json.loads(request_bytes)
                    called.set()
                    return external.ConnectorResult(False, error_category="fixture")
                def close(self):
                    return None
            connector = Connector()
            class Registry:
                def collect(self, _context, _selection):
                    return {"sim.lane_context.v1": Sample()}
            provider = provider_module.ExternalLLMProvider(
                {"schema": connector_module.CONFIG_SCHEMA, "provider_id": "external.test",
                 "connector_id": "connector", "endpoint": "https://gateway.invalid/decision",
                 "model": "model", "timeout_s": 0.2, "minimum_interval_s": 0.001,
                 "max_request_bytes": 16384, "max_response_bytes": 16384,
                 "credential_ref": "env:FIXTURE"},
                connector=connector, registry=Registry(),
                secret_provider=SimpleNamespace(resolve=lambda _: "fixture-secret"),
                diagnostic_dir=None, id_factory=iter(("trial-1", "request-1", "correlation-1")).__next__,
            )
            try:
                provider.set_research_binding(binding)
                provider.activate_trial()
                observation = external.ObservationContext.create(
                    simulation_time_s=2.0, live_state_sequence=3, epoch=provider.epoch,
                    trial_token=provider.trial_token, perception={}, automation={}, trial={}, runtime={})
                def commit(value, _time):
                    with disclosure_path.open("x", encoding="utf-8") as stream:
                        json.dump(rs.validate_research_disclosure(value), stream)
                        stream.flush()
                        os.fsync(stream.fileno())
                    return True
                submitted = provider.begin_update(
                    live_state=observation, condition=active, binding=binding,
                    base_revision=0, base_plan_digest="a" * 64,
                    disclosure_sink=commit,
                )
                self.assertEqual(submitted["status"], "pending")
                self.assertTrue(called.wait(1.0))
                self.assertEqual(connector.assertion["request_digest"],
                                 submitted["request_digest"])
                self.assertEqual(set(connector.sent["observations"]),
                                 {"sim.lane_context.v1"})
            finally:
                provider.shutdown()

    def test_late_invalid_update_retains_last_frozen_revision(self):
        artifact, condition = _artifact()
        slot = wp.RunningWarningSlot(artifact, ("P", "S", condition["condition_id"], 1))
        digest = slot.current.artifact.plan_digest
        slot.pending_correlation_id = "pending"
        slot.close_at_tor()
        with self.assertRaises(RuntimeError):
            slot.replace(slot.current.artifact.plan_copy(), condition=condition,
                         available_provider_ids={"fixed"}, parent_digest=digest,
                         correlation_id="pending", request_digest="a" * 64,
                         disclosure_digest="b" * 64, sample_manifest_digest="c" * 64)
        self.assertEqual(slot.current.artifact.plan_digest, digest)
        self.assertEqual(slot.last_update_outcome, "pending_at_tor")

    def test_execution_digest_and_backend_outcome_are_linked(self):
        owner, calls, _ = self._running_owner(hmi=lambda plan, _:
            {"warning_plan": plan, "backend_status": {"visual_text": False}})
        tor = _method("trigger_tor", {"audit_warning_execution": wp.audit_warning_execution})
        tor(owner, 5.0)
        audit = next(item[1] for item in calls if item[0] == "warning_log")
        self.assertEqual(audit["sealed_plan_digest"], audit["hmi_input_digest"])
        self.assertEqual(audit["execution_outcome"], "incomplete")
        owner, calls, _ = self._running_owner(hmi=lambda *_: (_ for _ in ()).throw(RuntimeError("hmi")))
        tor(owner, 5.0)
        self.assertEqual(calls[-1], ("release",))
        self.assertEqual(next(item[1] for item in calls if item[0] == "warning_log")
                         ["execution_outcome"], "failed")
        disabled, disabled_calls, _ = self._running_owner(enabled=False)
        tor(disabled, 5.0)
        self.assertEqual(next(item[1] for item in disabled_calls if item[0] == "warning_log")
                         ["execution_outcome"], "not_applicable")

    def test_explicit_completion_off_frame_finalizes_once(self):
        with tempfile.TemporaryDirectory() as directory, mock.patch.object(
                logger_module, "EXPERIMENT_DIR", Path(directory)):
            owner, invalidations, timeline_state = self._completion_owner()
            owner.complete_trial(time_s=2.0, stop_timeline=True, reason="researcher_complete")
            self.assertFalse(timeline_state["playing"])
            self.assertFalse(owner.logger.active)
            self.assertIsNone(owner._pending_log_finalize)
            saved = owner.logger.status()["last_saved_events"]
            self.assertIsNotNone(saved)
            payload = json.loads(Path(saved).read_text(encoding="utf-8"))
            self.assertEqual(payload["final_state"], "COMPLETE")
            self.assertEqual(payload["final_reason"], "researcher_complete")
            self.assertEqual(payload["duration_s"], 2.0)
            self.assertEqual(sum(event["event_type"] == "logging_stopped"
                                 for event in payload["events"]), 1)
            self.assertTrue(any(event["event_type"] == "state_transition"
                                and event["details"]["state"] == "COMPLETE"
                                for event in payload["events"]))
            owner._on_update(SimpleNamespace(payload={"dt": 0.1}))
            self.assertEqual(owner.logger.status()["last_saved_events"], saved)
            self.assertEqual(invalidations, [("trial_complete", 2.0)])

    def test_explicit_completion_with_pending_update_persists_cancel_and_final_state(self):
        with tempfile.TemporaryDirectory() as directory, mock.patch.object(
                logger_module, "EXPERIMENT_DIR", Path(directory)):
            owner, invalidations, _ = self._completion_owner(pending_update=True)
            owner.complete_trial(time_s=2.0, stop_timeline=True, reason="update_complete")
            self.assertIsNone(owner._running_warning)
            saved = owner.logger.status()["last_saved_events"]
            payload = json.loads(Path(saved).read_text(encoding="utf-8"))
            self.assertEqual(payload["final_state"], "COMPLETE")
            self.assertEqual(payload["final_reason"], "update_complete")
            self.assertTrue(any(event["event_type"] == "external_llm_cancel"
                                and event["details"]["correlation_id"] == "pending-update"
                                for event in payload["events"]))
            self.assertEqual(invalidations, [("trial_complete", 2.0)])
            self.assertFalse(owner.logger.active)

    def test_scheduler_completion_captures_event_before_finalizing_once(self):
        with tempfile.TemporaryDirectory() as directory, mock.patch.object(
                logger_module, "EXPERIMENT_DIR", Path(directory)):
            owner, invalidations, timeline_state = self._completion_owner(scheduled=True)
            owner._on_update(SimpleNamespace(payload={"dt": 0.1}))
            self.assertFalse(timeline_state["playing"])
            self.assertFalse(owner.logger.active)
            self.assertIsNone(owner._pending_log_finalize)
            payload = json.loads(Path(owner.logger.status()["last_saved_events"]).read_text(encoding="utf-8"))
            self.assertEqual(payload["final_state"], "COMPLETE")
            self.assertEqual(payload["final_reason"], "event:end:end_trial")
            self.assertEqual(sum(event["event_type"] == "logging_stopped"
                                 for event in payload["events"]), 1)
            self.assertTrue(any(event["event_type"] == "scheduler_event"
                                and event["details"]["event_id"] == "end"
                                for event in payload["events"]))
            self.assertEqual(invalidations, [("trial_complete", 2.1)])
