from __future__ import annotations

import ast
from dataclasses import FrozenInstanceError
import math
from pathlib import Path
import unittest

try:
    from _bootstrap import MODULE_DIR, import_pure
except ModuleNotFoundError:  # Supports ``python -m unittest tests.test_...``.
    from tests._bootstrap import MODULE_DIR, import_pure


m = import_pure("platform_contracts")
dc = import_pure("device_contracts")


def scenario_raw(order_reversed=False):
    values = [
        ("schema", "llm_pda_scenario_v2"),
        ("scenario_name", "scenario.alpha"),
        ("random_seed", 41),
        ("events", []),
        (
            "traffic",
            {
                "CenterFrontVehicle": {
                    "enabled": True,
                    "lane": "center",
                    "relation": "front",
                    "placement_mode": "Gap",
                    "placement_value": 18.0,
                    "speed_mps": 8.0,
                }
            },
        ),
        ("ego", {"target_lane": "center", "target_speed_mps": 12.0}),
    ]
    if order_reversed:
        values.reverse()
    return dict(values)


def condition_raw(order_reversed=False):
    factors = [("group", "pilot"), ("message", "fixed")]
    if order_reversed:
        factors.reverse()
    values = [
        ("schema", "llm_pda_condition_v1"),
        ("condition_id", "condition.control"),
        ("label", "Control"),
        ("factors", dict(factors)),
        ("decision", {"provider_id": "fixed"}),
        ("warning", {"enabled": False}),
    ]
    if order_reversed:
        values.reverse()
    return dict(values)


def make_contracts(order_reversed=False, required_capabilities=("gaze_2d",)):
    metadata_items = [("site", "lab_a"), ("cohort", "pilot")]
    binding_items = [("steering_input", "wheel.primary"), ("gaze_2d", "eye.primary")]
    role_items = [
        ("driver_camera", "/World/WizardVehicle1/Vehicle/DriverCamera"),
        ("ego_vehicle", "/World/WizardVehicle1/Vehicle"),
    ]
    if order_reversed:
        metadata_items.reverse()
        binding_items.reverse()
        role_items.reverse()
    study = m.StudyDefinition(
        study_id="study.alpha",
        scenario_ids=("scenario.alpha",),
        condition_ids=("condition.control",),
        required_capabilities=required_capabilities,
        required_scene_roles=("ego_vehicle", "driver_camera"),
        metadata=dict(metadata_items),
    )
    scenario = m.ScenarioDefinition("scenario.alpha", scenario_raw(order_reversed))
    condition = m.ConditionDefinition(
        "condition.control", condition_raw(order_reversed)
    )
    lab_profile = m.LabProfile("lab.alpha", dict(binding_items))
    manifest = m.SceneInterfaceManifest("highway_v4", dict(role_items))
    return study, scenario, condition, lab_profile, manifest


def resolve(order_reversed=False):
    return m.resolve_trial_plan(
        *make_contracts(order_reversed),
        seed=1001,
        plan_id="trial.alpha.001",
        runtime_mode=m.RuntimeMode.PARTICIPANT,
    )


class ContractDefinitionTests(unittest.TestCase):
    def test_all_six_contracts_expose_explicit_schema_and_version(self):
        expected = {
            m.StudyDefinition: ("llm_pda_study_v1", 1),
            m.ScenarioDefinition: ("llm_pda_scenario_v2", 2),
            m.ConditionDefinition: ("llm_pda_condition_v1", 1),
            m.LabProfile: ("llm_pda_lab_profile_v1", 1),
            m.SceneInterfaceManifest: (
                "llm_pda_scene_interface_manifest_v1",
                1,
            ),
            m.ResolvedTrialPlan: ("llm_pda_resolved_trial_plan_v2", 2),
        }
        for contract_type, (schema, version) in expected.items():
            self.assertEqual(contract_type.SCHEMA, schema)
            self.assertEqual(contract_type.VERSION, version)

    def test_ids_and_usd_paths_are_strict(self):
        with self.assertRaises(m.ContractValidationError):
            m.StudyDefinition("bad id", ("s",), ("c",))
        with self.assertRaises(m.ContractValidationError):
            m.SceneInterfaceManifest("manifest", {"ego": "World/Ego"})
        with self.assertRaises(m.ContractValidationError):
            m.SceneInterfaceManifest("manifest", {"ego": "/World/Ego.attr"})

    def test_non_finite_values_are_rejected(self):
        raw = scenario_raw()
        raw["ego"]["target_speed_mps"] = math.inf
        with self.assertRaises(m.ContractValidationError):
            m.ScenarioDefinition("scenario.alpha", raw)

    def test_schema_mismatch_is_rejected_instead_of_silently_upgraded(self):
        raw = condition_raw()
        raw["schema"] = "some_future_schema"
        with self.assertRaises(m.ContractValidationError):
            m.ConditionDefinition("condition.control", raw)


class DeterministicResolutionTests(unittest.TestCase):
    def test_resolution_and_digests_are_key_order_invariant(self):
        normal_inputs = make_contracts(False)
        reversed_inputs = make_contracts(True)
        normal_plan = m.resolve_trial_plan(
            *normal_inputs,
            seed=1001,
            plan_id="trial.alpha.001",
            runtime_mode=m.RuntimeMode.PARTICIPANT,
        )
        reversed_plan = m.resolve_trial_plan(
            *reversed_inputs,
            seed=1001,
            plan_id="trial.alpha.001",
            runtime_mode=m.RuntimeMode.PARTICIPANT,
        )

        self.assertEqual(normal_plan.canonical_json(), reversed_plan.canonical_json())
        self.assertEqual(normal_plan.content_digest, reversed_plan.content_digest)
        self.assertEqual(
            normal_plan.provenance_digests,
            reversed_plan.provenance_digests,
        )

    def test_meaningful_content_change_changes_affected_digest(self):
        study, scenario, condition, lab, manifest = make_contracts()
        changed_raw = scenario_raw()
        changed_raw["ego"]["target_speed_mps"] = 13.0
        changed = m.ScenarioDefinition("scenario.alpha", changed_raw)

        original_plan = m.resolve_trial_plan(
            study,
            scenario,
            condition,
            lab,
            manifest,
            seed=1001,
            plan_id="trial.alpha.001",
            runtime_mode=m.RuntimeMode.PARTICIPANT,
        )
        changed_plan = m.resolve_trial_plan(
            study,
            changed,
            condition,
            lab,
            manifest,
            seed=1001,
            plan_id="trial.alpha.001",
            runtime_mode=m.RuntimeMode.PARTICIPANT,
        )
        self.assertNotEqual(scenario.content_digest, changed.content_digest)
        self.assertNotEqual(original_plan.content_digest, changed_plan.content_digest)
        self.assertNotEqual(
            original_plan.provenance_digests["scenario"],
            changed_plan.provenance_digests["scenario"],
        )
        self.assertEqual(
            original_plan.provenance_digests["condition"],
            changed_plan.provenance_digests["condition"],
        )


class ResolvedTrialPlanTests(unittest.TestCase):
    def test_plan_is_immutable_and_snapshots_are_complete(self):
        plan = resolve()
        self.assertEqual(
            set(plan.snapshot),
            {
                "schema",
                "plan_id",
                "seed",
                "runtime_mode",
                "study",
                "scenario",
                "condition",
                "lab_profile",
                "scene_interface_manifest",
                "resolved_capabilities",
                "provenance_digests",
            },
        )
        self.assertEqual(plan.study_snapshot["study_id"], "study.alpha")
        self.assertEqual(plan.scenario_snapshot["scenario_name"], "scenario.alpha")
        self.assertEqual(plan.condition_snapshot["condition_id"], "condition.control")
        self.assertEqual(plan.lab_profile_snapshot["profile_id"], "lab.alpha")
        self.assertEqual(plan.scene_manifest_snapshot["manifest_id"], "highway_v4")
        self.assertEqual(plan.resolved_capabilities["gaze_2d"], "eye.primary")

        with self.assertRaises(FrozenInstanceError):
            plan.seed = 2
        with self.assertRaises(TypeError):
            plan.scenario_snapshot["scenario_name"] = "changed"
        with self.assertRaises(TypeError):
            plan.scenario_snapshot["ego"]["target_lane"] = "left"
        with self.assertRaises(AttributeError):
            plan.scenario_snapshot["events"].append({})

        detached = plan.to_dict()
        detached["scenario"]["ego"]["target_lane"] = "right"
        self.assertEqual(plan.scenario_snapshot["ego"]["target_lane"], "center")

    def test_plan_rejects_provenance_that_does_not_match_its_snapshots(self):
        plan = resolve()
        bad_digests = dict(plan.provenance_digests)
        bad_digests["scenario"] = "0" * 64
        with self.assertRaisesRegex(m.ContractValidationError, "do not match"):
            m.ResolvedTrialPlan(
                plan_id=plan.plan_id,
                seed=plan.seed,
                runtime_mode=plan.runtime_mode,
                study_snapshot=plan.study_snapshot,
                scenario_snapshot=plan.scenario_snapshot,
                condition_snapshot=plan.condition_snapshot,
                lab_profile_snapshot=plan.lab_profile_snapshot,
                scene_manifest_snapshot=plan.scene_manifest_snapshot,
                resolved_capabilities=plan.resolved_capabilities,
                provenance_digests=bad_digests,
            )


class SeparationInvariantTests(unittest.TestCase):
    def test_scenario_and_condition_snapshots_remain_separate(self):
        plan = resolve()
        self.assertFalse(
            {"warning", "decision", "factors", "condition_id"}
            .intersection(plan.scenario_snapshot)
        )
        self.assertFalse(
            {"ego", "traffic", "events", "scenario_name"}
            .intersection(plan.condition_snapshot)
        )

        mixed_scenario = scenario_raw()
        mixed_scenario["warning"] = {"enabled": True}
        with self.assertRaises(m.ContractValidationError):
            m.ScenarioDefinition("scenario.alpha", mixed_scenario)

        mixed_condition = condition_raw()
        mixed_condition["traffic"] = {"CenterFrontVehicle": {}}
        with self.assertRaises(m.ContractValidationError):
            m.ConditionDefinition("condition.control", mixed_condition)


class ValidationTests(unittest.TestCase):
    def test_required_capability_resolution_fails_closed(self):
        study, scenario, condition, _, manifest = make_contracts()

        missing = m.LabProfile("lab.missing", {})
        with self.assertRaisesRegex(m.ContractValidationError, "missing"):
            m.resolve_trial_plan(
                study,
                scenario,
                condition,
                missing,
                manifest,
                seed=1,
                plan_id="trial.missing",
                runtime_mode=m.RuntimeMode.PARTICIPANT,
            )

        ambiguous = m.LabProfile(
            "lab.ambiguous", {"gaze_2d": ("eye.a", "eye.b")}
        )
        with self.assertRaisesRegex(m.ContractValidationError, "ambiguous"):
            m.resolve_trial_plan(
                study,
                scenario,
                condition,
                ambiguous,
                manifest,
                seed=1,
                plan_id="trial.ambiguous",
                runtime_mode=m.RuntimeMode.PARTICIPANT,
            )

        unknown_study, _, _, lab, _ = make_contracts(
            required_capabilities=("unknown_capability",)
        )
        with self.assertRaisesRegex(m.ContractValidationError, "unknown_capability"):
            m.resolve_trial_plan(
                unknown_study,
                scenario,
                condition,
                lab,
                manifest,
                seed=1,
                plan_id="trial.unknown",
                runtime_mode=m.RuntimeMode.PARTICIPANT,
            )

        with self.assertRaisesRegex(m.ContractValidationError, "Duplicate capability"):
            m.LabProfile(
                "lab.duplicate",
                [("gaze_2d", "eye.a"), ("gaze_2d", "eye.b")],
            )

    def test_unknown_selections_missing_roles_and_invalid_seeds_fail(self):
        study, _, condition, lab, manifest = make_contracts()
        unknown_scenario = m.ScenarioDefinition(
            "scenario.other", {"scenario_name": "scenario.other", "events": []}
        )
        with self.assertRaisesRegex(m.ContractValidationError, "not referenced"):
            m.resolve_trial_plan(
                study,
                unknown_scenario,
                condition,
                lab,
                manifest,
                seed=1,
                plan_id="trial.bad_selection",
                runtime_mode=m.RuntimeMode.PARTICIPANT,
            )

        missing_role_manifest = m.SceneInterfaceManifest(
            "highway.missing", {"ego_vehicle": "/World/WizardVehicle1/Vehicle"}
        )
        _, scenario, _, _, _ = make_contracts()
        with self.assertRaisesRegex(m.ContractValidationError, "driver_camera"):
            m.resolve_trial_plan(
                study,
                scenario,
                condition,
                lab,
                missing_role_manifest,
                seed=1,
                plan_id="trial.missing_role",
                runtime_mode=m.RuntimeMode.PARTICIPANT,
            )

        with self.assertRaises(m.ContractValidationError):
            m.resolve_trial_plan(
                study,
                scenario,
                condition,
                lab,
                manifest,
                seed=True,
                plan_id="trial.bad_seed",
                runtime_mode=m.RuntimeMode.PARTICIPANT,
            )


class PurityBoundaryTests(unittest.TestCase):
    def test_module_has_no_forbidden_runtime_imports(self):
        source_path = Path(MODULE_DIR) / "platform_contracts.py"
        tree = ast.parse(source_path.read_text(encoding="utf-8"))
        imported_roots = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                imported_roots.update(alias.name.split(".", 1)[0] for alias in node.names)
            elif isinstance(node, ast.ImportFrom) and node.module:
                imported_roots.add(node.module.split(".", 1)[0])

        forbidden = {
            "carb",
            "omni",
            "pxr",
            "requests",
            "socket",
            "torch",
            "websockets",
        }
        self.assertTrue(imported_roots.isdisjoint(forbidden), imported_roots & forbidden)
        self.assertEqual(
            imported_roots,
            {
                "__future__",
                "condition_model",
                "dataclasses",
                "device_contracts",
                "hashlib",
                "json",
                "math",
                "re",
                "runtime_mode",
                "scenario_model",
                "types",
                "typing",
            },
        )


class DeviceEnabledContractTests(unittest.TestCase):
    @staticmethod
    def profile(policy=dc.LossPolicy.ABORT):
        channel = dc.ChannelDescriptor("gaze.x", "normalized")
        descriptor = dc.DeviceDescriptor(
            dc.DeviceIdentity("eye.primary", "simulated.input.v1", "simulator", "a" * 64),
            "1.0.0", dc.Direction.INPUT, (channel,),
            supported_loss_policies=(policy,), maximum_rate_hz=120, minimum_latency_ns=10,
        )
        requirement = dc.CapabilityRequirement(
            "gaze_2d", True, dc.Direction.INPUT, (channel,), policy,
            adapter_id="simulated.input.v1", device_id="eye.primary",
            required_rate_hz=60, maximum_latency_ns=20,
        )
        binding = dc.ExplicitBinding("eye.binding", "gaze_2d", descriptor, None, policy, 16)
        return m.LabProfileV2("lab.alpha", (requirement,), (binding,))

    def test_v1_and_plan_v2_canonical_output_remain_unchanged(self):
        before = resolve().canonical_json()
        self.assertEqual(before, resolve().canonical_json())
        self.assertEqual(m.LabProfile.SCHEMA, "llm_pda_lab_profile_v1")
        self.assertEqual(m.ResolvedTrialPlan.SCHEMA, "llm_pda_resolved_trial_plan_v2")

    def test_v2_resolution_and_plan_v3_freeze_explicit_binding(self):
        base = resolve()
        profile = self.profile()
        plan = m.resolve_trial_plan_v3(base, profile, device_seed=17)
        self.assertEqual(plan.schema, "llm_pda_resolved_trial_plan_v3")
        self.assertEqual(plan.runtime_mode, base.runtime_mode)
        self.assertEqual(plan.to_dict()["resolved_device_bindings"]["gaze_2d"]["binding_id"], "eye.binding")

    def test_migration_requires_all_absent_device_facts(self):
        with self.assertRaises(m.ContractValidationError):
            m.migrate_lab_profile_v1_to_v2(make_contracts()[3], requirements=(), bindings=())
        profile = self.profile()
        migrated, report = m.migrate_lab_profile_v1_to_v2(
            make_contracts()[3], requirements=profile.requirements, bindings=profile.bindings
        )
        self.assertEqual(migrated, profile)
        self.assertEqual(report.target_schema, "llm_pda_lab_profile_v2")

    def test_later_phase_runtime_types_are_absent(self):
        later_phase_types = {
            "ActorOwnershipRegistry",
            "DeviceHub",
            "EgoControlAuthority",
            "OmniverseWorldAdapter",
            "PlatformRuntime",
            "StudyService",
            "TrafficProvider",
            "WorldPort",
        }
        self.assertTrue(later_phase_types.isdisjoint(vars(m)))
        self.assertTrue(later_phase_types.isdisjoint(m.__all__))


if __name__ == "__main__":
    unittest.main()
