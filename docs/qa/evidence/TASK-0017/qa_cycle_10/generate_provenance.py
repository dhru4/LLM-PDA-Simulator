"""Generate cycle-9 unchanged-candidate and Tier-1/Tier-2 reuse evidence."""

from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path


ROOT = Path(__file__).resolve().parents[5]
HERE = Path(__file__).resolve().parent
CYCLE4 = HERE.parent / "qa_cycle_4"
EXPECTED_AGGREGATE = "8ed3ab53b9370b04edffb586f3ae6345b5c7ac1ddb193b78c20b346a6758023d"
EXPECTED_COUNT = 131
EXPECTED_ZIP = "8ca8a9cd6fe516a6c1d79f141dc9ee1a686f3d8d66aabdeec737a7e3cca33060"
EXPECTED_ANCHOR = "0cc504e99b21b9683be2697dcb6b721a3539523bd98dd6c25f0efc80426f8d14"
EXPECTED_OBLIGATION = "e073f185af1698d1152c707ae2156f198f46a99d9b1a539f1e3a8a76547b0aad"


def load(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8-sig"))


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


cycle4_before = load(CYCLE4 / "candidate_fingerprint_before.json")
cycle4_after = load(CYCLE4 / "candidate_fingerprint_after.json")
cycle4_summary = load(CYCLE4 / "qa_summary.json")
initial_gate = load(CYCLE4 / "independent_pre_qa_replay.json")
final_gate = load(CYCLE4 / "final_confidence_gate.json")
tier2_wrapper = load(
    CYCLE4
    / "tier2_smoke"
    / "20260920T005517276Z-31efb002e57947e7ae3ebf89735413b7"
    / "wrapper_evidence.json"
)

current_files = []
changed = []
for expected in cycle4_after["files"]:
    rel = expected["path"]
    actual = sha256(ROOT / rel)
    current_files.append({"path": rel, "sha256": actual})
    if actual != expected["sha256"]:
        changed.append(
            {"path": rel, "expected_sha256": expected["sha256"], "actual_sha256": actual}
        )

zip_path = ROOT / "dist" / "llm_pda.simulator-0.8.0.zip"
zip_digest = sha256(zip_path)
cycle4_aggregate_valid = all(
    candidate["aggregate_sha256"] == EXPECTED_AGGREGATE
    and candidate["file_count"] == EXPECTED_COUNT
    for candidate in (cycle4_before, cycle4_after)
)
fingerprint_match = cycle4_aggregate_valid and not changed and len(current_files) == EXPECTED_COUNT

fingerprint = {
    "schema": "llm_pda_qa_candidate_fingerprint_v1",
    "qa_cycle": 10,
    "captured_utc": datetime.now(timezone.utc).isoformat(),
    "source_commit": "d38f29ae01b1c670eeb8e90c6ed005a7ba93ff23",
    "aggregate_sha256": EXPECTED_AGGREGATE if fingerprint_match else None,
    "file_count": len(current_files),
    "matches_expected_cycle4_fingerprint": fingerprint_match,
    "changed_files": changed,
    "files": current_files,
}
(HERE / "candidate_fingerprint_before.json").write_text(
    json.dumps(fingerprint, indent=2) + "\n", encoding="utf-8"
)

initial_gate_status = (
    initial_gate.get("result") or initial_gate.get("status") or initial_gate.get("overall_status")
)
final_gate_status = (
    final_gate.get("result") or final_gate.get("status") or final_gate.get("overall_status")
)
reuse = {
    "schema": "llm_pda_task_0017_cycle10_reuse_provenance_v1",
    "qa_cycle": 10,
    "captured_utc": datetime.now(timezone.utc).isoformat(),
    "candidate": {
        "expected_aggregate_sha256": EXPECTED_AGGREGATE,
        "expected_file_count": EXPECTED_COUNT,
        "cycle4_before_after_exact": cycle4_aggregate_valid,
        "current_all_per_file_hashes_exact": not changed,
        "current_changed_file_count": len(changed),
        "current_match": fingerprint_match,
    },
    "frozen_gate": {
        "initial_status": initial_gate_status,
        "final_status": final_gate_status,
        "expected_independent_anchor_sha256": EXPECTED_ANCHOR,
        "expected_obligation_digest": EXPECTED_OBLIGATION,
        "cycle4_summary_anchor_sha256": cycle4_summary["gate"]["anchor_sha256"],
        "cycle4_summary_obligation_digest": cycle4_summary["gate"]["candidate_obligation_digest"],
    },
    "tier_1": {
        "status": "PASS_REUSED",
        "source": "qa_cycle_4/qa_summary.json",
        "source_status": cycle4_summary["tiers"]["tier_1"]["status"],
        "full_unittest_count": cycle4_summary["tiers"]["tier_1"]["full_unittest_count"],
        "expected_zip_sha256": EXPECTED_ZIP,
        "current_zip_sha256": zip_digest,
        "zip_exact": zip_digest == EXPECTED_ZIP,
    },
    "tier_2": {
        "status": "PASS_REUSED",
        "source": "qa_cycle_4/tier2_smoke/20260920T005517276Z-31efb002e57947e7ae3ebf89735413b7/wrapper_evidence.json",
        "runtime_run_id": tier2_wrapper["run_id"],
        "wrapper_status": tier2_wrapper["status"],
        "natural_zero_exit": tier2_wrapper["pass_gates"]["natural_zero_exit"],
        "all_required_checks_pass": tier2_wrapper["pass_gates"]["all_required_checks_pass"],
        "no_timeout_or_forced_termination": tier2_wrapper["pass_gates"]["no_timeout_or_forced_termination"],
    },
}
reuse["reuse_valid"] = all(
    [
        fingerprint_match,
        initial_gate_status == "PRE_QA_READY",
        final_gate_status == "PRE_QA_READY",
        cycle4_summary["gate"]["anchor_sha256"] == EXPECTED_ANCHOR,
        cycle4_summary["gate"]["candidate_obligation_digest"] == EXPECTED_OBLIGATION,
        cycle4_summary["tiers"]["tier_1"]["status"] == "PASS",
        zip_digest == EXPECTED_ZIP,
        tier2_wrapper["status"] == "PASS",
        tier2_wrapper["pass_gates"]["natural_zero_exit"],
        tier2_wrapper["pass_gates"]["all_required_checks_pass"],
        tier2_wrapper["pass_gates"]["no_timeout_or_forced_termination"],
    ]
)
(HERE / "reuse_provenance.json").write_text(
    json.dumps(reuse, indent=2) + "\n", encoding="utf-8"
)

if not reuse["reuse_valid"]:
    raise SystemExit("Cycle-9 reuse provenance validation failed")
print(
    f"PASS: {len(current_files)} candidate files exact; aggregate={EXPECTED_AGGREGATE}; "
    f"Tier1/Tier2 reusable; ZIP={zip_digest}"
)
