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

    def test_traffic_registry_and_new_default_are_explicit(self):
        prior_names = {
            "CenterFrontVehicle", "LeftFrontVehicle", "LeftRearVehicle",
            "RightFrontVehicle", "RightRearVehicle",
        }
        self.assertEqual(set(m.TRAFFIC_PATHS), prior_names | {"CenterRearVehicle"})
        self.assertEqual(len(m.TRAFFIC_PATHS), 6)
        self.assertEqual(
            m.TRAFFIC_PATHS["CenterRearVehicle"],
            "/World/DrivingDemo/CenterRearVehicle",
        )
        self.assertEqual(
            m.DEFAULTS["traffic"]["CenterRearVehicle"],
            {
                "enabled": True,
                "lane": "center",
                "relation": "rear",
                "placement_mode": "Gap",
                "placement_value": 19.8,
                "speed_mps": 8.0,
            },
        )
        self.assertEqual(-(19.8 + m.VEHICLE_LENGTH_M), -24.0)

    def test_legacy_traffic_omission_disables_only_new_actor(self):
        raw = {
            "traffic": {
                name: dict(cfg)
                for name, cfg in m.DEFAULTS["traffic"].items()
                if name != "CenterRearVehicle"
            },
            "events": m.DEFAULT_EVENTS,
        }
        normalized = m.normalize_scenario(raw)
        self.assertFalse(normalized["traffic"]["CenterRearVehicle"]["enabled"])
        for name in raw["traffic"]:
            self.assertEqual(normalized["traffic"][name], m.DEFAULTS["traffic"][name])
        self.assertEqual(normalized["events"], m.DEFAULT_EVENTS)

    def test_explicit_new_baseline_keeps_new_actor_enabled(self):
        normalized = m.normalize_scenario(m.DEFAULTS)
        self.assertTrue(normalized["traffic"]["CenterRearVehicle"]["enabled"])
        self.assertEqual(normalized["events"], m.DEFAULT_EVENTS)


if __name__ == "__main__":
    unittest.main()
