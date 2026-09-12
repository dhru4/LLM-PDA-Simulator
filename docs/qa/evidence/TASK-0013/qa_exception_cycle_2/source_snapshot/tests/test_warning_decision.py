import unittest
from _bootstrap import import_pure

cm = import_pure("condition_model")
wd = import_pure("warning_decision")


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


if __name__ == "__main__":
    unittest.main()
