"""Root administrative scope audit with independently held literal authority."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[5]
OUT = Path(__file__).resolve().parent
EXPECTED_BASELINE = "b5afc46609c42f0f5bfb7bc7ad1c868c068a872a439b61c43a4a922413145aec"
EXPECTED_HANDOFF = "fe1d7d9473b2a32b25f0c08dc70de4e22fdaf577ac991491a598e64620726adf"
def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest() if path.is_file() else None
assert digest(OUT / "accepted_baseline.json") == EXPECTED_BASELINE
assert digest(OUT / "frozen_authority_handoff.json") == EXPECTED_HANDOFF
baseline = json.loads((OUT / "accepted_baseline.json").read_text())
handoff = json.loads((OUT / "frozen_authority_handoff.json").read_text())
scope = frozenset(handoff["exact_source_scope"])
failures = []
for rel, expected in baseline["protected_files"].items():
    if digest(ROOT / rel) != expected:
        failures.append("protected:" + rel)
for rel, expected in baseline["baseline_source"].items():
    if rel not in scope and digest(ROOT / rel) != expected:
        failures.append("baseline-source:" + rel)
attributes = (ROOT / ".gitattributes").read_bytes()
before = (OUT / "attributes_before_task6.txt").read_bytes()
append = (OUT / "attributes_approved_append.txt").read_bytes()
assert hashlib.sha256(append).hexdigest() == "35adf61935553419f20a309518f05330c39343f40e7aed0748f04610937b9019"
assert digest(ROOT / "docs/qa/evidence/TASK-0031/research/design-r1.md") == "377e4e605a57ae67f8e674ee9d6ee5c251019ade69848499d08ef854afb2a0eb"
assert digest(ROOT / "docs/qa/evidence/TASK-0031/research/design-r1-config-clarification.md") == "d6c532d733720efe874fc9d88f413bef40dde93f9e4bd7fc609a93f13da495b4"
if hashlib.sha256(before).hexdigest() != baseline["attributes_sha256"] or attributes != before + append:
    failures.append("attributes-exact-approved-append")
changed = subprocess.check_output(["git", "diff", "--name-only", baseline["baseline"]], cwd=ROOT, text=True).splitlines()
for rel in changed:
    if rel not in scope and rel not in (".gitignore", ".gitattributes", "docs/tasks/active/TASK-0031-xr-task-06-lifecycle-controls.md") and not rel.startswith("docs/qa/evidence/TASK-0031/"):
        failures.append("outside-scope:" + rel)
untracked = subprocess.check_output(["git", "ls-files", "--others", "--exclude-standard", "--", "extension", "app_exts", "clients", "tools", "tests"], cwd=ROOT, text=True).splitlines()
for rel in untracked:
    if rel not in scope and rel not in baseline["untracked_source_before"]:
        failures.append("unapproved-new-source:" + rel)
refs = {}
for ref, expected in baseline["branch_refs"].items():
    actual = subprocess.check_output(["git", "rev-parse", ref], cwd=ROOT, text=True).strip()
    refs[ref] = dict(expected=expected, actual=actual, unchanged=expected == actual)
    if actual != expected:
        failures.append("ref:" + ref)
branch = subprocess.check_output(["git", "branch", "--show-current"], cwd=ROOT, text=True).strip()
if branch != "codex/xr-task-06-lifecycle-controls":
    failures.append("task6-current-branch")
result = dict(task_id="TASK-0031", utc=datetime.now(timezone.utc).isoformat(), baseline_authority_sha256=EXPECTED_BASELINE,
    scope_authority_sha256=EXPECTED_HANDOFF, protected_count=len(baseline["protected_files"]), source_count=len(baseline["baseline_source"]),
    exact_scope=sorted(scope), changed=changed, untracked_source=untracked, refs=refs, failures=failures, passed=not failures)
if len(sys.argv) > 1:
    output = Path(sys.argv[1]).resolve()
    assert output.is_relative_to(OUT) and not output.exists()
    output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
print(json.dumps(result))
raise SystemExit(0 if result["passed"] else 1)
