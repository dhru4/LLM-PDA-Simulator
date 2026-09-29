"""Offline coexistence checks for the accepted fixed and external workflows."""
from __future__ import annotations

import copy
import json
from pathlib import Path
import sys
import tempfile
import types
import unittest
from unittest import mock

from _bootstrap import ROOT, import_pure
from tests.test_experiment_configuration import complete_scenario


configuration = import_pure("experiment_configuration")
control = import_pure("researcher_control")
contracts = import_pure("external_llm_contracts")
sources = import_pure("external_llm_sources")
preparation = import_pure("personalization_context")
logger_module = import_pure("experiment_logger")
CONDITION_DIR = ROOT / "conditions"


def editor_class():
    """Import the editor with inert Kit modules; these tests invoke no UI/Kit API."""
    omni = types.ModuleType("omni")
    omni.__path__ = []
    kit = types.ModuleType("omni.kit")
    kit.__path__ = []
    app = types.ModuleType("omni.kit.app")
    ui = types.ModuleType("omni.ui")
    usd = types.ModuleType("omni.usd")
    omni.kit, omni.ui, omni.usd = kit, ui, usd
    kit.app = app
    with mock.patch.dict(sys.modules, {
        "omni": omni, "omni.kit": kit, "omni.kit.app": app,
        "omni.ui": ui, "omni.usd": usd,
    }):
        return import_pure("scenario_editor").ScenarioEditor


def configured_editor():
    editor = editor_class()()
    editor._draft = {
        "condition": control.resolve_saved_condition(
            True, True, False, condition_dir=CONDITION_DIR
        ),
        "settings": {"enabled": False, "endpoint": "", "model": "",
                     "timeout_s": 5.0, "minimum_interval_s": 1.0},
        "fields": (),
        "authorization": {"personalize_message": False,
                          "personalize_delivery": False},
    }
    editor._read_scenario_draft = lambda: copy.deepcopy(editor._loaded_scenario)
    editor._resolve_condition_draft = lambda: copy.deepcopy(editor._draft["condition"])
    editor._external_settings_draft = lambda: dict(editor._draft["settings"])
    editor._selected_external_fields = lambda: tuple(editor._draft["fields"])
    editor._external_authorization = lambda: dict(editor._draft["authorization"])
    editor._capture_configuration_state = lambda: {
        "controls": {}, "selection": {},
        "loaded_scenario": copy.deepcopy(editor._loaded_scenario),
        "verified_condition_id": editor._verified_condition_id,
        "associated_path": editor._associated_configuration_path,
        "configuration_schema": editor._configuration_schema,
    }

    def apply_models(_controls, _selection, settings=None, condition=None):
        editor._draft["condition"] = copy.deepcopy(condition)
        editor._draft["settings"] = dict(settings)
        editor._draft["fields"] = tuple(
            import_pure("researcher_external_llm").selected_fields_from_condition(condition)
        )
        decision = condition["decision"]
        editor._draft["authorization"] = {
            "personalize_message": decision["personalize_message"],
            "personalize_delivery": decision["personalize_delivery"],
        }

    editor._apply_configuration_models = apply_models
    editor._set_status = lambda value: setattr(editor, "_last_status", str(value))
    editor._refresh_condition_status = lambda: None
    editor._refresh_placement_labels = lambda: None
    editor._refresh_configuration_status = lambda: None
    return editor


class AcceptedWorkIntegrationTests(unittest.TestCase):
    def test_v1_load_save_as_and_associated_save_preserve_schema_and_source(self):
        condition = control.resolve_saved_condition(
            True, True, False, condition_dir=CONDITION_DIR
        )
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = configuration.save_configuration_as(
                root / "source.json",
                configuration.build_configuration(
                    complete_scenario(), condition, condition_dir=CONDITION_DIR
                ),
                condition_dir=CONDITION_DIR,
            )
            original = source.read_bytes()
            editor = configured_editor()
            participant, session, trial = object(), object(), object()
            editor.participant_model = participant
            editor.session_model = session
            editor.trial_number_model = trial
            editor._load_configuration_draft(source)
            self.assertEqual(editor._configuration_schema, configuration.SCHEMA)
            self.assertEqual(editor._current_configuration_payload()["schema"], configuration.SCHEMA)
            editor._loaded_scenario["random_seed"] = 17
            fork = root / "fork.json"
            editor._save_configuration_as_path(fork)
            self.assertEqual(source.read_bytes(), original)
            self.assertEqual(editor._associated_configuration_path, fork)
            self.assertEqual(configuration.load_configuration(fork, condition_dir=CONDITION_DIR)["schema"],
                             configuration.SCHEMA)
            editor._loaded_scenario["random_seed"] = 18
            editor._on_save_configuration()
            self.assertNotIn("failed", editor._last_status.lower())
            self.assertEqual(configuration.load_configuration(fork, condition_dir=CONDITION_DIR)
                             ["scenario"]["random_seed"], 18)
            self.assertEqual(source.read_bytes(), original)
            self.assertIs(editor.participant_model, participant)
            self.assertIs(editor.session_model, session)
            self.assertIs(editor.trial_number_model, trial)
            associated = configured_editor()
            associated._load_configuration_draft(source)
            associated._loaded_scenario["random_seed"] = 19
            associated._on_save_configuration()
            self.assertNotIn("failed", associated._last_status.lower())
            self.assertEqual(configuration.load_configuration(source, condition_dir=CONDITION_DIR)
                             ["scenario"]["random_seed"], 19)
            self.assertEqual(configuration.load_configuration(source, condition_dir=CONDITION_DIR)
                             ["schema"], configuration.SCHEMA)

    def test_v2_selected_live_and_prep_round_trip_with_local_frozen_audit(self):
        scenario = complete_scenario()
        base = control.resolve_saved_condition(True, True, False, condition_dir=CONDITION_DIR)
        fields = (
            "sim.ego.v1.speed_mps", "prep.personalization.v1.profile_category_id",
            "prep.scenario.v1.scenario_digest",
        )
        binding = import_pure("researcher_external_llm").ResearcherExternalLLMBinding(
            sources.default_registry().descriptors()
        )
        condition = binding.apply_condition(
            base, selected_fields=fields, personalize_message=True,
            personalize_delivery=False,
        )
        settings = {"enabled": True, "endpoint": "https://gateway.invalid/decision",
                    "model": "approved", "timeout_s": 3.0,
                    "minimum_interval_s": 2.0}
        payload = configuration.build_configuration(
            scenario, condition, condition_dir=CONDITION_DIR, external_llm=settings
        )
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = configuration.save_configuration_as(
                root / "external.json", payload, condition_dir=CONDITION_DIR
            )
            editor = configured_editor()
            editor._load_configuration_draft(source)
            self.assertEqual(editor._configuration_schema, configuration.SCHEMA_V2)
            self.assertEqual(set(editor._draft["fields"]), set(fields))
            fork = root / "external_fork.json"
            editor._save_configuration_as_path(fork)
            saved = configuration.load_configuration(fork, condition_dir=CONDITION_DIR)
            self.assertEqual(saved, payload)
            for forbidden in ("participant_id", "session_id", "credential_ref",
                              "profile_category_id\": \"category_A"):
                self.assertNotIn(forbidden, fork.read_text(encoding="utf-8"))

            raw_profile = {"schema": preparation.PERSONALIZATION_SCHEMA,
                           "profile_category_id": "category_A",
                           "preferred_modality": "visual"}
            profile = preparation.load_personalization_context(raw_profile)
            scenario_prep = preparation.project_scenario_preparation(scenario)
            raw_profile["profile_category_id"] = "category_B"
            observation = contracts.ObservationContext.create(
                simulation_time_s=9.0, live_state_sequence=27, epoch=1,
                trial_token="opaque", perception={
                    "ego": {"lane": "center", "position_m": {"x": 0.0, "z": 10.0},
                            "heading_deg": 0.0, "speed_mps": 12.0,
                            "longitudinal_speed_mps": 12.0,
                            "lateral_speed_mps": 0.0, "motion_valid": True}},
                automation={}, trial={}, runtime={},
                personalization=profile.source_values(),
                scenario_preparation=scenario_prep.source_values(),
            )
            selected = sources.parse_selection(condition["extensions"])
            samples = sources.default_registry().collect(observation, selected)
            request = sources.build_request(
                metadata={"request_id": "opaque"}, base_plan={}, scopes={}, samples=samples
            ).to_dict()
            self.assertEqual(request["observations"]["sim.ego.v1"]["simulation_time_s"], 9.0)
            self.assertEqual(request["observations"]["prep.personalization.v1"]
                             ["simulation_time_s"], 0.0)
            self.assertEqual(request["observations"]["prep.personalization.v1"]
                             ["source_sequence"], 0)
            self.assertEqual(request["observations"]["prep.personalization.v1"]
                             ["values"], {"profile_category_id": "category_A"})
            self.assertNotIn("preferred_modality", json.dumps(request))
            self.assertNotIn("participant_id", json.dumps(request))

            with mock.patch.object(logger_module, "EXPERIMENT_DIR", root / "logs"):
                logger = logger_module.ExperimentLogger()
                logger.start_trial(
                    {"participant_id": "P001", "session_id": "S001",
                     "condition_id": condition["condition_id"], "trial_number": 1},
                    scenario, condition, "stage",
                    personalization_context=profile.audit(),
                    scenario_preparation=scenario_prep.audit(),
                )
                result = logger.finalize("COMPLETE", "integration", 9.0)
            audit = json.loads(result["events_path"].read_text(encoding="utf-8"))
            self.assertEqual(audit["personalization_context"]["digest"], profile.digest)
            self.assertEqual(audit["scenario_preparation"]["digest"], scenario_prep.digest)
            self.assertEqual(audit["personalization_context"]["values"]
                             ["profile_category_id"], "category_A")


if __name__ == "__main__":
    unittest.main()
