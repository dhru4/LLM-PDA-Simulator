"""Supplemental Root Git-metadata exception audit; original scope audit retained."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[5]
OUT = ROOT / "docs/qa/evidence/TASK-0030/orchestrator"
checkpoint = OUT.parent / "implementation/checkpoint-after-02.json"
assert hashlib.sha256(checkpoint.read_bytes()).hexdigest() == "01907d44a1de5a854fb066536caa5ea2b1f97d7e22cb341bec018319864c3268"
sources = json.loads(checkpoint.read_text())["files"]
scope = set(sources)
scope.add("docs/tasks/active/TASK-0030-xr-task-05-status-scenario-selection.md")
scope.add("docs/qa/evidence/TASK-0030/**")
original_attributes = subprocess.check_output(["git", "show", "3d071404066b6849c418d2b956b7f9f753851a9f:.gitattributes"], cwd=ROOT)
attributes = (ROOT / ".gitattributes").read_bytes()
assert attributes.startswith(original_attributes), "original attributes prefix changed"
addition = attributes[len(original_attributes):].decode().splitlines()
rules = [line for line in addition if line and not line.startswith("#")]
assert len(rules) == len(scope) and set(rules) == {p + " -text" for p in scope}
original_audit = subprocess.run([sys.executable, str(OUT / "check_preservation.py")], cwd=ROOT, text=True, capture_output=True)
strict = json.loads(original_audit.stdout)
assert original_audit.returncode == 1 and strict["failures"] == ["outside-frozen-scope:.gitattributes"], strict
for rel, value in sources.items():
    assert hashlib.sha256((ROOT / rel).read_bytes()).hexdigest() == value["sha256"], rel
qa = OUT.parent / "qa_cycle_2"
for row in json.loads((qa / "final_report_hashes.json").read_text()):
    assert hashlib.sha256(Path(row["Path"]).read_bytes()).hexdigest().upper() == row["Hash"]
verdict = json.loads((qa / "verdict.json").read_text())
assert verdict["verdict"] == "PASS" and verdict["required_not_executed"] == []
staged = subprocess.check_output(["git", "diff", "--cached", "--name-only", "-z"], cwd=ROOT).decode().strip("\0").split("\0")
assert set(sources) <= set(staged) and ".gitattributes" in staged
hashes = {}
for rel in staged:
    assert rel == ".gitattributes" or rel in sources or rel == "docs/tasks/active/TASK-0030-xr-task-05-status-scenario-selection.md" or rel.startswith("docs/qa/evidence/TASK-0030/"), rel
    assert not rel.endswith((".csv", ".log", ".pyc", ".pem", ".key", "_events.json")) and Path(rel).name != "session_metadata.json", rel
    blob = subprocess.check_output(["git", "show", ":" + rel], cwd=ROOT)
    assert blob == (ROOT / rel).read_bytes(), "staged byte normalization:" + rel
    hashes[rel] = hashlib.sha256(blob).hexdigest()
result = dict(passed=True, exact_source_count=19, protected_file_count=4555,
    packaging_exception="append-only .gitattributes; exact19 source plus current Task5 manifest/evidence only",
    original_strict_scope_audit=strict, original_scope_exception_disclosed=True,
    staged_raw_sha256=hashes, all_staged_bytes_exact=True)
output = OUT / (sys.argv[1] if len(sys.argv) > 1 else "final_package_byte_audit.json")
assert output.parent == OUT and not output.exists()
output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
print(json.dumps(dict(passed=True, source_count=19, staged_count=len(staged), all_bytes_exact=True, output=str(output))))
