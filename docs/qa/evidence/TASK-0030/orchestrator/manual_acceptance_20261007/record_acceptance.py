"""Orchestrator administration only: snapshot, record explicit owner acceptance."""
import hashlib
import json
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[6]
OUT = Path(__file__).resolve().parent
BASE = "2489e40b783731d257cf44e38fde77b650076683"
assert subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip() == BASE
assert subprocess.check_output(["git", "branch", "--show-current"], cwd=ROOT, text=True).strip() == "codex/xr-task-05-status-scenario-selection"
checkpoint = ROOT / "docs/qa/evidence/TASK-0030/implementation/checkpoint-after-02.json"
assert hashlib.sha256(checkpoint.read_bytes()).hexdigest() == "01907d44a1de5a854fb066536caa5ea2b1f97d7e22cb341bec018319864c3268"
source = json.loads(checkpoint.read_text())["files"]
protected = {}
for rel, value in source.items():
    assert hashlib.sha256((ROOT / rel).read_bytes()).hexdigest() == value["sha256"], rel
    protected[rel] = value["sha256"]
for path in (ROOT / "docs/qa/evidence/TASK-0030").rglob("*"):
    if path.is_file() and not path.is_relative_to(OUT) and "__pycache__" not in path.parts:
        protected[path.relative_to(ROOT).as_posix()] = hashlib.sha256(path.read_bytes()).hexdigest()
old = ROOT / "docs/tasks/active/TASK-0030-xr-task-05-status-scenario-selection.md"
new = ROOT / "docs/tasks/completed/TASK-0030-xr-task-05-status-scenario-selection.md"
assert not new.exists() and not (OUT / "before.json").exists()
original = old.read_bytes()
(OUT / "manifest_before_acceptance.md").write_bytes(original)
(OUT / "before.json").write_text(json.dumps(dict(source_commit=BASE, protected_files=protected,
    old_manifest_sha256=hashlib.sha256(original).hexdigest(), source_count=len(source)), indent=2) + "\n", encoding="utf-8")
text = original.decode("utf-8").replace("**Status:** READY_FOR_USER", "**Status:** USER_ACCEPTED", 1)
text = text.replace("## 13. Researcher decision\n\n`PENDING`", "## 13. Researcher decision\n\n`USER_ACCEPTED`", 1)
text += "\n## 20. Explicit researcher acceptance — 2026-10-07\n\nResearcher states: ‘I have not manually inspected everything but I do explicitly authorize this task as manully accepted.’ Root records this explicit Task5 acceptance of source2489e40 without claiming complete manual inspection or additional browser/headset/media validation. Original manifest bytes are preserved in orchestrator/manual_acceptance_20261007/manifest_before_acceptance.md; all prior QA/evidence/source bytes and history remain unchanged. This acceptance authorizes Task5 advancement to xr-integration as the baseline for requested XR Integration Task6. It does not accept Task6, Task2, future work or new scientific semantics. Earlier pending-acceptance statements are historical; this dated owner decision supersedes them only.\n"
assert "## 13. Researcher decision\n\n`USER_ACCEPTED`" in text
old.rename(new)
new.write_bytes(text.encode("utf-8"))
attributes = ROOT / ".gitattributes"
raw = attributes.read_bytes()
attributes.write_bytes(raw + b"\n# Preserve explicitly accepted XR Task 5 manifest bytes after completion.\ndocs/tasks/completed/TASK-0030-xr-task-05-status-scenario-selection.md -text\n")
for rel, expected in protected.items():
    assert hashlib.sha256((ROOT / rel).read_bytes()).hexdigest() == expected, rel
result = dict(passed=True, task_id="TASK-0030", decision="USER_ACCEPTED", source_commit=BASE,
    complete_manual_inspection_claimed=False, browser_headset_media_newly_validated=False,
    protected_file_count=len(protected), protected_files_unchanged=True,
    original_manifest_saved=True, acceptance_manifest=new.relative_to(ROOT).as_posix())
(OUT / "acceptance.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
print(json.dumps(result))
