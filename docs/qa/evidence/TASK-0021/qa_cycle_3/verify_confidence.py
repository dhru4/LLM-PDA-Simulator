"""Final deterministic TASK-0021 cycle-3 QA evidence audit; QA-only."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import subprocess
import zipfile


HERE = Path(__file__).resolve().parent
REPO = HERE.parents[4]
SRC = REPO / "extension" / "llm_pda.simulator"
PACKAGE = HERE / "isolated" / "llm_pda.simulator"
ZIP = HERE / "synthetic_qa_extension.zip"
PRIOR = REPO / "docs" / "qa" / "evidence" / "TASK-0021" / "qa_cycle_2"


def read(path: Path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def check(name: str, passed: bool, observed):
    checks.append({"name": name, "status": "PASS" if passed else "FAIL", "observed": observed})


checks = []
gate = read(HERE / "independent_pre_qa.json")
check("independent_r2_gate", gate["result"] == "PRE_QA_READY" and len(gate["evidence"]) == 19
      and not gate["failed_required_ids"] and gate["approved_anchor_digest"]
      == "481797c498aec9956bc272cfff7f48ad721c9494dec6b6d10a0574ae640aa00e",
      {"result": gate["result"], "obligations": len(gate["evidence"])})

prior_fp = read(PRIOR / "candidate_fingerprint.json")
files = {p.relative_to(SRC).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
         for p in SRC.rglob("*") if p.is_file() and "__pycache__" not in p.parts
         and p.suffix not in (".pyc", ".pyo")}
fingerprint = hashlib.sha256(json.dumps(files, sort_keys=True).encode()).hexdigest()
check("current_source_fingerprint", fingerprint == prior_fp["source_tree_sha256"]
      and len(files) == prior_fp["file_count"],
      {"digest": fingerprint, "files": len(files)})
doc_hash = hashlib.sha256((REPO / "docs" / "WARNING_STIMULI.md").read_bytes()).hexdigest()
check("current_r2_documentation", doc_hash == prior_fp["warning_stimuli_doc_sha256"], doc_hash)

with zipfile.ZipFile(ZIP) as zf:
    names = set(zf.namelist())
    identity = all((PACKAGE / name).is_file() and zf.read(name) == (PACKAGE / name).read_bytes()
                   for name in names)
check("synthetic_zip_byte_identity_after_edges", identity,
      {"entries": len(names), "sha256": hashlib.sha256(ZIP.read_bytes()).hexdigest()})

smoke = [read(p) for p in (PRIOR / "kit_smoke").glob("*/wrapper_evidence.json")]
check("cycle2_smoke_checkpoint", len(smoke) == 1 and smoke[0]["status"] == "PASS",
      [(x["run_id"], x["status"]) for x in smoke])

prior_wrappers = [read(p) for p in (PRIOR / "tier3_kit").glob("*/wrapper_evidence.json")]
prior_valid = [x for x in prior_wrappers if x["status"] == "PASS" and x["run_id"]
               not in ("20260929T200712405Z-6e2024dbbb4942a4a4da6ed8711ea54e",)]
check("cycle2_valid_unchanged_checkpoints", len(prior_valid) == 6,
      [(x["run_id"], x["status"]) for x in prior_valid])

current_tier3 = [read(p) for p in (HERE / "tier3_kit").glob("*/wrapper_evidence.json")]
provider = [x for x in current_tier3 if x.get("schema") == "llm_pda_task_0018_probe_wrapper_v1"]
related = [x for x in current_tier3 if x.get("schema") == "llm_pda_task_0017_probe_wrapper_v1"]
check("provider_failure_replay_and_confidence", len(provider) == 3 and all(
      x["status"] == "PASS" and x["probe_status"] == "PASS" and x["process_exit_code"] == 0
      and x["run_end_pass_marker"] and not x["unexpected_error_lines"] for x in provider),
      [(x["run_id"], x["status"], x["process_exit_code"]) for x in provider])
check("related_external_regressions", len(related) == 2 and all(
      x["status"] == "PASS" and x["process_exit_code"] == 0 for x in related),
      [(x["run_id"], x["status"]) for x in related])

current_tier4 = [read(p) for p in (HERE / "tier4_kit").glob("*/wrapper_evidence.json")]
check("tier4_runtime_edges", len(current_tier4) == 2 and all(
      x["status"] == "PASS" and x["probe_status"] == "PASS" and x["process_exit_code"] == 0
      for x in current_tier4),
      [(x["run_id"], x["status"]) for x in current_tier4])

try:
    active_kit = subprocess.check_output(["powershell", "-NoProfile", "-Command",
                                          "@(Get-Process -Name kit -ErrorAction SilentlyContinue).Count"],
                                         text=True, timeout=15).strip()
except Exception as exc:
    active_kit = f"unavailable:{type(exc).__name__}"
check("no_residual_kit_process", active_kit == "0", active_kit)

result = {"schema": "llm_pda_task_0021_cycle3_confidence_v1", "checks": checks,
          "status": "PASS" if all(x["status"] == "PASS" for x in checks) else "FAIL",
          "physical_audibility_unverified": True}
(HERE / "confidence_gate.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
print(result["status"], len(checks), "checks")
for item in checks:
    if item["status"] != "PASS":
        print("FAIL", item["name"], item["observed"])
raise SystemExit(0 if result["status"] == "PASS" else 1)
