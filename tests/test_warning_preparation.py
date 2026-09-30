"""Offline contracts for pretrial warning freezing and participant-log reservation."""
import ast
import copy
import json
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest
from unittest import mock

from _bootstrap import MODULE_DIR, import_pure

cm = import_pure("condition_model")
wd = import_pure("warning_decision")
wp = import_pure("warning_preparation")
logger_module = import_pure("experiment_logger")
rs = import_pure("research_selection")
sources = import_pure("external_llm_sources")


def condition():
    value = cm.deep_copy_default_condition()
    value["condition_id"] = "prepared-condition"
    value["warning"]["enabled"] = True
    value["warning"]["modalities"]["visual_text"]["enabled"] = True
    return cm.normalize_condition(value)


def inputs(active=None):
    return {
        "schema": "llm_pda_warning_preparation_inputs_v1",
        "condition": active or condition(), "scenario": {"scenario_name": "fixture"},
        "preparation_context_digest": "scenario-context", "profile_digest": None,
        "library_digest": None, "provider_policy_digest": None,
        "requested_scopes": {"message": False, "delivery": False},
    }


class WarningPreparationTests(unittest.TestCase):
    def test_legacy_fixed_and_no_warning_need_no_external_selection(self):
        # Execute the actual ScenarioManager input method without importing Kit.
        source = (MODULE_DIR / "scenario_manager.py").read_text(encoding="utf-8")
        manager_class = next(node for node in ast.parse(source).body
                             if isinstance(node, ast.ClassDef) and node.name == "ScenarioManager")
        method = next(node for node in manager_class.body
                      if isinstance(node, ast.FunctionDef) and node.name == "_warning_inputs")
        namespace = {"parse_selection": sources.parse_selection}
        exec(compile(ast.Module(body=[method], type_ignores=[]), "scenario_manager.py", "exec"),
             namespace)
        for enabled in (True, False):
            with self.subTest(enabled=enabled):
                active = condition() if enabled else cm.deep_copy_default_condition()
                self.assertEqual(active["extensions"], {})
                owner = SimpleNamespace(
                    active_scenario={"scenario_name": "fixture"},
                    _scenario_preparation_snapshot=SimpleNamespace(digest="scenario-context"),
                    _personalization_snapshot=None, _research_binding=None,
                    _captured_preparation_context=None,
                    condition_manager=SimpleNamespace(
                        active_condition=active,
                        decision_manager=SimpleNamespace(provider=lambda _provider_id: None),
                    ),
                )
                captured = namespace["_warning_inputs"](owner)
                self.assertEqual(captured["selected_context"], [])
                self.assertEqual(captured["requested_scopes"],
                                 {"message": False, "delivery": False})
                preparation = wp.WarningPreparation()
                generation = preparation.begin(captured)
                plan = wd.WarningDecisionManager().build_plan(active, {}, 0.0, "preparation")
                self.assertTrue(preparation.finish(generation, plan, active, {"fixed"}))
                self.assertEqual(preparation.prepared_warning().plan_copy()["enabled"], enabled)

        external = condition()
        external["decision"].update({"provider_id": "external.test", "personalize_message": True})
        owner.condition_manager.active_condition = external
        with self.assertRaisesRegex(ValueError, "external_context_v1"):
            namespace["_warning_inputs"](owner)

    def test_fixed_preparation_is_local_and_frozen(self):
        active = condition()
        manager = wd.WarningDecisionManager()
        preparation = wp.WarningPreparation()
        generation = preparation.begin(inputs(active))
        plan = manager.build_plan(active, {}, 0.0, source="preparation")
        self.assertTrue(preparation.finish(generation, plan, active, {"fixed"}))
        self.assertEqual(preparation.status()["status"], "PREPARED")
        artifact = preparation.prepared_warning()
        plan["message"]["text"] = "MUTATED"
        returned = artifact.plan_copy()
        returned["message"]["text"] = "MUTATED AGAIN"
        self.assertEqual(artifact.plan_copy()["message"]["text"], "TAKE OVER NOW")
        self.assertEqual(artifact.plan_digest, wp.canonical_digest(artifact.plan_copy()))
        self.assertIsNone(artifact.audit()["library_digest"])

    def test_external_preparation_finishes_before_tor(self):
        active = condition()
        active["decision"].update({"provider_id": "external.test", "personalize_message": True})
        preparation = wp.WarningPreparation()
        generation = preparation.begin(inputs(active))
        self.assertEqual(preparation.status()["status"], "PREPARING")
        base = wd.WarningDecisionManager()._base_plan(active, 0.0, "preparation")
        base["message"]["text"] = "SELECTED"
        base["provenance"].update({"decision_provider": "external.test",
                                   "message_source": "external.test",
                                   "personalize_message": True})
        self.assertTrue(preparation.finish(generation, base, active,
                                           {"fixed", "external.test"}, "correlation-1"))
        def tor_execution(hmi):
            return hmi(preparation.prepared_warning().plan_copy())
        hmi = mock.Mock(return_value={"presented": True})
        tor_execution(hmi)
        self.assertEqual(hmi.call_count, 1)
        self.assertEqual(hmi.call_args.args[0]["source"], "preparation")
        self.assertEqual(preparation.status()["correlation_id"], "correlation-1")

    def test_changed_inputs_make_preparation_stale(self):
        active = condition()
        preparation = wp.WarningPreparation()
        generation = preparation.begin(inputs(active))
        plan = wd.WarningDecisionManager().build_plan(active, {}, 0.0, "preparation")
        self.assertTrue(preparation.finish(generation, plan, active, {"fixed"}))
        for key, new_value in (
            ("scenario", {"scenario_name": "replaced"}),
            ("profile_digest", "changed"),
            ("preparation_context_digest", "changed"),
            ("library_digest", "changed"),
            ("provider_policy_digest", "changed"),
            ("requested_scopes", {"message": True, "delivery": False}),
        ):
            with self.subTest(key=key):
                current = wp.WarningPreparation()
                epoch = current.begin(inputs(active))
                self.assertTrue(current.finish(epoch, plan, active, {"fixed"}))
                changed = inputs(active)
                changed[key] = new_value
                self.assertFalse(current.check_current(changed))
                self.assertEqual(current.status()["status"], "STALE")
                self.assertIsNone(current.prepared_warning())
        changed = inputs(active)
        changed["condition"]["warning"]["message"]["text"] = "changed"
        self.assertFalse(preparation.check_current(changed))

    def test_pretrial_disclosure_precedes_provider_submit(self):
        with tempfile.TemporaryDirectory() as root:
            with mock.patch.object(logger_module, "EXPERIMENT_DIR", Path(root)):
                logger = logger_module.ExperimentLogger()
                identity = {"participant_id": "P001", "session_id": "S001",
                            "condition_id": "prepared-condition", "trial_number": 1}
                path = logger.reserve_pretrial_disclosure(identity, "fixture")
                sample = {"schema": "fixture", "simulation_time_s": 0.0,
                          "source_sequence": 1, "fields": ["speed_mps"],
                          "values": {"speed_mps": 12}}
                sample["sample_digest"] = wp.canonical_digest(sample)
                disclosure = {"schema": rs.DISCLOSURE_SCHEMA,
                              "correlation_id": "correlation-1", "request_digest": "a" * 64,
                              "observations": {"sim.ego.v1": sample}}
                disclosure["disclosure_digest"] = wp.canonical_digest(disclosure)
                record = rs.ResearchDisclosure(wp.canonical_json_bytes(disclosure))
                logger.record_pretrial_research_disclosure(record, 0.0)
                def submit():
                    on_disk = json.loads(path.read_text(encoding="utf-8"))
                    self.assertEqual(on_disk["events"][0]["event_type"], "research_disclosure")
                    self.assertEqual(on_disk["events"][0]["details"]["observations"]
                                     ["sim.ego.v1"]["values"], {"speed_mps": 12})
                submit()
                logger.start_trial(identity, {"scenario_name": "fixture"}, condition(), "stage")
                self.assertEqual(logger.events_path, path)
                logger.finalize("COMPLETE", "test", 1.0)
                self.assertEqual(json.loads(path.read_text(encoding="utf-8"))["events"][0]
                                 ["event_type"], "research_disclosure")

    def test_late_completion_cannot_replace_prepared_artifact(self):
        active = condition()
        preparation = wp.WarningPreparation()
        old_generation = preparation.begin(inputs(active))
        current_generation = preparation.begin(inputs(active))
        plan = wd.WarningDecisionManager().build_plan(active, {}, 0.0, "preparation")
        self.assertFalse(preparation.finish(old_generation, plan, active, {"fixed"}))
        self.assertTrue(preparation.finish(current_generation, plan, active, {"fixed"}))
        digest = preparation.prepared_warning().plan_digest
        late_plan = copy.deepcopy(plan)
        late_plan["message"]["text"] = "LATE"
        self.assertFalse(preparation.finish(old_generation, late_plan, active, {"fixed"}))
        self.assertEqual(preparation.prepared_warning().plan_digest, digest)

    def test_tampered_pretrial_event_file_blocks_adoption(self):
        with tempfile.TemporaryDirectory() as root:
            with mock.patch.object(logger_module, "EXPERIMENT_DIR", Path(root)):
                logger = logger_module.ExperimentLogger()
                identity = {"participant_id": "P001", "session_id": "S001",
                            "condition_id": "prepared-condition", "trial_number": 1}
                path = logger.reserve_pretrial_disclosure(identity, "fixture")
                path.write_text("{}", encoding="utf-8")
                with self.assertRaisesRegex(RuntimeError, "changed"):
                    logger.start_trial(identity, {"scenario_name": "fixture"}, condition(), "stage")
                self.assertFalse(logger.active)
