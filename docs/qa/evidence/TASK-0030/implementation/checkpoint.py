"""Implementation evidence only; never reads or modifies Pre-QA authority."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys

ROOT=Path(__file__).resolve().parents[5]
OUT=Path(__file__).resolve().parent
scope=json.loads((OUT.parent/"orchestrator/frozen_authority_handoff.json").read_text())["exact_source_scope"]
files={path:{"sha256":hashlib.sha256((ROOT/path).read_bytes()).hexdigest(),"bytes":(ROOT/path).stat().st_size} for path in scope}
value={"base_commit":"3d071404066b6849c418d2b956b7f9f753851a9f","files":files,
       "head":subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip(),
       "branch":subprocess.check_output(["git","branch","--show-current"],cwd=ROOT,text=True).strip(),
       "tracked_changes":subprocess.check_output(["git","diff","--name-only"],cwd=ROOT,text=True).splitlines()}
destination=OUT/("checkpoint-"+sys.argv[1]+".json")
destination.write_text(json.dumps(value,indent=2)+"\n")
print(str(destination),len(files),"files")
