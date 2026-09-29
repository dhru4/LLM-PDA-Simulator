"""Small, versioned, immutable inputs assigned before a trial.

These labels are supplied by an operator. They are never inferred from sensors.
"""
from __future__ import annotations

import copy
from dataclasses import dataclass
import math
import re
from typing import Any, Mapping

from .external_llm_contracts import canonical_digest, canonical_json_bytes
from .scenario_model import TRAFFIC_PATHS


PERSONALIZATION_SCHEMA = "llm_pda_personalization_context_v1"
SCENARIO_PREPARATION_SCHEMA = "llm_pda_scenario_preparation_v1"
_TOKEN = re.compile(r"[A-Za-z][A-Za-z0-9_.-]{0,63}\Z", re.ASCII)
_ENUMS = {
    "visual_availability": frozenset(("available", "limited", "unavailable", "unspecified")),
    "auditory_availability": frozenset(("available", "limited", "unavailable", "unspecified")),
    "preferred_modality": frozenset(("visual", "auditory", "tactile", "none", "unspecified")),
    "workload_category": frozenset(("low", "medium", "high", "unspecified")),
    "driving_familiarity": frozenset(("none", "basic", "experienced", "unspecified")),
    "automation_familiarity": frozenset(("none", "basic", "experienced", "unspecified")),
}
PERSONALIZATION_FIELDS = (
    "schema", "profile_category_id", "visual_availability", "auditory_availability",
    "preferred_modality", "workload_category", "driving_familiarity",
    "automation_familiarity", "personalization_rule_version", "digest",
)
SCENARIO_PREPARATION_FIELDS = (
    "schema", "scenario_schema", "scenario_name", "scenario_digest", "random_seed",
    "planned_hazards", "digest",
)


@dataclass(frozen=True)
class FrozenPreparation:
    _canonical_bytes: bytes
    digest: str

    @classmethod
    def create(cls, values: Mapping[str, Any]) -> "FrozenPreparation":
        payload = canonical_json_bytes(values)
        return cls(payload, canonical_digest(values))

    def values(self) -> dict[str, Any]:
        import json
        return json.loads(self._canonical_bytes)

    def audit(self) -> dict[str, Any]:
        return {"digest": self.digest, "values": self.values()}

    def source_values(self) -> dict[str, Any]:
        result = self.values()
        result["digest"] = self.digest
        return result


def load_personalization_context(raw: Mapping[str, Any]) -> FrozenPreparation:
    if not isinstance(raw, Mapping):
        raise ValueError("Personalization context must be an object.")
    allowed = {"schema", "profile_category_id", "personalization_rule_version", *_ENUMS}
    if set(raw) - allowed or set(raw) & {"participant_id", "session_id"}:
        raise ValueError("Personalization context contains unapproved fields.")
    if raw.get("schema") != PERSONALIZATION_SCHEMA:
        raise ValueError("Unsupported personalization context schema.")
    for key in ("profile_category_id", "personalization_rule_version"):
        if key in raw and (not isinstance(raw[key], str) or not _TOKEN.fullmatch(raw[key])):
            raise ValueError(f"{key} must be a short ASCII category token.")
    if "profile_category_id" not in raw:
        raise ValueError("Profile category ID is required.")
    for key, choices in _ENUMS.items():
        if key in raw and (not isinstance(raw[key], str) or raw[key] not in choices):
            raise ValueError(f"Unsupported {key} category.")
    return FrozenPreparation.create(dict(raw))


def project_scenario_preparation(scenario: Mapping[str, Any]) -> FrozenPreparation:
    """Project only approved pretrial facts from an already validated normalized scenario."""
    if not isinstance(scenario, Mapping) or scenario.get("schema") != "llm_pda_scenario_v2":
        raise ValueError("A normalized v2 scenario is required.")
    full = copy.deepcopy(dict(scenario))
    scenario_digest = canonical_digest(full)
    seed = full.get("random_seed")
    hazards = []
    for event in full.get("events", []):
        if not isinstance(event, Mapping) or event.get("enabled") is not True:
            continue
        action = event.get("action")
        trigger = event.get("trigger")
        if not isinstance(action, Mapping) or action.get("type") != "traffic_speed_change":
            continue
        if not isinstance(trigger, Mapping) or action.get("target") not in TRAFFIC_PATHS:
            raise ValueError("Invalid planned hazard target or trigger.")
        trigger_type = trigger.get("type")
        if trigger_type not in ("time", "front_ttc_below", "after_event"):
            raise ValueError("Unsupported planned hazard trigger.")
        number = float(trigger.get("value"))
        speed = float(action.get("target_speed_mps"))
        if not all(math.isfinite(value) and 0 <= value <= 10000 for value in (number, speed)):
            raise ValueError("Planned hazard values must be finite and bounded.")
        hazards.append({
            "action_type": "traffic_speed_change", "target": action["target"],
            "trigger_type": trigger_type, "trigger_value": number,
            "target_speed_mps": speed,
        })
    if len(hazards) > 64:
        raise ValueError("Too many planned hazards for preparation context.")
    result = {
        "schema": SCENARIO_PREPARATION_SCHEMA,
        "scenario_schema": full["schema"],
        "scenario_digest": scenario_digest,
        "planned_hazards": hazards,
    }
    if type(seed) is int:
        result["random_seed"] = seed
    name = full.get("scenario_name")
    if isinstance(name, str) and _TOKEN.fullmatch(name):
        result["scenario_name"] = name
    return FrozenPreparation.create(result)
