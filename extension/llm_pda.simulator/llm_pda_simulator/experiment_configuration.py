"""Strict, Omniverse-independent experiment configuration persistence.

The aggregate configuration is a researcher-facing audit envelope.  It is not
a replacement Scenario or Condition schema and it never owns runtime state.
"""
from __future__ import annotations

import copy
import json
import math
import os
from pathlib import Path
import tempfile
from typing import Any, Mapping

from .researcher_control import (
    FIXED_SCENE_NAME,
    TRAFFIC_NAMES,
    TRIGGER_TYPES,
    condition_signature,
    extract_researcher_scenario_controls,
    map_researcher_scenario,
    resolve_saved_condition,
)
from .scenario_model import (
    DEFAULTS,
    LANES,
    PLACEMENT_MODES,
    RELATIONS,
    VEHICLE_LENGTH_M,
    normalize_scenario,
)


SCHEMA = "llm_pda_experiment_configuration_v1"
SCENARIO_CONTROLS_SCHEMA = "llm_pda_researcher_scenario_controls_v1"
VERSION = 1
SIMULATOR_VERSION = "0.8.0"
MAX_CONFIGURATION_BYTES = 2 * 1024 * 1024
MAX_RANDOM_SEED = 2**63 - 1

ROOT_KEYS = {
    "schema", "version", "simulator_version", "fixed_scene", "scenario", "condition"
}
SCENARIO_KEYS = {"schema", "random_seed", "ego", "traffic", "hazard", "tor", "trial_end"}
EGO_KEYS = {
    "start_z_m", "target_lane", "target_speed_mps", "automated_on_run", "lane_hold_enabled"
}
TRAFFIC_KEYS = {
    "enabled", "lane", "relation", "placement_mode", "placement_value", "speed_mps"
}
HAZARD_KEYS = {
    "enabled", "trigger_type", "trigger_value", "target", "target_speed_mps", "rate_mps2"
}
TOR_KEYS = {"enabled", "trigger_type", "trigger_value", "release_automation"}
TRIAL_END_KEYS = {"enabled", "delay_s"}
CONDITION_KEYS = {"condition_id", "selection", "snapshot"}
SELECTION_KEYS = {"visual", "audio", "tactile"}


def _object(value: Any, label: str) -> Mapping[str, Any]:
    if not isinstance(value, Mapping):
        raise ValueError(f"{label} must be a JSON object.")
    return value


def _exact_keys(value: Any, expected: set[str], label: str) -> Mapping[str, Any]:
    result = _object(value, label)
    actual = set(result)
    if actual != expected:
        missing = sorted(expected - actual)
        extra = sorted(actual - expected)
        details = []
        if missing:
            details.append("missing " + ", ".join(missing))
        if extra:
            details.append("unknown " + ", ".join(extra))
        raise ValueError(f"{label} has invalid keys ({'; '.join(details)}).")
    return result


def _boolean(value: Any, label: str) -> bool:
    if type(value) is not bool:
        raise ValueError(f"{label} must be a JSON boolean.")
    return value


def _number(value: Any, label: str, *, minimum: float | None = None, positive: bool = False) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValueError(f"{label} must be a finite JSON number.")
    result = float(value)
    if not math.isfinite(result):
        raise ValueError(f"{label} must be finite.")
    if minimum is not None and result < minimum:
        raise ValueError(f"{label} must be at least {minimum:g}.")
    if positive and result <= 0.0:
        raise ValueError(f"{label} must be greater than zero.")
    return result


def _choice(value: Any, allowed: tuple[str, ...] | list[str], label: str) -> str:
    if not isinstance(value, str) or value not in allowed:
        raise ValueError(f"Unsupported {label}: {value!r}.")
    return value


def _seed(value: Any) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise ValueError("scenario.random_seed must be a JSON integer.")
    if not 0 <= value <= MAX_RANDOM_SEED:
        raise ValueError(f"scenario.random_seed must be between 0 and {MAX_RANDOM_SEED}.")
    return value


def _duplicate_rejecting_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"Duplicate JSON key: {key!r}.")
        result[key] = value
    return result


def _reject_constant(value: str) -> None:
    raise ValueError(f"Non-standard JSON constant {value!r} is not supported.")


def decode_configuration(text: str) -> dict[str, Any]:
    """Decode JSON while rejecting duplicates and non-standard constants."""
    if not isinstance(text, str):
        raise ValueError("Experiment configuration text is required.")
    if text.startswith("\ufeff"):
        raise ValueError("Experiment configuration must be UTF-8 without a BOM.")
    try:
        value = json.loads(
            text,
            object_pairs_hook=_duplicate_rejecting_object,
            parse_constant=_reject_constant,
        )
    except RecursionError as exc:
        raise ValueError("Experiment configuration is nested too deeply.") from exc
    except json.JSONDecodeError as exc:
        raise ValueError(f"Experiment configuration JSON is malformed: {exc}.") from exc
    if not isinstance(value, dict):
        raise ValueError("Experiment configuration root must be a JSON object.")
    return value


def _resolve_center_z(record: Mapping[str, Any], ego_z: float, ego_speed: float, label: str) -> float:
    mode = record["placement_mode"]
    relation = record["relation"]
    value = record["placement_value"]
    traffic_speed = record["speed_mps"]
    if mode == "Absolute Z":
        return value
    if mode == "Gap":
        offset = value + VEHICLE_LENGTH_M
    else:
        closing = ego_speed - traffic_speed if relation == "front" else traffic_speed - ego_speed
        if closing <= 0.10:
            raise ValueError(f"{label} TTC is impossible because the vehicles are not closing.")
        offset = value * closing + VEHICLE_LENGTH_M
    return ego_z + offset if relation == "front" else ego_z - offset


def _validate_scenario_controls(raw: Any) -> dict[str, Any]:
    scenario = _exact_keys(raw, SCENARIO_KEYS, "scenario")
    if scenario["schema"] != SCENARIO_CONTROLS_SCHEMA:
        raise ValueError(f"Unsupported scenario controls schema: {scenario['schema']!r}.")
    random_seed = _seed(scenario["random_seed"])

    ego_raw = _exact_keys(scenario["ego"], EGO_KEYS, "scenario.ego")
    ego = {
        "start_z_m": _number(ego_raw["start_z_m"], "Ego Start Z"),
        "target_lane": _choice(ego_raw["target_lane"], LANES, "ego lane"),
        "target_speed_mps": _number(ego_raw["target_speed_mps"], "Ego target speed", minimum=0.0),
        "automated_on_run": _boolean(ego_raw["automated_on_run"], "Ego automated_on_run"),
        "lane_hold_enabled": _boolean(ego_raw["lane_hold_enabled"], "Ego lane_hold_enabled"),
    }

    traffic_raw = _object(scenario["traffic"], "scenario.traffic")
    actual_names = set(traffic_raw)
    expected_names = set(TRAFFIC_NAMES)
    if actual_names != expected_names:
        missing = sorted(expected_names - actual_names)
        extra = sorted(actual_names - expected_names)
        details = []
        if missing:
            details.append("missing " + ", ".join(missing))
        if extra:
            details.append("unknown " + ", ".join(extra))
        raise ValueError("scenario.traffic must contain the fixed six actors (" + "; ".join(details) + ").")
    traffic: dict[str, dict[str, Any]] = {}
    occupied: list[tuple[str, str, float]] = []
    for name in TRAFFIC_NAMES:
        item = _exact_keys(traffic_raw[name], TRAFFIC_KEYS, f"scenario.traffic.{name}")
        placement_mode = _choice(item["placement_mode"], PLACEMENT_MODES, f"{name} placement mode")
        placement_value = _number(item["placement_value"], f"{name} placement value")
        if placement_mode == "Gap" and placement_value < 0.0:
            raise ValueError(f"{name} Gap must be non-negative.")
        if placement_mode == "TTC" and placement_value <= 0.0:
            raise ValueError(f"{name} TTC must be greater than zero.")
        record = {
            "enabled": _boolean(item["enabled"], f"{name} enabled"),
            "lane": _choice(item["lane"], LANES, f"{name} lane"),
            "relation": _choice(item["relation"], RELATIONS, f"{name} relation"),
            "placement_mode": placement_mode,
            "placement_value": placement_value,
            "speed_mps": _number(item["speed_mps"], f"{name} speed", minimum=0.0),
        }
        center_z = _resolve_center_z(record, ego["start_z_m"], ego["target_speed_mps"], name)
        if record["enabled"]:
            for other_name, other_lane, other_z in occupied:
                if record["lane"] == other_lane and abs(center_z - other_z) < VEHICLE_LENGTH_M:
                    raise ValueError(f"{name} overlaps {other_name} at scenario start.")
            occupied.append((name, record["lane"], center_z))
        traffic[name] = record

    hazard_raw = _exact_keys(scenario["hazard"], HAZARD_KEYS, "scenario.hazard")
    hazard = {
        "enabled": _boolean(hazard_raw["enabled"], "Hazard enabled"),
        "trigger_type": _choice(hazard_raw["trigger_type"], TRIGGER_TYPES, "hazard trigger"),
        "trigger_value": _number(hazard_raw["trigger_value"], "Hazard trigger value", minimum=0.0),
        "target": _choice(hazard_raw["target"], list(TRAFFIC_NAMES), "hazard target"),
        "target_speed_mps": _number(hazard_raw["target_speed_mps"], "Hazard target speed", minimum=0.0),
        "rate_mps2": _number(hazard_raw["rate_mps2"], "Hazard change rate", positive=True),
    }
    tor_raw = _exact_keys(scenario["tor"], TOR_KEYS, "scenario.tor")
    tor = {
        "enabled": _boolean(tor_raw["enabled"], "TOR enabled"),
        "trigger_type": _choice(tor_raw["trigger_type"], TRIGGER_TYPES, "TOR trigger"),
        "trigger_value": _number(tor_raw["trigger_value"], "TOR trigger value", minimum=0.0),
        "release_automation": _boolean(tor_raw["release_automation"], "TOR release_automation"),
    }
    trial_end_raw = _exact_keys(scenario["trial_end"], TRIAL_END_KEYS, "scenario.trial_end")
    trial_end = {
        "enabled": _boolean(trial_end_raw["enabled"], "Trial end enabled"),
        "delay_s": _number(trial_end_raw["delay_s"], "Trial end delay", positive=True),
    }
    return {
        "schema": SCENARIO_CONTROLS_SCHEMA,
        "random_seed": random_seed,
        "ego": ego,
        "traffic": traffic,
        "hazard": hazard,
        "tor": tor,
        "trial_end": trial_end,
    }


def validate_configuration(raw: Any, *, condition_dir: str | Path) -> dict[str, Any]:
    """Return a detached, strict v1 envelope or fail without mutation."""
    root = _exact_keys(raw, ROOT_KEYS, "configuration")
    if (
        root["schema"] != SCHEMA
        or type(root["version"]) is not int
        or root["version"] != VERSION
    ):
        raise ValueError("Unsupported experiment configuration schema/version.")
    if root["simulator_version"] != SIMULATOR_VERSION:
        raise ValueError(f"Unsupported simulator version: {root['simulator_version']!r}.")
    if root["fixed_scene"] != FIXED_SCENE_NAME:
        raise ValueError(f"Unsupported fixed scene: {root['fixed_scene']!r}.")
    scenario = _validate_scenario_controls(root["scenario"])

    condition_raw = _exact_keys(root["condition"], CONDITION_KEYS, "condition")
    selection_raw = _exact_keys(condition_raw["selection"], SELECTION_KEYS, "condition.selection")
    selection = {
        name: _boolean(selection_raw[name], f"condition.selection.{name}")
        for name in ("visual", "audio", "tactile")
    }
    installed = resolve_saved_condition(
        selection["visual"], selection["audio"], selection["tactile"],
        condition_dir=condition_dir,
    )
    if condition_raw["condition_id"] != installed["condition_id"]:
        raise ValueError(
            f"Condition ID mismatch: expected {installed['condition_id']!r} for the selected modalities."
        )
    snapshot = _object(condition_raw["snapshot"], "condition.snapshot")
    if snapshot != installed:
        raise ValueError(
            "Condition snapshot does not exactly match the currently installed validated saved Condition."
        )
    return {
        "schema": SCHEMA,
        "version": VERSION,
        "simulator_version": SIMULATOR_VERSION,
        "fixed_scene": FIXED_SCENE_NAME,
        "scenario": scenario,
        "condition": {
            "condition_id": installed["condition_id"],
            "selection": selection,
            "snapshot": copy.deepcopy(installed),
        },
    }


def build_configuration(
    scenario: Mapping[str, Any], condition: Mapping[str, Any], *, condition_dir: str | Path
) -> dict[str, Any]:
    """Build and revalidate a complete envelope from current Task 15 drafts."""
    controls = extract_researcher_scenario_controls(scenario)
    signature = condition_signature(condition)
    installed = resolve_saved_condition(*signature, condition_dir=condition_dir)
    if dict(condition) != installed:
        raise ValueError("Selected Condition does not exactly match its installed saved Condition.")
    payload = {
        "schema": SCHEMA,
        "version": VERSION,
        "simulator_version": SIMULATOR_VERSION,
        "fixed_scene": FIXED_SCENE_NAME,
        "scenario": {"schema": SCENARIO_CONTROLS_SCHEMA, **controls},
        "condition": {
            "condition_id": installed["condition_id"],
            "selection": dict(zip(("visual", "audio", "tactile"), signature)),
            "snapshot": installed,
        },
    }
    return validate_configuration(payload, condition_dir=condition_dir)


def materialize_scenario(raw: Any, *, condition_dir: str | Path) -> dict[str, Any]:
    """Materialize only approved controls against built-in Task 15 defaults."""
    payload = validate_configuration(raw, condition_dir=condition_dir)
    controls = payload["scenario"]
    scenario = map_researcher_scenario(
        normalize_scenario(DEFAULTS),
        ego=controls["ego"],
        traffic=controls["traffic"],
        hazard=controls["hazard"],
        tor=controls["tor"],
        trial_end=controls["trial_end"],
    )
    scenario["random_seed"] = controls["random_seed"]
    return normalize_scenario(scenario)


def canonical_json(raw: Any, *, condition_dir: str | Path) -> str:
    payload = validate_configuration(raw, condition_dir=condition_dir)
    return json.dumps(
        payload, indent=2, sort_keys=True, ensure_ascii=False, allow_nan=False
    ) + "\n"


def local_json_path(value: str | Path, *, append_missing: bool = False) -> Path:
    text = str(value).strip()
    if not text:
        raise ValueError("Choose a configuration file name.")
    if "://" in text or text.lower().startswith(("omniverse:", "http:", "https:")):
        raise ValueError("Only local configuration files are supported.")
    path = Path(text).expanduser()
    if append_missing and not path.suffix:
        path = path.with_suffix(".json")
    if path.suffix.lower() != ".json":
        raise ValueError("Experiment configuration files must use the .json extension.")
    return path.resolve(strict=False)


def load_configuration(path: str | Path, *, condition_dir: str | Path) -> dict[str, Any]:
    source = local_json_path(path)
    if source.is_dir():
        raise ValueError("Choose a JSON configuration file, not a directory.")
    try:
        size = source.stat().st_size
        if size > MAX_CONFIGURATION_BYTES:
            raise ValueError("Experiment configuration file is too large.")
        text = source.read_text(encoding="utf-8")
    except FileNotFoundError as exc:
        raise ValueError(f"Experiment configuration file is missing: {source}") from exc
    except (OSError, UnicodeError) as exc:
        raise ValueError(f"Experiment configuration file cannot be read: {source}: {exc}") from exc
    return validate_configuration(decode_configuration(text), condition_dir=condition_dir)


def _flush_and_sync(handle: Any) -> None:
    handle.flush()
    try:
        os.fsync(handle.fileno())
    except OSError:
        pass


def save_configuration(
    path: str | Path, raw: Any, *, condition_dir: str | Path
) -> Path:
    """Atomically replace one explicitly associated configuration path."""
    target = local_json_path(path)
    text = canonical_json(raw, condition_dir=condition_dir)
    if not target.parent.is_dir():
        raise ValueError(f"Configuration folder does not exist: {target.parent}")
    temp_path: Path | None = None
    try:
        fd, temp_name = tempfile.mkstemp(prefix=f".{target.name}.", suffix=".tmp", dir=target.parent)
        temp_path = Path(temp_name)
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(text)
            _flush_and_sync(handle)
        os.replace(temp_path, target)
        temp_path = None
        return target
    except OSError as exc:
        raise ValueError(f"Experiment configuration could not be saved: {target}: {exc}") from exc
    finally:
        if temp_path is not None:
            try:
                temp_path.unlink()
            except FileNotFoundError:
                pass


def save_configuration_as(
    path: str | Path, raw: Any, *, condition_dir: str | Path
) -> Path:
    """Exclusively create a new configuration without overwriting anything."""
    target = local_json_path(path, append_missing=True)
    text = canonical_json(raw, condition_dir=condition_dir)
    if not target.parent.is_dir():
        raise ValueError(f"Configuration folder does not exist: {target.parent}")
    created = False
    try:
        with target.open("x", encoding="utf-8", newline="\n") as handle:
            created = True
            handle.write(text)
            _flush_and_sync(handle)
        return target
    except FileExistsError as exc:
        raise ValueError(f"Configuration already exists; choose a new name: {target}") from exc
    except OSError as exc:
        if created:
            try:
                target.unlink()
            except FileNotFoundError:
                pass
        raise ValueError(f"Experiment configuration could not be created: {target}: {exc}") from exc


__all__ = [
    "SCHEMA", "SCENARIO_CONTROLS_SCHEMA", "VERSION", "SIMULATOR_VERSION",
    "build_configuration", "canonical_json", "decode_configuration",
    "load_configuration", "local_json_path", "materialize_scenario",
    "save_configuration", "save_configuration_as", "validate_configuration",
]
