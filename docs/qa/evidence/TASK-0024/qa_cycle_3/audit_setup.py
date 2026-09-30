"""QA-only final retry trust, fixture-delta and checkpoint dependency audit."""
import ast
import difflib
import hashlib
import json
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[5]
OUT = Path(__file__).resolve().parent
PREV = OUT.parent / "qa_cycle_2"
BASE = OUT.parent / "qa_cycle_1"
baseline = json.loads((BASE / "fingerprint.json").read_text(encoding="utf-8"))
reuse = json.loads((BASE / "reuse_audit.json").read_text(encoding="utf-8"))


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT, text=True).strip()


changed = set(filter(None, git("diff", "--name-only").splitlines()))
changed.update(filter(None, git("ls-files", "--others", "--exclude-standard").splitlines()))
candidate = sorted(p for p in changed if not p.startswith("docs/qa/")
                   and not p.startswith("docs/tasks/"))
candidate_same = candidate == baseline["candidate_paths"] and all(
    digest(ROOT / name) == baseline["candidate"][name]["sha256"] for name in candidate)
input_same = all(digest(Path(baseline["inputs"][key]["path"]))
                 == baseline["inputs"][key]["sha256"]
                 for key in ("kit_executable", "kit_experience", "scene", "approved_anchor"))
prior_path = PREV / "task_0024_remaining_probe.py"
fixed_path = OUT / "task_0024_remaining_probe.py"
prior = prior_path.read_text(encoding="utf-8")
fixed = fixed_path.read_text(encoding="utf-8")
delta = '''            manager.run(identity)
            await asyncio.wait_for(app.next_update_async(), timeout=30.0)
'''
fixture_delta_exact = fixed == prior.replace("            manager.run(identity)\n", delta, 1)
ast.parse(fixed, filename=str(fixed_path))
ast.parse((OUT / "run_kit_probe_remaining.py").read_text(encoding="utf-8"))
diff = "".join(difflib.unified_diff(prior.splitlines(True), fixed.splitlines(True),
                                    fromfile="cycle_2_failed_fixture", tofile="cycle_3_timing_fix"))
(OUT / "live_fixture_delta.diff").write_text(diff, encoding="utf-8")

def checkpoint(folder):
    dirs = list((PREV / folder).glob("*/"))
    if len(dirs) != 1:
        return {"folder": folder, "decision": "INVALIDATED", "reason": "run_count"}
    run = dirs[0]
    wrapper = json.loads((run / "wrapper_evidence.json").read_text(encoding="utf-8"))
    probe = json.loads((run / "probe_evidence.json").read_text(encoding="utf-8"))
    valid = (wrapper["status"] == "PASS" and wrapper["exit_code"] == 0
             and wrapper["natural_exit"] and not wrapper["unexpected_error_lines"]
             and not wrapper["residual_new_kit_pids"] and probe["status"] == "PASS"
             and all(c["status"] == "PASS" for c in probe["checks"]))
    return {"folder": folder, "run_id": wrapper["run_id"],
            "decision": "PASS_REUSED" if valid else "INVALIDATED",
            "checks": len(probe["checks"])}


prior_checks = [checkpoint("update_replace"), checkpoint("ui")]
# The corrected live wait is the sole ownership/timing delta. Other newly
# introduced mode paths are checked for complete setup and release sequencing.
mode_audit = {
    "live": (fixed.count("await asyncio.wait_for(app.next_update_async(), timeout=30.0)") == 1
             and fixed.index("manager.run(identity)")
             < fixed.index("await asyncio.wait_for(app.next_update_async(), timeout=30.0)")
             < fixed.index('record(evidence, "live_start_no_prepared_slot"')
             and "connector.release.set()" in fixed),
    "research_audio": ("research_audio" in fixed and 'mode in ("asset_edge", "research_audio")' in fixed
                       and 'if mode == "asset_edge":\n            audio_path' in fixed
                       and (ROOT / "docs/qa/evidence/TASK-0021/qa_cycle_3/isolated/llm_pda.simulator/stimuli/qa_fixture/library.json").exists()),
    "outage": ('secret.available = False' in fixed
               and 'readiness = manager.condition_manager.provider_readiness("external.qa")' in fixed
               and fixed.index('secret.available = False') < fixed.index('manager.run()')),
    "update": ("for _ in range(3):\n            await app.next_update_async()" in fixed
               and "manager.request_warning_traffic_update()" in fixed
               and "connector.update_release.set()" in fixed),
}
result = {"schema": "task_0024_cycle_3_setup_audit_v1",
          "branch": git("branch", "--show-current"), "head": git("rev-parse", "HEAD"),
          "candidate_unchanged": candidate_same,
          "kit_scene_anchor_unchanged": input_same,
          "previous_fixture_sha256": digest(prior_path), "fixed_fixture_sha256": digest(fixed_path),
          "exact_one_line_live_fixture_delta": fixture_delta_exact,
          "strict_wrapper_unchanged": digest(OUT / "run_kit_probe_remaining.py")
          == digest(PREV / "run_kit_probe_remaining.py"),
          "static_parse_pass": True, "new_mode_timing_ownership_audit": mode_audit,
          "cycle_1_pass_reuse_valid": reuse["pass"],
          "cycle_2_pass_checkpoints": prior_checks}
result["pass"] = (result["branch"] == "codex/task-0024-prepared-tor-execution"
                  and result["head"] == baseline["head"] and candidate_same and input_same
                  and fixture_delta_exact and result["strict_wrapper_unchanged"]
                  and reuse["pass"] and all(mode_audit.values())
                  and all(c["decision"] == "PASS_REUSED" for c in prior_checks))
(OUT / "setup_audit.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
print("PASS" if result["pass"] else "FAIL", OUT / "setup_audit.json")
raise SystemExit(0 if result["pass"] else 1)
