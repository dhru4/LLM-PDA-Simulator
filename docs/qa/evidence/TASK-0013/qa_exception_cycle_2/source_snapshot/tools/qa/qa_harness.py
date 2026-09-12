#!/usr/bin/env python3
"""Deterministic, fail-closed helpers for task-aware QA reuse.

The module intentionally uses only the Python standard library. Inputs and outputs
are JSON-compatible so the independent QA role can rerun every decision.
"""
from __future__ import annotations

import argparse
import fnmatch
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path, PurePosixPath
from typing import Any, Iterable, Mapping, Sequence

PATTERN_STATUSES = {
    "DRAFT", "PENDING_RESEARCHER_APPROVAL", "ACTIVE", "SUSPENDED",
    "REQUIRES_REVALIDATION", "RETIRED",
}
CHECK_STATUSES = {
    "PASS_CURRENT", "PASS_REUSED", "FAIL", "INVALIDATED", "SKIPPED", "NOT_EXECUTED",
}
CLASS_A_MANDATORY_AUDIT_TRIGGERS = {
    "first_post_activation_use", "pattern_change", "dependency_change",
    "qa_requirement_change", "baseline_change", "kit_assumption_change",
    "prior_unexpected_failure", "scope_drift", "researcher_request",
}
GENERAL_FULL_REGRESSION_TRIGGERS = {
    "release_candidate", "scene_structural_change", "physics_change",
    "architecture_boundary_change", "kit_omniverse_version_change",
    "dependency_map_change", "accepted_baseline_change", "major_schema_change",
    "multiple_interacting_subsystems", "repair_scope_unexpectedly_broad",
    "impact_uncertain", "class_a_audit_uncertainty", "researcher_request",
}
PRE_QA_SCHEMA = "llm_pda_pre_qa_v1"
PRE_QA_ANCHOR_SCHEMA = "llm_pda_pre_qa_anchor_v1"
PRE_QA_TYPES = {"file_exists", "config_key_exists", "schema_valid", "test_exists", "test_passes",
                "path_unchanged", "value_equals"}
_MATERIAL_PATTERN_FIELDS = (
    "pattern_id", "version", "description", "source_task", "source_design", "source_commit",
    "allowed_domains", "allowed_paths", "protected_domains", "forbidden_paths",
    "required_acceptance_criteria", "required_qa_checks", "baseline_requirements", "dependencies",
)


def _canonical(value: Any) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def sha256_json(value: Any) -> str:
    return hashlib.sha256(_canonical(value)).hexdigest()


def pattern_digest(pattern: Mapping[str, Any]) -> str:
    return sha256_json({key: pattern.get(key) for key in _MATERIAL_PATTERN_FIELDS})


def pattern_state_digest(pattern: Mapping[str, Any]) -> str:
    """Bind a reactivation decision to the exact persisted downgraded state."""
    return sha256_json({key: value for key, value in pattern.items() if key != "approval"})


def normalize_repo_path(value: str) -> str:
    raw = str(value).replace("\\", "/")
    if not raw or raw.startswith("/") or re.match(r"^[A-Za-z]:", raw):
        raise ValueError(f"path must be repository-relative: {value!r}")
    parts = PurePosixPath(raw).parts
    if any(part in ("", ".", "..") for part in parts):
        raise ValueError(f"path traversal or ambiguous path rejected: {value!r}")
    return "/".join(parts)


def _matches(path: str, patterns: Iterable[str]) -> bool:
    return any(fnmatch.fnmatchcase(path, str(pattern).replace("\\", "/")) for pattern in patterns)


def domains_for_path(path: str, domain_paths: Mapping[str, Sequence[str]]) -> list[str]:
    normalized = normalize_repo_path(path)
    return sorted(domain for domain, patterns in domain_paths.items() if _matches(normalized, patterns))


def check_scope(
    paths: Iterable[str], *, allowed_paths: Sequence[str], forbidden_paths: Sequence[str] = (),
    allowed_domains: Sequence[str] = (), protected_domains: Sequence[str] = (),
    domain_paths: Mapping[str, Sequence[str]] | None = None,
) -> dict[str, Any]:
    offending: list[dict[str, Any]] = []
    normalized_paths: list[str] = []
    mapping = domain_paths or {}
    for raw in paths:
        try:
            path = normalize_repo_path(raw)
        except ValueError as exc:
            offending.append({"path": str(raw), "domains": [], "reason": str(exc)})
            continue
        normalized_paths.append(path)
        domains = domains_for_path(path, mapping)
        reasons = []
        if not _matches(path, allowed_paths):
            reasons.append("path_not_allowed")
        if _matches(path, forbidden_paths):
            reasons.append("forbidden_path")
        if set(domains) & set(protected_domains):
            reasons.append("protected_domain")
        if domains and allowed_domains and not set(domains).issubset(set(allowed_domains)):
            reasons.append("domain_not_allowed")
        if not domains and mapping:
            reasons.append("unknown_domain")
        if reasons:
            offending.append({"path": path, "domains": domains, "reason": ",".join(reasons)})
    return {
        "result": "SCOPE_OK" if not offending else "SCOPE_VIOLATION",
        "paths": sorted(normalized_paths), "offending": offending,
    }


def validate_registry(registry: Mapping[str, Any]) -> list[str]:
    errors: list[str] = []
    if registry.get("schema_version") != 1 or not isinstance(registry.get("patterns"), list):
        return ["registry schema_version must be 1 and patterns must be a list"]
    seen: set[tuple[Any, Any]] = set()
    for index, pattern in enumerate(registry["patterns"]):
        prefix = f"patterns[{index}]"
        missing = [field for field in _MATERIAL_PATTERN_FIELDS if field not in pattern]
        if missing:
            errors.append(f"{prefix} missing fields: {', '.join(missing)}")
        key = (pattern.get("pattern_id"), pattern.get("version"))
        if key in seen:
            errors.append(f"{prefix} duplicate exact pattern/version")
        seen.add(key)
        if pattern.get("status") not in PATTERN_STATUSES:
            errors.append(f"{prefix} invalid status")
        if pattern.get("status") == "ACTIVE":
            errors.extend(f"{prefix} {reason}" for reason in _active_approval_errors(pattern))
    return errors


def _active_approval_errors(pattern: Mapping[str, Any]) -> list[str]:
    approval = pattern.get("approval") or {}
    errors = []
    if approval.get("state") != "RESEARCHER_APPROVED":
        errors.append("ACTIVE requires researcher approval")
    if approval.get("pattern_id") != pattern.get("pattern_id") or approval.get("version") != pattern.get("version"):
        errors.append("approval must match exact pattern/version")
    if not approval.get("reference"):
        errors.append("approval reference is required")
    if approval.get("approved_digest") != pattern_digest(pattern):
        errors.append("approved content digest mismatch")
    return errors


def guard_transition(current: Mapping[str, Any], proposed: Mapping[str, Any]) -> dict[str, Any]:
    old, new = current.get("status"), proposed.get("status")
    reasons = []
    if old not in PATTERN_STATUSES or new not in PATTERN_STATUSES:
        reasons.append("invalid_status")
    material_changed = pattern_digest(current) != pattern_digest(proposed)
    if current.get("pattern_id") != proposed.get("pattern_id"):
        reasons.append("pattern ID is immutable across a transition")
    if material_changed and current.get("version") == proposed.get("version"):
        reasons.append("material revision requires a new exact version")
    if new == "ACTIVE":
        reasons.extend(_active_approval_errors(proposed))
        approval = proposed.get("approval") or {}
        if old in {"SUSPENDED", "REQUIRES_REVALIDATION"}:
            if approval.get("kind") != "REACTIVATION":
                reasons.append("reactivation requires a new explicit researcher approval")
            if approval.get("reference") == (current.get("approval") or {}).get("reference"):
                reasons.append("reactivation approval reference must be distinct from pre-downgrade approval")
            if approval.get("from_status") != old:
                reasons.append("reactivation approval must name the downgraded status")
            if approval.get("from_state_digest") != pattern_state_digest(current):
                reasons.append("reactivation approval must bind the exact current downgraded state")
    return {"allowed": not reasons, "reasons": sorted(set(reasons))}


def find_pattern(registry: Mapping[str, Any], pattern_id: str, version: str) -> Mapping[str, Any] | None:
    matches = [p for p in registry.get("patterns", []) if p.get("pattern_id") == pattern_id and p.get("version") == version]
    return matches[0] if len(matches) == 1 else None


def evaluate_eligibility(task: Mapping[str, Any], registry: Mapping[str, Any], actual_paths: Sequence[str],
                         current: Mapping[str, Any], domain_paths: Mapping[str, Sequence[str]]) -> dict[str, Any]:
    reasons = validate_registry(registry)
    pattern = find_pattern(registry, str(task.get("pattern_id")), str(task.get("pattern_version")))
    if pattern is None:
        reasons.append("missing exact pattern/version")
    else:
        if pattern.get("status") != "ACTIVE":
            reasons.append(f"pattern status is {pattern.get('status')}")
        reasons.extend(_active_approval_errors(pattern))
        declared = check_scope(task.get("expected_paths", []), allowed_paths=pattern.get("allowed_paths", []),
                               forbidden_paths=pattern.get("forbidden_paths", []),
                               allowed_domains=pattern.get("allowed_domains", []),
                               protected_domains=pattern.get("protected_domains", []), domain_paths=domain_paths)
        actual = check_scope(actual_paths, allowed_paths=pattern.get("allowed_paths", []),
                             forbidden_paths=pattern.get("forbidden_paths", []),
                             allowed_domains=pattern.get("allowed_domains", []),
                             protected_domains=pattern.get("protected_domains", []), domain_paths=domain_paths)
        if declared["result"] != "SCOPE_OK": reasons.append("declared task scope violation")
        if actual["result"] != "SCOPE_OK": reasons.append("actual Git scope violation")
        if sorted(task.get("affected_domains", [])) != sorted(set(task.get("affected_domains", [])) & set(pattern.get("allowed_domains", []))):
            reasons.append("task affected domains exceed pattern")
        for field in ("baseline", "dependencies", "required_qa_checks"):
            required_key = "baseline_requirements" if field == "baseline" else field
            expected = pattern.get(required_key, {})
            observed = current.get(field, {})
            if field == "required_qa_checks":
                if not set(expected).issubset(set(observed)): reasons.append("required QA checks missing")
            elif expected != observed:
                reasons.append(f"{field} mismatch")
        if current.get("stale"):
            reasons.append("candidate state is stale")
    return {"result": "CLASS_A_ELIGIBLE" if not reasons else "CLASS_A_INELIGIBLE", "reasons": sorted(set(reasons))}


def sample_audit(task_id: str, baseline_digest: str, pattern_id: str, version: str, percent: int = 20) -> dict[str, Any]:
    if not 0 <= percent <= 100:
        raise ValueError("percent must be between 0 and 100")
    digest = sha256_json({"task_id": task_id, "baseline_digest": baseline_digest,
                          "pattern_id": pattern_id, "version": version})
    bucket = int(digest[:16], 16) % 100
    return {"result": "CLASS_A_AUDIT_REQUIRED" if bucket < percent else "CLASS_A_NORMAL_QA",
            "bucket": bucket, "percent": percent, "digest": digest}


def expanded_audit_required(triggers: Iterable[str], sampled: bool) -> dict[str, Any]:
    present = sorted(set(triggers) & CLASS_A_MANDATORY_AUDIT_TRIGGERS)
    unknown = sorted(set(triggers) - CLASS_A_MANDATORY_AUDIT_TRIGGERS)
    return {"required": bool(sampled or present or unknown), "triggers": present, "unknown_triggers": unknown}


def full_regression_required(triggers: Iterable[str]) -> dict[str, Any]:
    requested = set(triggers)
    present = sorted(requested & GENERAL_FULL_REGRESSION_TRIGGERS)
    unknown = sorted(requested - GENERAL_FULL_REGRESSION_TRIGGERS)
    return {"required": bool(present or unknown), "triggers": present, "unknown_triggers": unknown}


def pre_qa_obligation_digest(record: Mapping[str, Any]) -> str:
    payload = {"schema": record.get("schema"), "task_id": record.get("task_id"),
               "freeze_authority": record.get("freeze_authority"), "obligations": record.get("obligations")}
    return sha256_json(payload)


def parse_pre_qa_manifest(path: Path) -> dict[str, Any]:
    text = path.read_text(encoding="utf-8")
    start = text.find("### Frozen Pre-QA obligations")
    if start < 0:
        raise ValueError("Frozen Pre-QA obligations block is missing")
    section = text[start:]
    next_section = section.find("\n## ", 4)
    if next_section >= 0:
        section = section[:next_section]

    def field(pattern: str, label: str) -> str:
        match = re.search(pattern, section)
        if not match:
            raise ValueError(f"{label} is missing")
        return match.group(1).strip()

    schema = field(r"\*\*pre_qa_schema:\*\*\s*`([^`]+)`", "pre_qa_schema")
    frozen = field(r"\*\*pre_qa_obligations_frozen:\*\*\s*([^\r\n]+)", "pre_qa_obligations_frozen")
    authority = field(r"\*\*pre_qa_freeze_authority:\*\*\s*([^\r\n]+)", "pre_qa_freeze_authority")
    task_revision = field(r"\*\*pre_qa_task_revision:\*\*\s*`([^`]+)`", "pre_qa_task_revision")
    source_commit = field(r"\*\*pre_qa_source_commit:\*\*\s*`([^`]+)`", "pre_qa_source_commit")
    approval_reference = field(r"\*\*pre_qa_researcher_approval_reference:\*\*\s*`([^`]+)`", "pre_qa_researcher_approval_reference")
    declared_digest = field(r"\*\*pre_qa_obligation_digest:\*\*\s*`([0-9a-f]{64})`", "pre_qa_obligation_digest")
    block = re.search(r"```json\s*(\{.*?\})\s*```", section, re.DOTALL)
    if not block:
        raise ValueError("machine-readable Pre-QA obligation JSON is missing")
    data = json.loads(block.group(1))
    if data.get("schema") != schema:
        raise ValueError("Pre-QA JSON schema does not match frozen manifest metadata")
    data.update({"schema": schema, "frozen": frozen == "YES", "freeze_authority": authority,
                 "declared_digest": declared_digest, "task_revision": task_revision,
                 "source_commit": source_commit, "researcher_approval_reference": approval_reference})
    return data


def _split_target(target: str) -> tuple[str, str | None]:
    path, separator, selector = str(target).partition("#")
    return normalize_repo_path(path), selector if separator else None


def _read_target_json(root: Path, target: str) -> tuple[Any, str | None]:
    path, selector = _split_target(target)
    value = json.loads((root / Path(*PurePosixPath(path).parts)).read_text(encoding="utf-8"))
    if selector:
        if "/" in selector or selector not in value:
            raise KeyError(selector)
        value = value[selector]
    return value, selector


def validate_pre_qa_record(record: Mapping[str, Any]) -> list[str]:
    errors = []
    if record.get("schema") != PRE_QA_SCHEMA:
        errors.append("unsupported Pre-QA schema")
    if record.get("frozen") is not True:
        errors.append("obligations are not frozen")
    if not record.get("freeze_authority") or "Orchestrator" not in str(record.get("freeze_authority")):
        errors.append("freeze authority is missing")
    if record.get("declared_digest") != pre_qa_obligation_digest(record):
        errors.append("frozen obligation digest mismatch")
    obligations = record.get("obligations")
    if not isinstance(obligations, list) or not obligations:
        return errors + ["obligations must be a nonempty list"]
    seen = set()
    for index, obligation in enumerate(obligations):
        requirement_id = obligation.get("requirement_id")
        if not requirement_id or requirement_id in seen:
            errors.append(f"obligations[{index}] has missing or duplicate requirement_id")
        seen.add(requirement_id)
        if obligation.get("verification_type") not in PRE_QA_TYPES:
            errors.append(f"{requirement_id or index} has unsupported verification_type")
        if obligation.get("required") is not True:
            errors.append(f"{requirement_id or index} frozen required obligation was weakened")
        if not obligation.get("target"):
            errors.append(f"{requirement_id or index} target is missing")
    return errors


def _run_pre_qa_test_target(root: Path, target: str) -> tuple[bool, str]:
    if not isinstance(target, str) or not target:
        return False, "test target must be a nonempty string"
    discovery_prefix = "discover:"
    discovery = target.startswith(discovery_prefix)
    if discovery:
        match = re.fullmatch(r"discover:tests/([A-Za-z_][A-Za-z0-9_]*\.py)", target)
        if match is None:
            return False, "discovery target must be exactly discover:tests/<exact_file>.py"
        basename = match.group(1)
        repo = Path(root).resolve()
        tests_directory = (repo / "tests").resolve()
        try:
            tests_directory.relative_to(repo)
        except ValueError:
            return False, "tests directory escapes repository root"
        test_file = tests_directory / basename
        if not test_file.is_file():
            return False, f"discovery test file is missing: tests/{basename}"
        if test_file.resolve().parent != tests_directory:
            return False, f"discovery test file is not directly under tests: tests/{basename}"
        command = [sys.executable, "-m", "unittest", "discover", "-s", "tests", "-p", basename, "-v"]
    else:
        command = [sys.executable, "-m", "unittest", target, "-v"]
    completed = subprocess.run(command, cwd=Path(root).resolve(), capture_output=True, text=True,
                               timeout=120, check=False)
    if not discovery:
        tail = (completed.stderr or completed.stdout).strip().splitlines()[-1:] or ["no output"]
        return completed.returncode == 0, tail[0]

    output = "\n".join(part for part in (completed.stdout, completed.stderr) if part)
    counts = re.findall(r"^Ran ([0-9]+) tests? in ", output, flags=re.MULTILINE)
    if len(counts) != 1:
        return False, "unittest discovery did not report exactly one parsed test count"
    count = int(counts[0])
    if count == 0:
        return False, "unittest discovery ran zero tests"
    if completed.returncode != 0:
        return False, f"unittest discovery failed with exit code {completed.returncode} after {count} tests"
    return True, f"unittest discovery passed: Ran {count} tests"


def _pre_qa_trust_failure(record: Mapping[str, Any], errors: Sequence[str],
                          anchor_digest: str | None = None) -> dict[str, Any]:
    return {"result": "PRE_QA_NOT_READY", "failed_required_ids": ["PRE_QA_TRUST_ANCHOR"],
            "evidence": [{"requirement_id": "PRE_QA_TRUST_ANCHOR", "passed": False,
                          "detail": "; ".join(errors)}],
            "candidate_obligation_digest": pre_qa_obligation_digest(record),
            "approved_anchor_digest": anchor_digest,
            "freeze_authority": record.get("freeze_authority")}


def run_pre_qa_gate(root: Path, record: Mapping[str, Any], *, approved_anchor: Path | None = None,
                    expected_anchor_digest: str | None = None,
                    test_runner: Any = None, path_unchanged_checker: Any = None) -> dict[str, Any]:
    if approved_anchor is None or not expected_anchor_digest:
        return _pre_qa_trust_failure(record, ["approved anchor and caller-supplied expected digest are required"])
    try:
        anchor = json.loads(Path(approved_anchor).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        return _pre_qa_trust_failure(record, [f"approved anchor unavailable or invalid: {type(exc).__name__}: {exc}"])
    actual_anchor_digest = sha256_json(anchor)
    trust_errors = []
    if not re.fullmatch(r"[0-9a-f]{64}", str(expected_anchor_digest)):
        trust_errors.append("caller-supplied expected anchor digest is not a SHA-256 hex digest")
    if actual_anchor_digest != expected_anchor_digest:
        trust_errors.append("canonical approved anchor digest mismatch")
    if anchor.get("schema") != PRE_QA_ANCHOR_SCHEMA:
        trust_errors.append("unsupported approved anchor schema")
    tuple_fields = ("task_id", "task_revision", "trust_design_revision", "source_commit",
                    "researcher_approval_reference")
    if any(not anchor.get(field) for field in tuple_fields):
        trust_errors.append("approved anchor tuple is incomplete")
    if not re.fullmatch(r"[0-9a-f]{40}", str(anchor.get("source_commit", ""))):
        trust_errors.append("approved anchor source commit is not an exact commit hash")
    comparisons = {
        "task_id": record.get("task_id"), "task_revision": record.get("task_revision"),
        "source_commit": record.get("source_commit"),
        "researcher_approval_reference": record.get("researcher_approval_reference"),
    }
    for field, candidate_value in comparisons.items():
        if candidate_value != anchor.get(field):
            trust_errors.append(f"candidate {field} does not match approved anchor")
    if record.get("obligations") != anchor.get("obligations"):
        trust_errors.append("candidate obligations do not match approved anchor")
    trust_errors.extend(validate_pre_qa_record(record))
    if trust_errors:
        return _pre_qa_trust_failure(record, trust_errors, actual_anchor_digest)

    verified_record = dict(record)
    verified_record["obligations"] = anchor["obligations"]

    def default_path_checker(target: str, reference: str) -> tuple[bool, str]:
        path, selector = _split_target(target)
        if selector:
            return False, "path_unchanged does not accept a selector"
        diff = subprocess.run(["git", "diff", "--quiet", reference, "--", path], cwd=root, check=False)
        status = subprocess.run(["git", "status", "--porcelain", "--untracked-files=all", "--", path],
                                cwd=root, capture_output=True, text=True, check=False)
        passed = diff.returncode == 0 and status.returncode == 0 and not status.stdout.strip()
        return passed, "unchanged" if passed else "path differs from reference or working tree"

    runner = test_runner or (lambda target: _run_pre_qa_test_target(root, target))
    path_checker = path_unchanged_checker or default_path_checker
    evidence = []
    for obligation in verified_record["obligations"]:
        kind, target = obligation["verification_type"], obligation["target"]
        passed, detail = False, ""
        try:
            path, selector = _split_target(target)
            disk_path = root / Path(*PurePosixPath(path).parts)
            if kind == "file_exists":
                passed, detail = disk_path.is_file(), path
            elif kind == "config_key_exists":
                _, selector = _read_target_json(root, target)
                passed, detail = bool(selector), selector or "selector missing"
            elif kind == "schema_valid":
                value, selector = _read_target_json(root, target)
                errors = validate_registry(value) if path.endswith("class_a_patterns.json") and selector is None else ["unsupported schema target"]
                passed, detail = not errors, "; ".join(errors) if errors else "schema valid"
            elif kind == "value_equals":
                value, _ = _read_target_json(root, target)
                passed, detail = value == obligation.get("expected"), "exact value match" if value == obligation.get("expected") else "actual value differs"
            elif kind == "test_exists":
                if not selector:
                    raise ValueError("test_exists requires file#test_name")
                passed = f"def {selector}(" in disk_path.read_text(encoding="utf-8")
                detail = selector if passed else "named test function missing"
            elif kind == "test_passes":
                if selector:
                    raise ValueError("test_passes requires a unittest dotted name")
                passed, detail = runner(target)
            elif kind == "path_unchanged":
                passed, detail = path_checker(target, str(obligation.get("reference", "")))
        except (OSError, ValueError, KeyError, json.JSONDecodeError, subprocess.SubprocessError) as exc:
            passed, detail = False, f"{type(exc).__name__}: {exc}"
        evidence.append({"requirement_id": obligation["requirement_id"], "passed": passed,
                         "required": True, "detail": detail})
    failed = [item["requirement_id"] for item in evidence if not item["passed"]]
    return {"result": "PRE_QA_READY" if not failed else "PRE_QA_NOT_READY",
            "failed_required_ids": failed, "evidence": evidence,
            "candidate_obligation_digest": record["declared_digest"],
            "approved_anchor_digest": actual_anchor_digest,
            "approval_tuple": {field: anchor[field] for field in tuple_fields},
            "freeze_authority": record["freeze_authority"]}


def downgrade_after_failed_audit(pattern: Mapping[str, Any], risk: str) -> dict[str, Any]:
    updated = dict(pattern)
    updated["status"] = "SUSPENDED" if risk in {"scope", "protected_domain", "unsafe_reuse"} else "REQUIRES_REVALIDATION"
    updated["downgrade_reason"] = risk
    return updated


def fingerprint(root: Path, paths: Sequence[str], metadata: Mapping[str, Any]) -> dict[str, Any]:
    entries = []
    for raw in sorted(set(paths)):
        rel = normalize_repo_path(raw)
        path = (root / Path(*PurePosixPath(rel).parts)).resolve()
        try:
            path.relative_to(root.resolve())
        except ValueError as exc:
            raise ValueError(f"path outside repository: {raw!r}") from exc
        if not path.is_file():
            raise ValueError(f"fingerprint input is not a file: {rel}")
        entries.append({"path": rel, "sha256": hashlib.sha256(path.read_bytes()).hexdigest()})
    facts = {"schema_version": 1, "files": entries, "metadata": dict(metadata)}
    return {**facts, "digest": sha256_json(facts)}


def compare_fingerprints(reference: Mapping[str, Any], current: Mapping[str, Any]) -> dict[str, Any]:
    match = bool(reference.get("digest")) and reference.get("digest") == current.get("digest")
    return {"result": "REUSE" if match else "INVALIDATE", "reference": reference.get("digest"), "current": current.get("digest")}


def validate_checkpoint(checkpoint: Mapping[str, Any]) -> list[str]:
    errors = []
    if checkpoint.get("schema_version") != 1 or not isinstance(checkpoint.get("checks"), list):
        return ["checkpoint schema_version must be 1 and checks must be a list"]
    for index, check in enumerate(checkpoint["checks"]):
        missing = [k for k in ("check_id", "status", "origin", "candidate", "reference", "domains", "dependencies", "valid", "invalidation_reason") if k not in check]
        if missing: errors.append(f"checks[{index}] missing fields: {', '.join(missing)}")
        if check.get("status") not in CHECK_STATUSES: errors.append(f"checks[{index}] invalid status")
        if check.get("status") == "PASS_REUSED":
            provenance = check.get("provenance") or {}
            required = ("source_task", "source_cycle", "source_commit", "reason", "fingerprint_facts", "dependency_facts")
            if any(not provenance.get(key) for key in required):
                errors.append(f"checks[{index}] PASS_REUSED requires complete provenance")
        if check.get("status") in {"PASS_CURRENT", "PASS_REUSED"} and not check.get("valid"):
            errors.append(f"checks[{index}] invalid PASS status")
    return errors


def save_checkpoint(path: Path, checkpoint: Mapping[str, Any]) -> None:
    errors = validate_checkpoint(checkpoint)
    if errors: raise ValueError("; ".join(errors))
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary = tempfile.mkstemp(prefix=f".{path.name}.", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as stream:
            json.dump(checkpoint, stream, sort_keys=True, indent=2)
            stream.write("\n")
            stream.flush(); os.fsync(stream.fileno())
        os.replace(temporary, path)
    except BaseException:
        try: os.unlink(temporary)
        except FileNotFoundError: pass
        raise


def load_checkpoint(path: Path) -> dict[str, Any]:
    checkpoint = json.loads(path.read_text(encoding="utf-8"))
    errors = validate_checkpoint(checkpoint)
    if errors: raise ValueError("; ".join(errors))
    return checkpoint


def repair_impact(changed_paths: Sequence[str], checkpoint: Mapping[str, Any], config: Mapping[str, Any],
                  current_fingerprints: Mapping[str, str] | None = None,
                  changed_dependencies: Sequence[str] = ()) -> dict[str, Any]:
    mapping = config.get("domain_paths", {})
    changed_domains: set[str] = set()
    uncertain = False
    for path in changed_paths:
        domains = domains_for_path(path, mapping)
        if not domains: uncertain = True
        changed_domains.update(domains)
    protected_change = bool(changed_domains & set(config.get("protected_domains", [])))
    changed_dependency_set = set(changed_dependencies)
    results = []
    for check in checkpoint.get("checks", []):
        status = check.get("status")
        action, reason = "CONTINUE", "required or previously incomplete"
        if status in {"PASS_CURRENT", "PASS_REUSED"}:
            if uncertain or protected_change:
                action, reason = "UNCERTAIN", "changed path has no declared domain mapping"
                if protected_change:
                    reason = "repair touches a protected domain"
            elif set(check.get("domains", [])) & changed_domains:
                action, reason = "INVALIDATE", "repair intersects check domain"
            elif set(check.get("dependencies", [])) & changed_dependency_set:
                action, reason = "INVALIDATE", "repair changes a check dependency"
            elif current_fingerprints is not None and check.get("fingerprint_digest") and current_fingerprints.get(check["check_id"]) != check.get("fingerprint_digest"):
                action, reason = "INVALIDATE", "fingerprint changed"
            else:
                action, reason = "REUSE", "repair is unrelated and fingerprint facts remain valid"
        elif status == "FAIL":
            action, reason = "CONTINUE", "failed check must run first"
        results.append({"check_id": check.get("check_id"), "action": action, "reason": reason})
    return {"result": "UNCERTAIN" if any(r["action"] == "UNCERTAIN" for r in results) else "DETERMINATE",
            "changed_domains": sorted(changed_domains), "changed_dependencies": sorted(changed_dependency_set),
            "checks": results}


def resume_plan(checkpoint: Mapping[str, Any], *, repaired_runtime_candidate: bool = False) -> list[str]:
    priority = {"FAIL": 0, "INVALIDATED": 1, "NOT_EXECUTED": 2}
    selected = sorted((c for c in checkpoint.get("checks", []) if c.get("status") in priority),
                      key=lambda c: (priority[c["status"]], c.get("check_id", "")))
    result = [c["check_id"] for c in selected]
    if repaired_runtime_candidate and "final_confidence_gate" not in result:
        result.append("final_confidence_gate")
    return result


def make_reuse_evidence(*, check_id: str, source_task: str, source_cycle: int, source_commit: str,
                        current_candidate: str, fingerprint_facts: Mapping[str, Any],
                        dependency_facts: Mapping[str, Any], reason: str) -> dict[str, Any]:
    evidence = {"schema_version": 1, "check_id": check_id, "status": "PASS_REUSED",
                "source_task": source_task, "source_cycle": source_cycle, "source_commit": source_commit,
                "current_candidate": current_candidate, "fingerprint_facts": dict(fingerprint_facts),
                "dependency_facts": dict(dependency_facts), "reason": reason}
    evidence["evidence_digest"] = sha256_json(evidence)
    return evidence


def next_repair_counter(current: int) -> dict[str, Any]:
    if not isinstance(current, int) or isinstance(current, bool) or not 0 <= current <= 3:
        raise ValueError("repair counter must be an integer from 0 through 3")
    updated = min(3, current + 1)
    return {"count": updated, "circuit_breaker": "TRIPPED" if updated == 3 else "OPEN"}


def _read_json(path: str) -> Any:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    validate = sub.add_parser("validate-registry"); validate.add_argument("registry")
    transition = sub.add_parser("transition"); transition.add_argument("current"); transition.add_argument("proposed")
    eligible = sub.add_parser("eligibility"); eligible.add_argument("task"); eligible.add_argument("registry"); eligible.add_argument("actual_paths"); eligible.add_argument("current"); eligible.add_argument("config")
    scope = sub.add_parser("scope"); scope.add_argument("request"); scope.add_argument("config")
    sample = sub.add_parser("sample"); sample.add_argument("task_id"); sample.add_argument("baseline_digest"); sample.add_argument("pattern_id"); sample.add_argument("version"); sample.add_argument("--percent", type=int, default=20)
    audit = sub.add_parser("audit-required"); audit.add_argument("triggers"); audit.add_argument("--sampled", action="store_true")
    full = sub.add_parser("full-regression-required"); full.add_argument("triggers")
    pre_qa = sub.add_parser("pre-qa"); pre_qa.add_argument("manifest"); pre_qa.add_argument("--root", default=".")
    pre_qa.add_argument("--approved-anchor"); pre_qa.add_argument("--expected-anchor-digest")
    fp = sub.add_parser("fingerprint"); fp.add_argument("root"); fp.add_argument("--path", action="append", required=True); fp.add_argument("--metadata-json", default="{}")
    compare = sub.add_parser("compare-fingerprints"); compare.add_argument("reference"); compare.add_argument("current")
    cp = sub.add_parser("validate-checkpoint"); cp.add_argument("checkpoint")
    impact = sub.add_parser("repair-impact"); impact.add_argument("changed_paths"); impact.add_argument("checkpoint"); impact.add_argument("config"); impact.add_argument("--current-fingerprints"); impact.add_argument("--changed-dependencies")
    resume = sub.add_parser("resume-plan"); resume.add_argument("checkpoint"); resume.add_argument("--repaired-runtime-candidate", action="store_true")
    downgrade = sub.add_parser("downgrade"); downgrade.add_argument("pattern"); downgrade.add_argument("risk")
    reuse = sub.add_parser("reuse-evidence"); reuse.add_argument("facts")
    args = parser.parse_args(argv)
    if args.command == "validate-registry":
        result = {"valid": not (errors := validate_registry(_read_json(args.registry))), "errors": errors}
    elif args.command == "transition":
        result = guard_transition(_read_json(args.current), _read_json(args.proposed))
    elif args.command == "eligibility":
        config = _read_json(args.config)
        result = evaluate_eligibility(_read_json(args.task), _read_json(args.registry), _read_json(args.actual_paths),
                                      _read_json(args.current), config.get("domain_paths", {}))
    elif args.command == "scope":
        request, config = _read_json(args.request), _read_json(args.config)
        result = check_scope(request.get("paths", []), allowed_paths=request.get("allowed_paths", []),
                             forbidden_paths=request.get("forbidden_paths", []), allowed_domains=request.get("allowed_domains", []),
                             protected_domains=request.get("protected_domains", []), domain_paths=config.get("domain_paths", {}))
    elif args.command == "sample":
        result = sample_audit(args.task_id, args.baseline_digest, args.pattern_id, args.version, args.percent)
    elif args.command == "audit-required":
        result = expanded_audit_required(_read_json(args.triggers), args.sampled)
    elif args.command == "full-regression-required":
        result = full_regression_required(_read_json(args.triggers))
    elif args.command == "pre-qa":
        result = run_pre_qa_gate(Path(args.root).resolve(), parse_pre_qa_manifest(Path(args.manifest)),
                                 approved_anchor=Path(args.approved_anchor) if args.approved_anchor else None,
                                 expected_anchor_digest=args.expected_anchor_digest)
    elif args.command == "fingerprint":
        result = fingerprint(Path(args.root), args.path, json.loads(args.metadata_json))
    elif args.command == "compare-fingerprints":
        result = compare_fingerprints(_read_json(args.reference), _read_json(args.current))
    elif args.command == "validate-checkpoint":
        errors = validate_checkpoint(_read_json(args.checkpoint)); result = {"valid": not errors, "errors": errors}
    elif args.command == "repair-impact":
        result = repair_impact(_read_json(args.changed_paths), _read_json(args.checkpoint), _read_json(args.config),
                               _read_json(args.current_fingerprints) if args.current_fingerprints else None,
                               _read_json(args.changed_dependencies) if args.changed_dependencies else ())
    elif args.command == "resume-plan":
        result = {"checks": resume_plan(_read_json(args.checkpoint), repaired_runtime_candidate=args.repaired_runtime_candidate)}
    elif args.command == "downgrade":
        result = downgrade_after_failed_audit(_read_json(args.pattern), args.risk)
    else:
        result = make_reuse_evidence(**_read_json(args.facts))
    print(json.dumps(result, sort_keys=True))
    failed_results = {"PRE_QA_NOT_READY", "CLASS_A_INELIGIBLE", "SCOPE_VIOLATION"}
    return 0 if result.get("valid", True) and result.get("result") not in failed_results else 1


if __name__ == "__main__":
    raise SystemExit(main())
