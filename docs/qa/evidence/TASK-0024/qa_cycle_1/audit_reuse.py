"""Machine-generated dependency audit of cycle-0 PASS checkpoints."""
import json
from pathlib import Path
import re

OUT = Path(__file__).resolve().parent
OLD = OUT.parent / "qa_cycle_0"
fingerprint = json.loads((OUT / "fingerprint.json").read_text(encoding="utf-8"))
gate = json.loads((OUT / "pre_qa_replay.json").read_text(encoding="utf-8-sig"))
modes = ("tier2_feature", "tier3_regression", "tier3_disabled", "tier3_external",
         "tier3_research", "tier3_update_keep")
checkpoints = []
for mode in modes:
    folders = sorted((OLD / mode).glob("*/"))
    if len(folders) != 1:
        raise RuntimeError(f"Expected one cycle-0 checkpoint for {mode}: {folders}")
    folder = folders[0]
    wrapper = json.loads((folder / "wrapper_evidence.json").read_text(encoding="utf-8"))
    probe = json.loads((folder / "probe_evidence.json").read_text(encoding="utf-8"))
    log = (folder / "kit_run.log").read_text(encoding="utf-8", errors="replace")
    errors = [line for line in log.splitlines() if re.search(r"\[Error\]|PROBE_FAILURE|Assertion \(", line)]
    passed = (wrapper["status"] == "PASS" and wrapper["exit_code"] == 0
              and not wrapper["timed_out"] and probe["status"] == "PASS"
              and all(item["status"] == "PASS" for item in probe["checks"])
              and not errors)
    checkpoints.append({"mode": mode, "run_id": wrapper["run_id"],
                        "decision": "PASS_REUSED" if passed else "INVALIDATED",
                        "probe_checks": len(probe["checks"]), "unexpected_errors": errors[:10]})
result = {"schema": "task_0024_cycle_1_reuse_audit_v1",
          "fingerprint_pass": fingerprint["pass"],
          "trust_gate_pass": gate["result"] == "PRE_QA_READY"
          and gate["approved_anchor_digest"] == "102c9e2fa672fc804f9149246eb7aa4324c845e7cf0f67a3311cb327470b805d",
          "checkpoints": checkpoints}
result["pass"] = (result["fingerprint_pass"] and result["trust_gate_pass"]
                  and all(c["decision"] == "PASS_REUSED" for c in checkpoints))
(OUT / "reuse_audit.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
print("PASS" if result["pass"] else "FAIL", OUT / "reuse_audit.json")
raise SystemExit(0 if result["pass"] else 1)
