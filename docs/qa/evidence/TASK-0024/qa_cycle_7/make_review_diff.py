"""Preserve exact QA-only cycle-6 to cycle-7 fixture deltas for read-only review."""
import difflib
import hashlib
import json
from pathlib import Path

OUT = Path(__file__).resolve().parent
PREVIOUS = OUT.parent / "qa_cycle_6"
FILES = ("task_0024_remaining_probe.py", "run_kit_probe_remaining.py",
         "tier3_audit.py", "run_tier1.py")
result = {}
for name in FILES:
    old = PREVIOUS / name
    new = OUT / name
    old_lines = old.read_text(encoding="utf-8").splitlines(keepends=True)
    new_lines = new.read_text(encoding="utf-8").splitlines(keepends=True)
    diff = "".join(difflib.unified_diff(old_lines, new_lines,
                                        fromfile=f"qa_cycle_6/{name}",
                                        tofile=f"qa_cycle_7/{name}"))
    (OUT / (name + ".diff")).write_text(diff, encoding="utf-8")
    result[name] = {"old_sha256": hashlib.sha256(old.read_bytes()).hexdigest(),
                    "new_sha256": hashlib.sha256(new.read_bytes()).hexdigest(),
                    "diff_lines": len(diff.splitlines()),
                    "diff_path": str(OUT / (name + ".diff"))}
(OUT / "review_diffs.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
print(OUT / "review_diffs.json")
