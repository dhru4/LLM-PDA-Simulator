"""One-time Root wrapper derivation preserving the original gate and authority."""
from pathlib import Path
import hashlib

folder = Path(__file__).resolve().parent
old = folder / 'run_pre_qa_trust_corrected.py'
assert hashlib.sha256(old.read_bytes()).hexdigest() == '8c42ee6f5de1f6a224336a8658d011a006a80f4719caa3e1c492d2e3d1090588'
source = old.read_text(encoding='utf-8')
source = source.replace('PINNED = {', '''WARNING_ANCHOR = Path("C:/Users/Dhru/.codex/visualizations/2026/10/07/01a11432-1596-7fc2-a2e5-e6fe562ebbaa/task32-cycle15-warning-anchor.json")
WARNING_EXPECTED = "62563f71765e1433688ecac19ad1194f1518b3636ceafe7be2ea860514f9ae18"
PINNED = {
    "docs/qa/evidence/TASK-0032/orchestrator/approved_scope_cycle15_warning.json": "3800866071c8089f1cb7ae0151f1ffde568af6643da781a12f5f31636ff01b9e",
    "docs/qa/evidence/TASK-0032/orchestrator/warning_pre_qa_obligations.json": "40d195000b2c8fc0591e83f43f62f50aede95a147c8eef7be810a5ea77ebda2d",
    "docs/qa/evidence/TASK-0032/research/repair_15/native_warning_view_design.md": "25ae0f33c72f0a4399e514cf2979ff1722ea73e341c1a3576aff8d5d682c24b8",
    "docs/qa/evidence/TASK-0032/implementation/repair_14/checkpoint-after.json": "52485ee2a535690dd82e7aacc069d1561d0f7acf548a6f99db515068446f75da",''', 1)
source = source.replace('scope = json.loads((ROOT / "docs/qa/evidence/TASK-0032/orchestrator/approved_scope_r1.json")',
                        'scope = json.loads((ROOT / "docs/qa/evidence/TASK-0032/orchestrator/approved_scope_cycle15_warning.json")', 1)
source = source.replace('    # The accepted receipt also covers', '''    prior = json.loads((ROOT / "docs/qa/evidence/TASK-0032/implementation/repair_14/checkpoint-after.json").read_text(encoding="utf-8"))
    for path, facts in prior["files"].items():
        if path not in scope["warning_repair_paths"]:
            if not (ROOT / path).is_file() or sha(ROOT / path) != facts["sha256"]:
                failures.append("cycle15_unrelated_source:" + path)
    # The accepted receipt also covers''', 1)
source = source.replace('output.write_text(json.dumps(result, indent=2)', '''if result["result"] == "PRE_QA_READY":
    warning_record = json.loads((ROOT / "docs/qa/evidence/TASK-0032/orchestrator/warning_pre_qa_obligations.json").read_text(encoding="utf-8"))
    warning_result = q.run_pre_qa_gate(ROOT, warning_record, approved_anchor=WARNING_ANCHOR, expected_anchor_digest=WARNING_EXPECTED)
    result["warning_gate"] = warning_result
    result["evidence"].extend(warning_result.get("evidence", []))
    if warning_result["result"] != "PRE_QA_READY":
        result["result"] = "PRE_QA_NOT_READY"
        result["failed_required_ids"].extend(warning_result.get("failed_required_ids", ["WARNING_TRUST"]))
output.write_text(json.dumps(result, indent=2)''', 1)
target = folder / 'run_pre_qa_cycle15_warning.py'
with target.open('x', encoding='utf-8', newline='\n') as stream:
    stream.write(source)
compile(source, str(target), 'exec')
print(hashlib.sha256(target.read_bytes()).hexdigest())
