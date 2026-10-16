"""Root release administration: exact source/QA receipts and staged scope only."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[5]
EVIDENCE = ROOT / "docs/qa/evidence/TASK-0030"
CHECKPOINT = EVIDENCE / "implementation/checkpoint-after-02.json"
assert hashlib.sha256(CHECKPOINT.read_bytes()).hexdigest() == "01907d44a1de5a854fb066536caa5ea2b1f97d7e22cb341bec018319864c3268"
sources = json.loads(CHECKPOINT.read_text())["files"]
assert len(sources) == 19
for rel, expected in sources.items():
    raw = (ROOT / rel).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == expected["sha256"], rel
    assert len(raw) == expected["bytes"], rel
qa = EVIDENCE / "qa_cycle_2"
for name, expected in {
    "report.md": "247c3af7fd04a2ff965db3c7fab847566e870a2a7e6848af9b1d729d93d17e7b",
    "verdict.json": "406259ce139005f7eb5e42b5a189666c988394c1e9458214353ca707f476f84c",
}.items():
    assert hashlib.sha256((qa / name).read_bytes()).hexdigest() == expected
for receipt in json.loads((qa / "final_report_hashes.json").read_text()):
    assert hashlib.sha256(Path(receipt["Path"]).read_bytes()).hexdigest().upper() == receipt["Hash"]
verdict = json.loads((qa / "verdict.json").read_text())
assert verdict["verdict"] == "PASS" and verdict["required_not_executed"] == []
assert verdict["native_natural_exits"] == [0, 0, 0]
assert verdict["forbidden_wss_event_dispatches"] == 0
assert verdict["remaining_owned_processes"] == verdict["remaining_owned_endpoints"] == []
assert verdict["ephemeral_credentials_removed"] is True
staged = subprocess.check_output(["git", "diff", "--cached", "--name-only", "-z"], cwd=ROOT).decode().strip("\0").split("\0")
staged = [p for p in staged if p]
if "--staged" in sys.argv:
    assert set(sources) <= set(staged), "missing approved source in staging"
    for rel in staged:
        assert rel in sources or rel == "docs/tasks/active/TASK-0030-xr-task-05-status-scenario-selection.md" or rel.startswith("docs/qa/evidence/TASK-0030/"), rel
        assert not rel.endswith((".csv", ".log", ".pyc", ".pem", ".key")) and not rel.endswith("_events.json") and Path(rel).name != "session_metadata.json", rel
    for rel in sources:
        blob = subprocess.check_output(["git", "show", ":" + rel], cwd=ROOT)
        assert blob.replace(b"\r\n", b"\n") == (ROOT / rel).read_bytes().replace(b"\r\n", b"\n"), rel
result = dict(passed=True, exact_source_count=len(sources), qa_cycle=2, qa_verdict="PASS", staged_paths=staged)
output = EVIDENCE / "orchestrator" / ("staged_package_audit.json" if "--staged" in sys.argv else "package_audit.json")
assert not output.exists()
output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
print(json.dumps(dict(passed=True, source_count=19, staged_count=len(staged), output=str(output))))
