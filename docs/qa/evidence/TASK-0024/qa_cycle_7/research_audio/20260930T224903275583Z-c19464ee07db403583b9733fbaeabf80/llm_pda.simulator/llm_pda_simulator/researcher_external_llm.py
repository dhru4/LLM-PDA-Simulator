"""Pure researcher-facing binding for the external LLM integration.

Presentation labels live here; DataSourceRegistry remains inventory authority
and Condition fields remain disclosure/influence authority.
"""
from __future__ import annotations

import copy
import json
import math
from typing import Any, Iterable, Mapping, Sequence

from .condition_model import normalize_condition
from .external_llm_connector import CONFIG_SCHEMA, parse_provider_config
from .external_llm_contracts import DataSourceDescriptor
from .external_llm_sources import (
    SELECTION_EXTENSION_KEY, SourceSelection, parse_selection, selection_to_dict,
)


EXTERNAL_PROVIDER_ID = "external_llm"
EXTERNAL_CONNECTOR_ID = "json-http-v1"
EXTERNAL_CREDENTIAL_REF = "env:LLM_PDA_EXTERNAL_API_KEY"
DEFAULT_MAX_REQUEST_BYTES = 65_536
DEFAULT_MAX_RESPONSE_BYTES = 65_536
SETTINGS_KEYS = frozenset({
    "enabled", "endpoint", "model", "timeout_s", "minimum_interval_s",
})

SOURCE_LABELS = {
    "sim.ego.v1": "Ego Vehicle",
    "sim.front_vehicle.v1": "Front Vehicle / Perception",
    "sim.automation.v1": "Automation",
    "sim.takeover.v1": "Takeover",
    "sim.road.v1": "Road",
    "sim.lane_context.v1": "Lane Context",
}
FIELD_LABELS = {
    "lane": "Lane", "x_m": "Lateral position (m)",
    "z_m": "Longitudinal position (m)", "heading_deg": "Heading (deg)",
    "speed_mps": "Speed (m/s)",
    "longitudinal_speed_mps": "Longitudinal speed (m/s)",
    "lateral_speed_mps": "Lateral speed (m/s)",
    "motion_valid": "Motion measurement valid", "available": "Vehicle available",
    "vehicle_id": "Vehicle identifier",
    "relative_longitudinal_position_m": "Relative longitudinal position (m)",
    "gap_m": "Gap distance (m)", "closing_speed_mps": "Closing speed (m/s)",
    "ttc_s": "Time to collision (s)", "active": "Automation active",
    "authority_source": "Control authority source",
    "authority_epoch": "Control authority sequence", "runtime_mode": "Runtime mode",
    "trial_state": "Trial state", "last_event": "Last event",
    "events_fired": "Events fired", "status": "Road status",
    "distance_to_end_m": "Distance to road end (m)",
}
_FORBIDDEN_VIEW_KEYS = frozenset({
    "authorization", "headers", "credential", "credential_ref", "api_key",
    "password", "secret", "token", "trial_token", "provider_id",
    "connector_id", "config_digest", "condition_digest", "selection_digest", "epoch",
})


def _humanize(value: str) -> str:
    text = str(value).strip()
    if text.startswith("sim."):
        text = text[4:]
    if text.endswith(".v1"):
        text = text[:-3]
    return " ".join(
        part.capitalize() for part in text.replace(".", "_").split("_") if part
    )


def source_label(source_id: str) -> str:
    return SOURCE_LABELS.get(str(source_id), _humanize(source_id) or "Data Source")


def field_label(field_id: str) -> str:
    value = str(field_id)
    if value in FIELD_LABELS:
        return FIELD_LABELS[value]
    for lane in ("left", "center", "right"):
        prefix = lane + "_"
        if value.startswith(prefix):
            return f"{lane.capitalize()} - {field_label(value[len(prefix):])}"
    for relation in ("front", "rear"):
        prefix = relation + "_"
        if value.startswith(prefix):
            return f"{relation.capitalize()} {field_label(value[len(prefix):]).lower()}"
    return _humanize(value) or value


def _descriptor_tuple(
    descriptors: Iterable[DataSourceDescriptor],
) -> tuple[DataSourceDescriptor, ...]:
    result = tuple(descriptors)
    seen = set()
    for descriptor in result:
        if not isinstance(descriptor, DataSourceDescriptor):
            raise ValueError("External data-source descriptors are invalid.")
        if descriptor.source_id in seen:
            raise ValueError(f"Duplicate data-source descriptor: {descriptor.source_id!r}.")
        seen.add(descriptor.source_id)
    return tuple(sorted(result, key=lambda item: item.source_id))


def descriptor_groups(
    descriptors: Iterable[DataSourceDescriptor],
    selected_fields: Iterable[str] = (),
) -> tuple[dict[str, Any], ...]:
    selected = {str(value) for value in selected_fields}
    groups = []
    for descriptor in _descriptor_tuple(descriptors):
        fields = []
        for field_id in descriptor.fields:
            key = f"{descriptor.source_id}.{field_id}"
            fields.append({
                "key": key, "field_id": field_id, "label": field_label(field_id),
                "selected": key in selected,
            })
        groups.append({
            "source_id": descriptor.source_id, "schema": descriptor.schema,
            "label": source_label(descriptor.source_id), "fields": tuple(fields),
        })
    return tuple(groups)


def normalize_selected_fields(
    descriptors: Iterable[DataSourceDescriptor], selected_fields: Iterable[str],
) -> tuple[SourceSelection, ...]:
    inventory = {
        descriptor.source_id: set(descriptor.fields)
        for descriptor in _descriptor_tuple(descriptors)
    }
    grouped: dict[str, set[str]] = {}
    for raw in selected_fields:
        key = str(raw).strip()
        matches = [
            source_id for source_id in inventory if key.startswith(source_id + ".")
        ]
        if len(matches) != 1:
            raise ValueError(f"Unknown selected external field: {key!r}.")
        source_id = matches[0]
        field_id = key[len(source_id) + 1:]
        if field_id not in inventory[source_id]:
            raise ValueError(f"Unknown selected external field: {key!r}.")
        grouped.setdefault(source_id, set()).add(field_id)
    return tuple(
        SourceSelection(source_id, tuple(sorted(fields)))
        for source_id, fields in sorted(grouped.items()) if fields
    )


def selection_extension(
    descriptors: Iterable[DataSourceDescriptor], selected_fields: Iterable[str],
) -> dict[str, Any]:
    selection = normalize_selected_fields(descriptors, selected_fields)
    if not selection:
        raise ValueError("Select at least one data field for the external LLM.")
    return selection_to_dict(selection)


def selected_fields_from_condition(condition: Mapping[str, Any]) -> tuple[str, ...]:
    extensions = condition.get("extensions")
    if not isinstance(extensions, Mapping) or SELECTION_EXTENSION_KEY not in extensions:
        return ()
    return tuple(
        f"{item.source_id}.{field_id}"
        for item in parse_selection(extensions) for field_id in item.fields
    )


def validate_settings(raw: Mapping[str, Any]) -> dict[str, Any]:
    if not isinstance(raw, Mapping) or set(raw) != SETTINGS_KEYS:
        raise ValueError("External LLM settings contain invalid keys.")
    if type(raw.get("enabled")) is not bool:
        raise ValueError("External LLM enabled must be a boolean.")
    endpoint = str(raw.get("endpoint", "")).strip()
    model = str(raw.get("model", "")).strip()
    try:
        timeout_s = float(raw.get("timeout_s"))
        minimum_interval_s = float(raw.get("minimum_interval_s"))
    except (TypeError, ValueError, OverflowError) as exc:
        raise ValueError("External LLM timeout and request interval must be numeric.") from exc
    if not math.isfinite(timeout_s) or not math.isfinite(minimum_interval_s):
        raise ValueError("External LLM timeout and request interval must be finite.")
    enabled = bool(raw["enabled"])
    if enabled or endpoint or model:
        if not endpoint:
            raise ValueError("External LLM endpoint is required when configured.")
        if not model:
            raise ValueError(
                "External LLM model / deployment name is required when configured."
            )
        parse_provider_config({
            "schema": CONFIG_SCHEMA, "provider_id": EXTERNAL_PROVIDER_ID,
            "connector_id": EXTERNAL_CONNECTOR_ID, "endpoint": endpoint,
            "model": model, "timeout_s": timeout_s,
            "minimum_interval_s": minimum_interval_s,
            "max_request_bytes": DEFAULT_MAX_REQUEST_BYTES,
            "max_response_bytes": DEFAULT_MAX_RESPONSE_BYTES,
            "credential_ref": EXTERNAL_CREDENTIAL_REF,
        })
    else:
        if not (0.05 <= timeout_s <= 30.0):
            raise ValueError("External LLM timeout must be between 0.05 and 30 seconds.")
        if not (0.001 <= minimum_interval_s <= 3600.0):
            raise ValueError(
                "Minimum request interval must be between 0.001 and 3600 seconds."
            )
    return {
        "enabled": enabled, "endpoint": endpoint, "model": model,
        "timeout_s": timeout_s, "minimum_interval_s": minimum_interval_s,
    }


def build_provider_config(settings: Mapping[str, Any]) -> dict[str, Any]:
    values = validate_settings(settings)
    if not values["enabled"]:
        raise ValueError("External LLM is not enabled.")
    return {
        "schema": CONFIG_SCHEMA, "provider_id": EXTERNAL_PROVIDER_ID,
        "connector_id": EXTERNAL_CONNECTOR_ID, "endpoint": values["endpoint"],
        "model": values["model"], "timeout_s": values["timeout_s"],
        "minimum_interval_s": values["minimum_interval_s"],
        "max_request_bytes": DEFAULT_MAX_REQUEST_BYTES,
        "max_response_bytes": DEFAULT_MAX_RESPONSE_BYTES,
        "credential_ref": EXTERNAL_CREDENTIAL_REF,
    }


def apply_condition_controls(
    base_condition: Mapping[str, Any], *,
    descriptors: Iterable[DataSourceDescriptor], selected_fields: Iterable[str],
    personalize_message: bool, personalize_delivery: bool,
) -> dict[str, Any]:
    condition = normalize_condition(dict(base_condition))
    delivery = bool(personalize_delivery)
    message = bool(personalize_message)
    selected = tuple(selected_fields)
    extensions = copy.deepcopy(condition.get("extensions") or {})
    if selected:
        extensions[SELECTION_EXTENSION_KEY] = selection_extension(descriptors, selected)
    else:
        extensions.pop(SELECTION_EXTENSION_KEY, None)
    if (delivery or message) and not selected:
        raise ValueError(
            "Choose data fields before authorizing the LLM to influence warnings."
        )
    condition["extensions"] = extensions
    condition["decision"] = {
        "provider_id": EXTERNAL_PROVIDER_ID if (delivery or message) else "fixed",
        "personalize_delivery": delivery, "personalize_message": message,
    }
    return normalize_condition(condition)


def validate_start_configuration(
    settings: Mapping[str, Any], *, selected_fields: Sequence[str],
    personalize_message: bool, personalize_delivery: bool,
) -> dict[str, Any]:
    values = validate_settings(settings)
    if values["enabled"] and not (personalize_message or personalize_delivery):
        raise ValueError(
            "External LLM is enabled, but no LLM Role / Warning Authorization "
            "is selected. Select message personalization, warning modality, or both."
        )
    if (personalize_message or personalize_delivery) and not selected_fields:
        raise ValueError("Select at least one field under Data sent to LLM.")
    return values


def readiness_view(enabled: bool, readiness: Mapping[str, Any] | None) -> dict[str, str]:
    if not enabled:
        return {
            "state": "not_configured", "label": "Not Configured",
            "detail": "External LLM is disabled; no endpoint was contacted.",
        }
    status = str((readiness or {}).get("status", "failed"))
    if status == "ready":
        return {
            "state": "ready", "label": "Ready",
            "detail": (
                "Ready - configuration, credential, and worker checks passed. "
                "The endpoint is contacted only on the first authorized TOR."
            ),
        }
    reason = str((readiness or {}).get("reason", "readiness_failed"))
    safe_reason = reason if reason in {
        "credential_unavailable", "worker_unavailable", "provider_unavailable",
    } else "readiness_failed"
    return {
        "state": "error", "label": "Error",
        "detail": f"Readiness preflight failed: {safe_reason}. No endpoint was contacted.",
    }


def _redact(value: Any) -> Any:
    if isinstance(value, Mapping):
        return {
            str(key): _redact(item) for key, item in value.items()
            if str(key).lower() not in _FORBIDDEN_VIEW_KEYS
            and not any(marker in str(key).lower() for marker in (
                "credential", "password", "secret", "api_key", "header",
            ))
        }
    if isinstance(value, (list, tuple)):
        return [_redact(item) for item in value]
    return copy.deepcopy(value)


def redacted_monitor(snapshot: Mapping[str, Any] | None) -> dict[str, Any]:
    if not isinstance(snapshot, Mapping):
        return {
            "enabled": False, "readiness": {"status": "not_configured"},
            "last_request": None, "last_result": None,
        }
    result = _redact(snapshot)
    return {
        "enabled": bool(result.get("enabled", False)),
        "readiness": copy.deepcopy(
            result.get("readiness") or {"status": "unavailable"}
        ),
        "last_request": copy.deepcopy(result.get("last_request")),
        "last_result": copy.deepcopy(result.get("last_result")),
    }


def format_monitor(snapshot: Mapping[str, Any] | None) -> str:
    view = redacted_monitor(snapshot)
    readiness = str(view["readiness"].get("status", "unavailable"))
    request = view.get("last_request")
    result = view.get("last_result")
    request_text = "none"
    if isinstance(request, Mapping):
        request_text = (
            f"sequence {request.get('sequence', '--')}, "
            f"correlation {request.get('correlation_id', '--')}"
        )
    result_text = "none"
    if isinstance(result, Mapping):
        result_text = str(result.get("status", "unavailable"))
        if result.get("latency_ms") is not None:
            result_text += f", {result['latency_ms']} ms"
        code = result.get("validation_code") or result.get("error_category")
        if code:
            result_text += f", {code}"
    return (
        f"Enabled: {'yes' if view['enabled'] else 'no'} | Readiness: {readiness}\n"
        f"Last request: {request_text}\nLast response / result: {result_text}"
    )


def detail_json(value: Any) -> str:
    if value is None:
        return "No retained detail."
    return json.dumps(_redact(value), indent=2, sort_keys=True, ensure_ascii=False)


class ResearcherExternalLLMBinding:
    """Small pure view-model around one registry descriptor inventory."""

    def __init__(self, descriptors: Iterable[DataSourceDescriptor]) -> None:
        self.descriptors = _descriptor_tuple(descriptors)

    def groups(self, selected_fields: Iterable[str] = ()) -> tuple[dict[str, Any], ...]:
        return descriptor_groups(self.descriptors, selected_fields)

    def apply_condition(
        self, base_condition: Mapping[str, Any], *, selected_fields: Iterable[str],
        personalize_message: bool, personalize_delivery: bool,
    ) -> dict[str, Any]:
        return apply_condition_controls(
            base_condition, descriptors=self.descriptors,
            selected_fields=selected_fields,
            personalize_message=personalize_message,
            personalize_delivery=personalize_delivery,
        )

    def provider_config(self, settings: Mapping[str, Any]) -> dict[str, Any]:
        return build_provider_config(settings)


__all__ = [
    "ResearcherExternalLLMBinding", "SETTINGS_KEYS", "apply_condition_controls",
    "build_provider_config", "descriptor_groups", "detail_json", "field_label",
    "format_monitor", "normalize_selected_fields", "readiness_view",
    "redacted_monitor", "selected_fields_from_condition", "selection_extension",
    "source_label", "validate_settings", "validate_start_configuration",
]
