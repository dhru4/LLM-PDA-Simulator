import copy
import hashlib
import json
from pathlib import Path
import tempfile
import threading
import time
import unittest
from unittest import mock

try:
    from _bootstrap import import_pure
except ModuleNotFoundError:
    from tests._bootstrap import import_pure

c = import_pure("external_llm_contracts")
cm = import_pure("condition_model")
conn = import_pure("external_llm_connector")
logger_module = import_pure("experiment_logger")
p = import_pure("external_llm_provider")
condition_manager_module = import_pure("condition_manager")
rs = import_pure("research_selection")
sources = import_pure("external_llm_sources")
wd = import_pure("warning_decision")
ws = import_pure("warning_stimuli")


class Secret:
    def resolve(self, _reference):
        return "TEST-CANARY-CREDENTIAL"


class ResearchEcho:
    def __init__(self, *, proposal=None, mutate=None, wait=False):
        self.proposal = proposal or {"message_stimulus_id": "m1"}
        self.mutate = mutate
        self.calls = 0
        self.last_request = None
        self.started = threading.Event()
        self.release = threading.Event()
        if not wait:
            self.release.set()

    def request(self, request_bytes, **_kwargs):
        self.calls += 1
        self.last_request = json.loads(request_bytes)
        self.started.set()
        self.release.wait(2)
        metadata = self.last_request["metadata"]
        keys = (
            "request_id", "correlation_id", "epoch", "trial_token", "provider_id",
            "connector_id", "model", "config_digest", "condition_digest",
            "selection_digest", "binding_digest", "catalog_digest", "library_id",
            "library_version", "library_digest", "preparation_digest",
        )
        response = {"schema": rs.RESPONSE_SCHEMA, **{key: metadata[key] for key in keys},
                    "proposal": copy.deepcopy(self.proposal)}
        if self.mutate:
            self.mutate(response)
        return c.ConnectorResult(True, json.dumps(response).encode(), status_code=200)

    def close(self):
        self.release.set()


def config():
    return {
        "schema": conn.CONFIG_SCHEMA, "provider_id": "external.test",
        "connector_id": "fixture-v1", "endpoint": "https://gateway.invalid/select",
        "model": "fixture-model", "timeout_s": .25, "minimum_interval_s": .001,
        "max_request_bytes": 16384, "max_response_bytes": 16384,
        "credential_ref": "env:TEST_REF",
    }


def condition(*, message=True, delivery=False):
    value = cm.deep_copy_default_condition()
    value["condition_id"] = "research-test"
    value["warning"]["enabled"] = True
    value["decision"].update({
        "provider_id": "external.test", "personalize_message": message,
        "personalize_delivery": delivery,
    })
    value["extensions"][sources.SELECTION_EXTENSION_KEY] = {
        "schema": c.SELECTION_SCHEMA,
        "sources": [
            {"source_id": "prep.scenario.v1", "fields": ["digest"]},
            {"source_id": "sim.ego.v1", "fields": ["speed_mps"]},
        ],
    }
    return cm.normalize_condition(value)


def library(root):
    location = root / "fixture"
    location.mkdir()
    document = {
        "schema": ws.SCHEMA, "library_id": "fixture", "version": "1",
        "messages": [
            {"id": "m1", "text": "Synthetic approved fixture one", "approval_state": "approved"},
            {"id": "m2", "text": "Synthetic approved fixture two", "approval_state": "approved"},
            {"id": "draft", "text": "Synthetic draft fixture", "approval_state": "draft"},
        ],
        "deliveries": [
            {"id": "d1", "approval_state": "approved",
             "visual_text": {"enabled": True, "duration_s": 2.0},
             "tone": {"enabled": False, "frequency_hz": 700.0, "duration_ms": 100,
                      "intensity": .5},
             "speech": {"enabled": False, "voice": None, "engine": None,
                        "rate": 0, "volume": 50}, "audio_order": None, "gap_ms": 0},
            {"id": "d2", "approval_state": "approved",
             "visual_text": {"enabled": True, "duration_s": 3.0},
             "tone": {"enabled": False, "frequency_hz": 700.0, "duration_ms": 100,
                      "intensity": .5},
             "speech": {"enabled": False, "voice": None, "engine": None,
                        "rate": 0, "volume": 50}, "audio_order": None, "gap_ms": 0},
        ], "assets": [],
    }
    (location / "library.json").write_text(json.dumps(document), encoding="utf-8")
    return ws._load_library_from_root("fixture", root)


def raw_binding(snapshot, *, baseline_message=None, baseline_delivery="d1"):
    return {
        "schema": rs.BINDING_SCHEMA, "library_id": snapshot.library_id,
        "library_version": snapshot.version, "library_digest": snapshot.digest,
        "personalization_kind": "opaque_kind", "catalog_id": "catalog_a",
        "eligible_message_ids": ["m2", "m1"],
        "eligible_delivery_ids": ["d2", "d1"],
        "baseline_message_id": baseline_message, "baseline_delivery_id": baseline_delivery,
        "provider_id": "external.test", "model": "fixture-model",
        "deployment_id": "fixture_deployment", "expected_artifacts": {},
    }


def base_plan():
    return {
        "schema": wd.WARNING_PLAN_SCHEMA, "condition_id": "research-test",
        "created_utc": "fixture", "simulation_time_s": 2.0, "source": "tor",
        "enabled": True, "message": {"enabled": True, "text": "RAW BASE WARNING"},
        "modalities": {"visual_text": {"enabled": True, "duration_s": 1},
                       "auditory_tone": {"enabled": False}, "tactile": {"enabled": False}},
        "provenance": {"decision_provider": "fixed", "correlation_id": "keep"},
    }


class ResearchSelectionTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.snapshot = library(self.root)
        self.providers = []

    def tearDown(self):
        for provider in reversed(self.providers):
            if provider.worker_alive:
                provider.shutdown()

    def binding(self, active=None, raw=None):
        active = active or condition()
        raw = raw or raw_binding(self.snapshot)
        selection = sources.parse_selection(active["extensions"])
        return rs.create_research_binding(
            raw, library_snapshot=self.snapshot, condition=active,
            provider_id="external.test", model="fixture-model",
            selection_digest=sources.selection_digest(selection),
            scenario_preparation_digest="c" * 64,
        )

    def observation(self, provider):
        return c.ObservationContext.create(
            simulation_time_s=2.0, live_state_sequence=5, epoch=provider.epoch,
            trial_token=provider.trial_token,
            perception={"ego": {"speed_mps": 12.0, "lane": "center",
                                "position_m": {"x": 0.0, "z": 1.0},
                                "heading_deg": 0.0, "longitudinal_speed_mps": 12.0,
                                "lateral_speed_mps": 0.0, "motion_valid": True}},
            automation={}, trial={}, runtime={},
            scenario_preparation={"schema": "llm_pda_scenario_preparation_v1",
                                  "digest": "c" * 64},
        )

    def provider(self, transport, sink, binding):
        count = iter(range(1, 1000))
        provider = p.ExternalLLMProvider(
            config(), connector=transport, secret_provider=Secret(),
            id_factory=lambda: "id" + str(next(count)),
            diagnostic_dir=self.root / "diagnostics", disclosure_sink=sink,
        )
        self.providers.append(provider)
        provider.set_research_binding(binding)
        provider.activate_trial()
        return provider

    def wait_completion(self, provider, active, timeout=1.0):
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            completion = provider.poll(current_condition=active, current_epoch=provider.epoch,
                                       current_trial_token=provider.trial_token,
                                       simulation_time_s=2.1)
            if completion is not None or provider._pending is None:
                return completion
            time.sleep(.005)
        self.fail("Research response did not drain")

    def test_research_request_excludes_raw_warning_and_identity(self):
        active = condition()
        binding = self.binding(active)
        descriptors = sources.default_registry()
        selected = sources.parse_selection(active["extensions"])
        sample_context = c.ObservationContext.create(
            simulation_time_s=2, live_state_sequence=5, epoch=1, trial_token="token",
            perception={"ego": {"speed_mps": 12.0, "lane": "center",
                                "position_m": {"x": 0.0, "z": 1.0},
                                "heading_deg": 0.0, "longitudinal_speed_mps": 12.0,
                                "lateral_speed_mps": 0.0, "motion_valid": True}},
            automation={}, trial={}, runtime={},
            scenario_preparation={"schema": "llm_pda_scenario_preparation_v1",
                                  "digest": "c" * 64, "scenario_name": "unselected_fixture"},
        )
        samples = descriptors.collect(sample_context, selected)
        metadata = {
            "request_id": "id1", "correlation_id": "id2", "epoch": 1,
            "trial_token": "token", "sequence": 5, "provider_id": "external.test",
            "connector_id": "fixture-v1", "model": "fixture-model",
            "config_digest": "a" * 64, "condition_digest": binding.condition_digest,
            "selection_digest": binding.selection_digest, "simulation_time_s": 2.0,
            "live_state_sequence": 5, "timeout_s": .25,
            "binding_digest": binding.digest, "catalog_digest": binding.catalog_digest,
            "library_id": "fixture", "library_version": "1",
            "library_digest": self.snapshot.digest,
            "preparation_digest": "c" * 64,
        }
        request = rs.build_research_request(metadata=metadata, binding=binding,
                                            samples=samples, selection=selected)
        data = request.to_dict()
        self.assertEqual(data["schema"], rs.REQUEST_SCHEMA)
        self.assertEqual(set(data["observations"]["sim.ego.v1"]["values"]), {"speed_mps"})
        self.assertEqual(set(data["observations"]["prep.scenario.v1"]["values"]), {"digest"})
        serialized = request.canonical_bytes().decode()
        for forbidden in ("RAW BASE WARNING", "participant_id", "session_id", "credential",
                          "endpoint", "authorization", "hidden_reasoning", "unselected_fixture"):
            self.assertNotIn(forbidden, serialized)
        self.assertEqual(request.digest, hashlib.sha256(request.canonical_bytes()).hexdigest())
        self.assertEqual(request.canonical_bytes(), c.canonical_json_bytes(data))

    def test_research_response_rejects_unapproved_or_raw_hmi_fields(self):
        binding = self.binding()
        expected = {key: "x" for key in rs._RESPONSE_KEYS - {"schema", "proposal"}}
        expected.update({"library_id": "fixture", "library_version": "1",
                         "library_digest": self.snapshot.digest})
        response = {"schema": rs.RESPONSE_SCHEMA, **expected,
                    "proposal": {"message_stimulus_id": "m1"}}
        self.assertEqual(rs.validate_research_response(response, expected=expected,
                                                       binding=binding).message_stimulus_id, "m1")
        for bad in (
            {"message_stimulus_id": "draft"},
            {"message_stimulus_id": "m1", "message": {"text": "RAW"}},
            {"message_stimulus_id": "m1", "modalities": {"tactile": {"enabled": True}}},
            {"message_stimulus_id": "m1", "delivery_stimulus_id": "d1"},
            {"message_stimulus_id": "m1", "research_provenance": {"secret": "x"}},
        ):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                rs.validate_research_response({**response, "proposal": bad},
                                              expected=expected, binding=binding)
        with self.assertRaises(ValueError):
            rs.validate_research_response({**response, "catalog_digest": "wrong"},
                                          expected=expected, binding=binding)

    def test_research_one_scope_requires_approved_counterpart(self):
        raw = raw_binding(self.snapshot, baseline_delivery=None)
        with self.assertRaisesRegex(ValueError, "counterpart"):
            self.binding(raw=raw)
        raw["baseline_delivery_id"] = "d1"
        binding = self.binding(raw=raw)
        self.assertEqual(binding.document()["baseline_delivery_id"], "d1")
        active = condition(message=False, delivery=True)
        raw = raw_binding(self.snapshot, baseline_message=None, baseline_delivery=None)
        with self.assertRaisesRegex(ValueError, "counterpart"):
            self.binding(active=active, raw=raw)
        raw["baseline_message_id"] = "m1"
        self.assertEqual(self.binding(active=active, raw=raw).document()["baseline_message_id"], "m1")

    def test_research_disclosure_logs_exact_selected_values_before_submit(self):
        active = condition()
        binding = self.binding(active)
        transport = ResearchEcho()
        with mock.patch.object(logger_module, "EXPERIMENT_DIR", self.root / "participants"):
            logger = logger_module.ExperimentLogger()
            logger.start_trial({"participant_id": "P001", "session_id": "S001",
                                "condition_id": "research-test", "trial_number": 1},
                               {"scenario_name": "fixture"}, active, "stage")
            provider = self.provider(transport, logger.record_research_disclosure, binding)
            self.assertTrue(provider.begin(
                base_plan=base_plan(), live_state=self.observation(provider), condition=active,
                scopes={"message": True, "delivery": False}))
            self.assertTrue(logger.events_path.exists())
            committed = json.loads(logger.events_path.read_text(encoding="utf-8"))
            disclosure = next(item["details"] for item in committed["events"]
                              if item["event_type"] == "research_disclosure")
            self.assertEqual(disclosure["schema"], rs.DISCLOSURE_SCHEMA)
            self.assertEqual(disclosure["observations"]["sim.ego.v1"]["values"],
                             {"speed_mps": 12.0})
            self.assertEqual(disclosure["observations"]["sim.ego.v1"]["simulation_time_s"], 2.0)
            self.assertEqual(disclosure["observations"]["prep.scenario.v1"]["source_sequence"], 0)
            transport.started.wait(1)
            self.assertEqual(transport.last_request["observations"]["sim.ego.v1"]["values"],
                             disclosure["observations"]["sim.ego.v1"]["values"])
            self.assertEqual(disclosure["request_digest"],
                             c.canonical_digest(transport.last_request))
            self.assertNotIn("participant_id", json.dumps(disclosure))
            self.assertNotIn("RAW BASE WARNING", json.dumps(disclosure))
            self.assertEqual(self.wait_completion(provider, active).proposal.message_stimulus_id, "m1")
            logger.finalize("COMPLETE", "test", 2.2)

    def test_research_stale_response_cannot_present(self):
        active = condition()
        binding = self.binding(active)
        transport = ResearchEcho(wait=True)
        provider = self.provider(transport, lambda _record, _time: True, binding)
        self.assertTrue(provider.begin(base_plan=base_plan(), live_state=self.observation(provider),
                                       condition=active, scopes={"message": True, "delivery": False}))
        self.assertTrue(transport.started.wait(1))
        provider.invalidate("reset", 2.05)
        transport.release.set()
        self.assertIsNone(self.wait_completion(provider, active))
        manager = wd.WarningDecisionManager()
        manager.register_provider("external.test", provider)
        self.assertIsNone(manager.last_plan)
        self.assertTrue(any(event.event_type in ("cancel", "stale")
                            for event in provider.drain_events()))

    def test_research_local_resolution_precedes_plan_commit(self):
        active = condition()
        binding = self.binding(active)
        transport = ResearchEcho()
        provider = self.provider(transport, lambda _record, _time: True, binding)
        self.assertTrue(provider.begin(base_plan=base_plan(), live_state=self.observation(provider),
                                       condition=active, scopes={"message": True, "delivery": False}))
        completion = self.wait_completion(provider, active)
        manager = wd.WarningDecisionManager()
        manager.register_provider("external.test", provider)
        plan = manager.complete_external(completion, active)
        self.assertEqual(plan["message"]["text"], "Synthetic approved fixture one")
        self.assertEqual(plan["provenance"]["message_stimulus_id"], "m1")
        self.assertEqual(plan["provenance"]["delivery_stimulus_id"], "d1")
        self.assertEqual(plan["provenance"]["message_source"], "external.test")
        self.assertEqual(plan["provenance"]["delivery_source"], "research_binding")
        self.assertTrue(plan["provenance"]["selection_validated"])
        self.assertEqual(manager.last_plan, plan)

    def test_research_eligible_pair_cap_and_identity_bounds(self):
        raw = raw_binding(self.snapshot)
        raw["eligible_message_ids"] = ["m" + str(i) for i in range(9)]
        raw["eligible_delivery_ids"] = ["d" + str(i) for i in range(8)]
        with self.assertRaisesRegex(ValueError, "pair_limit"):
            self.binding(raw=raw)
        raw = raw_binding(self.snapshot)
        raw["model"] = "org/model:v2"
        raw["deployment_id"] = "lab/cluster:v2"
        selected = sources.parse_selection(condition()["extensions"])
        binding = rs.create_research_binding(
            raw, library_snapshot=self.snapshot, condition=condition(),
            provider_id="external.test", model="org/model:v2",
            selection_digest=sources.selection_digest(selected),
            scenario_preparation_digest="c" * 64,
        )
        self.assertEqual(binding.document()["model"], "org/model:v2")
        raw["model"] = "org/model\nsecret"
        with self.assertRaises(ValueError):
            rs.create_research_binding(
                raw, library_snapshot=self.snapshot, condition=condition(),
                provider_id="external.test", model=raw["model"],
                selection_digest=sources.selection_digest(selected),
                scenario_preparation_digest="c" * 64,
            )

    def test_research_provenance_expected_pairs_and_claims(self):
        raw = raw_binding(self.snapshot)
        raw["expected_artifacts"] = {"policy": {"version": "v2", "digest": "b" * 64}}
        binding = self.binding(raw=raw)
        expected = {key: "x" for key in rs._RESPONSE_KEYS - {"schema", "proposal"}}
        expected.update({"library_id": "fixture", "library_version": "1",
                         "library_digest": self.snapshot.digest})
        claims = {"policy_version": "v2", "policy_digest": "b" * 64,
                  "model": "fixture-model", "deployment_id": "fixture_deployment",
                  "stimulus_library_version": "1", "stimulus_library_digest": self.snapshot.digest,
                  "generation_id": "claim-7", "finish_reason": "stop"}
        response = {"schema": rs.RESPONSE_SCHEMA, **expected,
                    "proposal": {"message_stimulus_id": "m1", "research_provenance": claims}}
        parsed = rs.validate_research_response(response, expected=expected, binding=binding)
        self.assertEqual(parsed.provenance(), claims)
        for change in (
            {"policy_version": "wrong"}, {"policy_digest": "a" * 64},
            {"model": "other"}, {"deployment_id": "other"},
            {"stimulus_library_digest": "0" * 64},
        ):
            with self.subTest(change=change), self.assertRaises(ValueError):
                response["proposal"]["research_provenance"] = {**claims, **change}
                rs.validate_research_response(response, expected=expected, binding=binding)
        response["proposal"]["research_provenance"] = {"policy_version": "v2"}
        with self.assertRaises(ValueError):
            rs.validate_research_response(response, expected=expected, binding=binding)
        response["proposal"]["research_provenance"] = {"stimulus_library_version": "1"}
        with self.assertRaises(ValueError):
            rs.validate_research_response(response, expected=expected, binding=binding)

    def test_research_disclosure_commit_failure_prevents_transport(self):
        active = condition()
        binding = self.binding(active)
        transport = ResearchEcho()
        provider = self.provider(transport, lambda _record, _time: (_ for _ in ()).throw(OSError("disk")),
                                 binding)
        self.assertFalse(provider.begin(base_plan=base_plan(), live_state=self.observation(provider),
                                        condition=active, scopes={"message": True, "delivery": False}))
        self.assertEqual(transport.calls, 0)
        self.assertIsNone(provider._pending)
        self.assertTrue(any(event.validation_code == "disclosure_commit_failed"
                            for event in provider.drain_events()))

    def test_research_both_and_delivery_only_scopes(self):
        cases = (
            (condition(message=True, delivery=True),
             {"message_stimulus_id": "m2", "delivery_stimulus_id": "d2"},
             raw_binding(self.snapshot, baseline_delivery=None), "m2", "d2",
             "external.test", "external.test"),
            (condition(message=False, delivery=True),
             {"delivery_stimulus_id": "d2"},
             raw_binding(self.snapshot, baseline_message="m1", baseline_delivery=None),
             "m1", "d2", "research_binding", "external.test"),
        )
        for active, selection, raw, mid, did, msource, dsource in cases:
            with self.subTest(selection=selection):
                binding = self.binding(active=active, raw=raw)
                provider = self.provider(ResearchEcho(proposal=selection),
                                         lambda _record, _time: True, binding)
                self.assertTrue(provider.begin(
                    base_plan=base_plan(), live_state=self.observation(provider),
                    condition=active, scopes=dict(binding.scopes)))
                completion = self.wait_completion(provider, active)
                manager = wd.WarningDecisionManager()
                manager.register_provider("external.test", provider)
                plan = manager.complete_external(completion, active)
                self.assertEqual(plan["provenance"]["message_stimulus_id"], mid)
                self.assertEqual(plan["provenance"]["delivery_stimulus_id"], did)
                self.assertEqual(plan["provenance"]["message_source"], msource)
                self.assertEqual(plan["provenance"]["delivery_source"], dsource)

    def test_research_post_response_resolution_failure_is_typed(self):
        active = condition()
        binding = self.binding(active)
        provider = self.provider(ResearchEcho(), lambda _record, _time: True, binding)
        manager = condition_manager_module.ConditionManager()
        manager.register_provider("external.test", provider)
        self.assertTrue(manager.set_active(active)[0])
        provider.activate_trial()
        self.assertTrue(provider.begin(base_plan=base_plan(), live_state=self.observation(provider),
                                       condition=active, scopes={"message": True, "delivery": False}))
        completion = self.wait_completion(provider, active)
        with mock.patch.object(wd, "resolve_stimuli_to_plan", side_effect=ValueError("asset changed")):
            with self.assertRaises(ValueError):
                manager.complete_external(completion)
        self.assertIsNone(manager.last_warning_plan)
        self.assertIsNone(manager.decision_manager.last_plan)
        self.assertTrue(any(event.event_type == "resolution_rejected" and
                            event.validation_code == "local_resolution_failed"
                            for event in provider.drain_events()))


if __name__ == "__main__":
    unittest.main()
