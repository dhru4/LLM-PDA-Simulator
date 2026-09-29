from __future__ import annotations

import copy
import json
from pathlib import Path
import tempfile
import unittest
from unittest import mock

try:
    from _bootstrap import ROOT, import_pure
except ModuleNotFoundError:
    from tests._bootstrap import ROOT, import_pure


configuration = import_pure("experiment_configuration")
control = import_pure("researcher_control")
scenario_model = import_pure("scenario_model")
external_binding = import_pure("researcher_external_llm")
external_sources = import_pure("external_llm_sources")
CONDITION_DIR = ROOT / "conditions"


def complete_scenario(seed=9_223_372_036_854_775_000):
    baseline = scenario_model.normalize_scenario(scenario_model.DEFAULTS)
    baseline["random_seed"] = seed
    ego = {
        "start_z_m": 11.5,
        "target_lane": "left",
        "target_speed_mps": 14.25,
        "automated_on_run": False,
        "lane_hold_enabled": False,
    }
    traffic = {
        "CenterFrontVehicle": {
            "enabled": True, "lane": "center", "relation": "front",
            "placement_mode": "Gap", "placement_value": 18.0, "speed_mps": 7.0,
        },
        "CenterRearVehicle": {
            "enabled": False, "lane": "center", "relation": "rear",
            "placement_mode": "Gap", "placement_value": 21.0, "speed_mps": 16.0,
        },
        "LeftFrontVehicle": {
            "enabled": True, "lane": "left", "relation": "front",
            "placement_mode": "TTC", "placement_value": 3.5, "speed_mps": 8.0,
        },
        "LeftRearVehicle": {
            "enabled": True, "lane": "left", "relation": "rear",
            "placement_mode": "TTC", "placement_value": 4.25, "speed_mps": 18.0,
        },
        "RightFrontVehicle": {
            "enabled": True, "lane": "right", "relation": "front",
            "placement_mode": "Absolute Z", "placement_value": 70.0, "speed_mps": 9.0,
        },
        "RightRearVehicle": {
            "enabled": True, "lane": "right", "relation": "rear",
            "placement_mode": "Absolute Z", "placement_value": -35.0, "speed_mps": 17.0,
        },
    }
    return control.map_researcher_scenario(
        baseline,
        ego=ego,
        traffic=traffic,
        hazard={
            "enabled": True,
            "trigger_type": "front_ttc_below",
            "trigger_value": 6.5,
            "target": "RightFrontVehicle",
            "target_speed_mps": 2.25,
            "rate_mps2": 3.75,
        },
        tor={
            "enabled": False,
            "trigger_type": "time",
            "trigger_value": 9.5,
            "release_automation": False,
        },
        trial_end={"enabled": False, "delay_s": 16.0},
    )


def payload_for(signature=(True, True, False), seed=9_223_372_036_854_775_000):
    condition = control.resolve_saved_condition(*signature, condition_dir=CONDITION_DIR)
    return configuration.build_configuration(
        complete_scenario(seed), condition, condition_dir=CONDITION_DIR
    )


class RoundTripTests(unittest.TestCase):
    def test_round_trip_preserves_every_researcher_control_and_seed(self):
        expected_controls = control.extract_researcher_scenario_controls(
            complete_scenario()
        )
        supported = (
            (False, False, False),
            (True, False, False),
            (False, True, False),
            (True, True, False),
            (False, False, True),
        )
        for signature in supported:
            with self.subTest(signature=signature):
                payload = payload_for(signature)
                encoded = configuration.canonical_json(
                    payload, condition_dir=CONDITION_DIR
                )
                decoded = configuration.decode_configuration(encoded)
                validated = configuration.validate_configuration(
                    decoded, condition_dir=CONDITION_DIR
                )
                materialized = configuration.materialize_scenario(
                    validated, condition_dir=CONDITION_DIR
                )
                self.assertEqual(
                    control.extract_researcher_scenario_controls(materialized),
                    expected_controls,
                )
                self.assertEqual(
                    tuple(validated["condition"]["selection"].values()), signature
                )
                installed = control.resolve_saved_condition(
                    *signature, condition_dir=CONDITION_DIR
                )
                self.assertEqual(validated["condition"]["snapshot"], installed)
                self.assertEqual(validated["condition"]["condition_id"], installed["condition_id"])

        text = configuration.canonical_json(payload_for(), condition_dir=CONDITION_DIR)
        for forbidden in (
            "participant_id", "session_id", "trial_number", "logger",
            "last_warning", "output_path", "manager", "callback",
        ):
            self.assertNotIn(forbidden, text)

    def test_canonical_json_is_stable_utf8_sorted_and_single_newline(self):
        payload = payload_for()
        first = configuration.canonical_json(payload, condition_dir=CONDITION_DIR)
        reordered = {key: payload[key] for key in reversed(tuple(payload))}
        second = configuration.canonical_json(reordered, condition_dir=CONDITION_DIR)
        self.assertEqual(first, second)
        self.assertTrue(first.endswith("\n"))
        self.assertFalse(first.endswith("\n\n"))
        self.assertTrue(first.startswith("{\n  "))
        self.assertEqual(first.encode("utf-8").decode("utf-8"), first)
        self.assertLess(first.index('"condition"'), first.index('"fixed_scene"'))

    def test_v2_round_trip_preserves_settings_fields_and_authorization_without_secrets(self):
        installed = control.resolve_saved_condition(
            True, True, False, condition_dir=CONDITION_DIR
        )
        binding = external_binding.ResearcherExternalLLMBinding(
            external_sources.default_registry().descriptors()
        )
        condition = binding.apply_condition(
            installed,
            selected_fields=(
                "sim.ego.v1.speed_mps",
                "sim.automation.v1.active",
                "sim.ego.v1.lane",
                "prep.personalization.v1.profile_category_id",
                "prep.scenario.v1.scenario_digest",
            ),
            personalize_message=True,
            personalize_delivery=False,
        )
        settings = {
            "enabled": True,
            "endpoint": "https://gateway.invalid/decision",
            "model": "approved-deployment",
            "timeout_s": 3.0,
            "minimum_interval_s": 2.0,
        }
        payload = configuration.build_configuration(
            complete_scenario(), condition,
            condition_dir=CONDITION_DIR, external_llm=settings,
        )
        self.assertEqual(payload["schema"], configuration.SCHEMA_V2)
        self.assertEqual(payload["version"], configuration.VERSION_V2)
        materialized = configuration.materialize_condition(
            payload, condition_dir=CONDITION_DIR
        )
        self.assertEqual(materialized, condition)
        self.assertEqual(payload["external_llm"], settings)
        selected = external_sources.parse_selection(materialized["extensions"])
        self.assertEqual(selected, (
            external_sources.SourceSelection(
                "prep.personalization.v1", ("profile_category_id",)
            ),
            external_sources.SourceSelection(
                "prep.scenario.v1", ("scenario_digest",)
            ),
            external_sources.SourceSelection("sim.automation.v1", ("active",)),
            external_sources.SourceSelection(
                "sim.ego.v1", ("lane", "speed_mps")
            ),
        ))
        text = configuration.canonical_json(
            payload, condition_dir=CONDITION_DIR
        )
        for forbidden in (
            "credential_ref", "Authorization", "api_key", "CANARY",
            "connector_id", "config_digest",
        ):
            self.assertNotIn(forbidden, text)
        self.assertNotIn('"provider_id"', text)

    def test_v2_requires_explicit_authorization_when_operationally_enabled(self):
        installed = control.resolve_saved_condition(
            False, False, False, condition_dir=CONDITION_DIR
        )
        binding = external_binding.ResearcherExternalLLMBinding(
            external_sources.default_registry().descriptors()
        )
        condition = binding.apply_condition(
            installed,
            selected_fields=("sim.ego.v1.speed_mps",),
            personalize_message=False,
            personalize_delivery=False,
        )
        with self.assertRaisesRegex(ValueError, "authorization is incomplete"):
            configuration.build_configuration(
                complete_scenario(), condition, condition_dir=CONDITION_DIR,
                external_llm={
                    "enabled": True,
                    "endpoint": "https://gateway.invalid/decision",
                    "model": "deployment",
                    "timeout_s": 2.0,
                    "minimum_interval_s": 1.0,
                },
            )


class StrictValidationTests(unittest.TestCase):
    def assertInvalid(self, mutate, pattern=None):
        value = copy.deepcopy(payload_for())
        mutate(value)
        context = (
            self.assertRaisesRegex(ValueError, pattern)
            if pattern
            else self.assertRaises(ValueError)
        )
        with context:
            configuration.validate_configuration(value, condition_dir=CONDITION_DIR)

    def test_decoder_rejects_malformed_duplicate_constants_bom_and_non_object(self):
        for text, pattern in (
            ("{bad", "malformed"),
            ('{"schema": 1, "schema": 2}', "Duplicate JSON key"),
            ('{"value": NaN}', "Non-standard JSON constant"),
            ("\ufeff{}", "without a BOM"),
            ("[]", "root must be"),
        ):
            with self.subTest(text=text):
                with self.assertRaisesRegex(ValueError, pattern):
                    configuration.decode_configuration(text)

    def test_exact_keys_schema_version_scene_and_types(self):
        cases = (
            (lambda p: p.pop("condition"), "missing condition"),
            (lambda p: p.__setitem__("extra", 1), "unknown extra"),
            (lambda p: p.__setitem__("version", 2), "schema/version"),
            (lambda p: p.__setitem__("version", True), "schema/version"),
            (lambda p: p.__setitem__("simulator_version", "9"), "simulator version"),
            (lambda p: p.__setitem__("fixed_scene", "other.usda"), "fixed scene"),
            (lambda p: p["scenario"]["ego"].__setitem__("unexpected", 1), "unknown unexpected"),
            (lambda p: p["scenario"]["ego"].__setitem__("automated_on_run", 1), "JSON boolean"),
            (lambda p: p["scenario"]["ego"].__setitem__("target_speed_mps", True), "finite JSON number"),
        )
        for mutation, pattern in cases:
            with self.subTest(pattern=pattern):
                self.assertInvalid(mutation, pattern)

    def test_seed_enum_actor_range_ttc_and_overlap_fail_closed(self):
        mutations = (
            (lambda p: p["scenario"].__setitem__("random_seed", True), "JSON integer"),
            (lambda p: p["scenario"].__setitem__("random_seed", -1), "between"),
            (lambda p: p["scenario"].__setitem__("random_seed", 2**63), "between"),
            (lambda p: p["scenario"]["ego"].__setitem__("target_lane", "middle"), "ego lane"),
            (lambda p: p["scenario"]["traffic"].pop("CenterRearVehicle"), "fixed six actors"),
            (lambda p: p["scenario"]["traffic"].__setitem__("Unknown", {}), "fixed six actors"),
            (lambda p: p["scenario"]["traffic"]["CenterFrontVehicle"].__setitem__("speed_mps", -1), "at least"),
            (lambda p: p["scenario"]["hazard"].__setitem__("rate_mps2", 0), "greater than zero"),
            (lambda p: p["scenario"]["trial_end"].__setitem__("delay_s", 0), "greater than zero"),
        )
        for mutation, pattern in mutations:
            with self.subTest(pattern=pattern):
                self.assertInvalid(mutation, pattern)

        self.assertInvalid(
            lambda p: p["scenario"]["traffic"]["LeftFrontVehicle"].__setitem__(
                "speed_mps", p["scenario"]["ego"]["target_speed_mps"]
            ),
            "not closing",
        )

        def overlap(payload):
            first = payload["scenario"]["traffic"]["RightFrontVehicle"]
            second = payload["scenario"]["traffic"]["RightRearVehicle"]
            second.update(first)

        self.assertInvalid(overlap, "overlaps")

        dormant_invalid = payload_for()
        dormant_invalid["scenario"]["traffic"]["CenterRearVehicle"]["enabled"] = False
        dormant_invalid["scenario"]["traffic"]["CenterRearVehicle"]["speed_mps"] = -1
        with self.assertRaises(ValueError):
            configuration.validate_configuration(
                dormant_invalid, condition_dir=CONDITION_DIR
            )

        disabled_target = payload_for()
        disabled_target["scenario"]["traffic"]["RightFrontVehicle"]["enabled"] = False
        configuration.validate_configuration(
            disabled_target, condition_dir=CONDITION_DIR
        )
        for seed in (0, 2**63 - 1):
            endpoint = payload_for(seed=seed)
            self.assertEqual(
                configuration.validate_configuration(
                    endpoint, condition_dir=CONDITION_DIR
                )["scenario"]["random_seed"],
                seed,
            )

    def test_condition_boundary_requires_supported_exact_installed_snapshot(self):
        self.assertInvalid(
            lambda p: p["condition"]["selection"].update(
                {"visual": True, "audio": False, "tactile": True}
            ),
            "No exact installed saved Condition",
        )
        self.assertInvalid(
            lambda p: p["condition"].__setitem__("condition_id", "wrong"),
            "Condition ID mismatch",
        )
        self.assertInvalid(
            lambda p: p["condition"]["snapshot"].__setitem__("label", "edited"),
            "does not exactly match",
        )

    def test_nonfinite_numbers_and_invalid_local_paths_are_rejected(self):
        self.assertInvalid(
            lambda p: p["scenario"]["hazard"].__setitem__("trigger_value", float("inf")),
            "finite",
        )
        for value in ("omniverse://server/file.json", "file.txt", ""):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    configuration.local_json_path(value)
        path = configuration.local_json_path("new_config", append_missing=True)
        self.assertEqual(path.suffix, ".json")


class FileSemanticsTests(unittest.TestCase):
    def test_save_as_load_modify_save_as_preserves_source_and_save_replaces_associated(self):
        payload = payload_for(seed=1001)
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            source = configuration.save_configuration_as(
                root / "source", payload, condition_dir=CONDITION_DIR
            )
            source_bytes = source.read_bytes()
            loaded = configuration.load_configuration(source, condition_dir=CONDITION_DIR)
            loaded["scenario"]["random_seed"] = 2002
            fork = configuration.save_configuration_as(
                root / "fork.json", loaded, condition_dir=CONDITION_DIR
            )
            self.assertEqual(source.read_bytes(), source_bytes)
            self.assertNotEqual(fork.read_bytes(), source_bytes)
            with self.assertRaisesRegex(ValueError, "already exists"):
                configuration.save_configuration_as(
                    fork, loaded, condition_dir=CONDITION_DIR
                )
            loaded["scenario"]["random_seed"] = 3003
            configuration.save_configuration(
                fork, loaded, condition_dir=CONDITION_DIR
            )
            self.assertEqual(
                configuration.load_configuration(
                    fork, condition_dir=CONDITION_DIR
                )["scenario"]["random_seed"],
                3003,
            )
            self.assertEqual(source.read_bytes(), source_bytes)
            self.assertEqual(list(root.glob("*.tmp")), [])

    def test_validation_precedes_file_creation_and_atomic_failure_cleans_temp(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            invalid = payload_for()
            invalid["scenario"]["random_seed"] = -1
            target = root / "invalid.json"
            with self.assertRaises(ValueError):
                configuration.save_configuration_as(
                    target, invalid, condition_dir=CONDITION_DIR
                )
            self.assertFalse(target.exists())

            target.write_text("original", encoding="utf-8")
            with mock.patch.object(configuration.os, "replace", side_effect=OSError("blocked")):
                with self.assertRaisesRegex(ValueError, "could not be saved"):
                    configuration.save_configuration(
                        target, payload_for(), condition_dir=CONDITION_DIR
                    )
            self.assertEqual(target.read_text(encoding="utf-8"), "original")
            self.assertEqual(list(root.glob(".*.tmp")), [])

            partial = root / "partial.json"
            with mock.patch.object(
                configuration, "_flush_and_sync", side_effect=OSError("disk full")
            ):
                with self.assertRaisesRegex(ValueError, "could not be created"):
                    configuration.save_configuration_as(
                        partial, payload_for(), condition_dir=CONDITION_DIR
                    )
            self.assertFalse(partial.exists())


class PurityTests(unittest.TestCase):
    def test_module_has_no_omniverse_runtime_imports(self):
        source = (
            ROOT
            / "extension"
            / "llm_pda.simulator"
            / "llm_pda_simulator"
            / "experiment_configuration.py"
        ).read_text(encoding="utf-8")
        for name in ("import omni", "import pxr", "import carb"):
            self.assertNotIn(name, source)


if __name__ == "__main__":
    unittest.main()
