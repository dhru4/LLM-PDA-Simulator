import __main__
import math

from pxr import Gf, Usd, UsdGeom

from .scenario_model import TRAFFIC_PATHS, LANE_X_M, VEHICLE_LENGTH_M
from .ego_controller import EGO_PATH


ROAD_START_Z_M = -100.0
ROAD_END_Z_M = 500.0
MIN_CLOSING_SPEED_MPS = 0.10

LANE_WIDTH_M = 3.5
ROAD_LANE_HALF_WIDTH_M = 5.25
BETWEEN_LANE_BAND_M = 0.30
LANE_BOUNDARIES_M = (-1.75, 1.75)
NOMINAL_LANES = ("left", "center", "right")


def cleanup_legacy_perception_callbacks():
    """Release known Script Editor perception subscriptions when discoverable."""
    released = []
    for attr in (
        "_perception_subscription",
        "_perception_v2_subscription",
        "_perception_v3_subscription",
    ):
        try:
            if hasattr(__main__, attr):
                obj = getattr(__main__, attr)
                if obj is not None:
                    setattr(__main__, attr, None)
                    released.append(attr)
        except Exception:
            pass

    if released:
        print(
            "[LLM-PDA M8] Released legacy perception subscriptions: "
            + ", ".join(released)
        )
    return released


class PerceptionManager:
    """Read-only frame perception integrated into the M4 Scenario Manager.

    The core measurement approach is preserved from perception_v3.py:
    positions are read from USD world transforms and motion is independently
    estimated from observed frame-to-frame position changes.

    M4 extends V3 with explicit between_lanes/off_road classification and
    front/rear closing speed + TTC in every nominal lane.
    """

    def __init__(self, stage, meters_per_unit, traffic_enabled_getter=None):
        self.stage = stage
        self.meters_per_unit = float(meters_per_unit)
        self.traffic_enabled_getter = traffic_enabled_getter

        if self.meters_per_unit <= 0.0:
            raise RuntimeError("Stage meters-per-unit is invalid.")

        self.ego_prim = stage.GetPrimAtPath(EGO_PATH)
        if not self.ego_prim.IsValid():
            raise RuntimeError(f"Perception could not find ego prim: {EGO_PATH}")

        self.traffic_prims = {}
        missing = []
        for name, path in TRAFFIC_PATHS.items():
            prim = stage.GetPrimAtPath(path)
            if not prim.IsValid():
                missing.append(f"{name}: {path}")
            else:
                self.traffic_prims[name] = prim

        if missing:
            raise RuntimeError(
                "Perception could not find required traffic prims:\n"
                + "\n".join(missing)
            )

        self.previous_positions = {"ego": None}
        for name in TRAFFIC_PATHS:
            self.previous_positions[name] = None

        self.latest = None
        cleanup_legacy_perception_callbacks()
        print("[LLM-PDA M8] Integrated read-only PerceptionManager connected.")

    def shutdown(self):
        self.reset_history(clear_latest=True)
        print("[LLM-PDA M8] PerceptionManager shut down.")

    def reset_history(self, clear_latest=True):
        self.previous_positions["ego"] = None
        for name in TRAFFIC_PATHS:
            self.previous_positions[name] = None
        if clear_latest:
            self.latest = None

    def _traffic_enabled(self, name):
        if self.traffic_enabled_getter is None:
            return True
        try:
            return bool(self.traffic_enabled_getter(name))
        except Exception:
            return True

    @staticmethod
    def _round_optional(value, digits=2):
        if value is None:
            return None
        return round(float(value), digits)

    def _world_position_units(self, prim, cache):
        matrix = cache.GetLocalToWorldTransform(prim)
        p = matrix.ExtractTranslation()
        return {
            "x": float(p[0]),
            "y": float(p[1]),
            "z": float(p[2]),
        }

    def _to_meters(self, position_units):
        return {
            "x": position_units["x"] * self.meters_per_unit,
            "y": position_units["y"] * self.meters_per_unit,
            "z": position_units["z"] * self.meters_per_unit,
        }

    def _velocity(self, previous, current, dt):
        if previous is None or dt <= 0.0:
            return {
                "valid": False,
                "speed_mps": 0.0,
                "longitudinal_speed_mps": 0.0,
                "lateral_speed_mps": 0.0,
            }

        dx_m = (current["x"] - previous["x"]) * self.meters_per_unit
        dz_m = (current["z"] - previous["z"]) * self.meters_per_unit
        lateral = dx_m / dt
        longitudinal = dz_m / dt

        return {
            "valid": True,
            "speed_mps": math.hypot(lateral, longitudinal),
            "longitudinal_speed_mps": longitudinal,
            "lateral_speed_mps": lateral,
        }

    @staticmethod
    def classify_lane(x_m):
        """Return left/center/right/between_lanes/off_road."""
        x_m = float(x_m)

        if x_m < -ROAD_LANE_HALF_WIDTH_M or x_m > ROAD_LANE_HALF_WIDTH_M:
            return "off_road"

        for boundary in LANE_BOUNDARIES_M:
            if abs(x_m - boundary) <= BETWEEN_LANE_BAND_M:
                return "between_lanes"

        return min(
            LANE_X_M,
            key=lambda lane: abs(x_m - float(LANE_X_M[lane])),
        )

    @staticmethod
    def _heading_deg(prim, cache):
        matrix = cache.GetLocalToWorldTransform(prim)
        forward = matrix.TransformDir(Gf.Vec3d(0.0, 0.0, 1.0))
        horizontal = math.hypot(float(forward[0]), float(forward[2]))
        if horizontal <= 1e-8:
            return 0.0
        fx = float(forward[0]) / horizontal
        fz = float(forward[2]) / horizontal
        return math.degrees(math.atan2(fx, fz))

    def update(self, dt, simulation_time_s):
        dt = float(dt)
        if dt <= 0.0:
            return None

        cache = UsdGeom.XformCache(Usd.TimeCode.Default())

        ego_units = self._world_position_units(self.ego_prim, cache)
        ego_m = self._to_meters(ego_units)
        ego_velocity = self._velocity(
            self.previous_positions["ego"], ego_units, dt
        )
        self.previous_positions["ego"] = ego_units

        ego_lane = self.classify_lane(ego_m["x"])
        ego_heading_deg = self._heading_deg(self.ego_prim, cache)

        distance_to_end = ROAD_END_Z_M - ego_m["z"]
        if distance_to_end < 0.0:
            road_status = "past_end"
        elif distance_to_end <= 25.0:
            road_status = "near_end"
        else:
            road_status = "on_road"

        traffic_state = []

        for name, prim in self.traffic_prims.items():
            if not self._traffic_enabled(name):
                self.previous_positions[name] = None
                continue

            pos_units = self._world_position_units(prim, cache)
            pos_m = self._to_meters(pos_units)
            velocity = self._velocity(
                self.previous_positions[name], pos_units, dt
            )
            self.previous_positions[name] = pos_units

            lane = self.classify_lane(pos_m["x"])
            same_lane = lane in NOMINAL_LANES and lane == ego_lane
            delta_z_m = pos_m["z"] - ego_m["z"]
            relation = "ahead" if delta_z_m >= 0.0 else "behind"
            center_distance_m = abs(delta_z_m)
            gap_m = max(0.0, center_distance_m - VEHICLE_LENGTH_M)

            closing_speed = None
            ttc_s = None

            if ego_velocity["valid"] and velocity["valid"]:
                if relation == "ahead":
                    # Positive when ego is catching the front vehicle.
                    closing_speed = (
                        ego_velocity["longitudinal_speed_mps"]
                        - velocity["longitudinal_speed_mps"]
                    )
                else:
                    # Positive when a rear vehicle is catching the ego.
                    closing_speed = (
                        velocity["longitudinal_speed_mps"]
                        - ego_velocity["longitudinal_speed_mps"]
                    )

                if closing_speed > MIN_CLOSING_SPEED_MPS:
                    ttc_s = gap_m / closing_speed

            traffic_state.append(
                {
                    "id": name,
                    "lane": lane,
                    "same_lane_as_ego": same_lane,
                    "relation": relation,
                    "position_m": {
                        "x": round(pos_m["x"], 2),
                        "z": round(pos_m["z"], 2),
                    },
                    "relative_longitudinal_position_m": round(delta_z_m, 2),
                    "speed_mps": round(velocity["speed_mps"], 2),
                    "speed_mph": round(velocity["speed_mps"] * 2.23694, 1),
                    "longitudinal_speed_mps": round(
                        velocity["longitudinal_speed_mps"], 2
                    ),
                    "lateral_speed_mps": round(
                        velocity["lateral_speed_mps"], 2
                    ),
                    "motion_valid": bool(velocity["valid"]),
                    "longitudinal_gap_m": round(gap_m, 2),
                    "closing_speed_mps": self._round_optional(closing_speed, 2),
                    "ttc_s": self._round_optional(ttc_s, 2),
                }
            )

        nearest_front = {lane: None for lane in NOMINAL_LANES}
        nearest_rear = {lane: None for lane in NOMINAL_LANES}

        for vehicle in traffic_state:
            lane = vehicle["lane"]
            if lane not in NOMINAL_LANES:
                continue

            target = (
                nearest_front if vehicle["relation"] == "ahead" else nearest_rear
            )
            existing = target[lane]
            if (
                existing is None
                or vehicle["longitudinal_gap_m"]
                < existing["longitudinal_gap_m"]
            ):
                target[lane] = vehicle

        lane_context = {}
        for lane in NOMINAL_LANES:
            front = nearest_front[lane]
            rear = nearest_rear[lane]
            lane_context[lane] = {
                "front": front,
                "rear": rear,
                "front_gap_m": (
                    front["longitudinal_gap_m"] if front is not None else None
                ),
                "front_closing_speed_mps": (
                    front["closing_speed_mps"] if front is not None else None
                ),
                "front_ttc_s": front["ttc_s"] if front is not None else None,
                "rear_gap_m": (
                    rear["longitudinal_gap_m"] if rear is not None else None
                ),
                "rear_closing_speed_mps": (
                    rear["closing_speed_mps"] if rear is not None else None
                ),
                "rear_ttc_s": rear["ttc_s"] if rear is not None else None,
            }

        primary_front_vehicle = (
            nearest_front.get(ego_lane) if ego_lane in NOMINAL_LANES else None
        )
        if primary_front_vehicle is None:
            primary_front_hazard = None
        else:
            primary_front_hazard = {
                "vehicle_id": primary_front_vehicle["id"],
                "lane": primary_front_vehicle["lane"],
                "gap_m": primary_front_vehicle["longitudinal_gap_m"],
                "closing_speed_mps": primary_front_vehicle[
                    "closing_speed_mps"
                ],
                "ttc_s": primary_front_vehicle["ttc_s"],
            }

        perception = {
            "schema": "llmpda_perception_v4",
            "source": "integrated_from_perception_v3",
            "simulation_time_s": round(float(simulation_time_s), 3),
            "road": {
                "start_z_m": ROAD_START_Z_M,
                "end_z_m": ROAD_END_Z_M,
                "distance_to_end_m": round(distance_to_end, 2),
                "status": road_status,
            },
            "ego": {
                "lane": ego_lane,
                "position_m": {
                    "x": round(ego_m["x"], 2),
                    "z": round(ego_m["z"], 2),
                },
                "heading_deg": round(ego_heading_deg, 2),
                "speed_mps": round(ego_velocity["speed_mps"], 2),
                "speed_mph": round(ego_velocity["speed_mps"] * 2.23694, 1),
                "longitudinal_speed_mps": round(
                    ego_velocity["longitudinal_speed_mps"], 2
                ),
                "lateral_speed_mps": round(
                    ego_velocity["lateral_speed_mps"], 2
                ),
                "motion_valid": bool(ego_velocity["valid"]),
            },
            "traffic": traffic_state,
            "nearest_front": nearest_front,
            "nearest_rear": nearest_rear,
            "lane_context": lane_context,
            "primary_front_hazard": primary_front_hazard,
        }

        self.latest = perception
        return perception

    def snapshot(self):
        return self.latest
