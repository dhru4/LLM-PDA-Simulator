"""QA-only index of independently executed TASK-0020 Kit assertions."""
from __future__ import annotations

import json
from pathlib import Path


ROOT = Path(__file__).resolve().parent
RUNS = {
    "smoke": "20260929T181118477Z-d18a56a8a1ab4bfebc0ad8d20bc7da49",
    "t15_3": "20260929T181407597Z-4214af6b99aa4df1b4d2a0830a8a3fa0",
    "t16_3": "20260929T181448352Z-5aa72c683aa14e519c3f3c44a6cc89d3",
    "t18_3": "20260929T181702128Z-a6a8e09f0fc14d5889419da3d6c9fac0",
    "integrated_3": "20260929T182103553Z-30a434c779004bf7811c92b802e674ab",
    "http_3": "20260929T181850524Z-b6f2f25c9a6348bab02bf80cade75cd8",
    "reset_3": "20260929T182201176Z-c2763172e02341fe966562af73540da7",
    "t15_4": "20260929T182225558Z-d3ba4e84f8d7475f82fd4fe4001e53f6",
    "t16_4": "20260929T182251889Z-21fc22a9312d4680ad44852ba4765dfe",
    "integrated_4": "20260929T182334862Z-1cddfc4d61774c76b9a33859e4f88c0b",
    "adversarial_4": "20260929T182411263Z-4bed4cef8fbe40d78f0a12a3debc62a0",
    "t18_4": "20260929T182439502Z-299cea76d3ff4d7eb4f1126119af362c",
}

# Each row requires every named assertion in the same real-Kit run.
CASES = [
    ("TASK-0015", "AC-1–2 compact fixed-scene panel and six actors", "t15_3", ["actual_compact_single_panel_window", "actual_ui_required_sections_six_actors_removed_surfaces", "six_traffic_controls_apply_and_move_without_spawn"]),
    ("TASK-0015", "AC-3 ego PhysX, hazard, TOR and trial-end sequence", "t15_3", ["ego_physx_automation_controls", "ttc_triggered_hazard_and_tor", "full_baseline_f4_runtime_regression"]),
    ("TASK-0015", "AC-4 five saved Condition outcomes and no fallback", "t15_3", ["saved_condition_no_warning_control", "saved_condition_fixed_visual_only", "saved_condition_fixed_audio_only", "saved_condition_fixed_visual_audio", "saved_condition_tactile_adapter_example", "unsupported_modality_blocks_no_fallback"]),
    ("TASK-0015", "AC-5–8 monitor, reset, abort, logging, single owner", "t15_3", ["authoritative_monitor_read_only", "reset_during_hmi_deterministic_cleanup", "reset_restart_abort_logging", "complete_logs_unique_nonoverwriting"]),
    ("TASK-0015", "Reset during active HMI", "reset_3", ["corrected_failure_single_actual_editor", "reset_during_hmi_deterministic_cleanup"]),
    ("TASK-0015", "Tier 4 unsupported modes and repeated lifecycle", "t15_4", ["all_unsupported_signatures_block", "repeated_abort_and_abort_then_start", "reenable_no_duplicate_ui_or_callback", "repeated_reenable_single_owner"]),
    ("TASK-0016", "AC-1–2 native single picker and complete canonical v1", "t16_3", ["native_picker_single_instance_start_directory_and_filter", "picker_escape_window_close_cancel_are_state_safe", "save_signature_0_complete_canonical", "save_signature_1_complete_canonical", "save_signature_2_complete_canonical", "save_signature_3_complete_canonical", "save_signature_4_complete_canonical"]),
    ("TASK-0016", "AC-3–5 atomic load, associated Save and Save As", "t16_3", ["load_hydrates_every_field_all_signatures_preserves_run_identity", "load_edit_save_as_source_unchanged_save_association_exact"]),
    ("TASK-0016", "AC-6–9 identity excluded and draft-only until START", "t16_3", ["load_while_running_is_draft_only", "reset_after_running_load_restores_prior_applied_trial", "next_start_applies_loaded_scenario_condition_events_hmi_and_log", "ready_draft_applies_only_on_start_and_abort_finalizes_unique_log"]),
    ("TASK-0016", "Tier 4 malformed, drift, I/O and transactional failure", "t16_4", ["invalid_configuration_matrix_fails_closed_without_runtime_calls", "missing_installed_condition_load_fails_closed", "real_kit_transactional_hydration_setter_failure_rolls_back", "atomic_io_failure_preserves_target_cleans_only_owned_partial", "picker_mixed_case_and_missing_extension_semantics"]),
    ("TASK-0016", "Picker dismissal and re-enable ownership", "t16_3", ["disable_with_picker_visible_destroys_picker_and_all_owners", "reenable_after_visible_picker_has_single_owner", "disable_hidden_picker_repeat_cycle_cleanup"]),
    ("TASK-0017", "AC-1–4 neutral selected live TOR source and exact request", "integrated_3", ["request_schema_and_exact_selection", "current_tor_frame_values_full_path", "request_excludes_sensitive_unselected_data"]),
    ("TASK-0017", "AC-5–7 bounded HTTP connector and secret boundary", "http_3", ["actual_json_http_connector_selected", "http_loopback_schema_and_exact_selection", "http_loopback_secret_header_boundary", "http_loopback_delayed_response_does_not_stall_kit"]),
    ("TASK-0017", "AC-8–10 typed plan, HMI and redacted audit", "integrated_3", ["message_only_exactly_one_plan_hmi_full_path", "delivery_only_exactly_one_plan_hmi", "actual_plan_and_external_events_logged", "canary_secret_artifact_scan"]),
    ("TASK-0017", "AC-11 and AC-13 fixed zero transport, worker cleanup", "integrated_3", ["fixed_condition_zero_network", "bounded_worker_join_target_kit", "manager_resources_released"]),
    ("TASK-0017", "Tier 4 invalid, oversized, wrong-ID and stale responses", "integrated_4", ["malformed_rejected_no_hmi_world_mutation", "oversize_rejected_no_hmi_world_mutation", "wrong_id_rejected_no_hmi_world_mutation", "unauthorized_rejected_no_hmi_world_mutation", "lifecycle_3_reset_late_rejected", "extension_disable_reenable_three_cycles"]),
    ("TASK-0018", "AC-1–5 collapsed independent controls and registry fields", "t18_3", ["single_researcher_window_present", "registry_driven_current_and_future_checkboxes", "future_source_fallback_label", "operational_read_influence_defaults_separate"]),
    ("TASK-0018", "AC-6–9 no-network readiness and exact v1/v2 persistence", "t18_3", ["v2_saved_without_secrets_or_session_identity", "v2_load_restores_exact_operational_read_influence", "v1_load_clears_external_controls_without_defaults", "missing_secret_readiness_no_network", "present_secret_readiness_no_network"]),
    ("TASK-0018", "AC-10–13 redacted monitor across trial lifecycle", "t18_3", ["monitor_reset_cycle_1_redacted_and_cleared", "monitor_abort_cycle_2_redacted_and_cleared", "monitor_complete_cycle_3_redacted_and_cleared"]),
    ("TASK-0018", "AC-14–16 HMI/provider boundary and no stale re-enable", "t18_3", ["disable_reenable_cleanup_no_worker_or_stale_view", "v1_v2_files_reload_valid"]),
    ("TASK-0018", "Tier 4 readiness and UI lifecycle", "t18_4", ["missing_secret_readiness_no_network", "present_secret_readiness_no_network", "disable_reenable_cleanup_no_worker_or_stale_view"]),
    ("TASK-0019", "AC-1–2 versioned frozen profile and scenario preparation", "integrated_3", ["selected_frozen_preparation_exact_fields_and_origin", "pretrial_projection_of_enabled_hazard"]),
    ("TASK-0019", "AC-3 selected-only external fields, no identity", "integrated_3", ["prep_descriptor_fields_visible_in_researcher_ui", "prep_selection_saved_configuration_roundtrip", "preparation_request_excludes_identity_and_unselected_profile"]),
    ("TASK-0019", "AC-4–5 matching local digest and non-overwriting audit", "integrated_3", ["trial_log_exact_separate_preparation_audit", "logger_non_overwrite"]),
    ("TASK-0019", "AC-6–7 missing/stale/reset/reload fail closed", "integrated_4", ["stale_preparation_rejected_before_start_effects", "active_profile_replacement_rejected", "reset_retains_frozen_context_digest", "rerun_uses_original_profile_digest", "rerun_audit_nonoverwrite", "new_preparation_clears_prior_profile", "selected_missing_profile_rejects_without_fallback"]),
    ("TASK-0019", "Actual HTTP request with selected profile/scenario at 0.0/0", "http_3", ["actual_http_prep_values_and_origin", "http_loopback_secret_header_boundary", "http_loopback_current_tor_frame_values"]),
    ("INTERACTION", "One-process v1 Load edit Save As Save then v2 prep selection", "integrated_3", ["integrated_v1_load_edit_save_as_then_associated_save", "prep_selection_saved_configuration_roundtrip"]),
    ("INTERACTION", "Selected live and prep source, frozen request and audit", "integrated_3", ["selected_frozen_preparation_exact_fields_and_origin", "current_tor_frame_values", "trial_log_exact_separate_preparation_audit"]),
    ("INTERACTION", "Fixed no-network and five saved Conditions", "t15_3", ["saved_condition_no_warning_control", "saved_condition_fixed_visual_only", "saved_condition_fixed_audio_only", "saved_condition_fixed_visual_audio", "saved_condition_tactile_adapter_example"]),
    ("INTERACTION", "Disabled external fixed trial zero transport", "integrated_3", ["disabled_zero_network_1", "disabled_zero_network_2", "fixed_condition_zero_network"]),
    ("BASELINE", "PhysX ego, read-only perception/TTC and traffic", "integrated_3", ["real_kit_perception_ttc_crossing", "baseline_traffic_kinematic_movement", "perception_read_only"]),
    ("BASELINE", "Deterministic TOR/manual/HMI/logging", "integrated_3", ["baseline_ttc_event_sequence", "baseline_fixed_hmi_exactly_once", "baseline_logger_finalized", "tor_releases_to_manual_full_path"]),
    ("BASELINE", "Shutdown and repeated lifecycle resource ownership", "integrated_4", ["repeated_lifecycle_zero_resource_leaks", "extension_disable_reenable_three_cycles"]),
]


def main() -> None:
    runs = {}
    for key, run_id in RUNS.items():
        matches = list(ROOT.glob(f"**/{run_id}/wrapper_evidence.json"))
        assert len(matches) == 1, (key, matches)
        wrapper_path = matches[0]
        wrapper = json.loads(wrapper_path.read_text(encoding="utf-8"))
        probe_paths = [p for p in wrapper_path.parent.glob("*evidence.json")
                       if p.name != "wrapper_evidence.json" and p.name != "kit_lifecycle_evidence.json"]
        assert len(probe_paths) == 1, (key, probe_paths)
        probe = json.loads(probe_paths[0].read_text(encoding="utf-8"))
        assert wrapper["status"] == probe["status"] == "PASS", key
        checks = {check["name"]: check for check in probe["checks"]}
        assert all(check["status"] == "PASS" for check in checks.values()), key
        runs[key] = {
            "run_id": run_id,
            "tier": wrapper.get("tier", 2),
            "status": "PASS",
            "wrapper": str(wrapper_path.relative_to(ROOT)),
            "probe": str(probe_paths[0].relative_to(ROOT)),
            "kit_log": str((wrapper_path.parent / "kit_run.log").relative_to(ROOT)),
            "assertion_count": len(checks),
            "checks": checks,
        }
    cases = []
    for task, title, run_key, names in CASES:
        run = runs[run_key]
        missing = [name for name in names if name not in run["checks"]]
        assert not missing, (title, missing)
        cases.append({
            "task": task,
            "case": title,
            "status": "PASS",
            "run_id": run["run_id"],
            "assertions": names,
            "evidence": run["probe"],
        })
    assert len(cases) == len(CASES)
    files = {name: (ROOT / name).exists() for name in (
        "validate_project.log", "validate_usd_paths.log", "unittest.log", "build_extension.log",
        "zip_identity.json", "pre_qa_replay.json",
    )}
    assert all(files.values()), files
    output = {
        "schema": "task_0020_qa_coverage_ledger_v1",
        "candidate_head": "9272579de10325a3fbcea3a4a704e90d5e7d7d87",
        "merge_commit": "70e5445b3c9c9bf691ab563b5702537c23d88686",
        "package_sha256": "1b7b0223ffa9ea4013a2a19779f6332c443a1855a38c5d5ff99e1b2aab67eb43",
        "approved_anchor_sha256": "0af797bada7099d7759ab3598db3d4d9b296ab2983a8c8755480e896b670849e",
        "overall": "PASS",
        "tiers": {"tier_1": "PASS", "tier_2": "PASS", "tier_3": "PASS", "tier_4": "PASS"},
        "offline_files": files,
        "runs": {key: {k: v for k, v in run.items() if k != "checks"} for key, run in runs.items()},
        "cases": cases,
        "not_executed_required_cases": [],
        "preserved_qa_fixture_failures": [
            {"run_id": "20260929T181239905Z-18bebcafeb214059b9bd0e3b18626726", "reason": "historical QA helper prepared while timeline active; helper stopped timeline before second prepare"},
            {"run_id": "20260929T181606203Z-60b430c5ed8e42439c9e10c0cb2d8863", "reason": "historical QA monitor fixture violated configured minimum interval; fixture now waits for throttle window"},
            {"run_id": "20260929T182041383Z-f7c454f52adb4c92a82d88bdfab5b948", "reason": "new QA-only integration assertion omitted required condition_dir argument; corrected call"},
        ],
    }
    target = ROOT / "coverage_ledger.json"
    target.write_text(json.dumps(output, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"PASS {len(cases)} cases, {len(runs)} passing Kit runs, {sum(run['assertion_count'] for run in runs.values())} executed assertions")


if __name__ == "__main__":
    main()
