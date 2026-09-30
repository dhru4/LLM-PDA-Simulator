"""Cycle-6 QA-only fixture/resource audit before any Kit launch."""
import ast
import hashlib
import json
from pathlib import Path

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[4]
PROBE = OUT / "task_0024_remaining_probe.py"
WRAPPER = OUT / "run_kit_probe_remaining.py"
PACKAGE = OUT / "package/llm_pda.simulator"
CANDIDATE = ROOT / "extension/llm_pda.simulator"
FIXTURE = ROOT / "docs/qa/evidence/TASK-0021/qa_cycle_3/isolated/llm_pda.simulator/stimuli/qa_fixture"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


checks = {}
for path in (PROBE, WRAPPER):
    ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
checks["qa_python_parses"] = True
source = PROBE.read_text(encoding="utf-8")
wrapper = WRAPPER.read_text(encoding="utf-8")
checks["exact_stale_start_error_listed"] = '"Prepared scenario context is missing or stale."' in source
checks["late_response_has_observation_and_time_order"] = all(
    term in source for term in ("update_responded_at >= tor_at", "post_tor_update_cancelled_without_acceptance",
                           "same_frame_response_ready_before_tor"))
checks["no_update_self_comparison"] = 'else warnings[0]["details"]["warning_plan"]' not in source
checks["independent_sealed_hmi_event_digests"] = all(
    term in source for term in ("expected_plan =", "expected_digest = wp.canonical_digest(expected_plan)",
                           'wp.canonical_digest(hmi_at_tor["warning_plan"])',
                           'warnings[0]["details"]["execution"]["hmi_returned_plan_digest"]'))
modes = ("fixed", "disabled", "external", "research", "research_audio", "asset_after_start",
         "fixed_visual_audio", "fixed_audio_only", "regression", "ui", "live", "outage",
         "edge_stale", "edge_external", "research_edge", "asset_edge", "repeat_tor",
         "backend_after_start", "update_keep", "update_replace", "update_invalid",
         "update_pending", "update_late", "update_cutoff", "update_timeout",
         "update_outage", "update_disclosure_failure", "update_duplicate",
         "update_reset", "update_abort", "update_complete")
checks["all_planned_modes_named"] = all(mode in source or mode in wrapper for mode in modes)
checks["isolated_devpath_for_positive_audio"] = 'mode in ("research_audio", "asset_after_start")' in wrapper
candidate_files = sorted(p for p in CANDIDATE.rglob("*") if p.is_file() and "__pycache__" not in p.parts)
different = [str(p.relative_to(CANDIDATE)) for p in candidate_files
             if not (PACKAGE / p.relative_to(CANDIDATE)).is_file()
             or digest(p) != digest(PACKAGE / p.relative_to(CANDIDATE))]
checks["candidate_package_exact"] = not different
checks["scene_interface_exact"] = digest(ROOT / "scenes/highway_v4_interface.json") == digest(
    PACKAGE / "scenes/highway_v4_interface.json")
fixture_files = sorted(p for p in FIXTURE.rglob("*") if p.is_file())
fixture_different = [str(p.relative_to(FIXTURE)) for p in fixture_files
                     if not (PACKAGE / "stimuli/qa_fixture" / p.relative_to(FIXTURE)).is_file()
                     or digest(p) != digest(PACKAGE / "stimuli/qa_fixture" / p.relative_to(FIXTURE))]
checks["synthetic_fixture_exact"] = not fixture_different
library = json.loads((PACKAGE / "stimuli/qa_fixture/library.json").read_text(encoding="utf-8"))
asset = PACKAGE / "stimuli/qa_fixture/assets/tone.wav"
checks["synthetic_wav_inside_approved_package"] = asset.is_file() and str(asset.resolve()).startswith(
    str((PACKAGE / "stimuli").resolve())) and digest(asset) in json.dumps(library)
checks["negative_asset_mode_separate"] = "post_preparation_asset_tamper_blocks_start" in source
checks["strict_wrapper_gates"] = all(term in wrapper for term in
                                       ("natural_exit", "unexpected_errors", "residual_new_kit_pids",
                                        "assertion_detected"))
result = {"schema": "task_0024_cycle_6_static_preflight_v1", "checks": checks,
          "candidate_files": len(candidate_files), "candidate_package_differences": different,
          "fixture_differences": fixture_different, "planned_modes": modes,
          "scene_interface_sha256": digest(ROOT / "scenes/highway_v4_interface.json"),
          "synthetic_wav_sha256": digest(asset), "pass": all(checks.values())}
(OUT / "static_preflight.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
print("PASS" if result["pass"] else "FAIL", OUT / "static_preflight.json")
raise SystemExit(0 if result["pass"] else 1)
