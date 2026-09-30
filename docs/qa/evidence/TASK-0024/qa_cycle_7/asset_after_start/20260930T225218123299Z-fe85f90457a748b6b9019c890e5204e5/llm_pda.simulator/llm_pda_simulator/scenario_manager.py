import __main__
import json
from collections.abc import Mapping
from pathlib import Path
import time

import omni.kit.app
import omni.timeline
import omni.usd

from .actor_ownership import ActorOwnershipRegistry
from .ego_control_authority import EgoControlAuthority
from .ego_controller import EGO_PATH, EgoController
from .event_scheduler import EventScheduler
from .experiment_logger import ExperimentLogger
from .live_state import LiveState
from .hmi import HMIManager
from .condition_manager import ConditionManager
from .perception import PerceptionManager
from .omniverse_world_adapter import OmniverseWorldAdapter, load_scene_interface_manifest
from .scenario_model import (
    TRAFFIC_PATHS,
    LANE_X_M,
    LANES,
    VEHICLE_LENGTH_M,
    normalize_scenario,
)
from .trial_state import TrialState, TrialStateMachine
from .traffic_provider import DeterministicTrafficProvider
from .runtime_mode import RuntimeMode
from .device_contracts import StepContext
from .device_hub import DeviceHub
from .external_llm_contracts import ObservationContext, canonical_digest
from .external_llm_connector import ProviderConfig, parse_provider_config
from .external_llm_provider import ExternalLLMProvider
from .external_llm_sources import default_registry
from .external_llm_sources import parse_selection, selection_digest
from .personalization_context import load_personalization_context, project_scenario_preparation
from .paths import DIAGNOSTIC_DIR
from .research_selection import create_research_binding
from .warning_stimuli import load_warning_stimulus_library, resolve_stimuli_to_plan, StimulusError
from .warning_preparation import (WarningPreparation, RunningWarningSlot,
                                  EXECUTION_MODES, audit_warning_execution)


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
        self.active_scenario = None
        self.simulation_time = 0.0
        self.is_applied = False
        self._pending_manual_after_tor = False
        self._device_plan_snapshot = None
        self._personalization_snapshot = None
        self._scenario_preparation_snapshot = None
        self._research_binding = None
        self._research_rebind_required = False
        self.warning_preparation = WarningPreparation()
        self.warning_execution_mode = "PREPARED"
        self._running_warning = None
        self._live_external_pending = False
        self._preparation_completion = None
        self._captured_preparation_context = None

        cleanup_legacy_controllers()
        self.actor_ownership = ActorOwnershipRegistry(run_id="scenario-manager", epoch=0)
        self.world_adapter = OmniverseWorldAdapter(stage, self.actor_ownership)
        package_manifest = Path(__file__).resolve().parents[1] / "scenes" / "highway_v4_interface.json"
        repository_manifest = Path(__file__).resolve().parents[3] / "scenes" / "highway_v4_interface.json"
        manifest_path = package_manifest if package_manifest.is_file() else repository_manifest
        self.scene_interface = load_scene_interface_manifest(manifest_path)
        self.scene_verification = self.world_adapter.verify(self.scene_interface)
        self._verify_scene()
        self.meters_per_unit = float(self.scene_verification.meters_per_unit)

        self.actor_ownership.register(
            "ego", "ego", EGO_PATH, EgoControlAuthority.OWNER_ID, ("ego_control",)
        )
        self._ego_ownership_lease = self.actor_ownership.acquire(
            "ego", EgoControlAuthority.OWNER_ID, "ego_control"
        )
        self.traffic_provider = DeterministicTrafficProvider(
            self.world_adapter, self.actor_ownership, TRAFFIC_PATHS, self.meters_per_unit
        )
        self.traffic_provider.attach()
        self.traffic = self.traffic_provider.traffic

        self.ego_controller = EgoController(stage, self.meters_per_unit)
        self.ego_authority = EgoControlAuthority(
            self.ego_controller,
            RuntimeMode.PARTICIPANT,
            epoch=self.actor_ownership.epoch,
            actor_registry=self.actor_ownership,
            actor_authorization=self._ego_ownership_lease,
        )
        self.runtime_mode = RuntimeMode.PARTICIPANT
        self._provenance_log_index = 0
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
        self._external_llm_registry = default_registry()
        self.logger = ExperimentLogger()
        self._host_monotonic_ns = time.monotonic_ns
        self._device_step = 0
        self._device_abort_pending = None
        self.device_hub = DeviceHub(
            event_sink=self._on_device_event,
            loss_sink=self._on_device_loss,
        )
        self.experiment_context = {
            "participant_id": "P001",
            "session_id": "S01",
            "condition_id": "no_warning_control",
            "trial_number": 1,
        }
        self._pending_log_finalize = None
        self._scheduler_updating = False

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
        self._running_warning = None
        self._live_external_pending = False
        self.warning_preparation.cancel_pending("shutdown")
        self.warning_preparation.stale("shutdown")
        self.logger.abandon_pretrial_reservation()
        # Join the finite-timeout transport before logger finalization so all
        # shutdown/stale facts can still be mirrored into the active trial.
        self.condition_manager.shutdown(self.simulation_time)
        self._personalization_snapshot = None
        self._scenario_preparation_snapshot = None
        self._research_binding = None
        self._flush_external_events()
        try:
            if self.logger.active:
                self.logger.update(
                    self.simulation_time,
                    0.0,
                    self.perception.snapshot(),
                    self.ego_authority.control_snapshot(),
                    self.ego_authority.automation_active,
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
            self.device_hub.close()
        except Exception as exc:
            print(f"[LLM-PDA M8] DeviceHub shutdown warning: {exc}")
        try:
            self.ego_authority.release_to_manual(
                time_s=self.simulation_time, reason="extension_shutdown"
            )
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
            self.traffic_provider.stop()
        except Exception:
            pass
        try:
            self.ego_authority.shutdown(time_s=self.simulation_time)
        except Exception:
            pass
        try:
            self.actor_ownership.release_all_reverse()
        except Exception:
            pass
        self._subscription = None
        print("[LLM-PDA M8] Scenario Manager shut down.")

    def _verify_scene(self):
        if not self.scene_verification.ok:
            raise RuntimeError(
                "Required scene interface resolution failed:\n"
                + "\n".join(self.scene_verification.errors)
                + "\n\nOpen the saved simulator scene before preparing a trial."
            )

    def _prepare_traffic(self):
        return self.traffic

    def is_traffic_enabled(self, name):
        return self.traffic_provider.is_enabled(name)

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
        self.traffic_provider.reset_vehicle_motion(vehicle)

    def _traffic_motion_at(self, vehicle, time_s):
        return self.traffic_provider.motion_at(vehicle, time_s)

    def command_traffic_speed(self, target, target_speed_mps, rate_mps2, event_time_s):
        if target in self.traffic and not self.traffic[target]["enabled"]:
            return
        current_speed, _ = self.traffic_provider.command_speed(
            target, target_speed_mps, rate_mps2, event_time_s
        )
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

        self.traffic_provider.apply(scenario["traffic"], resolved, LANE_X_M)

        self.active_scenario = json.loads(json.dumps(scenario))
        self.warning_preparation.stale("scenario_changed")
        self.is_applied = True
        self.simulation_time = 0.0
        self._pending_manual_after_tor = False
        self.ego_authority.reset(self.active_scenario["ego"], time_s=0.0)
        self.perception.reset_history(clear_latest=True)
        self.event_scheduler.reset(self.active_scenario.get("events", []))
        self.trial_state.reset(ready=True, time_s=0.0, reason="trial_prepared")
        self.live_state.reset(self.active_scenario["scenario_name"], TrialState.READY)
        self.hmi.reset()
        self.condition_manager.reset()
        return True, [], warnings, resolved

    def validate_condition(self, raw_condition):
        return self.condition_manager.validate(raw_condition)

    def prepare_trial(
        self, raw_scenario, raw_condition=None, *, runtime_mode=RuntimeMode.PARTICIPANT,
        device_plan=None, personalization_context=None, warning_execution_mode="PREPARED",
    ):
        if self.timeline.is_playing() or self.logger.active:
            raise RuntimeError("Cannot prepare a new trial while a trial is active.")
        old_provider_id = self.condition_manager.active_condition.get("decision", {}).get("provider_id")
        old_provider = self.condition_manager.decision_manager.provider(old_provider_id)
        if old_provider is not None and callable(getattr(old_provider, "set_research_binding", None)):
            old_provider.set_research_binding(None)
        self._personalization_snapshot = None
        self._scenario_preparation_snapshot = None
        self._research_binding = None
        self._research_rebind_required = False
        self.warning_preparation.stale("new_trial_preparation")
        self.logger.abandon_pretrial_reservation()
        self._captured_preparation_context = None
        self._preparation_completion = None
        self._running_warning = None
        self._live_external_pending = False
        self.set_warning_execution_mode(warning_execution_mode)
        profile = (
            load_personalization_context(personalization_context)
            if personalization_context is not None else None
        )
        mode = RuntimeMode.parse(runtime_mode)
        if (
            (self.timeline.is_playing() or self.logger.active)
            and mode != self.runtime_mode
        ):
            raise RuntimeError("Runtime mode cannot change while a trial is active.")
        self.ego_authority.clear_source_authority()
        self.ego_authority.configure_runtime_mode(mode)
        self.runtime_mode = mode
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

        self._scenario_preparation_snapshot = project_scenario_preparation(self.active_scenario)
        self._personalization_snapshot = profile

        self.experiment_context["condition_id"] = normalized_condition["condition_id"]
        self._device_plan_snapshot = (
            json.loads(json.dumps(device_plan)) if device_plan is not None else None
        )
        return True, [], warnings + c_warnings, resolved

    def load_personalization_context(self, raw_context):
        """Explicitly assign a profile to the currently prepared, idle trial."""
        if not self.is_applied or self.active_scenario is None:
            raise RuntimeError("Prepare a trial before assigning personalization context.")
        if self.timeline.is_playing() or self.logger.active:
            raise RuntimeError("Cannot replace personalization context during a trial.")
        self._personalization_snapshot = load_personalization_context(raw_context)
        self.warning_preparation.stale("profile_changed")
        if self._research_binding is not None:
            provider = self.condition_manager.decision_manager.provider(
                self.condition_manager.active_condition["decision"]["provider_id"]
            )
            if provider is not None:
                provider.set_research_binding(None)
            self._research_binding = None
            self._research_rebind_required = True
        return self._personalization_snapshot.digest

    def load_research_selection_binding(self, raw_binding):
        """Explicit operator pretrial binding to one installed approved catalog."""
        if not self.is_applied or self.active_scenario is None or self._scenario_preparation_snapshot is None:
            raise RuntimeError("Prepare a trial before binding research selection.")
        if self.timeline.is_playing() or self.logger.active:
            raise RuntimeError("Research selection cannot change during an active trial.")
        if not isinstance(raw_binding, Mapping):
            raise ValueError("Research selection binding must be an object.")
        condition = self.condition_manager.active_condition
        provider_id = condition.get("decision", {}).get("provider_id")
        provider = self.condition_manager.decision_manager.provider(provider_id)
        if provider is None or not isinstance(provider, ExternalLLMProvider):
            raise RuntimeError("Research selection requires an installed external provider.")
        if provider.readiness().get("status") != "ready":
            raise RuntimeError("External provider is not ready for research selection.")
        selection = parse_selection(condition.get("extensions") or {})
        provider.registry.validate_selection(selection)
        for item in selection:
            if item.source_id == "prep.personalization.v1":
                if self._personalization_snapshot is None:
                    raise ValueError("Selected personalization preparation is missing.")
                available = self._personalization_snapshot.source_values()
            elif item.source_id == "prep.scenario.v1":
                available = self._scenario_preparation_snapshot.source_values()
            else:
                continue  # Explicit registered sim.* fields are collected at TOR.
            if not set(item.fields) <= set(available):
                raise ValueError("Selected preparation field is unavailable.")
        library = load_warning_stimulus_library(raw_binding.get("library_id"))
        binding = create_research_binding(
            raw_binding, library_snapshot=library, condition=condition,
            provider_id=provider_id, model=provider.config.model,
            selection_digest=selection_digest(selection),
            scenario_preparation_digest=self._scenario_preparation_snapshot.digest,
            personalization_digest=(self._personalization_snapshot.digest
                                    if self._personalization_snapshot is not None else None),
        )
        provider.set_research_binding(binding)
        self.warning_preparation.stale("stimulus_binding_changed")
        self._research_binding = binding
        self._research_rebind_required = False
        return {"binding_digest": binding.digest, "catalog_digest": binding.catalog_digest,
                "library_digest": library.digest}

    def set_warning_execution_mode(self, mode):
        if mode not in EXECUTION_MODES:
            raise ValueError("Unknown warning execution mode.")
        if self.timeline.is_playing() or self.logger.active:
            raise RuntimeError("Warning execution mode is frozen during a trial.")
        if mode != self.warning_execution_mode:
            self.warning_preparation.stale("warning_execution_mode_changed")
            self._running_warning = None
        self.warning_execution_mode = mode
        return mode

    def _validate_research_binding_current(self, *, require_provider_ready=True):
        if self._research_rebind_required:
            raise RuntimeError("Research selection requires explicit rebinding before START.")
        binding = self._research_binding
        if binding is None:
            return
        condition = self.condition_manager.active_condition
        provider = self.condition_manager.decision_manager.provider(condition["decision"]["provider_id"])
        selection = parse_selection(condition.get("extensions") or {})
        if (provider is None or (require_provider_ready and provider.readiness().get("status") != "ready")
                or provider._research_binding is not binding
                or binding.condition_digest != canonical_digest(condition)
                or binding.selection_digest != selection_digest(selection)
                or binding.preparation_digest != self._scenario_preparation_snapshot.digest
                or binding.personalization_digest != (self._personalization_snapshot.digest
                                                       if self._personalization_snapshot is not None else None)
                or load_warning_stimulus_library(binding.library_snapshot.library_id).digest
                   != binding.library_snapshot.digest):
            raise RuntimeError("Research selection binding is stale; rebind before START.")

    def reset_traffic(self):
        if not self.is_applied:
            return False
        self.simulation_time = 0.0
        self.traffic_provider.reset()
        return True

    def _reset_world_ownership(self):
        self.actor_ownership.reset_epoch()
        self.ego_authority.advance_epoch(self.actor_ownership.epoch)
        self._ego_ownership_lease = self.actor_ownership.acquire(
            "ego", EgoControlAuthority.OWNER_ID, "ego_control"
        )
        self.ego_authority.bind_actor_authorization(self._ego_ownership_lease)
        self.traffic_provider.reacquire_current_epoch()

    def reset_all(self, log_reason="trial_reset_during_logging", preserve_warning=False):
        if preserve_warning:
            self._running_warning = None
        elif self._running_warning is not None:
            self._running_warning.restore_original()
            self._running_warning = None
        self._live_external_pending = False
        if not preserve_warning:
            self.warning_preparation.cancel_pending("trial_reset")
            if self.warning_preparation.state != "PREPARED":
                self.logger.abandon_pretrial_reservation()
        self.condition_manager.reset()
        self._flush_external_events()
        if self.logger.active:
            try:
                self.logger.update(
                    self.simulation_time,
                    0.0,
                    self.perception.snapshot(),
                    self.ego_authority.control_snapshot(),
                    self.ego_authority.automation_active,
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
        self.device_hub.reset()
        self._device_step = 0
        self._device_abort_pending = None
        if self.timeline.is_playing():
            self.timeline.stop()
        try:
            self.timeline.set_current_time(0.0)
        except Exception:
            pass
        if not self.is_applied or self.active_scenario is None:
            return False

        self._reset_world_ownership()
        self.reset_traffic()
        self.ego_authority.reset(self.active_scenario["ego"], time_s=0.0)
        self.perception.reset_history(clear_latest=True)
        self.event_scheduler.reset(self.active_scenario.get("events", []))
        self.trial_state.reset(ready=True, time_s=0.0, reason="trial_reset")
        self.live_state.reset(self.active_scenario["scenario_name"], TrialState.READY)
        self.hmi.reset()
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

    def _warning_inputs(self):
        if self.active_scenario is None or self._scenario_preparation_snapshot is None:
            raise RuntimeError("Scenario preparation is unavailable.")
        condition = self.condition_manager.active_condition
        provider_id = condition.get("decision", {}).get("provider_id", "fixed")
        provider = self.condition_manager.decision_manager.provider(provider_id)
        scopes = {"delivery": bool(condition["decision"].get("personalize_delivery")),
                  "message": bool(condition["decision"].get("personalize_message"))}
        library_digest = None
        binding_digest = None
        if self._research_binding is not None:
            binding = self._research_binding
            library_digest = load_warning_stimulus_library(binding.library_snapshot.library_id).digest
            binding_digest = binding.digest
        return {
            "schema": "llm_pda_warning_preparation_inputs_v1",
            "condition": condition, "scenario": self.active_scenario,
            "preparation_context_digest": self._scenario_preparation_snapshot.digest,
            "profile_digest": (self._personalization_snapshot.digest
                               if self._personalization_snapshot is not None else None),
            "library_digest": library_digest, "research_binding_digest": binding_digest,
            "provider_policy_digest": (provider.config.config_digest if provider is not None
                                       and hasattr(provider, "config") else None),
            "requested_scopes": scopes,
            "selected_context": ([list(item.fields) for item in parse_selection(
                condition.get("extensions") or {}
            )] if any(scopes.values()) else []),
            "captured_context_digest": self._captured_preparation_context,
        }

    def preparation_status(self):
        prior = self.warning_preparation.state
        try:
            if self.warning_preparation.state in ("PREPARING", "PREPARED"):
                self.warning_preparation.check_current(self._warning_inputs())
                self._validate_research_binding_current(
                    require_provider_ready=self.warning_preparation.state != "PREPARED"
                )
        except (RuntimeError, ValueError):
            self.warning_preparation.stale("preparation_source_changed")
        if prior == "PREPARING" and self.warning_preparation.state == "STALE":
            self.condition_manager.invalidate_external("preparation_source_changed")
        return self.warning_preparation.status()

    def provider_policy_digest(self):
        provider_id = self.condition_manager.active_condition["decision"]["provider_id"]
        provider = self.condition_manager.decision_manager.provider(provider_id)
        return (provider.config.config_digest if provider is not None
                and hasattr(provider, "config") else None)

    def prepared_warning(self):
        if self.preparation_status()["status"] != "PREPARED":
            return None
        return self.warning_preparation.prepared_warning()

    def request_warning_traffic_update(self):
        """Explicit Kit-thread update; no request is scheduled by the scenario."""
        slot = self._running_warning
        if (self.warning_execution_mode != "PREPARED" or slot is None
                or not self.logger.active or not self.timeline.is_playing()
                or not slot.accepting_updates or slot.pending_correlation_id is not None):
            raise RuntimeError("A running prepared pre-TOR trial is required for an update.")
        condition = self.condition_manager.active_condition
        decision = condition["decision"]
        provider = self.condition_manager.decision_manager.provider(decision["provider_id"])
        binding = self._research_binding
        if (not slot.current.artifact.plan_copy()["enabled"]
                or not (decision.get("personalize_delivery") or decision.get("personalize_message"))
                or not isinstance(provider, ExternalLLMProvider) or binding is None):
            raise RuntimeError("Update requires an authorized external warning binding.")
        selection = parse_selection(condition.get("extensions") or {})
        if not any(item.source_id in ("sim.front_vehicle.v1", "sim.lane_context.v1")
                   for item in selection):
            raise RuntimeError("Update requires explicitly selected traffic fields.")
        if provider._research_binding is not binding:
            raise RuntimeError("Update binding changed after START.")
        if provider.trial_token is None:
            provider.activate_trial()
        perception = self.perception.snapshot()
        self._sync_live_state(perception)
        live = self.live_state.snapshot()
        observation = ObservationContext.create(
            simulation_time_s=float(self.simulation_time),
            live_state_sequence=int(live.get("sequence", 0)),
            epoch=provider.epoch, trial_token=provider.trial_token,
            perception=perception or {},
            automation={"active": bool(self.ego_authority.automation_active),
                        "authority_source": self.ego_authority.active_source_id,
                        "authority_epoch": self.ego_authority.epoch},
            trial={"state": self.trial_state.state, "last_event": self.trial_state.last_event,
                   "events_fired": sorted(self.event_scheduler.fired_ids)},
            runtime={"runtime_mode": self.runtime_mode.value},
            personalization=(self._personalization_snapshot.source_values()
                             if self._personalization_snapshot is not None else None),
            scenario_preparation=self._scenario_preparation_snapshot.source_values(),
        )
        current = slot.current
        result = provider.begin_update(
            live_state=observation, condition=condition, binding=binding,
            base_revision=current.number, base_plan_digest=current.artifact.plan_digest,
            disclosure_sink=self.logger.record_research_disclosure,
        )
        if result["status"] == "pending":
            slot.pending_correlation_id = result["correlation_id"]
            slot.last_update_outcome = "pending"
        else:
            slot.last_update_outcome = "rejected"
        self.logger.record_warning_update(
            self.simulation_time, result["status"],
            {**result, "revision": current.number, "plan_digest": current.artifact.plan_digest},
        )
        self._flush_external_events()
        return result

    def _drain_warning_update(self):
        slot = self._running_warning
        if slot is None or slot.pending_correlation_id is None:
            return
        condition = self.condition_manager.active_condition
        provider = self.condition_manager.decision_manager.provider(condition["decision"]["provider_id"])
        if not isinstance(provider, ExternalLLMProvider):
            slot.pending_correlation_id = None
            slot.last_update_outcome = "provider_missing"
            self.logger.record_warning_update(self.simulation_time, "provider_missing")
            return
        if not slot.accepting_updates:
            provider.invalidate("pending_cancelled_after_tor", self.simulation_time)
            slot.pending_correlation_id = None
            self.logger.record_warning_update(self.simulation_time, "pending_cancelled_after_tor")
            self._flush_external_events()
            return
        completion = provider.poll_update(
            current_condition=condition, current_epoch=provider.epoch,
            current_trial_token=provider.trial_token,
            simulation_time_s=self.simulation_time,
        )
        if completion is None:
            return
        pending_id = slot.pending_correlation_id
        slot.pending_correlation_id = None
        detail = {"correlation_id": completion.correlation_id,
                  "request_digest": completion.request_digest,
                  "disclosure_digest": completion.disclosure_digest,
                  "sample_manifest_digest": completion.sample_manifest_digest,
                  "source_fields": list(completion.source_fields),
                  "base_revision": completion.metadata["base_revision"],
                  "base_plan_digest": completion.metadata["base_plan_digest"]}
        if (completion.correlation_id != pending_id or not slot.accepting_updates
                or completion.metadata["base_revision"] != slot.current.number
                or completion.metadata["base_plan_digest"] != slot.current.artifact.plan_digest
                or completion.metadata["condition_digest"] != canonical_digest(condition)
                or completion.binding is not self._research_binding):
            slot.last_update_outcome = "stale"
            self.logger.record_warning_update(self.simulation_time, "stale", detail)
            self._flush_external_events()
            return
        if completion.outcome == "keep":
            slot.last_update_outcome = "keep"
            self.logger.record_warning_update(self.simulation_time, "keep", detail)
            self._flush_external_events()
            return
        if completion.outcome != "replace":
            slot.last_update_outcome = completion.outcome
            self.logger.record_warning_update(
                self.simulation_time, completion.outcome,
                {**detail, "reason": completion.reason},
            )
            self._flush_external_events()
            return
        try:
            proposal = completion.result.proposal
            binding = self._research_binding
            binding_doc = binding.document()
            message_id = (proposal.message_stimulus_id if binding.scope("message")
                          else binding_doc["baseline_message_id"])
            delivery_id = (proposal.delivery_stimulus_id if binding.scope("delivery")
                           else binding_doc["baseline_delivery_id"])
            base = slot.current.artifact.plan_copy()
            resolved = resolve_stimuli_to_plan(
                binding.library_snapshot, base, message_id, delivery_id,
                "external_update" if binding.scope("message") else "baseline",
                "external_update" if binding.scope("delivery") else "baseline",
                binding.library_snapshot.digest,
            )
            resolved["source"] = "prepared_traffic_update"
            resolved["simulation_time_s"] = float(self.simulation_time)
            resolved["provenance"].update({
                "update_correlation_id": completion.correlation_id,
                "update_request_digest": completion.request_digest,
                "update_disclosure_digest": completion.disclosure_digest,
                "update_sample_manifest_digest": completion.sample_manifest_digest,
            })
            # Set ownership only after resolution; replace is an atomic local swap.
            slot.pending_correlation_id = pending_id
            revision = slot.replace(
                resolved, condition=condition,
                available_provider_ids=self.condition_manager.available_provider_ids,
                parent_digest=detail["base_plan_digest"],
                correlation_id=pending_id,
                request_digest=completion.request_digest,
                disclosure_digest=completion.disclosure_digest,
                sample_manifest_digest=completion.sample_manifest_digest,
            )
            self.logger.record_warning_update(
                self.simulation_time, "replace",
                {**detail, "revision": revision.number,
                 "parent_plan_digest": revision.parent_plan_digest,
                 "plan_digest": revision.artifact.plan_digest},
            )
        except (RuntimeError, ValueError, StimulusError) as exc:
            slot.pending_correlation_id = None
            slot.last_update_outcome = "resolution_rejected"
            self.logger.record_warning_update(
                self.simulation_time, "resolution_rejected",
                {**detail, "reason": type(exc).__name__},
            )
        self._flush_external_events()

    def prepare_warning(self, experiment_context=None):
        if self.timeline.is_playing() or self.logger.active:
            raise RuntimeError("Warning preparation requires an idle trial.")
        if not self.is_applied or self.active_scenario is None:
            raise RuntimeError("Load a Scenario and Condition before warning preparation.")
        self._validate_research_binding_current()
        if experiment_context is not None:
            self.set_experiment_context(experiment_context)
        self.experiment_context["condition_id"] = self.condition_manager.active_condition["condition_id"]
        self.condition_manager.invalidate_external("new_warning_preparation")
        self.logger.abandon_pretrial_reservation()
        self._preparation_completion = None
        self._captured_preparation_context = None
        condition = self.condition_manager.active_condition
        scopes = condition["decision"]
        external = bool(scopes.get("personalize_delivery") or scopes.get("personalize_message"))
        provider_id = scopes.get("provider_id", "fixed")
        provider = self.condition_manager.decision_manager.provider(provider_id)
        if external and provider is None:
            self.warning_preparation.fail("provider_unavailable")
            return self.preparation_status()
        if external and isinstance(provider, ExternalLLMProvider):
            if provider.readiness().get("status") != "ready":
                self.warning_preparation.fail("provider_unavailable")
                return self.preparation_status()
            if self._research_binding is not None:
                self.logger.reserve_pretrial_disclosure(
                    self.experiment_context, self.active_scenario["scenario_name"]
                )
                provider._disclosure_sink = self.logger.record_pretrial_research_disclosure
            else:
                provider._disclosure_sink = self.logger.record_research_disclosure
            epoch, token = provider.activate_trial()
            perception = self.perception.snapshot()
            self._sync_live_state(perception)
            live = self.live_state.snapshot()
            observation = ObservationContext.create(
                simulation_time_s=float(self.simulation_time),
                live_state_sequence=int(live.get("sequence", 0)),
                epoch=epoch, trial_token=token, perception=perception or {},
                automation={"active": bool(self.ego_authority.automation_active),
                            "authority_source": self.ego_authority.active_source_id,
                            "authority_epoch": self.ego_authority.epoch},
                trial={"state": self.trial_state.state, "last_event": self.trial_state.last_event,
                       "events_fired": sorted(self.event_scheduler.fired_ids)},
                runtime={"runtime_mode": self.runtime_mode.value},
                personalization=(self._personalization_snapshot.source_values()
                                 if self._personalization_snapshot is not None else None),
                scenario_preparation=self._scenario_preparation_snapshot.source_values(),
            )
            self._captured_preparation_context = canonical_digest({
                "perception": dict(observation.perception),
                "automation": dict(observation.automation), "trial": dict(observation.trial),
                "runtime": dict(observation.runtime), "sequence": observation.live_state_sequence,
                "simulation_time_s": observation.simulation_time_s,
            })
            generation = self.warning_preparation.begin(self._warning_inputs())
            base = self.condition_manager.decision_manager._base_plan(
                condition, self.simulation_time, "preparation"
            )
            base["provenance"].update({"personalize_delivery": bool(scopes.get("personalize_delivery")),
                                       "personalize_message": bool(scopes.get("personalize_message"))})
            accepted = provider.begin(base_plan=base, live_state=observation,
                                      condition=condition,
                                      scopes={"delivery": bool(scopes.get("personalize_delivery")),
                                              "message": bool(scopes.get("personalize_message"))})
            if not accepted:
                self.warning_preparation.fail("provider_request_rejected")
            self._flush_external_events()
            return self.preparation_status()
        generation = self.warning_preparation.begin(self._warning_inputs())
        try:
            plan = self.condition_manager.build_warning_plan(
                self.live_state.snapshot(), self.simulation_time, source="preparation"
            )
            if plan is None or not self.warning_preparation.finish(
                generation, plan, condition, self.condition_manager.available_provider_ids
            ):
                self.warning_preparation.fail("local_resolution_failed")
        except (RuntimeError, ValueError):
            self.warning_preparation.fail("local_resolution_failed")
        return self.preparation_status()

    def _activate_live_external_trial(self, provider):
        provider._disclosure_sink = self.logger.record_research_disclosure
        self.condition_manager.activate_external_trial()

    def run(self, experiment_context=None):
        if not self.is_applied or self.active_scenario is None:
            raise RuntimeError("Prepare a trial before starting it.")
        if self._scenario_preparation_snapshot is None or (
            project_scenario_preparation(self.active_scenario).digest
            != self._scenario_preparation_snapshot.digest
        ):
            raise RuntimeError("Prepared scenario context is missing or stale.")
        prepared_mode = self.warning_execution_mode == "PREPARED"
        self._validate_research_binding_current(require_provider_ready=not prepared_mode)
        if experiment_context is not None:
            self.set_experiment_context(experiment_context)
        artifact = None
        if prepared_mode:
            if self.preparation_status()["status"] != "PREPARED":
                raise RuntimeError("Warning must be prepared and current before START.")
            artifact = self.prepared_warning()
            if artifact is None:
                raise RuntimeError("Frozen WarningPlan is unavailable before START.")
            # Both immutable byte digests must still verify before vehicle motion.
            artifact.plan_copy()
            artifact.input_copy()
        else:
            decision = self.condition_manager.active_condition["decision"]
            provider = self.condition_manager.decision_manager.provider(decision["provider_id"])
            if (not (decision.get("personalize_delivery") or decision.get("personalize_message"))
                    or not isinstance(provider, ExternalLLMProvider)
                    or provider.readiness().get("status") != "ready"):
                raise RuntimeError("LIVE_EXTERNAL requires an authorized ready external condition.")
        if self.logger._reserved_identity is not None:
            expected = self.logger._reserved_identity[:4]
            actual = (str(self.experiment_context.get("participant_id", "")).strip(),
                      str(self.experiment_context.get("session_id", "")).strip(),
                      str(self.condition_manager.active_condition["condition_id"]),
                      int(self.experiment_context.get("trial_number", 0)))
            if actual != expected:
                raise RuntimeError("Pretrial participant log identity changed before START.")
        # The loaded Condition is authoritative; do not allow a free-text
        # context label to diverge from the actual warning policy.
        self.experiment_context["condition_id"] = (
            self.condition_manager.active_condition.get("condition_id", "no_warning_control")
        )

        # reset_all() also protects existing logs from accidental overwrite.
        self.reset_all(preserve_warning=True)
        if prepared_mode:
            identity = (str(self.experiment_context["participant_id"]),
                        str(self.experiment_context["session_id"]),
                        str(self.condition_manager.active_condition["condition_id"]),
                        int(self.experiment_context["trial_number"]))
            self._running_warning = RunningWarningSlot(artifact, identity)
        else:
            self._activate_live_external_trial(provider)
        automated = bool(self.active_scenario["ego"].get("automated_on_run", True))
        if automated:
            self.ego_authority.start_automation(
                self.active_scenario["ego"], time_s=0.0
            )
        else:
            self.ego_authority.release_to_manual(
                time_s=0.0, reason="manual_start"
            )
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
            runtime_mode=self.runtime_mode,
            device_bindings=self.device_hub.binding_provenance(),
            device_plan=self._device_plan_snapshot,
            personalization_context=(
                self._personalization_snapshot.audit()
                if self._personalization_snapshot is not None else None
            ),
            scenario_preparation=self._scenario_preparation_snapshot.audit(),
            warning_execution=({"mode": "PREPARED", **self._running_warning.original.audit()}
                               if prepared_mode else {"mode": "LIVE_EXTERNAL"}),
        )
        try:
            self.device_hub.connect()
        except Exception:
            self.logger.finalize(
                final_state="ABORTED",
                reason="required_device_connect_failed",
                simulation_time_s=self.simulation_time,
            )
            raise
        self._flush_ego_provenance()

    def mark_hazard(self, time_s, reason="hazard_triggered"):
        self.trial_state.hazard(time_s, reason)

    def trigger_tor(self, time_s, release_automation=True, reason="tor_triggered"):
        self.trial_state.tor(time_s, reason)
        self.ego_authority.request_takeover(time_s=float(time_s), reason=reason)
        self._flush_ego_provenance()
        try:
            if self.warning_execution_mode == "PREPARED":
                slot = self._running_warning
                if slot is None:
                    raise RuntimeError("Running warning slot is missing at TOR.")
                if not slot.close_at_tor():
                    return  # one frozen revision may be presented only once per trial
                revision = slot.current
                if self.logger.active:
                    try:
                        self.logger.record_warning_update(
                            time_s, slot.last_update_outcome,
                            {"revision": revision.number, "plan_digest": revision.artifact.plan_digest},
                        )
                    except Exception as exc:
                        print(f"[LLM-PDA M8] Warning update audit logging warning: {type(exc).__name__}")
                plan = None
                hmi_record = None
                failure = None
                try:
                    plan = revision.artifact.plan_copy()
                    hmi_record = self.hmi.present_warning_plan(plan, float(time_s))
                except Exception as exc:
                    failure = type(exc).__name__
                    print(f"[LLM-PDA M8] Prepared warning execution failed: {failure}")
                execution = audit_warning_execution(revision, plan, hmi_record, failure)
                if self.logger.active:
                    try:
                        self.logger.record_warning_plan(
                            float(time_s), plan, hmi_record, revision.audit(), execution
                        )
                    except Exception as exc:
                        print(f"[LLM-PDA M8] Warning audit logging warning: {type(exc).__name__}")
            else:
                self._trigger_live_external_warning(float(time_s))
        finally:
            if release_automation:
                self.ego_authority.release_to_manual(
                    time_s=float(time_s), reason="tor_release"
                )
                self._pending_manual_after_tor = True
            self._flush_ego_provenance()

    def _trigger_live_external_warning(self, time_s):
        decision_input = self.live_state.snapshot()
        identity = self.condition_manager.external_context_identity()
        if identity is None:
            raise RuntimeError("LIVE_EXTERNAL trial identity is unavailable.")
        perception = self.perception.snapshot()
        self._sync_live_state(perception)
        epoch, trial_token = identity
        live = self.live_state.snapshot()
        decision_input = ObservationContext.create(
            simulation_time_s=time_s, live_state_sequence=int(live.get("sequence", 0)),
            epoch=epoch, trial_token=trial_token, perception=perception or {},
            automation={"active": bool(self.ego_authority.automation_active),
                        "authority_source": self.ego_authority.active_source_id,
                        "authority_epoch": self.ego_authority.epoch},
            trial={"state": self.trial_state.state, "last_event": self.trial_state.last_event,
                   "events_fired": sorted(self.event_scheduler.fired_ids)},
            runtime={"runtime_mode": self.runtime_mode.value},
            personalization=(self._personalization_snapshot.source_values()
                             if self._personalization_snapshot is not None else None),
            scenario_preparation=self._scenario_preparation_snapshot.source_values(),
        )
        plan = self.condition_manager.build_warning_plan(
            live_state=decision_input, simulation_time_s=time_s, source="tor"
        )
        self._live_external_pending = plan is None
        if plan is not None:
            hmi_record = self.hmi.present_warning_plan(plan, time_s)
            if self.logger.active:
                self.logger.record_warning_plan(time_s, plan, hmi_record)
        self._flush_external_events()

    def manual_handoff(self, reason="manual_handoff"):
        self.ego_authority.release_to_manual(
            time_s=self.simulation_time, reason=reason
        )
        self._flush_ego_provenance()
        self.trial_state.manual(self.simulation_time, reason)
        self._pending_manual_after_tor = False

    def mark_event(self, time_s, reason="event_marker"):
        self.trial_state._record(time_s, self.trial_state.state, reason)

    def complete_trial(self, time_s=None, stop_timeline=True, reason="trial_complete"):
        self._running_warning = None
        self._live_external_pending = False
        when = self.simulation_time if time_s is None else float(time_s)
        self.ego_authority.release_to_manual(time_s=when, reason=reason)
        self._flush_ego_provenance()
        self.hmi.clear_active_outputs()
        self.trial_state.complete(when, reason)
        self.condition_manager.invalidate_external("trial_complete", when)
        self._flush_external_events()
        self._pending_manual_after_tor = False
        self._pending_log_finalize = ("COMPLETE", str(reason), float(when))
        if stop_timeline and self.timeline.is_playing():
            self.timeline.stop()
        self._sync_live_state(self.perception.snapshot())
        if not self._scheduler_updating:
            # An explicit call has no guaranteed next update frame, particularly
            # after stop(). Capture the terminal state before closing the log.
            try:
                if self.logger.active:
                    self.logger.update(
                        self.simulation_time, 0.0, self.perception.snapshot(),
                        self.ego_authority.control_snapshot(),
                        self.ego_authority.automation_active,
                        self.trial_state, self.event_scheduler,
                    )
            finally:
                self._finalize_pending_log()

    def _finalize_pending_log(self):
        pending = self._pending_log_finalize
        if pending is None:
            return
        if self.logger.active:
            final_state, reason, when = pending
            self.logger.finalize(
                final_state=final_state, reason=reason, simulation_time_s=when
            )
        self._pending_log_finalize = None

    def abort_trial(self):
        self._running_warning = None
        self._live_external_pending = False
        self.warning_preparation.cancel_pending("trial_abort")
        self.warning_preparation.stale("trial_abort")
        self.logger.abandon_pretrial_reservation()
        self.ego_authority.release_to_manual(
            time_s=self.simulation_time, reason="researcher_abort"
        )
        self._flush_ego_provenance()
        self.hmi.clear_active_outputs()
        if self.timeline.is_playing():
            self.timeline.stop()
        self.trial_state.abort(self.simulation_time, "researcher_abort")
        self.condition_manager.invalidate_external("trial_abort", self.simulation_time)
        self._flush_external_events()
        self._pending_manual_after_tor = False
        self._sync_live_state(self.perception.snapshot())
        if self.logger.active:
            try:
                self.logger.update(
                    self.simulation_time,
                    0.0,
                    self.perception.snapshot(),
                    self.ego_authority.control_snapshot(),
                    self.ego_authority.automation_active,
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
            "automation_active": bool(self.ego_authority.automation_active),
            "runtime_mode": self.runtime_mode.value,
            "ego_authority_source": self.ego_authority.active_source_id,
            "ego_authority_epoch": self.ego_authority.epoch,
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
                automation_active=self.ego_authority.automation_active,
                trial_state=self.trial_state.state,
                last_event=self.trial_state.last_event,
                events_fired=fired,
            )
        else:
            self.live_state.update_context(
                scenario_name=scenario_name,
                simulation_time_s=self.simulation_time,
                running=self.timeline.is_playing(),
                automation_active=self.ego_authority.automation_active,
                trial_state=self.trial_state.state,
                last_event=self.trial_state.last_event,
                events_fired=fired,
            )

    def _on_update(self, event):
        self._drain_external_decision()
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
        self.ego_authority.update(dt, time_s=self.simulation_time)

        self.traffic_provider.step(self.simulation_time)

        perception_state = self.perception.update(dt, self.simulation_time)
        self._scheduler_updating = True
        try:
            self.event_scheduler.update(
                self.simulation_time,
                perception_state,
                self,
            )
        finally:
            self._scheduler_updating = False
        self._sync_live_state(perception_state)

        self._device_step += 1
        device_records = self.device_hub.update(
            StepContext(
                step=self._device_step,
                simulation_time_ns=int(round(self.simulation_time * 1_000_000_000)),
                host_monotonic_ns=int(self._host_monotonic_ns()),
                runtime_mode=self.runtime_mode.value,
                reset_epoch=self.device_hub.reset_epoch,
            )
        )
        if self.logger.active:
            for record in device_records:
                self.logger.record_device_time_event(record)
        self.device_hub.drain()
        if self._device_abort_pending is not None:
            binding_id = self._device_abort_pending
            self._device_abort_pending = None
            self.abort_trial()
            return

        if self.logger.active:
            physical_input = self.logger.update(
                self.simulation_time,
                dt,
                perception_state,
                self.ego_authority.control_snapshot(),
                self.ego_authority.automation_active,
                self.trial_state,
                self.event_scheduler,
            )
            if physical_input is not None:
                self.ego_authority.record_physical_input(
                    EgoControlAuthority.MANUAL_SOURCE_ID,
                    time_s=self.simulation_time,
                    **physical_input,
                )
            self._flush_ego_provenance()

        self._finalize_pending_log()

    def _flush_ego_provenance(self):
        records = self.ego_authority.provenance_records()
        while self._provenance_log_index < len(records):
            record = records[self._provenance_log_index]
            self._provenance_log_index += 1
            self.logger.record_control_authority_provenance(record)

    def _on_device_event(self, event):
        if self.logger.active:
            self.logger.record_device_time_event(event)

    def _on_device_loss(self, binding_id):
        if self._device_abort_pending is None:
            self._device_abort_pending = str(binding_id)

    def configure_external_llm(
        self, provider_config, *, connector=None, secret_provider=None,
        registry=None, monotonic=None, id_factory=None, diagnostic_dir=None,
    ):
        """Explicit operator-only injection; absent configuration means no worker/network."""
        if self.timeline.is_playing() or self.logger.active:
            raise RuntimeError("External LLM configuration is frozen while a trial is active.")
        self.warning_preparation.stale("provider_policy_changed")
        parsed_config = (
            provider_config if isinstance(provider_config, ProviderConfig)
            else parse_provider_config(provider_config)
        )
        for existing_id in sorted(
            self.condition_manager.available_provider_ids.difference({"fixed"})
        ):
            self.condition_manager.unregister_provider(existing_id)
        selected_registry = registry or self._external_llm_registry
        provider = ExternalLLMProvider(
            parsed_config, registry=selected_registry, connector=connector,
            secret_provider=secret_provider, monotonic=monotonic,
            id_factory=id_factory, diagnostic_dir=(
                DIAGNOSTIC_DIR if diagnostic_dir is None else diagnostic_dir
            ),
            disclosure_sink=self.logger.record_research_disclosure,
        )
        self._external_llm_registry = selected_registry
        self.condition_manager.register_provider(provider.provider_id, provider)
        if self._research_binding is not None:
            self._research_binding = None
            self._research_rebind_required = True
        return provider.config.redacted_dict()

    def external_llm_descriptors(self):
        return self._external_llm_registry.descriptors()

    def disable_external_llm(self):
        if self.timeline.is_playing() or self.logger.active:
            raise RuntimeError("External LLM configuration is frozen while a trial is active.")
        self.warning_preparation.stale("provider_disabled")
        for provider_id in sorted(
            self.condition_manager.available_provider_ids.difference({"fixed"})
        ):
            self.condition_manager.unregister_provider(provider_id)
        if self._research_binding is not None:
            self._research_binding = None
            self._research_rebind_required = True
        return {"enabled": False, "status": "not_configured"}

    def external_llm_readiness(self):
        provider_ids = sorted(
            self.condition_manager.available_provider_ids.difference({"fixed"})
        )
        if not provider_ids:
            return {"status": "not_configured"}
        readiness = self.condition_manager.provider_readiness(provider_ids[0])
        result = {"status": str(readiness.get("status", "failed"))}
        if readiness.get("reason") is not None:
            result["reason"] = str(readiness["reason"])
        return result

    def external_llm_monitor(self):
        provider_ids = sorted(
            self.condition_manager.available_provider_ids.difference({"fixed"})
        )
        if not provider_ids:
            return {
                "enabled": False, "readiness": {"status": "not_configured"},
                "last_request": None, "last_result": None,
            }
        return self.condition_manager.provider_monitor(provider_ids[0])

    def _drain_external_decision(self):
        if self._running_warning is not None:
            if self._running_warning.pending_correlation_id is not None:
                self._drain_warning_update()
            return
        if self.warning_execution_mode == "LIVE_EXTERNAL" and self.logger.active:
            if not self._live_external_pending:
                return
            completion = self.condition_manager.poll_external(self.simulation_time)
            if completion is not None:
                self._live_external_pending = False
                try:
                    plan = self.condition_manager.complete_external(completion)
                    hmi_record = self.hmi.present_warning_plan(plan, self.simulation_time)
                    self.condition_manager.mark_external_hmi_execution(
                        completion, hmi_record, plan, self.simulation_time
                    )
                    if self.logger.active:
                        self.logger.record_warning_plan(self.simulation_time, plan, hmi_record)
                except (RuntimeError, ValueError) as exc:
                    print(f"[LLM-PDA M8] Live external warning rejected: {type(exc).__name__}")
            self._flush_external_events()
            return
        if self.warning_preparation.state != "PREPARING":
            return
        self.preparation_status()
        completion = self.condition_manager.poll_external(self.simulation_time)
        if completion is not None:
            try:
                if self.warning_preparation.state != "PREPARING":
                    raise RuntimeError("External preparation generation is no longer current.")
                plan = self.condition_manager.complete_external(completion)
                if self.preparation_status()["status"] == "PREPARING":
                    if self.warning_preparation.finish(
                        self.warning_preparation.generation, plan,
                        self.condition_manager.active_condition,
                        self.condition_manager.available_provider_ids,
                        completion.correlation_id,
                    ):
                        self._preparation_completion = completion
            except (RuntimeError, ValueError) as exc:
                self.warning_preparation.fail("external_resolution_failed")
                print(f"[LLM-PDA M8] External warning rejected: {type(exc).__name__}")
        elif self.warning_preparation.state == "PREPARING":
            provider_id = self.condition_manager.active_condition["decision"]["provider_id"]
            provider = self.condition_manager.decision_manager.provider(provider_id)
            if provider is None or provider._pending is None or provider._pending.timed_out:
                self.warning_preparation.fail("provider_completion_failed")
        self._flush_external_events()

    def _flush_external_events(self):
        for record in self.condition_manager.drain_external_events():
            if self.logger.active:
                try:
                    self.logger.record_external_llm_event(record)
                except (RuntimeError, ValueError) as exc:
                    print(f"[LLM-PDA M8] External event logging warning: {type(exc).__name__}")

    def configure_device_hub(self, bindings, adapters, *, mappings=None, host_clock=None):
        """Install the one frozen U1 hub before a trial; no device controls world state."""
        if self.timeline.is_playing() or self.logger.active:
            raise RuntimeError("DeviceHub configuration is frozen while a trial is active.")
        self.device_hub.close()
        self.device_hub = DeviceHub(
            tuple(bindings),
            adapters,
            mappings=mappings,
            event_sink=self._on_device_event,
            loss_sink=self._on_device_loss,
        )
        if host_clock is not None:
            self._host_monotonic_ns = host_clock
