from __future__ import annotations

import ast
from pathlib import Path
import unittest

try:
    from _bootstrap import MODULE_DIR, import_pure
except ModuleNotFoundError:
    from tests._bootstrap import MODULE_DIR, import_pure


runtime_mode = import_pure("runtime_mode")
contracts = import_pure("platform_contracts")
runtime = import_pure("platform_runtime")
service_module = import_pure("study_service")


def definitions():
    return (
        contracts.StudyDefinition("study.f4", ("scenario.f4",), ("condition.f4",)),
        contracts.ScenarioDefinition("scenario.f4", {"scenario_name": "scenario.f4", "events": []}),
        contracts.ConditionDefinition("condition.f4", {
            "condition_id": "condition.f4",
            "decision": {"provider_id": "fixed"},
            "warning": {"enabled": False},
        }),
        contracts.LabProfile("lab.f4", {}),
        contracts.SceneInterfaceManifest("scene.f4", {"ego_vehicle": "/World/WizardVehicle1/Vehicle"}),
    )


class FakeManager:
    def __init__(self, stage):
        self.trace = []
        self.is_applied = False
        self.active_scenario = None

    def prepare_trial(self, scenario, condition=None, *, runtime_mode):
        self.trace.append(("prepare", runtime_mode, scenario, condition))
        self.is_applied = True
        self.active_scenario = scenario
        return True, [], [], {}

    def run(self, experiment_context=None):
        self.trace.append(("run", experiment_context))

    def shutdown(self):
        self.trace.append(("shutdown",))


class RuntimeModeContractTests(unittest.TestCase):
    def test_exact_modes_and_pure_import_boundary(self):
        self.assertEqual(
            list(runtime_mode.RuntimeMode.__members__),
            ["AUTHORING", "PARTICIPANT", "VALIDATION", "REPLAY"],
        )
        self.assertEqual(
            [item.value for item in runtime_mode.RuntimeMode],
            ["AUTHORING", "PARTICIPANT", "VALIDATION", "REPLAY"],
        )
        tree = ast.parse((Path(MODULE_DIR) / "runtime_mode.py").read_text(encoding="utf-8"))
        roots = {
            node.module.split(".", 1)[0]
            for node in ast.walk(tree)
            if isinstance(node, ast.ImportFrom) and node.module
        }
        roots.update(
            alias.name.split(".", 1)[0]
            for node in ast.walk(tree)
            if isinstance(node, ast.Import)
            for alias in node.names
        )
        self.assertTrue(roots.isdisjoint({"carb", "omni", "pxr", "requests", "socket"}))


class ResolvedPlanModeTests(unittest.TestCase):
    def test_mode_is_versioned_canonical_and_digest_bound(self):
        plans = [
            contracts.resolve_trial_plan(
                *definitions(), seed=11, plan_id="plan.f4", runtime_mode=mode
            )
            for mode in runtime_mode.RuntimeMode
        ]
        self.assertEqual(contracts.ResolvedTrialPlan.SCHEMA, "llm_pda_resolved_trial_plan_v2")
        self.assertEqual(contracts.ResolvedTrialPlan.VERSION, 2)
        self.assertEqual([p.snapshot["runtime_mode"] for p in plans], [m.value for m in runtime_mode.RuntimeMode])
        self.assertEqual(len({p.content_digest for p in plans}), 4)
        self.assertTrue(all('"runtime_mode"' in p.canonical_json() for p in plans))


class RuntimeModeLifecycleTests(unittest.TestCase):
    def _service(self):
        manager = FakeManager(object())
        service = service_module.StudyService.for_stage(
            object(), manager_factory=lambda stage: manager
        )
        service.load(*definitions())
        service.select_runtime_mode(runtime_mode.RuntimeMode.VALIDATION)
        self.assertTrue(service.validate().ok)
        self.assertTrue(service.preflight().ok)
        return service, manager

    def test_mode_is_explicit_and_frozen_through_arm_and_run(self):
        service, manager = self._service()
        plan = service.resolve(seed=12, plan_id="plan.f4.12")
        service.arm(plan.content_digest)
        service.start({"trial_number": 12})
        self.assertEqual(plan.runtime_mode, runtime_mode.RuntimeMode.VALIDATION)
        self.assertEqual(service.armed_plan.runtime_mode, runtime_mode.RuntimeMode.VALIDATION)
        self.assertEqual(service.status().runtime_mode, runtime_mode.RuntimeMode.VALIDATION)
        self.assertEqual(manager.trace[0][1], runtime_mode.RuntimeMode.VALIDATION)
        mode_details = [dict(event.details).get("runtime_mode") for event in service.events()]
        self.assertIn("VALIDATION", mode_details)

    def test_mode_change_is_rejected_after_resolution(self):
        service, _ = self._service()
        plan = service.resolve(seed=13, plan_id="plan.f4.13")
        with self.assertRaises(runtime.CommandRejectedError):
            service.select_runtime_mode(runtime_mode.RuntimeMode.REPLAY)
        service.arm(plan.content_digest)
        with self.assertRaises(runtime.CommandRejectedError):
            service.select_runtime_mode(runtime_mode.RuntimeMode.AUTHORING)
        service.start()
        with self.assertRaises(runtime.CommandRejectedError):
            service.select_runtime_mode(runtime_mode.RuntimeMode.PARTICIPANT)


if __name__ == "__main__":
    unittest.main()
