"""Independent TASK-0024 cycle-7 Tier 1 command capture; QA evidence only."""

import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path


ROOT = Path(__file__).resolve().parents[5]
OUT = Path(__file__).resolve().parent
COMMANDS = (
    ("validate_project", [sys.executable, "tools/validate_project.py"]),
    ("validate_usd_paths", [sys.executable, "tools/validate_usd_paths.py", "scenes/highway_v4_physics.usda"]),
    ("unittest", [sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"]),
    ("build_extension", [sys.executable, "tools/build_extension.py"]),
)


def main():
    results = []
    for name, command in COMMANDS:
        started = datetime.now(timezone.utc).isoformat()
        completed = subprocess.run(command, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        log = OUT / f"{name}.log"
        log.write_bytes(completed.stdout)
        results.append({"name": name, "command": command, "started_utc": started,
                        "exit_code": completed.returncode, "log": str(log)})
        print(f"{name}: exit {completed.returncode}; {log}", flush=True)
        if completed.returncode:
            break
    (OUT / "tier1_summary.json").write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    return results[-1]["exit_code"]


if __name__ == "__main__":
    raise SystemExit(main())
