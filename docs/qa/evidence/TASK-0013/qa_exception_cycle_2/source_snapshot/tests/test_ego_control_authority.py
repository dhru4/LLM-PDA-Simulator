from __future__ import annotations

import ast
from dataclasses import FrozenInstanceError
from pathlib import Path
import unittest

try:
    from _bootstrap import MODULE_DIR, import_pure
except ModuleNotFoundError:
    from tests._bootstrap import MODULE_DIR, import_pure


m = import_pure("ego_control_authority")
runtime_mode = import_pure("runtime_mode")


class FakeActuator:
    def __init__(self):
        self.automation_active = False
        self.trace = []

    def reset(self, config):
        self.trace.append(("reset", dict(config)))
        self.automation_active = False

    def start_automation(self, config):
        self.trace.append(("start_automation", dict(config)))
        self.automation_active = True

    def release_to_manual(self):
        self.trace.append(("release_to_manual",))
        self.automation_active = False

    def update(self, dt):
        self.trace.append(("update", float(dt)))

    def control_snapshot(self):
        return {"accelerator": 0.2, "brake0": 0.0, "steer": 0.0}

    def shutdown(self):
        self.trace.append(("shutdown",))


def authority():
    actuator = FakeActuator()
    return m.EgoControlAuthority(actuator, runtime_mode.RuntimeMode.VALIDATION), actuator


class EgoAuthorityContractTests(unittest.TestCase):
    def test_source_categories_are_representable_without_adapters(self):
        value, _ = authority()
        self.assertEqual(
            {item.category for item in value.sources()}, set(m.EgoSourceCategory)
        )
        self.assertEqual(len(value.sources()), 6)
        tree = ast.parse((Path(MODULE_DIR) / "ego_control_authority.py").read_text(encoding="utf-8"))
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


class EgoAuthorityExclusivityTests(unittest.TestCase):
    def test_unregistered_stale_and_conflicting_sources_fail_closed(self):
        value, _ = authority()
        lease = value.acquire("automation")
        with self.assertRaises(m.EgoAuthorityError):
            value.acquire("missing")
        with self.assertRaises(m.EgoAuthorityError):
            value.acquire("keyboard-manual")
        request = value.request_command(lease, "update", time_s=0.1)
        value.advance_epoch()
        with self.assertRaises(m.EgoAuthorityError):
            value.authorize_command(request, lease)
        value.set_source_health("automation", False)
        with self.assertRaises(m.EgoAuthorityError):
            value.acquire("automation")


class EgoAuthorityProvenanceTests(unittest.TestCase):
    def test_physical_input_is_evidence_not_implicit_transfer(self):
        value, _ = authority()
        value.acquire("automation")
        value.record_physical_input(
            "keyboard-manual", channel="steer", value=0.2,
            threshold=0.05, time_s=2.0,
        )
        self.assertEqual(value.active_source_id, "automation")
        self.assertEqual(
            value.provenance_records()[-1].fact, m.ControlFact.PHYSICAL_INPUT_DETECTED
        )

    def test_four_control_facts_are_distinct_and_epoch_scoped(self):
        value, _ = authority()
        value.acquire("automation", time_s=0.0)
        value.request_takeover(time_s=1.0)
        value.record_physical_input(
            "keyboard-manual", channel="brake0", value=0.2,
            threshold=0.05, time_s=1.1,
        )
        value.start_automation({}, time_s=1.2)
        value.release_to_manual(time_s=1.3, reason="tor_release")
        facts = {record.fact for record in value.provenance_records()}
        self.assertEqual(facts, set(m.ControlFact))
        self.assertTrue(all(record.epoch == 0 for record in value.provenance_records()))
        self.assertTrue(all(record.runtime_mode is runtime_mode.RuntimeMode.VALIDATION for record in value.provenance_records()))
        request = value.control_requests()[0]
        command = value.authorized_commands()[0]
        with self.assertRaises(FrozenInstanceError):
            request.operation = "changed"
        with self.assertRaises(FrozenInstanceError):
            command.request = request
        with self.assertRaises(FrozenInstanceError):
            value.provenance_records()[0].epoch = 99


class EgoAuthorityLifecycleTests(unittest.TestCase):
    def test_reset_invalidates_stale_requests_and_shutdown_is_idempotent(self):
        value, actuator = authority()
        old_lease = value.acquire("automation")
        old_request = value.request_command(old_lease, "update", time_s=0.0)
        value.advance_epoch()
        with self.assertRaises(m.EgoAuthorityError):
            value.authorize_command(old_request, old_lease)
        value.acquire("keyboard-manual")
        value.reset({"target_speed_mps": 12.0})
        value.shutdown()
        value.shutdown()
        self.assertEqual([item[0] for item in actuator.trace].count("shutdown"), 1)
        self.assertEqual([item[0] for item in actuator.trace].count("reset"), 1)


class LaterPhaseBoundaryTests(unittest.TestCase):
    def test_no_u1_u2_or_external_adapter_implementation(self):
        source = (Path(MODULE_DIR) / "ego_control_authority.py").read_text(encoding="utf-8")
        for forbidden in (
            "import hid", "import serial", "import socket", "import requests",
            "import can", "import rospy", "import rclpy", "websocket", "vendor_sdk",
        ):
            self.assertNotIn(forbidden, source.lower())
        self.assertNotIn("connect(", source)
        self.assertNotIn("disconnect(", source)


if __name__ == "__main__":
    unittest.main()
