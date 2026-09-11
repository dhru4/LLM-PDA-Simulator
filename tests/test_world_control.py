from __future__ import annotations

import ast
import json
from pathlib import Path
import sys
import types
import unittest

try:
    from _bootstrap import MODULE_DIR, ROOT, import_pure
except ModuleNotFoundError:
    from tests._bootstrap import MODULE_DIR, ROOT, import_pure


world = import_pure("world_port")
ownership = import_pure("actor_ownership")


class OwnershipRegistryTests(unittest.TestCase):
    def test_duplicate_overlapping_and_read_only_owners_fail_closed(self):
        registry = ownership.ActorOwnershipRegistry("run-1")
        registry.register("car-a", "traffic", "/World/A", "traffic-owner", ("world",))
        with self.assertRaises(ownership.OwnershipError):
            registry.register("car-a", "traffic", "/World/B", "other", ("world",))
        with self.assertRaises(ownership.OwnershipError):
            registry.register("car-b", "traffic", "/World/A", "other", ("world",))
        with self.assertRaises(ownership.OwnershipError):
            registry.register("car-child", "traffic", "/World/A/Child", "other", ("world",))
        with self.assertRaises(ownership.OwnershipError):
            registry.register("car-c", "traffic", "/World/C", "perception", ("world",))
        lease = registry.acquire("car-a", "traffic-owner", "world")
        with self.assertRaises(ownership.OwnershipError):
            registry.acquire("car-a", "traffic-owner", "world")
        with self.assertRaises(ownership.OwnershipError):
            registry.acquire("car-a", "ui", "world")
        registry.record_apply(lease)
        self.assertIn("reject", [event.action for event in registry.audit_events()])
        self.assertEqual(registry.audit_events()[-1].action, "apply")

    def test_reset_invalidates_epoch_leases_and_reverse_release(self):
        registry = ownership.ActorOwnershipRegistry("run-1")
        leases = []
        for name in ("a", "b", "c"):
            registry.register(name, "traffic", f"/World/{name}", "owner", ("world",))
            leases.append(registry.acquire(name, "owner", "world"))
        old_epoch = registry.epoch
        registry.reset_epoch()
        self.assertEqual(registry.epoch, old_epoch + 1)
        self.assertEqual(registry.active_leases(), ())
        releases = [e.actor_id for e in registry.audit_events() if e.action == "release"]
        self.assertEqual(releases, ["c", "b", "a"])
        with self.assertRaises(ownership.OwnershipError):
            registry.authorize(leases[0])


class WorldPortContractTests(unittest.TestCase):
    def test_pure_contract_has_no_forbidden_runtime_imports(self):
        forbidden = {"omni", "pxr", "carb", "socket", "requests", "torch", "websockets"}
        for filename in ("world_port.py", "actor_ownership.py", "traffic_provider.py"):
            tree = ast.parse((MODULE_DIR / filename).read_text(encoding="utf-8"))
            imported = set()
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    imported.update(alias.name.split(".")[0] for alias in node.names)
                elif isinstance(node, ast.ImportFrom) and node.module:
                    imported.add(node.module.split(".")[0])
            self.assertFalse(imported & forbidden, (filename, imported & forbidden))
        contract = world.SceneInterfaceContract(
            "m", "scene.usda", 0.01, (world.SceneRole("ego", "/World/Ego"),)
        )
        self.assertEqual(contract.SCHEMA, "llm_pda_scene_interface_manifest_v1")
        self.assertTrue(getattr(world.WorldPort, "_is_runtime_protocol", False))


class _Prim:
    def __init__(self, valid=True): self._valid = valid
    def IsValid(self): return self._valid


class _Layer:
    def __init__(self, identifier): self.identifier = identifier


class _Stage:
    def __init__(self, paths, units=0.01, root="highway_v4_physics.usda"):
        self.paths = set(paths); self.units = units; self.root = root
    def GetRootLayer(self): return _Layer(self.root)
    def GetPrimAtPath(self, path): return _Prim(path in self.paths)


def _adapter_module():
    pxr = types.ModuleType("pxr")
    class _Path:
        @staticmethod
        def IsValidPathString(value):
            return isinstance(value, str) and value.startswith("/") and " " not in value
    pxr.Sdf = types.SimpleNamespace(Path=_Path)
    pxr.Usd = types.SimpleNamespace()
    pxr.UsdGeom = types.SimpleNamespace(GetStageMetersPerUnit=lambda stage: stage.units)
    pxr.UsdPhysics = types.SimpleNamespace()
    sys.modules["pxr"] = pxr
    sys.modules.pop("llm_pda_simulator.omniverse_world_adapter", None)
    return import_pure("omniverse_world_adapter")


class SceneManifestTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = json.loads((ROOT / "scenes" / "highway_v4_interface.json").read_text())
        cls.contract = world.SceneInterfaceContract(
            cls.raw["manifest_id"], cls.raw["root_layer"], cls.raw["meters_per_unit"],
            tuple(world.SceneRole(
                item["role_id"], item["path"], item["required"], item["actor_kind"]
            ) for item in cls.raw["roles"]),
        )

    def test_highway_manifest_resolves_exact_protected_roles(self):
        adapter = _adapter_module()
        paths = [role.path for role in self.contract.roles if role.path]
        registry = ownership.ActorOwnershipRegistry()
        report = adapter.OmniverseWorldAdapter(_Stage(paths), registry).verify(self.contract)
        self.assertTrue(report.ok, report.errors)
        expected = {
            "/World/WizardVehicle1/Vehicle",
            "/World/WizardVehicle1/Vehicle/DriverCamera",
            "/World/WizardVehicle1/Vehicle/SimulatorCabin",
            "/World/WizardVehicle1/Vehicle/ChassisCollision",
            "/World/DrivingDemo/CenterFrontVehicle",
            "/World/DrivingDemo/CenterRearVehicle",
            "/World/DrivingDemo/LeftFrontVehicle",
            "/World/DrivingDemo/LeftRearVehicle",
            "/World/DrivingDemo/RightFrontVehicle",
            "/World/DrivingDemo/RightRearVehicle",
        }
        self.assertEqual({role.path for role in report.roles}, expected)

    def test_runtime_role_resolution_fails_closed(self):
        adapter = _adapter_module()
        paths = [role.path for role in self.contract.roles if role.path]
        registry = ownership.ActorOwnershipRegistry()
        missing = adapter.OmniverseWorldAdapter(_Stage(paths[:-1]), registry).verify(self.contract)
        self.assertFalse(missing.ok)
        wrong_units = adapter.OmniverseWorldAdapter(_Stage(paths, units=1.0), registry).verify(self.contract)
        self.assertFalse(wrong_units.ok)
        duplicate = world.SceneInterfaceContract(
            "bad", "highway_v4_physics.usda", 0.01,
            (world.SceneRole("a", "/World/A"), world.SceneRole("b", "/World/A")),
        )
        self.assertFalse(
            adapter.OmniverseWorldAdapter(_Stage(["/World/A"]), registry).verify(duplicate).ok
        )
        invalid = world.SceneInterfaceContract(
            "bad", "highway_v4_physics.usda", 0.01,
            (world.SceneRole("a", "not/absolute"),),
        )
        self.assertFalse(adapter.OmniverseWorldAdapter(_Stage([]), registry).verify(invalid).ok)


if __name__ == "__main__":
    unittest.main()
