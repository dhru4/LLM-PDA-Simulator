import copy
import unittest

from _bootstrap import import_pure

p = import_pure("personalization_context")
s = import_pure("scenario_model")


class PersonalizationContextTests(unittest.TestCase):
    def test_canonical_digest_and_defensive_freeze(self):
        raw = {"schema": p.PERSONALIZATION_SCHEMA, "profile_category_id": "category_A",
               "visual_availability": "limited", "workload_category": "unspecified"}
        frozen = p.load_personalization_context(raw)
        self.assertEqual(frozen.digest, p.load_personalization_context(dict(reversed(list(raw.items())))).digest)
        raw["profile_category_id"] = "category_B"
        values = frozen.values()
        values["profile_category_id"] = "category_C"
        self.assertEqual(frozen.values()["profile_category_id"], "category_A")
        absent = p.load_personalization_context({
            "schema": p.PERSONALIZATION_SCHEMA, "profile_category_id": "category_A"})
        unspecified = p.load_personalization_context({
            "schema": p.PERSONALIZATION_SCHEMA, "profile_category_id": "category_A",
            "workload_category": "unspecified"})
        self.assertNotEqual(absent.digest, unspecified.digest)
        self.assertNotIn("workload_category", absent.values())

    def test_strict_schema_and_no_identity_or_prose(self):
        base = {"schema": p.PERSONALIZATION_SCHEMA, "profile_category_id": "category_A"}
        bad = [
            {**base, "participant_id": "P001"}, {**base, "session_id": "S001"},
            {**base, "notes": "private"}, {**base, "profile_category_id": "driver 1"},
            {**base, "profile_category_id": "é"}, {**base, "profile_category_id": "A" * 65},
            {**base, "visual_availability": "unknown"},
            {**base, "visual_availability": {"nested": "data"}},
            {**base, "schema": "future"},
        ]
        for item in bad:
            with self.subTest(item=item), self.assertRaises(ValueError):
                p.load_personalization_context(item)

    def test_scenario_projection_is_pretrial_and_minimal(self):
        scenario = s.deep_copy_defaults()
        scenario["events"][0]["description"] = "FREE TEXT CANARY"
        original = copy.deepcopy(scenario)
        frozen = p.project_scenario_preparation(scenario)
        self.assertEqual(scenario, original)
        self.assertEqual(len(frozen.values()["planned_hazards"]), 1)
        self.assertNotIn("FREE TEXT CANARY", str(frozen.values()))
        self.assertNotIn("tor", str(frozen.values()["planned_hazards"]))
        self.assertEqual(frozen.digest, p.project_scenario_preparation(dict(reversed(list(scenario.items())))).digest)
        scenario["scenario_name"] = "Unsafe Person Name"
        self.assertNotIn("scenario_name", p.project_scenario_preparation(scenario).values())
        scenario["random_seed"] = "legacy-seed"
        self.assertNotIn("random_seed", p.project_scenario_preparation(scenario).values())
        scenario["events"][0]["action"]["target_speed_mps"] = float("nan")
        with self.assertRaises(ValueError):
            p.project_scenario_preparation(scenario)


if __name__ == "__main__":
    unittest.main()
