import unittest
from types import SimpleNamespace
try:
    from _bootstrap import import_pure
except ModuleNotFoundError:
    from tests._bootstrap import import_pure

cm = import_pure("condition_model")
wd = import_pure("warning_decision")
contracts = import_pure("external_llm_contracts")


class DummyProvider:
    def decide(self, base_plan, live_state, condition, scopes):
        return {
            "message": {"text": "PERSONALIZED"},
            "modalities": {
                "auditory_tone": {"enabled": True, "intensity": 0.25},
                "tactile": {"enabled": True, "intensity": 0.75},
            },
            "provider_metadata": {"test": True},
        }


class DummyAsyncProvider:
    def begin(self, **_kwargs):
        return True
    def poll(self, **_kwargs):
        return None


class WarningDecisionTests(unittest.TestCase):
    def test_fixed_plan_has_fixed_provenance(self):
        c = cm.deep_copy_default_condition()
        c["condition_id"] = "fixed_test"
        c["warning"]["enabled"] = True
        c["warning"]["message"]["text"] = "TAKE OVER"
        mgr = wd.WarningDecisionManager()
        plan = mgr.build_plan(c, {}, 3.5)
        self.assertEqual(plan["condition_id"], "fixed_test")
        self.assertEqual(plan["message"]["text"], "TAKE OVER")
        self.assertEqual(plan["provenance"]["decision_provider"], "fixed")

    def test_provider_scope_delivery_only_does_not_change_message(self):
        c = cm.deep_copy_default_condition()
        c["warning"]["enabled"] = True
        c["warning"]["message"]["text"] = "FIXED MESSAGE"
        c["decision"].update({
            "provider_id": "dummy",
            "personalize_delivery": True,
            "personalize_message": False,
        })
        mgr = wd.WarningDecisionManager()
        mgr.register_provider("dummy", DummyProvider())
        plan = mgr.build_plan(c, {"ego": {"speed_mps": 10}}, 5.0)
        self.assertEqual(plan["message"]["text"], "FIXED MESSAGE")
        self.assertEqual(plan["modalities"]["tactile"]["intensity"], 0.75)
        self.assertEqual(plan["provenance"]["delivery_source"], "dummy")
        self.assertEqual(plan["provenance"]["message_source"], "fixed")

    def test_provider_scope_message_only_does_not_change_delivery(self):
        c = cm.deep_copy_default_condition()
        original = c["warning"]["modalities"]["tactile"]["intensity"]
        c["decision"].update({
            "provider_id": "dummy",
            "personalize_delivery": False,
            "personalize_message": True,
        })
        mgr = wd.WarningDecisionManager()
        mgr.register_provider("dummy", DummyProvider())
        plan = mgr.build_plan(c, {}, 1.0)
        self.assertEqual(plan["message"]["text"], "PERSONALIZED")
        self.assertEqual(plan["modalities"]["tactile"]["intensity"], original)
        self.assertEqual(plan["provenance"]["message_source"], "dummy")

    def test_typed_external_completion_is_rechecked_and_creates_one_plan(self):
        condition = cm.deep_copy_default_condition()
        condition["condition_id"] = "external"
        condition["decision"].update({
            "provider_id": "external.test", "personalize_delivery": False,
            "personalize_message": True,
        })
        condition = cm.normalize_condition(condition)
        mgr = wd.WarningDecisionManager()
        mgr.register_provider("external.test", DummyAsyncProvider())
        base = mgr._base_plan(condition, 2.0, "tor")
        base["provenance"].update({"personalize_message": True})
        completion = SimpleNamespace(
            provider_id="external.test", base_plan=base, condition=condition,
            scopes={"delivery": False, "message": True},
            proposal=contracts.DecisionProposalV1.create(message={"text": "VALIDATED"}),
            correlation_id="corr", epoch=2,
            condition_digest=contracts.canonical_digest(condition),
        )
        plan = mgr.complete_external(completion, condition)
        self.assertEqual(plan["message"]["text"], "VALIDATED")
        self.assertEqual(plan["provenance"]["decision_provider"], "external.test")
        self.assertEqual(mgr.last_plan, plan)

    def test_external_completion_cannot_bypass_typed_gate(self):
        condition = cm.deep_copy_default_condition()
        condition["condition_id"] = "external"
        condition["decision"].update({"provider_id": "external.test", "personalize_message": True})
        condition = cm.normalize_condition(condition)
        mgr = wd.WarningDecisionManager()
        mgr.register_provider("external.test", DummyAsyncProvider())
        completion = SimpleNamespace(
            provider_id="external.test", proposal={"message": {"text": "BAD"}},
            condition_digest=contracts.canonical_digest(condition), scopes={"delivery": False, "message": True},
        )
        with self.assertRaises(RuntimeError):
            mgr.complete_external(completion, condition)


if __name__ == "__main__":
    unittest.main()
