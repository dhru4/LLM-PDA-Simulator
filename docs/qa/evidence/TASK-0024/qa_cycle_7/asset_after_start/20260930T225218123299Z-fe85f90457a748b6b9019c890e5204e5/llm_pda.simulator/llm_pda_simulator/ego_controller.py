import math

from pxr import Gf, UsdGeom

from .scenario_model import LANE_X_M


EGO_PATH = "/World/WizardVehicle1/Vehicle"


class EgoController:
    """PhysX ego automation and deterministic reset for Milestone 3.

    This module intentionally controls the existing PhysX vehicle through its
    authored PhysxVehicleControllerAPI attributes. It does not rebuild or
    replace the user's WizardVehicle1 setup.
    """

    REQUIRED_SCHEMAS = (
        "PhysxVehicleAPI",
        "PhysxVehicleControllerAPI",
        "PhysicsRigidBodyAPI",
    )

    def __init__(self, stage, meters_per_unit):
        self.stage = stage
        self.meters_per_unit = float(meters_per_unit)
        self.prim = stage.GetPrimAtPath(EGO_PATH)

        if not self.prim.IsValid():
            raise RuntimeError(f"Ego prim not found: {EGO_PATH}")

        schemas = set(self.prim.GetAppliedSchemas())
        missing = [name for name in self.REQUIRED_SCHEMAS if name not in schemas]
        if missing:
            raise RuntimeError(
                "Ego vehicle is missing required PhysX schemas: "
                + ", ".join(missing)
            )

        self.xform = UsdGeom.Xformable(self.prim)
        self.translate_op = self._find_xform_op(UsdGeom.XformOp.TypeTranslate)
        self.orient_op = self._find_xform_op(UsdGeom.XformOp.TypeOrient)
        self.scale_op = self._find_xform_op(UsdGeom.XformOp.TypeScale)

        if self.translate_op is None:
            raise RuntimeError("Ego vehicle has no translate xform operation.")

        self.base_translate = self.translate_op.Get()
        self.base_orient = self.orient_op.Get() if self.orient_op else None
        self.base_scale = self.scale_op.Get() if self.scale_op else None

        self.velocity_attr = self._require_attr("physics:velocity")
        self.angular_velocity_attr = self._require_attr("physics:angularVelocity")
        self.rigid_enabled_attr = self._require_attr("physics:rigidBodyEnabled")
        self.kinematic_attr = self._require_attr("physics:kinematicEnabled")
        self.vehicle_enabled_attr = self._require_attr("physxVehicle:vehicleEnabled")

        self.accel_attr = self._require_attr("physxVehicleController:accelerator")
        self.brake0_attr = self._require_attr("physxVehicleController:brake0")
        self.steer_attr = self._require_attr("physxVehicleController:steer")
        self.target_gear_attr = self._require_attr("physxVehicleController:targetGear")

        # Deprecated inputs still exist on this vehicle. Clear them while the
        # extension owns the vehicle so stale keyboard/controller values cannot
        # combine with the modern inputs.
        self.brake_attr = self.prim.GetAttribute("physxVehicleController:brake")
        self.brake1_attr = self.prim.GetAttribute("physxVehicleController:brake1")
        self.handbrake_attr = self.prim.GetAttribute("physxVehicleController:handbrake")
        self.steer_left_attr = self.prim.GetAttribute("physxVehicleController:steerLeft")
        self.steer_right_attr = self.prim.GetAttribute("physxVehicleController:steerRight")

        self.automation_active = False
        self.config = None
        self._last_position_m = None
        self._last_speed_mps = 0.0
        self._last_controls = {
            "accelerator": 0.0,
            "brake0": 0.0,
            "steer": 0.0,
        }

        self._zero_controls()
        print("[LLM-PDA M8] EgoController connected to PhysX vehicle.")

    def _find_xform_op(self, op_type):
        for op in self.xform.GetOrderedXformOps():
            if op.GetOpType() == op_type:
                return op
        return None

    def _require_attr(self, name):
        attr = self.prim.GetAttribute(name)
        if not attr.IsValid():
            raise RuntimeError(f"Ego vehicle is missing required attribute: {name}")
        return attr

    @staticmethod
    def _clamp(value, lo, hi):
        return max(lo, min(hi, float(value)))

    @staticmethod
    def _set_if_valid(attr, value):
        if attr is not None and attr.IsValid():
            attr.Set(value)

    def _zero_controls(self):
        self.accel_attr.Set(0.0)
        self.brake0_attr.Set(0.0)
        self.steer_attr.Set(0.0)

        self._set_if_valid(self.brake_attr, 0.0)
        self._set_if_valid(self.brake1_attr, 0.0)
        self._set_if_valid(self.handbrake_attr, 0.0)
        self._set_if_valid(self.steer_left_attr, 0.0)
        self._set_if_valid(self.steer_right_attr, 0.0)

        self._last_controls = {
            "accelerator": 0.0,
            "brake0": 0.0,
            "steer": 0.0,
        }

    def shutdown(self):
        self.release_to_manual()
        self.config = None
        print("[LLM-PDA M8] EgoController shut down.")

    def reset(self, ego_config):
        """Reset the ego pose, velocities, gear and user-control inputs."""
        self.automation_active = False
        self.config = dict(ego_config)
        self._zero_controls()

        self.rigid_enabled_attr.Set(True)
        self.kinematic_attr.Set(False)
        self.vehicle_enabled_attr.Set(True)
        self.target_gear_attr.Set(255)

        target_lane = self.config.get("target_lane", "center")
        target_x_m = float(LANE_X_M[target_lane])
        start_z_m = float(self.config.get("start_z_m", 0.0))

        units_per_meter = 1.0 / self.meters_per_unit
        current = self.translate_op.Get()

        self.translate_op.Set(
            type(current)(
                target_x_m * units_per_meter,
                float(self.base_translate[1]),
                start_z_m * units_per_meter,
            )
        )

        if self.orient_op is not None and self.base_orient is not None:
            self.orient_op.Set(self.base_orient)

        if self.scale_op is not None and self.base_scale is not None:
            self.scale_op.Set(self.base_scale)

        current_velocity = self.velocity_attr.Get()
        current_angular = self.angular_velocity_attr.Get()

        self.velocity_attr.Set(type(current_velocity)(0.0, 0.0, 0.0))
        self.angular_velocity_attr.Set(type(current_angular)(0.0, 0.0, 0.0))

        self._last_position_m = None
        self._last_speed_mps = 0.0

    def start_automation(self, ego_config):
        self.config = dict(ego_config)
        self.target_gear_attr.Set(255)
        self._zero_controls()
        self.automation_active = True
        self._last_position_m = None
        print(
            "[LLM-PDA M8] Ego automation ACTIVE: "
            f"target={float(self.config.get('target_speed_mps', 0.0)):.2f} m/s, "
            f"lane={self.config.get('target_lane', 'center')}"
        )

    def release_to_manual(self):
        was_active = self.automation_active
        self.automation_active = False
        self._zero_controls()
        self._last_position_m = None

        if was_active:
            print("[LLM-PDA M8] Ego released to MANUAL control.")

    def world_pose(self):
        cache = UsdGeom.XformCache()
        matrix = cache.GetLocalToWorldTransform(self.prim)
        translation = matrix.ExtractTranslation()

        position_m = Gf.Vec3d(
            float(translation[0]) * self.meters_per_unit,
            float(translation[1]) * self.meters_per_unit,
            float(translation[2]) * self.meters_per_unit,
        )

        # Vehicle longitudinal direction in this simulator is +Z.
        forward = matrix.TransformDir(Gf.Vec3d(0.0, 0.0, 1.0))
        horizontal = math.hypot(float(forward[0]), float(forward[2]))

        if horizontal > 1e-8:
            fx = float(forward[0]) / horizontal
            fz = float(forward[2]) / horizontal
        else:
            fx, fz = 0.0, 1.0

        # Positive angle means the vehicle nose points toward +world X.
        heading_rad = math.atan2(fx, fz)
        return position_m, heading_rad

    def speed_mps(self, dt=None):
        velocity = self.velocity_attr.Get()
        speed_from_velocity = 0.0

        if velocity is not None:
            speed_from_velocity = (
                math.hypot(float(velocity[0]), float(velocity[2]))
                * self.meters_per_unit
            )

        position_m, _ = self.world_pose()
        speed_from_pose = None

        if self._last_position_m is not None and dt is not None and dt > 1e-6:
            dx = float(position_m[0] - self._last_position_m[0])
            dz = float(position_m[2] - self._last_position_m[2])
            speed_from_pose = math.hypot(dx, dz) / float(dt)

        self._last_position_m = Gf.Vec3d(position_m)

        # PhysX normally updates physics:velocity live. The pose derivative is
        # retained as a fallback for Kit configurations where authored velocity
        # is not refreshed every rendered frame.
        if speed_from_velocity > 0.02:
            speed = speed_from_velocity
        elif speed_from_pose is not None:
            speed = speed_from_pose
        else:
            speed = speed_from_velocity

        self._last_speed_mps = max(0.0, float(speed))
        return self._last_speed_mps

    def update(self, dt):
        if not self.automation_active or self.config is None:
            return

        dt = float(dt)
        if dt <= 0.0:
            return

        target_speed = max(0.0, float(self.config.get("target_speed_mps", 0.0)))
        speed = self.speed_mps(dt)
        speed_error = target_speed - speed

        deadband = max(0.01, float(self.config.get("speed_deadband_mps", 0.20)))
        kp_throttle = max(0.0, float(self.config.get("speed_kp_throttle", 0.06)))
        kp_brake = max(0.0, float(self.config.get("speed_kp_brake", 0.12)))
        feedforward = self._clamp(self.config.get("speed_feedforward", 0.12), 0.0, 1.0)
        max_throttle = self._clamp(self.config.get("max_throttle", 0.65), 0.0, 1.0)
        max_brake = self._clamp(self.config.get("max_brake", 0.60), 0.0, 1.0)

        if target_speed <= 0.01:
            accelerator = 0.0
            brake0 = self._clamp(speed * kp_brake, 0.0, max_brake)
        elif speed_error < -deadband:
            accelerator = 0.0
            brake0 = self._clamp((-speed_error) * kp_brake, 0.0, max_brake)
        else:
            accelerator = self._clamp(
                feedforward + kp_throttle * speed_error,
                0.0,
                max_throttle,
            )
            brake0 = 0.0

        steer = 0.0

        if bool(self.config.get("lane_hold_enabled", True)):
            position_m, heading_rad = self.world_pose()
            lane = self.config.get("target_lane", "center")
            target_x_m = float(LANE_X_M[lane])
            x_error_m = target_x_m - float(position_m[0])

            lane_kp = max(0.0, float(self.config.get("lane_kp", 0.12)))
            heading_kp = max(0.0, float(self.config.get("heading_kp", 0.75)))
            max_steer = self._clamp(self.config.get("max_steer", 0.22), 0.0, 1.0)

            # The V6 highway defines Left=-X and Right=+X. On this specific
            # Wizard PhysX vehicle, the M3.0 empirical test showed that the
            # previous -1 steering mapping produced positive feedback and drove
            # the ego toward the right. M3.1 therefore maps a requested +world-X
            # turn to positive controller steer. The sign remains scenario data
            # so it is explicit and reproducible.
            positive_steer_world_x_sign = float(
                self.config.get("positive_steer_world_x_sign", 1.0)
            )
            if positive_steer_world_x_sign >= 0.0:
                positive_steer_world_x_sign = 1.0
            else:
                positive_steer_world_x_sign = -1.0

            # Small deadbands prevent numerical/pose noise at an exactly
            # centered reset state from generating an unnecessary steering input.
            if abs(x_error_m) < 0.02:
                x_error_m = 0.0
            if abs(heading_rad) < math.radians(0.30):
                heading_rad = 0.0

            desired_world_turn = lane_kp * x_error_m - heading_kp * heading_rad
            steer = self._clamp(
                desired_world_turn / positive_steer_world_x_sign,
                -max_steer,
                max_steer,
            )

        self.accel_attr.Set(float(accelerator))
        self.brake0_attr.Set(float(brake0))
        self.steer_attr.Set(float(steer))

        # Keep deprecated channels neutral while automation owns the vehicle.
        self._set_if_valid(self.brake_attr, 0.0)
        self._set_if_valid(self.brake1_attr, 0.0)
        self._set_if_valid(self.handbrake_attr, 0.0)
        self._set_if_valid(self.steer_left_attr, 0.0)
        self._set_if_valid(self.steer_right_attr, 0.0)

        self._last_controls = {
            "accelerator": float(accelerator),
            "brake0": float(brake0),
            "steer": float(steer),
        }


    @staticmethod
    def _read_float_attr(attr):
        if attr is None or not attr.IsValid():
            return 0.0
        try:
            value = attr.Get()
            return float(value) if value is not None else 0.0
        except Exception:
            return 0.0

    def control_snapshot(self):
        """Read the live PhysX control attributes, including manual input."""
        return {
            "accelerator": self._read_float_attr(self.accel_attr),
            "brake0": self._read_float_attr(self.brake0_attr),
            "brake": self._read_float_attr(self.brake_attr),
            "brake1": self._read_float_attr(self.brake1_attr),
            "handbrake": self._read_float_attr(self.handbrake_attr),
            "steer": self._read_float_attr(self.steer_attr),
            "steer_left": self._read_float_attr(self.steer_left_attr),
            "steer_right": self._read_float_attr(self.steer_right_attr),
        }

    def status(self):
        position_m, heading_rad = self.world_pose()
        speed = self.speed_mps(None)

        return {
            "automation_active": bool(self.automation_active),
            "speed_mps": float(speed),
            "x_m": float(position_m[0]),
            "z_m": float(position_m[2]),
            "heading_deg": math.degrees(float(heading_rad)),
            "accelerator": float(self._last_controls["accelerator"]),
            "brake0": float(self._last_controls["brake0"]),
            "steer": float(self._last_controls["steer"]),
            "target_speed_mps": (
                float(self.config.get("target_speed_mps", 0.0))
                if self.config is not None
                else 0.0
            ),
            "target_lane": (
                str(self.config.get("target_lane", "center"))
                if self.config is not None
                else "center"
            ),
        }
