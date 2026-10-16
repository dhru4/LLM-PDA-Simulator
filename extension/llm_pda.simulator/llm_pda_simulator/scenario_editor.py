import copy
from pathlib import Path

import omni.kit.app
import omni.ui as ui
import omni.usd

from .experiment_configuration import (
    SCHEMA,
    SCHEMA_V2,
    build_configuration,
    configuration_external_settings,
    load_configuration,
    local_json_path,
    materialize_condition,
    materialize_scenario,
    save_configuration,
    save_configuration_as,
)
from .external_llm_sources import default_registry
from .paths import CONDITION_DIR, CONFIG_DIR
from .researcher_control import (
    FIXED_SCENE_NAME,
    TRAFFIC_NAMES,
    TRIGGER_TYPES,
    condition_spec_for_modalities,
    format_live_monitor,
    map_researcher_scenario,
    resolve_saved_condition,
)
from .researcher_external_llm import (
    ResearcherExternalLLMBinding,
    detail_json,
    format_monitor,
    readiness_view,
    selected_fields_from_condition,
    validate_start_configuration,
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
        self._composition_closed = False
        self._external_status = parent_set_status
        self.manager = None
        self.manager_stage = None
        self._ui_subscription = None
        self._ui_elapsed = 0.0
        self._loaded_scenario = normalize_scenario(DEFAULTS)
        self._verified_condition_id = None
        self._associated_configuration_path = None
        self._configuration_schema = SCHEMA
        self._configuration_picker = None
        self._configuration_picker_mode = None
        self._external_binding = ResearcherExternalLLMBinding(
            default_registry().descriptors()
        )
        self.external_field_models = {}

        self.vehicle_widgets = {}
        self.status_label = None
        self.monitor_label = None
        self.condition_status_label = None
        self.configuration_status_label = None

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
        self.external_enabled_model = None
        self.external_endpoint_model = None
        self.external_model_model = None
        self.external_timeout_model = None
        self.external_interval_model = None
        self.external_message_role_model = None
        self.external_delivery_role_model = None
        self.external_readiness_label = None
        self.external_monitor_label = None
        self.external_detail_label = None
        self.warning_execution_combo = None

    def shutdown(self):
        self._composition_closed = True
        if self._configuration_picker is not None:
            try:
                self._configuration_picker.hide()
            except Exception:
                pass
            try:
                self._configuration_picker.destroy()
            except Exception:
                pass
        self._configuration_picker = None
        self._configuration_picker_mode = None
        self._ui_subscription = None
        if self.manager is not None:
            try:
                self.manager.shutdown()
            except Exception:
                pass
        self.manager = None
        self.manager_stage = None
        self.vehicle_widgets.clear()
        self.external_field_models.clear()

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

    def get_existing_study_service(self):
        """Borrow the existing owner only; this read never creates or replaces it."""
        stage = omni.usd.get_context().get_stage()
        if (self.manager is None or stage is None or stage is not self.manager_stage
                or self.manager.status().closed):
            return None, None
        return self.manager, stage

    def ensure_existing_study_service(self):
        """Opt-in frontend creation through this editor, never a panel action."""
        stage = omni.usd.get_context().get_stage()
        if self._composition_closed or stage is None:
            return None, None
        if self.manager is not None:
            return self.get_existing_study_service()
        try:
            self._ensure_manager()
            return self.get_existing_study_service()
        except Exception:
            return None, None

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
                    with ui.HStack(height=32, spacing=6):
                        ui.Button("Load Configuration", clicked_fn=self._on_load_configuration)
                        ui.Button("Save", clicked_fn=self._on_save_configuration)
                        ui.Button("Save As", clicked_fn=self._on_save_configuration_as)
                    self.configuration_status_label = ui.Label(
                        "Configuration file: Not associated",
                        word_wrap=True,
                        height=38,
                    )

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

            with ui.CollapsableFrame(
                "External LLM / AI Integration", collapsed=True
            ):
                with ui.VStack(spacing=5, height=0):
                    self.external_enabled_model = ui.SimpleBoolModel(False)
                    self._bool_row(
                        "Enable External LLM", self.external_enabled_model
                    )
                    self.external_endpoint_model = ui.SimpleStringModel("")
                    self._string_row("Endpoint", self.external_endpoint_model)
                    self.external_model_model = ui.SimpleStringModel("")
                    self._string_row(
                        "Model / deployment", self.external_model_model
                    )
                    self.external_timeout_model = ui.SimpleFloatModel(5.0)
                    self._float_row(
                        "Timeout", self.external_timeout_model, "s"
                    )
                    self.external_interval_model = ui.SimpleFloatModel(1.0)
                    self._float_row(
                        "Minimum request interval",
                        self.external_interval_model,
                        "s",
                    )
                    with ui.HStack(height=32, spacing=6):
                        ui.Button(
                            "Test Connection",
                            clicked_fn=self._on_test_external_connection,
                        )
                    self.external_readiness_label = ui.Label(
                        "Not Configured - no endpoint has been contacted.",
                        word_wrap=True,
                        height=44,
                    )

                    ui.Separator()
                    ui.Label("Data sent to LLM", height=24)
                    for group in self._external_binding.groups():
                        with ui.CollapsableFrame(group["label"], collapsed=True):
                            with ui.VStack(spacing=3, height=0):
                                for field in group["fields"]:
                                    model = ui.SimpleBoolModel(False)
                                    self.external_field_models[field["key"]] = model
                                    self._bool_row(field["label"], model)

                    ui.Separator()
                    ui.Label("LLM Role / Warning Authorization", height=24)
                    self.external_message_role_model = ui.SimpleBoolModel(False)
                    self._bool_row(
                        "Allow LLM to personalize warning message",
                        self.external_message_role_model,
                    )
                    self.external_delivery_role_model = ui.SimpleBoolModel(False)
                    self._bool_row(
                        "Allow LLM to select warning modality",
                        self.external_delivery_role_model,
                    )
                    ui.Label(
                        "What the LLM can read is separate from what it may influence.",
                        word_wrap=True,
                        height=36,
                    )

                    ui.Separator()
                    self.external_monitor_label = ui.Label(
                        format_monitor(None), word_wrap=True, height=66
                    )
                    with ui.HStack(height=32, spacing=6):
                        ui.Button(
                            "View Last Request",
                            clicked_fn=self._on_view_last_external_request,
                        )
                        ui.Button(
                            "View Last Response / Result",
                            clicked_fn=self._on_view_last_external_result,
                        )
                    self.external_detail_label = ui.Label(
                        "No retained detail.", word_wrap=True, height=120
                    )

            with ui.HStack(height=26):
                ui.Label("Warning execution", width=165)
                self.warning_execution_combo = ui.ComboBox(0, "PREPARED", "LIVE_EXTERNAL")
            with ui.HStack(height=44, spacing=6):
                ui.Button("PREPARE WARNING", clicked_fn=self._on_prepare_warning)
                ui.Button("START TRIAL", clicked_fn=self._on_start)
                ui.Button("UPDATE TRAFFIC WARNING", clicked_fn=self._on_update_warning)
                ui.Button("RESET TRIAL", clicked_fn=self._on_reset_trial)
                ui.Button("ABORT / STOP", clicked_fn=self._on_abort)

            self.preparation_label = ui.Label("Warning: NOT_PREPARED", word_wrap=True, height=24)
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

    def _refresh_configuration_status(self):
        if self.configuration_status_label is None:
            return
        if self._associated_configuration_path is None:
            self.configuration_status_label.text = "Configuration file: Not associated"
        else:
            self.configuration_status_label.text = (
                f"Configuration file: {self._associated_configuration_path}"
            )

    def _ensure_configuration_picker(self):
        if self._configuration_picker is not None:
            return self._configuration_picker
        try:
            from omni.kit.window.filepicker import FilePickerDialog
        except (ImportError, AttributeError) as exc:
            raise RuntimeError(
                "Native configuration file picker is unavailable in this Kit build"
            ) from exc
        try:
            picker = FilePickerDialog(
                "Experiment Configuration",
                apply_button_label="Select",
                click_apply_handler=self._on_configuration_picker_apply,
                click_cancel_handler=self._on_configuration_picker_cancel,
                file_extension_options=[(".json", "JSON files")],
            )
        except (TypeError, AttributeError):
            try:
                picker = FilePickerDialog(
                    "Experiment Configuration",
                    click_apply_handler=self._on_configuration_picker_apply,
                    click_cancel_handler=self._on_configuration_picker_cancel,
                )
            except (TypeError, AttributeError) as exc:
                raise RuntimeError(
                    "Native configuration file picker is unavailable in this Kit build"
                ) from exc
        self._configuration_picker = picker
        for method_name, value in (
            ("set_current_directory", str(CONFIG_DIR)),
            ("set_file_extension", ".json"),
        ):
            method = getattr(picker, method_name, None)
            if callable(method):
                try:
                    method(value)
                except Exception:
                    pass
        return picker

    def _show_configuration_picker(self, mode):
        try:
            picker = self._ensure_configuration_picker()
            self._configuration_picker_mode = str(mode)
            start_dir = (
                self._associated_configuration_path.parent
                if self._associated_configuration_path is not None
                else Path(CONFIG_DIR)
            )
            filename = (
                self._associated_configuration_path.name
                if mode == "save_as" and self._associated_configuration_path is not None
                else ""
            )
            set_name = getattr(picker, "set_filename", None)
            if not callable(set_name):
                set_name = getattr(picker, "set_file_name", None)
            if callable(set_name):
                try:
                    set_name(filename)
                except Exception:
                    pass
            try:
                picker.show(str(start_dir))
            except TypeError:
                set_dir = getattr(picker, "set_current_directory", None)
                if callable(set_dir):
                    set_dir(str(start_dir))
                picker.show()
        except Exception as exc:
            self._configuration_picker_mode = None
            self._set_status(str(exc))

    def _on_configuration_picker_cancel(self, *args):
        if self._configuration_picker is not None:
            try:
                self._configuration_picker.hide()
            except Exception:
                pass
        self._configuration_picker_mode = None

    def _on_configuration_picker_apply(self, filename, dirname):
        picker = self._configuration_picker
        if picker is not None:
            try:
                picker.hide()
            except Exception:
                pass
        mode = self._configuration_picker_mode
        self._configuration_picker_mode = None
        try:
            name = str(filename or "").strip()
            folder = str(dirname or "").strip()
            if not name or not folder:
                raise ValueError("Choose a configuration file name and folder.")
            if "/" in name or "\\" in name or Path(name).name != name:
                raise ValueError("Choose a file name without folder separators.")
            path = local_json_path(
                Path(folder) / name,
                append_missing=(mode == "save_as"),
            )
            if mode == "load":
                self._load_configuration_draft(path)
            elif mode == "save_as":
                self._save_configuration_as_path(path)
            else:
                raise ValueError("The configuration picker action is no longer active.")
        except Exception as exc:
            action = "Load Configuration" if mode == "load" else "Save As"
            self._set_status(f"{action} failed: {exc}")

    def _on_load_configuration(self):
        self._show_configuration_picker("load")

    def _on_save_configuration_as(self):
        self._show_configuration_picker("save_as")

    def _on_save_configuration(self):
        if self._associated_configuration_path is None:
            self._show_configuration_picker("save_as")
            return
        try:
            payload = self._current_configuration_payload()
            saved_path = save_configuration(
                self._associated_configuration_path,
                payload,
                condition_dir=CONDITION_DIR,
            )
            self._configuration_schema = payload["schema"]
            self._set_status(f"Configuration saved: {saved_path}")
            self._refresh_configuration_status()
        except Exception as exc:
            self._set_status(f"Save failed: {exc}")

    def _current_configuration_payload(self):
        scenario = self._read_scenario_draft()
        condition = self._resolve_condition_draft()
        settings = self._external_settings_draft()
        authorization = self._external_authorization()
        external_intent = (
            settings["enabled"] or settings["endpoint"] or settings["model"]
            or settings["timeout_s"] != 5.0
            or settings["minimum_interval_s"] != 1.0
            or bool(self._selected_external_fields())
            or any(authorization.values())
        )
        return build_configuration(
            scenario,
            condition,
            condition_dir=CONDITION_DIR,
            external_llm=(
                settings if getattr(self, "_configuration_schema", SCHEMA) == SCHEMA_V2
                or external_intent else None
            ),
        )

    def _save_configuration_as_path(self, path):
        payload = self._current_configuration_payload()
        saved_path = save_configuration_as(path, payload, condition_dir=CONDITION_DIR)
        self._associated_configuration_path = saved_path
        self._configuration_schema = payload["schema"]
        self._set_status(f"New configuration saved and associated: {saved_path}")
        self._refresh_configuration_status()

    def _capture_configuration_state(self):
        state = {
            "controls": {
                "random_seed": self._loaded_scenario.get("random_seed"),
                "ego": {
                    "start_z_m": self.ego_start_z_model.get_value_as_float(),
                    "target_lane": LANES[_combo_index(self.ego_lane_combo)],
                    "target_speed_mps": self.ego_speed_model.get_value_as_float(),
                    "automated_on_run": self.ego_auto_model.get_value_as_bool(),
                    "lane_hold_enabled": self.ego_lane_hold_model.get_value_as_bool(),
                },
                "traffic": self._traffic_draft(),
                "hazard": {
                    "enabled": self.hazard_enabled_model.get_value_as_bool(),
                    "trigger_type": TRIGGER_TYPES[_combo_index(self.hazard_trigger_combo)],
                    "trigger_value": self.hazard_trigger_value_model.get_value_as_float(),
                    "target": TRAFFIC_NAMES[_combo_index(self.hazard_target_combo)],
                    "target_speed_mps": self.hazard_target_speed_model.get_value_as_float(),
                    "rate_mps2": self.hazard_rate_model.get_value_as_float(),
                },
                "tor": {
                    "enabled": self.tor_enabled_model.get_value_as_bool(),
                    "trigger_type": TRIGGER_TYPES[_combo_index(self.tor_trigger_combo)],
                    "trigger_value": self.tor_trigger_value_model.get_value_as_float(),
                    "release_automation": self.tor_release_model.get_value_as_bool(),
                },
                "trial_end": {
                    "enabled": self.end_enabled_model.get_value_as_bool(),
                    "delay_s": self.end_time_model.get_value_as_float(),
                },
            },
            "selection": dict(
                zip(("visual", "audio", "tactile"), self._modality_values())
            ),
            "loaded_scenario": copy.deepcopy(self._loaded_scenario),
            "verified_condition_id": self._verified_condition_id,
            "associated_path": self._associated_configuration_path,
            "configuration_schema": self._configuration_schema,
        }
        if getattr(self, "external_enabled_model", None) is not None:
            state["external_llm"] = self._external_settings_draft()
            state["external_fields"] = self._selected_external_fields()
            state["external_authorization"] = self._external_authorization()
        return state

    @staticmethod
    def _set_combo_value(combo, values, value):
        combo.model.get_item_value_model().set_value(values.index(value))

    def _apply_configuration_models(
        self, controls, selection, external_llm=None, condition=None
    ):
        ego = controls["ego"]
        self.ego_start_z_model.set_value(ego["start_z_m"])
        self._set_combo_value(self.ego_lane_combo, LANES, ego["target_lane"])
        self.ego_speed_model.set_value(ego["target_speed_mps"])
        self.ego_auto_model.set_value(ego["automated_on_run"])
        self.ego_lane_hold_model.set_value(ego["lane_hold_enabled"])
        for name in TRAFFIC_NAMES:
            record = controls["traffic"][name]
            widgets = self.vehicle_widgets[name]
            widgets["enabled_model"].set_value(record["enabled"])
            self._set_combo_value(widgets["lane_combo"], LANES, record["lane"])
            self._set_combo_value(widgets["relation_combo"], RELATIONS, record["relation"])
            self._set_combo_value(
                widgets["placement_combo"], PLACEMENT_MODES, record["placement_mode"]
            )
            widgets["placement_model"].set_value(record["placement_value"])
            widgets["speed_model"].set_value(record["speed_mps"])
        hazard = controls["hazard"]
        self.hazard_enabled_model.set_value(hazard["enabled"])
        self._set_combo_value(
            self.hazard_trigger_combo, TRIGGER_TYPES, hazard["trigger_type"]
        )
        self.hazard_trigger_value_model.set_value(hazard["trigger_value"])
        self._set_combo_value(
            self.hazard_target_combo, list(TRAFFIC_NAMES), hazard["target"]
        )
        self.hazard_target_speed_model.set_value(hazard["target_speed_mps"])
        self.hazard_rate_model.set_value(hazard["rate_mps2"])
        tor = controls["tor"]
        self.tor_enabled_model.set_value(tor["enabled"])
        self._set_combo_value(self.tor_trigger_combo, TRIGGER_TYPES, tor["trigger_type"])
        self.tor_trigger_value_model.set_value(tor["trigger_value"])
        self.tor_release_model.set_value(tor["release_automation"])
        self.end_enabled_model.set_value(controls["trial_end"]["enabled"])
        self.end_time_model.set_value(controls["trial_end"]["delay_s"])
        self.condition_visual_model.set_value(selection["visual"])
        self.condition_audio_model.set_value(selection["audio"])
        self.condition_tactile_model.set_value(selection["tactile"])
        if (
            external_llm is not None
            and getattr(self, "external_enabled_model", None) is not None
        ):
            self._apply_external_models(external_llm, condition or {})

    def _load_configuration_draft(self, path):
        payload = load_configuration(path, condition_dir=CONDITION_DIR)
        scenario = materialize_scenario(payload, condition_dir=CONDITION_DIR)
        condition = materialize_condition(payload, condition_dir=CONDITION_DIR)
        external_llm = configuration_external_settings(
            payload, condition_dir=CONDITION_DIR
        )
        before = self._capture_configuration_state()
        try:
            self._apply_configuration_models(
                payload["scenario"], payload["condition"]["selection"],
                external_llm, condition,
            )
            self._loaded_scenario = scenario
            self._verified_condition_id = payload["condition"]["condition_id"]
            self._associated_configuration_path = local_json_path(path)
            self._configuration_schema = payload["schema"]
        except Exception:
            try:
                self._apply_configuration_models(
                    before["controls"], before["selection"],
                    before.get("external_llm"),
                    self._condition_from_captured_state(before),
                )
            finally:
                self._loaded_scenario = before["loaded_scenario"]
                self._verified_condition_id = before["verified_condition_id"]
                self._associated_configuration_path = before["associated_path"]
                self._configuration_schema = before["configuration_schema"]
            raise
        self._refresh_condition_status()
        self._refresh_placement_labels()
        self._refresh_configuration_status()
        self._set_status(
            f"Configuration loaded as draft: {self._associated_configuration_path}. "
            "Press START TRIAL to apply it."
        )

    def _external_settings_draft(self):
        return {
            "enabled": self.external_enabled_model.get_value_as_bool(),
            "endpoint": self.external_endpoint_model.get_value_as_string().strip(),
            "model": self.external_model_model.get_value_as_string().strip(),
            "timeout_s": self.external_timeout_model.get_value_as_float(),
            "minimum_interval_s": self.external_interval_model.get_value_as_float(),
        }

    def _selected_external_fields(self):
        return tuple(sorted(
            key for key, model in self.external_field_models.items()
            if model.get_value_as_bool()
        ))

    def _external_authorization(self):
        return {
            "personalize_message": self.external_message_role_model.get_value_as_bool(),
            "personalize_delivery": self.external_delivery_role_model.get_value_as_bool(),
        }

    def _apply_external_models(self, settings, condition):
        self.external_enabled_model.set_value(bool(settings.get("enabled", False)))
        self.external_endpoint_model.set_value(str(settings.get("endpoint", "")))
        self.external_model_model.set_value(str(settings.get("model", "")))
        self.external_timeout_model.set_value(float(settings.get("timeout_s", 5.0)))
        self.external_interval_model.set_value(
            float(settings.get("minimum_interval_s", 1.0))
        )
        selected = set(selected_fields_from_condition(condition))
        for key, model in self.external_field_models.items():
            model.set_value(key in selected)
        decision = condition.get("decision") or {}
        self.external_message_role_model.set_value(
            bool(decision.get("personalize_message", False))
        )
        self.external_delivery_role_model.set_value(
            bool(decision.get("personalize_delivery", False))
        )

    def _condition_from_captured_state(self, state):
        base = resolve_saved_condition(
            state["selection"]["visual"],
            state["selection"]["audio"],
            state["selection"]["tactile"],
            condition_dir=CONDITION_DIR,
        )
        if "external_fields" not in state:
            return base
        authorization = state["external_authorization"]
        return self._external_binding.apply_condition(
            base,
            selected_fields=state["external_fields"],
            personalize_message=authorization["personalize_message"],
            personalize_delivery=authorization["personalize_delivery"],
        )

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
        base_condition = resolve_saved_condition(
            *self._modality_values(), condition_dir=CONDITION_DIR
        )
        authorization = self._external_authorization()
        condition = self._external_binding.apply_condition(
            base_condition,
            selected_fields=self._selected_external_fields(),
            personalize_message=authorization["personalize_message"],
            personalize_delivery=authorization["personalize_delivery"],
        )
        self._verified_condition_id = condition["condition_id"]
        return condition

    def _apply_external_operational_configuration(self, manager, settings):
        if not settings["enabled"]:
            manager.disable_external_llm()
            return {"status": "not_configured"}
        manager.configure_external_llm(
            self._external_binding.provider_config(settings)
        )
        readiness = manager.external_llm_readiness()
        if readiness.get("status") != "ready":
            reason = readiness.get("reason", "readiness_failed")
            raise RuntimeError(
                f"External LLM readiness preflight failed: {reason}. "
                "No endpoint was contacted."
            )
        return readiness

    def _on_test_external_connection(self):
        try:
            manager = self._ensure_manager()
            settings = self._external_settings_draft()
            if settings["enabled"]:
                readiness = self._apply_external_operational_configuration(
                    manager, settings
                )
            else:
                manager.disable_external_llm()
                readiness = {"status": "not_configured"}
            view = readiness_view(settings["enabled"], readiness)
            self.external_readiness_label.text = (
                f"{view['label']} - {view['detail']}"
            )
            self._set_status(view["detail"])
            self._refresh_external_monitor()
        except Exception as exc:
            view = readiness_view(True, {"status": "failed"})
            self.external_readiness_label.text = (
                f"{view['label']} - {view['detail']}"
            )
            self._set_status(f"Test Connection failed: {type(exc).__name__}: {exc}")

    def _external_monitor_snapshot(self):
        if self.manager is None:
            return None
        return self.manager.external_llm_monitor()

    def _on_view_last_external_request(self):
        snapshot = self._external_monitor_snapshot() or {}
        self.external_detail_label.text = detail_json(
            snapshot.get("last_request")
        )

    def _on_view_last_external_result(self):
        snapshot = self._external_monitor_snapshot() or {}
        self.external_detail_label.text = detail_json(
            snapshot.get("last_result")
        )

    def _refresh_external_monitor(self):
        if self.external_monitor_label is None:
            return
        try:
            self.external_monitor_label.text = format_monitor(
                self._external_monitor_snapshot()
            )
        except Exception as exc:
            self.external_monitor_label.text = (
                f"External LLM monitor unavailable: {type(exc).__name__}"
            )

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
            settings = validate_start_configuration(
                self._external_settings_draft(),
                selected_fields=self._selected_external_fields(),
                **self._external_authorization(),
            )
            condition = self._resolve_condition_draft()
            context = self._experiment_context(condition["condition_id"])
            self._validate_identity(context)
            scenario = self._read_scenario_draft()
            execution_mode = ("PREPARED", "LIVE_EXTERNAL")[_combo_index(self.warning_execution_combo)]
            from .external_llm_contracts import canonical_digest
            if manager.warning_execution_mode != execution_mode:
                raise RuntimeError("Warning execution mode changed; apply it before START.")
            sources = manager.warning_preparation_sources()
            if (sources["scenario"] is None or
                    canonical_digest(sources["scenario"]) != canonical_digest(scenario) or
                    canonical_digest(sources["condition"]) != canonical_digest(condition)):
                raise RuntimeError("Draft Scenario or Condition changed; apply it before START.")
            if execution_mode == "PREPARED":
                artifact = manager.prepared_warning()
                if artifact is None:
                    raise RuntimeError("Warning is not prepared and current.")
                inputs = artifact.input_copy()
                if (canonical_digest(inputs["scenario"]) != canonical_digest(scenario) or
                        canonical_digest(inputs["condition"]) != canonical_digest(condition)):
                    raise RuntimeError("Draft Scenario or Condition changed; prepare the warning again.")
                if manager.preparation_status()["status"] != "PREPARED":
                    raise RuntimeError("Warning is not prepared and current.")
            from .external_llm_connector import parse_provider_config
            policy_digest = (parse_provider_config(
                self._external_binding.provider_config(settings)
            ).config_digest if settings["enabled"] else None)
            if sources["provider_policy_digest"] != policy_digest:
                raise RuntimeError("External provider settings changed; prepare the warning again.")
            manager.run(experiment_context=context)
            message = (
                f"Trial {context['trial_number']} started for {context['participant_id']} "
                f"with saved Condition {condition['condition_id']}. Logging is automatic."
            )
            self._set_status(message)
            self._refresh_condition_status()
            self._refresh_monitor()
        except Exception as exc:
            self._set_status(f"START TRIAL failed: {exc}")

    def _on_prepare_warning(self):
        try:
            manager = self._ensure_manager()
            settings = validate_start_configuration(
                self._external_settings_draft(),
                selected_fields=self._selected_external_fields(),
                **self._external_authorization(),
            )
            condition = self._resolve_condition_draft()
            context = self._experiment_context(condition["condition_id"])
            self._validate_identity(context)
            scenario = self._read_scenario_draft()
            execution_mode = ("PREPARED", "LIVE_EXTERNAL")[_combo_index(self.warning_execution_combo)]
            from .external_llm_contracts import canonical_digest
            from .external_llm_connector import parse_provider_config
            policy_digest = (parse_provider_config(
                self._external_binding.provider_config(settings)
            ).config_digest if settings["enabled"] else None)
            sources = manager.warning_preparation_sources()
            reuse_loaded = (sources["scenario"] is not None and
                            canonical_digest(sources["scenario"]) == canonical_digest(scenario) and
                            canonical_digest(sources["condition"]) == canonical_digest(condition) and
                            sources["provider_policy_digest"] == policy_digest and
                            manager.warning_execution_mode == execution_mode)
            if not reuse_loaded:
                self._apply_external_operational_configuration(manager, settings)
                ok, errors, warnings, _ = manager.prepare_trial(
                    scenario, condition, runtime_mode=RuntimeMode.PARTICIPANT,
                    warning_execution_mode=execution_mode,
                )
                if not ok:
                    self._set_status(self._format_validation(errors, warnings))
                    return
            self._loaded_scenario = scenario
            if execution_mode == "LIVE_EXTERNAL":
                self._set_status("LIVE_EXTERNAL selected. START will use asynchronous TOR generation.")
                return
            status = manager.prepare_warning(experiment_context=context)
            self.preparation_label.text = "Warning: " + status["status"]
            self._set_status("Warning preparation: " + status["status"])
        except Exception as exc:
            self._set_status(f"PREPARE WARNING failed: {exc}")

    def _on_update_warning(self):
        try:
            result = self._ensure_manager().request_warning_traffic_update()
            self._set_status("Warning traffic update: " + result["status"])
        except Exception as exc:
            self._set_status(f"UPDATE TRAFFIC WARNING failed: {exc}")

    def _on_reset_trial(self):
        try:
            manager = self._ensure_manager()
            if not manager.is_applied or manager.active_scenario is None:
                settings = validate_start_configuration(
                    self._external_settings_draft(),
                    selected_fields=self._selected_external_fields(),
                    **self._external_authorization(),
                )
                condition = self._resolve_condition_draft()
                scenario = self._read_scenario_draft()
                self._apply_external_operational_configuration(manager, settings)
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
        self._refresh_external_monitor()
        if self.preparation_label is not None and self.manager is not None:
            try:
                prepared = self.manager.preparation_status()
                reason = prepared.get("reason")
                self.preparation_label.text = "Warning: " + prepared["status"] + (
                    " (" + str(reason) + ")" if reason else ""
                )
            except Exception:
                self.preparation_label.text = "Warning: status unavailable"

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
        self._refresh_external_monitor()
