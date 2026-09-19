import omni.kit.app
import omni.ui as ui
import omni.usd

from .paths import CONDITION_DIR
from .researcher_control import (
    FIXED_SCENE_NAME,
    TRAFFIC_NAMES,
    TRIGGER_TYPES,
    condition_spec_for_modalities,
    format_live_monitor,
    map_researcher_scenario,
    resolve_saved_condition,
)
from .runtime_mode import RuntimeMode
from .scenario_model import (
    DEFAULTS,
    LANES,
    PLACEMENT_MODES,
    RELATIONS,
    get_event,
    normalize_scenario,
)
from .study_service import StudyService


TRIGGER_LABELS = ("Time (s)", "Front TTC <= (s)")


def _combo_index(combo):
    return combo.model.get_item_value_model().get_value_as_int()


class ScenarioEditor:
    """Single fixed-scene researcher control panel over StudyService."""

    def __init__(self, parent_set_status=None):
        self._external_status = parent_set_status
        self.manager = None
        self.manager_stage = None
        self._ui_subscription = None
        self._ui_elapsed = 0.0
        self._loaded_scenario = normalize_scenario(DEFAULTS)
        self._verified_condition_id = None

        self.vehicle_widgets = {}
        self.status_label = None
        self.monitor_label = None
        self.condition_status_label = None

        self.participant_model = None
        self.session_model = None
        self.trial_number_model = None
        self.ego_start_z_model = None
        self.ego_lane_combo = None
        self.ego_speed_model = None
        self.ego_auto_model = None
        self.ego_lane_hold_model = None
        self.hazard_enabled_model = None
        self.hazard_trigger_combo = None
        self.hazard_trigger_value_model = None
        self.hazard_target_combo = None
        self.hazard_target_speed_model = None
        self.hazard_rate_model = None
        self.tor_enabled_model = None
        self.tor_trigger_combo = None
        self.tor_trigger_value_model = None
        self.tor_release_model = None
        self.end_enabled_model = None
        self.end_time_model = None
        self.condition_visual_model = None
        self.condition_audio_model = None
        self.condition_tactile_model = None

    def shutdown(self):
        self._ui_subscription = None
        if self.manager is not None:
            try:
                self.manager.shutdown()
            except Exception:
                pass
        self.manager = None
        self.manager_stage = None
        self.vehicle_widgets.clear()

    def _set_status(self, text):
        value = str(text)
        if self.status_label is not None:
            self.status_label.text = value
        if self._external_status is not None:
            try:
                self._external_status(value)
            except Exception:
                pass
        print("[LLM-PDA M8] " + value.replace("\n", " | "))

    def _ensure_manager(self):
        stage = omni.usd.get_context().get_stage()
        if stage is None:
            if self.manager is not None:
                self.manager.shutdown()
                self.manager = None
                self.manager_stage = None
            raise RuntimeError("No USD stage is open. Open the saved simulator scene first.")
        if self.manager is not None and stage is self.manager_stage:
            return self.manager
        if self.manager is not None:
            self.manager.shutdown()
        self.manager = StudyService.for_stage(stage)
        self.manager_stage = stage
        return self.manager

    def build_ui(self):
        defaults = self._loaded_scenario
        ego = defaults["ego"]
        hazard = get_event(defaults, "lead_brake", {})
        tor = get_event(defaults, "tor", {})
        trial_end = get_event(defaults, "trial_end", {})

        with ui.VStack(spacing=8, height=0):
            ui.Label("LLM-PDA RESEARCHER CONTROL", height=28)
            ui.Label("Draft edits apply on the next START. RESET reuses the applied trial.", height=20)

            with ui.CollapsableFrame("Trial Setup", collapsed=False):
                with ui.VStack(spacing=5, height=0):
                    self.participant_model = ui.SimpleStringModel("P001")
                    self._string_row("Participant ID", self.participant_model)
                    self.session_model = ui.SimpleStringModel("S01")
                    self._string_row("Session ID", self.session_model)
                    self.trial_number_model = ui.SimpleIntModel(1)
                    with ui.HStack(height=27):
                        ui.Label("Trial number", width=165)
                        ui.IntField(self.trial_number_model)
                    ui.Label(f"Fixed saved scene: {FIXED_SCENE_NAME}", height=20)

            with ui.CollapsableFrame("Live Trial Monitor", collapsed=False):
                with ui.VStack(spacing=4, height=0):
                    self.monitor_label = ui.Label(
                        f"Stage: NOT OPEN\nExpected fixed scene: {FIXED_SCENE_NAME}",
                        word_wrap=True,
                        height=185,
                    )

            with ui.CollapsableFrame("Ego Vehicle", collapsed=False):
                with ui.VStack(spacing=5, height=0):
                    self.ego_start_z_model = ui.SimpleFloatModel(float(ego["start_z_m"]))
                    self._float_row("Start Z", self.ego_start_z_model, "m")
                    with ui.HStack(height=26):
                        ui.Label("Lane", width=165)
                        self.ego_lane_combo = ui.ComboBox(LANES.index(ego["target_lane"]), *LANES)
                    self.ego_speed_model = ui.SimpleFloatModel(float(ego["target_speed_mps"]))
                    self._float_row("Automated speed", self.ego_speed_model, "m/s")
                    self.ego_auto_model = ui.SimpleBoolModel(bool(ego["automated_on_run"]))
                    self._bool_row("Start automated", self.ego_auto_model)
                    self.ego_lane_hold_model = ui.SimpleBoolModel(bool(ego["lane_hold_enabled"]))
                    self._bool_row("Lane hold", self.ego_lane_hold_model)

            with ui.CollapsableFrame("Traffic Vehicles", collapsed=True):
                with ui.VStack(spacing=5, height=0):
                    for name in TRAFFIC_NAMES:
                        self._build_vehicle(name, defaults["traffic"][name])

            with ui.CollapsableFrame("Takeover Event", collapsed=False):
                with ui.VStack(spacing=6, height=0):
                    ui.Label("Hazard", height=22)
                    self.hazard_enabled_model = ui.SimpleBoolModel(bool(hazard.get("enabled", True)))
                    self._bool_row("Hazard enabled", self.hazard_enabled_model)
                    hazard_trigger = hazard.get("trigger", {})
                    htype = hazard_trigger.get("type", "time")
                    with ui.HStack(height=26):
                        ui.Label("Hazard trigger", width=165)
                        self.hazard_trigger_combo = ui.ComboBox(
                            TRIGGER_TYPES.index(htype) if htype in TRIGGER_TYPES else 0,
                            *TRIGGER_LABELS,
                        )
                    self.hazard_trigger_value_model = ui.SimpleFloatModel(float(hazard_trigger.get("value", 8.0)))
                    self._float_row("Hazard trigger value", self.hazard_trigger_value_model, "s")
                    haction = hazard.get("action", {})
                    target = haction.get("target", "CenterFrontVehicle")
                    with ui.HStack(height=26):
                        ui.Label("Hazard target", width=165)
                        self.hazard_target_combo = ui.ComboBox(
                            TRAFFIC_NAMES.index(target) if target in TRAFFIC_NAMES else 0,
                            *TRAFFIC_NAMES,
                        )
                    self.hazard_target_speed_model = ui.SimpleFloatModel(float(haction.get("target_speed_mps", 1.0)))
                    self._float_row("Target speed", self.hazard_target_speed_model, "m/s")
                    self.hazard_rate_model = ui.SimpleFloatModel(float(haction.get("rate_mps2", 4.0)))
                    self._float_row("Change rate", self.hazard_rate_model, "m/s^2")

                    ui.Separator()
                    ui.Label("Takeover Request", height=22)
                    self.tor_enabled_model = ui.SimpleBoolModel(bool(tor.get("enabled", True)))
                    self._bool_row("TOR enabled", self.tor_enabled_model)
                    tor_trigger = tor.get("trigger", {})
                    ttype = tor_trigger.get("type", "front_ttc_below")
                    with ui.HStack(height=26):
                        ui.Label("TOR trigger", width=165)
                        self.tor_trigger_combo = ui.ComboBox(
                            TRIGGER_TYPES.index(ttype) if ttype in TRIGGER_TYPES else 1,
                            *TRIGGER_LABELS,
                        )
                    self.tor_trigger_value_model = ui.SimpleFloatModel(float(tor_trigger.get("value", 5.0)))
                    self._float_row("TOR trigger value", self.tor_trigger_value_model, "s")
                    self.tor_release_model = ui.SimpleBoolModel(bool(tor.get("action", {}).get("release_automation", True)))
                    self._bool_row("Release automation", self.tor_release_model)

                    ui.Separator()
                    ui.Label("Trial End", height=22)
                    self.end_enabled_model = ui.SimpleBoolModel(bool(trial_end.get("enabled", True)))
                    self._bool_row("Trial auto-end", self.end_enabled_model)
                    self.end_time_model = ui.SimpleFloatModel(float(trial_end.get("trigger", {}).get("value", 12.0)))
                    self._float_row("End after TOR", self.end_time_model, "s")

            with ui.CollapsableFrame("Warning Modalities", collapsed=False):
                with ui.VStack(spacing=5, height=0):
                    self.condition_visual_model = ui.SimpleBoolModel(False)
                    self._bool_row("Visual", self.condition_visual_model)
                    self.condition_audio_model = ui.SimpleBoolModel(False)
                    self._bool_row("Audio", self.condition_audio_model)
                    self.condition_tactile_model = ui.SimpleBoolModel(False)
                    self._bool_row("Tactile", self.condition_tactile_model)
                    self.condition_status_label = ui.Label("", word_wrap=True, height=38)

            with ui.HStack(height=44, spacing=6):
                ui.Button("START TRIAL", clicked_fn=self._on_start)
                ui.Button("RESET TRIAL", clicked_fn=self._on_reset_trial)
                ui.Button("ABORT / STOP", clicked_fn=self._on_abort)

            self.status_label = ui.Label("Ready. Draft controls have not been applied.", word_wrap=True, height=58)

        if self._ui_subscription is None:
            self._ui_subscription = (
                omni.kit.app.get_app()
                .get_update_event_stream()
                .create_subscription_to_pop(
                    self._on_ui_update,
                    name="LLM-PDA Researcher Control Monitor",
                )
            )
        self._refresh_condition_status()
        self._refresh_placement_labels()
        self._refresh_monitor()

    @staticmethod
    def _string_row(label, model):
        with ui.HStack(height=27):
            ui.Label(label, width=165)
            ui.StringField(model)

    @staticmethod
    def _float_row(label, model, unit):
        with ui.HStack(height=26):
            ui.Label(label, width=165)
            ui.FloatField(model)
            ui.Label(unit, width=52)

    @staticmethod
    def _bool_row(label, model):
        with ui.HStack(height=26):
            ui.Label(label, width=165)
            ui.CheckBox(model)

    def _build_vehicle(self, name, defaults):
        with ui.CollapsableFrame(name, collapsed=True):
            with ui.VStack(spacing=4, height=0):
                enabled_model = ui.SimpleBoolModel(bool(defaults["enabled"]))
                self._bool_row("Enabled", enabled_model)
                with ui.HStack(height=24):
                    ui.Label("Lane", width=165)
                    lane_combo = ui.ComboBox(LANES.index(defaults["lane"]), *LANES)
                with ui.HStack(height=24):
                    ui.Label("Position relative", width=165)
                    relation_combo = ui.ComboBox(RELATIONS.index(defaults["relation"]), *RELATIONS)
                with ui.HStack(height=24):
                    ui.Label("Placement", width=165)
                    placement_combo = ui.ComboBox(
                        PLACEMENT_MODES.index(defaults["placement_mode"]), *PLACEMENT_MODES
                    )
                placement_model = ui.SimpleFloatModel(float(defaults["placement_value"]))
                with ui.HStack(height=24):
                    placement_label = ui.Label("", width=165)
                    ui.FloatField(placement_model)
                speed_model = ui.SimpleFloatModel(float(defaults["speed_mps"]))
                self._float_row("Initial speed", speed_model, "m/s")
        self.vehicle_widgets[name] = {
            "enabled_model": enabled_model,
            "lane_combo": lane_combo,
            "relation_combo": relation_combo,
            "placement_combo": placement_combo,
            "placement_label": placement_label,
            "placement_model": placement_model,
            "speed_model": speed_model,
        }

    def _traffic_draft(self):
        draft = {}
        for name in TRAFFIC_NAMES:
            widgets = self.vehicle_widgets[name]
            draft[name] = {
                "enabled": widgets["enabled_model"].get_value_as_bool(),
                "lane": LANES[_combo_index(widgets["lane_combo"])],
                "relation": RELATIONS[_combo_index(widgets["relation_combo"])],
                "placement_mode": PLACEMENT_MODES[_combo_index(widgets["placement_combo"])],
                "placement_value": widgets["placement_model"].get_value_as_float(),
                "speed_mps": widgets["speed_model"].get_value_as_float(),
            }
        return draft

    def _read_scenario_draft(self):
        return map_researcher_scenario(
            self._loaded_scenario,
            ego={
                "start_z_m": self.ego_start_z_model.get_value_as_float(),
                "target_lane": LANES[_combo_index(self.ego_lane_combo)],
                "target_speed_mps": self.ego_speed_model.get_value_as_float(),
                "automated_on_run": self.ego_auto_model.get_value_as_bool(),
                "lane_hold_enabled": self.ego_lane_hold_model.get_value_as_bool(),
            },
            traffic=self._traffic_draft(),
            hazard={
                "enabled": self.hazard_enabled_model.get_value_as_bool(),
                "trigger_type": TRIGGER_TYPES[_combo_index(self.hazard_trigger_combo)],
                "trigger_value": self.hazard_trigger_value_model.get_value_as_float(),
                "target": TRAFFIC_NAMES[_combo_index(self.hazard_target_combo)],
                "target_speed_mps": self.hazard_target_speed_model.get_value_as_float(),
                "rate_mps2": self.hazard_rate_model.get_value_as_float(),
            },
            tor={
                "enabled": self.tor_enabled_model.get_value_as_bool(),
                "trigger_type": TRIGGER_TYPES[_combo_index(self.tor_trigger_combo)],
                "trigger_value": self.tor_trigger_value_model.get_value_as_float(),
                "release_automation": self.tor_release_model.get_value_as_bool(),
            },
            trial_end={
                "enabled": self.end_enabled_model.get_value_as_bool(),
                "delay_s": self.end_time_model.get_value_as_float(),
            },
        )

    def _modality_values(self):
        return (
            self.condition_visual_model.get_value_as_bool(),
            self.condition_audio_model.get_value_as_bool(),
            self.condition_tactile_model.get_value_as_bool(),
        )

    def _selected_condition_id(self):
        try:
            return condition_spec_for_modalities(*self._modality_values())[0]
        except ValueError:
            return "Unsupported selection"

    def _resolve_condition_draft(self):
        condition = resolve_saved_condition(
            *self._modality_values(), condition_dir=CONDITION_DIR
        )
        self._verified_condition_id = condition["condition_id"]
        return condition

    def _experiment_context(self, condition_id):
        return {
            "participant_id": self.participant_model.get_value_as_string().strip(),
            "session_id": self.session_model.get_value_as_string().strip(),
            "condition_id": str(condition_id),
            "trial_number": self.trial_number_model.get_value_as_int(),
        }

    @staticmethod
    def _format_validation(errors, warnings):
        lines = []
        if errors:
            lines.append("Cannot start trial:")
            lines.extend(f"- {value}" for value in errors)
        if warnings:
            if lines:
                lines.append("")
            lines.append("Warnings:")
            lines.extend(f"- {value}" for value in warnings)
        return "\n".join(lines) if lines else "Scenario valid."

    def _validate_identity(self, context):
        if not context["participant_id"]:
            raise ValueError("Enter a Participant ID before starting the trial.")
        if not context["session_id"]:
            raise ValueError("Enter a Session ID before starting the trial.")
        if context["trial_number"] < 1:
            raise ValueError("Trial number must be 1 or greater.")

    def _on_start(self):
        try:
            manager = self._ensure_manager()
            condition = self._resolve_condition_draft()
            context = self._experiment_context(condition["condition_id"])
            self._validate_identity(context)
            scenario = self._read_scenario_draft()
            ok, errors, warnings, _ = manager.prepare_trial(
                scenario, condition, runtime_mode=RuntimeMode.PARTICIPANT
            )
            if not ok:
                self._set_status(self._format_validation(errors, warnings))
                return
            self._loaded_scenario = scenario
            manager.run(experiment_context=context)
            message = (
                f"Trial {context['trial_number']} started for {context['participant_id']} "
                f"with saved Condition {condition['condition_id']}. Logging is automatic."
            )
            if warnings:
                message += " Warnings: " + "; ".join(str(value) for value in warnings)
            self._set_status(message)
            self._refresh_condition_status()
            self._refresh_monitor()
        except Exception as exc:
            self._set_status(f"START TRIAL failed: {exc}")

    def _on_reset_trial(self):
        try:
            manager = self._ensure_manager()
            if not manager.is_applied or manager.active_scenario is None:
                condition = self._resolve_condition_draft()
                scenario = self._read_scenario_draft()
                ok, errors, warnings, _ = manager.prepare_trial(
                    scenario, condition, runtime_mode=RuntimeMode.PARTICIPANT
                )
                if not ok:
                    self._set_status(self._format_validation(errors, warnings))
                    return
                self._loaded_scenario = scenario
            manager.reset_trial()
            self._set_status(
                "Trial reset to READY using the applied Scenario and saved Condition. "
                "Draft edits remain pending until the next START; trial number is unchanged."
            )
            self._refresh_condition_status()
            self._refresh_monitor()
        except Exception as exc:
            self._set_status(f"RESET TRIAL failed: {exc}")

    def _on_abort(self):
        try:
            if self.manager is not None:
                self.manager.abort_trial()
            self._set_status(
                "Trial aborted/stopped. Any active log was saved with final state ABORTED."
            )
            self._refresh_monitor()
        except Exception as exc:
            self._set_status(f"ABORT / STOP failed: {exc}")

    def _refresh_condition_status(self):
        if self.condition_status_label is None:
            return
        try:
            condition_id, _ = condition_spec_for_modalities(*self._modality_values())
            qualifier = (
                "verified from saved JSON"
                if condition_id == self._verified_condition_id
                else "saved JSON verified on START"
            )
            self.condition_status_label.text = f"Resolved saved Condition: {condition_id} ({qualifier})."
        except ValueError as exc:
            self.condition_status_label.text = f"START blocked: {exc}"

    def _refresh_placement_labels(self):
        labels = {
            "Gap": "Gap distance (m)",
            "TTC": "TTC placement (s)",
            "Absolute Z": "Absolute Z (m)",
        }
        for widgets in self.vehicle_widgets.values():
            mode = PLACEMENT_MODES[_combo_index(widgets["placement_combo"])]
            widgets["placement_label"].text = labels[mode]

    def _on_ui_update(self, event):
        try:
            dt = float(event.payload["dt"])
        except Exception:
            dt = 0.0
        self._ui_elapsed += max(0.0, dt)
        if self._ui_elapsed < 0.25:
            return
        self._ui_elapsed = 0.0
        self._refresh_condition_status()
        self._refresh_placement_labels()
        self._refresh_monitor()

    def _refresh_monitor(self):
        if self.monitor_label is None:
            return
        context = omni.usd.get_context()
        stage = context.get_stage()
        stage_url = context.get_stage_url() if stage is not None else ""
        if self.manager is not None and stage is not self.manager_stage:
            try:
                self.manager.shutdown()
            except Exception:
                pass
            self.manager = None
            self.manager_stage = None
        stage_name = stage_url.replace("\\", "/").rsplit("/", 1)[-1] if stage is not None else None
        if stage is not None and not stage_name:
            stage_name = "USD stage open"
        status = None
        if self.manager is not None:
            try:
                status = self.manager.trial_status()
            except Exception as exc:
                self.monitor_label.text = f"Stage: {stage_name}\nMonitor unavailable: {exc}"
                return
        self.monitor_label.text = format_live_monitor(
            status,
            stage_name=stage_name,
            participant_id=self.participant_model.get_value_as_string().strip(),
            session_id=self.session_model.get_value_as_string().strip(),
            trial_number=self.trial_number_model.get_value_as_int(),
            selected_condition_id=self._selected_condition_id(),
        )
