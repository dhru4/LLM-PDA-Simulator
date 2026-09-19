from __future__ import annotations

import ast
import json
from pathlib import Path
import tempfile
import unittest

try:
    from _bootstrap import MODULE_DIR, ROOT, import_pure
except ModuleNotFoundError:
    from tests._bootstrap import MODULE_DIR, ROOT, import_pure


control = import_pure("researcher_control")
scenario_model = import_pure("scenario_model")
study_service = import_pure("study_service")
runtime_module = import_pure("platform_runtime")


def scenario_controls():
    baseline = scenario_model.normalize_scenario(scenario_model.DEFAULTS)
    ego = {
        "start_z_m": 11.5,
        "target_lane": "left",
        "target_speed_mps": 14.25,
        "automated_on_run": False,
        "lane_hold_enabled": False,
    }
    traffic = {}
    for index, name in enumerate(control.TRAFFIC_NAMES):
        traffic[name] = {
            "enabled": index != 5,
            "lane": scenario_model.LANES[index % len(scenario_model.LANES)],
            "relation": scenario_model.RELATIONS[index % len(scenario_model.RELATIONS)],
            "placement_mode": scenario_model.PLACEMENT_MODES[index % len(scenario_model.PLACEMENT_MODES)],
            "placement_value": 20.0 + index,
            "speed_mps": 7.0 + index,
        }
    hazard = {
        "enabled": True,
        "trigger_type": "front_ttc_below",
        "trigger_value": 6.5,
        "target": "RightFrontVehicle",
        "target_speed_mps": 2.25,
        "rate_mps2": 3.75,
    }
    tor = {
        "enabled": False,
        "trigger_type": "time",
        "trigger_value": 9.5,
        "release_automation": False,
    }
    trial_end = {"enabled": False, "delay_s": 16.0}
    return baseline, ego, traffic, hazard, tor, trial_end


def validation_harness_class():
    path = MODULE_DIR / "scenario_manager.py"
    tree = ast.parse(path.read_text(encoding="utf-8"))
    source_class = next(
        node for node in tree.body if isinstance(node, ast.ClassDef) and node.name == "ScenarioManager"
    )
    names = {"resolve_vehicle_placement", "_validate_events", "validate_scenario"}
    methods = [
        node for node in source_class.body
        if isinstance(node, ast.FunctionDef) and node.name in names
    ]
    harness = ast.ClassDef(
        name="ScenarioValidationHarness",
        bases=[],
        keywords=[],
        body=methods,
        decorator_list=[],
    )
    module = ast.fix_missing_locations(ast.Module(body=[harness], type_ignores=[]))
    namespace = {
        "LANES": scenario_model.LANES,
        "TRAFFIC_PATHS": scenario_model.TRAFFIC_PATHS,
        "VEHICLE_LENGTH_M": scenario_model.VEHICLE_LENGTH_M,
        "normalize_scenario": scenario_model.normalize_scenario,
    }
    exec(compile(module, str(path), "exec"), namespace)
    return namespace["ScenarioValidationHarness"]


class MappingTests(unittest.TestCase):
    def test_maps_every_exposed_field_and_preserves_hidden_values(self):
        baseline, ego, traffic, hazard, tor, trial_end = scenario_controls()
        baseline["ego"]["speed_kp_throttle"] = 0.123
        baseline["events"].insert(0, {
            "id": "unrelated_marker",
            "enabled": True,
            "trigger": {"type": "time", "value": 2.0},
            "action": {"type": "marker", "payload": {"keep": "exact"}},
        })
        baseline["hmi"] = {"enabled": True}
        result = control.map_researcher_scenario(
            baseline,
            ego=ego,
            traffic=traffic,
            hazard=hazard,
            tor=tor,
            trial_end=trial_end,
        )

        self.assertEqual(result["schema"], "llm_pda_scenario_v2")
        self.assertNotIn("hmi", result)
        self.assertEqual(result["ego"]["start_z_m"], 11.5)
        self.assertEqual(result["ego"]["target_lane"], "left")
        self.assertEqual(result["ego"]["target_speed_mps"], 14.25)
        self.assertEqual(result["ego_reference_speed_mps"], 14.25)
        self.assertFalse(result["ego"]["automated_on_run"])
        self.assertFalse(result["ego"]["lane_hold_enabled"])
        self.assertEqual(result["ego"]["speed_kp_throttle"], 0.123)
        self.assertEqual(tuple(result["traffic"]), control.TRAFFIC_NAMES)
        for name in control.TRAFFIC_NAMES:
            self.assertEqual(result["traffic"][name], traffic[name])

        self.assertEqual(result["events"][0]["action"]["payload"], {"keep": "exact"})
        lead, mapped_tor, end = result["events"][-3:]
        self.assertEqual(lead["id"], "lead_brake")
        self.assertEqual(lead["trigger"], {"type": "front_ttc_below", "value": 6.5})
        self.assertEqual(lead["action"], {
            "type": "traffic_speed_change",
            "target": "RightFrontVehicle",
            "target_speed_mps": 2.25,
            "rate_mps2": 3.75,
        })
        self.assertEqual(mapped_tor["action"], {"type": "tor", "release_automation": False})
        self.assertEqual(end["trigger"], {"type": "after_event", "event_id": "tor", "value": 16.0})
        self.assertEqual(end["action"], {"type": "end_trial", "stop_timeline": True})

    def test_requires_exact_fixed_actor_set_and_approved_choices(self):
        baseline, ego, traffic, hazard, tor, trial_end = scenario_controls()
        missing = dict(traffic)
        missing.pop("CenterRearVehicle")
        with self.assertRaisesRegex(ValueError, "fixed six actors"):
            control.map_researcher_scenario(
                baseline, ego=ego, traffic=missing, hazard=hazard, tor=tor, trial_end=trial_end
            )
        traffic["CenterFrontVehicle"]["placement_mode"] = "Spawn"
        with self.assertRaisesRegex(ValueError, "placement mode"):
            control.map_researcher_scenario(
                baseline, ego=ego, traffic=traffic, hazard=hazard, tor=tor, trial_end=trial_end
            )

    def test_invalid_numeric_values_fail_without_mutating_baseline(self):
        baseline, ego, traffic, hazard, tor, trial_end = scenario_controls()
        before = json.loads(json.dumps(baseline))
        traffic["LeftFrontVehicle"]["speed_mps"] = "invalid"
        with self.assertRaisesRegex(ValueError, "LeftFrontVehicle speed"):
            control.map_researcher_scenario(
                baseline, ego=ego, traffic=traffic, hazard=hazard, tor=tor, trial_end=trial_end
            )
        self.assertEqual(baseline, before)


class PlacementValidationRegressionTests(unittest.TestCase):
    def setUp(self):
        self.manager = validation_harness_class()()

    def test_gap_ttc_absolute_z_and_front_rear_sign(self):
        front = self.manager.resolve_vehicle_placement(
            {"placement_mode": "Gap", "relation": "front", "placement_value": 10, "speed_mps": 5},
            0,
            10,
        )
        rear = self.manager.resolve_vehicle_placement(
            {"placement_mode": "Gap", "relation": "rear", "placement_value": 10, "speed_mps": 15},
            0,
            10,
        )
        ttc = self.manager.resolve_vehicle_placement(
            {"placement_mode": "TTC", "relation": "front", "placement_value": 3, "speed_mps": 5},
            0,
            10,
        )
        absolute = self.manager.resolve_vehicle_placement(
            {"placement_mode": "Absolute Z", "relation": "rear", "placement_value": -12, "speed_mps": 0},
            0,
            10,
        )
        self.assertEqual(front["center_z_m"], 14.2)
        self.assertEqual(rear["center_z_m"], -14.2)
        self.assertEqual(ttc["bumper_gap_m"], 15.0)
        self.assertEqual(ttc["predicted_ttc_s"], 3.0)
        self.assertEqual(absolute["center_z_m"], -12.0)
        with self.assertRaisesRegex(ValueError, "not closing"):
            self.manager.resolve_vehicle_placement(
                {"placement_mode": "TTC", "relation": "front", "placement_value": 3, "speed_mps": 10},
                0,
                10,
            )
        with self.assertRaisesRegex(ValueError, "greater than zero"):
            self.manager.resolve_vehicle_placement(
                {"placement_mode": "TTC", "relation": "front", "placement_value": 0, "speed_mps": 5},
                0,
                10,
            )

    def test_negative_overlap_and_event_target_regressions(self):
        baseline, ego, traffic, hazard, tor, trial_end = scenario_controls()
        ego["target_speed_mps"] = -1
        traffic["CenterFrontVehicle"].update({
            "lane": "center", "relation": "front", "placement_mode": "Absolute Z",
            "placement_value": 30, "speed_mps": -2,
        })
        traffic["LeftFrontVehicle"].update({
            "lane": "center", "relation": "front", "placement_mode": "Absolute Z",
            "placement_value": 31, "speed_mps": 1,
        })
        hazard.update({"trigger_value": -1, "target": "RightRearVehicle"})
        traffic["RightRearVehicle"]["enabled"] = False
        scenario = control.map_researcher_scenario(
            baseline, ego=ego, traffic=traffic, hazard=hazard, tor=tor, trial_end=trial_end
        )
        errors, warnings, _ = self.manager.validate_scenario(scenario)
        self.assertTrue(any("Ego target speed" in value for value in errors))
        self.assertTrue(any("speed cannot be negative" in value for value in errors))
        self.assertTrue(any("overlaps" in value for value in errors))
        self.assertTrue(any("trigger value cannot be negative" in value for value in errors))
        self.assertTrue(any("target RightRearVehicle is disabled" in value for value in warnings))
        scenario["events"][-3]["action"]["target"] = "UnknownVehicle"
        errors, _, _ = self.manager.validate_scenario(scenario)
        self.assertTrue(any("unknown traffic target" in value for value in errors))


class SavedConditionResolverTests(unittest.TestCase):
    def test_all_five_supported_signatures_resolve_exact_source_files_without_writes(self):
        condition_dir = ROOT / "conditions"
        expected = {
            (False, False, False): "no_warning_control",
            (True, False, False): "fixed_visual_only",
            (False, True, False): "fixed_audio_only",
            (True, True, False): "fixed_visual_audio",
            (False, False, True): "tactile_adapter_example",
        }
        before = {path.name: path.read_bytes() for path in condition_dir.glob("*.json")}
        for signature, condition_id in expected.items():
            condition = control.resolve_saved_condition(*signature, condition_dir=condition_dir)
            source = json.loads((condition_dir / f"{condition_id}.json").read_text(encoding="utf-8"))
            self.assertEqual(condition["condition_id"], condition_id)
            self.assertEqual(condition["label"], source["label"])
            self.assertEqual(condition["factors"], source["factors"])
            self.assertEqual(condition["warning"], source["warning"])
            self.assertEqual(condition["decision"], {
                "provider_id": "fixed",
                "personalize_delivery": False,
                "personalize_message": False,
            })
        self.assertEqual(before, {path.name: path.read_bytes() for path in condition_dir.glob("*.json")})

    def test_unsupported_signatures_have_no_fallback(self):
        for signature in ((True, False, True), (False, True, True), (True, True, True)):
            with self.assertRaisesRegex(ValueError, "No exact installed saved Condition"):
                control.resolve_saved_condition(*signature, condition_dir=ROOT / "conditions")

    def test_missing_malformed_mismatched_and_invalid_files_fail_closed(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            with self.assertRaisesRegex(ValueError, "missing"):
                control.resolve_saved_condition(False, False, False, condition_dir=root)
            path = root / "no_warning_control.json"
            path.write_text("{bad", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "malformed"):
                control.resolve_saved_condition(False, False, False, condition_dir=root)
            payload = json.loads((ROOT / "conditions" / "fixed_visual_only.json").read_text(encoding="utf-8"))
            path.write_text(json.dumps(payload), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "ID mismatch"):
                control.resolve_saved_condition(False, False, False, condition_dir=root)
            payload["condition_id"] = "no_warning_control"
            path.write_text(json.dumps(payload), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "warning-enabled state"):
                control.resolve_saved_condition(False, False, False, condition_dir=root)
            payload = json.loads((ROOT / "conditions" / "fixed_visual_only.json").read_text(encoding="utf-8"))
            visual_path = root / "fixed_visual_only.json"
            payload["warning"]["modalities"]["visual_text"]["duration_s"] = -1
            visual_path.write_text(json.dumps(payload), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "invalid"):
                control.resolve_saved_condition(True, False, False, condition_dir=root)
            payload = json.loads((ROOT / "conditions" / "no_warning_control.json").read_text(encoding="utf-8"))
            payload["warning"]["modalities"]["auditory_tone"]["duration_ms"] = 1
            path.write_text(json.dumps(payload), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "invalid"):
                control.resolve_saved_condition(False, False, False, condition_dir=root)


class MonitorFormatterTests(unittest.TestCase):
    def test_no_stage_and_no_manager_are_explicit(self):
        no_stage = control.format_live_monitor(
            None, stage_name=None, participant_id="P", session_id="S", trial_number=1,
            selected_condition_id="no_warning_control",
        )
        self.assertIn("Stage: NOT OPEN", no_stage)
        idle = control.format_live_monitor(
            None, stage_name=control.FIXED_SCENE_NAME, participant_id="P", session_id="S", trial_number=2,
            selected_condition_id="fixed_visual_only",
        )
        self.assertIn("Trial state: NOT PREPARED", idle)
        self.assertIn("fixed_visual_only", idle)

    def test_authoritative_values_unavailable_values_hmi_and_logger(self):
        status = {
            "participant_id": "P7", "session_id": "S3", "trial_number": 4,
            "condition_id": "tactile_adapter_example", "state": "TOR", "time_s": 9.25,
            "ego_speed_mps": 12.5, "front_gap_m": None, "front_ttc_s": 3.2,
            "automation_active": False, "last_event": "tor", "events_fired": ["lead_brake", "tor"],
            "hmi": {"last_warning": {"presented": True, "modalities": ["tactile"],
                "backend_status": {"tactile": False}}, "audio_last_error": None},
            "logger": {"active": True, "sample_count": 17, "last_saved_csv": r"C:\data\trial.csv"},
        }
        text = control.format_live_monitor(
            status, stage_name=control.FIXED_SCENE_NAME, participant_id="draft", session_id="draft",
            trial_number=1, selected_condition_id="draft",
        )
        for expected in (
            "Ego speed: 12.50 m/s", "Front gap / distance: Unavailable", "TTC: 3.20 s",
            "Automation: RELEASED", "TOR: FIRED", "Last event: tor",
            "tactile=UNAVAILABLE", "Logging: ACTIVE (17 samples)", "Last saved: trial.csv",
        ):
            self.assertIn(expected, text)
        self.assertNotIn("headway", text.lower())


class LifecycleFacadeTests(unittest.TestCase):
    class Manager:
        def __init__(self, stage):
            self.trace = []
            self.is_applied = False
            self.active_scenario = None
            self.condition_id = None
            self.shutdown_count = 0

        def prepare_trial(self, scenario, condition=None, *, runtime_mode=None, device_plan=None):
            self.trace.append(("prepare", scenario["scenario_name"], condition["condition_id"], runtime_mode))
            self.is_applied = True
            self.active_scenario = json.loads(json.dumps(scenario))
            self.condition_id = condition["condition_id"]
            return True, [], [], {}

        def run(self, experiment_context=None):
            self.trace.append(("run", dict(experiment_context or {})))

        def reset_trial(self):
            self.trace.append(("reset", self.condition_id))
            return True

        def abort_trial(self):
            self.trace.append(("abort",))

        def shutdown(self):
            self.shutdown_count += 1

    def setUp(self):
        self.manager = self.Manager(object())
        runtime = runtime_module.PlatformRuntime.for_stage(object(), manager_factory=lambda stage: self.manager)
        self.service = study_service.StudyService(runtime)
        self.scenario = scenario_model.normalize_scenario(scenario_model.DEFAULTS)
        self.condition = json.loads((ROOT / "conditions" / "no_warning_control.json").read_text(encoding="utf-8"))
        self.context = {"participant_id": "P", "session_id": "S", "trial_number": 7}

    def tearDown(self):
        self.service.shutdown()

    def prepare_start(self):
        self.service.prepare_trial(self.scenario, self.condition)
        self.service.run(self.context)

    def test_repeated_start_reset_abort_and_abort_then_start_route_legally(self):
        self.prepare_start()
        self.prepare_start()
        self.service.reset_trial()
        self.service.reset_trial()
        self.service.abort_trial()
        self.service.abort_trial()
        self.prepare_start()
        self.assertEqual([item[0] for item in self.manager.trace], [
            "prepare", "run", "prepare", "run", "reset", "reset", "abort", "abort", "prepare", "run"
        ])
        self.assertEqual(self.manager.trace[4][1], "no_warning_control")
        self.assertEqual(self.manager.trace[-1][1]["trial_number"], 7)

    def test_reset_before_start_and_shutdown_delegate_without_new_owner(self):
        self.service.prepare_trial(self.scenario, self.condition)
        self.service.reset_trial()
        self.service.run(self.context)
        self.service.shutdown()
        self.assertEqual([item[0] for item in self.manager.trace], ["prepare", "reset", "run"])
        self.assertEqual(self.manager.shutdown_count, 1)


class UISourceContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.path = MODULE_DIR / "scenario_editor.py"
        cls.source = cls.path.read_text(encoding="utf-8")
        cls.tree = ast.parse(cls.source)

    def test_single_panel_hierarchy_actions_and_removed_surfaces(self):
        for required in (
            "Trial Setup", "Live Trial Monitor", "Ego Vehicle", "Traffic Vehicles",
            "Takeover Event", "Warning Modalities", "START TRIAL", "RESET TRIAL", "ABORT / STOP",
        ):
            self.assertIn(required, self.source)
        for removed in (
            "Participant view", "Observer view", "Study Studio", "Lab Profile", "Scene Manifest",
            "LOAD BUNDLE", "SAVE NEW BUNDLE", "PREFLIGHT", "NEXT TRIAL", "SAVE SCENARIO",
            "SAVE CONDITION", "PREVIEW CONDITION", "Random seed", "density", "spawn",
        ):
            self.assertNotIn(removed, self.source)

    def test_study_service_routing_and_one_released_update_subscription(self):
        imported = {
            (node.module, alias.name)
            for node in ast.walk(self.tree)
            if isinstance(node, ast.ImportFrom)
            for alias in node.names
        }
        self.assertIn(("study_service", "StudyService"), imported)
        self.assertNotIn(("scenario_manager", "ScenarioManager"), imported)
        self.assertNotIn(("study_workflow", "StudyWorkflow"), imported)
        self.assertIn("StudyService.for_stage", self.source)
        for call in ("manager.prepare_trial", "manager.run", "manager.reset_trial", "manager.abort_trial"):
            self.assertIn(call, self.source)
        self.assertEqual(self.source.count("create_subscription_to_pop("), 1)
        shutdown = next(
            node for node in ast.walk(self.tree)
            if isinstance(node, ast.FunctionDef) and node.name == "shutdown"
        )
        self.assertIn("self._ui_subscription = None", ast.unparse(shutdown))

    def test_monitor_is_read_only_and_uses_gap_distance_not_headway(self):
        refresh = next(
            node for node in ast.walk(self.tree)
            if isinstance(node, ast.FunctionDef) and node.name == "_refresh_monitor"
        )
        source = ast.unparse(refresh)
        self.assertIn("trial_status", source)
        for mutation in ("prepare_trial", "run(", "reset_trial", "abort_trial", "clear_hmi"):
            self.assertNotIn(mutation, source)
        self.assertNotIn("headway", self.source.lower())


class PurityTests(unittest.TestCase):
    def test_pure_module_has_no_omniverse_or_write_api(self):
        path = MODULE_DIR / "researcher_control.py"
        source = path.read_text(encoding="utf-8")
        tree = ast.parse(source)
        roots = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                roots.update(alias.name.split(".", 1)[0] for alias in node.names)
            elif isinstance(node, ast.ImportFrom) and node.module:
                roots.add(node.module.split(".", 1)[0])
        self.assertTrue(roots.isdisjoint({"omni", "pxr", "carb"}))
        self.assertNotIn("write_text", source)
        self.assertNotIn("open(", source)


if __name__ == "__main__":
    unittest.main()
