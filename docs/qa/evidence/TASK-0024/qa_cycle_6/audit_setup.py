"""Independent full prelaunch audit of TASK-0024 QA fixtures and dependencies."""
import ast
import difflib
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[5]
OUT = Path(__file__).resolve().parent
PREV = OUT.parent / "qa_cycle_4"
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
scene_manifest = ROOT / "scenes/highway_v4_interface.json"
package_manifest = isolated / "scenes/highway_v4_interface.json"
manager_file = isolated / "llm_pda_simulator/scenario_manager.py"
resolved_manifest = manager_file.resolve().parents[1] / "scenes/highway_v4_interface.json"
manifest_ready = (package_manifest.is_file() and resolved_manifest == package_manifest.resolve()
                  and sha(package_manifest) == sha(scene_manifest))
manifest_doc = json.loads(package_manifest.read_text(encoding="utf-8"))

fixture_source = ROOT / "docs/qa/evidence/TASK-0021/qa_cycle_3/isolated/llm_pda.simulator/stimuli/qa_fixture"
fixture = isolated / "stimuli/qa_fixture"
fixture_files = sorted(p.relative_to(fixture_source) for p in fixture_source.rglob("*") if p.is_file())
fixture_identity = bool(fixture_files) and all(
    (fixture / relative).is_file() and sha(fixture_source / relative) == sha(fixture / relative)
    for relative in fixture_files)
library = json.loads((fixture / "library.json").read_text(encoding="utf-8"))
asset_hashes = {item["path"]: sha(fixture / item["path"]) for item in library["assets"]}
asset_hashes_ready = all(asset_hashes[item["path"]] == item["sha256"] for item in library["assets"])
tone = next(x for x in library["assets"] if x["path"] == "assets/tone.wav")

# Execute the exact standalone verifier with its default root bound from the
# QA-isolated module path. This matches HMI's imported function semantics.
stimuli_file = isolated / "llm_pda_simulator/warning_stimuli.py"
spec = importlib.util.spec_from_file_location("qa_task24_isolated_warning_stimuli", stimuli_file)
module = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = module
spec.loader.exec_module(module)
default_root_ready = module.verify_packaged_audio.__kwdefaults__["package_root"].resolve() == (
    isolated / "stimuli").resolve()
positive_audio_metadata = module.verify_packaged_audio(str((fixture / tone["path"]).resolve()), tone["sha256"])
snapshot = module.load_warning_stimulus_library("qa_fixture")
positive_audio_ready = (default_root_ready and positive_audio_metadata["duration_ms"] == tone["duration_ms"]
                        and snapshot.document["library_id"] == "qa_fixture")

# Preserve separate negative controls without mutating the positive package.
outside = ROOT / "docs/qa/evidence/TASK-0024/qa_cycle_3/research_audio"
outside_wav = next(outside.rglob("tone.wav"))
outside_rejected = False
try:
    module.verify_packaged_audio(str(outside_wav.resolve()), tone["sha256"])
except module.StimulusError as exc:
    outside_rejected = "outside package" in str(exc).lower()
negative_root = OUT / "negative_stimuli"
negative_wav = negative_root / "qa_fixture/assets/tone.wav"
negative_wav.parent.mkdir(parents=True, exist_ok=True)
shutil.copyfile(fixture / tone["path"], negative_wav)
corrupt = negative_wav.read_bytes()
negative_wav.write_bytes(corrupt[:-1] + bytes((corrupt[-1] ^ 1,)))
tamper_rejected = False
try:
    module.verify_packaged_audio(str(negative_wav.resolve()), tone["sha256"], package_root=negative_root)
except module.StimulusError as exc:
    tamper_rejected = "digest mismatch" in str(exc).lower()

probe_old = (PREV / "task_0024_remaining_probe.py").read_text(encoding="utf-8")
probe_new = (OUT / "task_0024_remaining_probe.py").read_text(encoding="utf-8")
runner_old = (PREV / "run_kit_probe_remaining.py").read_text(encoding="utf-8")
runner_new = (OUT / "run_kit_probe_remaining.py").read_text(encoding="utf-8")
ast.parse(probe_new)
ast.parse(runner_new)
probe_expected = probe_old.replace(
    'expected_package = root / "docs/qa/evidence/TASK-0024/qa_cycle_4/isolated/llm_pda.simulator"',
    'expected_package = evidence_path.parents[2] / "isolated/llm_pda.simulator"', 1)
probe_delta_exact = probe_new == probe_expected
runner_identity = runner_new == runner_old
(OUT / "probe_delta.diff").write_text("".join(difflib.unified_diff(
    probe_old.splitlines(True), probe_new.splitlines(True),
    fromfile="cycle_4_probe", tofile="cycle_5_probe")), encoding="utf-8")

relative_lookups = {}
for file in sorted((isolated / "llm_pda_simulator").rglob("*.py")):
    matches = [line.strip() for line in file.read_text(encoding="utf-8").splitlines()
               if "Path(__file__).resolve().parents[" in line]
    if matches:
        relative_lookups[str(file.relative_to(isolated))] = matches
dependency_audit = {
    "scene_manifest_package_lookup": manifest_ready,
    "stimulus_root_default_for_hmi": default_root_ready,
    "installed_config": (isolated / "config/extension.toml").is_file(),
    "runtime_scene": (ROOT / "scenes/highway_v4_physics.usda").is_file(),
    "fixture_library": snapshot.document["library_id"] == "qa_fixture",
    "positive_audio_verifies_offline": positive_audio_ready,
    "outside_package_rejected_offline": outside_rejected,
    "tampered_wav_rejected_offline": tamper_rejected,
}


def reused(parent, mode):
    folders = list((OUT.parent / parent / mode).glob("*/"))
    if len(folders) != 1:
        return {"parent": parent, "mode": mode, "valid": False, "reason": "run_count"}
    folder = folders[0]
    wrapper = json.loads((folder / "wrapper_evidence.json").read_text(encoding="utf-8"))
    probe = json.loads((folder / "probe_evidence.json").read_text(encoding="utf-8"))
    valid = (wrapper["status"] == "PASS" and wrapper["exit_code"] == 0
             and probe["status"] == "PASS"
             and all(check["status"] == "PASS" for check in probe["checks"])
             and not wrapper.get("unexpected_error_lines")
             and not wrapper.get("residual_new_kit_pids"))
    return {"parent": parent, "mode": mode, "valid": valid, "run_id": wrapper["run_id"]}


checkpoints = ([reused("qa_cycle_0", mode) for mode in
                ("tier2_feature", "tier3_regression", "tier3_disabled", "tier3_external",
                 "tier3_research", "tier3_update_keep")]
               + [reused("qa_cycle_2", mode) for mode in ("update_replace", "ui")]
               + [reused("qa_cycle_3", "live")])
mode_audit = {
    "research_audio": ("mode == \"research_audio\"" in runner_new
                       and "synthetic_audio_in_qa_package_root" in probe_new
                       and positive_audio_ready),
    "outage": ('secret.available = False' in probe_new
               and 'credential_outage_after_preparation' in probe_new),
    "edge_stale": ('changed_condition_stale_and_start_blocked' in probe_new
                   and 'changed_profile_stale_and_start_blocked' in probe_new
                   and 'changed_scenario_stale_and_start_blocked' in probe_new),
    "edge_external": ('late_completion_cannot_restore_artifact' in probe_new
                      and 'abort_cancels_inflight_late_result' in probe_new),
    "research_edge": ('same_version_library_edit_stales_plan' in probe_new
                      and 'disclosure_commit_failure_blocks_submit' in probe_new),
    "asset_edge": ('post_preparation_asset_tamper_blocks_start' in probe_new
                   and tamper_rejected and outside_rejected),
    "update_pending_late": ('pending_update_does_not_change_tor_plan' in probe_new
                            and 'connector.update_release.set()' in probe_new),
    "update_invalid": ('"invalid" if mode == "update_invalid"' in probe_new
                       and 'slot.last_update_outcome == ("replace"' in probe_new),
    "start_timing": ('await asyncio.wait_for(app.next_update_async(), timeout=30.0)' in probe_new
                     and 'for _ in range(3):\n            await app.next_update_async()' in probe_new),
    "strict_wrapper": ('natural_exit' in runner_new and 'residual_new_kit_pids' in runner_new
                       and 'unexpected_error_lines' in runner_new),
}
result = {"schema": "task_0024_cycle_5_batch_setup_audit_v1",
          "branch": git("branch", "--show-current"), "head": git("rev-parse", "HEAD"),
          "candidate_unchanged": candidate_same, "kit_scene_anchor_unchanged": input_same,
          "isolated_extension_file_count": len(source_files), "isolated_extension_byte_identity": copy_identity,
          "scene_manifest_source_sha256": sha(scene_manifest), "scene_manifest_package_sha256": sha(package_manifest),
          "scene_manifest_lookup": str(resolved_manifest), "scene_manifest_schema": manifest_doc.get("schema"),
          "synthetic_fixture_file_count": len(fixture_files), "synthetic_fixture_byte_identity": fixture_identity,
          "synthetic_asset_hashes": asset_hashes, "synthetic_assets_match_manifest": asset_hashes_ready,
          "positive_audio_metadata": positive_audio_metadata, "library_digest": snapshot.digest,
          "relative_lookups": relative_lookups, "dependency_audit": dependency_audit,
          "mode_audit": mode_audit, "prior_checkpoints": checkpoints,
          "probe_exact_path_delta": probe_delta_exact, "strict_runner_unchanged": runner_identity,
          "static_parse_pass": True}
result["pass"] = (result["branch"] == "codex/task-0024-prepared-tor-execution"
                  and result["head"] == baseline["head"] and candidate_same and input_same
                  and copy_identity and manifest_ready and fixture_identity and asset_hashes_ready
                  and probe_delta_exact and runner_identity and all(dependency_audit.values())
                  and all(mode_audit.values()) and all(item["valid"] for item in checkpoints))
(OUT / "setup_audit.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
print("PASS" if result["pass"] else "FAIL", OUT / "setup_audit.json")
raise SystemExit(0 if result["pass"] else 1)
