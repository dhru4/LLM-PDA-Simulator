from __future__ import annotations

import ast
from dataclasses import FrozenInstanceError
from pathlib import Path
import unittest

try:
    from _bootstrap import MODULE_DIR, import_pure
except ModuleNotFoundError:
    from tests._bootstrap import MODULE_DIR, import_pure


contracts = import_pure("platform_contracts")
runtime_module = import_pure("platform_runtime")
m = import_pure("study_service")
dc = import_pure("device_contracts")
sim = import_pure("simulated_device_adapter")


def definitions():
    study = contracts.StudyDefinition(
        "study.alpha",
        ("scenario.alpha",),
        ("condition.alpha",),
        required_capabilities=("gaze_2d",),
        required_scene_roles=("ego_vehicle",),
    )
    scenario = contracts.ScenarioDefinition(
        "scenario.alpha",
        {"schema": "llm_pda_scenario_v2", "scenario_name": "scenario.alpha", "events": []},
    )
    condition = contracts.ConditionDefinition(
        "condition.alpha",
        {
            "schema": "llm_pda_condition_v1",
            "condition_id": "condition.alpha",
            "decision": {"provider_id": "fixed"},
            "warning": {"enabled": False},
        },
    )
    lab = contracts.LabProfile("lab.alpha", {"gaze_2d": "eye.primary"})
    manifest = contracts.SceneInterfaceManifest(
        "scene.alpha", {"ego_vehicle": "/World/WizardVehicle1/Vehicle"}
    )
    return study, scenario, condition, lab, manifest


class FakeManager:
    def __init__(self, stage):
        self.trace = []
        self.shutdown_count = 0
        self.is_applied = False
        self.active_scenario = None

    def prepare_trial(self, scenario, condition=None, *, runtime_mode=None, device_plan=None):
        entry = ("prepare", scenario, condition, runtime_mode)
        if device_plan is not None:
            entry += (device_plan,)
        self.trace.append(entry)
        self.is_applied = True
        self.active_scenario = scenario
        return True, [], ["warning"], {"resolved": True}

    def run(self, experiment_context=None):
        self.trace.append(("start", experiment_context))

    def load_personalization_context(self, raw_context):
        self.trace.append(("load_profile", dict(raw_context)))
        return "digest"

    def reset_trial(self):
        self.trace.append(("reset",))
        return True

    def abort_trial(self):
        self.trace.append(("abort",))

    def complete_trial(self, **kwargs):
        self.trace.append(("finalize", kwargs))

    def trial_status(self):
        self.trace.append(("status",))
        return {"state": "READY", "time_s": 0.0}

    def validate_condition(self, value):
        self.trace.append(("validate_condition", value))
        return [], [], value

    def preview_condition(self, value):
        self.trace.append(("preview_condition", value))
        return {"modalities": []}

    def clear_hmi(self):
        self.trace.append(("clear_hmi",))

    def configure_device_hub(self, bindings, adapters, *, mappings=None, host_clock=None):
        self.trace.append(("configure_devices", tuple(bindings), adapters, mappings, host_clock))

    def shutdown(self):
        self.shutdown_count += 1


class StudyServiceContractTests(unittest.TestCase):
    def test_preparation_facade_requires_armed_and_dispatches_explicit_mapping(self):
        manager = FakeManager(object())
        service = m.StudyService(runtime_module.PlatformRuntime.for_stage(
            object(), manager_factory=lambda stage: manager))
        with self.assertRaises(runtime_module.CommandRejectedError):
            service.load_personalization_context({"profile_category_id": "category_A"})
        service.prepare_trial({"scenario_name": "safe"}, {"condition_id": "fixed"})
        self.assertEqual(service.load_personalization_context({"profile_category_id": "category_A"}), "digest")
        self.assertEqual(manager.trace[-1][0], "load_profile")
        service.run()
        with self.assertRaises(runtime_module.CommandRejectedError):
            service.load_personalization_context({"profile_category_id": "category_B"})

    def test_device_profile_resolves_v3_and_configures_exact_binding(self):
        study, scenario, condition, _, manifest = definitions()
        channel = dc.ChannelDescriptor("gaze.x", "normalized")
        descriptor = dc.DeviceDescriptor(
            dc.DeviceIdentity("eye.primary", sim.SimulatedInputAdapter.ADAPTER_ID, "sim", "a" * 64),
            "1.0.0", dc.Direction.INPUT, (channel,),
        )
        requirement = dc.CapabilityRequirement("gaze_2d", True, dc.Direction.INPUT, (channel,), dc.LossPolicy.ABORT)
        binding = dc.ExplicitBinding("eye.binding", "gaze_2d", descriptor, None, dc.LossPolicy.ABORT, 4)
        profile = contracts.LabProfileV2("lab.alpha", (requirement,), (binding,))
        manager = FakeManager(object())
        service = m.StudyService(runtime_module.PlatformRuntime.for_stage(object(), manager_factory=lambda stage: manager))
        service.load(study, scenario, condition, profile, manifest)
        service.configure_devices({"eye.binding": sim.SimulatedInputAdapter(descriptor, seed=1)}, host_clock=lambda: 1)
        service.select_runtime_mode(contracts.RuntimeMode.VALIDATION)
        self.assertTrue(service.validate().ok)
        self.assertTrue(service.preflight().ok)
        plan = service.resolve(seed=3, plan_id="trial.device")
        self.assertIsInstance(plan, contracts.ResolvedTrialPlanV3)
        self.assertEqual(manager.trace[0][0], "configure_devices")
        service.arm(plan.content_digest)
        self.assertEqual(manager.trace[-1][4]["device_seed"], 3)

    def test_load_validate_preflight_resolve_and_arm_exact_plan(self):
        values = definitions()
        service = m.StudyService()
        service.load(*values)
        service.select_runtime_mode(contracts.RuntimeMode.PARTICIPANT)
        validation = service.validate()
        preflight = service.preflight()
        plan = service.resolve(seed=1001, plan_id="trial.alpha.001")
        expected = contracts.resolve_trial_plan(
            *values,
            seed=1001,
            plan_id="trial.alpha.001",
            runtime_mode=contracts.RuntimeMode.PARTICIPANT,
        )
        armed = service.arm(plan.content_digest)

        self.assertTrue(validation.ok)
        self.assertTrue(preflight.ok)
        self.assertEqual(plan, expected)
        self.assertEqual(plan.content_digest, expected.content_digest)
        self.assertIs(armed, plan)
        self.assertIs(service.armed_plan, plan)
        self.assertEqual(service.status().state, runtime_module.RuntimeState.ARMED)
        with self.assertRaises(FrozenInstanceError):
            validation.errors = ("changed",)

    def test_wrong_digest_and_post_arm_changes_fail_closed(self):
        service = m.StudyService()
        service.load(*definitions())
        service.select_runtime_mode(contracts.RuntimeMode.PARTICIPANT)
        service.validate()
        service.preflight()
        plan = service.resolve(seed=7, plan_id="trial.alpha.007")
        with self.assertRaises(runtime_module.CommandRejectedError):
            service.arm("0" * 64)
        service.arm(plan.content_digest)
        with self.assertRaises(runtime_module.CommandRejectedError):
            service.resolve(seed=8, plan_id="trial.alpha.008")
        self.assertIs(service.armed_plan, plan)

    def test_typed_plan_arms_current_manager_before_start(self):
        manager = FakeManager(object())
        service = m.StudyService.for_stage(
            object(), manager_factory=lambda stage: manager
        )
        service.load(*definitions())
        service.select_runtime_mode(contracts.RuntimeMode.PARTICIPANT)
        service.validate()
        service.preflight()
        plan = service.resolve(seed=9, plan_id="trial.alpha.009")
        service.arm(plan.content_digest)
        service.start({"trial_number": 9})
        self.assertEqual(
            [entry[0] for entry in manager.trace],
            ["prepare", "start"],
        )
        self.assertEqual(service.status().state, runtime_module.RuntimeState.RUNNING)

    def test_canonical_arm_thaws_exact_plain_json_for_legacy_manager(self):
        values = list(definitions())
        values[1] = contracts.ScenarioDefinition(
            "scenario.alpha",
            {
                "schema": "llm_pda_scenario_v2",
                "scenario_name": "scenario.alpha",
                "ego": {"automated_on_run": False},
                "events": [{"id": "marker", "enabled": False}],
            },
        )
        values[2] = contracts.ConditionDefinition(
            "condition.alpha",
            {
                "schema": "llm_pda_condition_v1",
                "condition_id": "condition.alpha",
                "factors": {"nested": {"preserve": "exact"}},
                "decision": {"provider_id": "fixed"},
                "warning": {
                    "enabled": True,
                    "modalities": {
                        "visual_text": {"enabled": True, "duration_s": 7.25}
                    },
                },
            },
        )
        manager = FakeManager(object())
        service = m.StudyService.for_stage(
            object(), manager_factory=lambda stage: manager
        )
        service.load(*values)
        service.select_runtime_mode(contracts.RuntimeMode.PARTICIPANT)
        self.assertTrue(service.validate().ok)
        self.assertTrue(service.preflight().ok)
        plan = service.resolve(seed=17, plan_id="trial.alpha.manual")
        service.arm(plan.content_digest)

        _, scenario, condition, mode = manager.trace[0]
        self.assertIs(type(scenario), dict)
        self.assertIs(type(scenario["ego"]), dict)
        self.assertIs(type(scenario["events"]), list)
        self.assertIs(type(condition), dict)
        self.assertIs(type(condition["factors"]["nested"]), dict)
        self.assertFalse(scenario["ego"]["automated_on_run"])
        self.assertEqual(condition["factors"]["nested"]["preserve"], "exact")
        self.assertEqual(
            condition["warning"]["modalities"]["visual_text"]["duration_s"],
            7.25,
        )
        self.assertEqual(mode, contracts.RuntimeMode.PARTICIPANT)


class LiveObservationTests(unittest.TestCase):
    def test_offline_observations_are_unavailable_and_never_move_lifecycle(self):
        service = m.StudyService()
        before = service.status()
        report = service.observe_readiness(definitions())
        self.assertTrue(all(item["status"] == "unavailable" for item in report.values()))
        self.assertEqual(service.status(), before)
        self.assertEqual(service.events(), ())
        self.assertTrue(service.configured_output_location().is_absolute())

    def test_missing_live_attributes_are_unavailable_instead_of_assumed_ready(self):
        manager = FakeManager(object())
        service = m.StudyService.for_stage(object(), manager_factory=lambda stage: manager)
        before = service.status()
        report = service.observe_readiness(definitions())
        self.assertEqual(report["backend"]["status"], "unavailable")
        self.assertEqual(report["scene"]["status"], "unavailable")
        self.assertEqual(report["provider"]["status"], "unavailable")
        self.assertEqual(report["devices"]["status"], "unavailable")
        self.assertEqual(service.status(), before)
        self.assertEqual(manager.trace, [])
        service.shutdown()

    def test_external_provider_readiness_uses_live_config_secret_and_worker_check(self):
        class ReadinessManager(FakeManager):
            def __init__(self, stage):
                super().__init__(stage)
                self._subscription = object()
                self.condition_manager = type("CM", (), {
                    "available_provider_ids": {"fixed", "external.test"},
                    "provider_readiness": staticmethod(
                        lambda provider_id: {"status": "failed", "reason": "credential_unavailable"}
                    ),
                })()
        values = list(definitions())
        values[2] = contracts.ConditionDefinition(
            "condition.alpha", {
                "schema": "llm_pda_condition_v1", "condition_id": "condition.alpha",
                "decision": {"provider_id": "external.test", "personalize_message": True},
                "warning": {"enabled": False},
            }
        )
        manager = ReadinessManager(object())
        service = m.StudyService.for_stage(object(), manager_factory=lambda stage: manager)
        report = service.observe_readiness(tuple(values))
        self.assertEqual(report["provider"], {"status": "failed", "reason": "credential_unavailable"})
        service.shutdown()


class CompatibilityFacadeTests(unittest.TestCase):
    def test_external_llm_configuration_descriptor_readiness_monitor_and_disable_facades(self):
        descriptor = import_pure("external_llm_contracts").DataSourceDescriptor(
            "future.source.v1", "future_schema_v1", ("value",)
        )

        class ExternalManager(FakeManager):
            def configure_external_llm(self, config, **dependencies):
                self.trace.append(("configure_external", config, dependencies))
                return {"configured": True}

            def external_llm_descriptors(self):
                return (descriptor,)

            def external_llm_readiness(self):
                return {"status": "ready"}

            def external_llm_monitor(self):
                return {
                    "enabled": True, "readiness": {"status": "ready"},
                    "last_request": {"sequence": 3}, "last_result": None,
                }

            def disable_external_llm(self):
                self.trace.append(("disable_external",))
                return {"enabled": False}

        manager = ExternalManager(object())
        service = m.StudyService(
            runtime_module.PlatformRuntime.for_stage(
                object(), manager_factory=lambda stage: manager
            )
        )
        config = {"operator": "opaque"}
        self.assertEqual(
            service.configure_external_llm(config, connector="fixture"),
            {"configured": True},
        )
        self.assertEqual(service.external_llm_descriptors(), (descriptor,))
        self.assertEqual(service.external_llm_readiness(), {"status": "ready"})
        monitor = service.external_llm_monitor()
        monitor["last_request"]["sequence"] = 99
        self.assertEqual(
            service.external_llm_monitor()["last_request"]["sequence"], 3
        )
        self.assertEqual(service.disable_external_llm(), {"enabled": False})
        self.assertEqual(
            [entry[0] for entry in manager.trace],
            ["configure_external", "disable_external"],
        )
        service.shutdown()

    def test_current_trial_lifecycle_delegates_in_original_order(self):
        manager = FakeManager(object())
        service = m.StudyService.for_stage(
            object(), manager_factory=lambda stage: manager
        )
        scenario = {"scenario_name": "scenario.alpha"}
        condition = {"condition_id": "condition.alpha"}
        context = {"trial_number": 1}

        prepared = service.prepare_trial(scenario, condition)
        started = service.run(experiment_context=context)
        reset = service.reset_trial()
        service.abort_trial()
        service.trial_status()

        self.assertEqual(prepared, (True, [], ["warning"], {"resolved": True}))
        self.assertIsNone(started)
        self.assertTrue(reset)
        self.assertEqual(
            manager.trace,
            [
                (
                    "prepare",
                    scenario,
                    condition,
                    contracts.RuntimeMode.PARTICIPANT,
                ),
                ("start", context),
                ("reset",),
                ("abort",),
                ("status",),
            ],
        )

    def test_explicit_preview_validation_clear_and_invalidation(self):
        manager = FakeManager(object())
        service = m.StudyService.for_stage(
            object(), manager_factory=lambda stage: manager
        )
        service.validate_condition({"condition_id": "c"})
        service.preview_condition({"condition_id": "c"})
        service.clear_hmi()
        manager.is_applied = True
        service.invalidate_prepared_trial()
        self.assertFalse(manager.is_applied)
        self.assertFalse(hasattr(service, "__getattr__"))


class GuiRoutingTests(unittest.TestCase):
    def test_scenario_editor_constructs_study_service_not_scenario_manager(self):
        path = Path(MODULE_DIR) / "scenario_editor.py"
        tree = ast.parse(path.read_text(encoding="utf-8"))
        imported = {
            (node.module, alias.name)
            for node in ast.walk(tree)
            if isinstance(node, ast.ImportFrom)
            for alias in node.names
        }
        calls = {
            node.func.value.id + "." + node.func.attr
            for node in ast.walk(tree)
            if isinstance(node, ast.Call)
            and isinstance(node.func, ast.Attribute)
            and isinstance(node.func.value, ast.Name)
        }
        self.assertIn(("study_service", "StudyService"), imported)
        self.assertNotIn(("scenario_manager", "ScenarioManager"), imported)
        self.assertIn("StudyService.for_stage", calls)


class PurityBoundaryTests(unittest.TestCase):
    def test_f2_boundaries_do_not_import_forbidden_clients(self):
        forbidden = {
            "carb", "omni", "pxr", "requests", "socket", "torch", "websockets"
        }
        for name in ("platform_runtime.py", "study_service.py"):
            tree = ast.parse((Path(MODULE_DIR) / name).read_text(encoding="utf-8"))
            roots = set()
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    roots.update(alias.name.split(".", 1)[0] for alias in node.names)
                elif isinstance(node, ast.ImportFrom) and node.module:
                    roots.add(node.module.split(".", 1)[0])
            self.assertTrue(roots.isdisjoint(forbidden), (name, roots & forbidden))

    def test_later_phase_types_are_absent(self):
        forbidden_types = {
            "ActorOwnershipRegistry",
            "EgoControlAuthority",
            "OmniverseWorldAdapter",
            "TrafficProvider",
            "WorldPort",
        }
        for module in (runtime_module, m):
            self.assertTrue(forbidden_types.isdisjoint(vars(module)))
            self.assertTrue(forbidden_types.isdisjoint(getattr(module, "__all__", ())))


if __name__ == "__main__":
    unittest.main()
