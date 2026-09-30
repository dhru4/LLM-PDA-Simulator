from __future__ import annotations

import ast
import importlib.util
from pathlib import Path
import tempfile
import unittest

try:
    from _bootstrap import MODULE_DIR
except ModuleNotFoundError:
    from tests._bootstrap import MODULE_DIR


SCENARIO_MANAGER = MODULE_DIR / "scenario_manager.py"
PERCEPTION = MODULE_DIR / "perception.py"


class ScenarioManagerWiringTests(unittest.TestCase):
    def test_preparation_freezes_before_start_and_tor_reuses_snapshot(self):
        source = SCENARIO_MANAGER.read_text(encoding="utf-8")
        prepare = source[source.index("    def prepare_trial("):source.index("    def reset_traffic(")]
        self.assertLess(prepare.index("self._personalization_snapshot = None"),
                        prepare.index("self.apply_scenario(raw_scenario)"))
        run = source[source.index("    def run("):source.index("    def mark_hazard(")]
        self.assertLess(run.index("project_scenario_preparation(self.active_scenario).digest"),
                        run.index("self.preparation_status()[\"status\"]"))
        self.assertLess(run.index("project_scenario_preparation(self.active_scenario).digest"),
                        run.index("self.timeline.play()"))
        self.assertNotIn("activate_external_trial", run)
        reset = source[source.index("    def reset_all("):source.index("    def reset_trial(")]
        self.assertNotIn("self._personalization_snapshot = None", reset)
        tor = source[source.index("    def trigger_tor("):source.index("    def manual_handoff(")]
        prepared = tor[tor.index('if self.warning_execution_mode == "PREPARED":'):tor.index("            else:\n                self._trigger_live_external_warning")]
        self.assertIn("slot = self._running_warning", prepared)
        self.assertIn("plan = revision.artifact.plan_copy()", prepared)
        self.assertNotIn("self.prepared_warning()", prepared)
        self.assertNotIn("ObservationContext.create(", prepared)
        self.assertNotIn("build_warning_plan(", prepared)

    def test_manager_wires_single_world_ownership_and_traffic_seam(self):
        source = SCENARIO_MANAGER.read_text(encoding="utf-8")
        self.assertEqual(source.count("OmniverseWorldAdapter(stage, self.actor_ownership)"), 1)
        self.assertEqual(source.count("ActorOwnershipRegistry(run_id="), 1)
        self.assertEqual(source.count("DeterministicTrafficProvider("), 1)
        self.assertIn("self.traffic = self.traffic_provider.traffic", source)
        self.assertIn("self.traffic_provider.apply(", source)
        self.assertIn("self.traffic_provider.step(self.simulation_time)", source)
        update = source[source.index("    def _on_update"):]
        order = [
            "self.hmi.update(self.simulation_time)",
            "self.ego_authority.update(dt, time_s=self.simulation_time)",
            "self.traffic_provider.step(self.simulation_time)",
            "self.perception.update(dt, self.simulation_time)",
            "self.event_scheduler.update(",
            "self._sync_live_state(perception_state)",
            "self.logger.update(",
        ]
        offsets = [update.index(value) for value in order]
        self.assertEqual(offsets, sorted(offsets))

    def test_external_completion_drains_before_timeline_early_return(self):
        source = SCENARIO_MANAGER.read_text(encoding="utf-8")
        update = source[source.index("    def _on_update"):]
        self.assertLess(
            update.index("self._drain_external_decision()"),
            update.index("if not self.timeline.is_playing():"),
        )
        self.assertIn("ObservationContext.create(", source)
        self.assertIn("self.condition_manager.shutdown(self.simulation_time)", source)


class PerceptionBoundaryTests(unittest.TestCase):
    def test_perception_has_no_world_mutation_authority(self):
        source = PERCEPTION.read_text(encoding="utf-8")
        tree = ast.parse(source)
        imported = {
            node.module for node in ast.walk(tree)
            if isinstance(node, ast.ImportFrom) and node.module
        }
        self.assertNotIn("actor_ownership", imported)
        self.assertNotIn("world_port", imported)
        self.assertNotIn("traffic_provider", imported)
        for forbidden in ("acquire(", "commit(", "SetPositionCommand"):
            self.assertNotIn(forbidden, source)


class LaterPhaseBoundaryTests(unittest.TestCase):
    def test_no_alternate_backend_or_f4_types_leak(self):
        files = (
            "world_port.py", "actor_ownership.py", "traffic_provider.py",
            "omniverse_world_adapter.py", "scenario_manager.py",
        )
        combined = "\n".join((MODULE_DIR / name).read_text(encoding="utf-8") for name in files)
        for forbidden in (
            "Carla", "CARLA", "BeamNG", "Sumo", "SUMO",
        ):
            self.assertNotIn(forbidden, combined)
        adapter_importers = []
        for path in MODULE_DIR.glob("*.py"):
            if path.name == "omniverse_world_adapter.py":
                continue
            if "omniverse_world_adapter import" in path.read_text(encoding="utf-8"):
                adapter_importers.append(path.name)
        self.assertEqual(adapter_importers, ["scenario_manager.py"])


class PackagingBoundaryTests(unittest.TestCase):
    def test_direct_import_build_copies_exact_authoritative_scene_manifest(self):
        root = MODULE_DIR.parents[2]
        build_path = root / "tools" / "build_extension.py"
        spec = importlib.util.spec_from_file_location("f3_build_extension", build_path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        with tempfile.TemporaryDirectory() as directory:
            staged = module.stage_tree(Path(directory))
            packaged = staged / "scenes" / "highway_v4_interface.json"
            authoritative = root / "scenes" / "highway_v4_interface.json"
            self.assertTrue(packaged.is_file())
            self.assertEqual(packaged.read_bytes(), authoritative.read_bytes())
        source = SCENARIO_MANAGER.read_text(encoding="utf-8")
        self.assertIn('parents[1] / "scenes" / "highway_v4_interface.json"', source)
        self.assertIn('parents[3] / "scenes" / "highway_v4_interface.json"', source)


if __name__ == "__main__":
    unittest.main()
