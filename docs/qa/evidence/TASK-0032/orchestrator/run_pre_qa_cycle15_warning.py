"""Root-owned read-only gate. No approval-anchor creation/update facility."""
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[5]
sys.path.insert(0, str(ROOT))
from tools.qa import qa_harness as q

ANCHOR = Path("C:/Users/Dhru/.codex/visualizations/2026/10/07/01a11432-1596-7fc2-a2e5-e6fe562ebbaa/task32-xr7-preqa-anchor-trust-complete.json")
EXPECTED = "5ba451b66c3a12edc94310dfafd8e1762fdef9147c81763c88b83a66d52c783a"
WARNING_ANCHOR = Path("C:/Users/Dhru/.codex/visualizations/2026/10/07/01a11432-1596-7fc2-a2e5-e6fe562ebbaa/task32-cycle15-warning-anchor.json")
WARNING_EXPECTED = "62563f71765e1433688ecac19ad1194f1518b3636ceafe7be2ea860514f9ae18"
PINNED = {
    "docs/qa/evidence/TASK-0032/orchestrator/approved_scope_cycle15_warning.json": "3800866071c8089f1cb7ae0151f1ffde568af6643da781a12f5f31636ff01b9e",
    "docs/qa/evidence/TASK-0032/orchestrator/warning_pre_qa_obligations.json": "40d195000b2c8fc0591e83f43f62f50aede95a147c8eef7be810a5ea77ebda2d",
    "docs/qa/evidence/TASK-0032/research/repair_15/native_warning_view_design.md": "25ae0f33c72f0a4399e514cf2979ff1722ea73e341c1a3576aff8d5d682c24b8",
    "docs/qa/evidence/TASK-0032/implementation/repair_14/checkpoint-after.json": "52485ee2a535690dd82e7aacc069d1561d0f7acf548a6f99db515068446f75da",
    "docs/qa/evidence/TASK-0032/orchestrator/baseline_before_task7.json": "1099c4617ab5ba897e5a9f8e93796afcfd4e04219d23d4a7c6799d41fb41ea12",
    "docs/qa/evidence/TASK-0032/orchestrator/approved_scope_r1.json": "304bc8d785af7ce2c3025f64870bc65407b9ef6d0efca27c8ee1de846492f7bc",
    "docs/qa/evidence/TASK-0032/orchestrator/approved_participant_copy.json": "7a7323c264f74fb144b6e215f9cf2c410f04f1810519f707cd459bcf4853f621",
    "docs/qa/evidence/TASK-0032/orchestrator/approved_prepare_action.json": "b16a8da645b5415eefb17d5f6946344306c09c2bf117ab4b73aef10aaa40d113",
    "docs/qa/evidence/TASK-0032/research/participant-copy-proposal-r1.md": "5fe512d5259703ab821a3da18f86bd5deb94839fdd9e0aaeac7be2231e298474",
    "docs/qa/evidence/TASK-0032/research/design-r1.md": "28bf4426f024792369257c78f37d6c34b1f528922db2af32e8cdef874fdb07c2",
}
output = Path(sys.argv[1]).resolve()
assert output.is_relative_to(Path(__file__).resolve().parent) and not output.exists()

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def git(*arguments):
    return subprocess.check_output(["git", *arguments], cwd=ROOT).decode("utf-8").strip()

failures = []
for path, expected in PINNED.items():
    if not (ROOT / path).is_file() or sha(ROOT / path) != expected:
        failures.append("authority_hash:" + path)

if failures:
    result = {"result": "PRE_QA_NOT_READY", "failed_required_ids": failures, "evidence": []}
else:
    baseline = json.loads((ROOT / "docs/qa/evidence/TASK-0032/orchestrator/baseline_before_task7.json").read_text(encoding="utf-8"))
    scope = json.loads((ROOT / "docs/qa/evidence/TASK-0032/orchestrator/approved_scope_cycle15_warning.json").read_text(encoding="utf-8"))
    allowed = set(scope["modified"] + scope["added"])
    for group in ("tracked_baseline", "preexisting_untracked"):
        for path, expected in baseline[group].items():
            if path in scope["modified"]:
                continue
            disk = ROOT / path
            if not disk.is_file() or sha(disk) != expected:
                failures.append("protected_hash:" + path)
    prior = json.loads((ROOT / "docs/qa/evidence/TASK-0032/implementation/repair_14/checkpoint-after.json").read_text(encoding="utf-8"))
    for path, facts in prior["files"].items():
        if path not in scope["warning_repair_paths"]:
            if not (ROOT / path).is_file() or sha(ROOT / path) != facts["sha256"]:
                failures.append("cycle15_unrelated_source:" + path)
    # The accepted receipt also covers raw ignored QA logs absent from Git's
    # tracked/untracked inventories. This receipt itself is baseline-pinned.
    acceptance_path = "docs/qa/evidence/TASK-0031/orchestrator/manual_acceptance_20261007/acceptance.json"
    if not (ROOT / acceptance_path).is_file() or sha(ROOT / acceptance_path) != baseline["tracked_baseline"][acceptance_path]:
        failures.append("accepted_evidence_receipt")
    else:
        acceptance = json.loads((ROOT / acceptance_path).read_text(encoding="utf-8"))
        for path, expected in acceptance["prior_evidence_files"].items():
            disk = ROOT / path
            if not disk.is_file() or sha(disk) != expected:
                failures.append("accepted_task6_evidence:" + path)
    for ref, expected in baseline["refs"].items():
        if git("rev-parse", ref) != expected:
            failures.append("protected_ref:" + ref)
    if git("branch", "--show-current") != baseline["branch"] or git("rev-parse", "HEAD") != baseline["accepted_baseline"]:
        failures.append("candidate_branch_baseline")
    if git("diff", "--cached", "--name-only"):
        failures.append("unexpected_index_mutation")
    current_untracked = subprocess.check_output(["git", "ls-files", "--others", "--exclude-standard", "-z"], cwd=ROOT).decode("utf-8").split("\0")
    for path in filter(None, current_untracked):
        if path in baseline["preexisting_untracked"] or path in allowed:
            continue
        if path == "docs/tasks/active/TASK-0032-xr-task-07-participant-interface.md" or path.startswith("docs/qa/evidence/TASK-0032/"):
            continue
        failures.append("unexpected_untracked:" + path)
    if failures:
        result = {"result": "PRE_QA_NOT_READY", "failed_required_ids": failures, "evidence": []}
    else:
        manifest = ROOT / "docs/tasks/active/TASK-0032-xr-task-07-participant-interface.md"
        result = q.run_pre_qa_gate(ROOT, q.parse_pre_qa_manifest(manifest), approved_anchor=ANCHOR, expected_anchor_digest=EXPECTED)
        result["preservation"] = {"protected_baseline_count": len(baseline["tracked_baseline"]) - len(scope["modified"]), "preexisting_untracked_count": len(baseline["preexisting_untracked"]), "accepted_task6_evidence_count": len(acceptance["prior_evidence_files"]), "refs": "unchanged", "scope": "exact", "authority_files": "pinned"}
        if result["result"] == "PRE_QA_READY":
            node = "C:/Users/Dhru/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/bin/node.exe"
            cases = [str(ROOT / "clients/xr_participant/tests" / (name + ".test.mjs")) for name in ("app", "input", "media", "security")]
            completed = subprocess.run([node, "--test", "--test-reporter=tap", *cases], cwd=ROOT, capture_output=True, text=True, timeout=120, check=False)
            (output.parent / (output.stem + ".node.log")).write_text(completed.stdout + completed.stderr, encoding="utf-8")
            result["node_tests_exit"] = completed.returncode
            design_text = (ROOT / "docs/qa/evidence/TASK-0032/research/design-r1.md").read_text(encoding="utf-8")
            names = [name for group in re.findall(r"^\| (?:app|input|media|security)\.test\.mjs \| (.*?) \|$", design_text, re.M) for name in group.split("; ")]
            observed = re.findall(r"^\s*# Subtest: (.+)$", completed.stdout, re.M)
            counts = re.findall(r"^# tests ([0-9]+)$", completed.stdout, re.M)
            skipped = re.findall(r"^# skipped ([0-9]+)$", completed.stdout, re.M)
            result["node_named_cases"] = {"required": len(names), "missing": sorted(set(names) - set(observed)), "test_counts": counts, "skipped": skipped}
            if completed.returncode or len(names) != 16 or set(names) - set(observed) or len(counts) != 1 or int(counts[0]) < 16 or skipped != ["0"]:
                result["result"] = "PRE_QA_NOT_READY"
                result["failed_required_ids"].append("TASK32_NODE_FOCUSED")
if result["result"] == "PRE_QA_READY":
    warning_record = json.loads((ROOT / "docs/qa/evidence/TASK-0032/orchestrator/warning_pre_qa_obligations.json").read_text(encoding="utf-8"))
    warning_result = q.run_pre_qa_gate(ROOT, warning_record, approved_anchor=WARNING_ANCHOR, expected_anchor_digest=WARNING_EXPECTED)
    result["warning_gate"] = warning_result
    result["evidence"].extend(warning_result.get("evidence", []))
    if warning_result["result"] != "PRE_QA_READY":
        result["result"] = "PRE_QA_NOT_READY"
        result["failed_required_ids"].extend(warning_result.get("failed_required_ids", ["WARNING_TRUST"]))
output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
print(json.dumps({"result": result["result"], "failed_required_ids": result.get("failed_required_ids"), "obligation_count": len(result.get("evidence", [])), "output": str(output)}))
raise SystemExit(0 if result["result"] == "PRE_QA_READY" else 1)
