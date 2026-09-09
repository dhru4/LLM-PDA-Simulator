import __main__
import json

import omni.kit.app
import omni.timeline
import omni.usd

from pxr import Usd, UsdGeom, UsdPhysics

from .ego_controller import EGO_PATH, EgoController
from .event_scheduler import EventScheduler
from .experiment_logger import ExperimentLogger
from .live_state import LiveState
from .hmi import HMIManager
from .condition_manager import ConditionManager
from .perception import PerceptionManager
from .scenario_model import (
    TRAFFIC_PATHS,
    LANE_X_M,
    LANES,
    VEHICLE_LENGTH_M,
    normalize_scenario,
)
from .trial_state import TrialState, TrialStateMachine


def cleanup_legacy_controllers():
    """Release known old Script Editor callbacks when they share __main__."""
    released = []
    names = (
        "_traffic_control_subscription",
        "_traffic_subscription",
        "_perception_subscription",
        "_perception_v2_subscription",
        "_perception_v3_subscription",
    )
    for attr in names:
        try:
            if hasattr(__main__, attr) and getattr(__main__, attr) is not None:
                setattr(__main__, attr, None)
                released.append(attr)
        except Exception:
            pass

    if released:
        print("[LLM-PDA M8] Released legacy callbacks: " + ", ".join(released))
    return released


def _get_translate_op(prim):
    xform = UsdGeom.Xformable(prim)
    for op in xform.GetOrderedXformOps():
        if op.GetOpType() == UsdGeom.XformOp.TypeTranslate:
            return op
    return xform.AddTranslateOp()


def _set_collision_enabled_recursive(prim, enabled):
    found = False
    for item in Usd.PrimRange(prim):
        if item.HasAPI(UsdPhysics.CollisionAPI):
            api = UsdPhysics.CollisionAPI(item)
            api.CreateCollisionEnabledAttr().Set(bool(enabled))
            found = True
    if not found:
        api = UsdPhysics.CollisionAPI.Apply(prim)
        api.CreateCollisionEnabledAttr().Set(bool(enabled))


def _prepare_kinematic_traffic(prim):
    rb = UsdPhysics.RigidBodyAPI.Apply(prim)
    rb.CreateRigidBodyEnabledAttr(True)
    rb.CreateKinematicEnabledAttr(True)
    _set_collision_enabled_recursive(prim, True)


def _set_visible(prim, visible):
    imageable = UsdGeom.Imageable(prim)
    if visible:
        imageable.MakeVisible()
    else:
        imageable.MakeInvisible()


class ScenarioManager:
    """Experiment runtime: traffic, ego, perception, state machine and events."""

    def __init__(self, stage):
        if stage is None:
            raise RuntimeError("No USD stage is currently open.")

        self.stage = stage
        self.timeline = omni.timeline.get_timeline_interface()
        self.meters_per_unit = UsdGeom.GetStageMetersPerUnit(stage)
        if self.meters_per_unit <= 0:
            raise RuntimeError("Stage meters-per-unit is invalid.")

        self.traffic = {}
        self.active_scenario = None
        self.simulation_time = 0.0
        self.is_applied = False
        self._pending_manual_after_tor = False

        cleanup_legacy_controllers()
        self._verify_scene()
        self._prepare_traffic()

        self.ego_controller = EgoController(stage, self.meters_per_unit)
        self.perception = PerceptionManager(
            stage,
            self.meters_per_unit,
            traffic_enabled_getter=self.is_traffic_enabled,
        )
        self.trial_state = TrialStateMachine()
        self.event_scheduler = EventScheduler()
        self.live_state = LiveState()
        self.hmi = HMIManager()
        self.condition_manager = ConditionManager()
        self.logger = ExperimentLogger()
        self.experiment_context = {
            "participant_id": "P001",
            "session_id": "S01",
            "condition_id": "no_warning_control",
            "trial_number": 1,
        }
        self._pending_log_finalize = None

        self._subscription = (
            omni.kit.app.get_app()
            .get_update_event_stream()
            .create_subscription_to_pop(
                self._on_update,
                name="LLM-PDA Scenario Manager M8",
            )
        )
        print("[LLM-PDA M8] Scenario Manager connected to current stage.")

    def shutdown(self):
        try:
            if self.logger.active:
                self.logger.update(
                    self.simulation_time,
                    0.0,
                    self.perception.snapshot(),
                    self.ego_controller.control_snapshot(),
                    self.ego_controller.automation_active,
                    self.trial_state,
                    self.event_scheduler,
                )
                self.logger.finalize(
                    final_state="ABORTED",
                    reason="extension_shutdown",
                    simulation_time_s=self.simulation_time,
                )
        except Exception as exc:
            print(f"[LLM-PDA M8] Logger shutdown warning: {exc}")
        try:
            self.ego_controller.release_to_manual()
        except Exception:
            pass
        try:
            if self.timeline.is_playing():
                self.timeline.stop()
        except Exception:
            pass
        try:
            self.hmi.shutdown()
        except Exception:
            pass
        try:
            self.perception.shutdown()
        except Exception:
            pass
        try:
            self.ego_controller.shutdown()
        except Exception:
            pass
        self._subscription = None
        print("[LLM-PDA M8] Scenario Manager shut down.")

    def _verify_scene(self):
        ego = self.stage.GetPrimAtPath(EGO_PATH)
        if not ego.IsValid():
            raise RuntimeError(f"Required ego prim was not found:\n{EGO_PATH}")

        missing = []
        for name, path in TRAFFIC_PATHS.items():
            if not self.stage.GetPrimAtPath(path).IsValid():
                missing.append(f"{name}: {path}")
        if missing:
            raise RuntimeError(
                "Required traffic prims are missing:\n"
                + "\n".join(missing)
                + "\n\nOpen the saved simulator scene before preparing a trial."
            )

    def _prepare_traffic(self):
        for name, path in TRAFFIC_PATHS.items():
            prim = self.stage.GetPrimAtPath(path)
            _prepare_kinematic_traffic(prim)
            op = _get_translate_op(prim)
            current = op.Get()
            self.traffic[name] = {
                "prim": prim,
                "translate_op": op,
                "scene_y_units": float(current[1]),
                "start_x_units": float(current[0]),
                "start_y_units": float(current[1]),
                "start_z_units": float(current[2]),
                "base_speed_mps": 0.0,
                "current_speed_mps": 0.0,
                "enabled": True,
                "motion_origin_time_s": 0.0,
                "motion_origin_z_units": float(current[2]),
                "motion_initial_speed_mps": 0.0,
                "motion_target_speed_mps": 0.0,
                "motion_rate_mps2": 0.0,
            }

    def is_traffic_enabled(self, name):
        vehicle = self.traffic.get(name)
        return bool(vehicle and vehicle.get("enabled", False))

    def resolve_vehicle_placement(self, cfg, ego_z_m, ego_speed_mps):
        mode = cfg["placement_mode"]
        relation = cfg["relation"]
        value = float(cfg["placement_value"])
        traffic_speed = float(cfg["speed_mps"])

        if mode == "Absolute Z":
            return {"center_z_m": value, "bumper_gap_m": None, "predicted_ttc_s": None}
        if value < 0:
            raise ValueError("Gap/TTC values must be non-negative.")

        if mode == "Gap":
            bumper_gap = value
            center_offset = bumper_gap + VEHICLE_LENGTH_M
            if relation == "front":
                center_z = ego_z_m + center_offset
                closing_speed = ego_speed_mps - traffic_speed
            else:
                center_z = ego_z_m - center_offset
                closing_speed = traffic_speed - ego_speed_mps
            predicted_ttc = bumper_gap / closing_speed if closing_speed > 0.10 else None
            return {
                "center_z_m": center_z,
                "bumper_gap_m": bumper_gap,
                "predicted_ttc_s": predicted_ttc,
            }

        if mode == "TTC":
            if value <= 0:
                raise ValueError("TTC must be greater than zero.")
            closing_speed = (
                ego_speed_mps - traffic_speed
                if relation == "front"
                else traffic_speed - ego_speed_mps
            )
            if closing_speed <= 0.10:
                raise ValueError(
                    "Requested TTC is impossible because the vehicles are not closing."
                )
            bumper_gap = value * closing_speed
            center_offset = bumper_gap + VEHICLE_LENGTH_M
            center_z = ego_z_m + center_offset if relation == "front" else ego_z_m - center_offset
            return {
                "center_z_m": center_z,
                "bumper_gap_m": bumper_gap,
                "predicted_ttc_s": value,
            }

        raise ValueError(f"Unknown placement mode: {mode}")

    def _validate_events(self, scenario, errors, warnings):
        seen = set()
        for index, event in enumerate(scenario.get("events", [])):
            event_id = str(event.get("id") or f"event_{index + 1}")
            if event_id in seen:
                errors.append(f"Duplicate event id: {event_id}")
            seen.add(event_id)

            if not bool(event.get("enabled", True)):
                continue

            trigger = event.get("trigger", {})
            trigger_type = str(trigger.get("type", "time"))
            try:
                trigger_value = float(trigger.get("value", 0.0))
            except Exception:
                errors.append(f"{event_id}: trigger value is invalid.")
                continue

            if trigger_type not in ("time", "front_ttc_below", "front_gap_below", "after_event"):
                errors.append(f"{event_id}: unsupported trigger type '{trigger_type}'.")
            if trigger_value < 0:
                errors.append(f"{event_id}: trigger value cannot be negative.")

            if trigger_type == "after_event":
                source_id = str(trigger.get("event_id", "tor"))
                known_ids = {str(e.get("id") or f"event_{i + 1}") for i, e in enumerate(scenario.get("events", []))}
                if source_id not in known_ids:
                    errors.append(f"{event_id}: after-event source '{source_id}' does not exist.")
                if trigger_value <= 0.0:
                    errors.append(f"{event_id}: after-event delay must be > 0 s.")

            action = event.get("action", {})
            action_type = str(action.get("type", "marker"))
            if action_type == "traffic_speed_change":
                target = str(action.get("target", ""))
                if target not in TRAFFIC_PATHS:
                    errors.append(f"{event_id}: unknown traffic target '{target}'.")
                elif not scenario["traffic"][target].get("enabled", False):
                    warnings.append(f"{event_id}: target {target} is disabled.")
                try:
                    if float(action.get("target_speed_mps", 0.0)) < 0:
                        errors.append(f"{event_id}: target speed cannot be negative.")
                    if float(action.get("rate_mps2", 0.0)) <= 0:
                        errors.append(f"{event_id}: speed-change rate must be > 0.")
                except Exception:
                    errors.append(f"{event_id}: traffic speed-change parameters are invalid.")
            elif action_type not in ("tor", "end_trial", "marker"):
                errors.append(f"{event_id}: unsupported action type '{action_type}'.")

    def validate_scenario(self, raw_scenario):
        scenario = normalize_scenario(raw_scenario)
        errors, warnings, resolved = [], [], {}
        ego_cfg = scenario["ego"]

        try:
            ego_speed = float(ego_cfg["target_speed_mps"])
            ego_z_m = float(ego_cfg.get("start_z_m", 0.0))
        except Exception:
            errors.append("Ego speed/start position is invalid.")
            return errors, warnings, resolved

        if ego_speed < 0:
            errors.append("Ego target speed cannot be negative.")
        if ego_cfg.get("target_lane") not in LANES:
            errors.append(f"Unknown ego target lane: {ego_cfg.get('target_lane')}")
        if not (-100.0 <= ego_z_m <= 500.0):
            warnings.append(f"Ego initial Z={ego_z_m:.1f} m is outside -100 to +500 m.")

        for gain_name in (
            "speed_kp_throttle", "speed_kp_brake", "speed_feedforward",
            "max_throttle", "max_brake", "lane_kp", "heading_kp", "max_steer",
        ):
            try:
                if float(ego_cfg.get(gain_name, 0.0)) < 0:
                    errors.append(f"Ego parameter {gain_name} cannot be negative.")
            except Exception:
                errors.append(f"Ego parameter {gain_name} is invalid.")

        occupied = []
        for name, cfg in scenario["traffic"].items():
            if not cfg["enabled"]:
                continue
            try:
                placement = self.resolve_vehicle_placement(cfg, ego_z_m, ego_speed)
                resolved[name] = placement
            except Exception as exc:
                errors.append(f"{name}: {exc}")
                continue

            if cfg["lane"] not in LANES:
                errors.append(f"{name}: unknown lane '{cfg['lane']}'.")
            try:
                if float(cfg["speed_mps"]) < 0:
                    errors.append(f"{name}: speed cannot be negative.")
            except Exception:
                errors.append(f"{name}: speed is invalid.")

            z = placement["center_z_m"]
            lane = cfg["lane"]
            for other_name, other_lane, other_z in occupied:
                if lane == other_lane and abs(z - other_z) < VEHICLE_LENGTH_M:
                    errors.append(f"{name} overlaps {other_name} at scenario start.")
            occupied.append((name, lane, z))
            if not (-100.0 <= z <= 500.0):
                warnings.append(f"{name}: initial Z={z:.1f} m is outside -100 to +500 m.")

        # M8: HMI/warning validation belongs to the separate Condition layer.

        self._validate_events(scenario, errors, warnings)
        return errors, warnings, resolved

    def _reset_vehicle_motion(self, vehicle):
        vehicle["motion_origin_time_s"] = 0.0
        vehicle["motion_origin_z_units"] = vehicle["start_z_units"]
        vehicle["motion_initial_speed_mps"] = vehicle["base_speed_mps"]
        vehicle["motion_target_speed_mps"] = vehicle["base_speed_mps"]
        vehicle["motion_rate_mps2"] = 0.0
        vehicle["current_speed_mps"] = vehicle["base_speed_mps"]

    def _traffic_motion_at(self, vehicle, time_s):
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

    def command_traffic_speed(self, target, target_speed_mps, rate_mps2, event_time_s):
        if target not in self.traffic:
            raise RuntimeError(f"Unknown traffic vehicle: {target}")
        vehicle = self.traffic[target]
        if not vehicle["enabled"]:
            return

        z_units, current_speed = self._traffic_motion_at(vehicle, event_time_s)
        vehicle["motion_origin_time_s"] = float(event_time_s)
        vehicle["motion_origin_z_units"] = float(z_units)
        vehicle["motion_initial_speed_mps"] = float(current_speed)
        vehicle["motion_target_speed_mps"] = max(0.0, float(target_speed_mps))
        vehicle["motion_rate_mps2"] = abs(float(rate_mps2))
        vehicle["current_speed_mps"] = float(current_speed)
        print(
            f"[LLM-PDA M8] {target} speed event: {current_speed:.2f} -> "
            f"{float(target_speed_mps):.2f} m/s at {float(rate_mps2):.2f} m/s^2"
        )

    def apply_scenario(self, raw_scenario):
        scenario = normalize_scenario(raw_scenario)
        if self.timeline.is_playing():
            self.timeline.stop()

        errors, warnings, resolved = self.validate_scenario(scenario)
        if errors:
            return False, errors, warnings, resolved

        units_per_meter = 1.0 / self.meters_per_unit
        for name, cfg in scenario["traffic"].items():
            vehicle = self.traffic[name]
            prim = vehicle["prim"]

            if not cfg["enabled"]:
                vehicle["enabled"] = False
                vehicle["base_speed_mps"] = 0.0
                vehicle["current_speed_mps"] = 0.0
                _set_visible(prim, False)
                _set_collision_enabled_recursive(prim, False)
                continue

            _set_visible(prim, True)
            _set_collision_enabled_recursive(prim, True)
            x_units = LANE_X_M[cfg["lane"]] * units_per_meter
            y_units = vehicle["scene_y_units"]
            z_units = resolved[name]["center_z_m"] * units_per_meter
            current = vehicle["translate_op"].Get()
            vehicle["translate_op"].Set(type(current)(float(x_units), float(y_units), float(z_units)))
            vehicle["start_x_units"] = float(x_units)
            vehicle["start_y_units"] = float(y_units)
            vehicle["start_z_units"] = float(z_units)
            vehicle["base_speed_mps"] = float(cfg["speed_mps"])
            vehicle["enabled"] = True
            self._reset_vehicle_motion(vehicle)

        self.active_scenario = json.loads(json.dumps(scenario))
        self.is_applied = True
        self.simulation_time = 0.0
        self._pending_manual_after_tor = False
        self.ego_controller.reset(self.active_scenario["ego"])
        self.perception.reset_history(clear_latest=True)
        self.event_scheduler.reset(self.active_scenario.get("events", []))
        self.trial_state.reset(ready=True, time_s=0.0, reason="trial_prepared")
        self.live_state.reset(self.active_scenario["scenario_name"], TrialState.READY)
        self.hmi.reset()
        self.condition_manager.reset()
        return True, [], warnings, resolved

    def validate_condition(self, raw_condition):
        return self.condition_manager.validate(raw_condition)

    def prepare_trial(self, raw_scenario, raw_condition=None):
        condition = raw_condition if raw_condition is not None else self.condition_manager.active_condition
        c_errors, c_warnings, normalized_condition = self.validate_condition(condition)
        if c_errors:
            return False, c_errors, c_warnings, {}

        ok, errors, warnings, resolved = self.apply_scenario(raw_scenario)
        if not ok:
            return ok, errors, warnings, resolved

        c_ok, c_errors, c_warnings, normalized_condition = self.condition_manager.set_active(
            normalized_condition
        )
        if not c_ok:
            return False, c_errors, warnings + c_warnings, resolved

        self.experiment_context["condition_id"] = normalized_condition["condition_id"]
        return True, [], warnings + c_warnings, resolved

    def reset_traffic(self):
        if not self.is_applied:
            return False
        self.simulation_time = 0.0
        for vehicle in self.traffic.values():
            if not vehicle["enabled"]:
                continue
            current = vehicle["translate_op"].Get()
            vehicle["translate_op"].Set(
                type(current)(vehicle["start_x_units"], vehicle["start_y_units"], vehicle["start_z_units"])
            )
            self._reset_vehicle_motion(vehicle)
        return True

    def reset_all(self, log_reason="trial_reset_during_logging"):
        if self.logger.active:
            try:
                self.logger.update(
                    self.simulation_time,
                    0.0,
                    self.perception.snapshot(),
                    self.ego_controller.control_snapshot(),
                    self.ego_controller.automation_active,
                    self.trial_state,
                    self.event_scheduler,
                )
                self.logger.finalize(
                    final_state="ABORTED",
                    reason=str(log_reason),
                    simulation_time_s=self.simulation_time,
                )
            except Exception as exc:
                print(f"[LLM-PDA M8] Logger reset warning: {exc}")
        if self.timeline.is_playing():
            self.timeline.stop()
        try:
            self.timeline.set_current_time(0.0)
        except Exception:
            pass
        if not self.is_applied or self.active_scenario is None:
            return False

        self.reset_traffic()
        self.ego_controller.reset(self.active_scenario["ego"])
        self.perception.reset_history(clear_latest=True)
        self.event_scheduler.reset(self.active_scenario.get("events", []))
        self.trial_state.reset(ready=True, time_s=0.0, reason="trial_reset")
        self.live_state.reset(self.active_scenario["scenario_name"], TrialState.READY)
        self.hmi.reset()
        self.condition_manager.reset()
        self.simulation_time = 0.0
        self._pending_manual_after_tor = False
        return True

    def reset_trial(self):
        """Researcher-facing deterministic reset without incrementing trial number."""
        return self.reset_all(log_reason="researcher_reset_trial")

    def preview_condition(self, raw_condition):
        # Preview is outside the trial state machine and is not logged.
        plan = self.condition_manager.preview_plan(
            raw_condition,
            live_state=self.live_state.snapshot(),
            simulation_time_s=self.simulation_time,
        )
        return self.hmi.present_warning_plan(plan, self.simulation_time)

    def preview_hmi(self, hmi_config):
        # Legacy compatibility only.
        return self.hmi.present_warning(hmi_config, self.simulation_time, source="preview_legacy")

    def clear_hmi(self):
        self.hmi.clear_active_outputs()

    def set_experiment_context(self, context):
        if not isinstance(context, dict):
            raise ValueError("Experiment context must be a dictionary.")
        merged = dict(self.experiment_context)
        merged.update(context)
        merged["trial_number"] = int(merged.get("trial_number", 1))
        self.experiment_context = merged

    def run(self, experiment_context=None):
        if not self.is_applied or self.active_scenario is None:
            raise RuntimeError("Prepare a trial before starting it.")
        if experiment_context is not None:
            self.set_experiment_context(experiment_context)
        # The loaded Condition is authoritative; do not allow a free-text
        # context label to diverge from the actual warning policy.
        self.experiment_context["condition_id"] = (
            self.condition_manager.active_condition.get("condition_id", "no_warning_control")
        )

        # reset_all() also protects existing logs from accidental overwrite.
        self.reset_all()
        automated = bool(self.active_scenario["ego"].get("automated_on_run", True))
        if automated:
            self.ego_controller.start_automation(self.active_scenario["ego"])
        else:
            self.ego_controller.release_to_manual()
        self.trial_state.start(0.0, automated=automated)
        self.timeline.play()
        self._sync_live_state(None)
        self._pending_log_finalize = None

        stage_url = omni.usd.get_context().get_stage_url() or ""
        self.logger.start_trial(
            context=self.experiment_context,
            scenario=self.active_scenario,
            condition=self.condition_manager.active_condition,
            stage_url=stage_url,
            trial_state_snapshot=self.trial_state.snapshot(),
        )

    def mark_hazard(self, time_s, reason="hazard_triggered"):
        self.trial_state.hazard(time_s, reason)

    def trigger_tor(self, time_s, release_automation=True, reason="tor_triggered"):
        self.trial_state.tor(time_s, reason)

        plan = self.condition_manager.build_warning_plan(
            live_state=self.live_state.snapshot(),
            simulation_time_s=float(time_s),
            source="tor",
        )
        hmi_record = self.hmi.present_warning_plan(plan, float(time_s))
        if self.logger.active:
            try:
                self.logger.record_warning_plan(float(time_s), plan, hmi_record)
            except Exception as exc:
                print(f"[LLM-PDA M8] Warning-plan logging warning: {exc}")

        if release_automation:
            self.ego_controller.release_to_manual()
            self._pending_manual_after_tor = True

    def manual_handoff(self, reason="manual_handoff"):
        self.ego_controller.release_to_manual()
        self.trial_state.manual(self.simulation_time, reason)
        self._pending_manual_after_tor = False

    def mark_event(self, time_s, reason="event_marker"):
        self.trial_state._record(time_s, self.trial_state.state, reason)

    def complete_trial(self, time_s=None, stop_timeline=True, reason="trial_complete"):
        when = self.simulation_time if time_s is None else float(time_s)
        self.ego_controller.release_to_manual()
        self.hmi.clear_active_outputs()
        self.trial_state.complete(when, reason)
        self._pending_manual_after_tor = False
        self._pending_log_finalize = ("COMPLETE", str(reason), float(when))
        if stop_timeline and self.timeline.is_playing():
            self.timeline.stop()
        self._sync_live_state(self.perception.snapshot())

    def abort_trial(self):
        self.ego_controller.release_to_manual()
        self.hmi.clear_active_outputs()
        if self.timeline.is_playing():
            self.timeline.stop()
        self.trial_state.abort(self.simulation_time, "researcher_abort")
        self._pending_manual_after_tor = False
        self._sync_live_state(self.perception.snapshot())
        if self.logger.active:
            try:
                self.logger.update(
                    self.simulation_time,
                    0.0,
                    self.perception.snapshot(),
                    self.ego_controller.control_snapshot(),
                    self.ego_controller.automation_active,
                    self.trial_state,
                    self.event_scheduler,
                )
                self.logger.finalize(
                    final_state="ABORTED",
                    reason="researcher_abort",
                    simulation_time_s=self.simulation_time,
                )
            except Exception as exc:
                print(f"[LLM-PDA M8] Logger abort warning: {exc}")

    def stop(self):
        self.abort_trial()

    def perception_status(self):
        return self.perception.snapshot()

    def live_state_snapshot(self):
        return self.live_state.snapshot()

    def trial_status(self):
        perception = self.perception.snapshot()
        ego = perception.get("ego") if perception else None
        hazard = perception.get("primary_front_hazard") if perception else None
        return {
            "state": self.trial_state.state,
            "time_s": float(self.simulation_time),
            "scenario_name": self.active_scenario["scenario_name"] if self.active_scenario else None,
            "automation_active": bool(self.ego_controller.automation_active),
            "ego_speed_mps": ego.get("speed_mps") if ego else None,
            "ego_lane": ego.get("lane") if ego else None,
            "front_gap_m": hazard.get("gap_m") if hazard else None,
            "front_ttc_s": hazard.get("ttc_s") if hazard else None,
            "last_event": self.trial_state.last_event,
            "events_fired": sorted(self.event_scheduler.fired_ids),
            "participant_id": self.experiment_context.get("participant_id"),
            "session_id": self.experiment_context.get("session_id"),
            "condition_id": self.condition_manager.active_condition.get("condition_id"),
            "condition_label": self.condition_manager.active_condition.get("label"),
            "decision_provider": self.condition_manager.active_condition.get("decision", {}).get("provider_id", "fixed"),
            "trial_number": self.experiment_context.get("trial_number"),
            "logger": self.logger.status(),
            "hmi": self.hmi.status(),
            "condition": self.condition_manager.snapshot(),
        }

    def _sync_live_state(self, perception):
        scenario_name = self.active_scenario["scenario_name"] if self.active_scenario else None
        fired = sorted(self.event_scheduler.fired_ids)
        if perception is not None:
            self.live_state.update_perception(
                perception=perception,
                scenario_name=scenario_name,
                simulation_time_s=self.simulation_time,
                running=self.timeline.is_playing(),
                automation_active=self.ego_controller.automation_active,
                trial_state=self.trial_state.state,
                last_event=self.trial_state.last_event,
                events_fired=fired,
            )
        else:
            self.live_state.update_context(
                scenario_name=scenario_name,
                simulation_time_s=self.simulation_time,
                running=self.timeline.is_playing(),
                automation_active=self.ego_controller.automation_active,
                trial_state=self.trial_state.state,
                last_event=self.trial_state.last_event,
                events_fired=fired,
            )

    def _on_update(self, event):
        if not self.timeline.is_playing():
            return

        try:
            dt = float(event.payload["dt"])
        except Exception:
            return
        if dt <= 0.0:
            return

        # Keep TOR as an explicit state for one update frame, then enter manual.
        if self._pending_manual_after_tor and self.trial_state.state == TrialState.TOR:
            self.trial_state.manual(self.simulation_time, "automation_released_after_tor")
            self._pending_manual_after_tor = False

        self.simulation_time += dt
        self.hmi.update(self.simulation_time)
        self.ego_controller.update(dt)

        for vehicle in self.traffic.values():
            if not vehicle["enabled"]:
                continue
            new_z_units, speed = self._traffic_motion_at(vehicle, self.simulation_time)
            vehicle["current_speed_mps"] = speed
            current = vehicle["translate_op"].Get()
            vehicle["translate_op"].Set(
                type(current)(
                    vehicle["start_x_units"],
                    vehicle["start_y_units"],
                    float(new_z_units),
                )
            )

        perception_state = self.perception.update(dt, self.simulation_time)
        self.event_scheduler.update(
            self.simulation_time,
            perception_state,
            self,
        )
        self._sync_live_state(perception_state)

        if self.logger.active:
            self.logger.update(
                self.simulation_time,
                dt,
                perception_state,
                self.ego_controller.control_snapshot(),
                self.ego_controller.automation_active,
                self.trial_state,
                self.event_scheduler,
            )

        if self._pending_log_finalize is not None and self.logger.active:
            final_state, reason, when = self._pending_log_finalize
            self.logger.finalize(
                final_state=final_state,
                reason=reason,
                simulation_time_s=when,
            )
            self._pending_log_finalize = None
