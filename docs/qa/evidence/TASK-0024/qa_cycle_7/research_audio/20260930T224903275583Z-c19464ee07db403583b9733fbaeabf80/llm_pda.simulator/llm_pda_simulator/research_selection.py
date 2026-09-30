"""Pure, exact contracts for opt-in approved-stimulus research selection.

This module has no Kit, transport, HMI, logger, or study-policy dependency.
The existing development request/response contracts remain separate.
"""
from __future__ import annotations

from dataclasses import dataclass, field
import hashlib
import json
import math
import re
from typing import Any, Mapping

from .external_llm_contracts import (
    ObservationSample, canonical_digest, canonical_json_bytes,
)
from .warning_stimuli import (
    WarningStimulusSnapshot, verify_packaged_audio,
)


BINDING_SCHEMA = "llm_pda_research_selection_binding_v1"
REQUEST_SCHEMA = "llm_pda_llm_research_request_v1"
RESPONSE_SCHEMA = "llm_pda_llm_research_response_v1"
DISCLOSURE_SCHEMA = "llm_pda_research_disclosure_v1"
_TOKEN = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,127}\Z", re.ASCII)
_IDENTITY = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.:/-]{0,255}\Z", re.ASCII)
_STIMULUS_ID = re.compile(r"[A-Za-z][A-Za-z0-9_-]{0,63}\Z", re.ASCII)
_SHA = re.compile(r"[0-9a-f]{64}\Z", re.ASCII)
_ARTIFACTS = frozenset(("policy", "knowledge_base", "prompt", "instruction"))
_PROVENANCE = frozenset((
    "generation_id", "policy_version", "policy_digest", "knowledge_base_version",
    "knowledge_base_digest", "prompt_version", "prompt_digest", "instruction_version",
    "instruction_digest", "model", "deployment_id", "stimulus_library_version",
    "stimulus_library_digest", "provider_response_id", "finish_reason",
))
_RESPONSE_KEYS = frozenset((
    "schema", "request_id", "correlation_id", "epoch", "trial_token", "provider_id",
    "connector_id", "model", "config_digest", "condition_digest", "selection_digest",
    "binding_digest", "catalog_digest", "library_id", "library_version", "library_digest",
    "preparation_digest", "proposal",
))
_METADATA_KEYS = _RESPONSE_KEYS - {"schema", "proposal"} | {
    "sequence", "simulation_time_s", "live_state_sequence", "timeout_s",
}
_PRIVATE_KEYS = frozenset((
    "participant_id", "session_id", "credential", "credential_ref", "authorization",
    "headers", "endpoint", "hidden_reasoning", "chain_of_thought", "base_warning",
))
MAX_ELIGIBLE_PAIRS = 64


def _exact(value, keys, label):
    if not isinstance(value, Mapping) or set(value) != set(keys):
        raise ValueError(f"{label}_fields")


def _token(value, label, *, stimulus=False):
    pattern = _STIMULUS_ID if stimulus else _TOKEN
    if type(value) is not str or not pattern.fullmatch(value):
        raise ValueError(f"{label}_token")
    return value


def _sha(value, label):
    if type(value) is not str or not _SHA.fullmatch(value):
        raise ValueError(f"{label}_digest")
    return value


def _identity(value, label):
    if type(value) is not str or not _IDENTITY.fullmatch(value):
        raise ValueError(f"{label}_identity")
    return value


def _ids(value, label):
    if not isinstance(value, list) or not value or len(value) > 256:
        raise ValueError(f"{label}_list")
    result = tuple(_token(item, label, stimulus=True) for item in value)
    if len(result) != len(set(result)):
        raise ValueError(f"{label}_duplicate")
    return tuple(sorted(result))


def _private_key_check(value):
    if isinstance(value, Mapping):
        for key, child in value.items():
            if type(key) is not str or key.lower() in _PRIVATE_KEYS:
                raise ValueError("research_private_field")
            _private_key_check(child)
    elif isinstance(value, (list, tuple)):
        for child in value:
            _private_key_check(child)


def _expected_artifacts(value):
    if not isinstance(value, Mapping) or set(value) - _ARTIFACTS:
        raise ValueError("expected_artifact_fields")
    result = {}
    for kind, pair in value.items():
        _exact(pair, ("version", "digest"), "expected_artifact")
        result[kind] = {"version": _token(pair["version"], kind),
                        "digest": _sha(pair["digest"], kind)}
    return result


@dataclass(frozen=True)
class ResearchBinding:
    _document_bytes: bytes = field(repr=False)
    digest: str
    catalog_digest: str
    library_snapshot: WarningStimulusSnapshot = field(repr=False)
    condition_digest: str
    selection_digest: str
    preparation_digest: str
    personalization_digest: str | None
    scopes: tuple[tuple[str, bool], ...]

    def document(self) -> dict[str, Any]:
        return json.loads(self._document_bytes)

    def scope(self, name: str) -> bool:
        return dict(self.scopes)[name]


def create_research_binding(
    raw: Mapping[str, Any], *, library_snapshot: WarningStimulusSnapshot,
    condition: Mapping[str, Any], provider_id: str, model: str,
    selection_digest: str, scenario_preparation_digest: str,
    personalization_digest: str | None = None,
) -> ResearchBinding:
    """Freeze a researcher-supplied, approved catalog for one preparation."""
    _exact(raw, (
        "schema", "library_id", "library_version", "library_digest", "personalization_kind",
        "catalog_id", "eligible_message_ids", "eligible_delivery_ids", "baseline_message_id",
        "baseline_delivery_id", "provider_id", "model", "deployment_id", "expected_artifacts",
    ), "research_binding")
    if raw["schema"] != BINDING_SCHEMA or not isinstance(library_snapshot, WarningStimulusSnapshot):
        raise ValueError("research_binding_schema")
    _token(raw["library_id"], "library_id")
    _token(raw["library_version"], "library_version")
    _sha(raw["library_digest"], "library")
    if (raw["library_id"], raw["library_version"], raw["library_digest"]) != (
        library_snapshot.library_id, library_snapshot.version, library_snapshot.digest
    ):
        raise ValueError("research_library_mismatch")
    for key in ("personalization_kind", "catalog_id"):
        _token(raw[key], key)
    for key in ("provider_id", "model", "deployment_id"):
        _identity(raw[key], key)
    if raw["provider_id"] != provider_id or raw["model"] != model:
        raise ValueError("research_provider_model_mismatch")
    _sha(selection_digest, "selection")
    _sha(scenario_preparation_digest, "preparation")
    if personalization_digest is not None:
        _sha(personalization_digest, "personalization")
    decision = condition.get("decision") if isinstance(condition, Mapping) else None
    warning = condition.get("warning") if isinstance(condition, Mapping) else None
    if not isinstance(decision, Mapping) or not isinstance(warning, Mapping):
        raise ValueError("research_condition_invalid")
    scopes = {"message": decision.get("personalize_message") is True,
              "delivery": decision.get("personalize_delivery") is True}
    if warning.get("enabled") is not True or decision.get("provider_id") != provider_id or not any(scopes.values()):
        raise ValueError("research_condition_not_authorized")
    mids = _ids(raw["eligible_message_ids"], "eligible_message")
    dids = _ids(raw["eligible_delivery_ids"], "eligible_delivery")
    if len(mids) * len(dids) > MAX_ELIGIBLE_PAIRS:
        raise ValueError("research_eligible_pair_limit")
    approved_messages = {item["id"] for item in library_snapshot.document["messages"]
                         if item["approval_state"] == "approved"}
    approved_deliveries = {item["id"] for item in library_snapshot.document["deliveries"]
                           if item["approval_state"] == "approved"}
    if not set(mids) <= approved_messages or not set(dids) <= approved_deliveries:
        raise ValueError("research_unapproved_choice")
    for key, ids, required in (("baseline_message_id", mids, not scopes["message"]),
                               ("baseline_delivery_id", dids, not scopes["delivery"])):
        selected = raw[key]
        if selected is None:
            if required:
                raise ValueError("research_counterpart_required")
        elif _token(selected, key, stimulus=True) not in ids:
            raise ValueError("research_baseline_outside_catalog")
    assets = {(item["delivery_id"], item["message_id"]): item
              for item in library_snapshot.document["assets"]}
    deliveries = {item["id"]: item for item in library_snapshot.document["deliveries"]}
    verified_assets = set()
    for did in dids:
        delivery = deliveries[did]
        if not (delivery["tone"]["enabled"] or delivery["speech"]["enabled"]):
            continue
        for mid in mids:
            key = (did, mid if delivery["speech"]["enabled"] else None)
            asset = assets.get(key)
            if asset is None:
                raise ValueError("research_eligible_pair_missing_asset")
            if asset["path"] not in verified_assets:
                path = library_snapshot.package_root / library_snapshot.library_id / asset["path"]
                verify_packaged_audio(str(path.resolve()), asset["sha256"],
                                      package_root=library_snapshot.package_root)
                verified_assets.add(asset["path"])
    expected = _expected_artifacts(raw["expected_artifacts"])
    normalized = dict(raw)
    normalized["eligible_message_ids"] = list(mids)
    normalized["eligible_delivery_ids"] = list(dids)
    normalized["expected_artifacts"] = expected
    document_bytes = canonical_json_bytes(normalized, max_bytes=32768)
    catalog = {"catalog_id": raw["catalog_id"], "library_id": raw["library_id"],
               "library_version": raw["library_version"], "library_digest": raw["library_digest"],
               "eligible_message_ids": list(mids), "eligible_delivery_ids": list(dids)}
    condition_hash = canonical_digest(condition)
    binding_digest = canonical_digest({
        "document": normalized, "condition_digest": condition_hash,
        "selection_digest": selection_digest,
        "preparation_digest": scenario_preparation_digest,
        "personalization_digest": personalization_digest,
    })
    return ResearchBinding(
        document_bytes, binding_digest, canonical_digest(catalog),
        library_snapshot, condition_hash, selection_digest, scenario_preparation_digest,
        personalization_digest, tuple(sorted(scopes.items())),
    )


@dataclass(frozen=True)
class ResearchRequest:
    _canonical: bytes = field(repr=False)

    def to_dict(self) -> dict[str, Any]:
        return json.loads(self._canonical)

    def canonical_bytes(self, max_bytes: int | None = None) -> bytes:
        if max_bytes is not None and len(self._canonical) > max_bytes:
            raise ValueError("research_request_too_large")
        return self._canonical

    @property
    def digest(self) -> str:
        return hashlib.sha256(self._canonical).hexdigest()


def build_research_request(*, metadata: Mapping[str, Any], binding: ResearchBinding,
                           samples: Mapping[str, ObservationSample], selection) -> ResearchRequest:
    _exact(metadata, _METADATA_KEYS, "research_request_metadata")
    for key in ("request_id", "correlation_id", "trial_token"):
        _token(metadata[key], key)
    for key in ("provider_id", "connector_id", "model"):
        _identity(metadata[key], key)
    for key in ("config_digest", "condition_digest", "selection_digest", "binding_digest",
                "catalog_digest", "library_digest", "preparation_digest"):
        _sha(metadata[key], key)
    for key in ("epoch", "sequence", "live_state_sequence"):
        if type(metadata[key]) is not int or metadata[key] < 0:
            raise ValueError("research_request_numeric_metadata")
    for key in ("simulation_time_s", "timeout_s"):
        value = metadata[key]
        if (type(value) not in (int, float) or not math.isfinite(value)
                or (value == 0 and math.copysign(1, value) < 0)):
            raise ValueError("research_request_numeric_metadata")
    if metadata["simulation_time_s"] < 0 or not .05 <= metadata["timeout_s"] <= 30:
        raise ValueError("research_request_numeric_bounds")
    doc = binding.document()
    expected = {"binding_digest": binding.digest, "catalog_digest": binding.catalog_digest,
                "library_id": doc["library_id"], "library_version": doc["library_version"],
                "library_digest": doc["library_digest"], "preparation_digest": binding.preparation_digest,
                "selection_digest": binding.selection_digest, "condition_digest": binding.condition_digest,
                "provider_id": doc["provider_id"], "model": doc["model"]}
    if any(metadata.get(key) != value for key, value in expected.items()):
        raise ValueError("research_request_identity")
    selected = {item.source_id: tuple(item.fields) for item in selection}
    if set(samples) != set(selected):
        raise ValueError("research_request_selected_sources")
    observations = {}
    for source_id in sorted(selected):
        sample = samples[source_id]
        if not isinstance(sample, ObservationSample) or sample.source_id != source_id:
            raise ValueError("research_request_sample_type")
        payload = sample.to_dict()
        if set(payload["values"]) != set(selected[source_id]):
            raise ValueError("research_request_selected_fields")
        _private_key_check(payload)
        observations[source_id] = payload
    context = {
        "personalization_kind": doc["personalization_kind"],
        "authorized_scopes": dict(binding.scopes),
        "catalog": {"catalog_id": doc["catalog_id"], "catalog_digest": binding.catalog_digest,
                    "library_id": doc["library_id"], "library_version": doc["library_version"],
                    "library_digest": doc["library_digest"],
                    "eligible_message_ids": doc["eligible_message_ids"],
                    "eligible_delivery_ids": doc["eligible_delivery_ids"],
                    "baseline_message_id": doc["baseline_message_id"],
                    "baseline_delivery_id": doc["baseline_delivery_id"]},
        "operator_binding": {"provider_id": doc["provider_id"], "model": doc["model"],
                             "deployment_id": doc["deployment_id"],
                             "expected_artifacts": doc["expected_artifacts"]},
    }
    payload = {"schema": REQUEST_SCHEMA, "metadata": dict(metadata),
               "decision_context": context, "observations": observations}
    _private_key_check(payload)
    return ResearchRequest(canonical_json_bytes(payload))


@dataclass(frozen=True)
class ResearchDisclosure:
    _canonical: bytes = field(repr=False)

    def to_dict(self) -> dict[str, Any]:
        return json.loads(self._canonical)

    @property
    def digest(self) -> str:
        return self.to_dict()["disclosure_digest"]


def create_research_disclosure(request: ResearchRequest) -> ResearchDisclosure:
    payload = request.to_dict()
    if payload.get("schema") != REQUEST_SCHEMA:
        raise ValueError("research_disclosure_request_schema")
    observations = {}
    for source_id, sample in sorted(payload["observations"].items()):
        selected = {"schema": sample["schema"], "simulation_time_s": sample["simulation_time_s"],
                    "source_sequence": sample["source_sequence"],
                    "fields": sorted(sample["values"]), "values": sample["values"]}
        selected["sample_digest"] = canonical_digest(selected)
        observations[source_id] = selected
    record = {"schema": DISCLOSURE_SCHEMA,
              "correlation_id": payload["metadata"]["correlation_id"],
              "request_digest": request.digest, "observations": observations}
    record["disclosure_digest"] = canonical_digest(record)
    return ResearchDisclosure(canonical_json_bytes(record, max_bytes=1_000_000))


def validate_research_disclosure(record: ResearchDisclosure) -> dict[str, Any]:
    if not isinstance(record, ResearchDisclosure):
        raise ValueError("research_disclosure_type")
    value = record.to_dict()
    _exact(value, ("schema", "correlation_id", "request_digest", "observations",
                   "disclosure_digest"), "research_disclosure")
    if value["schema"] != DISCLOSURE_SCHEMA:
        raise ValueError("research_disclosure_schema")
    _token(value["correlation_id"], "correlation_id")
    _sha(value["request_digest"], "request")
    _sha(value["disclosure_digest"], "disclosure")
    if not isinstance(value["observations"], dict) or not value["observations"]:
        raise ValueError("research_disclosure_observations")
    for source_id, sample in value["observations"].items():
        _token(source_id, "source_id")
        _exact(sample, ("schema", "simulation_time_s", "source_sequence", "fields",
                        "values", "sample_digest"), "research_disclosure_sample")
        if not isinstance(sample["values"], dict) or not isinstance(sample["fields"], list) or sorted(sample["fields"]) != sorted(sample["values"]):
            raise ValueError("research_disclosure_fields")
        expected = dict(sample)
        digest = expected.pop("sample_digest")
        if canonical_digest(expected) != digest:
            raise ValueError("research_disclosure_sample_digest")
        _private_key_check(sample)
    expected_record = dict(value)
    expected_record.pop("disclosure_digest")
    if canonical_digest(expected_record) != value["disclosure_digest"]:
        raise ValueError("research_disclosure_digest")
    canonical_json_bytes(value, max_bytes=1_000_000)
    return value


@dataclass(frozen=True)
class ResearchSelectionProposal:
    message_stimulus_id: str | None
    delivery_stimulus_id: str | None
    _provenance_bytes: bytes = field(repr=False)

    def provenance(self) -> dict[str, str]:
        return json.loads(self._provenance_bytes)

    def to_dict(self) -> dict[str, Any]:
        result = {}
        if self.message_stimulus_id is not None:
            result["message_stimulus_id"] = self.message_stimulus_id
        if self.delivery_stimulus_id is not None:
            result["delivery_stimulus_id"] = self.delivery_stimulus_id
        if self._provenance_bytes != b"{}":
            result["research_provenance"] = self.provenance()
        return result


def validate_research_response(raw: Mapping[str, Any], *, expected: Mapping[str, Any],
                               binding: ResearchBinding) -> ResearchSelectionProposal:
    _exact(raw, _RESPONSE_KEYS, "research_response")
    if raw["schema"] != RESPONSE_SCHEMA or any(raw.get(key) != expected.get(key)
                                                 for key in _RESPONSE_KEYS - {"schema", "proposal"}):
        raise ValueError("research_response_correlation")
    doc = binding.document()
    scopes = dict(binding.scopes)
    proposal = raw["proposal"]
    required = ({"message_stimulus_id"} if scopes["message"] else set()) | (
        {"delivery_stimulus_id"} if scopes["delivery"] else set())
    if not isinstance(proposal, Mapping) or not required <= set(proposal) or set(proposal) - (required | {"research_provenance"}):
        raise ValueError("research_proposal_fields")
    mid = proposal.get("message_stimulus_id")
    did = proposal.get("delivery_stimulus_id")
    if scopes["message"] and _token(mid, "message_stimulus_id", stimulus=True) not in doc["eligible_message_ids"]:
        raise ValueError("research_message_outside_catalog")
    if scopes["delivery"] and _token(did, "delivery_stimulus_id", stimulus=True) not in doc["eligible_delivery_ids"]:
        raise ValueError("research_delivery_outside_catalog")
    provenance = proposal.get("research_provenance", {})
    if not isinstance(provenance, Mapping) or set(provenance) - _PROVENANCE:
        raise ValueError("research_provenance_fields")
    for key, value in provenance.items():
        if key.endswith("_digest"):
            _sha(value, key)
        elif key in ("model", "deployment_id"):
            _identity(value, key)
        else:
            _token(value, key)
    for kind in _ARTIFACTS:
        version_key, digest_key = kind + "_version", kind + "_digest"
        if (version_key in provenance) != (digest_key in provenance):
            raise ValueError("research_provenance_pair")
        expected_pair = doc["expected_artifacts"].get(kind)
        if expected_pair and (provenance.get(version_key), provenance.get(digest_key)) != (
            expected_pair["version"], expected_pair["digest"]
        ):
            raise ValueError("research_expected_artifact_mismatch")
    if ("stimulus_library_version" in provenance) != ("stimulus_library_digest" in provenance):
        raise ValueError("research_provenance_pair")
    for key, value in (("model", doc["model"]), ("deployment_id", doc["deployment_id"]),
                       ("stimulus_library_version", doc["library_version"]),
                       ("stimulus_library_digest", doc["library_digest"])):
        if key in provenance and provenance[key] != value:
            raise ValueError("research_provenance_identity")
    return ResearchSelectionProposal(mid, did, canonical_json_bytes(dict(provenance), max_bytes=4096))


__all__ = [
    "BINDING_SCHEMA", "DISCLOSURE_SCHEMA", "REQUEST_SCHEMA", "RESPONSE_SCHEMA",
    "ResearchBinding", "ResearchDisclosure", "ResearchRequest", "ResearchSelectionProposal",
    "build_research_request", "create_research_binding", "create_research_disclosure",
    "validate_research_disclosure", "validate_research_response",
]
