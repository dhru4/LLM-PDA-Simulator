"""Pure, deterministic platform contracts for resolved simulator trials.

This module deliberately contains no runtime integration.  It adapts the existing
Scenario v2 and Condition v1 normalizers into immutable, canonical definitions
that later (separately approved) application layers can consume.
"""

from __future__ import annotations

from dataclasses import dataclass, field
import hashlib
import json
import math
import re
from types import MappingProxyType
from typing import Any, ClassVar, Iterable, Mapping

from .condition_model import normalize_condition, validate_condition
from .runtime_mode import RuntimeMode
from .scenario_model import normalize_scenario


STUDY_SCHEMA = "llm_pda_study_v1"
SCENARIO_SCHEMA = "llm_pda_scenario_v2"
CONDITION_SCHEMA = "llm_pda_condition_v1"
LAB_PROFILE_SCHEMA = "llm_pda_lab_profile_v1"
SCENE_INTERFACE_MANIFEST_SCHEMA = "llm_pda_scene_interface_manifest_v1"
RESOLVED_TRIAL_PLAN_SCHEMA = "llm_pda_resolved_trial_plan_v2"

_ID_RE = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,127}\Z")
_USD_PRIM_PATH_RE = re.compile(
    r"/(?:[A-Za-z_][A-Za-z0-9_]*)(?:/[A-Za-z_][A-Za-z0-9_]*)*\Z"
)
_SHA256_RE = re.compile(r"[0-9a-f]{64}\Z")

_SCENARIO_FORBIDDEN_KEYS = frozenset(
    {"condition_id", "decision", "factors", "extensions", "hmi", "warning"}
)
_CONDITION_FORBIDDEN_KEYS = frozenset(
    {
        "ego",
        "ego_reference_speed_mps",
        "events",
        "random_seed",
        "scenario_name",
        "traffic",
        "vehicle_length_m",
    }
)


class ContractValidationError(ValueError):
    """Raised when a platform contract cannot be validated deterministically."""


def _validate_id(value: Any, field_name: str) -> str:
    if not isinstance(value, str) or not _ID_RE.fullmatch(value):
        raise ContractValidationError(
            f"{field_name} must match {_ID_RE.pattern!r}; got {value!r}."
        )
    return value


def _validate_seed(value: Any) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise ContractValidationError("seed must be an integer, not a boolean.")
    if value < 0 or value > (2**63 - 1):
        raise ContractValidationError("seed must be between 0 and 2**63 - 1.")
    return value


def _freeze_json(value: Any, path: str = "$") -> Any:
    """Validate a JSON-compatible value and recursively make it immutable."""
    if isinstance(value, Mapping):
        items = []
        for key, child in value.items():
            if not isinstance(key, str):
                raise ContractValidationError(
                    f"Canonical mapping keys must be strings at {path}; got {key!r}."
                )
            items.append((key, _freeze_json(child, f"{path}.{key}")))
        items.sort(key=lambda item: item[0])
        return MappingProxyType(dict(items))
    if isinstance(value, (list, tuple)):
        return tuple(
            _freeze_json(child, f"{path}[{index}]")
            for index, child in enumerate(value)
        )
    if value is None or isinstance(value, (str, bool, int)):
        return value
    if isinstance(value, float):
        if not math.isfinite(value):
            raise ContractValidationError(f"Non-finite number at {path} is not allowed.")
        return value
    raise ContractValidationError(
        f"Unsupported canonical value at {path}: {type(value).__name__}."
    )


def _thaw_json(value: Any) -> Any:
    if isinstance(value, Mapping):
        return {key: _thaw_json(child) for key, child in value.items()}
    if isinstance(value, tuple):
        return [_thaw_json(child) for child in value]
    return value


def _canonical_json(value: Any) -> str:
    frozen = _freeze_json(value)
    return json.dumps(
        _thaw_json(frozen),
        ensure_ascii=False,
        allow_nan=False,
        sort_keys=True,
        separators=(",", ":"),
    )


def _digest(value: Any) -> str:
    return hashlib.sha256(_canonical_json(value).encode("utf-8")).hexdigest()


def _validate_declared_schema(raw: Mapping[str, Any], expected: str) -> None:
    declared = raw.get("schema")
    if declared is not None and declared != expected:
        raise ContractValidationError(
            f"schema must be {expected!r}; got {declared!r}."
        )


def _reject_keys(raw: Mapping[str, Any], forbidden: frozenset[str], owner: str) -> None:
    present = sorted(forbidden.intersection(raw))
    if present:
        raise ContractValidationError(
            f"{owner} cannot contain fields owned by the other domain: "
            + ", ".join(present)
            + "."
        )


def _normalize_id_sequence(
    values: Iterable[str], field_name: str, *, require_nonempty: bool = False
) -> tuple[str, ...]:
    if isinstance(values, (str, bytes)):
        raise ContractValidationError(f"{field_name} must be a sequence of IDs.")
    try:
        normalized = tuple(_validate_id(value, field_name) for value in values)
    except TypeError as exc:
        raise ContractValidationError(f"{field_name} must be a sequence of IDs.") from exc
    if require_nonempty and not normalized:
        raise ContractValidationError(f"{field_name} must not be empty.")
    duplicates = sorted({value for value in normalized if normalized.count(value) > 1})
    if duplicates:
        raise ContractValidationError(
            f"{field_name} contains duplicate IDs: {', '.join(duplicates)}."
        )
    return normalized


def _mapping_pairs(value: Any, field_name: str) -> list[tuple[Any, Any]]:
    if isinstance(value, Mapping):
        return list(value.items())
    if isinstance(value, (str, bytes)):
        raise ContractValidationError(f"{field_name} must be a mapping or key/value pairs.")
    try:
        pairs = list(value)
    except TypeError as exc:
        raise ContractValidationError(
            f"{field_name} must be a mapping or key/value pairs."
        ) from exc
    result = []
    for pair in pairs:
        if not isinstance(pair, (list, tuple)) or len(pair) != 2:
            raise ContractValidationError(
                f"{field_name} entries must be two-item key/value pairs."
            )
        result.append((pair[0], pair[1]))
    return result


class _CanonicalContract:
    SCHEMA: ClassVar[str]
    VERSION: ClassVar[int]

    @property
    def schema(self) -> str:
        return self.SCHEMA

    @property
    def version(self) -> int:
        return self.VERSION

    @property
    def snapshot(self) -> Mapping[str, Any]:
        raise NotImplementedError

    def to_dict(self) -> dict[str, Any]:
        return _thaw_json(self.snapshot)

    def canonical_json(self) -> str:
        return _canonical_json(self.snapshot)

    @property
    def content_digest(self) -> str:
        return _digest(self.snapshot)

    @property
    def digest(self) -> str:
        return self.content_digest


@dataclass(frozen=True)
class StudyDefinition(_CanonicalContract):
    """Portable references and logical requirements for a study."""

    study_id: str
    scenario_ids: tuple[str, ...]
    condition_ids: tuple[str, ...]
    required_capabilities: tuple[str, ...] = ()
    required_scene_roles: tuple[str, ...] = ()
    metadata: Mapping[str, Any] = field(default_factory=dict, repr=False)
    _snapshot: Mapping[str, Any] = field(init=False, repr=False, compare=True)

    SCHEMA: ClassVar[str] = STUDY_SCHEMA
    VERSION: ClassVar[int] = 1

    def __post_init__(self) -> None:
        study_id = _validate_id(self.study_id, "study_id")
        scenario_ids = _normalize_id_sequence(
            self.scenario_ids, "scenario_ids", require_nonempty=True
        )
        condition_ids = _normalize_id_sequence(
            self.condition_ids, "condition_ids", require_nonempty=True
        )
        required_capabilities = _normalize_id_sequence(
            self.required_capabilities, "required_capabilities"
        )
        required_scene_roles = _normalize_id_sequence(
            self.required_scene_roles, "required_scene_roles"
        )
        metadata = _freeze_json(self.metadata, "$.metadata")
        snapshot = _freeze_json(
            {
                "schema": self.SCHEMA,
                "study_id": study_id,
                "scenario_ids": scenario_ids,
                "condition_ids": condition_ids,
                "required_capabilities": required_capabilities,
                "required_scene_roles": required_scene_roles,
                "metadata": metadata,
            }
        )
        object.__setattr__(self, "study_id", study_id)
        object.__setattr__(self, "scenario_ids", scenario_ids)
        object.__setattr__(self, "condition_ids", condition_ids)
        object.__setattr__(self, "required_capabilities", required_capabilities)
        object.__setattr__(self, "required_scene_roles", required_scene_roles)
        object.__setattr__(self, "metadata", metadata)
        object.__setattr__(self, "_snapshot", snapshot)

    @property
    def snapshot(self) -> Mapping[str, Any]:
        return self._snapshot

    @classmethod
    def from_mapping(cls, raw: Mapping[str, Any]) -> "StudyDefinition":
        raw_copy = _thaw_json(_freeze_json(raw))
        _validate_declared_schema(raw_copy, cls.SCHEMA)
        return cls(
            study_id=raw_copy.get("study_id"),
            scenario_ids=raw_copy.get("scenario_ids", ()),
            condition_ids=raw_copy.get("condition_ids", ()),
            required_capabilities=raw_copy.get("required_capabilities", ()),
            required_scene_roles=raw_copy.get("required_scene_roles", ()),
            metadata=raw_copy.get("metadata", {}),
        )


@dataclass(frozen=True)
class ScenarioDefinition(_CanonicalContract):
    """Immutable wrapper around current Scenario v2 normalization semantics."""

    scenario_id: str
    definition: Mapping[str, Any] = field(repr=False)

    SCHEMA: ClassVar[str] = SCENARIO_SCHEMA
    VERSION: ClassVar[int] = 2

    def __post_init__(self) -> None:
        scenario_id = _validate_id(self.scenario_id, "scenario_id")
        raw = _thaw_json(_freeze_json(self.definition))
        _validate_declared_schema(raw, self.SCHEMA)
        _reject_keys(raw, _SCENARIO_FORBIDDEN_KEYS, "ScenarioDefinition")
        declared_id = raw.get("scenario_name")
        if declared_id is not None and declared_id != scenario_id:
            raise ContractValidationError(
                "scenario_id must exactly match definition.scenario_name."
            )
        raw["scenario_name"] = scenario_id
        normalized = normalize_scenario(raw)
        if normalized.get("schema") != self.SCHEMA:
            raise ContractValidationError("Scenario normalizer returned an unexpected schema.")
        if normalized.get("scenario_name") != scenario_id:
            raise ContractValidationError("Scenario normalizer changed the stable scenario ID.")
        object.__setattr__(self, "scenario_id", scenario_id)
        object.__setattr__(self, "definition", _freeze_json(normalized))

    @property
    def snapshot(self) -> Mapping[str, Any]:
        return self.definition

    @classmethod
    def from_mapping(cls, raw: Mapping[str, Any]) -> "ScenarioDefinition":
        frozen = _freeze_json(raw)
        scenario_id = frozen.get("scenario_name")
        return cls(scenario_id=scenario_id, definition=frozen)


@dataclass(frozen=True)
class ConditionDefinition(_CanonicalContract):
    """Immutable wrapper around current Condition v1 normalization semantics."""

    condition_id: str
    definition: Mapping[str, Any] = field(repr=False)

    SCHEMA: ClassVar[str] = CONDITION_SCHEMA
    VERSION: ClassVar[int] = 1

    def __post_init__(self) -> None:
        condition_id = _validate_id(self.condition_id, "condition_id")
        raw = _thaw_json(_freeze_json(self.definition))
        _validate_declared_schema(raw, self.SCHEMA)
        _reject_keys(raw, _CONDITION_FORBIDDEN_KEYS, "ConditionDefinition")
        declared_id = raw.get("condition_id")
        if declared_id is not None and declared_id != condition_id:
            raise ContractValidationError(
                "condition_id must exactly match definition.condition_id."
            )
        raw["condition_id"] = condition_id
        normalized = normalize_condition(raw)
        if normalized.get("schema") != self.SCHEMA:
            raise ContractValidationError("Condition normalizer returned an unexpected schema.")
        if normalized.get("condition_id") != condition_id:
            raise ContractValidationError("Condition normalizer changed the stable condition ID.")
        provider_id = normalized["decision"]["provider_id"]
        errors, _, normalized = validate_condition(normalized, {provider_id})
        if errors:
            raise ContractValidationError(
                "Invalid ConditionDefinition: " + " ".join(errors)
            )
        object.__setattr__(self, "condition_id", condition_id)
        object.__setattr__(self, "definition", _freeze_json(normalized))

    @property
    def snapshot(self) -> Mapping[str, Any]:
        return self.definition

    @classmethod
    def from_mapping(cls, raw: Mapping[str, Any]) -> "ConditionDefinition":
        frozen = _freeze_json(raw)
        condition_id = frozen.get("condition_id")
        return cls(condition_id=condition_id, definition=frozen)


@dataclass(frozen=True)
class LabProfile(_CanonicalContract):
    """Logical capability-to-binding declarations for one laboratory profile."""

    profile_id: str
    capability_bindings: Any = field(default_factory=dict, repr=False)
    _snapshot: Mapping[str, Any] = field(init=False, repr=False, compare=True)

    SCHEMA: ClassVar[str] = LAB_PROFILE_SCHEMA
    VERSION: ClassVar[int] = 1

    def __post_init__(self) -> None:
        profile_id = _validate_id(self.profile_id, "profile_id")
        bindings: dict[str, tuple[str, ...]] = {}
        for capability, candidates in _mapping_pairs(
            self.capability_bindings, "capability_bindings"
        ):
            capability_id = _validate_id(capability, "capability_id")
            if capability_id in bindings:
                raise ContractValidationError(
                    f"Duplicate capability binding for {capability_id!r}."
                )
            if isinstance(candidates, str):
                candidate_values = (candidates,)
            elif isinstance(candidates, (list, tuple)):
                candidate_values = tuple(candidates)
            else:
                raise ContractValidationError(
                    f"Bindings for {capability_id!r} must be an ID or sequence of IDs."
                )
            normalized = tuple(
                _validate_id(candidate, f"binding for {capability_id}")
                for candidate in candidate_values
            )
            if not normalized:
                raise ContractValidationError(
                    f"Bindings for {capability_id!r} must not be empty."
                )
            duplicate_candidates = sorted(
                {candidate for candidate in normalized if normalized.count(candidate) > 1}
            )
            if duplicate_candidates:
                raise ContractValidationError(
                    f"Duplicate candidates for {capability_id!r}: "
                    + ", ".join(duplicate_candidates)
                    + "."
                )
            bindings[capability_id] = tuple(sorted(normalized))
        frozen_bindings = _freeze_json(bindings)
        snapshot = _freeze_json(
            {
                "schema": self.SCHEMA,
                "profile_id": profile_id,
                "capability_bindings": frozen_bindings,
            }
        )
        object.__setattr__(self, "profile_id", profile_id)
        object.__setattr__(self, "capability_bindings", frozen_bindings)
        object.__setattr__(self, "_snapshot", snapshot)

    @property
    def snapshot(self) -> Mapping[str, Any]:
        return self._snapshot

    def resolve_required(self, required_capabilities: Iterable[str]) -> Mapping[str, str]:
        required = _normalize_id_sequence(
            required_capabilities, "required_capabilities"
        )
        missing = []
        ambiguous = []
        resolved = {}
        for capability_id in sorted(required):
            candidates = self.capability_bindings.get(capability_id)
            if candidates is None:
                missing.append(capability_id)
            elif len(candidates) != 1:
                ambiguous.append(capability_id)
            else:
                resolved[capability_id] = candidates[0]
        problems = []
        if missing:
            problems.append("missing: " + ", ".join(missing))
        if ambiguous:
            problems.append("ambiguous: " + ", ".join(ambiguous))
        if problems:
            raise ContractValidationError(
                "Required capability resolution failed (" + "; ".join(problems) + ")."
            )
        return _freeze_json(resolved)

    @classmethod
    def from_mapping(cls, raw: Mapping[str, Any]) -> "LabProfile":
        raw_copy = _thaw_json(_freeze_json(raw))
        _validate_declared_schema(raw_copy, cls.SCHEMA)
        return cls(
            profile_id=raw_copy.get("profile_id"),
            capability_bindings=raw_copy.get("capability_bindings", {}),
        )


@dataclass(frozen=True)
class SceneInterfaceManifest(_CanonicalContract):
    """Logical scene roles mapped to absolute USD prim paths."""

    manifest_id: str
    role_paths: Any = field(repr=False)
    _snapshot: Mapping[str, Any] = field(init=False, repr=False, compare=True)

    SCHEMA: ClassVar[str] = SCENE_INTERFACE_MANIFEST_SCHEMA
    VERSION: ClassVar[int] = 1

    def __post_init__(self) -> None:
        manifest_id = _validate_id(self.manifest_id, "manifest_id")
        role_paths: dict[str, str] = {}
        for role, path in _mapping_pairs(self.role_paths, "role_paths"):
            role_id = _validate_id(role, "scene role")
            if role_id in role_paths:
                raise ContractValidationError(f"Duplicate scene role {role_id!r}.")
            if not isinstance(path, str) or not _USD_PRIM_PATH_RE.fullmatch(path):
                raise ContractValidationError(
                    f"Scene role {role_id!r} must map to an absolute USD prim path; "
                    f"got {path!r}."
                )
            role_paths[role_id] = path
        if not role_paths:
            raise ContractValidationError("role_paths must not be empty.")
        frozen_paths = _freeze_json(role_paths)
        snapshot = _freeze_json(
            {
                "schema": self.SCHEMA,
                "manifest_id": manifest_id,
                "role_paths": frozen_paths,
            }
        )
        object.__setattr__(self, "manifest_id", manifest_id)
        object.__setattr__(self, "role_paths", frozen_paths)
        object.__setattr__(self, "_snapshot", snapshot)

    @property
    def snapshot(self) -> Mapping[str, Any]:
        return self._snapshot

    def resolve_required(self, required_roles: Iterable[str]) -> Mapping[str, str]:
        required = _normalize_id_sequence(required_roles, "required_scene_roles")
        missing = sorted(role for role in required if role not in self.role_paths)
        if missing:
            raise ContractValidationError(
                "Required scene roles are missing: " + ", ".join(missing) + "."
            )
        return _freeze_json(
            {role: self.role_paths[role] for role in sorted(required)}
        )

    @classmethod
    def from_mapping(cls, raw: Mapping[str, Any]) -> "SceneInterfaceManifest":
        raw_copy = _thaw_json(_freeze_json(raw))
        _validate_declared_schema(raw_copy, cls.SCHEMA)
        return cls(
            manifest_id=raw_copy.get("manifest_id"),
            role_paths=raw_copy.get("role_paths", {}),
        )


@dataclass(frozen=True)
class ResolvedTrialPlan(_CanonicalContract):
    """One exact, immutable, provenance-bound per-trial specification."""

    plan_id: str
    seed: int
    runtime_mode: RuntimeMode
    study_snapshot: Mapping[str, Any] = field(repr=False)
    scenario_snapshot: Mapping[str, Any] = field(repr=False)
    condition_snapshot: Mapping[str, Any] = field(repr=False)
    lab_profile_snapshot: Mapping[str, Any] = field(repr=False)
    scene_manifest_snapshot: Mapping[str, Any] = field(repr=False)
    resolved_capabilities: Mapping[str, str] = field(repr=False)
    provenance_digests: Mapping[str, str] = field(repr=False)
    _snapshot: Mapping[str, Any] = field(init=False, repr=False, compare=True)

    SCHEMA: ClassVar[str] = RESOLVED_TRIAL_PLAN_SCHEMA
    VERSION: ClassVar[int] = 2
    _PROVENANCE_KEYS: ClassVar[tuple[str, ...]] = (
        "condition",
        "lab_profile",
        "scenario",
        "scene_interface_manifest",
        "study",
    )

    def __post_init__(self) -> None:
        plan_id = _validate_id(self.plan_id, "plan_id")
        seed = _validate_seed(self.seed)
        try:
            runtime_mode = RuntimeMode.parse(self.runtime_mode)
        except ValueError as exc:
            raise ContractValidationError(str(exc)) from exc
        study = _freeze_json(self.study_snapshot, "$.study")
        scenario = _freeze_json(self.scenario_snapshot, "$.scenario")
        condition = _freeze_json(self.condition_snapshot, "$.condition")
        lab_profile = _freeze_json(self.lab_profile_snapshot, "$.lab_profile")
        scene_manifest = _freeze_json(
            self.scene_manifest_snapshot, "$.scene_interface_manifest"
        )
        capabilities = _freeze_json(
            self.resolved_capabilities, "$.resolved_capabilities"
        )
        digests = _freeze_json(self.provenance_digests, "$.provenance_digests")

        expected_schemas = (
            (study, STUDY_SCHEMA, "study_snapshot"),
            (scenario, SCENARIO_SCHEMA, "scenario_snapshot"),
            (condition, CONDITION_SCHEMA, "condition_snapshot"),
            (lab_profile, LAB_PROFILE_SCHEMA, "lab_profile_snapshot"),
            (
                scene_manifest,
                SCENE_INTERFACE_MANIFEST_SCHEMA,
                "scene_manifest_snapshot",
            ),
        )
        for snapshot, expected, field_name in expected_schemas:
            if snapshot.get("schema") != expected:
                raise ContractValidationError(
                    f"{field_name} must use schema {expected!r}."
                )
        if tuple(digests) != self._PROVENANCE_KEYS:
            raise ContractValidationError(
                "provenance_digests must contain exactly: "
                + ", ".join(self._PROVENANCE_KEYS)
                + "."
            )
        for name, value in digests.items():
            if not isinstance(value, str) or not _SHA256_RE.fullmatch(value):
                raise ContractValidationError(
                    f"Invalid SHA-256 digest for provenance {name!r}."
                )
        expected_digests = {
            "study": _digest(study),
            "scenario": _digest(scenario),
            "condition": _digest(condition),
            "lab_profile": _digest(lab_profile),
            "scene_interface_manifest": _digest(scene_manifest),
        }
        if dict(digests) != expected_digests:
            raise ContractValidationError(
                "provenance_digests do not match the supplied canonical snapshots."
            )
        for capability_id, binding_id in capabilities.items():
            _validate_id(capability_id, "resolved capability")
            _validate_id(binding_id, f"binding for {capability_id}")

        snapshot = _freeze_json(
            {
                "schema": self.SCHEMA,
                "plan_id": plan_id,
                "seed": seed,
                "runtime_mode": runtime_mode.value,
                "study": study,
                "scenario": scenario,
                "condition": condition,
                "lab_profile": lab_profile,
                "scene_interface_manifest": scene_manifest,
                "resolved_capabilities": capabilities,
                "provenance_digests": digests,
            }
        )
        object.__setattr__(self, "plan_id", plan_id)
        object.__setattr__(self, "seed", seed)
        object.__setattr__(self, "runtime_mode", runtime_mode)
        object.__setattr__(self, "study_snapshot", study)
        object.__setattr__(self, "scenario_snapshot", scenario)
        object.__setattr__(self, "condition_snapshot", condition)
        object.__setattr__(self, "lab_profile_snapshot", lab_profile)
        object.__setattr__(self, "scene_manifest_snapshot", scene_manifest)
        object.__setattr__(self, "resolved_capabilities", capabilities)
        object.__setattr__(self, "provenance_digests", digests)
        object.__setattr__(self, "_snapshot", snapshot)

    @property
    def snapshot(self) -> Mapping[str, Any]:
        return self._snapshot


def resolve_trial_plan(
    study: StudyDefinition,
    scenario: ScenarioDefinition,
    condition: ConditionDefinition,
    lab_profile: LabProfile,
    scene_manifest: SceneInterfaceManifest,
    *,
    seed: int,
    plan_id: str,
    runtime_mode: RuntimeMode | str,
) -> ResolvedTrialPlan:
    """Validate exact selections and return one immutable resolved plan."""
    expected_types = (
        (study, StudyDefinition, "study"),
        (scenario, ScenarioDefinition, "scenario"),
        (condition, ConditionDefinition, "condition"),
        (lab_profile, LabProfile, "lab_profile"),
        (scene_manifest, SceneInterfaceManifest, "scene_manifest"),
    )
    for value, expected_type, name in expected_types:
        if not isinstance(value, expected_type):
            raise ContractValidationError(
                f"{name} must be a {expected_type.__name__}."
            )
    _validate_id(plan_id, "plan_id")
    _validate_seed(seed)
    try:
        mode = RuntimeMode.parse(runtime_mode)
    except ValueError as exc:
        raise ContractValidationError(str(exc)) from exc
    if scenario.scenario_id not in study.scenario_ids:
        raise ContractValidationError(
            f"Scenario {scenario.scenario_id!r} is not referenced by study "
            f"{study.study_id!r}."
        )
    if condition.condition_id not in study.condition_ids:
        raise ContractValidationError(
            f"Condition {condition.condition_id!r} is not referenced by study "
            f"{study.study_id!r}."
        )

    resolved_capabilities = lab_profile.resolve_required(
        study.required_capabilities
    )
    scene_manifest.resolve_required(study.required_scene_roles)
    provenance_digests = {
        "study": study.content_digest,
        "scenario": scenario.content_digest,
        "condition": condition.content_digest,
        "lab_profile": lab_profile.content_digest,
        "scene_interface_manifest": scene_manifest.content_digest,
    }
    return ResolvedTrialPlan(
        plan_id=plan_id,
        seed=seed,
        runtime_mode=mode,
        study_snapshot=study.snapshot,
        scenario_snapshot=scenario.snapshot,
        condition_snapshot=condition.snapshot,
        lab_profile_snapshot=lab_profile.snapshot,
        scene_manifest_snapshot=scene_manifest.snapshot,
        resolved_capabilities=resolved_capabilities,
        provenance_digests=provenance_digests,
    )


__all__ = [
    "CONDITION_SCHEMA",
    "LAB_PROFILE_SCHEMA",
    "RESOLVED_TRIAL_PLAN_SCHEMA",
    "SCENARIO_SCHEMA",
    "SCENE_INTERFACE_MANIFEST_SCHEMA",
    "STUDY_SCHEMA",
    "ConditionDefinition",
    "ContractValidationError",
    "LabProfile",
    "ResolvedTrialPlan",
    "RuntimeMode",
    "ScenarioDefinition",
    "SceneInterfaceManifest",
    "StudyDefinition",
    "resolve_trial_plan",
]
