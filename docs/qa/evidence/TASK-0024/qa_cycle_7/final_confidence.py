"""Static prelaunch review and later full strict-wrapper/event-file confidence gate.

The default mode is intentionally unavailable until every listed Kit run exists.
Use --static-only for the Orchestrator's pre-Kit fixture review.
"""
import argparse
import ast
import hashlib
import json
from pathlib import Path
import subprocess

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[4]
PACKAGE = OUT / "package/llm_pda.simulator"
CANDIDATE = ROOT / "extension/llm_pda.simulator"
SCENE = ROOT / "scenes/highway_v4_physics.usda"
INTERFACE = ROOT / "scenes/highway_v4_interface.json"
ANCHOR = ROOT / "docs/qa/pre_qa_anchors/TASK-0024-v1.json"
KIT = Path(r"D:\ov\kit-app-template\_build\windows-x86_64\release\kit\kit.exe")
EXPERIENCE = Path(r"D:\ov\kit-app-template\_build\windows-x86_64\release\apps\llmpda.sim.kit")
FIXTURE = ROOT / "docs/qa/evidence/TASK-0021/qa_cycle_3/isolated/llm_pda.simulator/stimuli/qa_fixture"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def canonical(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":"),
                                     ensure_ascii=False, allow_nan=False).encode("utf-8")).hexdigest()


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def supported_modes(source):
    module = ast.parse(source)
    for node in module.body:
        if isinstance(node, ast.Assign) and any(isinstance(target, ast.Name)
                                                and target.id == "SUPPORTED_MODES"
                                                for target in node.targets):
            if isinstance(node.value, ast.Call) and isinstance(node.value.func, ast.Name) \
                    and node.value.func.id == "frozenset" and len(node.value.args) == 1:
                return {item.value for item in node.value.args[0].elts}
    raise RuntimeError("Probe lacks a literal SUPPORTED_MODES declaration")


def static_audit(expected_anchor_sha, matrix):
    probe = OUT / "task_0024_remaining_probe.py"
    runner = OUT / "run_kit_probe_remaining.py"
    for path in (probe, runner, OUT / "build_expectation_matrix.py", Path(__file__)):
        ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    source = probe.read_text(encoding="utf-8")
    runner_source = runner.read_text(encoding="utf-8")
    modes = matrix["modes"]
    candidate_files = sorted(p for p in CANDIDATE.rglob("*")
                             if p.is_file() and "__pycache__" not in p.parts)
    changed_copy = [str(p.relative_to(CANDIDATE)) for p in candidate_files
                    if not (PACKAGE / p.relative_to(CANDIDATE)).is_file()
                    or sha(p) != sha(PACKAGE / p.relative_to(CANDIDATE))]
    fixture_files = sorted(p for p in FIXTURE.rglob("*") if p.is_file())
    changed_fixture = [str(p.relative_to(FIXTURE)) for p in fixture_files
                       if not (PACKAGE / "stimuli/qa_fixture" / p.relative_to(FIXTURE)).is_file()
                       or sha(p) != sha(PACKAGE / "stimuli/qa_fixture" / p.relative_to(FIXTURE))]
    library = load(PACKAGE / "stimuli/qa_fixture/library.json")
    audio = PACKAGE / "stimuli/qa_fixture/assets/tone.wav"
    checks = {
        "python_ast_parse": True,
        "matrix_covers_exact_probe_modes": set(modes) == supported_modes(source),
        "tier_counts": matrix["tier3_count"] == 13 and matrix["tier4_count"] == 22,
        "candidate_package_exact": bool(candidate_files) and not changed_copy,
        "scene_interface_exact": sha(INTERFACE) == sha(PACKAGE / "scenes/highway_v4_interface.json"),
        "synthetic_fixture_exact": bool(fixture_files) and not changed_fixture,
        "synthetic_wav_approved_hash": audio.is_file() and sha(audio) in json.dumps(library),
        "per_run_audio_isolation": "shutil.copytree(OUT / \"package/llm_pda.simulator\", extension_root)" in runner_source
                                  and 'expected_package = evidence_path.parent / "llm_pda.simulator"' in source,
        "historical_presented_preserved": 'hmi["message_text_rendered"] is False' in source
                                          and 'hmi_execution"]["presented"] is False' not in source,
        "exact_stale_start_error_accepted": '"Prepared scenario context is missing or stale."' in source,
        "no_warning_event_self_comparison": 'else warnings[0]["details"]["warning_plan"]' not in source,
        "takeover_sample_before_reset": source.index("authority_at_tor =") < source.index("manager.reset_trial()", source.index("authority_at_tor =")),
        "cutoff_drain_held_and_restored": all(x in source for x in
                                               ("manager._drain_warning_update = lambda: None",
                                                "manager._drain_warning_update = original_update_drain",
                                                "same_frame_response_ready_before_tor")),
        "distinct_pending_late_event_oracle": all(x in source for x in
                                                   ("pending_at_tor_sealed_revision",
                                                    "post_tor_update_cancelled_without_acceptance",
                                                    "participant_event_distinguishes_pending_and_late_cancel")),
        "pending_worker_explicit_cleanup": "connector.close()  # Explicitly release both blocked QA transports." in source,
        "adversarial_replace_response": '"keep" if mode == "update_keep" else "replace"' in source,
        "update_timeout_does_not_shorten_pretrial_policy": (
            '"timeout_s": 3.0' in source
            and "controlled_update_deadline_only_after_prepared_start" in source
            and "active_update_provider._monotonic = original_monotonic" in source),
        "traffic_unavailable_and_scope_oracles": all(x in source for x in
                                                       ("update_traffic_unavailable", "update_unauthorized_scope",
                                                        "selected_traffic_unavailable",
                                                        "Update requires an authorized external warning binding.")),
        "sequential_revision_oracle": "sequential_second_replace_and_parent_lineage" in source,
        "off_frame_completion_file_oracle": "off_frame_complete_finalizes_event_file_immediately" in source,
        "reenable_single_owner_oracle": "extension_reenable_single_ui_and_callback_" in source,
        "research_edge_distinct_provisional_oracle": (
            "failed_second_disclosure_leaves_distinct_provisional_file" in source
            and 'mode == "research_edge"' in Path(__file__).read_text(encoding="utf-8")),
        "strict_wrapper_gates": all(x in runner_source for x in
                                    ("natural_exit", "unexpected_errors", "residual_new_kit_pids",
                                     "assertion_detected")),
        "anchor_canonical_sha_from_caller": canonical(load(ANCHOR)) == expected_anchor_sha,
    }
    inputs = {name: {"path": str(path), "sha256": sha(path)} for name, path in
              (("kit", KIT), ("experience", EXPERIENCE), ("scene", SCENE),
               ("scene_interface", INTERFACE), ("anchor", ANCHOR),
               ("probe", probe), ("runner", runner), ("matrix", OUT / "expectation_matrix.json"))}
    branch = subprocess.check_output(["git", "branch", "--show-current"], cwd=ROOT,
                                     text=True).strip()
    checks["expected_task_branch"] = branch == "codex/task-0024-prepared-tor-execution"
    result = {"schema": "task_0024_cycle_7_static_preflight_v1", "branch": branch,
              "checks": checks, "candidate_file_count": len(candidate_files),
              "candidate_copy_differences": changed_copy,
              "synthetic_fixture_differences": changed_fixture,
              "inputs": inputs, "pass": all(checks.values())}
    (OUT / "static_preflight.json").write_text(json.dumps(result, indent=2) + "\n",
                                                encoding="utf-8")
    return result


def runtime_audit(matrix):
    results = []
    for mode, expected in matrix["modes"].items():
        runs = list((OUT / mode).glob("*/wrapper_evidence.json"))
        if len(runs) != 1:
            results.append({"mode": mode, "pass": False, "reason": "expected exactly one strict Kit run",
                            "run_count": len(runs)})
            continue
        run = runs[0].parent
        wrapper = load(runs[0])
        probe = load(run / "probe_evidence.json")
        probe_checks = {item["name"]: item["status"] for item in probe["checks"]}
        passed = (wrapper["status"] == "PASS" and wrapper["natural_exit"]
                  and wrapper["exit_code"] == 0 and not wrapper["unexpected_error_lines"]
                  and not wrapper["residual_new_kit_pids"] and not wrapper["assertion_detected"]
                  and probe["status"] == "PASS"
                  and all(status == "PASS" for status in probe_checks.values())
                  and probe_checks.get(expected["required_probe_check"]) == "PASS")
        provider_count = expected["provider_transport_requests"]
        if provider_count is not None:
            passed &= probe.get("connector_request_count") == provider_count
        if mode in ("research_audio", "asset_after_start"):
            run_package = run / "llm_pda.simulator"
            run_audio = run_package / "stimuli/qa_fixture/assets/tone.wav"
            passed &= (Path(wrapper["extension_root"]).resolve() == run_package.resolve()
                       and run_audio.is_file()
                       and sha(run_audio) == sha(PACKAGE / "stimuli/qa_fixture/assets/tone.wav"))
        event_paths = list((run / "participant_data").rglob("*_events.json"))
        event_digest = None
        facts = {}
        selected_paths = event_paths
        if mode == "research_edge":
            finalized = [path for path in event_paths if load(path).get("final_state") == "ABORTED"
                         and load(path).get("started_utc") is not None]
            provisional = [path for path in event_paths if load(path).get("provisional") is True
                           and load(path).get("started_utc") is None]
            passed &= len(event_paths) == 2 and len(finalized) == 1 and len(provisional) == 1
            if len(finalized) == 1 and len(provisional) == 1:
                final_doc, reserved_doc = load(finalized[0]), load(provisional[0])
                passed &= (reserved_doc.get("events") == []
                           and "final_state" not in reserved_doc
                           and all(reserved_doc.get(key) == final_doc.get(key)
                                   for key in ("participant_id", "session_id", "trial_number",
                                               "condition_id", "scenario_name")))
                facts["abandoned_provisional_path"] = str(provisional[0])
                facts["abandoned_provisional_sha256"] = sha(provisional[0])
            selected_paths = finalized
        if expected["participant_final_state"] is not None and len(selected_paths) != 1:
            passed = False
        if selected_paths:
            if len(selected_paths) != 1:
                passed = False
            else:
                event_path = selected_paths[0]
                payload = load(event_path)
                event_digest = sha(event_path)
                warning = [x for x in payload["events"] if x["event_type"] == "warning_plan"]
                disclosure = [x for x in payload["events"] if x["event_type"] == "research_disclosure"]
                outcomes = [x["details"].get("outcome") for x in payload["events"]
                            if x["event_type"] == "warning_update"]
                facts.update({"event_path": str(event_path), "event_sha256": event_digest,
                              "warning_events": len(warning), "disclosures": len(disclosure),
                              "warning_update_outcomes": outcomes,
                              "final_state": payload.get("final_state")})
                passed &= len(warning) == expected["warning_events"]
                if expected["participant_final_state"] is not None:
                    passed &= payload.get("final_state") == expected["participant_final_state"]
                if expected["research_disclosure_events"] is not None:
                    passed &= len(disclosure) == expected["research_disclosure_events"]
                passed &= all(outcome in outcomes for outcome in expected["warning_update_required"])
                passed &= all(outcome not in outcomes for outcome in expected["warning_update_forbidden"])
                if mode == "update_sequential":
                    passed &= outcomes.count("replace") >= 2 and outcomes.count("pending") >= 2
                if warning and expected["sealed_revision"] is not None:
                    details = warning[0]["details"]
                    plan = details["warning_plan"]
                    hmi = details["hmi_execution"]
                    audit = details["preparation"]
                    execution = details["execution"]
                    digest = canonical(plan)
                    passed &= (digest == audit["plan_digest"] == execution["sealed_plan_digest"]
                               == execution["hmi_input_digest"] == execution["hmi_returned_plan_digest"]
                               and canonical(hmi["warning_plan"]) == digest
                               and audit["revision"] == expected["sealed_revision"]
                               and execution["execution_outcome"] == expected["execution_outcome"]
                               and execution["backend_status"] == {
                                   name: hmi["backend_status"].get(name)
                                   for name in execution["requested_backends"]})
                    if mode == "backend_after_start":
                        passed &= hmi["backend_status"].get("visual_text") is False \
                                  and hmi["message_text_rendered"] is False
                    if mode == "asset_after_start":
                        passed &= hmi["backend_status"].get("approved_audio") is False \
                                  and hmi["audio_failure_category"] == "asset_verification_failed"
                    if mode == "research_audio":
                        passed &= hmi["backend_status"].get("approved_audio") is True
                    facts.update({"plan_digest": digest, "revision": audit["revision"],
                                  "execution_outcome": execution["execution_outcome"]})
                if mode == "live":
                    passed &= payload["warning_execution"]["mode"] == "LIVE_EXTERNAL"
                elif warning:
                    passed &= payload["warning_execution"]["mode"] == "PREPARED"
        elif expected["warning_events"] != 0:
            passed = False
        results.append({"mode": mode, "tier": expected["tier"], "run": str(run),
                        "probe_checks": len(probe_checks), "provider_calls": probe.get("connector_request_count"),
                        "pass": bool(passed), **facts})
    return results


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--expected-anchor-sha", required=True)
    parser.add_argument("--static-only", action="store_true")
    args = parser.parse_args()
    matrix = load(OUT / "expectation_matrix.json")
    static = static_audit(args.expected_anchor_sha, matrix)
    if args.static_only:
        print("PASS" if static["pass"] else "FAIL", OUT / "static_preflight.json")
        return 0 if static["pass"] else 1
    tier1 = load(OUT / "tier1_summary.json")
    tier1_pass = len(tier1) == 4 and all(item["exit_code"] == 0 for item in tier1)
    smoke_runs = list((OUT / "tier2_smoke").glob("*/wrapper_evidence.json"))
    smoke_pass = len(smoke_runs) == 1 and load(smoke_runs[0])["status"] == "PASS"
    gate = load(OUT / "pre_qa_replay.json")
    gate_pass = (gate["result"] == "PRE_QA_READY"
                 and gate["approved_anchor_digest"] == args.expected_anchor_sha
                 and not gate["failed_required_ids"])
    tier3_audit = load(OUT / "tier3_audit.json")
    results = runtime_audit(matrix)
    final = {"schema": "task_0024_cycle_7_final_confidence_v1",
             "static_pass": static["pass"], "tier1_pass": tier1_pass,
             "tier2_smoke_pass": smoke_pass, "pre_qa_gate_pass": gate_pass,
             "tier3_event_audit_pass": tier3_audit["pass"],
             "runtime_modes": results,
             "pass": (static["pass"] and tier1_pass and smoke_pass and gate_pass
                      and tier3_audit["pass"] and len(results) == len(matrix["modes"])
                      and all(item["pass"] for item in results))}
    (OUT / "final_confidence.json").write_text(json.dumps(final, indent=2) + "\n",
                                               encoding="utf-8")
    print("PASS" if final["pass"] else "FAIL", OUT / "final_confidence.json")
    return 0 if final["pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
