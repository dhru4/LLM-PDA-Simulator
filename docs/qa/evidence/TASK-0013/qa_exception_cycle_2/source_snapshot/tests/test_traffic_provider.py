from __future__ import annotations

import unittest

try:
    from _bootstrap import import_pure
except ModuleNotFoundError:
    from tests._bootstrap import import_pure


world = import_pure("world_port")
ownership = import_pure("actor_ownership")
traffic_module = import_pure("traffic_provider")


PATHS = {
    "CenterFrontVehicle": "/World/DrivingDemo/CenterFrontVehicle",
    "CenterRearVehicle": "/World/DrivingDemo/CenterRearVehicle",
    "LeftFrontVehicle": "/World/DrivingDemo/LeftFrontVehicle",
    "LeftRearVehicle": "/World/DrivingDemo/LeftRearVehicle",
    "RightFrontVehicle": "/World/DrivingDemo/RightFrontVehicle",
    "RightRearVehicle": "/World/DrivingDemo/RightRearVehicle",
}


class FakeWorld:
    def __init__(self, registry):
        self.registry = registry
        self.positions = {name: (0.0, 0.0, float(index * 100))
                          for index, name in enumerate(PATHS)}
        self.commands = []

    def read_actor(self, actor_id):
        return world.ActorReadModel(actor_id, self.positions[actor_id])

    def commit(self, commands):
        results = []
        for command in commands:
            self.registry.record_apply(command.authorization)
            self.commands.append(command)
            if isinstance(command.mutation, world.SetPositionCommand):
                self.positions[command.authorization.actor_id] = command.mutation.position_units
            results.append(world.CommandResult(
                command.authorization.actor_id, type(command.mutation).__name__, True
            ))
        return tuple(results)


def provider_fixture():
    registry = ownership.ActorOwnershipRegistry("trial")
    fake = FakeWorld(registry)
    provider = traffic_module.DeterministicTrafficProvider(fake, registry, PATHS, 0.01)
    provider.attach()
    return provider, fake, registry


class TrafficProviderParityTests(unittest.TestCase):
    def test_placement_ramp_step_and_reset_match_reference(self):
        provider, fake, _ = provider_fixture()
        cfg = {}
        resolved = {}
        lanes = {"left": -3.5, "center": 0.0, "right": 3.5}
        for index, name in enumerate(PATHS):
            cfg[name] = {
                "enabled": name != "RightRearVehicle",
                "lane": ("center", "center", "left", "left", "right", "right")[index],
                "speed_mps": 8.0 + index,
            }
            resolved[name] = {"center_z_m": 20.0 + index}
        provider.apply(cfg, resolved, lanes)
        self.assertFalse(provider.is_enabled("RightRearVehicle"))
        self.assertEqual(fake.positions["LeftFrontVehicle"], (-350.0, 0.0, 2200.0))
        current, target = provider.command_speed("CenterFrontVehicle", 2.0, 3.0, 1.0)
        self.assertEqual((current, target), (8.0, 2.0))
        vehicle = provider.traffic["CenterFrontVehicle"]
        # Baseline equation: 8 m/s decelerating at 3 m/s^2 for 1 s => 6.5 m.
        z_units, speed = provider.motion_at(vehicle, 2.0)
        self.assertAlmostEqual(z_units, 3450.0)
        self.assertAlmostEqual(speed, 5.0)
        # After the 2 s ramp: 10 m acceleration distance, then 2 m/s.
        z_units, speed = provider.motion_at(vehicle, 4.0)
        self.assertAlmostEqual(z_units, 4000.0)
        self.assertAlmostEqual(speed, 2.0)
        provider.step(2.0)
        self.assertEqual(fake.positions["CenterFrontVehicle"], (0.0, 0.0, 3450.0))
        provider.reset()
        self.assertEqual(fake.positions["CenterFrontVehicle"], (0.0, 0.0, 2000.0))
        self.assertEqual(vehicle["current_speed_mps"], 8.0)
        self.assertEqual(provider.snapshot().seed, "none")


class TrafficProviderOwnershipTests(unittest.TestCase):
    def test_mutation_requires_exact_current_epoch_lease(self):
        provider, fake, registry = provider_fixture()
        old = provider._leases["CenterFrontVehicle"]
        registry.reset_epoch()
        with self.assertRaises(ownership.OwnershipError):
            fake.commit((world.AuthorizedWorldCommand(
                old, world.SetPositionCommand((0.0, 0.0, 1.0))
            ),))
        with self.assertRaises(RuntimeError):
            provider.step(1.0)
        provider.reacquire_current_epoch()
        provider.step(1.0)
        self.assertEqual(len(registry.active_leases()), 6)


if __name__ == "__main__":
    unittest.main()
