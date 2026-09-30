"""Pure deterministic compatibility provider for the six baseline traffic actors."""
from __future__ import annotations

from dataclasses import dataclass
from typing import ClassVar, Mapping, Protocol, runtime_checkable

from .actor_ownership import ActorOwnershipRegistry
from .world_port import (
    AuthorizedWorldCommand,
    MutationAuthorization,
    PrepareKinematicCommand,
    SetCollisionCommand,
    SetPositionCommand,
    SetVisibilityCommand,
    WorldPort,
)


@dataclass(frozen=True)
class TrafficProviderSnapshot:
    provider_id: str
    seed: str
    epoch: int
    actors: tuple[tuple[str, tuple[tuple[str, object], ...]], ...]


@runtime_checkable
class TrafficProvider(Protocol):
    def attach(self) -> None: ...
    def apply(self, scenario_traffic: Mapping[str, Mapping[str, object]],
              resolved: Mapping[str, Mapping[str, float | None]],
              lane_x_m: Mapping[str, float]) -> None: ...
    def command_speed(self, target: str, target_speed_mps: float,
                      rate_mps2: float, event_time_s: float) -> tuple[float, float]: ...
    def step(self, simulation_time_s: float) -> None: ...
    def reset(self) -> None: ...
    def stop(self) -> None: ...
    def snapshot(self) -> TrafficProviderSnapshot: ...


class DeterministicTrafficProvider:
    """Preserves the M8 kinematic equations and actor iteration order exactly."""

    PROVIDER_ID: ClassVar[str] = "deterministic-traffic"
    SEED: ClassVar[str] = "none"
    MUTATION_SCOPE: ClassVar[str] = "world"

    def __init__(self, world: WorldPort, ownership: ActorOwnershipRegistry,
                 actor_paths: Mapping[str, str], meters_per_unit: float) -> None:
        if float(meters_per_unit) <= 0.0:
            raise ValueError("meters_per_unit must be positive.")
        self.world = world
        self.ownership = ownership
        self.actor_paths = dict(actor_paths)
        self.meters_per_unit = float(meters_per_unit)
        self.traffic: dict[str, dict[str, object]] = {}
        self._leases: dict[str, MutationAuthorization] = {}
        self._attached = False

    def attach(self) -> None:
        if self._attached:
            raise RuntimeError("DeterministicTrafficProvider is already attached.")
        for name, path in self.actor_paths.items():
            read = self.world.read_actor(name)
            x, y, z = read.position_units
            self.ownership.register(
                name, "traffic", path, self.PROVIDER_ID, (self.MUTATION_SCOPE,)
            )
            lease = self.ownership.acquire(name, self.PROVIDER_ID, self.MUTATION_SCOPE)
            self._leases[name] = lease
            self.world.commit((AuthorizedWorldCommand(lease, PrepareKinematicCommand()),))
            self.traffic[name] = {
                "scene_y_units": float(y),
                "start_x_units": float(x),
                "start_y_units": float(y),
                "start_z_units": float(z),
                "base_speed_mps": 0.0,
                "current_speed_mps": 0.0,
                "enabled": True,
                "motion_origin_time_s": 0.0,
                "motion_origin_z_units": float(z),
                "motion_initial_speed_mps": 0.0,
                "motion_target_speed_mps": 0.0,
                "motion_rate_mps2": 0.0,
            }
        self._attached = True

    def reacquire_current_epoch(self) -> None:
        self._leases = {
            name: self.ownership.acquire(name, self.PROVIDER_ID, self.MUTATION_SCOPE)
            for name in self.actor_paths
        }

    def _command(self, name: str, mutation: object) -> None:
        lease = self._leases.get(name)
        if lease is None:
            raise RuntimeError(f"No traffic mutation lease for {name!r}.")
        self.world.commit((AuthorizedWorldCommand(lease, mutation),))

    def is_enabled(self, name: str) -> bool:
        vehicle = self.traffic.get(name)
        return bool(vehicle and vehicle.get("enabled", False))

    @staticmethod
    def reset_vehicle_motion(vehicle: dict[str, object]) -> None:
        vehicle["motion_origin_time_s"] = 0.0
        vehicle["motion_origin_z_units"] = vehicle["start_z_units"]
        vehicle["motion_initial_speed_mps"] = vehicle["base_speed_mps"]
        vehicle["motion_target_speed_mps"] = vehicle["base_speed_mps"]
        vehicle["motion_rate_mps2"] = 0.0
        vehicle["current_speed_mps"] = vehicle["base_speed_mps"]

    def motion_at(self, vehicle: dict[str, object], time_s: float) -> tuple[float, float]:
        t = max(0.0, float(time_s) - float(vehicle["motion_origin_time_s"]))
        z0_units = float(vehicle["motion_origin_z_units"])
        v0 = float(vehicle["motion_initial_speed_mps"])
        vt = float(vehicle["motion_target_speed_mps"])
        rate = abs(float(vehicle["motion_rate_mps2"]))

        if rate <= 1e-9 or abs(vt - v0) <= 1e-9:
            distance_m = vt * t
            speed = vt
        else:
            accel = rate if vt > v0 else -rate
            t_to_target = abs(vt - v0) / rate
            if t <= t_to_target:
                distance_m = v0 * t + 0.5 * accel * t * t
                speed = v0 + accel * t
            else:
                accel_distance = v0 * t_to_target + 0.5 * accel * t_to_target * t_to_target
                distance_m = accel_distance + vt * (t - t_to_target)
                speed = vt

        z_units = z0_units + distance_m / self.meters_per_unit
        return z_units, max(0.0, float(speed))

    def apply(self, scenario_traffic: Mapping[str, Mapping[str, object]],
              resolved: Mapping[str, Mapping[str, float | None]],
              lane_x_m: Mapping[str, float]) -> None:
        units_per_meter = 1.0 / self.meters_per_unit
        for name, cfg in scenario_traffic.items():
            vehicle = self.traffic[name]
            if not bool(cfg["enabled"]):
                vehicle["enabled"] = False
                vehicle["base_speed_mps"] = 0.0
                vehicle["current_speed_mps"] = 0.0
                self.world.commit((
                    AuthorizedWorldCommand(self._leases[name], SetVisibilityCommand(False)),
                    AuthorizedWorldCommand(self._leases[name], SetCollisionCommand(False)),
                ))
                continue

            x_units = float(lane_x_m[str(cfg["lane"])]) * units_per_meter
            y_units = float(vehicle["scene_y_units"])
            z_units = float(resolved[name]["center_z_m"]) * units_per_meter
            self.world.commit((
                AuthorizedWorldCommand(self._leases[name], SetVisibilityCommand(True)),
                AuthorizedWorldCommand(self._leases[name], SetCollisionCommand(True)),
                AuthorizedWorldCommand(
                    self._leases[name], SetPositionCommand((x_units, y_units, z_units))
                ),
            ))
            vehicle["start_x_units"] = x_units
            vehicle["start_y_units"] = y_units
            vehicle["start_z_units"] = z_units
            vehicle["base_speed_mps"] = float(cfg["speed_mps"])
            vehicle["enabled"] = True
            self.reset_vehicle_motion(vehicle)

    def command_speed(self, target: str, target_speed_mps: float,
                      rate_mps2: float, event_time_s: float) -> tuple[float, float]:
        if target not in self.traffic:
            raise RuntimeError(f"Unknown traffic vehicle: {target}")
        vehicle = self.traffic[target]
        if not vehicle["enabled"]:
            return float(vehicle["current_speed_mps"]), float(vehicle["current_speed_mps"])
        z_units, current_speed = self.motion_at(vehicle, event_time_s)
        vehicle["motion_origin_time_s"] = float(event_time_s)
        vehicle["motion_origin_z_units"] = float(z_units)
        vehicle["motion_initial_speed_mps"] = float(current_speed)
        vehicle["motion_target_speed_mps"] = max(0.0, float(target_speed_mps))
        vehicle["motion_rate_mps2"] = abs(float(rate_mps2))
        vehicle["current_speed_mps"] = float(current_speed)
        return float(current_speed), float(target_speed_mps)

    def step(self, simulation_time_s: float) -> None:
        for name, vehicle in self.traffic.items():
            if not vehicle["enabled"]:
                continue
            new_z_units, speed = self.motion_at(vehicle, simulation_time_s)
            vehicle["current_speed_mps"] = speed
            self._command(name, SetPositionCommand((
                float(vehicle["start_x_units"]),
                float(vehicle["start_y_units"]),
                float(new_z_units),
            )))

    def reset(self) -> None:
        for name, vehicle in self.traffic.items():
            if not vehicle["enabled"]:
                continue
            self._command(name, SetPositionCommand((
                float(vehicle["start_x_units"]),
                float(vehicle["start_y_units"]),
                float(vehicle["start_z_units"]),
            )))
            self.reset_vehicle_motion(vehicle)

    def snapshot(self) -> TrafficProviderSnapshot:
        actors = tuple(
            (name, tuple((key, value) for key, value in vehicle.items()))
            for name, vehicle in self.traffic.items()
        )
        return TrafficProviderSnapshot(
            self.PROVIDER_ID, self.SEED, self.ownership.epoch, actors
        )

    def stop(self) -> None:
        for name in reversed(tuple(self.actor_paths)):
            lease = self._leases.pop(name, None)
            if lease is not None:
                self.ownership.release(lease)


__all__ = ["DeterministicTrafficProvider", "TrafficProvider", "TrafficProviderSnapshot"]
