"""Pure mappings for the fixed-scene researcher control panel."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Mapping

from .condition_model import KNOWN_MODALITIES, normalize_condition, validate_condition
from .scenario_model import (
    LANES,
    PLACEMENT_MODES,
    RELATIONS,
    TRAFFIC_PATHS,
    normalize_scenario,
)


TRIGGER_TYPES = ("time", "front_ttc_below")
TRAFFIC_NAMES = tuple(TRAFFIC_PATHS)
FIXED_SCENE_NAME = "highway_v4_physics.usda"

CONDITION_BY_SIGNATURE = {
    (False, False, False): ("no_warning_control", "no_warning_control.json"),
    (True, False, False): ("fixed_visual_only", "fixed_visual_only.json"),
    (False, True, False): ("fixed_audio_only", "fixed_audio_only.json"),
    (True, True, False): ("fixed_visual_audio", "fixed_visual_audio.json"),
    (False, False, True): ("tactile_adapter_example", "tactile_adapter_example.json"),
}


def _strict_json_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate key {key!r}")
        result[key] = value
    return result


def _reject_json_constant(value: str) -> None:
    raise ValueError(f"non-standard constant {value!r}")


def _mapping(value: Any, label: str) -> Mapping[str, Any]:
    if not isinstance(value, Mapping):
        raise ValueError(f"{label} controls are required.")
    return value


def _choice(value: Any, allowed: tuple[str, ...] | list[str], label: str) -> str:
    result = str(value)
    if result not in allowed:
        raise ValueError(f"Unsupported {label}: {result!r}.")
    return result


def _number(value: Any, label: str) -> float:
    try:
        return float(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"{label} must be numeric.") from exc


def map_researcher_scenario(
    baseline: Mapping[str, Any],
    *,
    ego: Mapping[str, Any],
    traffic: Mapping[str, Mapping[str, Any]],
    hazard: Mapping[str, Any],
    tor: Mapping[str, Any],
    trial_end: Mapping[str, Any],
) -> dict[str, Any]:
    """Return a normalized Scenario v2 containing only approved draft edits.

    Normalization deliberately removes legacy Scenario-owned HMI data. Hidden ego
    controller parameters and unrelated event records come from the baseline.
    """
    if not isinstance(baseline, Mapping):
        raise ValueError("A baseline Scenario mapping is required.")
    scenario = normalize_scenario(dict(baseline))

    ego_controls = _mapping(ego, "Ego")
    ego_cfg = scenario["ego"]
    ego_cfg["start_z_m"] = _number(ego_controls.get("start_z_m"), "Ego Start Z")
    ego_cfg["target_lane"] = _choice(
        ego_controls.get("target_lane"), LANES, "ego lane"
    )
    ego_cfg["target_speed_mps"] = _number(
        ego_controls.get("target_speed_mps"), "Automated speed"
    )
    ego_cfg["automated_on_run"] = bool(ego_controls.get("automated_on_run"))
    ego_cfg["lane_hold_enabled"] = bool(ego_controls.get("lane_hold_enabled"))
    scenario["ego_reference_speed_mps"] = ego_cfg["target_speed_mps"]

    traffic_controls = _mapping(traffic, "Traffic")
    received_names = set(traffic_controls)
    expected_names = set(TRAFFIC_NAMES)
    if received_names != expected_names:
        missing = sorted(expected_names - received_names)
        extra = sorted(received_names - expected_names)
        details = []
        if missing:
            details.append("missing " + ", ".join(missing))
        if extra:
            details.append("unknown " + ", ".join(extra))
        raise ValueError("Traffic controls must contain the fixed six actors (" + "; ".join(details) + ").")

    mapped_traffic = {}
    for name in TRAFFIC_NAMES:
        controls = _mapping(traffic_controls[name], f"{name} traffic")
        mapped_traffic[name] = {
            "enabled": bool(controls.get("enabled")),
            "lane": _choice(controls.get("lane"), LANES, f"{name} lane"),
            "relation": _choice(
                controls.get("relation"), RELATIONS, f"{name} relation"
            ),
            "placement_mode": _choice(
                controls.get("placement_mode"),
                PLACEMENT_MODES,
                f"{name} placement mode",
            ),
            "placement_value": _number(
                controls.get("placement_value"), f"{name} placement value"
            ),
            "speed_mps": _number(controls.get("speed_mps"), f"{name} speed"),
        }
    scenario["traffic"] = mapped_traffic

    hazard_controls = _mapping(hazard, "Hazard")
    tor_controls = _mapping(tor, "TOR")
    end_controls = _mapping(trial_end, "Trial end")
    target = _choice(
        hazard_controls.get("target"), TRAFFIC_NAMES, "hazard target"
    )
    mapped_events = [
        event
        for event in scenario.get("events", [])
        if str(event.get("id")) not in {"lead_brake", "tor", "trial_end"}
    ]
    mapped_events.extend(
        [
            {
                "id": "lead_brake",
                "enabled": bool(hazard_controls.get("enabled")),
                "trigger": {
                    "type": _choice(
                        hazard_controls.get("trigger_type"),
                        TRIGGER_TYPES,
                        "hazard trigger",
                    ),
                    "value": _number(
                        hazard_controls.get("trigger_value"),
                        "Hazard trigger value",
                    ),
                },
                "action": {
                    "type": "traffic_speed_change",
                    "target": target,
                    "target_speed_mps": _number(
                        hazard_controls.get("target_speed_mps"),
                        "Hazard target speed",
                    ),
                    "rate_mps2": _number(
                        hazard_controls.get("rate_mps2"), "Hazard change rate"
                    ),
                },
            },
            {
                "id": "tor",
                "enabled": bool(tor_controls.get("enabled")),
                "trigger": {
                    "type": _choice(
                        tor_controls.get("trigger_type"),
                        TRIGGER_TYPES,
                        "TOR trigger",
                    ),
                    "value": _number(
                        tor_controls.get("trigger_value"), "TOR trigger value"
                    ),
                },
                "action": {
                    "type": "tor",
                    "release_automation": bool(
                        tor_controls.get("release_automation")
                    ),
                },
            },
            {
                "id": "trial_end",
                "enabled": bool(end_controls.get("enabled")),
                "trigger": {
                    "type": "after_event",
                    "event_id": "tor",
                    "value": _number(
                        end_controls.get("delay_s"), "End-after-TOR seconds"
                    ),
                },
                "action": {"type": "end_trial", "stop_timeline": True},
            },
        ]
    )
    scenario["events"] = mapped_events
    return normalize_scenario(scenario)


def modality_signature(visual: Any, audio: Any, tactile: Any) -> tuple[bool, bool, bool]:
    return bool(visual), bool(audio), bool(tactile)


def extract_researcher_scenario_controls(scenario: Mapping[str, Any]) -> dict[str, Any]:
    """Extract only the Task 15 researcher-controlled Scenario surface."""
    normalized = normalize_scenario(dict(scenario))
    events = {
        str(event.get("id")): event
        for event in normalized.get("events", [])
        if isinstance(event, Mapping)
    }
    try:
        hazard = events["lead_brake"]
        tor = events["tor"]
        trial_end = events["trial_end"]
    except KeyError as exc:
        raise ValueError(f"Scenario is missing required event {exc.args[0]!r}.") from exc
    hazard_trigger = _mapping(hazard.get("trigger"), "Hazard trigger")
    hazard_action = _mapping(hazard.get("action"), "Hazard action")
    tor_trigger = _mapping(tor.get("trigger"), "TOR trigger")
    tor_action = _mapping(tor.get("action"), "TOR action")
    end_trigger = _mapping(trial_end.get("trigger"), "Trial end trigger")
    ego = normalized["ego"]
    return {
        "random_seed": normalized.get("random_seed"),
        "ego": {
            key: ego[key]
            for key in (
                "start_z_m", "target_lane", "target_speed_mps",
                "automated_on_run", "lane_hold_enabled",
            )
        },
        "traffic": {
            name: {
                key: normalized["traffic"][name][key]
                for key in (
                    "enabled", "lane", "relation", "placement_mode",
                    "placement_value", "speed_mps",
                )
            }
            for name in TRAFFIC_NAMES
        },
        "hazard": {
            "enabled": hazard.get("enabled"),
            "trigger_type": hazard_trigger.get("type"),
            "trigger_value": hazard_trigger.get("value"),
            "target": hazard_action.get("target"),
            "target_speed_mps": hazard_action.get("target_speed_mps"),
            "rate_mps2": hazard_action.get("rate_mps2"),
        },
        "tor": {
            "enabled": tor.get("enabled"),
            "trigger_type": tor_trigger.get("type"),
            "trigger_value": tor_trigger.get("value"),
            "release_automation": tor_action.get("release_automation"),
        },
        "trial_end": {
            "enabled": trial_end.get("enabled"),
            "delay_s": end_trigger.get("value"),
        },
    }


def condition_spec_for_modalities(
    visual: Any, audio: Any, tactile: Any
) -> tuple[str, str]:
    signature = modality_signature(visual, audio, tactile)
    try:
        return CONDITION_BY_SIGNATURE[signature]
    except KeyError as exc:
        names = [
            name
            for name, enabled in zip(("Visual", "Audio", "Tactile"), signature)
            if enabled
        ]
        selected = " + ".join(names) or "None"
        raise ValueError(
            f"Unsupported warning-modality selection: {selected}. "
            "No exact installed saved Condition exists."
        ) from exc


def condition_signature(condition: Mapping[str, Any]) -> tuple[bool, bool, bool]:
    warning = condition.get("warning") if isinstance(condition.get("warning"), Mapping) else {}
    modalities = warning.get("modalities") if isinstance(warning.get("modalities"), Mapping) else {}
    return tuple(
        bool((modalities.get(name) or {}).get("enabled", False))
        for name in KNOWN_MODALITIES
    )


def resolve_saved_condition(
    visual: Any,
    audio: Any,
    tactile: Any,
    *,
    condition_dir: str | Path,
) -> dict[str, Any]:
    """Load, validate, and verify exactly one mapped saved Condition.

    The selected path is never enumerated, created, modified, or substituted.
    """
    signature = modality_signature(visual, audio, tactile)
    expected_id, filename = condition_spec_for_modalities(*signature)
    path = Path(condition_dir) / filename
    try:
        raw_text = path.read_text(encoding="utf-8")
    except FileNotFoundError as exc:
        raise ValueError(f"Saved Condition file is missing: {path}") from exc
    except (OSError, UnicodeError) as exc:
        raise ValueError(f"Saved Condition file cannot be read: {path}: {exc}") from exc

    try:
        raw = json.loads(
            raw_text,
            object_pairs_hook=_strict_json_object,
            parse_constant=_reject_json_constant,
        )
    except (json.JSONDecodeError, ValueError) as exc:
        raise ValueError(f"Saved Condition file is malformed: {path}: {exc}") from exc
    if not isinstance(raw, dict):
        raise ValueError(f"Saved Condition file must contain a JSON object: {path}")
    if raw.get("schema") != "llm_pda_condition_v1":
        raise ValueError(f"Saved Condition schema mismatch in {path.name}.")
    if raw.get("condition_id") != expected_id:
        raise ValueError(
            f"Saved Condition ID mismatch in {path.name}: expected {expected_id!r}."
        )

    condition = normalize_condition(raw)
    decision = condition.get("decision", {})
    if (
        decision.get("provider_id") != "fixed"
        or bool(decision.get("personalize_delivery"))
        or bool(decision.get("personalize_message"))
    ):
        raise ValueError(
            f"Saved Condition {expected_id!r} must use the fixed provider with no personalization."
        )
    if bool(condition.get("warning", {}).get("enabled")) != any(signature):
        raise ValueError(
            f"Saved Condition warning-enabled state does not match {expected_id!r}."
        )
    if condition_signature(condition) != signature:
        raise ValueError(
            f"Saved Condition modality signature does not match {expected_id!r}."
        )
    modalities = condition.get("warning", {}).get("modalities", {})
    unknown_enabled = sorted(
        name
        for name, config in modalities.items()
        if name not in KNOWN_MODALITIES
        and isinstance(config, Mapping)
        and bool(config.get("enabled"))
    )
    if unknown_enabled:
        raise ValueError(
            "Saved Condition enables unsupported modalities: "
            + ", ".join(unknown_enabled)
        )

    errors, _, validated = validate_condition(
        condition, available_provider_ids={"fixed"}
    )
    parameter_probe = json.loads(json.dumps(condition))
    parameter_probe["warning"]["enabled"] = True
    parameter_errors, _, _ = validate_condition(
        parameter_probe, available_provider_ids={"fixed"}
    )
    errors = list(dict.fromkeys([*errors, *parameter_errors]))
    if errors:
        raise ValueError(
            f"Saved Condition {expected_id!r} is invalid: " + "; ".join(errors)
        )
    return validated


def _format_number(value: Any, suffix: str) -> str:
    if value is None:
        return "Unavailable"
    try:
        return f"{float(value):.2f}{suffix}"
    except (TypeError, ValueError):
        return "Unavailable"


def _saved_name(path: Any) -> str:
    if not path:
        return "--"
    return str(path).replace("\\", "/").rsplit("/", 1)[-1]


def _hmi_summary(hmi_status: Any) -> str:
    if not isinstance(hmi_status, Mapping):
        return "Unavailable"
    warning = hmi_status.get("last_warning")
    if not isinstance(warning, Mapping):
        return "No warning executed"
    if not bool(warning.get("presented")):
        return "No modality presented"
    modalities = list(warning.get("modalities") or [])
    backend = warning.get("backend_status") if isinstance(warning.get("backend_status"), Mapping) else {}
    results = []
    for name in modalities:
        value = backend.get(name)
        results.append(f"{name}={'OK' if value is True else 'UNAVAILABLE' if value is False else '--'}")
    audio_error = hmi_status.get("audio_last_error")
    if audio_error:
        results.append(f"audio error={audio_error}")
    return ", ".join(results) if results else "No modality presented"


def format_live_monitor(
    status: Mapping[str, Any] | None,
    *,
    stage_name: str | None,
    participant_id: str,
    session_id: str,
    trial_number: int,
    selected_condition_id: str,
) -> str:
    """Format authoritative status without deriving or mutating world state."""
    if not stage_name:
        return f"Stage: NOT OPEN\nExpected fixed scene: {FIXED_SCENE_NAME}"
    if not isinstance(status, Mapping):
        return (
            f"Stage: {stage_name}\n"
            f"Participant: {participant_id or '--'} | Session: {session_id or '--'} | "
            f"Trial: {int(trial_number)}\n"
            f"Saved Condition: {selected_condition_id or '--'} | Trial state: NOT PREPARED"
        )

    fired = [str(value) for value in (status.get("events_fired") or [])]
    tor_state = "FIRED" if "tor" in fired else "NOT FIRED"
    automation = "ACTIVE" if bool(status.get("automation_active")) else "RELEASED"
    logger = status.get("logger") if isinstance(status.get("logger"), Mapping) else {}
    logging_text = (
        f"ACTIVE ({int(logger.get('sample_count', 0))} samples)"
        if bool(logger.get("active"))
        else "OFF"
    )
    try:
        time_text = f"{float(status.get('time_s', 0.0)):.2f} s"
    except (TypeError, ValueError):
        time_text = "Unavailable"
    return (
        f"Participant: {status.get('participant_id') or participant_id or '--'} | "
        f"Session: {status.get('session_id') or session_id or '--'} | "
        f"Trial: {status.get('trial_number') or int(trial_number)}\n"
        f"Condition: {status.get('condition_id') or selected_condition_id or '--'} | "
        f"State: {status.get('state') or 'Unavailable'} | Time: {time_text}\n"
        f"Ego speed: {_format_number(status.get('ego_speed_mps'), ' m/s')} | "
        f"Front gap / distance: {_format_number(status.get('front_gap_m'), ' m')} | "
        f"TTC: {_format_number(status.get('front_ttc_s'), ' s')}\n"
        f"Automation: {automation} | TOR: {tor_state}\n"
        f"Last event: {status.get('last_event') or '--'} | "
        f"Fired events: {', '.join(fired) if fired else '--'}\n"
        f"HMI / backend: {_hmi_summary(status.get('hmi'))}\n"
        f"Logging: {logging_text} | Last saved: {_saved_name(logger.get('last_saved_csv'))}"
    )


__all__ = [
    "CONDITION_BY_SIGNATURE",
    "FIXED_SCENE_NAME",
    "TRAFFIC_NAMES",
    "TRIGGER_TYPES",
    "condition_spec_for_modalities",
    "condition_signature",
    "extract_researcher_scenario_controls",
    "format_live_monitor",
    "map_researcher_scenario",
    "modality_signature",
    "resolve_saved_condition",
]
