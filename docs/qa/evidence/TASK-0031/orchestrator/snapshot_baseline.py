"""Root-owned baseline snapshot before Task6 candidate edits; never rerun/replace."""
import hashlib
import json
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[5]
OUT = Path(__file__).resolve().parent
BASE = "de8f3f4d84645aa5ed1cfa5752a4c542fef28793"
assert subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip() == BASE
assert not (OUT / "accepted_baseline.json").exists()
old_path = ROOT / "docs/qa/evidence/TASK-0030/orchestrator/accepted_baseline.json"
assert hashlib.sha256(old_path.read_bytes()).hexdigest() == "6173bf5c74c355e9b0a471397f03154cbad274ed45ed283b512e5d0df1caf506"
old = json.loads(old_path.read_text())
protected = dict(old["protected_files"])
for rel, expected in protected.items():
    assert hashlib.sha256((ROOT / rel).read_bytes()).hexdigest() == expected, rel
for folder in ("docs/qa/evidence/TASK-0030", "docs/tasks/completed"):
    for path in (ROOT / folder).rglob("*"):
        if path.is_file() and "__pycache__" not in path.parts:
            protected[path.relative_to(ROOT).as_posix()] = hashlib.sha256(path.read_bytes()).hexdigest()
for rel in ("AGENTS.md", "PROJECT_RULES.md", "docs/XR_WEBXR_GOVERNANCE.md", ".gitignore"):
    protected[rel] = hashlib.sha256((ROOT / rel).read_bytes()).hexdigest()
source = {}
tracked = subprocess.check_output(["git", "ls-files", "-z"], cwd=ROOT).decode().strip("\0").split("\0")
for rel in tracked:
    if rel.startswith(("extension/", "app_exts/", "clients/", "tools/", "tests/", "scenes/", "scenarios/", "conditions/", "apps/")):
        path = ROOT / rel
        if path.is_file():
            source[rel] = hashlib.sha256(path.read_bytes()).hexdigest()
untracked = subprocess.check_output(["git", "ls-files", "--others", "--exclude-standard", "--", "extension", "app_exts", "clients", "tools", "tests"], cwd=ROOT, text=True).splitlines()
for rel in untracked:
    protected[rel] = hashlib.sha256((ROOT / rel).read_bytes()).hexdigest()
refs = {}
for branch in ("main", "xr-integration", "codex/xr-task-05-status-scenario-selection", "codex/xr-task-04-protocol-gateway", "codex/xr-task-03-meta-xr-simulator", "xr/task-02-webxr-streaming"):
    refs[branch] = subprocess.check_output(["git", "rev-parse", branch], cwd=ROOT, text=True).strip()
attributes = (ROOT / ".gitattributes").read_bytes()
(OUT / "attributes_before_task6.txt").write_bytes(attributes)
result = dict(task_id="TASK-0031", baseline=BASE, protected_files=protected, baseline_source=source,
    untracked_source_before=untracked, branch_refs=refs,
    attributes_sha256=hashlib.sha256(attributes).hexdigest(), task2_accepted=False,
    task5_explicitly_accepted=True, task5_complete_manual_inspection_claimed=False)
output = OUT / "accepted_baseline.json"
output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
print(json.dumps(dict(passed=True, protected_count=len(protected), source_count=len(source), baseline=BASE,
    baseline_snapshot_sha256=hashlib.sha256(output.read_bytes()).hexdigest())))
