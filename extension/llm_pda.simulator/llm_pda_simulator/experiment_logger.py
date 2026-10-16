import copy
import csv
import hashlib
import json
import os
from datetime import datetime, timezone
from pathlib import Path
import tempfile


_DEVICE_EVENT_TYPES = frozenset({
    "configured", "connected", "connect_rollback", "mapping", "sample",
    "sample_rejected", "overflow", "adapter_exception", "device_loss",
    "reset", "closed",
})
_DEVICE_FORBIDDEN_KEYS = frozenset({
    "serial", "serial_number", "endpoint", "url", "uri", "host", "ip",
    "password", "token", "secret", "api_key",
})

from .paths import EXPERIMENT_DIR
from .scenario_model import TRAFFIC_PATHS, safe_filename
from .external_llm_contracts import LLMEventRecord
from .research_selection import validate_research_disclosure


SOFTWARE_VERSION = "0.8.0"
LOG_SCHEMA = "llmpda_trial_log_v1"
EVENT_SCHEMA = "llmpda_trial_events_v1"
SESSION_SCHEMA = "llmpda_session_metadata_v1"

DEFAULT_INPUT_THRESHOLDS = {
    "steer": 0.05,
    "brake": 0.05,
    "accelerator": 0.10,
}


def _utc_now():
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds")


def _safe_token(value, fallback):
    token = safe_filename(str(value or "").strip())
    return token if token else fallback


def _nested_get(mapping, *keys, default=None):
    cur = mapping
    for key in keys:
        if not isinstance(cur, dict) or key not in cur:
            return default
        cur = cur[key]
    return cur


class ExperimentLogger:
    """Frame-by-frame CSV logger plus event/session metadata for M8.

    Files are never silently overwritten. Re-running the same participant,
    session, condition, and trial number creates a _run02/_run03 suffix.
    """

    @staticmethod
    def open_xr_command_audit(*, schema=None):
        """Open an operational journal without creating a scientific trial logger."""
        from .xr_command_audit import open_command_audit
        return open_command_audit(SOFTWARE_VERSION) if schema is None else open_command_audit(SOFTWARE_VERSION, schema=schema)

    def __init__(self):
        self.active = False
        self.context = None
        self.csv_path = None
        self.events_path = None
        self.session_metadata_path = None
        self._file = None
        self._writer = None
        self._events = []
        self._sample_count = 0
        self._last_flush_sim_time = 0.0
        self._state_history_index = 0
        self._scheduler_history_index = 0
        self._tor_time_s = None
        self._first_input_time_s = None
        self._first_input_channel = None
        self._first_input_value = None
        self._last_ego_lane = None
        self._last_saved_csv = None
        self._last_saved_events = None
        self._thresholds = dict(DEFAULT_INPUT_THRESHOLDS)
        self._research_disclosure_path_owned = False
        self._reserved_identity = None
        self._reserved_event_digest = None

        self.fieldnames = self._build_fieldnames()

    @staticmethod
    def _build_fieldnames():
        fields = [
            "schema",
            "software_version",
            "wall_time_utc",
            "participant_id",
            "session_id",
            "condition_id",
            "trial_number",
            "scenario_name",
            "sample_index",
            "trial_time_s",
            "dt_s",
            "trial_state",
            "last_event",
            "automation_active",
            "ego_x_m",
            "ego_z_m",
            "ego_speed_mps",
            "ego_longitudinal_speed_mps",
            "ego_lateral_speed_mps",
            "ego_heading_deg",
            "ego_lane",
            "control_accelerator",
            "control_brake0",
            "control_brake",
            "control_brake1",
            "control_handbrake",
            "control_steer",
            "control_steer_left",
            "control_steer_right",
            "primary_front_vehicle",
            "front_gap_m",
            "front_closing_speed_mps",
            "front_ttc_s",
        ]

        for lane in ("left", "center", "right"):
            fields.extend([
                f"{lane}_front_vehicle",
                f"{lane}_front_gap_m",
                f"{lane}_front_closing_speed_mps",
                f"{lane}_front_ttc_s",
                f"{lane}_rear_vehicle",
                f"{lane}_rear_gap_m",
                f"{lane}_rear_closing_speed_mps",
                f"{lane}_rear_ttc_s",
            ])

        for name in TRAFFIC_PATHS:
            prefix = name
            fields.extend([
                f"{prefix}_enabled",
                f"{prefix}_lane",
                f"{prefix}_relation",
                f"{prefix}_x_m",
                f"{prefix}_z_m",
                f"{prefix}_speed_mps",
                f"{prefix}_longitudinal_speed_mps",
                f"{prefix}_lateral_speed_mps",
                f"{prefix}_gap_m",
                f"{prefix}_closing_speed_mps",
                f"{prefix}_ttc_s",
            ])

        return fields

    @property
    def sample_count(self):
        return int(self._sample_count)

    @property
    def last_saved_csv(self):
        return self._last_saved_csv

    @property
    def last_saved_events(self):
        return self._last_saved_events

    def _record_event(self, event_type, time_s, details=None):
        record = {
            "wall_time_utc": _utc_now(),
            "trial_time_s": round(float(time_s), 4),
            "event_type": str(event_type),
            "details": details or {},
        }
        self._events.append(record)
        return record

    def _session_dir(self, context):
        participant = _safe_token(context.get("participant_id"), "participant")
        session = _safe_token(context.get("session_id"), "session")
        return EXPERIMENT_DIR / participant / session

    def _unique_trial_paths(self, context, scenario_name):
        folder = self._session_dir(context)
        folder.mkdir(parents=True, exist_ok=True)

        trial_number = max(1, int(context.get("trial_number", 1)))
        condition = _safe_token(context.get("condition_id"), "condition")
        scenario = _safe_token(scenario_name, "scenario")
        base = f"trial_{trial_number:03d}_{condition}_{scenario}"

        run_index = 1
        while True:
            suffix = "" if run_index == 1 else f"_run{run_index:02d}"
            stem = base + suffix
            csv_path = folder / f"{stem}.csv"
            events_path = folder / f"{stem}_events.json"
            if not csv_path.exists() and not events_path.exists():
                return csv_path, events_path, run_index
            run_index += 1

    def _read_session_metadata(self):
        path = self.session_metadata_path
        if path is None or not path.exists():
            return None
        try:
            with path.open("r", encoding="utf-8") as f:
                data = json.load(f)
            return data if isinstance(data, dict) else None
        except Exception:
            return None

    def _write_json_atomic(self, path, payload):
        path = Path(path)
        tmp = path.with_suffix(path.suffix + ".tmp")
        with tmp.open("w", encoding="utf-8") as f:
            json.dump(payload, f, indent=2, sort_keys=False)
        tmp.replace(path)

    def _ensure_session_metadata(self, stage_url):
        folder = self._session_dir(self.context)
        folder.mkdir(parents=True, exist_ok=True)
        self.session_metadata_path = folder / "session_metadata.json"

        existing = self._read_session_metadata()
        if existing is None:
            existing = {
                "schema": SESSION_SCHEMA,
                "software_version": SOFTWARE_VERSION,
                "participant_id": self.context["participant_id"],
                "session_id": self.context["session_id"],
                "created_utc": _utc_now(),
                "last_updated_utc": _utc_now(),
                "stage_urls": [],
                "trials": [],
            }

        existing["software_version"] = SOFTWARE_VERSION
        existing["last_updated_utc"] = _utc_now()
        stage_url = str(stage_url or "")
        if stage_url and stage_url not in existing.setdefault("stage_urls", []):
            existing["stage_urls"].append(stage_url)
        existing.setdefault("trials", [])
        self._write_json_atomic(self.session_metadata_path, existing)

    def start_trial(
        self,
        context,
        scenario,
        condition,
        stage_url,
        trial_state_snapshot=None,
        runtime_mode=None,
        device_bindings=None,
        device_plan=None,
        personalization_context=None,
        scenario_preparation=None,
        warning_execution=None,
    ):
        if self.active:
            self.finalize(
                final_state="ABORTED",
                reason="superseded_by_new_trial",
                simulation_time_s=0.0,
            )

        redacted_device_bindings = None
        if device_bindings is not None:
            redacted_device_bindings = self._redact_device_payload(device_bindings)
        redacted_device_plan = None
        if device_plan is not None:
            redacted_device_plan = self._redact_device_payload(device_plan)

        participant = str(context.get("participant_id", "")).strip()
        session = str(context.get("session_id", "")).strip()
        condition_id = str(context.get("condition_id", "")).strip()
        trial_number = int(context.get("trial_number", 1))

        if not participant:
            raise ValueError("Participant ID is required before starting a trial.")
        if not session:
            raise ValueError("Session ID is required before starting a trial.")
        if not condition_id:
            raise ValueError("Condition ID is required before starting a trial.")
        if trial_number < 1:
            raise ValueError("Trial number must be 1 or greater.")

        self.context = {
            "participant_id": participant,
            "session_id": session,
            "condition_id": condition_id,
            "trial_number": trial_number,
        }
        self._thresholds = dict(DEFAULT_INPUT_THRESHOLDS)
        supplied = context.get("input_thresholds")
        if isinstance(supplied, dict):
            for key in self._thresholds:
                if key in supplied:
                    self._thresholds[key] = max(0.0, float(supplied[key]))

        scenario_name = str(scenario.get("scenario_name", "scenario"))
        identity = (participant, session, condition_id, trial_number, scenario_name)
        if self._reserved_identity is not None:
            if identity != self._reserved_identity or self.events_path is None or not self.events_path.exists():
                raise RuntimeError("Pretrial participant log identity changed or reservation is missing.")
            if hashlib.sha256(self.events_path.read_bytes()).hexdigest() != self._reserved_event_digest:
                raise RuntimeError("Pretrial participant event file changed after disclosure.")
            run_index = self._reserved_run_index
            pretrial_events = list(self._events)
        else:
            self.csv_path, self.events_path, run_index = self._unique_trial_paths(
                self.context, scenario_name,
            )
            pretrial_events = []
        self._ensure_session_metadata(stage_url)

        self._file = self.csv_path.open("x", encoding="utf-8", newline="")
        self._writer = csv.DictWriter(self._file, fieldnames=self.fieldnames)
        self._writer.writeheader()

        self.active = True
        self._events = pretrial_events
        self._research_disclosure_path_owned = bool(self._reserved_identity)
        self._reserved_identity = None
        self._reserved_event_digest = None
        self._sample_count = 0
        self._last_flush_sim_time = 0.0
        self._state_history_index = 0
        self._scheduler_history_index = 0
        self._tor_time_s = None
        self._first_input_time_s = None
        self._first_input_channel = None
        self._first_input_value = None
        self._last_ego_lane = None

        self._trial_metadata = {
            "schema": EVENT_SCHEMA,
            "software_version": SOFTWARE_VERSION,
            "participant_id": participant,
            "session_id": session,
            "condition_id": condition_id,
            "trial_number": trial_number,
            "run_index": run_index,
            "scenario_name": scenario_name,
            "stage_url": str(stage_url or ""),
            "started_utc": _utc_now(),
            "scenario_snapshot": scenario,
            "condition_snapshot": condition,
            "input_detection_thresholds": dict(self._thresholds),
        }
        if personalization_context is not None:
            self._trial_metadata["personalization_context"] = copy.deepcopy(personalization_context)
        if scenario_preparation is not None:
            self._trial_metadata["scenario_preparation"] = copy.deepcopy(scenario_preparation)
        if warning_execution is not None:
            self._trial_metadata["warning_execution"] = copy.deepcopy(warning_execution)
        if runtime_mode is not None:
            self._trial_metadata["runtime_mode"] = getattr(
                runtime_mode, "value", str(runtime_mode)
            )
        if redacted_device_bindings is not None:
            self._trial_metadata["device_bindings"] = redacted_device_bindings
        if redacted_device_plan is not None:
            self._trial_metadata["device_plan"] = redacted_device_plan

        if trial_state_snapshot:
            history = trial_state_snapshot.get("history", [])
            for item in history:
                self._record_event(
                    "state_transition",
                    item.get("time_s", 0.0),
                    {
                        "state": item.get("state"),
                        "reason": item.get("reason"),
                    },
                )
            self._state_history_index = len(history)

        self._record_event(
            "logging_started",
            0.0,
            {"csv_file": self.csv_path.name},
        )
        self._file.flush()
        print(f"[LLM-PDA M8] Logging started: {self.csv_path}")
        return self.csv_path

    def reserve_pretrial_disclosure(self, context, scenario_name):
        """Reserve a participant event file before any research provider submission."""
        if self.active or self._reserved_identity is not None:
            raise RuntimeError("Participant event reservation is already active.")
        participant = str(context.get("participant_id", "")).strip()
        session = str(context.get("session_id", "")).strip()
        condition = str(context.get("condition_id", "")).strip()
        trial = int(context.get("trial_number", 0))
        if not participant or not session or not condition or trial < 1:
            raise ValueError("Complete participant log identity is required before preparation.")
        identity = (participant, session, condition, trial, str(scenario_name))
        self.context = dict(zip(("participant_id", "session_id", "condition_id", "trial_number"), identity[:4]))
        self._trial_metadata = {
            "schema": EVENT_SCHEMA, "software_version": SOFTWARE_VERSION,
            "participant_id": participant, "session_id": session,
            "condition_id": condition, "trial_number": trial,
            "scenario_name": str(scenario_name), "started_utc": None,
        }
        for _ in range(100):
            csv_path, events_path, run_index = self._unique_trial_paths(self.context, scenario_name)
            try:
                with events_path.open("x", encoding="utf-8") as stream:
                    json.dump({**self._trial_metadata, "provisional": True, "events": []}, stream)
                    stream.flush()
                    os.fsync(stream.fileno())
                break
            except FileExistsError:
                continue
        else:
            raise RuntimeError("Could not reserve a unique participant event file.")
        self.csv_path, self.events_path = csv_path, events_path
        self._reserved_run_index = run_index
        self._reserved_identity = identity
        self._reserved_event_digest = hashlib.sha256(events_path.read_bytes()).hexdigest()
        self._research_disclosure_path_owned = True
        self._events = []
        return events_path

    def record_pretrial_research_disclosure(self, record, simulation_time_s):
        if self._reserved_identity is None or self.active:
            raise RuntimeError("Pretrial disclosure requires an owned participant reservation.")
        if (self.events_path is None or not self.events_path.exists() or
                hashlib.sha256(self.events_path.read_bytes()).hexdigest() != self._reserved_event_digest):
            raise RuntimeError("Pretrial participant event reservation changed.")
        event = self._commit_research_disclosure(record, simulation_time_s)
        self._reserved_event_digest = hashlib.sha256(self.events_path.read_bytes()).hexdigest()
        return event

    def abandon_pretrial_reservation(self):
        """Leave durable evidence in place and release only local ownership."""
        if self.active or self._reserved_identity is None:
            return
        self._reserved_identity = None
        self._reserved_event_digest = None
        self._events = []
        self._research_disclosure_path_owned = False
        self.context = None
        self.csv_path = None
        self.events_path = None

    def record_warning_plan(self, simulation_time_s, warning_plan, hmi_record=None,
                            preparation=None, execution=None):
        """Record the exact warning decision and the actual HMI execution result."""
        if not self.active:
            return None
        return self._record_event(
            "warning_plan",
            simulation_time_s,
            {
                "warning_plan": warning_plan or {},
                "hmi_execution": hmi_record or {},
                "preparation": preparation or {},
                "execution": execution or {},
            },
        )

    def record_warning_update(self, simulation_time_s, outcome, details=None):
        if not self.active:
            return None
        allowed = {"correlation_id", "request_digest", "disclosure_digest",
                   "sample_manifest_digest", "base_revision", "base_plan_digest",
                   "revision", "parent_plan_digest", "plan_digest", "source_fields",
                   "reason"}
        payload = {key: copy.deepcopy(value) for key, value in (details or {}).items()
                   if key in allowed}
        payload["outcome"] = str(outcome)
        return self._record_event("warning_update", simulation_time_s, payload)

    def record_research_disclosure(self, record, simulation_time_s):
        """Commit selected-only values to this trial's local event file before transport."""
        if not self.active or self.events_path is None:
            raise RuntimeError("Research disclosure requires an active participant trial log.")
        return self._commit_research_disclosure(record, simulation_time_s)

    def _commit_research_disclosure(self, record, simulation_time_s):
        value = validate_research_disclosure(record)
        if self.events_path.exists() and not self._research_disclosure_path_owned:
            raise RuntimeError("Refusing to overwrite an unowned participant event file.")
        event = self._record_event("research_disclosure", simulation_time_s, value)
        payload = dict(self._trial_metadata)
        payload.update({"provisional": True, "events": self._events})
        temp_path = None
        try:
            with tempfile.NamedTemporaryFile(
                mode="w", encoding="utf-8", dir=self.events_path.parent,
                prefix=self.events_path.name + ".", suffix=".tmp", delete=False,
            ) as stream:
                temp_path = Path(stream.name)
                json.dump(payload, stream, indent=2, sort_keys=False, allow_nan=False)
                stream.flush()
                os.fsync(stream.fileno())
            if self._research_disclosure_path_owned:
                os.replace(temp_path, self.events_path)
            else:
                # Atomic no-overwrite reservation for the first disclosure.
                os.link(temp_path, self.events_path)
                temp_path.unlink()
            self._research_disclosure_path_owned = True
        except Exception:
            if self._events and self._events[-1] is event:
                self._events.pop()
            if temp_path is not None:
                try:
                    temp_path.unlink(missing_ok=True)
                except OSError:
                    pass
            raise
        return event

    def record_external_llm_event(self, record):
        """Record one typed, allowlisted event; raw payloads are never accepted."""
        if not self.active:
            return None
        if not isinstance(record, LLMEventRecord):
            raise ValueError("External LLM logging requires a typed redacted event record.")
        payload = record.to_dict()
        for forbidden in (
            "participant_id", "session_id", "endpoint", "credential", "authorization",
            "api_key", "request_body", "response_body", "raw_payload", "exception",
        ):
            if forbidden in payload:
                raise ValueError("External LLM event contains a forbidden field.")
        return self._record_event(
            "external_llm_" + record.event_type,
            record.simulation_time_s,
            payload,
        )

    def record_control_authority_provenance(self, record):
        """Persist one immutable authority fact without changing legacy CSV fields."""
        if not self.active:
            return None
        payload = record.to_dict() if hasattr(record, "to_dict") else dict(record)
        required = {"fact", "runtime_mode", "source_id", "epoch", "time_s"}
        missing = sorted(required.difference(payload))
        if missing:
            raise ValueError(
                "Control-authority provenance is missing: " + ", ".join(missing)
            )
        fact = str(payload["fact"])
        allowed = {
            "takeover_request_issued",
            "physical_input_detected",
            "authority_transition",
            "control_applied",
        }
        if fact not in allowed:
            raise ValueError(f"Unknown control-authority fact: {fact!r}.")
        return self._record_event(fact, payload["time_s"], payload)

    @classmethod
    def _redact_device_payload(cls, value, path="$device"):
        if hasattr(value, "redacted_dict"):
            value = value.redacted_dict()
        elif hasattr(value, "to_dict"):
            value = value.to_dict()
        if isinstance(value, dict):
            result = {}
            for key, child in value.items():
                lowered = str(key).lower()
                if lowered in _DEVICE_FORBIDDEN_KEYS or any(
                    marker in lowered
                    for marker in ("password", "secret", "token", "serial", "endpoint", "api_key")
                ):
                    raise ValueError(f"Secret or endpoint field is forbidden at {path}.{key}.")
                result[str(key)] = cls._redact_device_payload(child, f"{path}.{key}")
            return result
        if isinstance(value, (list, tuple)):
            return [cls._redact_device_payload(child, path) for child in value]
        if value is None or isinstance(value, (str, bool, int)):
            return value
        raise ValueError(f"Unsupported device provenance value at {path}.")

    def record_device_time_event(self, record):
        """Record one allowlisted, redacted actual device/time outcome."""
        if not self.active:
            return None
        payload = record.to_dict() if hasattr(record, "to_dict") else dict(record)
        payload = self._redact_device_payload(payload)
        event_type = str(payload.get("event_type", ""))
        if event_type not in _DEVICE_EVENT_TYPES:
            raise ValueError(f"Unknown device/time event: {event_type!r}.")
        required = {"binding_id", "reset_epoch", "connection_epoch"}
        missing = sorted(required.difference(payload))
        if missing:
            raise ValueError("Device/time provenance is missing: " + ", ".join(missing))
        time_ns = payload.get("simulation_time_ns", 0)
        return self._record_event(event_type, int(time_ns) / 1_000_000_000, payload)

    def _capture_new_events(self, trial_state_machine, event_scheduler):
        state_history = getattr(trial_state_machine, "history", [])
        while self._state_history_index < len(state_history):
            item = state_history[self._state_history_index]
            self._state_history_index += 1
            reason = str(item.get("reason", ""))
            state = str(item.get("state", ""))
            time_s = float(item.get("time_s", 0.0))
            self._record_event(
                "state_transition",
                time_s,
                {"state": state, "reason": reason},
            )
            if state == "TOR" or "tor" in reason.lower():
                if self._tor_time_s is None:
                    self._tor_time_s = time_s

        scheduler_history = getattr(event_scheduler, "history", [])
        while self._scheduler_history_index < len(scheduler_history):
            item = scheduler_history[self._scheduler_history_index]
            self._scheduler_history_index += 1
            time_s = float(item.get("time_s", 0.0))
            self._record_event(
                "scheduler_event",
                time_s,
                {
                    "event_id": item.get("id"),
                    "action_type": item.get("action_type"),
                },
            )
            if str(item.get("id")) == "tor" or str(item.get("action_type")) == "tor":
                if self._tor_time_s is None:
                    self._tor_time_s = time_s

    def _detect_first_input(self, simulation_time_s, controls, automation_active):
        if self._tor_time_s is None or self._first_input_time_s is not None:
            return
        if bool(automation_active):
            return

        candidates = [
            ("steer", abs(float(controls.get("steer", 0.0))), self._thresholds["steer"]),
            ("steer_left", abs(float(controls.get("steer_left", 0.0))), self._thresholds["steer"]),
            ("steer_right", abs(float(controls.get("steer_right", 0.0))), self._thresholds["steer"]),
            ("brake0", abs(float(controls.get("brake0", 0.0))), self._thresholds["brake"]),
            ("brake", abs(float(controls.get("brake", 0.0))), self._thresholds["brake"]),
            ("brake1", abs(float(controls.get("brake1", 0.0))), self._thresholds["brake"]),
            ("handbrake", abs(float(controls.get("handbrake", 0.0))), self._thresholds["brake"]),
            ("accelerator", abs(float(controls.get("accelerator", 0.0))), self._thresholds["accelerator"]),
        ]

        for channel, value, threshold in candidates:
            if value > threshold:
                self._first_input_time_s = float(simulation_time_s)
                self._first_input_channel = channel
                self._first_input_value = value
                self._record_event(
                    "first_driver_input",
                    simulation_time_s,
                    {
                        "channel": channel,
                        "value": round(value, 4),
                        "threshold": threshold,
                        "takeover_response_time_s": round(
                            float(simulation_time_s) - float(self._tor_time_s),
                            4,
                        ),
                    },
                )
                return {
                    "channel": channel,
                    "value": value,
                    "threshold": threshold,
                }
        return None

    def _detect_lane_transition(self, simulation_time_s, perception):
        lane = _nested_get(perception, "ego", "lane")
        if lane is None:
            return
        if self._last_ego_lane is None:
            self._last_ego_lane = lane
            return
        if lane != self._last_ego_lane:
            self._record_event(
                "ego_lane_state_change",
                simulation_time_s,
                {"from": self._last_ego_lane, "to": lane},
            )
            self._last_ego_lane = lane

    def update(
        self,
        simulation_time_s,
        dt_s,
        perception,
        controls,
        automation_active,
        trial_state_machine,
        event_scheduler,
    ):
        if not self.active or self._writer is None:
            return

        perception = perception or {}
        controls = controls or {}
        self._capture_new_events(trial_state_machine, event_scheduler)
        physical_input = self._detect_first_input(
            simulation_time_s, controls, automation_active
        )
        self._detect_lane_transition(simulation_time_s, perception)

        ego = perception.get("ego") or {}
        ego_pos = ego.get("position_m") or {}
        hazard = perception.get("primary_front_hazard") or {}
        lane_context = perception.get("lane_context") or {}
        traffic_list = perception.get("traffic") or []
        traffic = {str(item.get("id")): item for item in traffic_list if isinstance(item, dict)}

        row = {field: "" for field in self.fieldnames}
        row.update({
            "schema": LOG_SCHEMA,
            "software_version": SOFTWARE_VERSION,
            "wall_time_utc": _utc_now(),
            "participant_id": self.context["participant_id"],
            "session_id": self.context["session_id"],
            "condition_id": self.context["condition_id"],
            "trial_number": self.context["trial_number"],
            "scenario_name": self._trial_metadata["scenario_name"],
            "sample_index": self._sample_count,
            "trial_time_s": round(float(simulation_time_s), 6),
            "dt_s": round(float(dt_s), 6),
            "trial_state": getattr(trial_state_machine, "state", ""),
            "last_event": getattr(trial_state_machine, "last_event", ""),
            "automation_active": int(bool(automation_active)),
            "ego_x_m": ego_pos.get("x"),
            "ego_z_m": ego_pos.get("z"),
            "ego_speed_mps": ego.get("speed_mps"),
            "ego_longitudinal_speed_mps": ego.get("longitudinal_speed_mps"),
            "ego_lateral_speed_mps": ego.get("lateral_speed_mps"),
            "ego_heading_deg": ego.get("heading_deg"),
            "ego_lane": ego.get("lane"),
            "control_accelerator": controls.get("accelerator"),
            "control_brake0": controls.get("brake0"),
            "control_brake": controls.get("brake"),
            "control_brake1": controls.get("brake1"),
            "control_handbrake": controls.get("handbrake"),
            "control_steer": controls.get("steer"),
            "control_steer_left": controls.get("steer_left"),
            "control_steer_right": controls.get("steer_right"),
            "primary_front_vehicle": hazard.get("vehicle_id"),
            "front_gap_m": hazard.get("gap_m"),
            "front_closing_speed_mps": hazard.get("closing_speed_mps"),
            "front_ttc_s": hazard.get("ttc_s"),
        })

        for lane in ("left", "center", "right"):
            ctx = lane_context.get(lane) or {}
            front = ctx.get("front") or {}
            rear = ctx.get("rear") or {}
            row.update({
                f"{lane}_front_vehicle": front.get("id"),
                f"{lane}_front_gap_m": ctx.get("front_gap_m"),
                f"{lane}_front_closing_speed_mps": ctx.get("front_closing_speed_mps"),
                f"{lane}_front_ttc_s": ctx.get("front_ttc_s"),
                f"{lane}_rear_vehicle": rear.get("id"),
                f"{lane}_rear_gap_m": ctx.get("rear_gap_m"),
                f"{lane}_rear_closing_speed_mps": ctx.get("rear_closing_speed_mps"),
                f"{lane}_rear_ttc_s": ctx.get("rear_ttc_s"),
            })

        for name in TRAFFIC_PATHS:
            item = traffic.get(name)
            if item is None:
                row[f"{name}_enabled"] = 0
                continue
            pos = item.get("position_m") or {}
            row.update({
                f"{name}_enabled": 1,
                f"{name}_lane": item.get("lane"),
                f"{name}_relation": item.get("relation"),
                f"{name}_x_m": pos.get("x"),
                f"{name}_z_m": pos.get("z"),
                f"{name}_speed_mps": item.get("speed_mps"),
                f"{name}_longitudinal_speed_mps": item.get("longitudinal_speed_mps"),
                f"{name}_lateral_speed_mps": item.get("lateral_speed_mps"),
                f"{name}_gap_m": item.get("longitudinal_gap_m"),
                f"{name}_closing_speed_mps": item.get("closing_speed_mps"),
                f"{name}_ttc_s": item.get("ttc_s"),
            })

        self._writer.writerow(row)
        self._sample_count += 1

        if float(simulation_time_s) - self._last_flush_sim_time >= 1.0:
            self._file.flush()
            self._last_flush_sim_time = float(simulation_time_s)
        return physical_input

    def finalize(self, final_state, reason, simulation_time_s):
        if not self.active:
            return None

        self._record_event(
            "logging_stopped",
            simulation_time_s,
            {"final_state": final_state, "reason": reason},
        )

        if self._file is not None:
            try:
                self._file.flush()
            finally:
                self._file.close()

        response_time = None
        if self._tor_time_s is not None and self._first_input_time_s is not None:
            response_time = self._first_input_time_s - self._tor_time_s

        payload = dict(self._trial_metadata)
        payload.update({
            "ended_utc": _utc_now(),
            "final_state": str(final_state),
            "final_reason": str(reason),
            "duration_s": round(float(simulation_time_s), 4),
            "sample_count": int(self._sample_count),
            "csv_file": self.csv_path.name if self.csv_path else None,
            "events_file": self.events_path.name if self.events_path else None,
            "summary": {
                "tor_time_s": self._tor_time_s,
                "first_driver_input_time_s": self._first_input_time_s,
                "first_driver_input_channel": self._first_input_channel,
                "first_driver_input_value": self._first_input_value,
                "takeover_response_time_s": (
                    round(response_time, 4) if response_time is not None else None
                ),
            },
            "events": self._events,
        })
        self._write_json_atomic(self.events_path, payload)

        session = self._read_session_metadata() or {
            "schema": SESSION_SCHEMA,
            "software_version": SOFTWARE_VERSION,
            "participant_id": self.context["participant_id"],
            "session_id": self.context["session_id"],
            "created_utc": _utc_now(),
            "stage_urls": [],
            "trials": [],
        }
        session["software_version"] = SOFTWARE_VERSION
        session["last_updated_utc"] = _utc_now()
        session.setdefault("trials", []).append({
            "trial_number": self.context["trial_number"],
            "condition_id": self.context["condition_id"],
            "scenario_name": self._trial_metadata["scenario_name"],
            "final_state": str(final_state),
            "duration_s": round(float(simulation_time_s), 4),
            "sample_count": int(self._sample_count),
            "takeover_response_time_s": (
                round(response_time, 4) if response_time is not None else None
            ),
            "csv_file": self.csv_path.name,
            "events_file": self.events_path.name,
        })
        self._write_json_atomic(self.session_metadata_path, session)

        self._last_saved_csv = self.csv_path
        self._last_saved_events = self.events_path
        print(f"[LLM-PDA M8] Trial log saved: {self.csv_path}")
        print(f"[LLM-PDA M8] Event log saved: {self.events_path}")

        result = {
            "csv_path": self.csv_path,
            "events_path": self.events_path,
            "sample_count": self._sample_count,
            "takeover_response_time_s": response_time,
        }

        self.active = False
        self._file = None
        self._writer = None
        self.context = None
        return result

    def status(self):
        return {
            "active": bool(self.active),
            "sample_count": int(self._sample_count),
            "csv_path": str(self.csv_path) if self.active and self.csv_path else None,
            "last_saved_csv": str(self._last_saved_csv) if self._last_saved_csv else None,
            "last_saved_events": str(self._last_saved_events) if self._last_saved_events else None,
            "tor_time_s": self._tor_time_s,
            "first_driver_input_time_s": self._first_input_time_s,
        }
