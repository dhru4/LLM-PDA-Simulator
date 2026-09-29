import json
from pathlib import Path
import tempfile
import threading
import time
import unittest

from _bootstrap import import_pure

c = import_pure("external_llm_contracts")
cm = import_pure("condition_model")
p = import_pure("external_llm_provider")
conn = import_pure("external_llm_connector")
wd = import_pure("warning_decision")


class Clock:
    def __init__(self):
        self.value = 10.0
    def __call__(self):
        return self.value
    def advance(self, amount):
        self.value += amount


class Secret:
    def resolve(self, _reference):
        return "CANARY-CREDENTIAL"


class EchoConnector:
    def __init__(self, *, block=False, mutate=None, proposal=None):
        self.calls = 0
        self.closed = 0
        self.started = threading.Event()
        self.release = threading.Event()
        if not block:
            self.release.set()
        self.mutate = mutate
        self.proposal = proposal or {"message": {"text": "VALIDATED"},
                                     "provider_metadata": {"finish_reason": "fixture"}}
        self.last_request = None

    def request(self, request_bytes, **_kwargs):
        self.calls += 1
        self.last_request = json.loads(request_bytes.decode("utf-8"))
        self.started.set()
        self.release.wait(2.0)
        metadata = self.last_request["metadata"]
        response = {
            "schema": c.RESPONSE_SCHEMA,
            "request_id": metadata["request_id"], "correlation_id": metadata["correlation_id"],
            "epoch": metadata["epoch"], "trial_token": metadata["trial_token"],
            "provider_id": metadata["provider_id"], "connector_id": metadata["connector_id"],
            "model": metadata["model"], "config_digest": metadata["config_digest"],
            "condition_digest": metadata["condition_digest"],
            "selection_digest": metadata["selection_digest"], "proposal": self.proposal,
        }
        if self.mutate:
            self.mutate(response)
        return c.ConnectorResult(True, json.dumps(response).encode("utf-8"), status_code=200)

    def close(self):
        self.closed += 1
        self.release.set()


def raw_config(**updates):
    value = {
        "schema": conn.CONFIG_SCHEMA, "provider_id": "external.test",
        "connector_id": "fixture-v1", "endpoint": "https://gateway.invalid/decision",
        "model": "approved-fixture", "timeout_s": 0.1, "minimum_interval_s": 0.001,
        "max_request_bytes": 16384, "max_response_bytes": 16384,
        "credential_ref": "env:CANARY_REF",
    }
    value.update(updates)
    return value


def condition(*, delivery=False, message=True):
    value = cm.deep_copy_default_condition()
    value["condition_id"] = "external-condition"
    value["decision"].update({
        "provider_id": "external.test", "personalize_delivery": delivery,
        "personalize_message": message,
    })
    value["extensions"]["llm_pda.external_context_v1"] = {
        "schema": c.SELECTION_SCHEMA,
        "sources": [{"source_id": "sim.ego.v1", "fields": ["lane", "speed_mps"]}],
    }
    return cm.normalize_condition(value)


def base_plan():
    return {
        "schema": wd.WARNING_PLAN_SCHEMA, "condition_id": "external-condition",
        "created_utc": "fixture", "simulation_time_s": 2.0, "source": "tor",
        "enabled": True, "message": {"enabled": True, "text": "FIXED"},
        "modalities": copy_modalities(),
        "provenance": {"decision_provider": "fixed", "delivery_source": "fixed",
                       "message_source": "fixed", "personalize_delivery": False,
                       "personalize_message": True},
    }


def copy_modalities():
    return json.loads(json.dumps(cm.DEFAULT_CONDITION["warning"]["modalities"]))


def observation(provider):
    return c.ObservationContext.create(
        simulation_time_s=2.0, live_state_sequence=5, epoch=provider.epoch,
        trial_token=provider.trial_token,
        perception={"ego": {"lane": "center", "position_m": {"x": 0.0, "z": 1.0},
                            "heading_deg": 0.0, "speed_mps": 12.0,
                            "longitudinal_speed_mps": 12.0, "lateral_speed_mps": 0.0,
                            "motion_valid": True}},
        automation={}, trial={}, runtime={},
    )


class ExternalLLMProviderTests(unittest.TestCase):
    def test_selected_missing_profile_rejects_without_transport(self):
        transport = EchoConnector()
        provider = self.make(transport)
        active = condition()
        active["extensions"]["llm_pda.external_context_v1"]["sources"] = [
            {"source_id": "prep.personalization.v1", "fields": ["profile_category_id"]}
        ]
        self.assertFalse(provider.begin(
            base_plan=base_plan(), live_state=observation(provider), condition=active,
            scopes={"delivery": False, "message": True},
        ))
        self.assertEqual(transport.calls, 0)
        self.assertTrue(any(record.event_type == "reject" and
                            record.validation_code == "selection_or_source"
                            for record in provider.drain_events()))

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.providers = []
        self.next_id = 0

    def tearDown(self):
        for provider in reversed(self.providers):
            if provider.worker_alive:
                provider.shutdown()
        self.temp.cleanup()

    def make(self, connector, clock=None, registry=None, **config_updates):
        def ids():
            self.next_id += 1
            return f"id{self.next_id}"
        provider = p.ExternalLLMProvider(
            raw_config(**config_updates), connector=connector, secret_provider=Secret(),
            registry=registry,
            monotonic=clock or time.monotonic, id_factory=ids,
            diagnostic_dir=Path(self.temp.name), shutdown_margin_s=0.2,
        )
        self.providers.append(provider)
        provider.activate_trial()
        return provider

    def wait_completion(self, provider, active_condition, timeout=1.0):
        end = time.monotonic() + timeout
        while time.monotonic() < end:
            result = provider.poll(
                current_condition=active_condition, current_epoch=provider.epoch,
                current_trial_token=provider.trial_token, simulation_time_s=2.1,
            )
            if result is not None or provider._pending is None:
                return result
            time.sleep(0.005)
        self.fail("provider completion did not drain")

    def test_nonblocking_valid_response_yields_typed_proposal_and_one_plan(self):
        transport = EchoConnector()
        provider = self.make(transport)
        active = condition(message=True)
        started = provider.begin(
            base_plan=base_plan(), live_state=observation(provider), condition=active,
            scopes={"delivery": False, "message": True},
        )
        self.assertTrue(started)
        completion = self.wait_completion(provider, active)
        self.assertIsInstance(completion.proposal, c.DecisionProposalV1)
        manager = wd.WarningDecisionManager()
        manager.register_provider("external.test", provider)
        plan = manager.complete_external(completion, active)
        self.assertEqual(plan["message"]["text"], "VALIDATED")
        self.assertEqual(plan["provenance"]["message_source"], "external.test")
        self.assertEqual(transport.calls, 1)
        request = transport.last_request
        self.assertEqual(set(request), {"schema", "metadata", "decision_context", "observations"})
        serialized = json.dumps(request)
        for forbidden in ("participant_id", "session_id", "gateway.invalid", "CANARY"):
            self.assertNotIn(forbidden, serialized)

    def test_delivery_only_response_changes_only_authorized_modalities(self):
        transport = EchoConnector(proposal={
            "modalities": {"tactile": {"enabled": True, "intensity": 0.25}}
        })
        provider = self.make(transport)
        active = condition(delivery=True, message=False)
        pending_plan = base_plan()
        pending_plan["provenance"].update({
            "personalize_delivery": True, "personalize_message": False,
        })
        provider.begin(
            base_plan=pending_plan, live_state=observation(provider), condition=active,
            scopes={"delivery": True, "message": False},
        )
        completion = self.wait_completion(provider, active)
        manager = wd.WarningDecisionManager()
        manager.register_provider("external.test", provider)
        plan = manager.complete_external(completion, active)
        self.assertEqual(plan["message"]["text"], "FIXED")
        self.assertEqual(plan["modalities"]["tactile"]["intensity"], 0.25)
        self.assertEqual(plan["provenance"]["delivery_source"], "external.test")
        self.assertEqual(plan["provenance"]["message_source"], "fixed")

    def test_wrong_correlation_command_and_unauthorized_scope_are_rejected(self):
        mutations = (
            lambda response: response.update(request_id="wrong"),
            lambda response: response["proposal"].update(world_command={"brake": 1}),
            lambda response: response["proposal"].update(modalities={"tactile": {"enabled": True}}),
        )
        for mutate in mutations:
            with self.subTest(mutate=mutate):
                provider = self.make(EchoConnector(mutate=mutate))
                active = condition(delivery=False, message=True)
                provider.begin(base_plan=base_plan(), live_state=observation(provider),
                               condition=active, scopes={"delivery": False, "message": True})
                self.assertIsNone(self.wait_completion(provider, active))
                self.assertTrue(any(event.event_type == "reject" for event in provider.drain_events()))
                provider.shutdown()

    def test_missing_scope_output_nonfinite_and_secret_echo_fail_closed(self):
        proposals = (
            {"provider_metadata": {"finish_reason": "no output"}},
            {"message": {"text": "OK"},
             "modalities": {"tactile": {"intensity": float("nan")}}},
            {"message": {"text": "CANARY-CREDENTIAL"}},
        )
        settings = (
            (False, True),
            (True, True),
            (False, True),
        )
        for proposal, (delivery, message) in zip(proposals, settings):
            with self.subTest(proposal=proposal):
                provider = self.make(EchoConnector(proposal=proposal))
                active = condition(delivery=delivery, message=message)
                provider.begin(
                    base_plan=base_plan(), live_state=observation(provider), condition=active,
                    scopes={"delivery": delivery, "message": message},
                )
                self.assertIsNone(self.wait_completion(provider, active))
                kinds = [event.event_type for event in provider.drain_events()]
                self.assertTrue("reject" in kinds or "error" in kinds)
                provider.shutdown()

    def test_required_scope_rejects_null_nonobject_and_empty_sections(self):
        cases = (
            ({"message": None}, False, True, "missing_message_scope_output"),
            ({"message": "not-an-object"}, False, True, "missing_message_scope_output"),
            ({"message": {}}, False, True, "missing_message_scope_output"),
            ({"modalities": None}, True, False, "missing_delivery_scope_output"),
            ({"modalities": []}, True, False, "missing_delivery_scope_output"),
            ({"modalities": {}}, True, False, "missing_delivery_scope_output"),
        )
        for proposal, delivery, message, expected_code in cases:
            with self.subTest(proposal=proposal):
                provider = self.make(EchoConnector(proposal=proposal))
                active = condition(delivery=delivery, message=message)
                provider.begin(
                    base_plan=base_plan(), live_state=observation(provider), condition=active,
                    scopes={"delivery": delivery, "message": message},
                )
                self.assertIsNone(self.wait_completion(provider, active))
                records = provider.drain_events()
                self.assertTrue(any(
                    item.event_type == "reject" and item.validation_code == expected_code
                    for item in records
                ))
                provider.shutdown()

    def test_one_inflight_rate_timeout_and_no_retry(self):
        clock = Clock()
        transport = EchoConnector(block=True)
        provider = self.make(transport, clock=clock, minimum_interval_s=1.0)
        active = condition()
        args = dict(base_plan=base_plan(), live_state=observation(provider), condition=active,
                    scopes={"delivery": False, "message": True})
        self.assertTrue(provider.begin(**args))
        self.assertFalse(provider.begin(**args))
        transport.started.wait(0.5)
        clock.advance(0.11)
        self.assertIsNone(provider.poll(current_condition=active, current_epoch=provider.epoch,
                                        current_trial_token=provider.trial_token, simulation_time_s=2.2))
        transport.release.set()
        self.assertIsNone(self.wait_completion(provider, active))
        self.assertEqual(transport.calls, 1)
        self.assertFalse(provider.begin(**args))
        kinds = [event.event_type for event in provider.drain_events()]
        self.assertIn("timeout", kinds)
        self.assertIn("stale", kinds)
        self.assertIn("throttle", kinds)

    def test_reset_invalidates_late_result_and_shutdown_joins(self):
        transport = EchoConnector(block=True)
        provider = self.make(transport)
        active = condition()
        provider.begin(base_plan=base_plan(), live_state=observation(provider), condition=active,
                       scopes={"delivery": False, "message": True})
        transport.started.wait(0.5)
        provider.invalidate("reset", 2.1)
        transport.release.set()
        end = time.monotonic() + 1.0
        while provider._pending is not None and time.monotonic() < end:
            provider.poll(current_condition=active, current_epoch=provider.epoch,
                          current_trial_token=provider.trial_token, simulation_time_s=2.2)
            time.sleep(0.005)
        self.assertIsNone(provider._pending)
        provider.shutdown(2.3)
        self.assertFalse(provider.worker_alive)
        self.assertGreaterEqual(transport.closed, 1)
        text = provider.diagnostic_path.read_text(encoding="utf-8")
        for forbidden in ("CANARY-CREDENTIAL", "gateway.invalid", "response_body", "participant_id"):
            self.assertNotIn(forbidden, text)

    def test_condition_validation_and_readiness_are_real(self):
        provider = self.make(EchoConnector())
        self.assertEqual(provider.validate_condition(condition()), [])
        broken = condition()
        broken["extensions"]["llm_pda.external_context_v1"]["sources"][0]["fields"] = ["unknown"]
        self.assertTrue(provider.validate_condition(broken))
        self.assertEqual(provider.readiness()["status"], "ready")

    def test_readiness_is_no_network_and_monitor_snapshots_are_redacted_defensive(self):
        transport = EchoConnector()
        provider = self.make(transport)
        self.assertEqual(provider.readiness()["status"], "ready")
        self.assertEqual(transport.calls, 0)
        active = condition()
        self.assertTrue(provider.begin(
            base_plan=base_plan(), live_state=observation(provider),
            condition=active, scopes={"delivery": False, "message": True},
        ))
        pending = provider.monitor_snapshot()
        self.assertEqual(pending["last_result"]["status"], "pending")
        self.assertEqual(pending["last_request"]["sequence"], 5)
        self.assertEqual(
            pending["last_request"]["observations"]["sim.ego.v1"]["values"],
            {"lane": "center", "speed_mps": 12.0},
        )
        serialized = json.dumps(pending, sort_keys=True)
        for forbidden in (
            "credential", "provider_id", "connector_id", "config_digest",
            "condition_digest", "selection_digest", "trial_token", "CANARY",
        ):
            self.assertNotIn(forbidden, serialized)
        pending["last_request"]["observations"]["sim.ego.v1"]["values"]["speed_mps"] = 99
        self.assertEqual(
            provider.monitor_snapshot()["last_request"]["observations"]
            ["sim.ego.v1"]["values"]["speed_mps"],
            12.0,
        )
        completion = self.wait_completion(provider, active)
        self.assertIsNotNone(completion)
        accepted = provider.monitor_snapshot()
        self.assertEqual(accepted["last_result"]["status"], "accepted")
        self.assertEqual(
            accepted["last_result"]["proposal"]["message"]["text"], "VALIDATED"
        )
        provider.invalidate("reset", 3.0)
        cleared = provider.monitor_snapshot()
        self.assertIsNone(cleared["last_request"])
        self.assertIsNone(cleared["last_result"])
        provider.shutdown(3.1)
        stopped = provider.monitor_snapshot()
        self.assertIsNone(stopped["last_request"])
        self.assertIsNone(stopped["last_result"])

    def test_source_exception_is_sanitized_and_never_submitted(self):
        class BadRegistry:
            def collect(self, *_args, **_kwargs):
                raise RuntimeError("CANARY raw source failure")
        transport = EchoConnector()
        provider = self.make(transport, registry=BadRegistry())
        active = condition()
        self.assertFalse(provider.begin(
            base_plan=base_plan(), live_state=observation(provider), condition=active,
            scopes={"delivery": False, "message": True},
        ))
        self.assertEqual(transport.calls, 0)
        records = provider.drain_events()
        self.assertTrue(any(
            item.event_type == "reject" and item.validation_code == "selection_or_source"
            for item in records
        ))
        self.assertNotIn("CANARY", json.dumps([item.to_dict() for item in records]))


if __name__ == "__main__":
    unittest.main()
