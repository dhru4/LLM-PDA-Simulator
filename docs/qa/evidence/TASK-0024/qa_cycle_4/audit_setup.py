"""Batch audit of QA-only package, all remaining fixture modes, and reuse gates."""
import ast
import difflib
import hashlib
import json
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[5]
OUT = Path(__file__).resolve().parent
PREV = OUT.parent / "qa_cycle_3"
baseline = json.loads((OUT.parent / "qa_cycle_1/fingerprint.json").read_text(encoding="utf-8"))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT, text=True).strip()


changed = set(filter(None, git("diff", "--name-only").splitlines()))
changed.update(filter(None, git("ls-files", "--others", "--exclude-standard").splitlines()))
candidate = sorted(p for p in changed if not p.startswith("docs/qa/")
                   and not p.startswith("docs/tasks/"))
candidate_same = candidate == baseline["candidate_paths"] and all(
    sha(ROOT / p) == baseline["candidate"][p]["sha256"] for p in candidate)
input_same = all(sha(Path(baseline["inputs"][key]["path"]))
                 == baseline["inputs"][key]["sha256"]
                 for key in ("kit_executable", "kit_experience", "scene", "approved_anchor"))

source = ROOT / "extension/llm_pda.simulator"
isolated = OUT / "isolated/llm_pda.simulator"
source_files = sorted(p.relative_to(source) for p in source.rglob("*") if p.is_file())
copy_identity = bool(source_files) and all(
    (isolated / relative).is_file() and sha(source / relative) == sha(isolated / relative)
    for relative in source_files)
fixture_source = ROOT / "docs/qa/evidence/TASK-0021/qa_cycle_3/isolated/llm_pda.simulator/stimuli/qa_fixture"
fixture = isolated / "stimuli/qa_fixture"
fixture_files = sorted(p.relative_to(fixture_source) for p in fixture_source.rglob("*") if p.is_file())
fixture_identity = bool(fixture_files) and all(
    (fixture / relative).is_file() and sha(fixture_source / relative) == sha(fixture / relative)
    for relative in fixture_files)
library = json.loads((fixture / "library.json").read_text(encoding="utf-8"))
asset_hashes = {item["path"]: sha(fixture / item["path"]) for item in library["assets"]}
assets_approved = all(asset_hashes[item["path"]] == item["sha256"] for item in library["assets"])

old_probe = (PREV / "task_0024_remaining_probe.py").read_text(encoding="utf-8")
new_probe = (OUT / "task_0024_remaining_probe.py").read_text(encoding="utf-8")
old_runner = (PREV / "run_kit_probe_remaining.py").read_text(encoding="utf-8")
new_runner = (OUT / "run_kit_probe_remaining.py").read_text(encoding="utf-8")
ast.parse(new_probe)
ast.parse(new_runner)
(OUT / "audio_fixture_probe.diff").write_text("".join(difflib.unified_diff(
    old_probe.splitlines(True), new_probe.splitlines(True),
    fromfile="cycle_3_probe", tofile="cycle_4_probe")), encoding="utf-8")
(OUT / "audio_fixture_runner.diff").write_text("".join(difflib.unified_diff(
    old_runner.splitlines(True), new_runner.splitlines(True),
    fromfile="cycle_3_runner", tofile="cycle_4_runner")), encoding="utf-8")
audio_mode_isolated = ("mode == \"research_audio\"" in new_runner
                       and 'else ROOT / "extension/llm_pda.simulator"' in new_runner
                       and "stimulus_root = (ws.PACKAGE_STIMULI_ROOT if mode == \"research_audio\"" in new_probe
                       and 'record(evidence, "synthetic_audio_in_qa_package_root"' in new_probe)
negative_fixture_separate = ('if mode == "asset_edge":\n                    shutil.copytree' in new_probe
                             and 'if mode == "asset_edge":\n            audio_path' in new_probe)


def pass_checkpoint(parent, mode):
    paths = list((OUT.parent / parent / mode).glob("*/"))
    if len(paths) != 1:
        return {"parent": parent, "mode": mode, "decision": "INVALIDATED", "reason": "run_count"}
    folder = paths[0]
    wrapper = json.loads((folder / "wrapper_evidence.json").read_text(encoding="utf-8"))
    probe = json.loads((folder / "probe_evidence.json").read_text(encoding="utf-8"))
    valid = (wrapper["status"] == "PASS" and wrapper["exit_code"] == 0
             and probe["status"] == "PASS"
             and all(item["status"] == "PASS" for item in probe["checks"])
             and not wrapper.get("unexpected_error_lines")
             and not wrapper.get("residual_new_kit_pids"))
    return {"parent": parent, "mode": mode, "run_id": wrapper["run_id"],
            "decision": "PASS_REUSED" if valid else "INVALIDATED",
            "checks": len(probe["checks"])}


checkpoints = ([pass_checkpoint("qa_cycle_0", mode) for mode in
                ("tier2_feature", "tier3_regression", "tier3_disabled", "tier3_external",
                 "tier3_research", "tier3_update_keep")]
               + [pass_checkpoint("qa_cycle_2", mode) for mode in ("update_replace", "ui")]
               + [pass_checkpoint("qa_cycle_3", "live")])

# Audit the setup and ownership assumptions for every mode that will still run.
mode_audit = {
    "research_audio": audio_mode_isolated and fixture_identity and assets_approved,
    "outage": ('secret.available = False' in new_probe
               and 'manager.preparation_status()["status"] == "PREPARED"' in new_probe),
    "edge_stale": ('if mode == "edge_stale":' in new_probe
                   and 'changed_profile_stale_and_start_blocked' in new_probe),
    "edge_external": ('if mode == "edge_external":' in new_probe
                      and 'late_completion_cannot_restore_artifact' in new_probe
                      and 'abort_cancels_inflight_late_result' in new_probe),
    "research_edge": ('if mode == "research_edge":' in new_probe
                      and 'disclosure_commit_failure_blocks_submit' in new_probe),
    "asset_edge": negative_fixture_separate,
    "update_pending": ('if mode in ("update_pending", "update_late"):' in new_probe
                       and 'pending_update_does_not_change_tor_plan' in new_probe),
    "update_invalid": ('"invalid" if mode == "update_invalid"' in new_probe
                       and 'slot.last_update_outcome == ("replace"' in new_probe),
    "normal_start_timing": ('for _ in range(3):\n            await app.next_update_async()' in new_probe
                            and 'await asyncio.wait_for(app.next_update_async(), timeout=30.0)' in new_probe),
    "strict_shutdown": ('natural_exit' in new_runner and 'residual_new_kit_pids' in new_runner
                        and 'unexpected_error_lines' in new_runner),
}
result = {"schema": "task_0024_cycle_4_batch_fixture_audit_v1",
          "branch": git("branch", "--show-current"), "head": git("rev-parse", "HEAD"),
          "candidate_unchanged": candidate_same, "kit_scene_anchor_unchanged": input_same,
          "isolated_extension_source_file_count": len(source_files),
          "isolated_extension_byte_identity": copy_identity,
          "synthetic_fixture_file_count": len(fixture_files),
          "synthetic_fixture_byte_identity": fixture_identity,
          "synthetic_asset_hashes": asset_hashes, "synthetic_assets_match_manifest": assets_approved,
          "probe_old_sha256": sha(PREV / "task_0024_remaining_probe.py"),
          "probe_new_sha256": sha(OUT / "task_0024_remaining_probe.py"),
          "runner_old_sha256": sha(PREV / "run_kit_probe_remaining.py"),
          "runner_new_sha256": sha(OUT / "run_kit_probe_remaining.py"),
          "negative_asset_fixture_separate": negative_fixture_separate,
          "mode_audit": mode_audit, "prior_checkpoints": checkpoints,
          "static_parse_pass": True}
result["pass"] = (result["branch"] == "codex/task-0024-prepared-tor-execution"
                  and result["head"] == baseline["head"] and candidate_same and input_same
                  and copy_identity and fixture_identity and assets_approved
                  and all(mode_audit.values())
                  and all(c["decision"] == "PASS_REUSED" for c in checkpoints))
(OUT / "setup_audit.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
print("PASS" if result["pass"] else "FAIL", OUT / "setup_audit.json")
raise SystemExit(0 if result["pass"] else 1)
