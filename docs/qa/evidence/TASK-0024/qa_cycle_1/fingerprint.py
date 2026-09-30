"""QA-owned checkpoint provenance for TASK-0024 targeted resume."""
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[5]
OUT = Path(__file__).resolve().parent
PRIOR_START = datetime.fromisoformat("2026-09-30T20:44:17.702122+00:00")


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT, text=True).strip()


def fingerprint(path):
    data = path.read_bytes()
    modified = datetime.fromtimestamp(path.stat().st_mtime, timezone.utc)
    return {"path": str(path), "sha256": hashlib.sha256(data).hexdigest(),
            "bytes": len(data), "modified_utc": modified.isoformat(),
            "predates_cycle_0_failure": modified <= PRIOR_START}


changed = set(filter(None, git("diff", "--name-only").splitlines()))
changed.update(filter(None, git("ls-files", "--others", "--exclude-standard").splitlines()))
candidate = sorted(name for name in changed if not name.startswith("docs/qa/")
                   and not name.startswith("docs/tasks/"))
inputs = {
    "kit_executable": Path(r"D:\ov\kit-app-template\_build\windows-x86_64\release\kit\kit.exe"),
    "kit_experience": Path(r"D:\ov\kit-app-template\_build\windows-x86_64\release\apps\llmpda.sim.kit"),
    "scene": ROOT / "scenes/highway_v4_physics.usda",
    "cycle_0_probe": ROOT / "docs/qa/evidence/TASK-0024/qa_cycle_0/task_0023_kit_probe.py",
    "cycle_0_launcher": ROOT / "docs/qa/evidence/TASK-0024/qa_cycle_0/run_kit_probe.py",
    "cycle_1_probe": OUT / "task_0023_kit_probe.py",
    "cycle_1_launcher": OUT / "run_kit_probe.py",
    "approved_anchor": ROOT / "docs/qa/pre_qa_anchors/TASK-0024-v1.json",
}
result = {"schema": "task_0024_cycle_1_fingerprint_v1", "branch": git("branch", "--show-current"),
          "head": git("rev-parse", "HEAD"), "prior_run_started_utc": PRIOR_START.isoformat(),
          "candidate_paths": candidate,
          "candidate": {name: fingerprint(ROOT / name) for name in candidate},
          "inputs": {name: fingerprint(path) for name, path in inputs.items()}}
result["probe_unchanged"] = (result["inputs"]["cycle_0_probe"]["sha256"]
                             == result["inputs"]["cycle_1_probe"]["sha256"])
result["launcher_unchanged"] = (result["inputs"]["cycle_0_launcher"]["sha256"]
                                == result["inputs"]["cycle_1_launcher"]["sha256"])
result["all_original_inputs_predate_cycle_0"] = all(
    value["predates_cycle_0_failure"] for value in result["candidate"].values()
) and all(value["predates_cycle_0_failure"] for key, value in result["inputs"].items()
          if key not in ("cycle_1_probe", "cycle_1_launcher"))
result["pass"] = (result["branch"] == "codex/task-0024-prepared-tor-execution"
                  and result["head"] == "6fa35ae90c048a7e349485630b4a718a70fb57dd"
                  and result["probe_unchanged"] and result["launcher_unchanged"]
                  and result["all_original_inputs_predate_cycle_0"])
(OUT / "fingerprint.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
print("PASS" if result["pass"] else "FAIL", OUT / "fingerprint.json")
raise SystemExit(0 if result["pass"] else 1)
