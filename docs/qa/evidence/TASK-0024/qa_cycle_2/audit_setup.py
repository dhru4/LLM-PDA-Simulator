"""Independent cycle-2 fingerprint, API, and QA probe-delta audit."""
import ast
import difflib
import hashlib
import json
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[5]
OUT = Path(__file__).resolve().parent
PREV = OUT.parent / "qa_cycle_1"
prior = json.loads((PREV / "fingerprint.json").read_text(encoding="utf-8"))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT, text=True).strip()


changed = set(filter(None, git("diff", "--name-only").splitlines()))
changed.update(filter(None, git("ls-files", "--others", "--exclude-standard").splitlines()))
candidate = sorted(name for name in changed if not name.startswith("docs/qa/")
                   and not name.startswith("docs/tasks/"))
candidate_same = candidate == prior["candidate_paths"] and all(
    sha(ROOT / name) == prior["candidate"][name]["sha256"] for name in candidate)
input_same = all(sha(Path(prior["inputs"][name]["path"]))
                 == prior["inputs"][name]["sha256"]
                 for name in ("kit_executable", "kit_experience", "scene", "approved_anchor"))
original = (PREV / "task_0023_kit_probe.py").read_text(encoding="utf-8")
copy_path = OUT / "task_0023_kit_probe.py"
copy = copy_path.read_text(encoding="utf-8")
barrier = '''        frame_started = time.monotonic()
        try:
            await asyncio.wait_for(context.next_frame_async(), timeout=30.0)
        except asyncio.TimeoutError:
            record(evidence, "first_usd_frame_ready", False,
                   {"status": "TIMEOUT", "elapsed_s": time.monotonic() - frame_started,
                    "timeout_s": 30.0, "stage_open": context.get_stage() is stage})
        record(evidence, "first_usd_frame_ready", context.get_stage() is stage
               and stage.GetPseudoRoot().IsValid(),
               {"status": "READY", "elapsed_s": time.monotonic() - frame_started,
                "timeout_s": 30.0, "stage_open": context.get_stage() is stage})
'''
reconstructed = copy.replace("import time\n", "", 1).replace(barrier, "", 1)
delta_exact = reconstructed == original and copy.count(barrier) == 1
frame_await_count = copy.count("await asyncio.wait_for(context.next_frame_async(), timeout=30.0)")
ast.parse(copy, filename=str(copy_path))
api = Path(r"D:\ov\kit-app-template\_build\windows-x86_64\release\extscache"
           r"\omni.usd-1.16.0+698af100.wx64.r.cp312\omni\usd\_impl\__init__.py")
api_text = api.read_text(encoding="utf-8")
installed_api = "UsdContext.next_frame_async = _next_frame_async" in api_text
diff = "".join(difflib.unified_diff(original.splitlines(True), copy.splitlines(True),
                                    fromfile="cycle_1_original", tofile="cycle_2_frame_barrier"))
(OUT / "probe_delta.diff").write_text(diff, encoding="utf-8")
result = {"schema": "task_0024_cycle_2_setup_audit_v1", "branch": git("branch", "--show-current"),
          "head": git("rev-parse", "HEAD"), "candidate_unchanged": candidate_same,
          "kit_scene_anchor_unchanged": input_same, "original_probe_sha256": sha(PREV / "task_0023_kit_probe.py"),
          "copied_probe_sha256": sha(copy_path), "only_approved_probe_delta": delta_exact,
          "bounded_frame_await_count": frame_await_count,
          "static_parse_pass": True, "installed_api_path": str(api),
          "installed_api_sha256": sha(api), "installed_api_exposed": installed_api,
          "prior_pass_reuse_audit": str(PREV / "reuse_audit.json")}
result["pass"] = (result["branch"] == "codex/task-0024-prepared-tor-execution"
                  and result["head"] == prior["head"] and candidate_same and input_same
                  and delta_exact and frame_await_count == 1 and installed_api)
(OUT / "setup_audit.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
print("PASS" if result["pass"] else "FAIL", OUT / "setup_audit.json")
raise SystemExit(0 if result["pass"] else 1)
