import unittest
from _bootstrap import import_pure

m = import_pure("scenario_model")


class ScenarioModelTests(unittest.TestCase):
    def test_old_scenario_without_events_does_not_silently_enable_events(self):
        old = {
            "scenario_name": "old",
            "ego_reference_speed_mps": 8.0,
            "traffic": {},
            "hmi": {"enabled": True},
        }
        result = m.normalize_scenario(old)
        self.assertEqual(result["schema"], "llm_pda_scenario_v2")
        self.assertTrue(all(not e["enabled"] for e in result["events"]))
        self.assertNotIn("hmi", result)

    def test_safe_filename(self):
        self.assertEqual(m.safe_filename("Lead Brake / TTC 5"), "Lead_Brake_TTC_5")

    def test_lane_centers_are_stable(self):
        self.assertEqual(m.LANE_X_M, {"left": -3.5, "center": 0.0, "right": 3.5})


if __name__ == "__main__":
    unittest.main()
