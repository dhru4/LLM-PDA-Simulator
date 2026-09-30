"""Exact, provider-neutral selected-traffic warning update wire contract."""
from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json
import math
import re
from typing import Mapping

from .external_llm_contracts import canonical_digest, canonical_json_bytes
from .research_selection import (
    DISCLOSURE_SCHEMA, ResearchDisclosure, ResearchSelectionProposal,
    _PROVENANCE, _private_key_check,
)


REQUEST_SCHEMA = "llm_pda_warning_update_request_v1"
RESPONSE_SCHEMA = "llm_pda_warning_update_response_v1"
TRAFFIC_SOURCE_IDS = frozenset({"sim.front_vehicle.v1", "sim.lane_context.v1"})
_SHA = re.compile(r"[0-9a-f]{64}\Z", re.ASCII)
_TOKEN = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.:/-]{0,255}\Z", re.ASCII)
_METADATA_KEYS = frozenset({
    "mode", "request_id", "correlation_id", "epoch", "trial_token", "sequence",
    "provider_id", "connector_id", "model", "config_digest", "condition_digest",
    "selection_digest", "traffic_selection_digest", "binding_digest", "catalog_digest",
    "library_digest", "base_revision", "base_plan_digest", "simulation_time_s",
    "live_state_sequence", "timeout_s",
})
_CONTEXT_KEYS = frozenset({
    "authorized_scopes", "eligible_message_ids", "eligible_delivery_ids",
    "baseline_message_id", "baseline_delivery_id",
})


def _exact(value, keys, reason):
    if not isinstance(value, Mapping) or set(value) != set(keys):
        raise ValueError(reason)


@dataclass(frozen=True)
class WarningUpdateRequest:
    _canonical: bytes

    def to_dict(self):
        return json.loads(self._canonical)

    @property
    def digest(self):
        return hashlib.sha256(self._canonical).hexdigest()

    def canonical_bytes(self, max_bytes):
        if len(self._canonical) > max_bytes:
            raise ValueError("update_request_too_large")
        return self._canonical


@dataclass(frozen=True)
class WarningUpdateResult:
    action: str
    proposal: ResearchSelectionProposal | None


def build_warning_update_request(*, metadata, binding, samples, selection):
    _exact(metadata, _METADATA_KEYS, "update_metadata_fields")
    if metadata["mode"] != "PREPARED_UPDATE":
        raise ValueError("update_mode")
    for key in ("request_id", "correlation_id", "trial_token", "provider_id",
                "connector_id", "model"):
        if type(metadata[key]) is not str or not _TOKEN.fullmatch(metadata[key]):
            raise ValueError("update_identity")
    for key in ("config_digest", "condition_digest", "selection_digest",
                "traffic_selection_digest", "binding_digest", "catalog_digest",
                "library_digest", "base_plan_digest"):
        if type(metadata[key]) is not str or not _SHA.fullmatch(metadata[key]):
            raise ValueError("update_digest")
    for key in ("epoch", "sequence", "base_revision", "live_state_sequence"):
        if type(metadata[key]) is not int or metadata[key] < 0:
            raise ValueError("update_sequence")
    for key in ("simulation_time_s", "timeout_s"):
        if type(metadata[key]) not in (float, int) or not math.isfinite(metadata[key]) or metadata[key] < 0:
            raise ValueError("update_time")
    if not set(samples) or not set(samples) <= TRAFFIC_SOURCE_IDS:
        raise ValueError("update_traffic_sources")
    selected_ids = {item.source_id for item in selection}
    if selected_ids != set(samples):
        raise ValueError("update_selection_samples")
    doc = binding.document()
    scopes = dict(binding.scopes)
    context = {
        "authorized_scopes": scopes,
        "eligible_message_ids": doc["eligible_message_ids"],
        "eligible_delivery_ids": doc["eligible_delivery_ids"],
        "baseline_message_id": doc["baseline_message_id"],
        "baseline_delivery_id": doc["baseline_delivery_id"],
    }
    observations = {}
    for item in selection:
        sample = samples[item.source_id].to_dict()
        if set(sample["values"]) != set(item.fields):
            raise ValueError("update_unselected_fields")
        observations[item.source_id] = sample
    payload = {"schema": REQUEST_SCHEMA, "metadata": dict(metadata),
               "decision_context": context, "observations": observations}
    _private_key_check(payload)
    return WarningUpdateRequest(canonical_json_bytes(payload, max_bytes=1_000_000))


def create_update_disclosure(request):
    if not isinstance(request, WarningUpdateRequest):
        raise ValueError("update_disclosure_request")
    payload = request.to_dict()
    observations = {}
    for source_id, sample in payload["observations"].items():
        selected = {"schema": sample["schema"],
                    "simulation_time_s": sample["simulation_time_s"],
                    "source_sequence": sample["source_sequence"],
                    "fields": sorted(sample["values"]), "values": sample["values"]}
        selected["sample_digest"] = canonical_digest(selected)
        observations[source_id] = selected
    record = {"schema": DISCLOSURE_SCHEMA,
              "correlation_id": payload["metadata"]["correlation_id"],
              "request_digest": request.digest, "observations": observations}
    record["disclosure_digest"] = canonical_digest(record)
    return ResearchDisclosure(canonical_json_bytes(record, max_bytes=1_000_000))


def validate_warning_update_response(raw, *, expected_metadata, binding):
    _exact(raw, ("schema", "metadata", "result"), "update_response_fields")
    if raw["schema"] != RESPONSE_SCHEMA or raw["metadata"] != dict(expected_metadata):
        raise ValueError("update_response_correlation")
    _exact(raw["metadata"], _METADATA_KEYS, "update_response_metadata_fields")
    result = raw["result"]
    if not isinstance(result, Mapping) or result.get("action") not in ("keep", "replace"):
        raise ValueError("update_result_action")
    if result["action"] == "keep":
        _exact(result, ("action",), "update_keep_fields")
        return WarningUpdateResult("keep", None)
    scopes = dict(binding.scopes)
    required = {"action"}
    if scopes["message"]:
        required.add("message_stimulus_id")
    if scopes["delivery"]:
        required.add("delivery_stimulus_id")
    if set(result) not in (required, required | {"research_provenance"}):
        raise ValueError("update_replace_fields")
    doc = binding.document()
    mid = result.get("message_stimulus_id")
    did = result.get("delivery_stimulus_id")
    if mid is not None and (type(mid) is not str or mid not in doc["eligible_message_ids"]):
        raise ValueError("update_message_outside_catalog")
    if did is not None and (type(did) is not str or did not in doc["eligible_delivery_ids"]):
        raise ValueError("update_delivery_outside_catalog")
    provenance = result.get("research_provenance", {})
    if not isinstance(provenance, Mapping) or set(provenance) - _PROVENANCE:
        raise ValueError("update_provenance_fields")
    if len(canonical_json_bytes(provenance)) > 4096:
        raise ValueError("update_provenance_too_large")
    for key, value in provenance.items():
        if type(value) is not str or len(value) > 256 or not value:
            raise ValueError("update_provenance_value")
        if key.endswith("_digest") and not _SHA.fullmatch(value):
            raise ValueError("update_provenance_digest")
    for kind in ("policy", "knowledge_base", "prompt", "instruction"):
        version_key, digest_key = kind + "_version", kind + "_digest"
        if (version_key in provenance) != (digest_key in provenance):
            raise ValueError("update_provenance_pair")
        expected_pair = doc["expected_artifacts"].get(kind)
        if expected_pair and (provenance.get(version_key), provenance.get(digest_key)) != (
                expected_pair["version"], expected_pair["digest"]):
            raise ValueError("update_expected_artifact_mismatch")
    if ("stimulus_library_version" in provenance) != ("stimulus_library_digest" in provenance):
        raise ValueError("update_provenance_pair")
    for key, expected in (("model", doc["model"]), ("deployment_id", doc["deployment_id"]),
                          ("stimulus_library_version", doc["library_version"]),
                          ("stimulus_library_digest", doc["library_digest"])):
        if key in provenance and provenance[key] != expected:
            raise ValueError("update_provenance_identity")
    proposal = ResearchSelectionProposal(
        mid, did, canonical_json_bytes(dict(provenance), max_bytes=4096)
    )
    return WarningUpdateResult("replace", proposal)


__all__ = ["REQUEST_SCHEMA", "RESPONSE_SCHEMA", "TRAFFIC_SOURCE_IDS",
           "WarningUpdateRequest", "WarningUpdateResult", "build_warning_update_request",
           "create_update_disclosure", "validate_warning_update_response"]
