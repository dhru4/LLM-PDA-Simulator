from __future__ import annotations

import sys
import types
import unittest

try:
    from _bootstrap import import_pure
except ModuleNotFoundError:
    from tests._bootstrap import import_pure


if "pxr" not in sys.modules:
    pxr = types.ModuleType("pxr")
    pxr.Gf = types.SimpleNamespace(Vec3d=lambda value: value)
    pxr.UsdGeom = types.SimpleNamespace()
    sys.modules["pxr"] = pxr


m = import_pure("ego_controller")


class FakeAttr:
    def __init__(self, value=0.0):
        self.value = value

    def IsValid(self):
        return True

    def Set(self, value):
        self.value = value

    def Get(self):
        return self.value


def controller():
    value = m.EgoController.__new__(m.EgoController)
    value.accel_attr = FakeAttr()
    value.brake0_attr = FakeAttr()
    value.steer_attr = FakeAttr()
    value.target_gear_attr = FakeAttr()
    value.brake_attr = FakeAttr()
    value.brake1_attr = FakeAttr()
    value.handbrake_attr = FakeAttr()
    value.steer_left_attr = FakeAttr()
    value.steer_right_attr = FakeAttr()
    value.automation_active = True
    value._last_position_m = None
    value._last_controls = {"accelerator": 0.0, "brake0": 0.0, "steer": 0.0}
    value.config = {
        "target_speed_mps": 12.0,
        "target_lane": "center",
        "speed_deadband_mps": 0.2,
        "speed_kp_throttle": 0.06,
        "speed_kp_brake": 0.12,
        "speed_feedforward": 0.12,
        "max_throttle": 0.65,
        "max_brake": 0.60,
        "lane_hold_enabled": True,
        "lane_kp": 0.12,
        "heading_kp": 0.75,
        "max_steer": 0.22,
        "positive_steer_world_x_sign": 1.0,
    }
    value.speed_mps = lambda dt: 10.0
    value.world_pose = lambda: ((1.0, 0.0, 0.0), 0.0)
    return value


class EgoControllerTests(unittest.TestCase):
    def test_calibrated_update_values_remain_unchanged(self):
        value = controller()
        value.update(0.1)
        self.assertAlmostEqual(value.accel_attr.value, 0.24)
        self.assertAlmostEqual(value.brake0_attr.value, 0.0)
        self.assertAlmostEqual(value.steer_attr.value, -0.12)
        self.assertEqual(
            value._last_controls,
            {"accelerator": 0.24, "brake0": 0.0, "steer": -0.12},
        )
        self.assertTrue(all(
            attr.value == 0.0
            for attr in (
                value.brake_attr, value.brake1_attr, value.handbrake_attr,
                value.steer_left_attr, value.steer_right_attr,
            )
        ))

    def test_release_to_manual_clears_all_control_channels(self):
        value = controller()
        for attr in (
            value.accel_attr, value.brake0_attr, value.steer_attr,
            value.brake_attr, value.brake1_attr, value.handbrake_attr,
            value.steer_left_attr, value.steer_right_attr,
        ):
            attr.value = 0.5
        value.release_to_manual()
        self.assertFalse(value.automation_active)
        self.assertTrue(all(
            attr.value == 0.0
            for attr in (
                value.accel_attr, value.brake0_attr, value.steer_attr,
                value.brake_attr, value.brake1_attr, value.handbrake_attr,
                value.steer_left_attr, value.steer_right_attr,
            )
        ))


if __name__ == "__main__":
    unittest.main()
