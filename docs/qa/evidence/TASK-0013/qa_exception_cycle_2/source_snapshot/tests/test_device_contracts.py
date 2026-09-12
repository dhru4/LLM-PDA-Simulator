from dataclasses import FrozenInstanceError
import ast
import unittest

try:
    from _bootstrap import MODULE_DIR, import_pure
except ModuleNotFoundError:
    from tests._bootstrap import MODULE_DIR, import_pure

m = import_pure("device_contracts")


def descriptor(identity="a" * 64):
    return m.DeviceDescriptor(
        m.DeviceIdentity("sim.eye", "simulated.input.v1", "simulator", identity),
        "1.0.0", m.Direction.INPUT, (m.ChannelDescriptor("gaze.x", "normalized"),),
        supported_loss_policies=(m.LossPolicy.ABORT, m.LossPolicy.CONTINUE_DEGRADED),
    )


class DeviceContractTests(unittest.TestCase):
    def test_contracts_are_immutable_canonical_and_redacted(self):
        value = descriptor()
        self.assertEqual(value.to_dict()["identity"]["identity_hash"], "a" * 64)
        self.assertEqual(value.canonical_json(), descriptor().canonical_json())
        with self.assertRaises(FrozenInstanceError):
            value.adapter_version = "2"

    def test_policy_and_identity_validation_fail_closed(self):
        with self.assertRaises(m.DeviceContractError):
            m.DeviceIdentity("d", "a", "m", "raw-serial")
        with self.assertRaises(m.DeviceContractError):
            m.CapabilityRequirement("gaze", True, m.Direction.INPUT, (m.ChannelDescriptor("x", "u"),), m.LossPolicy.CONTINUE_DEGRADED)

    def test_module_has_no_runtime_vendor_or_transport_import(self):
        tree = ast.parse((MODULE_DIR / "device_contracts.py").read_text(encoding="utf-8"))
        roots = {node.names[0].name.split(".")[0] for node in ast.walk(tree) if isinstance(node, ast.Import)}
        self.assertTrue(roots.isdisjoint({"omni", "pxr", "socket", "serial", "requests"}))


if __name__ == "__main__":
    unittest.main()
