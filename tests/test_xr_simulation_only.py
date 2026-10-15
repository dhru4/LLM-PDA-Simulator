"""Task 9 offline presentation and unchanged PC-authority contracts; no headset claim."""
from pathlib import Path
import shutil
import subprocess
import unittest

ROOT = Path(__file__).resolve().parents[1]


class SimulationOnlyXRTests(unittest.TestCase):
    def run_node(self, names):
        executable = shutil.which("node")
        self.assertIsNotNone(executable, "Node is required for participant JS validation")
        result = subprocess.run(
            [executable, "--test", "--test-reporter=tap", *[
                str(ROOT / "clients/xr_participant/tests" / name) for name in names]],
            cwd=ROOT, capture_output=True, text=True, timeout=120, check=False)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_focused_simulation_only_js(self):
        self.run_node(["simulation_only.test.mjs"])

    def test_existing_participant_js_regressions(self):
        self.run_node(["app.test.mjs", "media.test.mjs", "input.test.mjs", "security.test.mjs"])

    def test_pc_selection_preparation_start_without_xr_dependency(self):
        from test_study_service import FakeManager, m, contracts, runtime_module

        class Manager(FakeManager):
            def prepare_warning(self, context):
                self.trace.append(("warning", context))
                return {"status": "PREPARED"}

        manager = Manager(object())
        service = m.StudyService.for_stage(object(), manager_factory=lambda _: manager)
        self.addCleanup(service.shutdown)
        scenario = {"scenario_name": "pc-selected"}
        condition = {"condition_id": "fixed"}
        context = {"trial_number": 1}
        # Actual PC facade/runtime has no browser/media dependency. Its original
        # prerequisite still rejects START before selection/preparation.
        with self.assertRaises(runtime_module.CommandRejectedError):
            service.run(experiment_context=context)
        self.assertTrue(service.prepare_trial(scenario, condition)[0])
        self.assertEqual(service.prepare_warning(context), {"status": "PREPARED"})
        self.assertEqual(service.status().state, runtime_module.RuntimeState.ARMED)
        service.run(experiment_context=context)
        self.assertEqual(service.status().state, runtime_module.RuntimeState.RUNNING)
        self.assertEqual(manager.trace, [
            ("prepare", scenario, condition, contracts.RuntimeMode.PARTICIPANT),
            ("warning", context), ("start", context)])


if __name__ == "__main__":
    unittest.main()
