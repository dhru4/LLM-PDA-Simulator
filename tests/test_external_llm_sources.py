import copy
import unittest

from _bootstrap import import_pure

c = import_pure("external_llm_contracts")
s = import_pure("external_llm_sources")
prep = import_pure("personalization_context")


def context():
    perception = {
        "ego": {"lane": "center", "position_m": {"x": 0.0, "z": 10.0},
                "heading_deg": 1.0, "speed_mps": 12.0,
                "longitudinal_speed_mps": 12.0, "lateral_speed_mps": 0.0,
                "motion_valid": True},
        "road": {"status": "on_road", "distance_to_end_m": 490.0},
        "primary_front_hazard": {"vehicle_id": "front", "lane": "center", "gap_m": 20.0,
                                 "closing_speed_mps": 0.0, "ttc_s": None},
        "traffic": [{"id": "front", "relative_longitudinal_position_m": 24.5,
                     "speed_mps": 12.0, "motion_valid": True}],
        "lane_context": {
            lane: {f"{relation}_{metric}": None
                   for relation in ("front", "rear")
                   for metric in ("gap_m", "closing_speed_mps", "ttc_s")}
            for lane in ("left", "center", "right")
        },
    }
    return c.ObservationContext.create(
        simulation_time_s=2.0, live_state_sequence=7, epoch=4, trial_token="trial",
        perception=perception,
        automation={"active": True, "authority_source": "automation", "authority_epoch": 4},
        trial={"state": "TOR", "last_event": "tor", "events_fired": ["tor"]},
        runtime={"runtime_mode": "PARTICIPANT"},
    )


class FutureSource:
    descriptor = c.DataSourceDescriptor("future.heart.v1", "heart_schema_v1", ("quality", "bpm"))

    def collect(self, observation_context):
        return c.ObservationSample.create(
            self.descriptor, observation_context.simulation_time_s,
            observation_context.live_state_sequence, {"quality": "good", "bpm": 72},
        )


class ExternalLLMSourceTests(unittest.TestCase):
    def test_preparation_sources_are_explicit_selected_and_pretrial_origin(self):
        profile = prep.load_personalization_context({
            "schema": prep.PERSONALIZATION_SCHEMA,
            "profile_category_id": "category_A", "preferred_modality": "visual",
        })
        scenario = import_pure("scenario_model").deep_copy_defaults()
        projected = prep.project_scenario_preparation(scenario)
        profile_input = profile.source_values()
        observation = c.ObservationContext.create(
            simulation_time_s=9.0, live_state_sequence=42, epoch=1,
            trial_token="opaque", perception={}, automation={}, trial={}, runtime={},
            personalization=profile_input, scenario_preparation=projected.source_values(),
        )
        profile_input["profile_category_id"] = "category_B"
        selection = (
            s.SourceSelection("prep.personalization.v1", ("profile_category_id", "digest")),
            s.SourceSelection("prep.scenario.v1", ("scenario_digest",)),
        )
        samples = s.default_registry().collect(observation, selection)
        self.assertEqual(samples["prep.personalization.v1"].simulation_time_s, 0.0)
        self.assertEqual(samples["prep.personalization.v1"].source_sequence, 0)
        request = s.build_request(metadata={"request_id": "opaque"}, base_plan={},
                                  scopes={}, samples=samples).to_dict()
        self.assertEqual(request["observations"]["prep.personalization.v1"]["values"],
                         {"profile_category_id": "category_A", "digest": profile.digest})
        self.assertNotIn("preferred_modality", str(request))
        self.assertNotIn("participant_id", str(request))
        self.assertNotIn("session_id", str(request))
        with self.assertRaises(ValueError):
            s.default_registry().collect(context(), (selection[0],))

    def test_selection_normalizes_and_rejects_unknown_or_duplicate(self):
        raw = {s.SELECTION_EXTENSION_KEY: {
            "schema": c.SELECTION_SCHEMA,
            "sources": [{"source_id": "sim.ego.v1", "fields": ["speed_mps", "lane"]}],
        }}
        selected = s.parse_selection(raw)
        self.assertEqual(selected[0].fields, ("lane", "speed_mps"))
        registry = s.default_registry()
        registry.validate_selection(selected)
        bad = copy.deepcopy(raw)
        bad[s.SELECTION_EXTENSION_KEY]["sources"][0]["fields"] = ["unknown"]
        with self.assertRaises(ValueError):
            registry.validate_selection(s.parse_selection(bad))
        duplicate = copy.deepcopy(raw)
        duplicate[s.SELECTION_EXTENSION_KEY]["sources"] *= 2
        with self.assertRaises(ValueError):
            s.parse_selection(duplicate)

    def test_initial_adapters_map_exact_snapshot_and_preserve_null_ttc(self):
        registry = s.default_registry()
        selection = (
            s.SourceSelection("sim.ego.v1", ("lane", "speed_mps")),
            s.SourceSelection("sim.front_vehicle.v1", ("available", "gap_m", "ttc_s")),
            s.SourceSelection("sim.automation.v1", ("active", "runtime_mode")),
            s.SourceSelection("sim.takeover.v1", ("trial_state", "events_fired")),
            s.SourceSelection("sim.road.v1", ("status", "distance_to_end_m")),
            s.SourceSelection("sim.lane_context.v1", ("center_front_ttc_s",)),
        )
        samples = registry.collect(context(), selection)
        self.assertEqual(samples["sim.ego.v1"].values["speed_mps"], 12.0)
        self.assertIsNone(samples["sim.front_vehicle.v1"].values["ttc_s"])
        self.assertEqual(samples["sim.takeover.v1"].values["trial_state"], "TOR")
        self.assertEqual(samples["sim.road.v1"].values["status"], "on_road")

    def test_future_source_requires_no_registry_builder_or_connector_change(self):
        registry = s.DataSourceRegistry()
        registry.register(FutureSource())
        selection = (s.SourceSelection("future.heart.v1", ("bpm",)),)
        samples = registry.collect(context(), selection)
        request = s.build_request(
            metadata={"request_id": "r"},
            base_plan={"enabled": True, "message": {}, "modalities": {}},
            scopes={"delivery": False, "message": True}, samples=samples,
        ).to_dict()
        self.assertEqual(request["observations"]["future.heart.v1"]["values"], {"bpm": 72})

    def test_unavailable_selected_source_fails_closed_without_mutating_snapshot(self):
        original = context()
        before = original.perception
        broken = c.ObservationContext.create(
            simulation_time_s=2, live_state_sequence=1, epoch=1, trial_token="t",
            perception={}, automation={}, trial={}, runtime={},
        )
        with self.assertRaises(ValueError):
            s.default_registry().collect(
                broken, (s.SourceSelection("sim.ego.v1", ("speed_mps",)),)
            )
        self.assertEqual(original.perception, before)


if __name__ == "__main__":
    unittest.main()
