import asyncio
import importlib.util
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
PROBE_PATH = ROOT / "tools" / "qa" / "task_0003_traffic_probe.py"
spec = importlib.util.spec_from_file_location("task_0003_traffic_probe", PROBE_PATH)
probe = importlib.util.module_from_spec(spec)
assert spec.loader is not None
spec.loader.exec_module(probe)


class Task0003TrafficProbeTests(unittest.TestCase):
    @staticmethod
    def _runtime_sample(xyz):
        return {
            "type_name": "Xform",
            "world_position_m": list(xyz),
            "world_aabb_m": probe.collision_aabb_from_root(xyz),
            "rigid_body": True,
            "rigid_body_enabled": True,
            "kinematic_enabled": True,
            "collision_enabled": True,
            "collision_envelope_valid": True,
            "collision_envelope_enabled": True,
        }

    def test_expected_center_rear_aabb_and_clearance(self):
        aabb = probe.collision_aabb_from_root((0.0, 0.0, -24.0))
        self.assertEqual(aabb, {
            "min": [-0.9, 0.0, -26.1],
            "max": [0.9, 1.2, -21.9],
        })
        ego = probe.collision_aabb_from_root((0.0, 0.0, 0.0))
        left_rear = probe.collision_aabb_from_root((-3.5, 0.0, -34.0))
        right_rear = probe.collision_aabb_from_root((3.5, 0.0, -40.0))
        self.assertFalse(probe.aabbs_intersect(aabb, ego))
        self.assertFalse(probe.aabbs_intersect(aabb, left_rear))
        self.assertFalse(probe.aabbs_intersect(aabb, right_rear))
        self.assertAlmostEqual(21.9 - 2.1, 19.8)

    def test_movement_and_reset_checks_are_numeric_and_fail_closed(self):
        movement = probe.movement_check([0, 0, -24], [0, 0, -16], 1.0, 8.0)
        self.assertTrue(movement["passed"])
        self.assertFalse(probe.movement_check([0, 0, -24], [0, 0, -15], 1.0, 8.0)["passed"])
        self.assertTrue(probe.reset_check([0, 0, -24], [0, 0, -24])["passed"])
        self.assertFalse(probe.reset_check([0, 0, -24], [0, 0, -23.9])["passed"])

    def test_complete_run_requires_six_moving_and_reset_traffic_actors(self):
        roots = {
            probe.TRAFFIC_PATHS[0]: (0.0, 0.0, 24.0),
            probe.TRAFFIC_PATHS[1]: (0.0, 0.0, -24.0),
            probe.TRAFFIC_PATHS[2]: (-3.5, 0.0, 34.0),
            probe.TRAFFIC_PATHS[3]: (-3.5, 0.0, -34.0),
            probe.TRAFFIC_PATHS[4]: (3.5, 0.0, 38.0),
            probe.TRAFFIC_PATHS[5]: (3.5, 0.0, -40.0),
        }
        initial = {
            probe.EGO_PATH: {
                "world_position_m": [0.0, 0.0, 0.0],
                "world_aabb_m": probe.collision_aabb_from_root((0.0, 0.0, 0.0)),
            }
        }
        speeds = {}
        for path, xyz in roots.items():
            initial[path] = {
                "world_position_m": list(xyz),
                "world_aabb_m": probe.collision_aabb_from_root(xyz),
            }
            speeds[path] = 8.0 if "Center" in path else 10.0
        later = {
            path: {"world_position_m": [xyz[0], xyz[1], xyz[2] + speeds[path]]}
            for path, xyz in roots.items()
        }
        reset = {
            path: {"world_position_m": list(xyz)} for path, xyz in roots.items()
        }
        evidence = probe.evaluate_run(initial, later, reset, 1.0, speeds)
        self.assertTrue(evidence["passed"])
        self.assertEqual(evidence["traffic_count"]["delta"], 1)

        later.pop(probe.NEW_TRAFFIC_PATH)
        failed = probe.evaluate_run(initial, later, reset, 1.0, speeds)
        self.assertFalse(failed["passed"])
        self.assertIn(probe.NEW_TRAFFIC_PATH, failed["missing_paths"])

    def test_lifecycle_evaluation_fails_closed_on_incomplete_restart(self):
        roots = {
            path: (float(index % 3) * 3.5, 0.0, 24.0 + index * 10.0)
            for index, path in enumerate(probe.TRAFFIC_PATHS)
        }
        initial = {
            probe.EGO_PATH: {
                "world_position_m": [0.0, 0.0, 0.0],
                "world_aabb_m": probe.collision_aabb_from_root((0.0, 0.0, 0.0)),
            },
            **{path: self._runtime_sample(xyz) for path, xyz in roots.items()},
        }
        speeds = {path: 8.0 for path in probe.TRAFFIC_PATHS}
        later = {
            path: {"world_position_m": [xyz[0], xyz[1], xyz[2] + 8.0]}
            for path, xyz in roots.items()
        }
        reset = {
            path: {"world_position_m": list(xyz)} for path, xyz in roots.items()
        }
        restart = {
            path: {"world_position_m": [xyz[0], xyz[1], xyz[2] + 8.0]}
            for path, xyz in roots.items()
            if path != probe.NEW_TRAFFIC_PATH
        }
        evidence = probe.evaluate_lifecycle(
            initial, later, reset, restart, 1.0, 1.0, speeds,
            list(probe.TRAFFIC_PATHS), 6, 6, (True, True),
        )
        self.assertFalse(evidence["passed"])
        self.assertNotIn(probe.NEW_TRAFFIC_PATH, evidence["restart_movement"])

    def test_orchestration_runs_prepare_reset_restart_and_reconnect(self):
        class Timeline:
            def __init__(self):
                self.playing = False

            def play(self):
                self.playing = True

            def stop(self):
                self.playing = False

            def is_playing(self):
                return self.playing

        class Ego:
            def __init__(self):
                self.automation_active = False

            def control_snapshot(self):
                return {"finite": True}

        class Stage:
            def __init__(self):
                self.manager = None
                self.factory_count = 0
                self.shutdown_count = 0

        starts = {
            probe.TRAFFIC_PATHS[0]: [0.0, 0.0, 24.0],
            probe.TRAFFIC_PATHS[1]: [0.0, 0.0, -24.0],
            probe.TRAFFIC_PATHS[2]: [-3.5, 0.0, 34.0],
            probe.TRAFFIC_PATHS[3]: [-3.5, 0.0, -34.0],
            probe.TRAFFIC_PATHS[4]: [3.5, 0.0, 38.0],
            probe.TRAFFIC_PATHS[5]: [3.5, 0.0, -40.0],
        }
        speeds = {
            path: 8.0 if "Center" in path else 10.0
            for path in probe.TRAFFIC_PATHS
        }

        class Manager:
            def __init__(self, stage):
                self.stage = stage
                self.stage.manager = self
                self.stage.factory_count += 1
                self.timeline = Timeline()
                self.ego_controller = Ego()
                self.traffic = {name: {} for name in probe.TRAFFIC_NAMES}
                self.simulation_time = 0.0
                self.positions = {path: list(xyz) for path, xyz in starts.items()}
                self.active_scenario = None

            def prepare_trial(self, scenario, _condition):
                self.active_scenario = scenario
                self.reset_trial()
                return True, [], [], {"prepared": True}

            def run(self, experiment_context=None):
                self.reset_trial()
                self.ego_controller.automation_active = True
                self.timeline.play()

            def reset_trial(self):
                self.timeline.stop()
                self.simulation_time = 0.0
                self.positions = {path: list(xyz) for path, xyz in starts.items()}
                return True

            def shutdown(self):
                self.timeline.stop()
                self.stage.shutdown_count += 1

        stage = Stage()

        async def update_once():
            manager = stage.manager
            if manager.timeline.is_playing():
                dt = 0.25
                manager.simulation_time += dt
                for path in probe.TRAFFIC_PATHS:
                    manager.positions[path][2] += speeds[path] * dt

        def snapshotter(_stage):
            snapshot = {
                probe.EGO_PATH: {
                    "world_position_m": [0.0, 0.0, 0.0],
                    "world_aabb_m": probe.collision_aabb_from_root((0.0, 0.0, 0.0)),
                }
            }
            snapshot.update({
                path: self._runtime_sample(tuple(stage.manager.positions[path]))
                for path in probe.TRAFFIC_PATHS
            })
            return snapshot

        scenario = {
            "traffic": {
                name: {"speed_mps": speeds[path]}
                for path, name in zip(probe.TRAFFIC_PATHS, probe.TRAFFIC_NAMES)
            }
        }
        evidence = asyncio.run(probe.execute_manager_lifecycle(
            manager_factory=Manager,
            stage=stage,
            raw_scenario=scenario,
            raw_condition={"condition_id": "no_warning_control"},
            update_once=update_once,
            snapshotter=snapshotter,
            traffic_root_counter=lambda _stage: list(probe.TRAFFIC_PATHS),
            run_id="offline-test",
        ))
        self.assertTrue(evidence["passed"])
        self.assertEqual(evidence["status"], "PASS")
        self.assertEqual(
            [phase["name"] for phase in evidence["phases"]],
            [
                "prepare_default", "first_movement", "reset",
                "restart_movement", "reconnect_duplicate_count",
            ],
        )
        self.assertEqual(stage.factory_count, 2)
        self.assertEqual(stage.shutdown_count, 2)

    def test_orchestration_failure_is_recorded_and_owned_manager_is_released(self):
        class FailingManager:
            def __init__(self, stage):
                self.stage = stage
                self.traffic = {}

            def prepare_trial(self, _scenario, _condition):
                return False, ["invalid"], [], {}

            def shutdown(self):
                self.stage["shutdown"] += 1

        async def update_once():
            return None

        stage = {"shutdown": 0}
        evidence = asyncio.run(probe.execute_manager_lifecycle(
            manager_factory=FailingManager,
            stage=stage,
            raw_scenario={},
            raw_condition={},
            update_once=update_once,
            snapshotter=lambda _stage: {},
            traffic_root_counter=lambda _stage: [],
            run_id="offline-failure",
        ))
        self.assertFalse(evidence["passed"])
        self.assertEqual(evidence["status"], "FAIL")
        self.assertEqual(evidence["exception"]["type"], "ProbeFailure")
        self.assertEqual(stage["shutdown"], 1)


if __name__ == "__main__":
    unittest.main()
