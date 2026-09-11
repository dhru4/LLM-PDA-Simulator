#!/usr/bin/env python3
"""Deterministic, read-only access to Repository Memory v1."""

from __future__ import annotations

import argparse
import copy
import fnmatch
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path, PurePosixPath
from typing import Any, Mapping, Sequence

__all__ = [
    "load_and_validate",
    "verify_authority",
    "rank_records",
    "lookup_failure_signature",
    "make_role_packet",
    "resolve_task_manifest",
]

SCHEMA = "llm_pda_repository_memory_v1"
PACKET_SCHEMA = "llm_pda_repository_memory_packet_v1"
ID_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
HEX40_RE = re.compile(r"^[0-9a-f]{40}$")
HEX64_RE = re.compile(r"^[0-9a-f]{64}$")
TASK_ID_RE = re.compile(r"^TASK-[0-9]{4}$")
TASK_MANIFEST_RE = re.compile(r"^(TASK-[0-9]{4})(?:-.+)?\.md$")
TASK_LIFECYCLE_DIRS = (
    PurePosixPath("docs/tasks/active"),
    PurePosixPath("docs/tasks/completed"),
)
AUTHORITY_FLAGS = {
    "may_classify_task": False,
    "may_activate_class_a": False,
    "may_approve_implementation": False,
    "may_approve_qa": False,
    "may_authorize_pass_reused": False,
    "may_mutate_requirements": False,
    "may_override_repository_authority": False,
}
ROOT_KEYS = {
    "schema", "schema_version", "catalog_id", "built_against_commit",
    "tasks", "experiences", "decisions", "validations", *AUTHORITY_FLAGS,
}
REF_KEYS = {"path", "commit", "blob_oid", "sha256", "section"}
TASK_KEYS = {
    "task_id", "title", "task_class", "authority_status",
    "accepted_or_approved_commit", "domains", "artifacts", "changed_domains",
    "changed_paths", "source_refs", "validation_ids",
}
EXPERIENCE_KEYS = {
    "experience_id", "status", "signatures", "domains", "components", "paths",
    "tests", "symptom", "root_cause", "verified_solution", "source_task_id",
    "source_commit", "source_refs", "validation_ids", "environment",
    "applicability", "promotion",
}
DECISION_KEYS = {
    "decision_id", "decision_key", "status", "statement", "rationale",
    "constraints", "domains", "components", "paths", "source_task_id",
    "source_commit", "source_refs", "validation_ids", "applicability",
    "supersedes", "superseded_by",
}
VALIDATION_KEYS = {
    "validation_id", "source_task_id", "source_commit", "qa_cycle", "verdict",
    "execution", "checks", "environment", "evidence_refs", "authorizes_reuse",
}
SIGNATURE_KEYS = {"signature_id", "kind", "code", "tokens"}
ENV_KEYS = {"os", "python", "kit_application", "kit_version"}
APPLICABILITY_KEYS = {
    "task_classes", "domains", "components", "environment_tags", "versions", "notes",
}
PROMOTION_KEYS = {"authority", "task_id", "accepted_commit", "qa_validation_ids"}
QUERY_KEYS = {
    "kind", "relation", "task_id", "domains", "paths", "tests", "components",
    "environment_tags", "versions", "decision_ids", "failure_signatures",
    "requirement_refs", "current_task",
}
ARRAY_QUERY_KEYS = {
    "domains", "paths", "tests", "components", "environment_tags", "versions",
    "decision_ids", "failure_signatures", "requirement_refs",
}
SCORES = {
    "failure_signatures": 100, "decision_ids": 90, "task_id": 80, "tests": 70,
    "paths": 60, "path_glob": 50, "components": 40, "domains": 30,
    "environment_tags": 10, "versions": 10,
}


class MemoryValidationError(ValueError):
    pass


def _fail(message: str) -> None:
    raise MemoryValidationError(message)


def _exact_keys(value: Mapping[str, Any], expected: set[str], where: str) -> None:
    if not isinstance(value, dict):
        _fail(f"{where} must be an object")
    unknown = set(value) - expected
    missing = expected - set(value)
    if unknown or missing:
        _fail(f"{where} keys invalid; missing={sorted(missing)} unknown={sorted(unknown)}")


def _string(value: Any, where: str, nullable: bool = False) -> None:
    if nullable and value is None:
        return
    if not isinstance(value, str) or not value:
        _fail(f"{where} must be a nonempty string")


def _sorted_strings(value: Any, where: str) -> None:
    if not isinstance(value, list) or any(not isinstance(item, str) or not item for item in value):
        _fail(f"{where} must be an array of nonempty strings")
    if value != sorted(set(value)):
        _fail(f"{where} must be sorted and unique")


def _repo_path(value: Any, where: str, allow_glob: bool = False) -> None:
    _string(value, where)
    if "\\" in value or value.startswith("/") or re.match(r"^[A-Za-z]:", value):
        _fail(f"{where} must be a normalized repository-relative path")
    candidate = value[:-3] if allow_glob and value.endswith("/**") else value
    parts = PurePosixPath(candidate).parts
    if not parts or any(part in {"", ".", ".."} for part in parts):
        _fail(f"{where} contains traversal or non-normalized segments")
    if any(char in candidate for char in "*?["):
        _fail(f"{where} contains an unapproved glob")


def _ref(value: Mapping[str, Any], where: str) -> None:
    _exact_keys(value, REF_KEYS, where)
    _repo_path(value["path"], f"{where}.path")
    if not HEX40_RE.fullmatch(value["commit"]):
        _fail(f"{where}.commit must be 40 lowercase hex")
    if not HEX40_RE.fullmatch(value["blob_oid"]):
        _fail(f"{where}.blob_oid must be 40 lowercase hex")
    if not HEX64_RE.fullmatch(value["sha256"]):
        _fail(f"{where}.sha256 must be 64 lowercase hex")
    _string(value["section"], f"{where}.section")


def _signature(value: Mapping[str, Any], where: str) -> None:
    _exact_keys(value, SIGNATURE_KEYS, where)
    _string(value["signature_id"], f"{where}.signature_id")
    if not ID_RE.fullmatch(value["signature_id"]):
        _fail(f"{where}.signature_id must be lower-kebab-case")
    _string(value["kind"], f"{where}.kind")
    _string(value["code"], f"{where}.code")
    _sorted_strings(value["tokens"], f"{where}.tokens")
    for token in value["tokens"]:
        if re.search(r"(?:pid[=:]?\d+|\b\d{8}T\d{6}|[0-9a-f]{32}\b|^[A-Za-z]:\\)", token, re.I):
            _fail(f"{where}.tokens contains a volatile value")


def _environment(value: Mapping[str, Any], where: str) -> None:
    _exact_keys(value, ENV_KEYS, where)
    for key in sorted(ENV_KEYS):
        _string(value[key], f"{where}.{key}", nullable=True)


def _applicability(value: Mapping[str, Any], where: str) -> None:
    _exact_keys(value, APPLICABILITY_KEYS, where)
    for key in sorted(APPLICABILITY_KEYS - {"notes"}):
        _sorted_strings(value[key], f"{where}.{key}")
    _string(value["notes"], f"{where}.notes")


def _refs(value: Any, where: str) -> None:
    if not isinstance(value, list) or not value:
        _fail(f"{where} must be a nonempty array")
    for index, reference in enumerate(value):
        _ref(reference, f"{where}[{index}]")


def _validate_catalog(catalog: Mapping[str, Any]) -> None:
    _exact_keys(catalog, ROOT_KEYS, "catalog")
    if catalog["schema"] != SCHEMA or catalog["schema_version"] != 1:
        _fail("unsupported catalog schema/version")
    if catalog["catalog_id"] != "repository-memory-v1":
        _fail("unsupported catalog_id")
    if not HEX40_RE.fullmatch(catalog["built_against_commit"]):
        _fail("built_against_commit must be 40 lowercase hex")
    for flag, required in AUTHORITY_FLAGS.items():
        if catalog[flag] is not required:
            _fail(f"{flag} must be literal false")
    collections = (("tasks", "task_id", "task-"), ("experiences", "experience_id", "exp-"),
                   ("decisions", "decision_id", "dec-"), ("validations", "validation_id", "val-"))
    for name, id_key, prefix in collections:
        records = catalog[name]
        if not isinstance(records, list):
            _fail(f"{name} must be an array")
        ids = [record.get(id_key) if isinstance(record, dict) else None for record in records]
        if any(not isinstance(item, str) or not item.startswith(prefix) or not ID_RE.fullmatch(item) for item in ids):
            _fail(f"{name} contains an invalid ID")
        if ids != sorted(set(ids)):
            _fail(f"{name} IDs must be sorted and unique")
    if tuple(map(lambda key: len(catalog[key]), ("tasks", "experiences", "decisions", "validations"))) != (5, 4, 4, 4):
        _fail("V1 catalog must contain exactly 5/4/4/4 records")

    task_ids = {record["task_id"] for record in catalog["tasks"]}
    validation_ids = {record["validation_id"] for record in catalog["validations"]}
    decision_ids = {record["decision_id"] for record in catalog["decisions"]}
    tasks = {record["task_id"]: record for record in catalog["tasks"]}
    validations = {record["validation_id"]: record for record in catalog["validations"]}

    for index, record in enumerate(catalog["tasks"]):
        where = f"tasks[{index}]"
        _exact_keys(record, TASK_KEYS, where)
        _string(record["title"], f"{where}.title")
        if record["task_class"] not in {"CLASS_A", "CLASS_B", "CLASS_C", "UNSPECIFIED_LEGACY"}:
            _fail(f"{where}.task_class invalid")
        if record["authority_status"] not in {"USER_ACCEPTED", "APPROVED_DESIGN"}:
            _fail(f"{where}.authority_status invalid")
        if not HEX40_RE.fullmatch(record["accepted_or_approved_commit"]):
            _fail(f"{where}.accepted_or_approved_commit invalid")
        for key in ("domains", "artifacts", "changed_domains", "changed_paths", "validation_ids"):
            _sorted_strings(record[key], f"{where}.{key}")
        for path in record["artifacts"] + record["changed_paths"]:
            _repo_path(path, f"{where}.path", allow_glob=True)
        _refs(record["source_refs"], f"{where}.source_refs")
        if any(item not in validation_ids for item in record["validation_ids"]):
            _fail(f"{where} has dangling validation_ids")

    for index, record in enumerate(catalog["validations"]):
        where = f"validations[{index}]"
        _exact_keys(record, VALIDATION_KEYS, where)
        if record["source_task_id"] not in task_ids:
            _fail(f"{where}.source_task_id is dangling")
        if not HEX40_RE.fullmatch(record["source_commit"]):
            _fail(f"{where}.source_commit invalid")
        if not isinstance(record["qa_cycle"], int) or isinstance(record["qa_cycle"], bool) or record["qa_cycle"] < 1:
            _fail(f"{where}.qa_cycle invalid")
        if record["verdict"] not in {"PASS", "FAIL"}:
            _fail(f"{where}.verdict invalid")
        if record["execution"] not in {"EXECUTED", "NOT_EXECUTED", "PASS_REUSED", "MIXED_CURRENT_AND_REUSED"}:
            _fail(f"{where}.execution invalid")
        _sorted_strings(record["checks"], f"{where}.checks")
        _environment(record["environment"], f"{where}.environment")
        _refs(record["evidence_refs"], f"{where}.evidence_refs")
        if record["authorizes_reuse"] is not False:
            _fail(f"{where}.authorizes_reuse must be literal false")
        task = tasks[record["source_task_id"]]
        if record["source_commit"] != task["accepted_or_approved_commit"]:
            _fail(f"{where}.source_commit disagrees with task")

    for index, record in enumerate(catalog["experiences"]):
        where = f"experiences[{index}]"
        _exact_keys(record, EXPERIENCE_KEYS, where)
        if record["status"] not in {"PROPOSED", "VERIFIED", "STALE", "REQUIRES_REVALIDATION", "RETIRED"}:
            _fail(f"{where}.status invalid")
        if not isinstance(record["signatures"], list) or not record["signatures"]:
            _fail(f"{where}.signatures must be nonempty")
        for sig_index, signature in enumerate(record["signatures"]):
            _signature(signature, f"{where}.signatures[{sig_index}]")
        if [s["signature_id"] for s in record["signatures"]] != sorted({s["signature_id"] for s in record["signatures"]}):
            _fail(f"{where}.signatures must be sorted and unique")
        for key in ("domains", "components", "paths", "tests", "validation_ids"):
            _sorted_strings(record[key], f"{where}.{key}")
        for path in record["paths"]:
            _repo_path(path, f"{where}.paths", allow_glob=True)
        for key in ("symptom", "root_cause", "verified_solution"):
            _string(record[key], f"{where}.{key}")
        if record["source_task_id"] not in task_ids or not HEX40_RE.fullmatch(record["source_commit"]):
            _fail(f"{where} source task/commit invalid")
        _refs(record["source_refs"], f"{where}.source_refs")
        if any(item not in validation_ids for item in record["validation_ids"]):
            _fail(f"{where} has dangling validation_ids")
        _environment(record["environment"], f"{where}.environment")
        _applicability(record["applicability"], f"{where}.applicability")
        _exact_keys(record["promotion"], PROMOTION_KEYS, f"{where}.promotion")
        promotion = record["promotion"]
        _string(promotion["authority"], f"{where}.promotion.authority")
        if promotion["task_id"] not in task_ids or not HEX40_RE.fullmatch(promotion["accepted_commit"]):
            _fail(f"{where}.promotion task/commit invalid")
        _sorted_strings(promotion["qa_validation_ids"], f"{where}.promotion.qa_validation_ids")
        if record["status"] == "VERIFIED":
            task = tasks[record["source_task_id"]]
            if (promotion["authority"] != "RESEARCHER_ACCEPTED_TASK_WITH_INDEPENDENT_QA_PASS"
                    or task["authority_status"] != "USER_ACCEPTED"
                    or promotion["task_id"] != record["source_task_id"]
                    or promotion["accepted_commit"] != record["source_commit"]
                    or record["source_commit"] != task["accepted_or_approved_commit"]
                    or not promotion["qa_validation_ids"]
                    or promotion["qa_validation_ids"] != record["validation_ids"]):
                _fail(f"{where} has invalid VERIFIED promotion")
            for validation_id in promotion["qa_validation_ids"]:
                validation = validations.get(validation_id)
                if (validation is None or validation["source_task_id"] != record["source_task_id"]
                        or validation["source_commit"] != record["source_commit"]
                        or validation["verdict"] != "PASS"
                        or validation["execution"] not in {"EXECUTED", "MIXED_CURRENT_AND_REUSED"}):
                    _fail(f"{where} promotion lacks independent accepted QA PASS")

    active_by_key: dict[str, list[str]] = {}
    all_decision_keys: set[str] = set()
    graph: dict[str, list[str]] = {}
    for index, record in enumerate(catalog["decisions"]):
        where = f"decisions[{index}]"
        _exact_keys(record, DECISION_KEYS, where)
        _string(record["decision_key"], f"{where}.decision_key")
        if not ID_RE.fullmatch(record["decision_key"]):
            _fail(f"{where}.decision_key invalid")
        if record["status"] not in {"ACTIVE", "SUPERSEDED", "REQUIRES_REVIEW"}:
            _fail(f"{where}.status invalid")
        for key in ("statement", "rationale"):
            _string(record[key], f"{where}.{key}")
        for key in ("constraints", "domains", "components", "paths", "validation_ids"):
            _sorted_strings(record[key], f"{where}.{key}")
        for path in record["paths"]:
            _repo_path(path, f"{where}.paths", allow_glob=True)
        if record["source_task_id"] not in task_ids or not HEX40_RE.fullmatch(record["source_commit"]):
            _fail(f"{where} source task/commit invalid")
        _refs(record["source_refs"], f"{where}.source_refs")
        if any(item not in validation_ids for item in record["validation_ids"]):
            _fail(f"{where} has dangling validation_ids")
        _applicability(record["applicability"], f"{where}.applicability")
        for link in ("supersedes", "superseded_by"):
            value = record[link]
            if value is not None and value not in decision_ids:
                _fail(f"{where}.{link} is dangling")
        if record["status"] == "ACTIVE":
            active_by_key.setdefault(record["decision_key"], []).append(record["decision_id"])
        all_decision_keys.add(record["decision_key"])
        graph[record["decision_id"]] = [x for x in (record["supersedes"], record["superseded_by"]) if x]
    if any(len(active_by_key.get(key, [])) != 1 for key in all_decision_keys):
        _fail("each represented decision_key must have exactly one ACTIVE record")
    decisions_by_id = {record["decision_id"]: record for record in catalog["decisions"]}
    for record in catalog["decisions"]:
        if record["supersedes"] is not None and decisions_by_id[record["supersedes"]]["superseded_by"] != record["decision_id"]:
            _fail("decision supersession links must be reciprocal")
        if record["superseded_by"] is not None and decisions_by_id[record["superseded_by"]]["supersedes"] != record["decision_id"]:
            _fail("decision supersession links must be reciprocal")
    visiting: set[str] = set()
    visited: set[str] = set()
    def visit(node: str, parent: str | None = None) -> None:
        if node in visiting:
            _fail("decision supersession graph contains a cycle")
        if node in visited:
            return
        visiting.add(node)
        for child in graph[node]:
            if child != parent:
                visit(child, node)
        visiting.remove(node)
        visited.add(node)
    for node in graph:
        visit(node)


def _git(root: Path, *args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(["git", *args], cwd=root, text=True, encoding="utf-8",
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False)


def _head(root: Path) -> str:
    result = _git(root, "rev-parse", "HEAD")
    if result.returncode or not HEX40_RE.fullmatch(result.stdout.strip()):
        _fail("Git HEAD is unavailable")
    return result.stdout.strip()


def resolve_task_manifest(root: Path, task_id: str) -> Path:
    """Resolve one exact task identity across the permitted lifecycle directories."""
    if not isinstance(task_id, str) or not TASK_ID_RE.fullmatch(task_id):
        _fail("task_id must be an exact uppercase TASK-NNNN identity")
    repo = Path(root).resolve()
    matches: list[Path] = []
    for relative_directory in TASK_LIFECYCLE_DIRS:
        directory = repo / Path(*relative_directory.parts)
        if not directory.is_dir():
            continue
        for candidate in sorted(directory.iterdir(), key=lambda path: path.name):
            filename = TASK_MANIFEST_RE.fullmatch(candidate.name)
            if filename is None or filename.group(1) != task_id or not candidate.is_file():
                continue
            resolved = candidate.resolve()
            try:
                resolved.relative_to(repo)
            except ValueError:
                _fail(f"task manifest for {task_id} escapes repository root")
            matches.append(resolved)
    if not matches:
        _fail(f"task manifest for {task_id} is missing")
    if len(matches) != 1:
        relative_matches = [path.relative_to(repo).as_posix() for path in matches]
        _fail(f"task manifest for {task_id} is duplicated: {relative_matches}")
    return matches[0]


def load_and_validate(catalog_path: Path, root: Path) -> dict[str, Any]:
    """Load and strictly validate a catalog without changing repository state."""
    path, repo = Path(catalog_path), Path(root).resolve()
    try:
        catalog = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        _fail(f"cannot load catalog: {exc}")
    _validate_catalog(catalog)
    head = _head(repo)
    ancestry = _git(repo, "merge-base", "--is-ancestor", catalog["built_against_commit"], head)
    if ancestry.returncode:
        _fail("built_against_commit is not an ancestor of current HEAD")
    return catalog


def _record_refs(record: Mapping[str, Any]) -> list[Mapping[str, Any]]:
    return list(record.get("source_refs", [])) + list(record.get("evidence_refs", []))


def verify_authority(catalog: Mapping[str, Any], record: Mapping[str, Any], root: Path) -> dict[str, Any]:
    """Verify recorded Git blobs and current authoritative bytes for one record."""
    repo = Path(root).resolve()
    notices: list[dict[str, str]] = []
    for reference in _record_refs(record):
        path = reference["path"]
        resolved = (repo / Path(*PurePosixPath(path).parts)).resolve()
        try:
            resolved.relative_to(repo)
        except ValueError:
            notices.append({"code": "REQUIRES_REVALIDATION", "path": path, "detail": "path escapes repository"})
            continue
        blob = _git(repo, "rev-parse", f"{reference['commit']}:{path}")
        if blob.returncode or blob.stdout.strip() != reference["blob_oid"]:
            notices.append({"code": "REQUIRES_REVALIDATION", "path": path, "detail": "commit/blob mismatch or missing object"})
            continue
        status = _git(repo, "status", "--porcelain", "--", path)
        if status.returncode or status.stdout.strip():
            notices.append({"code": "REQUIRES_REVALIDATION", "path": path, "detail": "authority path is dirty, missing, renamed, or untracked"})
            continue
        try:
            digest = hashlib.sha256(resolved.read_bytes()).hexdigest()
        except OSError:
            notices.append({"code": "REQUIRES_REVALIDATION", "path": path, "detail": "authority path cannot be read"})
            continue
        if digest != reference["sha256"]:
            notices.append({"code": "REQUIRES_REVALIDATION", "path": path, "detail": "current SHA-256 mismatch"})
    return {"valid": not notices, "status": "VALID" if not notices else "REQUIRES_REVALIDATION", "notices": notices}


def _normalize_query(query: Mapping[str, Any]) -> dict[str, Any]:
    if not isinstance(query, Mapping):
        _fail("query must be an object")
    unknown = set(query) - QUERY_KEYS
    if unknown:
        _fail(f"query contains unknown fields: {sorted(unknown)}")
    normalized: dict[str, Any] = {}
    for key, value in query.items():
        if key in ARRAY_QUERY_KEYS:
            if not isinstance(value, list) or any(not isinstance(item, str) or not item for item in value):
                _fail(f"query.{key} must be an array of nonempty strings")
            normalized[key] = sorted(set(item.lower() if key in {"decision_ids", "failure_signatures"} else item for item in value))
        elif key in {"task_id", "kind", "relation"}:
            _string(value, f"query.{key}")
            normalized[key] = value.lower() if key == "task_id" else value
        elif key == "current_task":
            if not isinstance(value, Mapping):
                _fail("query.current_task must be an object")
            normalized[key] = copy.deepcopy(dict(value))
    for key in ARRAY_QUERY_KEYS:
        normalized.setdefault(key, [])
    for path in normalized["paths"]:
        _repo_path(path, "query.paths")
    if normalized.get("relation") not in {None, "LAST_CHANGED"}:
        _fail("query.relation is invalid")
    return normalized


def _applicable(record: Mapping[str, Any], query: Mapping[str, Any]) -> tuple[bool, str | None]:
    applicability = record.get("applicability")
    if not applicability:
        return True, None
    mapping = {
        "domains": query.get("domains", []),
        "components": query.get("components", []),
        "environment_tags": query.get("environment_tags", []),
        "versions": query.get("versions", []),
    }
    task_classes = query.get("task_classes", [])
    if applicability["task_classes"] and (not task_classes or not set(task_classes) <= set(applicability["task_classes"])):
        return False, "REQUIRES_REVALIDATION"
    for key, supplied in mapping.items():
        allowed = applicability[key]
        if allowed and (not supplied or not set(supplied) <= set(allowed)):
            return False, "REQUIRES_REVALIDATION"
    return True, None


def _signature_tuple(signature: Mapping[str, Any]) -> tuple[str, str, tuple[str, ...]]:
    _signature(signature, "signature")
    return signature["kind"], signature["code"], tuple(signature["tokens"])


def _score(record: Mapping[str, Any], query: Mapping[str, Any], kind: str) -> int:
    score = 0
    record_task = record.get("task_id", record.get("source_task_id"))
    if query.get("task_id") and query["task_id"] == record_task:
        score += SCORES["task_id"]
    if kind == "decision" and record["decision_id"] in query["decision_ids"]:
        score += SCORES["decision_ids"]
    if kind == "experience" and query["failure_signatures"]:
        stored_ids = {sig["signature_id"] for sig in record["signatures"]}
        if stored_ids & set(query["failure_signatures"]):
            score += SCORES["failure_signatures"]
    for key in ("tests", "components", "domains"):
        if set(record.get(key, [])) & set(query[key]):
            score += SCORES[key]
    query_paths = set(query["paths"])
    if query_paths & set(record.get("paths", record.get("artifacts", []))):
        score += SCORES["paths"]
    elif any(stored.endswith("/**") and any(fnmatch.fnmatchcase(path, stored) for path in query_paths)
             for stored in record.get("paths", record.get("artifacts", []))):
        score += SCORES["path_glob"]
    for key in ("environment_tags", "versions"):
        if set(record.get("applicability", {}).get(key, [])) & set(query[key]):
            score += SCORES[key]
    return score


def _id(record: Mapping[str, Any], kind: str) -> str:
    return str(record[{"task": "task_id", "experience": "experience_id", "decision": "decision_id", "validation": "validation_id"}[kind]])


def _last_changed(catalog: Mapping[str, Any], query: Mapping[str, Any], root: Path, limit: int) -> dict[str, Any]:
    candidates = []
    notices = []
    for record in catalog["tasks"]:
        matches = ((query["domains"] and set(query["domains"]) & set(record["changed_domains"]))
                   or (query["paths"] and set(query["paths"]) & set(record["changed_paths"])))
        if not matches:
            continue
        authority = verify_authority(catalog, record, root)
        if authority["valid"]:
            candidates.append(record)
        else:
            notices.extend(authority["notices"])
    if not candidates:
        return _result([], 0, limit, notices)
    maximal = []
    for candidate in candidates:
        commit = candidate["accepted_or_approved_commit"]
        if all(_git(Path(root), "merge-base", "--is-ancestor", other["accepted_or_approved_commit"], commit).returncode == 0
               for other in candidates):
            maximal.append(candidate)
    if len(maximal) != 1:
        return {"result": "AUTHORITY_CONFLICT", "entries": [], "eligible_count": len(candidates),
                "truncated": False, "notices": notices + [{"code": "AUTHORITY_CONFLICT", "detail": "LAST_CHANGED commits are incomparable"}], **AUTHORITY_FLAGS}
    return _result([maximal[0]], 1, limit, notices)


def _result(entries: list[Mapping[str, Any]], eligible: int, limit: int, notices: list[Mapping[str, Any]]) -> dict[str, Any]:
    limited = [copy.deepcopy(dict(item)) for item in entries[:limit]]
    return {"result": "MATCH" if limited else "NO_USEFUL_MATCH", "entries": limited,
            "eligible_count": eligible, "truncated": eligible > limit,
            "notices": copy.deepcopy(notices), **AUTHORITY_FLAGS}


def rank_records(catalog: Mapping[str, Any], kind: str, query: Mapping[str, Any], root: Path, limit: int = 3) -> dict[str, Any]:
    """Rank authority-valid records by the frozen exact-key score matrix."""
    if kind not in {"task", "experience", "decision", "validation"}:
        _fail("kind must be task, experience, decision, or validation")
    if not isinstance(limit, int) or isinstance(limit, bool) or not 0 <= limit <= 5:
        _fail("limit must be an integer from 0 through 5")
    normalized = _normalize_query(query)
    if kind == "task" and normalized.get("relation") == "LAST_CHANGED":
        return _last_changed(catalog, normalized, Path(root), limit)
    collection = {"task": "tasks", "experience": "experiences", "decision": "decisions", "validation": "validations"}[kind]
    ranked: list[tuple[int, str, Mapping[str, Any]]] = []
    notices: list[Mapping[str, Any]] = []
    active_keys: dict[str, int] = {}
    if kind == "decision":
        for record in catalog[collection]:
            if record["status"] == "ACTIVE":
                active_keys[record["decision_key"]] = active_keys.get(record["decision_key"], 0) + 1
    for record in catalog[collection]:
        status = record.get("status")
        if kind == "experience" and status != "VERIFIED":
            notices.append({"code": status, "record_id": _id(record, kind)})
            continue
        if kind == "decision" and (status != "ACTIVE" or active_keys.get(record["decision_key"]) != 1):
            notices.append({"code": "AUTHORITY_CONFLICT" if active_keys.get(record["decision_key"]) != 1 else status,
                            "record_id": _id(record, kind)})
            continue
        applicable, reason = _applicable(record, normalized)
        if not applicable:
            notices.append({"code": reason or "REQUIRES_REVALIDATION", "record_id": _id(record, kind)})
            continue
        authority = verify_authority(catalog, record, Path(root))
        if not authority["valid"]:
            if kind == "decision":
                notices.extend({**notice, "code": "REQUIRES_REVIEW", "record_id": _id(record, kind)}
                               for notice in authority["notices"])
            else:
                notices.extend({**notice, "record_id": _id(record, kind)} for notice in authority["notices"])
            continue
        score = _score(record, normalized, kind)
        if score >= 30:
            ranked.append((score, _id(record, kind), record))
    ranked.sort(key=lambda item: (-item[0], item[1]))
    return _result([record for _, _, record in ranked], len(ranked), limit, notices)


def lookup_failure_signature(catalog: Mapping[str, Any], signature: Mapping[str, Any] | str,
                             context: Mapping[str, Any], root: Path, limit: int = 3) -> dict[str, Any]:
    """Look up a complete exact failure signature; never applies the recorded solution."""
    if not isinstance(limit, int) or isinstance(limit, bool) or not 0 <= limit <= 5:
        _fail("limit must be an integer from 0 through 5")
    normalized = _normalize_query(context)
    matches = []
    notices: list[Mapping[str, Any]] = []
    for record in catalog["experiences"]:
        if record["status"] != "VERIFIED":
            continue
        exact = False
        if isinstance(signature, str):
            exact = any(stored["signature_id"] == signature.lower() for stored in record["signatures"])
        elif isinstance(signature, Mapping):
            supplied = _signature_tuple(signature)
            exact = any(_signature_tuple(stored) == supplied and stored["signature_id"] == signature["signature_id"].lower()
                        for stored in record["signatures"])
        else:
            _fail("signature must be a signature object or ID string")
        if not exact:
            continue
        applicable, reason = _applicable(record, normalized)
        if not applicable:
            notices.append({"code": reason or "REQUIRES_REVALIDATION", "record_id": record["experience_id"]})
            continue
        authority = verify_authority(catalog, record, Path(root))
        if authority["valid"]:
            matches.append(record)
        else:
            notices.extend({**notice, "record_id": record["experience_id"]} for notice in authority["notices"])
    matches.sort(key=lambda record: record["experience_id"])
    result = _result(matches, len(matches), limit, notices)
    result["auto_apply"] = False
    return result


def _current_task(context: Mapping[str, Any], root: Path) -> dict[str, Any]:
    value = context.get("current_task")
    if not isinstance(value, Mapping) or set(value) != {"task_id", "manifest_sha256"}:
        _fail("context.current_task must contain exactly task_id and manifest_sha256")
    _string(value["task_id"], "current_task.task_id")
    if not HEX64_RE.fullmatch(value["manifest_sha256"]):
        _fail("current_task.manifest_sha256 must be 64 lowercase hex")
    repo = Path(root).resolve()
    path = resolve_task_manifest(repo, value["task_id"])
    try:
        actual = hashlib.sha256(path.read_bytes()).hexdigest()
    except OSError as exc:
        _fail(f"current task authority cannot be read: {exc}")
    if actual != value["manifest_sha256"]:
        _fail("current task manifest SHA-256 mismatch")
    return {"task_id": value["task_id"], "manifest_path": path.relative_to(repo).as_posix(),
            "manifest_sha256": value["manifest_sha256"],
            "requirement_refs": sorted(set(context.get("requirement_refs", [])))}


def make_role_packet(catalog: Mapping[str, Any], role: str, context: Mapping[str, Any], root: Path,
                     experience_limit: int = 3, decision_limit: int = 3,
                     task_limit: int = 3, validation_limit: int = 3) -> dict[str, Any]:
    """Build a bounded informational packet for Research, Implementation, or QA."""
    if role not in {"RESEARCH", "IMPLEMENTATION", "QA"}:
        _fail("role must be RESEARCH, IMPLEMENTATION, or QA")
    limits = {"experience_limit": experience_limit, "decision_limit": decision_limit,
              "task_limit": task_limit, "validation_limit": validation_limit}
    if any(not isinstance(value, int) or isinstance(value, bool) or not 0 <= value <= 5 for value in limits.values()):
        _fail("packet limits must be integers from 0 through 5")
    normalized = _normalize_query(context)
    current = _current_task(context, Path(root))
    task_result = rank_records(catalog, "task", normalized, root, task_limit)
    experience_result = rank_records(catalog, "experience", normalized, root, experience_limit)
    decision_result = rank_records(catalog, "decision", normalized, root, decision_limit)
    referenced_validation_ids = sorted({
        validation_id
        for result in (task_result, experience_result, decision_result)
        for record in result["entries"]
        for validation_id in record.get("validation_ids", [])
    })
    validation_by_id = {record["validation_id"]: record for record in catalog["validations"]}
    eligible_validations = []
    validation_notices = []
    for validation_id in referenced_validation_ids:
        record = validation_by_id[validation_id]
        authority = verify_authority(catalog, record, Path(root))
        if authority["valid"]:
            eligible_validations.append(record)
        else:
            validation_notices.extend({**notice, "record_id": validation_id} for notice in authority["notices"])
    validation_result = _result(eligible_validations, len(eligible_validations), validation_limit, validation_notices)
    notices = task_result["notices"] + experience_result["notices"] + decision_result["notices"] + validation_result["notices"]
    return {"schema": PACKET_SCHEMA, "role": role, "generated_against_head": _head(Path(root)),
            "current_task": current,
            "authority_notice": "Repository Memory is advisory only; current Git, task, approval, Pre-QA, and QA evidence remain authoritative.",
            "query": normalized, "tasks": task_result["entries"],
            "experiences": experience_result["entries"], "decisions": decision_result["entries"],
            "validations": validation_result["entries"], "notices": notices, "limits": limits,
            **AUTHORITY_FLAGS}


def _canonical(value: Any) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def _read_json(path: str) -> Any:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    validate = sub.add_parser("validate")
    validate.add_argument("--catalog", required=True); validate.add_argument("--root", default=".")
    query = sub.add_parser("query")
    query.add_argument("--catalog", required=True); query.add_argument("--query", required=True)
    query.add_argument("--kind", required=True, choices=("task", "experience", "decision", "validation"))
    query.add_argument("--limit", type=int, default=3); query.add_argument("--root", default=".")
    lookup = sub.add_parser("failure-lookup")
    lookup.add_argument("--catalog", required=True); lookup.add_argument("--signature", required=True)
    lookup.add_argument("--context", required=True); lookup.add_argument("--limit", type=int, default=3)
    lookup.add_argument("--root", default=".")
    packet = sub.add_parser("packet")
    packet.add_argument("--catalog", required=True); packet.add_argument("--context", required=True)
    packet.add_argument("--role", required=True, choices=("RESEARCH", "IMPLEMENTATION", "QA"))
    packet.add_argument("--experience-limit", type=int, default=3); packet.add_argument("--decision-limit", type=int, default=3)
    packet.add_argument("--task-limit", type=int, default=3); packet.add_argument("--validation-limit", type=int, default=3)
    packet.add_argument("--root", default=".")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    try:
        args = _parser().parse_args(argv)
        catalog = load_and_validate(Path(args.catalog), Path(args.root))
        if args.command == "validate":
            authority_notices = []
            for collection in ("tasks", "experiences", "decisions", "validations"):
                for record in catalog[collection]:
                    verdict = verify_authority(catalog, record, Path(args.root))
                    authority_notices.extend(verdict["notices"])
            if authority_notices:
                _fail("catalog authority validation failed: " + _canonical(authority_notices))
            output = {"result": "VALID", "catalog_id": catalog["catalog_id"], **AUTHORITY_FLAGS}
        elif args.command == "query":
            output = rank_records(catalog, args.kind, _read_json(args.query), Path(args.root), args.limit)
        elif args.command == "failure-lookup":
            output = lookup_failure_signature(catalog, _read_json(args.signature), _read_json(args.context), Path(args.root), args.limit)
        else:
            output = make_role_packet(catalog, args.role, _read_json(args.context), Path(args.root),
                                      args.experience_limit, args.decision_limit, args.task_limit, args.validation_limit)
        print(_canonical(output))
        if output.get("result") not in {None, "VALID", "MATCH", "NO_USEFUL_MATCH"}:
            print(str(output.get("result")), file=sys.stderr)
            return 2
        return 0
    except (MemoryValidationError, OSError, UnicodeError, json.JSONDecodeError) as exc:
        print(_canonical({"result": "INVALID", "error": str(exc), **AUTHORITY_FLAGS}))
        print(str(exc), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
