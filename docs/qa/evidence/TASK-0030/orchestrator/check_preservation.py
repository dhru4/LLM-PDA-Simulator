"""Root administrative preservation audit; frozen baseline digest supplied as literal."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[5]
BASELINE = ROOT / "docs/qa/evidence/TASK-0030/orchestrator/accepted_baseline.json"
EXPECTED = "6173bf5c74c355e9b0a471397f03154cbad274ed45ed283b512e5d0df1caf506"
assert hashlib.sha256(BASELINE.read_bytes()).hexdigest() == EXPECTED, "Protected baseline authority changed"
baseline = json.loads(BASELINE.read_text(encoding="utf-8"))
handoff_path = ROOT / "docs/qa/evidence/TASK-0030/orchestrator/frozen_authority_handoff.json"
assert hashlib.sha256(handoff_path.read_bytes()).hexdigest() == "55200475bf4dfb56c74fc953bd472331aabb0e0e0dac00c3a5e01047774e7a27", "Frozen scope authority changed"
handoff = json.loads(handoff_path.read_text(encoding="utf-8"))
allowed_sources = frozenset(handoff["exact_source_scope"])
failures = []
for rel, expected in baseline["protected_files"].items():
    path = ROOT / rel
    if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest() != expected:
        failures.append(rel)
for item in baseline["accepted_task4_source"]:
    if item["path"] not in allowed_sources:
        path = ROOT / item["path"]
        if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest() != item["sha256"]:
            failures.append("accepted-source:" + item["path"])
changed = subprocess.check_output(["git", "diff", "--name-only", baseline["baseline"]], cwd=ROOT, text=True).splitlines()
for rel in changed:
    if (rel not in allowed_sources and rel != ".gitignore" and
            not rel.startswith("docs/qa/evidence/TASK-0030/") and
            rel != "docs/tasks/active/TASK-0030-xr-task-05-status-scenario-selection.md"):
        failures.append("outside-frozen-scope:" + rel)
# New core/source artifacts cannot hide behind an unchanged tracked diff.
untracked = subprocess.check_output(["git", "ls-files", "--others", "--exclude-standard", "--", "extension", "app_exts", "clients", "tools", "tests"], cwd=ROOT, text=True).splitlines()
for rel in untracked:
    if rel not in allowed_sources and rel not in baseline["protected_files"]:
        failures.append("unapproved-new-source:" + rel)
refs = {}
for branch, expected in {
    "main": "ed505ed37ea917c95188d1f9576020e803150406",
    "xr-integration": "3d071404066b6849c418d2b956b7f9f753851a9f",
    "codex/xr-task-04-protocol-gateway": "3d071404066b6849c418d2b956b7f9f753851a9f",
    "xr/task-02-webxr-streaming": "663bc46017d6ddff83acb283a8615e2e9c90b546",
}.items():
    actual = subprocess.check_output(["git", "rev-parse", branch], cwd=ROOT, text=True).strip()
    refs[branch] = dict(expected=expected, actual=actual, unchanged=actual == expected)
    if actual != expected:
        failures.append("ref:" + branch)
result = dict(utc=datetime.now(timezone.utc).isoformat(), task_id="TASK-0030", protected_file_count=len(baseline["protected_files"]), baseline_authority_sha256=EXPECTED, tracked_scope_paths=changed, new_source_paths=untracked, failures=failures, refs=refs, passed=not failures)
if len(sys.argv) > 1:
    output = Path(sys.argv[1]).resolve()
    assert output.is_relative_to(ROOT / "docs/qa/evidence/TASK-0030/orchestrator") and not output.exists()
    output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
print(json.dumps(result))
raise SystemExit(0 if result["passed"] else 1)
