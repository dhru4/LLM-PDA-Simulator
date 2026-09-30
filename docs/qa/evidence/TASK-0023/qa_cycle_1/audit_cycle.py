"""Independent QA-cycle evidence audit. No simulator code is modified."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys


OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[4]
EXPECTED_ANCHOR = "508a88697f7d2c2abefef2b62e124cc7359ef66d63b9c489a96df392a826645c"
MODES = {
    "tier2_feature": "fixed",
    "tier3_external": "external",
    "tier3_research": "research",
    "tier3_disabled": "disabled",
    "tier3_regression": "regression",
    "tier3_ui": "ui",
    "tier4_stale": "edge_stale",
    "tier4_external": "edge_external",
    "tier4_research": "research_edge",
    "tier4_asset": "asset_edge",
}


def main():
    preqa = subprocess.run(
        [sys.executable, "tools/qa/qa_harness.py", "pre-qa",
         "docs/tasks/active/TASK-0023-frozen-warning-preparation.md", "--root", ".",
         "--approved-anchor", "docs/qa/pre_qa_anchors/TASK-0023-v1.json",
         "--expected-anchor-digest", EXPECTED_ANCHOR],
        cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
    )
    (OUT / "independent_pre_qa_replay.json").write_bytes(preqa.stdout)
    (OUT / "independent_pre_qa_replay.stderr.log").write_bytes(preqa.stderr)
    gate = json.loads(preqa.stdout)
    checks = {"pre_qa": preqa.returncode == 0 and gate["result"] == "PRE_QA_READY"
              and gate["approved_anchor_digest"] == EXPECTED_ANCHOR
              and len(gate["evidence"]) == 23}
    tier1 = json.loads((OUT / "tier1_summary.json").read_text(encoding="utf-8"))
    checks["tier1"] = len(tier1) == 4 and all(item["exit_code"] == 0 for item in tier1)
    smoke_runs = sorted((OUT / "tier2_smoke").glob("*/wrapper_evidence.json"))
    smoke = json.loads(smoke_runs[-1].read_text(encoding="utf-8")) if smoke_runs else {}
    checks["standard_smoke"] = smoke.get("status") == "PASS" and smoke.get("process_exit_code") == 0
    selected_runs = {}
    for tier, mode in MODES.items():
        paths = sorted((OUT / tier).glob("*/wrapper_evidence.json"))
        passing = []
        for path in paths:
            wrapper = json.loads(path.read_text(encoding="utf-8"))
            if wrapper.get("status") == "PASS":
                passing.append(path)
        if not passing:
            checks[tier] = False
            continue
        path = passing[-1]
        wrapper = json.loads(path.read_text(encoding="utf-8"))
        probe = json.loads((path.parent / "probe_evidence.json").read_text(encoding="utf-8"))
        kit_log_path = path.parent / "kit_run.log"
        kit_log = kit_log_path.read_text(encoding="utf-8", errors="replace")
        run_id = wrapper["run_id"]
        begin = kit_log.find(f"LLM_PDA_TASK0023 RUN_START run_id={run_id}")
        end = kit_log.find(f"LLM_PDA_TASK0023 RUN_END run_id={run_id} status=PASS", begin)
        run_text = kit_log[begin:] if begin >= 0 and end > begin else ""
        errors = [line[:300] for line in run_text.splitlines()
                  if "[Error]" in line or "[Fatal]" in line or "Traceback (most recent call last)" in line]
        checks[tier] = (wrapper["exit_code"] == 0 and not wrapper["timed_out"]
                        and probe["status"] == "PASS" and probe["mode"] == mode
                        and all(item["status"] == "PASS" for item in probe["checks"])
                        and begin >= 0 and end > begin and not errors)
        selected_runs[tier] = {"run_id": run_id, "checks": len(probe["checks"]),
                               "path": str(path.parent), "kit_log_sha256":
                               hashlib.sha256(kit_log_path.read_bytes()).hexdigest(),
                               "unexpected_error_samples": errors}
    result = {"status": "PASS" if all(checks.values()) else "FAIL",
              "checks": checks, "selected_runs": selected_runs,
              "tier1_commands": tier1,
              "standard_smoke_run_id": smoke.get("run_id")}
    (OUT / "qa_cycle_1_audit.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(result["status"], {key: value for key, value in checks.items() if not value})
    return 0 if result["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
