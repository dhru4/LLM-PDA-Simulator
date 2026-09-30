"""Deterministic source registry and adapters for selected read-only state."""
from __future__ import annotations

import copy
from dataclasses import dataclass
from typing import Any, Mapping

from .external_llm_contracts import (
    DataSourceDescriptor,
    LLMRequestV1,
    ObservationContext,
    ObservationSample,
    SELECTION_SCHEMA,
    canonical_digest,
)
from .personalization_context import (
    PERSONALIZATION_FIELDS, PERSONALIZATION_SCHEMA,
    SCENARIO_PREPARATION_FIELDS, SCENARIO_PREPARATION_SCHEMA,
)


SELECTION_EXTENSION_KEY = "llm_pda.external_context_v1"


@dataclass(frozen=True)
class SourceSelection:
    source_id: str
    fields: tuple[str, ...]


def parse_selection(extensions: Mapping[str, Any]) -> tuple[SourceSelection, ...]:
    raw = extensions.get(SELECTION_EXTENSION_KEY)
    if not isinstance(raw, Mapping):
        raise ValueError(f"Condition extension {SELECTION_EXTENSION_KEY!r} is required.")
    if set(raw) != {"schema", "sources"} or raw.get("schema") != SELECTION_SCHEMA:
        raise ValueError("External context selection must use the exact v1 schema.")
    sources = raw.get("sources")
    if not isinstance(sources, list) or not sources:
        raise ValueError("External context selection requires a non-empty sources list.")
    result = []
    seen = set()
    for item in sources:
        if not isinstance(item, Mapping) or set(item) != {"source_id", "fields"}:
            raise ValueError("Each source selection requires exactly source_id and fields.")
        source_id = str(item.get("source_id", "")).strip()
        fields = item.get("fields")
        if not source_id or not isinstance(fields, list) or not fields:
            raise ValueError("Selected source ID and fields must be non-empty.")
        normalized = tuple(str(value).strip() for value in fields)
        if any(not value for value in normalized) or len(set(normalized)) != len(normalized):
            raise ValueError(f"Selected fields for {source_id!r} must be unique names.")
        if source_id in seen:
            raise ValueError(f"Duplicate selected source ID: {source_id!r}.")
        seen.add(source_id)
        result.append(SourceSelection(source_id, tuple(sorted(normalized))))
    return tuple(sorted(result, key=lambda item: item.source_id))


def selection_to_dict(selection: tuple[SourceSelection, ...]) -> dict[str, Any]:
    return {
        "schema": SELECTION_SCHEMA,
        "sources": [
            {"source_id": item.source_id, "fields": list(item.fields)}
            for item in sorted(selection, key=lambda entry: entry.source_id)
        ],
    }


def selection_digest(selection: tuple[SourceSelection, ...]) -> str:
    return canonical_digest(selection_to_dict(selection))


class DataSourceRegistry:
    def __init__(self) -> None:
        self._sources = {}

    def register(self, source) -> None:
        descriptor = getattr(source, "descriptor", None)
        if not isinstance(descriptor, DataSourceDescriptor) or not callable(
            getattr(source, "collect", None)
        ):
            raise ValueError("Source must expose a DataSourceDescriptor and collect().")
        if descriptor.source_id in self._sources:
            raise ValueError(f"Duplicate data source ID: {descriptor.source_id!r}.")
        self._sources[descriptor.source_id] = source

    def descriptors(self) -> tuple[DataSourceDescriptor, ...]:
        return tuple(
            self._sources[source_id].descriptor for source_id in sorted(self._sources)
        )

    def validate_selection(self, selection: tuple[SourceSelection, ...]) -> None:
        for item in selection:
            source = self._sources.get(item.source_id)
            if source is None:
                raise ValueError(f"Unknown selected source ID: {item.source_id!r}.")
            unknown = sorted(set(item.fields).difference(source.descriptor.fields))
            if unknown:
                raise ValueError(
                    f"Unknown fields for {item.source_id!r}: " + ", ".join(unknown)
                )

    def collect(
        self, context: ObservationContext, selection: tuple[SourceSelection, ...]
    ) -> dict[str, ObservationSample]:
        self.validate_selection(selection)
        result = {}
        for item in sorted(selection, key=lambda entry: entry.source_id):
            source = self._sources[item.source_id]
            sample = source.collect(context)
            if not isinstance(sample, ObservationSample):
                raise ValueError(f"Source {item.source_id!r} returned an invalid sample.")
            if sample.source_id != item.source_id or sample.schema != source.descriptor.schema:
                raise ValueError(f"Source {item.source_id!r} returned mismatched identity.")
            result[item.source_id] = sample.selected(item.fields)
        return result


class _SnapshotSource:
    descriptor: DataSourceDescriptor

    @staticmethod
    def _sample(descriptor, context, values):
        return ObservationSample.create(
            descriptor, context.simulation_time_s, context.live_state_sequence, values
        )


class PersonalizationSource:
    descriptor = DataSourceDescriptor(
        "prep.personalization.v1", PERSONALIZATION_SCHEMA, PERSONALIZATION_FIELDS
    )

    def collect(self, context):
        values = context.personalization
        if values is None:
            raise ValueError("Selected personalization source is unavailable.")
        return ObservationSample.create(self.descriptor, 0.0, 0, values)


class ScenarioPreparationSource:
    descriptor = DataSourceDescriptor(
        "prep.scenario.v1", SCENARIO_PREPARATION_SCHEMA, SCENARIO_PREPARATION_FIELDS
    )

    def collect(self, context):
        values = context.scenario_preparation
        if values is None:
            raise ValueError("Selected scenario preparation source is unavailable.")
        return ObservationSample.create(self.descriptor, 0.0, 0, values)


class EgoSource(_SnapshotSource):
    descriptor = DataSourceDescriptor("sim.ego.v1", "llm_pda_observation_ego_v1", (
        "lane", "x_m", "z_m", "heading_deg", "speed_mps",
        "longitudinal_speed_mps", "lateral_speed_mps", "motion_valid",
    ))

    def collect(self, context):
        ego = context.perception.get("ego")
        if not isinstance(ego, Mapping) or not isinstance(ego.get("position_m"), Mapping):
            raise ValueError("Selected ego source is unavailable.")
        position = ego["position_m"]
        values = {
            "lane": ego.get("lane"), "x_m": position.get("x"), "z_m": position.get("z"),
            "heading_deg": ego.get("heading_deg"), "speed_mps": ego.get("speed_mps"),
            "longitudinal_speed_mps": ego.get("longitudinal_speed_mps"),
            "lateral_speed_mps": ego.get("lateral_speed_mps"),
            "motion_valid": ego.get("motion_valid"),
        }
        if any(value is None for key, value in values.items() if key != "lane"):
            raise ValueError("Selected ego source is malformed.")
        return self._sample(self.descriptor, context, values)


class FrontVehicleSource(_SnapshotSource):
    descriptor = DataSourceDescriptor("sim.front_vehicle.v1", "llm_pda_observation_front_vehicle_v1", (
        "available", "vehicle_id", "lane", "relative_longitudinal_position_m",
        "gap_m", "speed_mps", "closing_speed_mps", "ttc_s", "motion_valid",
    ))

    def collect(self, context):
        perception = context.perception
        if "primary_front_hazard" not in perception:
            raise ValueError("Selected front-vehicle source is unavailable.")
        hazard = perception.get("primary_front_hazard")
        if hazard is None:
            values = {name: None for name in self.descriptor.fields}
            values["available"] = False
            return self._sample(self.descriptor, context, values)
        if not isinstance(hazard, Mapping):
            raise ValueError("Selected front-vehicle source is malformed.")
        traffic = perception.get("traffic")
        if not isinstance(traffic, list):
            raise ValueError("Selected front-vehicle traffic snapshot is unavailable.")
        match = next((item for item in traffic if isinstance(item, Mapping)
                      and item.get("id") == hazard.get("vehicle_id")), None)
        if match is None:
            raise ValueError("Primary front vehicle is missing from the traffic snapshot.")
        values = {
            "available": True, "vehicle_id": hazard.get("vehicle_id"),
            "lane": hazard.get("lane"),
            "relative_longitudinal_position_m": match.get("relative_longitudinal_position_m"),
            "gap_m": hazard.get("gap_m"), "speed_mps": match.get("speed_mps"),
            "closing_speed_mps": hazard.get("closing_speed_mps"),
            "ttc_s": hazard.get("ttc_s"), "motion_valid": match.get("motion_valid"),
        }
        required = ("vehicle_id", "lane", "relative_longitudinal_position_m", "gap_m",
                    "speed_mps", "motion_valid")
        if any(values[name] is None for name in required):
            raise ValueError("Selected front-vehicle source is malformed.")
        return self._sample(self.descriptor, context, values)


class AutomationSource(_SnapshotSource):
    descriptor = DataSourceDescriptor("sim.automation.v1", "llm_pda_observation_automation_v1", (
        "active", "authority_source", "authority_epoch", "runtime_mode",
    ))

    def collect(self, context):
        data = context.automation
        values = {
            "active": data.get("active"), "authority_source": data.get("authority_source"),
            "authority_epoch": data.get("authority_epoch"),
            "runtime_mode": context.runtime.get("runtime_mode"),
        }
        if any(value is None for value in values.values()):
            raise ValueError("Selected automation source is unavailable.")
        return self._sample(self.descriptor, context, values)


class TakeoverSource(_SnapshotSource):
    descriptor = DataSourceDescriptor("sim.takeover.v1", "llm_pda_observation_takeover_v1", (
        "trial_state", "last_event", "events_fired",
    ))

    def collect(self, context):
        data = context.trial
        if "state" not in data or "events_fired" not in data:
            raise ValueError("Selected takeover source is unavailable.")
        values = {
            "trial_state": data.get("state"), "last_event": data.get("last_event"),
            "events_fired": list(data.get("events_fired") or []),
        }
        return self._sample(self.descriptor, context, values)


class RoadSource(_SnapshotSource):
    descriptor = DataSourceDescriptor("sim.road.v1", "llm_pda_observation_road_v1", (
        "status", "distance_to_end_m",
    ))

    def collect(self, context):
        road = context.perception.get("road")
        if not isinstance(road, Mapping) or road.get("status") is None or road.get("distance_to_end_m") is None:
            raise ValueError("Selected road source is unavailable.")
        return self._sample(self.descriptor, context, {
            "status": road["status"], "distance_to_end_m": road["distance_to_end_m"],
        })


_LANE_FIELDS = tuple(
    f"{lane}_{relation}_{metric}"
    for lane in ("left", "center", "right")
    for relation in ("front", "rear")
    for metric in ("gap_m", "closing_speed_mps", "ttc_s")
)


class LaneContextSource(_SnapshotSource):
    descriptor = DataSourceDescriptor(
        "sim.lane_context.v1", "llm_pda_observation_lane_context_v1", _LANE_FIELDS
    )

    def collect(self, context):
        lane_context = context.perception.get("lane_context")
        if not isinstance(lane_context, Mapping):
            raise ValueError("Selected lane-context source is unavailable.")
        values = {}
        for lane in ("left", "center", "right"):
            data = lane_context.get(lane)
            if not isinstance(data, Mapping):
                raise ValueError(f"Selected lane context {lane!r} is unavailable.")
            for relation in ("front", "rear"):
                for metric in ("gap_m", "closing_speed_mps", "ttc_s"):
                    source_key = f"{relation}_{metric}"
                    if source_key not in data:
                        raise ValueError(f"Selected lane context field {lane}.{source_key} is unavailable.")
                    values[f"{lane}_{source_key}"] = data[source_key]
        return self._sample(self.descriptor, context, values)


def default_registry() -> DataSourceRegistry:
    registry = DataSourceRegistry()
    for source in (
        EgoSource(), FrontVehicleSource(), AutomationSource(), TakeoverSource(),
        RoadSource(), LaneContextSource(),
        PersonalizationSource(), ScenarioPreparationSource(),
    ):
        registry.register(source)
    return registry


def build_request(
    *, metadata: Mapping[str, Any], base_plan: Mapping[str, Any], scopes: Mapping[str, bool],
    samples: Mapping[str, ObservationSample],
) -> LLMRequestV1:
    decision_context = {
        "base_warning": {
            "enabled": bool(base_plan.get("enabled", False)),
            "message": copy.deepcopy(base_plan.get("message", {})),
            "modalities": copy.deepcopy(base_plan.get("modalities", {})),
        },
        "authorized_scopes": {
            "delivery": bool(scopes.get("delivery", False)),
            "message": bool(scopes.get("message", False)),
        },
    }
    observations = {
        source_id: samples[source_id].to_dict() for source_id in sorted(samples)
    }
    return LLMRequestV1.create(metadata, decision_context, observations)


__all__ = [
    "AutomationSource", "DataSourceRegistry", "EgoSource", "FrontVehicleSource",
    "LaneContextSource", "PersonalizationSource", "RoadSource",
    "ScenarioPreparationSource", "SELECTION_EXTENSION_KEY", "SourceSelection",
    "TakeoverSource", "build_request", "default_registry", "parse_selection",
    "selection_digest", "selection_to_dict",
]
