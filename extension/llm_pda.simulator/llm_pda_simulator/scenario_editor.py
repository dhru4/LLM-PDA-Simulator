import json
from pathlib import Path

import omni.kit.app
import omni.ui as ui
import omni.usd

from .paths import EXPERIMENT_DIR, SCENARIO_DIR, CONDITION_DIR
from .scenario_model import (
    DEFAULTS,
    LANES,
    RELATIONS,
    PLACEMENT_MODES,
    TRAFFIC_PATHS,
    get_event,
    normalize_scenario,
    safe_filename,
)
from .study_service import StudyService
from .study_workflow import StudyWorkflow, SOURCE_TYPES, inspect_recording, deployment_report, package_version
from .runtime_mode import RuntimeMode
from .condition_model import (
    DEFAULT_CONDITION,
    normalize_condition,
    safe_condition_id,
    parse_factor_tags,
    format_factor_tags,
    validate_condition as validate_condition_model,
)


TRIGGER_LABELS = ["Time (s)", "Front TTC <= (s)"]
TRIGGER_VALUES = ["time", "front_ttc_below"]
TRAFFIC_NAMES = list(TRAFFIC_PATHS.keys())


def _combo_index(combo):
    return combo.model.get_item_value_model().get_value_as_int()


def _set_combo_index(combo, index):
    combo.model.get_item_value_model().set_value(int(index))


class ScenarioEditor:
    """M8 experimenter-first UI with separate Scenario and Condition layers."""

    def __init__(self, parent_set_status=None):
        self._external_status = parent_set_status
        self.manager = None
        self.manager_stage = None
        self.workflow = None
        self.application_role = "researcher"
        self.researcher_frame = None
        self.readonly_frame = None
        self._ui_subscription = None
        self._ui_elapsed = 0.0
        self._loaded_scenario = normalize_scenario(DEFAULTS)
        self._loaded_condition = normalize_condition(DEFAULT_CONDITION)

        self.vehicle_widgets = {}
        self.status_label = None
        self.monitor_label = None

        self.participant_model = None
        self.session_model = None
        self.condition_model = None
        self.trial_number_model = None

        self.scenario_name_model = None
        self.ego_speed_model = None
        self.ego_start_z_model = None
        self.ego_lane_combo = None
        self.ego_auto_model = None
        self.ego_lane_hold_model = None
        self.seed_model = None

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

        self.condition_label_model = None
        self.condition_description_model = None
        self.condition_factors_model = None
        self.condition_provider_model = None
        self.condition_personalize_delivery_model = None
        self.condition_personalize_message_model = None
        self.condition_warning_enabled_model = None
        self.condition_message_enabled_model = None
        self.condition_message_model = None
        self.condition_visual_model = None
        self.condition_visual_duration_model = None
        self.condition_audio_model = None
        self.condition_audio_frequency_model = None
        self.condition_audio_duration_model = None
        self.condition_audio_intensity_model = None
        self.condition_tactile_model = None
        self.condition_tactile_intensity_model = None
        self.condition_tactile_duration_model = None
        self.condition_tactile_pattern_model = None

    def shutdown(self):
        self._ui_subscription = None
        if self.manager is not None:
            try:
                self.manager.shutdown()
            except Exception:
                pass
        self.manager = None
        self.manager_stage = None
        self.workflow = None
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
        self.workflow = StudyWorkflow(self.manager, role=self.application_role,
            draft_location=EXPERIMENT_DIR, output_location=EXPERIMENT_DIR)
        return self.manager

    def set_application_role(self, role):
        if role not in ("researcher", "participant", "observer"):
            raise ValueError("Unknown application view.")
        self.application_role = role
        if self.workflow is not None:
            self.workflow.role = role
        if self.researcher_frame is not None:
            self.researcher_frame.visible = role == "researcher"
        if self.readonly_frame is not None:
            self.readonly_frame.visible = role != "researcher"
        # Existing HMI window remains the sole participant-facing warning owner.
        if self.readonly_label is not None:
            self.readonly_label.text = "" if role == "participant" else "Observer"

    def _require_researcher(self):
        if self.application_role != "researcher":
            raise PermissionError("Read-only application view.")

    def _require_legacy_authoring(self):
        self._require_researcher()
        if self.workflow is not None and self.workflow.frozen:
            raise RuntimeError("Study plan is frozen. Abort before editing or using legacy trial controls.")

    def build_ui(self):
        self.readonly_label = None
        self.readonly_frame = ui.VStack(visible=False, height=0)
        with self.readonly_frame:
            self.readonly_label = ui.Label("", height=20)
        self.researcher_frame = ui.VStack(height=0)
        with self.researcher_frame:
            with ui.HStack(height=24):
                for role in ("participant", "observer"):
                    ui.Button(role.title() + " view", clicked_fn=lambda r=role: self.set_application_role(r))
            self._build_study_ui()
            with ui.CollapsableFrame("Legacy Scenario / Condition editor", collapsed=True):
                self._build_legacy_ui()

    def _build_study_ui(self):
        self.study_source_models = {}
        with ui.CollapsableFrame("Study Studio", collapsed=False):
            with ui.VStack(spacing=4, height=0):
                ui.Label("Explicit local sources; resolve freezes the plan. RESET preserves it; ABORT permits authoring.")
                for name in SOURCE_TYPES:
                    with ui.HStack(height=24):
                        ui.Label(name.replace("_", " ").title(), width=125)
                        model = ui.SimpleStringModel("")
                        self.study_source_models[name] = model
                        ui.StringField(model)
                self.bundle_model = ui.SimpleStringModel(str(EXPERIMENT_DIR / "study_bundle.json"))
                with ui.HStack(height=24):
                    ui.Label("Bundle path", width=125)
                    ui.StringField(self.bundle_model)
                    ui.Button("SELECT SOURCES", clicked_fn=lambda: self._study_action("select"))
                with ui.HStack(height=25):
                    ui.Button("LOAD BUNDLE", clicked_fn=lambda: self._study_action("load"))
                    ui.Button("SAVE NEW BUNDLE", clicked_fn=lambda: self._study_action("save"))
                    ui.Button("VALIDATE", clicked_fn=lambda: self._study_action("validate"))
                    ui.Button("PREFLIGHT", clicked_fn=lambda: self._study_action("preflight"))
                self.study_mode_combo = ui.ComboBox(0, "AUTHORING", "PARTICIPANT", "VALIDATION", "REPLAY")
                with ui.HStack(height=24):
                    ui.Label("Seed / Plan ID", width=125)
                    self.study_seed_model = ui.SimpleIntModel(1)
                    ui.IntField(self.study_seed_model, width=80)
                    self.study_plan_model = ui.SimpleStringModel("")
                    ui.StringField(self.study_plan_model)
                with ui.HStack(height=25):
                    for title, action in (("RESOLVE", "resolve"), ("ARM", "arm"), ("RUN", "run"),
                                          ("RESET", "reset"), ("ABORT", "abort")):
                        ui.Button(title, clicked_fn=lambda a=action: self._study_action(a))
                self.study_status_label = ui.Label("Select explicit sources or load an existing bundle.", word_wrap=True, height=0)
                with ui.CollapsableFrame("Local evidence / deployment checks", collapsed=True):
                    with ui.VStack(spacing=4, height=0):
                        self.recording_model = ui.SimpleStringModel("")
                        ui.StringField(self.recording_model)
                        ui.Button("INSPECT RECORDING", clicked_fn=lambda: self._study_action("inspect"))
                        self.saved_scene_model = ui.SimpleStringModel("")
                        ui.StringField(self.saved_scene_model)
                        self.saved_manifest_model = ui.SimpleStringModel("")
                        ui.StringField(self.saved_manifest_model)
                        ui.Button("CHECK LOCAL DEPLOYMENT", clicked_fn=lambda: self._study_action("deployment"))
                        ui.Label("Static local checks only; no playback, lab or hardware acceptance.", word_wrap=True)

    def _study_action(self, action):
        try:
            self._require_researcher()
            service = self._ensure_manager()
            workflow = self.workflow
            if action == "select":
                workflow.select_sources({name: model.get_value_as_string() for name, model in self.study_source_models.items()})
                result = "Sources selected; raw data preserved."
            elif action == "load":
                workflow.load_bundle(self.bundle_model.get_value_as_string())
                result = "Bundle loaded and source digests verified."
            elif action == "save":
                workflow.save_bundle(self.bundle_model.get_value_as_string())
                result = "New bundle saved."
            elif action == "validate":
                result = workflow.validate()
            elif action == "preflight":
                result = workflow.preflight()
            elif action == "resolve":
                plan = workflow.resolve(mode=("AUTHORING", "PARTICIPANT", "VALIDATION", "REPLAY")[_combo_index(self.study_mode_combo)],
                    seed=self.study_seed_model.get_value_as_int(), plan_id=self.study_plan_model.get_value_as_string())
                result = {"plan_digest": plan.content_digest, "runtime_mode": plan.runtime_mode.value}
            elif action == "arm":
                result = workflow.arm().content_digest
            elif action == "run":
                context = self._experiment_context()
                if not context["participant_id"] or not context["session_id"] or context["trial_number"] < 1:
                    raise ValueError("Enter the existing Session participant/session IDs and valid trial number.")
                context["condition_id"] = workflow.plan.to_dict()["condition"]["condition_id"]
                result = workflow.start(context).to_dict()
            elif action == "reset":
                result = workflow.reset()
            elif action == "abort":
                receipt = workflow.abort()
                result = receipt.to_dict() if hasattr(receipt, "to_dict") else service.status().to_dict()
            elif action == "inspect":
                result = inspect_recording(self.recording_model.get_value_as_string())
            elif action == "deployment":
                root = Path(__file__).resolve().parents[1]
                version = package_version(root / "config/extension.toml")
                result = deployment_report(root, self.saved_scene_model.get_value_as_string(),
                    self.saved_manifest_model.get_value_as_string(), EXPERIMENT_DIR, EXPERIMENT_DIR, version)
            else:
                raise ValueError("Unknown Study command.")
            self.study_status_label.text = result if isinstance(result, str) else json.dumps(result, indent=2, default=str)
        except Exception as exc:
            self.study_status_label.text = f"{action.upper()} failed: {exc}"

    def _build_legacy_ui(self):
        defaults = self._loaded_scenario
        ego_defaults = defaults["ego"]

        with ui.VStack(spacing=8, height=0):
            ui.Label("LLM-PDA DRIVING SIMULATOR", height=28)
            ui.Label("Experiment Runner - Milestone 8", height=20)

            ui.Separator()

            with ui.CollapsableFrame("Experiment Session", collapsed=False):
                with ui.VStack(spacing=5, height=0):
                    self.participant_model = ui.SimpleStringModel("P001")
                    with ui.HStack(height=27):
                        ui.Label("Participant ID", width=135)
                        ui.StringField(self.participant_model)

                    self.session_model = ui.SimpleStringModel("S01")
                    with ui.HStack(height=27):
                        ui.Label("Session ID", width=135)
                        ui.StringField(self.session_model)

                    self.condition_model = ui.SimpleStringModel(
                        self._loaded_condition["condition_id"]
                    )
                    with ui.HStack(height=27, spacing=6):
                        ui.Label("Condition", width=135)
                        ui.StringField(self.condition_model)
                        ui.Button("LOAD", width=70, clicked_fn=self._on_load_condition)

                    self.trial_number_model = ui.SimpleIntModel(1)
                    with ui.HStack(height=27):
                        ui.Label("Trial number", width=135)
                        ui.IntField(self.trial_number_model)

            self.scenario_name_model = ui.SimpleStringModel(defaults["scenario_name"])
            with ui.HStack(height=34, spacing=6):
                ui.Label("Scenario", width=85)
                ui.StringField(self.scenario_name_model)
                ui.Button("LOAD", width=90, clicked_fn=self._on_load)

            with ui.HStack(height=44, spacing=6):
                ui.Button("START TRIAL", clicked_fn=self._on_start)
                ui.Button("RESET TRIAL", clicked_fn=self._on_reset_trial)
                ui.Button("NEXT TRIAL", clicked_fn=self._on_next_trial)
                ui.Button("ABORT", width=90, clicked_fn=self._on_abort)

            with ui.CollapsableFrame("Trial Monitor", collapsed=False):
                with ui.VStack(spacing=4, height=0):
                    self.monitor_label = ui.Label(
                        "Open the simulator scene, load a scenario, then press START TRIAL.",
                        word_wrap=True,
                        height=125,
                    )

            # All design/configuration controls remain available but are out of
            # the normal data-collection workflow.
            with ui.CollapsableFrame("Scenario Configuration", collapsed=True):
                with ui.VStack(spacing=7, height=0):
                    with ui.CollapsableFrame("Ego / Automation", collapsed=False):
                        with ui.VStack(spacing=5, height=0):
                            self.ego_start_z_model = ui.SimpleFloatModel(float(ego_defaults["start_z_m"]))
                            with ui.HStack(height=26):
                                ui.Label("Ego start Z", width=155)
                                ui.FloatField(self.ego_start_z_model)
                                ui.Label("m", width=42)

                            with ui.HStack(height=26):
                                ui.Label("Ego lane", width=155)
                                self.ego_lane_combo = ui.ComboBox(
                                    LANES.index(ego_defaults["target_lane"]), *LANES
                                )

                            self.ego_speed_model = ui.SimpleFloatModel(float(ego_defaults["target_speed_mps"]))
                            with ui.HStack(height=26):
                                ui.Label("Automated speed", width=155)
                                ui.FloatField(self.ego_speed_model)
                                ui.Label("m/s", width=42)

                            self.ego_auto_model = ui.SimpleBoolModel(bool(ego_defaults["automated_on_run"]))
                            with ui.HStack(height=26):
                                ui.Label("Start automated", width=155)
                                ui.CheckBox(self.ego_auto_model)

                            self.ego_lane_hold_model = ui.SimpleBoolModel(bool(ego_defaults["lane_hold_enabled"]))
                            with ui.HStack(height=26):
                                ui.Label("Lane hold", width=155)
                                ui.CheckBox(self.ego_lane_hold_model)

                    with ui.CollapsableFrame("Events", collapsed=False):
                        with ui.VStack(spacing=6, height=0):
                            ui.Label("Hazard", height=22)
                            hazard = get_event(defaults, "lead_brake", {})
                            self.hazard_enabled_model = ui.SimpleBoolModel(bool(hazard.get("enabled", True)))
                            with ui.HStack(height=26):
                                ui.Label("Enabled", width=155)
                                ui.CheckBox(self.hazard_enabled_model)

                            hazard_trigger = hazard.get("trigger", {})
                            htype = hazard_trigger.get("type", "time")
                            with ui.HStack(height=26):
                                ui.Label("Trigger", width=155)
                                self.hazard_trigger_combo = ui.ComboBox(
                                    TRIGGER_VALUES.index(htype) if htype in TRIGGER_VALUES else 0,
                                    *TRIGGER_LABELS,
                                )
                            self.hazard_trigger_value_model = ui.SimpleFloatModel(float(hazard_trigger.get("value", 8.0)))
                            with ui.HStack(height=26):
                                ui.Label("Trigger value", width=155)
                                ui.FloatField(self.hazard_trigger_value_model)

                            haction = hazard.get("action", {})
                            target = haction.get("target", "CenterFrontVehicle")
                            with ui.HStack(height=26):
                                ui.Label("Target vehicle", width=155)
                                self.hazard_target_combo = ui.ComboBox(
                                    TRAFFIC_NAMES.index(target) if target in TRAFFIC_NAMES else 0,
                                    *TRAFFIC_NAMES,
                                )
                            self.hazard_target_speed_model = ui.SimpleFloatModel(float(haction.get("target_speed_mps", 1.0)))
                            with ui.HStack(height=26):
                                ui.Label("Target speed", width=155)
                                ui.FloatField(self.hazard_target_speed_model)
                                ui.Label("m/s", width=42)
                            self.hazard_rate_model = ui.SimpleFloatModel(float(haction.get("rate_mps2", 4.0)))
                            with ui.HStack(height=26):
                                ui.Label("Change rate", width=155)
                                ui.FloatField(self.hazard_rate_model)
                                ui.Label("m/s^2", width=55)

                            ui.Separator()
                            ui.Label("Takeover Request", height=22)
                            tor = get_event(defaults, "tor", {})
                            self.tor_enabled_model = ui.SimpleBoolModel(bool(tor.get("enabled", True)))
                            with ui.HStack(height=26):
                                ui.Label("Enabled", width=155)
                                ui.CheckBox(self.tor_enabled_model)
                            ttrigger = tor.get("trigger", {})
                            ttype = ttrigger.get("type", "front_ttc_below")
                            with ui.HStack(height=26):
                                ui.Label("Trigger", width=155)
                                self.tor_trigger_combo = ui.ComboBox(
                                    TRIGGER_VALUES.index(ttype) if ttype in TRIGGER_VALUES else 1,
                                    *TRIGGER_LABELS,
                                )
                            self.tor_trigger_value_model = ui.SimpleFloatModel(float(ttrigger.get("value", 5.0)))
                            with ui.HStack(height=26):
                                ui.Label("Trigger value", width=155)
                                ui.FloatField(self.tor_trigger_value_model)
                            self.tor_release_model = ui.SimpleBoolModel(bool(tor.get("action", {}).get("release_automation", True)))
                            with ui.HStack(height=26):
                                ui.Label("Release automation", width=155)
                                ui.CheckBox(self.tor_release_model)

                            ui.Separator()
                            ui.Label("Trial End", height=22)
                            end_event = get_event(defaults, "trial_end", {})
                            self.end_enabled_model = ui.SimpleBoolModel(bool(end_event.get("enabled", True)))
                            with ui.HStack(height=26):
                                ui.Label("Auto-end", width=155)
                                ui.CheckBox(self.end_enabled_model)
                            self.end_time_model = ui.SimpleFloatModel(float(end_event.get("trigger", {}).get("value", 12.0)))
                            with ui.HStack(height=26):
                                ui.Label("End after TOR", width=155)
                                ui.FloatField(self.end_time_model)
                                ui.Label("s", width=42)

                    with ui.CollapsableFrame("Traffic", collapsed=True):
                        with ui.VStack(spacing=5, height=0):
                            for name in TRAFFIC_PATHS:
                                self._build_vehicle(name, defaults["traffic"][name])

                    with ui.CollapsableFrame("Advanced", collapsed=True):
                        with ui.VStack(spacing=5, height=0):
                            self.seed_model = ui.SimpleIntModel(int(defaults["random_seed"]))
                            with ui.HStack(height=26):
                                ui.Label("Random seed", width=155)
                                ui.IntField(self.seed_model)
                            with ui.HStack(height=32, spacing=6):
                                ui.Button("SAVE SCENARIO", clicked_fn=self._on_save)
                            ui.Label(
                                f"Scenario folder:\n{SCENARIO_DIR}\n\nExperiment data:\n{EXPERIMENT_DIR}",
                                word_wrap=True,
                                height=78,
                            )

            with ui.CollapsableFrame("Condition Configuration", collapsed=True):
                with ui.VStack(spacing=6, height=0):
                    c = self._loaded_condition
                    self.condition_label_model = ui.SimpleStringModel(str(c.get("label", "")))
                    with ui.HStack(height=27):
                        ui.Label("Condition label", width=175)
                        ui.StringField(self.condition_label_model)

                    self.condition_description_model = ui.SimpleStringModel(str(c.get("description", "")))
                    with ui.HStack(height=27):
                        ui.Label("Description", width=175)
                        ui.StringField(self.condition_description_model)

                    self.condition_factors_model = ui.SimpleStringModel(
                        format_factor_tags(c.get("factors", {}))
                    )
                    with ui.HStack(height=27):
                        ui.Label("Factor tags", width=175)
                        ui.StringField(self.condition_factors_model)
                    ui.Label(
                        "Use key=value; key2=value2. Factors are arbitrary metadata, so the same simulator can support different experiment designs.",
                        word_wrap=True,
                        height=42,
                    )

                    with ui.CollapsableFrame("Warning Decision", collapsed=False):
                        with ui.VStack(spacing=5, height=0):
                            decision = c.get("decision", {})
                            self.condition_provider_model = ui.SimpleStringModel(
                                str(decision.get("provider_id", "fixed"))
                            )
                            with ui.HStack(height=27):
                                ui.Label("Decision provider", width=175)
                                ui.StringField(self.condition_provider_model)

                            self.condition_personalize_delivery_model = ui.SimpleBoolModel(
                                bool(decision.get("personalize_delivery", False))
                            )
                            with ui.HStack(height=26):
                                ui.Label("Provider controls delivery", width=175)
                                ui.CheckBox(self.condition_personalize_delivery_model)

                            self.condition_personalize_message_model = ui.SimpleBoolModel(
                                bool(decision.get("personalize_message", False))
                            )
                            with ui.HStack(height=26):
                                ui.Label("Provider controls message", width=175)
                                ui.CheckBox(self.condition_personalize_message_model)

                            ui.Label(
                                "M8 provides the fixed policy. Future LLM/RAG/rule providers plug into this interface without changing the HMI layer.",
                                word_wrap=True,
                                height=42,
                            )

                    with ui.CollapsableFrame("Warning Output", collapsed=False):
                        with ui.VStack(spacing=5, height=0):
                            warning = c.get("warning", {})
                            self.condition_warning_enabled_model = ui.SimpleBoolModel(
                                bool(warning.get("enabled", False))
                            )
                            with ui.HStack(height=26):
                                ui.Label("Enable warning", width=175)
                                ui.CheckBox(self.condition_warning_enabled_model)

                            message = warning.get("message", {})
                            self.condition_message_enabled_model = ui.SimpleBoolModel(
                                bool(message.get("enabled", True))
                            )
                            with ui.HStack(height=26):
                                ui.Label("Message enabled", width=175)
                                ui.CheckBox(self.condition_message_enabled_model)

                            self.condition_message_model = ui.SimpleStringModel(
                                str(message.get("text", "TAKE OVER NOW"))
                            )
                            with ui.HStack(height=30):
                                ui.Label("Fixed message", width=175)
                                ui.StringField(self.condition_message_model)

                            modalities = warning.get("modalities", {})
                            visual = modalities.get("visual_text", {})
                            self.condition_visual_model = ui.SimpleBoolModel(bool(visual.get("enabled", False)))
                            with ui.HStack(height=26):
                                ui.Label("Visual text", width=175)
                                ui.CheckBox(self.condition_visual_model)
                            self.condition_visual_duration_model = ui.SimpleFloatModel(float(visual.get("duration_s", 4.0)))
                            with ui.HStack(height=26):
                                ui.Label("Visual duration", width=175)
                                ui.FloatField(self.condition_visual_duration_model)
                                ui.Label("s", width=42)

                            audio = modalities.get("auditory_tone", {})
                            self.condition_audio_model = ui.SimpleBoolModel(bool(audio.get("enabled", False)))
                            with ui.HStack(height=26):
                                ui.Label("Auditory tone", width=175)
                                ui.CheckBox(self.condition_audio_model)
                            self.condition_audio_frequency_model = ui.SimpleFloatModel(float(audio.get("frequency_hz", 1000.0)))
                            with ui.HStack(height=26):
                                ui.Label("Tone frequency", width=175)
                                ui.FloatField(self.condition_audio_frequency_model)
                                ui.Label("Hz", width=42)
                            self.condition_audio_duration_model = ui.SimpleIntModel(int(audio.get("duration_ms", 500)))
                            with ui.HStack(height=26):
                                ui.Label("Tone duration", width=175)
                                ui.IntField(self.condition_audio_duration_model)
                                ui.Label("ms", width=42)
                            self.condition_audio_intensity_model = ui.SimpleFloatModel(float(audio.get("intensity", 1.0)))
                            with ui.HStack(height=26):
                                ui.Label("Tone intensity", width=175)
                                ui.FloatField(self.condition_audio_intensity_model)
                                ui.Label("0-1", width=42)

                            tactile = modalities.get("tactile", {})
                            self.condition_tactile_model = ui.SimpleBoolModel(bool(tactile.get("enabled", False)))
                            with ui.HStack(height=26):
                                ui.Label("Tactile", width=175)
                                ui.CheckBox(self.condition_tactile_model)
                            self.condition_tactile_intensity_model = ui.SimpleFloatModel(float(tactile.get("intensity", 1.0)))
                            with ui.HStack(height=26):
                                ui.Label("Tactile intensity", width=175)
                                ui.FloatField(self.condition_tactile_intensity_model)
                                ui.Label("0-1", width=42)
                            self.condition_tactile_duration_model = ui.SimpleIntModel(int(tactile.get("duration_ms", 500)))
                            with ui.HStack(height=26):
                                ui.Label("Tactile duration", width=175)
                                ui.IntField(self.condition_tactile_duration_model)
                                ui.Label("ms", width=42)
                            self.condition_tactile_pattern_model = ui.SimpleStringModel(str(tactile.get("pattern", "single")))
                            with ui.HStack(height=26):
                                ui.Label("Tactile pattern", width=175)
                                ui.StringField(self.condition_tactile_pattern_model)

                    with ui.HStack(height=34, spacing=6):
                        ui.Button("PREVIEW CONDITION", clicked_fn=self._on_preview_condition)
                        ui.Button("CLEAR WARNING", clicked_fn=self._on_clear_hmi)
                        ui.Button("SAVE CONDITION", clicked_fn=self._on_save_condition)

                    ui.Label(
                        f"Condition folder:\n{CONDITION_DIR}",
                        word_wrap=True,
                        height=42,
                    )

            self.status_label = ui.Label(
                "Ready.",
                word_wrap=True,
                height=48,
            )

        self._ui_subscription = (
            omni.kit.app.get_app()
            .get_update_event_stream()
            .create_subscription_to_pop(
                self._on_ui_update,
                name="LLM-PDA M8 Experimenter UI Monitor",
            )
        )
        self._refresh_monitor()

    def _build_vehicle(self, name, defaults):
        with ui.CollapsableFrame(name, collapsed=True):
            with ui.VStack(spacing=4, height=0):
                enabled_model = ui.SimpleBoolModel(bool(defaults["enabled"]))
                with ui.HStack(height=24):
                    ui.Label("Enabled", width=135)
                    ui.CheckBox(enabled_model)
                with ui.HStack(height=24):
                    ui.Label("Lane", width=135)
                    lane_combo = ui.ComboBox(LANES.index(defaults["lane"]), *LANES)
                with ui.HStack(height=24):
                    ui.Label("Position relative", width=135)
                    relation_combo = ui.ComboBox(RELATIONS.index(defaults["relation"]), *RELATIONS)
                with ui.HStack(height=24):
                    ui.Label("Placement", width=135)
                    placement_combo = ui.ComboBox(
                        PLACEMENT_MODES.index(defaults["placement_mode"]), *PLACEMENT_MODES
                    )
                placement_model = ui.SimpleFloatModel(float(defaults["placement_value"]))
                with ui.HStack(height=24):
                    ui.Label("Gap / TTC / Z", width=135)
                    ui.FloatField(placement_model)
                speed_model = ui.SimpleFloatModel(float(defaults["speed_mps"]))
                with ui.HStack(height=24):
                    ui.Label("Initial speed", width=135)
                    ui.FloatField(speed_model)
                    ui.Label("m/s", width=42)

        self.vehicle_widgets[name] = {
            "enabled_model": enabled_model,
            "lane_combo": lane_combo,
            "relation_combo": relation_combo,
            "placement_combo": placement_combo,
            "placement_model": placement_model,
            "speed_model": speed_model,
        }

    def _experiment_context(self):
        return {
            "participant_id": self.participant_model.get_value_as_string().strip(),
            "session_id": self.session_model.get_value_as_string().strip(),
            "condition_id": self.condition_model.get_value_as_string().strip(),
            "trial_number": self.trial_number_model.get_value_as_int(),
        }

    def _read_ui(self):
        scenario = normalize_scenario(self._loaded_scenario)
        scenario["scenario_name"] = self.scenario_name_model.get_value_as_string()
        scenario["random_seed"] = self.seed_model.get_value_as_int()

        ego = scenario["ego"]
        ego["start_z_m"] = self.ego_start_z_model.get_value_as_float()
        ego["target_lane"] = LANES[_combo_index(self.ego_lane_combo)]
        ego["target_speed_mps"] = self.ego_speed_model.get_value_as_float()
        ego["automated_on_run"] = self.ego_auto_model.get_value_as_bool()
        ego["lane_hold_enabled"] = self.ego_lane_hold_model.get_value_as_bool()
        scenario["ego_reference_speed_mps"] = ego["target_speed_mps"]

        for name, widgets in self.vehicle_widgets.items():
            scenario["traffic"][name] = {
                "enabled": widgets["enabled_model"].get_value_as_bool(),
                "lane": LANES[_combo_index(widgets["lane_combo"])],
                "relation": RELATIONS[_combo_index(widgets["relation_combo"])],
                "placement_mode": PLACEMENT_MODES[_combo_index(widgets["placement_combo"])],
                "placement_value": widgets["placement_model"].get_value_as_float(),
                "speed_mps": widgets["speed_model"].get_value_as_float(),
            }

        preserved = [
            e for e in scenario.get("events", [])
            if str(e.get("id")) not in ("lead_brake", "tor", "trial_end")
        ]
        hazard = {
            "id": "lead_brake",
            "enabled": self.hazard_enabled_model.get_value_as_bool(),
            "trigger": {
                "type": TRIGGER_VALUES[_combo_index(self.hazard_trigger_combo)],
                "value": self.hazard_trigger_value_model.get_value_as_float(),
            },
            "action": {
                "type": "traffic_speed_change",
                "target": TRAFFIC_NAMES[_combo_index(self.hazard_target_combo)],
                "target_speed_mps": self.hazard_target_speed_model.get_value_as_float(),
                "rate_mps2": self.hazard_rate_model.get_value_as_float(),
            },
        }
        tor = {
            "id": "tor",
            "enabled": self.tor_enabled_model.get_value_as_bool(),
            "trigger": {
                "type": TRIGGER_VALUES[_combo_index(self.tor_trigger_combo)],
                "value": self.tor_trigger_value_model.get_value_as_float(),
            },
            "action": {
                "type": "tor",
                "release_automation": self.tor_release_model.get_value_as_bool(),
            },
        }
        end_event = {
            "id": "trial_end",
            "enabled": self.end_enabled_model.get_value_as_bool(),
            "trigger": {
                "type": "after_event",
                "event_id": "tor",
                "value": self.end_time_model.get_value_as_float(),
            },
            "action": {"type": "end_trial", "stop_timeline": True},
        }
        scenario["events"] = preserved + [hazard, tor, end_event]
        scenario["software_version"] = "0.8.0"
        return normalize_scenario(scenario)

    def _read_condition_ui(self):
        condition = normalize_condition(self._loaded_condition)
        condition["condition_id"] = safe_condition_id(
            self.condition_model.get_value_as_string()
        )
        condition["label"] = self.condition_label_model.get_value_as_string()
        condition["description"] = self.condition_description_model.get_value_as_string()
        condition["factors"] = parse_factor_tags(
            self.condition_factors_model.get_value_as_string()
        )
        condition["decision"] = {
            "provider_id": self.condition_provider_model.get_value_as_string().strip() or "fixed",
            "personalize_delivery": self.condition_personalize_delivery_model.get_value_as_bool(),
            "personalize_message": self.condition_personalize_message_model.get_value_as_bool(),
        }
        preserved_modalities = dict(
            (condition.get("warning", {}).get("modalities", {}) or {})
        )
        preserved_modalities.update({
            "visual_text": {
                "enabled": self.condition_visual_model.get_value_as_bool(),
                "duration_s": self.condition_visual_duration_model.get_value_as_float(),
            },
            "auditory_tone": {
                "enabled": self.condition_audio_model.get_value_as_bool(),
                "frequency_hz": self.condition_audio_frequency_model.get_value_as_float(),
                "duration_ms": self.condition_audio_duration_model.get_value_as_int(),
                "intensity": self.condition_audio_intensity_model.get_value_as_float(),
            },
            "tactile": {
                "enabled": self.condition_tactile_model.get_value_as_bool(),
                "intensity": self.condition_tactile_intensity_model.get_value_as_float(),
                "duration_ms": self.condition_tactile_duration_model.get_value_as_int(),
                "pattern": self.condition_tactile_pattern_model.get_value_as_string(),
            },
        })
        condition["warning"] = {
            "enabled": self.condition_warning_enabled_model.get_value_as_bool(),
            "message": {
                "enabled": self.condition_message_enabled_model.get_value_as_bool(),
                "text": self.condition_message_model.get_value_as_string(),
            },
            "modalities": preserved_modalities,
        }
        condition["software_version"] = "0.8.0"
        return normalize_condition(condition)

    def _write_ui(self, raw):
        scenario = normalize_scenario(raw)
        self._loaded_scenario = scenario
        ego = scenario["ego"]
        self.scenario_name_model.set_value(str(scenario["scenario_name"]))
        self.seed_model.set_value(int(scenario["random_seed"]))
        self.ego_start_z_model.set_value(float(ego["start_z_m"]))
        self.ego_speed_model.set_value(float(ego["target_speed_mps"]))
        self.ego_auto_model.set_value(bool(ego["automated_on_run"]))
        self.ego_lane_hold_model.set_value(bool(ego["lane_hold_enabled"]))
        lane = ego.get("target_lane", "center")
        _set_combo_index(self.ego_lane_combo, LANES.index(lane) if lane in LANES else 1)

        for name, widgets in self.vehicle_widgets.items():
            cfg = scenario["traffic"][name]
            widgets["enabled_model"].set_value(bool(cfg["enabled"]))
            _set_combo_index(widgets["lane_combo"], LANES.index(cfg["lane"]) if cfg["lane"] in LANES else 1)
            _set_combo_index(widgets["relation_combo"], RELATIONS.index(cfg["relation"]) if cfg["relation"] in RELATIONS else 0)
            _set_combo_index(widgets["placement_combo"], PLACEMENT_MODES.index(cfg["placement_mode"]) if cfg["placement_mode"] in PLACEMENT_MODES else 0)
            widgets["placement_model"].set_value(float(cfg["placement_value"]))
            widgets["speed_model"].set_value(float(cfg["speed_mps"]))

        hazard = get_event(scenario, "lead_brake", {})
        self.hazard_enabled_model.set_value(bool(hazard.get("enabled", True)))
        h_type = hazard.get("trigger", {}).get("type", "time")
        _set_combo_index(self.hazard_trigger_combo, TRIGGER_VALUES.index(h_type) if h_type in TRIGGER_VALUES else 0)
        self.hazard_trigger_value_model.set_value(float(hazard.get("trigger", {}).get("value", 8.0)))
        h_action = hazard.get("action", {})
        h_target = h_action.get("target", "CenterFrontVehicle")
        _set_combo_index(self.hazard_target_combo, TRAFFIC_NAMES.index(h_target) if h_target in TRAFFIC_NAMES else 0)
        self.hazard_target_speed_model.set_value(float(h_action.get("target_speed_mps", 1.0)))
        self.hazard_rate_model.set_value(float(h_action.get("rate_mps2", 4.0)))

        tor = get_event(scenario, "tor", {})
        self.tor_enabled_model.set_value(bool(tor.get("enabled", True)))
        t_type = tor.get("trigger", {}).get("type", "front_ttc_below")
        _set_combo_index(self.tor_trigger_combo, TRIGGER_VALUES.index(t_type) if t_type in TRIGGER_VALUES else 1)
        self.tor_trigger_value_model.set_value(float(tor.get("trigger", {}).get("value", 5.0)))
        self.tor_release_model.set_value(bool(tor.get("action", {}).get("release_automation", True)))

        end_event = get_event(scenario, "trial_end", {})
        self.end_enabled_model.set_value(bool(end_event.get("enabled", True)))
        etrigger = end_event.get("trigger", {})
        self.end_time_model.set_value(
            float(etrigger.get("value", 12.0)) if str(etrigger.get("type")) == "after_event" else 12.0
        )

    def _write_condition_ui(self, raw):
        condition = normalize_condition(raw)
        self._loaded_condition = condition
        self.condition_model.set_value(str(condition["condition_id"]))
        self.condition_label_model.set_value(str(condition.get("label", "")))
        self.condition_description_model.set_value(str(condition.get("description", "")))
        self.condition_factors_model.set_value(format_factor_tags(condition.get("factors", {})))

        decision = condition.get("decision", {})
        self.condition_provider_model.set_value(str(decision.get("provider_id", "fixed")))
        self.condition_personalize_delivery_model.set_value(bool(decision.get("personalize_delivery", False)))
        self.condition_personalize_message_model.set_value(bool(decision.get("personalize_message", False)))

        warning = condition.get("warning", {})
        self.condition_warning_enabled_model.set_value(bool(warning.get("enabled", False)))
        message = warning.get("message", {})
        self.condition_message_enabled_model.set_value(bool(message.get("enabled", True)))
        self.condition_message_model.set_value(str(message.get("text", "TAKE OVER NOW")))
        modalities = warning.get("modalities", {})
        visual = modalities.get("visual_text", {})
        self.condition_visual_model.set_value(bool(visual.get("enabled", False)))
        self.condition_visual_duration_model.set_value(float(visual.get("duration_s", 4.0)))
        audio = modalities.get("auditory_tone", {})
        self.condition_audio_model.set_value(bool(audio.get("enabled", False)))
        self.condition_audio_frequency_model.set_value(float(audio.get("frequency_hz", 1000.0)))
        self.condition_audio_duration_model.set_value(int(audio.get("duration_ms", 500)))
        self.condition_audio_intensity_model.set_value(float(audio.get("intensity", 1.0)))
        tactile = modalities.get("tactile", {})
        self.condition_tactile_model.set_value(bool(tactile.get("enabled", False)))
        self.condition_tactile_intensity_model.set_value(float(tactile.get("intensity", 1.0)))
        self.condition_tactile_duration_model.set_value(int(tactile.get("duration_ms", 500)))
        self.condition_tactile_pattern_model.set_value(str(tactile.get("pattern", "single")))

    @staticmethod
    def _format_validation(errors, warnings):
        lines = []
        if errors:
            lines.append("Cannot start trial:")
            lines.extend(f"- {x}" for x in errors)
        if warnings:
            if lines:
                lines.append("")
            lines.append("Warnings:")
            lines.extend(f"- {x}" for x in warnings)
        return "\n".join(lines) if lines else "Scenario valid."

    def _on_start(self):
        try:
            self._require_legacy_authoring()
            manager = self._ensure_manager()
            context = self._experiment_context()
            if not context["participant_id"]:
                raise ValueError("Enter a Participant ID before starting the trial.")
            if not context["session_id"]:
                raise ValueError("Enter a Session ID before starting the trial.")
            if not context["condition_id"]:
                raise ValueError("Enter a Condition before starting the trial.")
            if context["trial_number"] < 1:
                raise ValueError("Trial number must be 1 or greater.")

            scenario = self._read_ui()
            condition = self._load_condition_for_trial()
            context["condition_id"] = condition["condition_id"]
            ok, errors, warnings, _ = manager.prepare_trial(
                scenario, condition, runtime_mode=RuntimeMode.PARTICIPANT
            )
            if not ok:
                self._set_status(self._format_validation(errors, warnings))
                return

            self._loaded_scenario = scenario
            manager.run(experiment_context=context)
            self._set_status(
                f"Trial {context['trial_number']} started for {context['participant_id']}. Logging is automatic."
            )
            self._refresh_monitor()
        except Exception as exc:
            self._set_status(f"START TRIAL failed: {exc}")

    def _on_reset_trial(self):
        try:
            self._require_researcher()
            if self.workflow is not None and self.workflow.frozen:
                self.workflow.reset()
                return
            manager = self._ensure_manager()
            if not manager.is_applied or manager.active_scenario is None:
                scenario = self._read_ui()
                condition = self._load_condition_for_trial()
                ok, errors, warnings, _ = manager.prepare_trial(
                    scenario, condition, runtime_mode=RuntimeMode.PARTICIPANT
                )
                if not ok:
                    self._set_status(self._format_validation(errors, warnings))
                    return
                self._loaded_scenario = scenario
            manager.reset_trial()
            self._set_status(
                "Trial reset to READY. Ego, traffic, event scheduler, perception history, and active HMI outputs were reset. Trial number was not changed."
            )
            self._refresh_monitor()
        except Exception as exc:
            self._set_status(f"RESET TRIAL failed: {exc}")

    def _on_preview_condition(self):
        try:
            self._require_legacy_authoring()
            manager = self._ensure_manager()
            record = manager.preview_condition(self._read_condition_ui())
            modalities = ", ".join(record.get("modalities", [])) or "none"
            self._set_status(f"Condition preview requested. Modalities: {modalities}.")
        except Exception as exc:
            self._set_status(f"CONDITION PREVIEW failed: {exc}")

    def _on_clear_hmi(self):
        try:
            self._require_legacy_authoring()
            if self.manager is not None:
                self.manager.clear_hmi()
            self._set_status("Active HMI outputs cleared.")
        except Exception as exc:
            self._set_status(f"CLEAR HMI failed: {exc}")

    def _condition_path(self):
        return CONDITION_DIR / f"{safe_condition_id(self.condition_model.get_value_as_string())}.json"

    def _load_condition_for_trial(self):
        path = self._condition_path()
        if not path.exists():
            raise ValueError(
                f"Condition file not found: {path}. Configure and SAVE CONDITION before running a trial."
            )
        with path.open("r", encoding="utf-8") as f:
            condition = normalize_condition(json.load(f))
        self._write_condition_ui(condition)
        return condition

    def _on_save_condition(self):
        try:
            self._require_legacy_authoring()
            condition = self._read_condition_ui()
            stage = omni.usd.get_context().get_stage()
            if self.manager is not None and stage is self.manager_stage:
                errors, warnings, normalized = self.manager.validate_condition(condition)
            else:
                errors, warnings, normalized = validate_condition_model(
                    condition, available_provider_ids={"fixed"}
                )
            if errors:
                self._set_status(self._format_validation(errors, warnings))
                return
            path = CONDITION_DIR / f"{safe_condition_id(normalized['condition_id'])}.json"
            CONDITION_DIR.mkdir(parents=True, exist_ok=True)
            with path.open("w", encoding="utf-8") as f:
                json.dump(normalized, f, indent=2, sort_keys=False)
            self._write_condition_ui(normalized)
            msg = f"Condition saved: {path.name}"
            if warnings:
                msg += " | " + "; ".join(warnings)
            self._set_status(msg)
        except Exception as exc:
            self._set_status(f"SAVE CONDITION failed: {exc}")

    def _on_load_condition(self):
        try:
            self._require_legacy_authoring()
        except Exception as exc:
            self._set_status(str(exc))
            return
        path = self._condition_path()
        try:
            with path.open("r", encoding="utf-8") as f:
                condition = normalize_condition(json.load(f))
            self._write_condition_ui(condition)
            self._set_status(f"Condition loaded: {condition['condition_id']}")
            self._refresh_monitor()
        except FileNotFoundError:
            self._set_status(f"Condition file not found: {path}")
        except Exception as exc:
            self._set_status(f"LOAD CONDITION failed: {exc}")

    def _on_next_trial(self):
        try:
            self._require_legacy_authoring()
            if self.manager is not None:
                state = self.manager.trial_status()["state"]
                if state in ("AUTOMATED_DRIVING", "HAZARD", "TOR", "MANUAL_DRIVING"):
                    raise RuntimeError("The current trial is still running. Complete or abort it first.")
            next_number = max(1, self.trial_number_model.get_value_as_int() + 1)
            self.trial_number_model.set_value(next_number)
            self._set_status(f"Ready for trial {next_number}. Press START TRIAL when the participant is ready.")
            self._refresh_monitor()
        except Exception as exc:
            self._set_status(f"NEXT TRIAL failed: {exc}")

    def _on_abort(self):
        try:
            self._require_researcher()
            if self.workflow is not None and self.workflow.frozen:
                self.workflow.abort()
                return
            if self.manager is not None:
                self.manager.abort_trial()
            self._set_status("Trial aborted. Any active log was saved with final state ABORTED.")
            self._refresh_monitor()
        except Exception as exc:
            self._set_status(f"ABORT failed: {exc}")

    def _scenario_path(self):
        return SCENARIO_DIR / f"{safe_filename(self.scenario_name_model.get_value_as_string())}.json"

    def _on_save(self):
        try:
            self._require_legacy_authoring()
            scenario = self._read_ui()
            path = self._scenario_path()
            SCENARIO_DIR.mkdir(parents=True, exist_ok=True)
            with path.open("w", encoding="utf-8") as f:
                json.dump(scenario, f, indent=2, sort_keys=False)
            self._loaded_scenario = scenario
            self._set_status(f"Scenario saved: {path.name}")
        except Exception as exc:
            self._set_status(f"SAVE failed: {exc}")

    def _on_load(self):
        try:
            self._require_legacy_authoring()
        except Exception as exc:
            self._set_status(str(exc))
            return
        path = self._scenario_path()
        try:
            with path.open("r", encoding="utf-8") as f:
                scenario = json.load(f)
            if self.manager is not None:
                status = self.manager.trial_status()
                if status["state"] in ("AUTOMATED_DRIVING", "HAZARD", "TOR", "MANUAL_DRIVING"):
                    self.manager.abort_trial()
                self.manager.invalidate_prepared_trial()
            self._write_ui(scenario)
            self._set_status(f"Scenario loaded: {self.scenario_name_model.get_value_as_string()}")
        except FileNotFoundError:
            self._set_status(f"Scenario file not found: {path}")
        except Exception as exc:
            self._set_status(f"LOAD failed: {exc}")

    @staticmethod
    def _fmt(value, suffix=""):
        return "--" if value is None else f"{float(value):.2f}{suffix}"

    @staticmethod
    def _hmi_monitor_text(hmi_status):
        if not hmi_status or not hmi_status.get("last_warning"):
            return "--"
        warning = hmi_status.get("last_warning") or {}
        if not warning.get("presented", False):
            return "disabled / no modality"
        mods = "+".join(warning.get("modalities", [])) or "--"
        return mods

    def _on_ui_update(self, event):
        try:
            dt = float(event.payload["dt"])
        except Exception:
            dt = 0.0
        self._ui_elapsed += max(0.0, dt)
        if self._ui_elapsed < 0.25:
            return
        self._ui_elapsed = 0.0
        self._refresh_monitor()

    def _refresh_monitor(self):
        if self.application_role == "observer" and self.workflow is not None and self.readonly_label is not None:
            self.readonly_label.text = "Observer: " + self.workflow.projection()["state"]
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
            self.workflow = None

        if stage is None:
            self.monitor_label.text = "Stage: NOT OPEN\nOpen the saved LLM-PDA simulator scene."
            return

        stage_name = stage_url.split("/")[-1] if stage_url else "USD stage open"
        if self.manager is None:
            self.monitor_label.text = (
                f"Stage: {stage_name}\n"
                f"Participant: {self.participant_model.get_value_as_string()} | "
                f"Session: {self.session_model.get_value_as_string()} | "
                f"Trial: {self.trial_number_model.get_value_as_int()}\n"
                "Status: READY TO LOAD / START"
            )
            return

        try:
            s = self.manager.trial_status()
            log = s.get("logger") or {}
            control = "AUTO" if s["automation_active"] else "MANUAL / RELEASED"
            logging_text = (
                f"ACTIVE ({log.get('sample_count', 0)} samples)"
                if log.get("active") else "OFF"
            )
            saved = log.get("last_saved_csv")
            saved_name = saved.replace("\\", "/").split("/")[-1] if saved else "--"
            self.monitor_label.text = (
                f"Participant: {self.participant_model.get_value_as_string()} | "
                f"Session: {self.session_model.get_value_as_string()} | "
                f"Condition: {s.get('condition_id') or self.condition_model.get_value_as_string()} | "
                f"Trial: {self.trial_number_model.get_value_as_int()}\n"
                f"Scenario: {s['scenario_name'] or self.scenario_name_model.get_value_as_string()} | "
                f"State: {s['state']} | t={s['time_s']:.2f} s | {control}\n"
                f"Ego: {self._fmt(s['ego_speed_mps'], ' m/s')} | lane={s['ego_lane'] or '--'} | "
                f"TTC={self._fmt(s['front_ttc_s'], ' s')}\n"
                f"HMI: {self._hmi_monitor_text(s.get('hmi'))}\n"
                f"Logging: {logging_text} | Last saved: {saved_name}"
            )
        except Exception as exc:
            self.monitor_label.text = f"Stage: {stage_name}\nMonitor unavailable: {exc}"
