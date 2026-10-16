# TASK-0031 - XR Integration Task 6: remote lifecycle controls and command audit

**Status:** USER_ACCEPTED
**Created:** 2026-10-07  
**Owner:** Orchestrator  
**Baseline version:** v0.8.0; accepted xr-integration de8f3f4d84645aa5ed1cfa5752a4c542fef28793

## 1. Researcher request

Researcher explicitly accepts Task5 source2489e40 despite not having manually inspected everything. Acceptance-only de8f3f4 records that limitation, preserves original manifest/evidence, and is fast-forwarded/pushed to xr-integration. New working branch codex/xr-task-06-lifecycle-controls starts from de8f3f4, matching recent XR branch naming. This is XR Integration Task6, not repository/main Task6. Preserve all accepted Task5 evidence, QA, source history and architecture decisions. Do not merge Task6 until manual acceptance.

Safely allow XR/WebXR START, RESET and ABORT through existing StudyService/PlatformRuntime. Never directly manipulate vehicle state, ScenarioManager internals, physics or USD. Existing lifecycle remains authoritative. Fail closed on invalid lifecycle; duplicate/replayed START must not execute twice. Structured results contain requested command, accepted/rejected, resulting simulator state and safe rejection reason. Record command audit through existing logging architecture: XR session ID, command, request/sequence ID, server receive time, accepted/rejected and resulting lifecycle state. Do not require or expose unnecessary participant identity.

Focused valid/invalid START, duplicate/replayed START, RESET, ABORT, repeated commands, structured rejection, audit logging and reconnect/session safety tests. Normal implementation -> initialQA (zero repairs) -> up to3 automatic repair cycles -> PASS or HUMAN_REVIEW_REQUIRED. PASS: exact changed files/tests, commit/push Task6 feature branch and stop for manual acceptance. No Task6 merge.

## 2. Purpose / user value

Provide explicit authoritative remote lifecycle outcomes and traceable XR command provenance without introducing another simulator/lifecycle or bypassing scientific safeguards.

## 3. Classification and scope

**task_class:** `CLASS_C`
**classification_rationale:** Lifecycle mutations, replay protection, receipt schema evolution and durable audit touch interacting security/runtime/recording boundaries; full applicable design and independent native QA required.
**allow_list_pattern_id:** `N/A`
**allow_list_pattern_version:** `N/A`
**affected_domains:** Narrow XR command admission/receipt/protocol/client and existing service/logging audit seam, exact scope pending Research approval.
**protected_domains:** Task5/4/3/1 accepted evidence and source history; unaccepted Task2; governance; USD/physics/vehicle/traffic/perception/HMI/Conditions/scenario/provider semantics; deterministic lifecycle/reset/shutdown; participant data/privacy; existing v1/v2 contracts and desktop operation.
**expected_file_scope:** Exact21 implementation paths in orchestrator/frozen_authority_handoff.json; Task6 manifest/evidence and Root append-only Git byte-preservation metadata separately allowed. No other source/test/accepted artifact changes.
**known_pattern_reused:** `None`

### In scope

- Existing WSS control channel, explicit compatible versioned lifecycle receipts and allowed typed commands.
- Existing service/logger narrow audit integration, no independent XR research logger.
- Focused Python/JS tests, full applicable native safety/regression/security/reconnect/shutdown evidence.

### Out of scope

- New transport, media/headset/gaze transport, generic Kit dispatch, vendor/private APIs.
- Second lifecycle/service owner; direct world/ScenarioManager mutation; research-definition changes.
- Governance changes, accepted evidence reinterpretation, participant identity invented for audit, Task2 acceptance or Task6 merge.

## 4. Protected baseline behavior

Accepted Task5 minimal status/catalog/selection and exact v1/v2 schemas/defaults remain. Existing WSS TLS/authentication/allowlist/bounds/replay/queues/rates/ownership and same editor-owned service remain. Preserve all accepted evidence bytes and history, never overwrite participant data, never alter science/USD/physics or existing deterministic lifecycle. Existing remote command implementation is reused and hardened/augmented only where needed; do not pretend Task5 lacked its existing methods.

## 5. Researcher-controlled decisions

None identified beyond this task's explicitly authorized lifecycle/receipt/audit scope. Any actual scientific/governance/architecture-invariant conflict must be reported, not silently resolved.

## 6. Acceptance criteria

Use objective, observable criteria whenever possible.

- [ ] AC-1 START/RESET/ABORT route only validated authenticated allowlisted intent through existing StudyService/PlatformRuntime, preserving lifecycle/permission/preparation/freshness checks.
- [ ] AC-2 Invalid/stale/duplicate/replayed commands mutate zero times; an admitted START executes at most once; reset/abort/reconnect never replay a mutation.
- [ ] AC-3 Explicit versioned bounded structured result/rejection identifies requested command, accepted/rejected, authoritative resulting state and safe reason; accepted v1/v2 contracts stay exact.
- [ ] AC-4 Existing logging architecture durably records bounded typed XR session/command/request/sequence/server receive clock-domain/outcome/resulting-state provenance, including relevant rejection paths; no unnecessary participant identity or raw/secret/error leakage.
- [ ] AC-5 Audit failure/queue/TTL/shutdown/resource handling is explicit and fail closed, never falsely claims durable success or duplicates a lifecycle.
- [ ] AC-6 Focused requested tests, legacy/new JS, four required repository commands and independently anchored frozen Pre-QA pass.
- [ ] AC-7 Independent full applicable native/client QA proves actual START, deterministic RESET, ABORT, structured outcomes/audit correlation, replay/reconnect and cleanup with scientific/desktop regression intact.
- [ ] AC-8 Accepted Task5/earlier evidence/history/decisions and unaccepted Task2 preserved; PASS candidate committed/pushed only; Task6 merge/manual acceptance pending.

### Frozen Pre-QA obligations

**pre_qa_schema:** `llm_pda_pre_qa_v1`
**pre_qa_obligations_frozen:** YES
**pre_qa_freeze_authority:** Orchestrator approved TASK-0031 design-r1; explicit researcher XR Task6 request TASK31-OWNER-XR6-20261007
**pre_qa_task_revision:** `TASK-0031-XR6-R1`
**pre_qa_source_commit:** `de8f3f4d84645aa5ed1cfa5752a4c542fef28793`
**pre_qa_researcher_approval_reference:** `TASK31-OWNER-XR6-20261007`
**pre_qa_obligation_digest:** `dc3ceb7f07735ada8689452ed8aaf4f908374e6164b10f533f1e88545b0e5b11`

Approved external read-only anchor: C:\Users\Dhru\.codex\visualizations\2026\10\07\01a11432-1596-7fc2-a2e5-e6fe562ebbaa\task31-xr6-preqa-anchor.json. Root independently holds/supplies expected canonical SHA256 2608d3d2daabd92a26563b3fa4a666d3a92702903b89cf1df76725f4b647304f; never default authority from candidate-controlled files.

```json
{
  "schema": "llm_pda_pre_qa_v1",
  "task_id": "TASK-0031",
  "obligations": [
    {
      "requirement_id": "XR6-001",
      "verification_type": "file_exists",
      "target": "app_exts/llmpda.xr.gateway/llmpda_xr_gateway/host.py",
      "required": true
    },
    {
      "requirement_id": "XR6-002",
      "verification_type": "file_exists",
      "target": "app_exts/llmpda.xr.gateway/llmpda_xr_gateway/protocol.py",
      "required": true
    },
    {
      "requirement_id": "XR6-003",
      "verification_type": "file_exists",
      "target": "app_exts/llmpda.xr.gateway/llmpda_xr_gateway/session.py",
      "required": true
    },
    {
      "requirement_id": "XR6-004",
      "verification_type": "file_exists",
      "target": "app_exts/llmpda.xr.gateway/llmpda_xr_gateway/dispatcher.py",
      "required": true
    },
    {
      "requirement_id": "XR6-005",
      "verification_type": "file_exists",
      "target": "app_exts/llmpda.xr.gateway/llmpda_xr_gateway/wss.py",
      "required": true
    },
    {
      "requirement_id": "XR6-006",
      "verification_type": "file_exists",
      "target": "app_exts/llmpda.xr.gateway/llmpda_xr_gateway/extension.py",
      "required": true
    },
    {
      "requirement_id": "XR6-007",
      "verification_type": "file_exists",
      "target": "app_exts/llmpda.xr.gateway/llmpda_xr_gateway/lifecycle.py",
      "required": true
    },
    {
      "requirement_id": "XR6-008",
      "verification_type": "file_exists",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/study_service.py",
      "required": true
    },
    {
      "requirement_id": "XR6-009",
      "verification_type": "file_exists",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/experiment_logger.py",
      "required": true
    },
    {
      "requirement_id": "XR6-010",
      "verification_type": "file_exists",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/xr_command_audit.py",
      "required": true
    },
    {
      "requirement_id": "XR6-011",
      "verification_type": "file_exists",
      "target": "clients/xr_gateway/protocol.js",
      "required": true
    },
    {
      "requirement_id": "XR6-012",
      "verification_type": "file_exists",
      "target": "clients/xr_gateway/wss_transport.js",
      "required": true
    },
    {
      "requirement_id": "XR6-013",
      "verification_type": "file_exists",
      "target": "clients/xr_gateway/lifecycle_client.js",
      "required": true
    },
    {
      "requirement_id": "XR6-014",
      "verification_type": "file_exists",
      "target": "clients/xr_gateway/tests/lifecycle.test.mjs",
      "required": true
    },
    {
      "requirement_id": "XR6-015",
      "verification_type": "file_exists",
      "target": "tools/create_xr_gateway_credentials.ps1",
      "required": true
    },
    {
      "requirement_id": "XR6-016",
      "verification_type": "file_exists",
      "target": "tools/launch_xr_lifecycle.py",
      "required": true
    },
    {
      "requirement_id": "XR6-017",
      "verification_type": "file_exists",
      "target": "docs/XR_LIFECYCLE_CONTROLS.md",
      "required": true
    },
    {
      "requirement_id": "XR6-018",
      "verification_type": "file_exists",
      "target": "tests/test_xr_lifecycle_receipts.py",
      "required": true
    },
    {
      "requirement_id": "XR6-019",
      "verification_type": "file_exists",
      "target": "tests/test_xr_command_audit.py",
      "required": true
    },
    {
      "requirement_id": "XR6-020",
      "verification_type": "file_exists",
      "target": "tests/test_xr_lifecycle_dispatcher.py",
      "required": true
    },
    {
      "requirement_id": "XR6-021",
      "verification_type": "file_exists",
      "target": "tests/test_xr_lifecycle_session_cleanup.py",
      "required": true
    },
    {
      "requirement_id": "XR6-022",
      "verification_type": "test_exists",
      "target": "tests/test_xr_lifecycle_receipts.py#test_v1_v2_exact_contracts_and_v3_pin",
      "required": true
    },
    {
      "requirement_id": "XR6-023",
      "verification_type": "test_exists",
      "target": "tests/test_xr_lifecycle_receipts.py#test_command_receipt_matches_actual_service_and_terminal_observation",
      "required": true
    },
    {
      "requirement_id": "XR6-024",
      "verification_type": "test_exists",
      "target": "tests/test_xr_lifecycle_receipts.py#test_all_v3_responses_remain_safe_and_correlated",
      "required": true
    },
    {
      "requirement_id": "XR6-025",
      "verification_type": "test_exists",
      "target": "tests/test_xr_lifecycle_receipts.py#test_receipt_types_codes_clock_and_size_bounds",
      "required": true
    },
    {
      "requirement_id": "XR6-026",
      "verification_type": "test_passes",
      "target": "discover:tests/test_xr_lifecycle_receipts.py",
      "required": true
    },
    {
      "requirement_id": "XR6-027",
      "verification_type": "test_exists",
      "target": "tests/test_xr_command_audit.py#test_exclusive_bounded_journal_has_no_participant_or_secret_fields",
      "required": true
    },
    {
      "requirement_id": "XR6-028",
      "verification_type": "test_exists",
      "target": "tests/test_xr_command_audit.py#test_intent_flush_fsync_precedes_mutation_permission",
      "required": true
    },
    {
      "requirement_id": "XR6-029",
      "verification_type": "test_exists",
      "target": "tests/test_xr_command_audit.py#test_post_mutation_failure_preserves_truth_without_retry",
      "required": true
    },
    {
      "requirement_id": "XR6-030",
      "verification_type": "test_exists",
      "target": "tests/test_xr_command_audit.py#test_receive_clocks_precede_queue_delay_and_ignore_browser_clock",
      "required": true
    },
    {
      "requirement_id": "XR6-031",
      "verification_type": "test_exists",
      "target": "tests/test_xr_command_audit.py#test_before_trial_after_reset_abort_and_no_stage_audit",
      "required": true
    },
    {
      "requirement_id": "XR6-032",
      "verification_type": "test_exists",
      "target": "tests/test_xr_command_audit.py#test_writer_ticket_file_limits_and_close_failure_retains_ownership",
      "required": true
    },
    {
      "requirement_id": "XR6-033",
      "verification_type": "test_passes",
      "target": "discover:tests/test_xr_command_audit.py",
      "required": true
    },
    {
      "requirement_id": "XR6-034",
      "verification_type": "test_exists",
      "target": "tests/test_xr_lifecycle_dispatcher.py#test_authenticated_replay_permission_rate_and_session_denials_are_audited",
      "required": true
    },
    {
      "requirement_id": "XR6-035",
      "verification_type": "test_exists",
      "target": "tests/test_xr_lifecycle_dispatcher.py#test_ttl_revision_and_disconnect_during_intent_never_execute",
      "required": true
    },
    {
      "requirement_id": "XR6-036",
      "verification_type": "test_exists",
      "target": "tests/test_xr_lifecycle_dispatcher.py#test_overload_reserves_denial_closes_and_preserves_admitted_records",
      "required": true
    },
    {
      "requirement_id": "XR6-037",
      "verification_type": "test_exists",
      "target": "tests/test_xr_lifecycle_dispatcher.py#test_pending_reset_abort_and_stage_invalidation_convert_to_cancelled",
      "required": true
    },
    {
      "requirement_id": "XR6-038",
      "verification_type": "test_exists",
      "target": "tests/test_xr_lifecycle_dispatcher.py#test_exactly_one_service_mutation_after_durable_intent",
      "required": true
    },
    {
      "requirement_id": "XR6-039",
      "verification_type": "test_exists",
      "target": "tests/test_xr_lifecycle_dispatcher.py#test_untrusted_malformed_bytes_are_counters_not_audit_payloads",
      "required": true
    },
    {
      "requirement_id": "XR6-040",
      "verification_type": "test_passes",
      "target": "discover:tests/test_xr_lifecycle_dispatcher.py",
      "required": true
    },
    {
      "requirement_id": "XR6-041",
      "verification_type": "test_exists",
      "target": "tests/test_xr_lifecycle_session_cleanup.py#test_closing_receipt_and_outcome_drain_before_rotation",
      "required": true
    },
    {
      "requirement_id": "XR6-042",
      "verification_type": "test_exists",
      "target": "tests/test_xr_lifecycle_session_cleanup.py#test_reconnect_never_replays_unknown_or_completed_mutation",
      "required": true
    },
    {
      "requirement_id": "XR6-043",
      "verification_type": "test_exists",
      "target": "tests/test_xr_lifecycle_session_cleanup.py#test_fatal_audit_latch_and_shutdown_drain_are_bounded",
      "required": true
    },
    {
      "requirement_id": "XR6-044",
      "verification_type": "test_exists",
      "target": "tests/test_xr_lifecycle_session_cleanup.py#test_static_public_logging_factory_needs_no_second_service_or_desktop_writer",
      "required": true
    },
    {
      "requirement_id": "XR6-045",
      "verification_type": "test_passes",
      "target": "discover:tests/test_xr_lifecycle_session_cleanup.py",
      "required": true
    },
    {
      "requirement_id": "XR6-046",
      "verification_type": "path_unchanged",
      "target": "tests/test_xr_gateway_protocol.py",
      "required": true,
      "reference": "de8f3f4d84645aa5ed1cfa5752a4c542fef28793"
    },
    {
      "requirement_id": "XR6-047",
      "verification_type": "test_passes",
      "target": "discover:tests/test_xr_gateway_protocol.py",
      "required": true
    },
    {
      "requirement_id": "XR6-048",
      "verification_type": "path_unchanged",
      "target": "tests/test_xr_gateway_host.py",
      "required": true,
      "reference": "de8f3f4d84645aa5ed1cfa5752a4c542fef28793"
    },
    {
      "requirement_id": "XR6-049",
      "verification_type": "test_passes",
      "target": "discover:tests/test_xr_gateway_host.py",
      "required": true
    },
    {
      "requirement_id": "XR6-050",
      "verification_type": "path_unchanged",
      "target": "tests/test_xr_gateway_session.py",
      "required": true,
      "reference": "de8f3f4d84645aa5ed1cfa5752a4c542fef28793"
    },
    {
      "requirement_id": "XR6-051",
      "verification_type": "test_passes",
      "target": "discover:tests/test_xr_gateway_session.py",
      "required": true
    },
    {
      "requirement_id": "XR6-052",
      "verification_type": "path_unchanged",
      "target": "tests/test_xr_gateway_dispatcher.py",
      "required": true,
      "reference": "de8f3f4d84645aa5ed1cfa5752a4c542fef28793"
    },
    {
      "requirement_id": "XR6-053",
      "verification_type": "test_passes",
      "target": "discover:tests/test_xr_gateway_dispatcher.py",
      "required": true
    },
    {
      "requirement_id": "XR6-054",
      "verification_type": "path_unchanged",
      "target": "tests/test_xr_gateway_wss.py",
      "required": true,
      "reference": "de8f3f4d84645aa5ed1cfa5752a4c542fef28793"
    },
    {
      "requirement_id": "XR6-055",
      "verification_type": "test_passes",
      "target": "discover:tests/test_xr_gateway_wss.py",
      "required": true
    },
    {
      "requirement_id": "XR6-056",
      "verification_type": "path_unchanged",
      "target": "tests/test_xr_gateway_lifecycle.py",
      "required": true,
      "reference": "de8f3f4d84645aa5ed1cfa5752a4c542fef28793"
    },
    {
      "requirement_id": "XR6-057",
      "verification_type": "test_passes",
      "target": "discover:tests/test_xr_gateway_lifecycle.py",
      "required": true
    },
    {
      "requirement_id": "XR6-058",
      "verification_type": "path_unchanged",
      "target": "tests/test_xr_participant_projection.py",
      "required": true,
      "reference": "de8f3f4d84645aa5ed1cfa5752a4c542fef28793"
    },
    {
      "requirement_id": "XR6-059",
      "verification_type": "test_passes",
      "target": "discover:tests/test_xr_participant_projection.py",
      "required": true
    },
    {
      "requirement_id": "XR6-060",
      "verification_type": "path_unchanged",
      "target": "tests/test_xr_participant_selection.py",
      "required": true,
      "reference": "de8f3f4d84645aa5ed1cfa5752a4c542fef28793"
    },
    {
      "requirement_id": "XR6-061",
      "verification_type": "test_passes",
      "target": "discover:tests/test_xr_participant_selection.py",
      "required": true
    },
    {
      "requirement_id": "XR6-062",
      "verification_type": "path_unchanged",
      "target": "tests/test_xr_participant_protocol.py",
      "required": true,
      "reference": "de8f3f4d84645aa5ed1cfa5752a4c542fef28793"
    },
    {
      "requirement_id": "XR6-063",
      "verification_type": "test_passes",
      "target": "discover:tests/test_xr_participant_protocol.py",
      "required": true
    },
    {
      "requirement_id": "XR6-064",
      "verification_type": "path_unchanged",
      "target": "tests/test_xr_participant_transport.py",
      "required": true,
      "reference": "de8f3f4d84645aa5ed1cfa5752a4c542fef28793"
    },
    {
      "requirement_id": "XR6-065",
      "verification_type": "test_passes",
      "target": "discover:tests/test_xr_participant_transport.py",
      "required": true
    },
    {
      "requirement_id": "XR6-066",
      "verification_type": "path_unchanged",
      "target": "tests/test_xr_participant_lifecycle.py",
      "required": true,
      "reference": "de8f3f4d84645aa5ed1cfa5752a4c542fef28793"
    },
    {
      "requirement_id": "XR6-067",
      "verification_type": "test_passes",
      "target": "discover:tests/test_xr_participant_lifecycle.py",
      "required": true
    },
    {
      "requirement_id": "XR6-068",
      "verification_type": "path_unchanged",
      "target": "AGENTS.md",
      "required": true,
      "reference": "de8f3f4d84645aa5ed1cfa5752a4c542fef28793"
    },
    {
      "requirement_id": "XR6-069",
      "verification_type": "path_unchanged",
      "target": "PROJECT_RULES.md",
      "required": true,
      "reference": "de8f3f4d84645aa5ed1cfa5752a4c542fef28793"
    },
    {
      "requirement_id": "XR6-070",
      "verification_type": "path_unchanged",
      "target": "docs/XR_WEBXR_GOVERNANCE.md",
      "required": true,
      "reference": "de8f3f4d84645aa5ed1cfa5752a4c542fef28793"
    },
    {
      "requirement_id": "XR6-071",
      "verification_type": "path_unchanged",
      "target": "scenarios",
      "required": true,
      "reference": "de8f3f4d84645aa5ed1cfa5752a4c542fef28793"
    },
    {
      "requirement_id": "XR6-072",
      "verification_type": "path_unchanged",
      "target": "conditions",
      "required": true,
      "reference": "de8f3f4d84645aa5ed1cfa5752a4c542fef28793"
    },
    {
      "requirement_id": "XR6-073",
      "verification_type": "path_unchanged",
      "target": "scenes",
      "required": true,
      "reference": "de8f3f4d84645aa5ed1cfa5752a4c542fef28793"
    },
    {
      "requirement_id": "XR6-074",
      "verification_type": "path_unchanged",
      "target": "apps",
      "required": true,
      "reference": "de8f3f4d84645aa5ed1cfa5752a4c542fef28793"
    },
    {
      "requirement_id": "XR6-075",
      "verification_type": "path_unchanged",
      "target": "tools/qa",
      "required": true,
      "reference": "de8f3f4d84645aa5ed1cfa5752a4c542fef28793"
    },
    {
      "requirement_id": "XR6-076",
      "verification_type": "path_unchanged",
      "target": "tools/launch_xr_gateway.py",
      "required": true,
      "reference": "de8f3f4d84645aa5ed1cfa5752a4c542fef28793"
    },
    {
      "requirement_id": "XR6-077",
      "verification_type": "path_unchanged",
      "target": "tools/launch_xr_participant.py",
      "required": true,
      "reference": "de8f3f4d84645aa5ed1cfa5752a4c542fef28793"
    },
    {
      "requirement_id": "XR6-078",
      "verification_type": "path_unchanged",
      "target": "tools/launch_meta_xr_simulator.py",
      "required": true,
      "reference": "de8f3f4d84645aa5ed1cfa5752a4c542fef28793"
    },
    {
      "requirement_id": "XR6-079",
      "verification_type": "path_unchanged",
      "target": "clients/xr_gateway/participant_client.js",
      "required": true,
      "reference": "de8f3f4d84645aa5ed1cfa5752a4c542fef28793"
    },
    {
      "requirement_id": "XR6-080",
      "verification_type": "path_unchanged",
      "target": "clients/xr_gateway/tests/gateway.test.mjs",
      "required": true,
      "reference": "de8f3f4d84645aa5ed1cfa5752a4c542fef28793"
    },
    {
      "requirement_id": "XR6-081",
      "verification_type": "path_unchanged",
      "target": "clients/xr_gateway/tests/participant.test.mjs",
      "required": true,
      "reference": "de8f3f4d84645aa5ed1cfa5752a4c542fef28793"
    },
    {
      "requirement_id": "XR6-082",
      "verification_type": "path_unchanged",
      "target": "app_exts/llmpda.xr.gateway/llmpda_xr_gateway/participant.py",
      "required": true,
      "reference": "de8f3f4d84645aa5ed1cfa5752a4c542fef28793"
    },
    {
      "requirement_id": "XR6-083",
      "verification_type": "path_unchanged",
      "target": "docs/XR_PROTOCOL_GATEWAY.md",
      "required": true,
      "reference": "de8f3f4d84645aa5ed1cfa5752a4c542fef28793"
    },
    {
      "requirement_id": "XR6-084",
      "verification_type": "path_unchanged",
      "target": "docs/XR_PARTICIPANT_STATUS.md",
      "required": true,
      "reference": "de8f3f4d84645aa5ed1cfa5752a4c542fef28793"
    },
    {
      "requirement_id": "XR6-085",
      "verification_type": "path_unchanged",
      "target": "docs/qa/evidence/TASK-0028",
      "required": true,
      "reference": "de8f3f4d84645aa5ed1cfa5752a4c542fef28793"
    },
    {
      "requirement_id": "XR6-086",
      "verification_type": "path_unchanged",
      "target": "docs/qa/evidence/TASK-0029",
      "required": true,
      "reference": "de8f3f4d84645aa5ed1cfa5752a4c542fef28793"
    },
    {
      "requirement_id": "XR6-087",
      "verification_type": "path_unchanged",
      "target": "docs/qa/evidence/TASK-0030",
      "required": true,
      "reference": "de8f3f4d84645aa5ed1cfa5752a4c542fef28793"
    },
    {
      "requirement_id": "XR6-088",
      "verification_type": "path_unchanged",
      "target": "docs/tasks/completed",
      "required": true,
      "reference": "de8f3f4d84645aa5ed1cfa5752a4c542fef28793"
    },
    {
      "requirement_id": "XR6-089",
      "verification_type": "path_unchanged",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/platform_runtime.py",
      "required": true,
      "reference": "de8f3f4d84645aa5ed1cfa5752a4c542fef28793"
    },
    {
      "requirement_id": "XR6-090",
      "verification_type": "path_unchanged",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/scenario_manager.py",
      "required": true,
      "reference": "de8f3f4d84645aa5ed1cfa5752a4c542fef28793"
    },
    {
      "requirement_id": "XR6-091",
      "verification_type": "path_unchanged",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/world_port.py",
      "required": true,
      "reference": "de8f3f4d84645aa5ed1cfa5752a4c542fef28793"
    },
    {
      "requirement_id": "XR6-092",
      "verification_type": "path_unchanged",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/omniverse_world_adapter.py",
      "required": true,
      "reference": "de8f3f4d84645aa5ed1cfa5752a4c542fef28793"
    },
    {
      "requirement_id": "XR6-093",
      "verification_type": "path_unchanged",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/trial_state.py",
      "required": true,
      "reference": "de8f3f4d84645aa5ed1cfa5752a4c542fef28793"
    },
    {
      "requirement_id": "XR6-094",
      "verification_type": "path_unchanged",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/hmi.py",
      "required": true,
      "reference": "de8f3f4d84645aa5ed1cfa5752a4c542fef28793"
    },
    {
      "requirement_id": "XR6-095",
      "verification_type": "path_unchanged",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/perception.py",
      "required": true,
      "reference": "de8f3f4d84645aa5ed1cfa5752a4c542fef28793"
    },
    {
      "requirement_id": "XR6-096",
      "verification_type": "path_unchanged",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/traffic_provider.py",
      "required": true,
      "reference": "de8f3f4d84645aa5ed1cfa5752a4c542fef28793"
    },
    {
      "requirement_id": "XR6-097",
      "verification_type": "path_unchanged",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/ego_controller.py",
      "required": true,
      "reference": "de8f3f4d84645aa5ed1cfa5752a4c542fef28793"
    },
    {
      "requirement_id": "XR6-098",
      "verification_type": "path_unchanged",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/warning_decision.py",
      "required": true,
      "reference": "de8f3f4d84645aa5ed1cfa5752a4c542fef28793"
    },
    {
      "requirement_id": "XR6-099",
      "verification_type": "path_unchanged",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/condition_manager.py",
      "required": true,
      "reference": "de8f3f4d84645aa5ed1cfa5752a4c542fef28793"
    }
  ]
}
```

## 7. Research / Solution Design

**Research Agent status:** COMPLETE - RECOMMEND_DESIGN_REVIEW

### Current implementation relevant to task

Accepted Task5 already routes remote lifecycle to the single existing StudyService/PlatformRuntime; post-update ordering/admission/replay/session closure remain. Existing active-trial logger APIs cannot capture pretrial/post-reset/post-abort/stage-loss rejections; RuntimeEvent memory is not durable XR provenance. No production/runtime changes were performed in Research.

### Recommended solution

Pinned v3-only lifecycle receipt: command, truthful accepted bool, actual safe resulting_state, safe reason, separate audit durable/failed, host_revision and existing safe status. V1/v2 exact schemas/defaults/client behavior remain. Static public StudyService.open_xr_command_audit delegates ExperimentLogger.open_xr_command_audit to a typed bounded operational journal owned by GatewayOwner, requiring no new service/manager/participant identity. All scientific trial file schemas/semantics remain. Actual final TLS recv-completion mono_ns/UTC-unix_ns captured before decode/queue, explicit domains/no synchronization claim.

Durable intent before admitted mutation, recheck current lifecycle/session/TTL/revision/permissions then existing call exactly once, durable outcome before successful durable receipt. Post-mutation disk failure truthfully retains accepted=true/audit=failed/resulting_state; fatal resource latch, no retry/rollback/fake rejection. All fullyvalidated authenticated lifecycle attempts already audit-admitted survive invalidation/close as paired intent/outcome or explicit durable rejection/failure; failed storage is reported incomplete, never claimed durable. Untrusted/non-admitted hostile bytes are bounded counters, not unlimited per-byte provenance.32 admitted attempts+2reserved denial slots,8writer tickets,1024attempts/4MiB journal,1writer thread, synchronous owner-context10s WSS+audit drain.

Design docs/qa/evidence/TASK-0031/research/design-r1.md SHA256377e4e605a57ae67f8e674ee9d6ee5c251019ade69848499d08ef854afb2a0eb. Source/API/scope/test observations docs/qa/evidence/TASK-0031/research/observations.json SHA256a205001175494e0c389425e802bbb1ad4bacc887a9557a7fa5b80bef8d66540e. Root reviewed and approved these design choices; Root alone freezes external authority and delegates Implementation.

### Alternatives considered

No second lifecycle, direct manager/logger internals, scientific event-file rewrite, participant identity invented for audit, private external-provider diagnostic writer, v1/v2 schema extension, forced rollback or auto-retry. Synchronous owner fsync avoided using bounded existing-logging writer tickets; no unbounded shutdown or claim OS I/O is forcibly cancellable.

### Affected modules/files

Exact21 paths in observations.json:6gateway modules plus new lifecycle.py; additive study_service/experiment_logger factory seams plus new xr_command_audit.py; protocol/transport JS plus lifecycle client/test; credential helper permits3/default1; new v3 launcher/doc;4new Python suites. No PlatformRuntime/ScenarioManager/participant-v2/core lifecycle/science/vendor/dependency/governance/accepted-evidence edits. Task5 preserved limitations and transient START behavior remain.

### Technical sources / API assumptions

Existing local Host/Dispatcher/Sessions/WSS, StudyService, PlatformRuntime, ExperimentLogger and private diagnostic source observations;17 exact baseline hashes unchanged. New audit factory is proposed additive API, not claimed currently installed. Python3.12 official time/monotonic_ns/time_ns and os.fsync docs, Microsoft file-buffer flushing guidance linked in design. No new NVIDIA API assumption; accepted Kit110.3 architecture retained. Protected snapshot hash b5afc46609c42f0f5bfb7bc7ad1c868c068a872a439b61c43a4a922413145aec verified, not edited.

### Risks and assumptions

Simulator mutation and filesystem persistence are not one atomic transaction. Unmatched intent or incomplete outcome requires explicit operator review; cannot prove no mutation after outcome-write failure. Broken/stuck OS I/O retains failed ownership and blocks clean-shutdown approval. Audit resource state gates v3 action flags/admission without changing scientific ready/core lifecycle. Actual result captured at outcome may precede later simulator changes. Authenticated overflow boundary transparent; no guarantee every hostile or unauthenticated byte is logged. Session identifiers are server transport IDs, not participant identities.

### Required automated tests

Twenty exact case names/four suites in design/observations: test_xr_lifecycle_receipts.py, test_xr_command_audit.py, test_xr_lifecycle_dispatcher.py, test_xr_lifecycle_session_cleanup.py, plus lifecycle.test.mjs. Cover v1/v2 preservation/v3 pin, actual receipt, safe bounded schemas, exclusive fsync journal, truthful pre/post failures, recv clocks, no-stage/pre/post trial audit, replay/permission/rate/TTL/overload/cancel/drain/reconnect, one mutation only and desktop-no-writer. Existing suites and four release-blocking commands remain mandatory. Root new independently anchored deterministic Pre-QA controls initial QA delegation.

### Required Omniverse/runtime tests

Fresh verifiedTLS production v3 JS into the sole native service; valid/invalid/preparation/state/permission START, replay zero second mutation, actual deterministic RESET/ABORT, exact receipts+journal correlation, pretrial/no-stage/post-stage/reset/abort/reconnect rejected commands, bounded intentional audit I/O failure before/after mutation, pending cancellation and all security/lifecycle resources. Full applicable TOR/HMI/natural-completion/desktop/scientific logging regression and3cleanup cycles. Root expressly admits current-task inputs/helper/trust; no previous waiver/PASS inherited. Node evidence is control roundtrip, not browser/headset/media qualification. No native execution in this Research stage.

### Edge cases

COMPLETE while runtimeRUNNING; authoritative state projection without transition; rejected RESET/ABORT result must not auto-close as legacy success; reply lost after real execution; fsync failure after mutation; old-session frames; invalidation during durable intent; closed service with retained audit sink; queue/journal limits; stuck writer cannot be replaced; actual receive sample shared by frames in same TLS chunk; browser timestamp ignored.

### Research handoff

RECOMMEND_DESIGN_REVIEW. Root approved the v3/static logging seam/bounds/truthful durability split/exact scope/10s drain. No unresolved new API blocker; no production edit, native launch, QA verdict, prior evidence rewrite or branch change by Research. Frozen authority/Implementation dispatch remain Root-owned.

### Pre-initial-QA config compatibility clarification

Narrow DESIGN_BLOCKER: candidate general profile(3) accidentally widened shared load_config default, violating unchanged accepted Task5 test test_participant_helper_chooses_v2_and_legacy_defaults_stay_v1. No initial QA delegation or repair count consumed.

RECOMMEND_DESIGN_REVIEW addendum docs/qa/evidence/TASK-0031/research/design-r1-config-clarification.md SHA256d6c532d733720efe874fc9d88f413bef40dde93f9e4bd7fc609a93f13da495b4. Restore load_config default1/2 and add strict keyword expected_version=3 opt-in only; absent/1/2/bool mismatch rejected on explicit3. Startup uses exact local non-secret LLMPDA_XR_CONTROL_VERSION=3 marker; absent keeps legacy loader, unsupported marker rejects. Only new lifecycle launcher temporarily supplies marker while delegating, restores exact parent environment in finally; existing child-environment copy propagates it. No remote/auth bypass or implicit version downgrade.

Within approved extension/new lifecycle launcher/newTask31tests scope, strengthen existing frozen cases for default rejection/strict3/startup pin/environment restoration. Protected accepted test, originalR1 SHA256377e4e605a57ae67f8e674ee9d6ee5c251019ade69848499d08ef854afb2a0eb,21paths/20cases/99obligations/external authority remain unchanged. Root approves Implementation clarification; Research performs no production/native action or selfdispatch.

### Research continuation - cycle 1 Meta selection scope review (owner withdrawal)

**Status:** COMPLETE - historical scope finding; no current interface blocker after explicit owner withdrawal.

Read-only review of current QA0 source/UI evidence found no actual Meta-origin scenario selector within approved API-only R1: LifecycleClient is programmatic, the protected native Meta adapter is view-only with empty GUI layers, and unaccepted Task2 is streaming-only. Repeating QA with unchanged production cannot supply missing UI/input composition. This was a scope gap under the temporary added requirement, not a global Meta/OpenXR impossibility claim.

During review the owner explicitly withdrew the interface requirement: "my bad- interface design is not part of this task. carry on with this task without the interface requiremnt fro now". Root directs continuation of original R1/21 paths/99 frozen obligations and remaining full independent QA. Original QA0 FAIL/addendum/evidence remain unchanged; Research supplies no PASS, waiver, source change, new UI or native run. Root owns routing and cycle accounting.

Report: `docs/qa/evidence/TASK-0031/research/meta-selection-scope-review.md` (SHA-256 `f19c0e5e872ed2adb0241171bd245f4835c5fd2a99eadcc28f380b7e4676d093`). Report preserves exact current evidence references and identifies minimum new UI/input/client scope only if the owner reintroduces that requirement. Original design/config clarification/anchor and prior findings remain intact.

### Research continuation - final cycle 3 retained audit ownership review

**Status:** COMPLETE - RECOMMEND_DESIGN_REVIEW; Root approval required before Implementation.

QA2 compound operands remain unrecorded. Installed Kit110.3 source establishes that ordinary extension disable can evict folder-owned Python modules, while gateway _active initializes None on import. The old QA module reference is not proof of current ownership; the new startup reaching post-update stream independently demonstrates guard bypass. Retain original UNKNOWN/failure evidence, with ownership design defect plus observation-lifetime assumption as Research recommendation.

Propose within existing21 paths: typed public ownership seam in the already-new core xr_command_audit.py, paired with public carb.settings ISettings transient claim at fixed /exts/llmpda.xr.gateway/internal/auditOwnership. Claim/readback before v3 resources, owner-context only, same claimant clean-drain release, irreversible failed quarantine, present/malformed/orphaned marker busy. No client-chosen key/value, persistent setting, subscription, vendor/private API, source module retention hack, second lifecycle or writer. Registry-only protection is insufficient across core eviction; plugin-owned marker closes that admission gap, subject to independent native verification. Keep v1/v2 contracts/default loader/audit-free normal paths exact.

QA3 must capture module/core/claim/marker/guard identities, each sequence/resource operand and clean/fatal dispositions separately, verify ordinary gateway and approved core-dependency re-enable refusal, and exercise genuine constructor collision/header failure in a fresh phase rather than clearing an earlier failed guard. Remaining fault-post/bounds/cancellation/security/three-cycle/final confidence and99 frozen obligations stay blocking. Prior machine checkpoints/map/runtime facts remain immutable; repaired fingerprints require existing harness impact/reuse evaluation.

Report: `docs/qa/evidence/TASK-0031/research/repair_3-ownership-review.md`, SHA-256 `93a218ab33494fdfa8d488eb392a74f08df3eacdbf3d7790f0c3486d547986da`. Exact installed public binding and extension-lifetime source paths/digests plus official NVIDIA/Python references are recorded there. Research made no production/test edits or native run; cycle3 remains the single final Root-controlled chain.

## 8. Orchestrator design decision

**Decision:** APPROVED
**Approved design revision:** TASK-0031-XR6-R1 / research/design-r1.md
**Acceptance criteria frozen:** YES

Approve explicit v3 lifecycle receipts and mandatory audit; v1/v2 exact schemas/defaults preserved. Existing StudyService/PlatformRuntime remain sole lifecycle authority. Add only static public StudyService/ExperimentLogger journal factories and typed operational audit module, without a second service/trial logger or scientific-file/schema changes. One bounded writer: durable intent before mutation, fresh owner admission recheck, durable outcome before receipt. Actual TLS final-frame receive clocks sampled before decode/queue, units/domains explicit. Truthful post-mutation audit failure reports actual accepted result and latches remote admission closed; no retry/rollback/automatic reenable.

Authenticated fully validated lifecycle audit admission is bounded34 attempts (32+2 reserved denials), tickets8, journal1024 attempts/4MiB, records1024 bytes. Retain admitted provenance through rejection/close/invalidation; unadmitted hostile/overflow bytes are bounded redacted counters with zero mutations and no false completeness guarantee. Queue/TTL/revision/replay/permission/public lifecycle checks remain fail closed. Synchronous owned shutdown drains cancellations/frozen outcomes on owner context within10s; incomplete drain/surviving writer is failure, not zero-resource success.

Root expressly admits unchanged diagnostic early_tor_fixture.json SHA2564995f0847781c07cb4df471c636c973df63aba05ba09ada45dc8aa5ae3fd93a2, saved fixed_visual_only SHA2566bc38a3f67e337cd6a0f1cf726d154170497a4d1b01e42f969e8227833a7cb94 and no_warning_control SHA25669077a68268736516ee488bef570c0d6d09c2993aa528c605d33215be1272089 for fresh Task6 native scientific/desktop regression, unique synthetic context, no changed definitions/forced TOR/end or prior waiver/PASS inheritance. QA-only invalid local bundle may test existing load rejection without executing a study. Fresh Node production LifecycleClient modules with exact HTTPS Origin/compression disabled/public ephemeral CA and verified TLS are admitted as native control-channel round-trip, not browser/headset/media evidence. Explicit bounded QA audit I/O injection may test pre/post-mutation durability failure only through the new audit test-constructor seam; never corrupt scientific logger/files or exhaust real disk. New current-task helpers/authority/input receipts required. Public same-context viewport next_frame_async render barrier and natural clean exit remain mandatory; no vendor/profile/assertion bypass.

Full fresh four-tier CLASS_C QA: frozen Pre-QA, required four repository commands, all old/new JS, native smoke, actual START/reset/abort/completion/TOR/HMI/desktop/logging, lifecycle receipt/journal correlation and fail-closed cases, full relevant WSS security/sentinel and three reconnect/re-enable/shutdown cycles including writer/file ownership. No Task6 merge before manual acceptance; initialQA0 and maximum3 repairs.

### R1 compatibility clarification approved before initial QA

Approve research/design-r1-config-clarification.md SHA256d6c532d733720efe874fc9d88f413bef40dde93f9e4bd7fc609a93f13da495b4. The accepted default load_config(path) remains v1/v2-only; a strict keyword-only expected_version=3 admits exactly3. Absent LLMPDA_XR_CONTROL_VERSION uses the old single-positional startup call, preserving accepted injectable startup signatures. Exact local marker3 opts into the explicit keyword pin; any other marker rejects. Only the new Task6 launcher scopes marker3 around delegation and restores parent environment in finally. Private config/TLS/grant/subprotocol/session validation remains mandatory, no downgrade. Task6 docs and existing new frozen tests cover opt-in/default/marker restoration. Original R1 design, exact21 paths, all99 obligations, protected tests and external anchor remain unchanged. This clarifies an existing compatibility obligation rather than revising or weakening it; no initial QA or repair cycle consumed (0/3).

### Final cycle3 ownership repair approved within R1

Root approves research/repair_3-ownership-review.md SHA25693a218ab33494fdfa8d488eb392a74f08df3eacdbf3d7790f0c3486d547986da as a narrow repair of R1 failed-ownership retention, not replacement of the original protocol/simulator design. Kit's gateway module eviction makes module-local _active insufficient; a saved QA module also gives incomplete current-module diagnostics. Use one typed bounded operational slot in the already-new xr_command_audit.py, paired with the public app-owned transient ISettings marker at exactly /exts/llmpda.xr.gateway/internal/auditOwnership. Marker is bounded128 UTF8 bytes with fixed v1 claim/disposition format, no arbitrary client/config-selected path/value, no default/TOML reset, no /persistent or profile write, no settings subscription/private interface/vendor mutation.

Claim and exact readback on owner context precede audit/network/subscription creation; no native compare-and-swap/thread-safety inference or v3 in-memory production fallback. Occupied/malformed/unknown/orphaned marker blocks replacement, including attempted profile change. Only the identical local unquarantined claimant after proven clean drain may remove the exact leaf and confirm absence. Failed/incomplete cleanup or prior quarantine retains admission closed; active marker remains fail-closed if quarantine write fails. Losing/reimporting the core table must never adopt or erase a retained external marker. Resource disposition is operational ownership only, not a second simulator lifecycle, logger/service or transport. Full app/settings-system restart is explicit recovery after operator review; no cross-process storage guarantee is claimed.

Keep v1/v2 schemas/defaults/audit-free normal composition and all accepted tests exact. Changes limited to existing21 paths: extension.py, xr_command_audit.py, existing new tests/docs; lifecycle.py only if necessary for typed bounded drain disposition. Expand partial-construction cleanup without borrowing service shutdown or changing10s bound. Original99 obligations/read-only anchor/digest/source tuple and original R1/config-clarification remain immutable. This implements existing failed-ownership safety obligations; no new acceptance waiver. Implementation must report a design blocker rather than weaken legacy compatibility or invent API fallbacks.

QA3 must record current versus saved module/core identities and each ownership/writer/listener/subscription/service operand separately. Admit a bounded public core-dependency disable/re-enable after fatal shutdown to verify the marker survives registry/module loss and prevents replacement. Use a separate fresh native process for genuine port/header-fsync startup failure because the first failed owner already quarantines its process; never clear the marker to force another phase. Preserve all original remaining security/fault/bounds/cancellation/confidence requirements and checkpoints. Native app-lifetime marker survival/non-persistence is to be tested, not a Research PASS. Counter remains final3/3.

### Repair3 legacy SDK-free compatibility clarification

Root approves Implementation's explicit distinction for the existing injectable legacy composition: genuinely SDK-free cold v1/v2 with no retained local claim stays audit-free and compatible; v3 always fails before resources without the mandatory native settings anchor. An importable native binding whose acquisition/read/write/delete fails is unknown and fail-closed for every profile. Present malformed/orphaned marker or retained local claim blocks all profiles, including an unavailable current store. This is not permission to unload/reset the settings plugin, infer native marker absence, weaken v3, or silently replace quarantine. Preserve accepted mocked v1/v2 tests unchanged and prove no extra legacy writer/factory calls. Same21 scope/99 obligations/final cycle3; no new authority.

### QA4 exact runtime-difference compatibility finding

Root independently reads and verifies the three pinned viewport.ready1.0.9 source hashes from research/repair_3-profile-provenance.md. The only reported raw-profile delta is the previous-run shader-count UI progress estimate, written by delegate cleanup. Actual readiness checks NEW_FRAME/frame availability independently. Approve a QA4-only functional acceptance compatibility assessment under the exact guards in `orchestrator/owner_qa4_20261007/runtime_compatibility_decision.json`: complete setting inventories otherwise equal, all pinned/source/scientific/helper/evidence inputs exact, no profile/source/map/policy edits, raw unequal hashes retained, current numeric counter valid and fresh actual native scene/render/ownership readiness proved before resumed compatibility. This is not a claim of equal raw bytes, startup UI/performance/physical-time equivalence, exhaustive unknown binary consumers or a future general exemption. QA independently verifies guards; any extra/unknown drift blocks affected reuse. The initial raw-profile INVALIDATE decision remains immutable evidence.

Prior tier1 lacks its own before-execution Python/Node byte snapshots. Freshly run the four repository commands and17 JS with complete before/after runtime provenance; do not invent historical bytes. Existing full native functional results may be PASS_REUSED only with explicit exact source provenance and this scoped compatibility evidence; failed/incomplete native compatibility assertions must execute. No current production change, requirement waiver or fourth automatic retry is inferred.

## 9. Implementation record

**Implementation Agent status:** PENDING

### Files changed

- ...

### Implementation summary

...

### Tests added/updated

- ...

### Commands executed

- ...

Record concise commands/results here; keep raw logs and machine-generated reuse/checkpoint evidence in the
task's QA evidence location.

### Deviations / blockers

`None` or describe `DESIGN_BLOCKER`.

### Implementation handoff

`READY_FOR_QA: NO`

### Implementation run01 — retained validation and design blocker

**Implementation Agent status: DESIGN_BLOCKER / READY_FOR_PRE_QA: NO.** All 21 approved implementation paths are present; exact byte lengths and SHA-256 entries are in `docs/qa/evidence/TASK-0031/implementation/checkpoint-after-01.json`. Its file SHA-256 is `878425e77002691e0156cd9a128d034c0141b921f3e0f990ed74ab09e586ce4f`. Before/after checkpoints match all 21 source files; `comparison-01.json` reports no overlapping source edit or unexpected tracked scope (Root `.gitattributes` and preexisting `.gitignore` excluded). No protected tests/evidence, scientific/runtime internals or authority were changed.

Implemented pinned v3 structured receipts/client/launcher, typed operational journal with additive public static StudyService/ExperimentLogger factories, exclusive bounded writer/fsync acknowledgements, durable intent then fresh admission before existing service execution, frozen outcome then durability receipt, captured server receive provenance, retained bounded denial/cancellation work and owner-context shutdown drain. Truthful executed/audit-failed receipts remain deliverable before closure; fatal latch survives reconnect/stage changes. The new tests cover all 20 frozen case names; accepted tests remain byte-unchanged.

Run01 actual results, with commands/exits/timing in `implementation/results-01.json` and full raw logs alongside:

- New focused Python: **20 PASS**, exit0 (`focused-final-01.log`).
- Old/new JavaScript: **17 PASS**, exit0 (`javascript-final-01.log`).
- Project validator: exit0 (`validate_project-final-01.log`).
- USD paths validator: exit0 (`validate_usd_paths-final-01.log`).
- Full unittest discovery: **453 tests, one failure**, 42.862s, exit1 (`unittest_full-final-01.log`).
- Extension build: exit0 (`build_extension-final-01.log`).

The sole full-suite failure is protected `test_xr_participant_lifecycle.py::test_participant_helper_chooses_v2_and_legacy_defaults_stay_v1`, line69: `AssertionError: ProtocolError not raised`. It explicitly requires shared `load_config(path)` to reject protocol_version3, while the approved Task6 design requires shared v3 configuration support. The participant launcher itself still correctly rejects3. Frozen XR6-066/067 preserve this assertion/file and require it to pass. Detailed conflict: `implementation/blocker-01.md`. No test-specific workaround or authority edit was applied. Root routed a narrow loader-design clarification to Research and instructed source changes to remain held. This is before initial QA, with no QA repair cycle consumed.

No native QA was run or claimed. No commit/push/merge. Required full validation is not passing; independent Pre-QA/QA handoff remains blocked pending approved clarification.

### Implementation run02 — approved clarification complete

**Implementation Agent status: READY_FOR_PRE_QA.** This append supersedes the open blocker in run01 without changing its evidence. Implemented the Root-approved R1 configuration clarification within the existing 21-path scope: default `load_config(path)` remains v1/v2-only; explicit strict `expected_version=3` requires exact config3. Absent `LLMPDA_XR_CONTROL_VERSION` preserves the old one-positional startup loader call; exact marker3 pins v3, all other markers reject. The new lifecycle launcher scopes marker3 around delegation and restores prior environment value/absence in `finally`, including exception and dry-run. New frozen test methods now prove these branches and audit-factory v3-only startup; accepted tests are unchanged.

Exact implementation source files and SHA-256/byte lengths are in [implementation/report.md](../../qa/evidence/TASK-0031/implementation/report.md) and [checkpoint-after-02.json](../../qa/evidence/TASK-0031/implementation/checkpoint-after-02.json). All 21 before/after source hashes match; no source edits overlapped run02. Final checkpoint file SHA-256: `85ca31cb1cc63082a4c832fd114fcb358db4d82e9ec7c7d6775e6e13ec9b8465`. `comparison-02.json` reports zero unexpected tracked source changes, excluding Root `.gitattributes` and preexisting `.gitignore`. The narrow existing core edits are only the two public static audit factories; no second service/trial logger or lifecycle/scientific internals were added or changed.

Final commands/results, all exit0, with exact invocations/timing in `implementation/results-02.json` and full logs retained:

- Four new focused Python suites: **20 PASS**, 0.574s, `focused-final-02.log`.
- All old/new JS suites: **17 PASS**, `javascript-final-02.log`.
- `python tools/validate_project.py`: PASS, `validate_project-final-02.log`.
- `python tools/validate_usd_paths.py scenes/highway_v4_physics.usda`: PASS, `validate_usd_paths-final-02.log`.
- `python -m unittest discover -s tests -v`: **453 PASS**, 44.231s, `unittest_full-final-02.log`; all accepted legacy tests ran unchanged, including the run01 failing assertion.
- `python tools/build_extension.py`: PASS, `build_extension-final-02.log`.

`implementation/handoff.json` records machine results and checkpoint identity. All run01 logs/checkpoints/blocker evidence are preserved. No remaining design blocker; no frozen authority, accepted test/evidence or unrelated Task2 edit. Implementation did not run native Omniverse QA or the independent gate; no QA cycle/repair count consumed, no commit/push/merge.

`READY_FOR_PRE_QA: YES`; `READY_FOR_QA: NO` pending Root's independently anchored 99-obligation gate.

### Implementation repair3 - app-lifetime audit ownership

**Implementation Agent status: READY_FOR_PRE_QA.** Final automatic repair3/3 implements Root-approved repair_3-ownership-review.md and the narrow SDK-free legacy clarification. Four repair-delta files only: gateway extension.py, existing new core xr_command_audit.py, tests/test_xr_lifecycle_session_cleanup.py and docs/XR_LIFECYCLE_CONTROLS.md. Exact diff/source hashes and full explanation: docs/qa/evidence/TASK-0031/implementation/repair_3/report.md, repair.diff, checkpoint-repair-base.json and checkpoint-after-01.json. Final21-file checkpoint SHA256 `ef4b0cf0f4e58599a496965d95c63d88687e27a153971fd47f2c5ccc7801a9c9`; before/after validation bytes match, with zero unexpected tracked changes.

The bounded typed owner slot plus fixed transient public Carbonite settings claim closes fresh-module/core-table eviction admission. Claim/readback precedes all v3 journal/network/subscription resources; same-owner unquarantined proven clean drain and confirmed marker absence alone release it. Failed/incomplete/prior-quarantined cleanup remains retained, and malformed/mismatched/orphaned settings fail closed. Expanded partial constructor cleanup includes factory/dispatcher; no borrowed service shutdown, science/lifecycle semantics, accepted tests or protocol/default changes. Cold genuinely SDK-absent offline legacy composition remains audit-free; native binding/interface errors fail closed, and v3 has no in-memory fallback. Explicit isolated test stores do not clear production claims.

Fresh final run01 results, all exit0: focused20 PASS; old/new JS17 PASS; project validator PASS; USD paths validator PASS; full unittest453 PASS (44.865s); extension build PASS. results-01.json contains exact commands/timings and all logs are retained. Initial development import-name failure and corrected20-case rerun are preserved separately. No source edit overlapped final checks. All prior run01/run02/85ca31 checkpoint, QA0/1/2 artifacts, task-aware dependency map/runtime receipts and frozen99 authority remain unchanged. Changed ownership fingerprints require independent checkpoint impact evaluation; no PASS_REUSED claim.

No remaining blocker. No native QA/gate, Git commit/push/merge or researcher-ready claim. `READY_FOR_PRE_QA: YES`; Root's independently anchored gate and independent QA3 remain required. This is the same final cycle3/3.

## 10. QA record

**QA Agent status:** PENDING  
**QA cycle:** 0  
**Overall verdict:** PENDING

Append a new QA-cycle subsection for each rerun. Preserve prior cycles and their evidence.

### Automated/offline validation

- ...

### Omniverse/runtime environment

- application/build: ...
- scene: `scenes/highway_v4_physics.usda`
- runtime test status: `PENDING | EXECUTED | NOT_EXECUTED`

### Regression tests

- ...

### Feature tests

- ...

### Edge/adversarial tests

- ...

### Evidence/logs

- Full raw logs/evidence path on disk: ...
- Concise handoff excerpt/run ID: ...

### Failure details

If PASS: `None`.

### Failure classification recommendation

`NONE | DESIGN_ERROR | API_ASSUMPTION_ERROR | IMPLEMENTATION_ERROR | REGRESSION_ERROR | TEST_ERROR | ENVIRONMENT_ERROR | FLAKY_BEHAVIOR | UNKNOWN`

### Independent initial QA cycle0 — FAIL

QA stopped at Tier3 after the owner-required actual Meta scenario-selection gate failed. Native Meta connection succeeded (XR/display/viewport true, session65537, valid head); Root captured the actual cockpit/highway in the existing Meta frontend and QA independently reviewed the PNG. No LLM-PDA scenario/catalog selector exists in that interface: `meta_ui_has_scenario_selection=false`, `selection_executed=false`. Node/desktop/API selection was not substituted. Recommendation **DESIGN_ERROR**: missing required interaction flow in the API-only design, not a demonstrated lifecycle defect. Root owns routing; initial cycle0 uses zero repairs.

Fresh independent anchored Pre-QA99/99, four repository commands (453 Python) and17 JS PASS. Native smoke20 checks/natural0 PASS. Original native/Node feature portion55 checks/64 safe replies/16 exactly correlated durable lifecycle outcomes/natural0 PASS, including actual START, deterministic RESET after3updates, ABORT, natural completion, fresh approved visual/no-warning TOR/HMI and immutable finalized logs. Added actual Meta view delivery PASS; Meta scenario selection FAIL. Tier4 security/fault/overload/cancellation/three-cycle/sentinel/confidence remains required NOT_EXECUTED; no overall PASS.

Evidence: `docs/qa/evidence/TASK-0031/qa_cycle_0/report.md`, `verdict.json`, `final_cleanup.json`, `source_checkpoint_after.json`; exact failure `meta_cdddffd80b664bb9bdd06fe1f83f1a8f` / Kit33436 at2026-10-07T19:42:21Z. UI capture/receipt in `orchestrator/meta_ui`. Meta probe exited naturally1 for QA assertion only; public viewing teardown completed, no native error/assertion or forced termination. All owned processes/listener/credentials gone, user Meta frontend preserved,21 source/original USD unchanged,4,982 protected artifacts pass preservation. No production repair or further native testing after failure. Full raw logs retained; no physical Quest/browser/CloudXR-media claim.

### Independent restored-scope QA cycle1 — FAIL

Fresh full applicable QA (no PASS_REUSED): independent frozen99-obligation gate PASS; four commands/453 Python/17 JS PASS; Tier2 native20 PASS; Tier3 native55/64 wire replies/16 correlated lifecycle receipts PASS. Tier4 security portion61 native/35 security cases PASS, live sentinel2positive/0network,3ordinary native resource cycles, final-recv timestamp retained across2.406s queue delay.

First Tier4 failure: native public pre-mutation fsync fault run `fault_pre_9ecd5c6a90ac4808825e3054b683a015`, `fault_client.mjs:13:206`: expected exact select rejection `audit_failed`, got `unavailable`. Recommend TEST_ERROR because exact token is not required and R1 permits independent fatal transport closure. Precise internal close cause remains unproved. Real START failed intent gave accepted=false/READY/audit=failed, sequence1->1, no retry and latched reconnect flags. Post-select authoritative no-mutation check was not reached; do not infer it passed. No further runtime tests after failure.

Required remaining fault/post-mutation/latch stage-re-enable/bounded-admission/cancellation/final-confidence coverage is NOT_EXECUTED and blocks PASS. Owned cleanup verified, fault natural exit1 preserved, other3 runs natural0; public stage close/no-save and credentials/listener/process cleanup complete. Source21, historical180 and protected4982/prior refs unchanged. Full report, raw logs and precise missing cases: `docs/qa/evidence/TASK-0031/qa_cycle_1/report.md`, `verdict.json`, `failure_analysis.json`, `final_cleanup.json`. Original QA0 FAIL/evidence remain byte-exact. Root owns next routing/counter; QA made no production changes.

### Independent QA cycle2 — FAIL

Independent frozen gate99/99 PASS; fresh four commands/453 Python/17 JS PASS; smoke20 and feature55 PASS with natural0. Corrected prior fault-client test passed four actually-transmitted select/START requests after fresh enrollment/status, each real close1006 plus unchanged authoritative sequence/state/selection, including replacement editor service. Pre-mutation fsync fault gave truthful accepted=false/READY/audit=failed and zero mutation. Failed audit shutdown truthfully reported busy with retained failure.

First required Tier4 failure: `native_reenable_cannot_replace_failed_ownership`, native_fault.py:95 in fault_pre_bf129f8043c44b4db8d4a71dbcbbacaa, Kit20916. Genuine public failed-startup constructor retained guard, but actual re-enable log reaches extension.py:140 after the _active guard. Compound operands/module identity/writer count not individually recorded; recommend UNKNOWN and targeted Research. No more native runs after failure. Natural exit1, public stage cleanup completed; owned processes/children/listener/credentials absent. Source21/prior439/protected4982/refs unchanged.

Owner-requested machine checkpoint sealed through existing harness: qa_cycle_2/phase_checkpoint_final.json has eight stable phase IDs, exact origin/candidate/input/helper/evidence/dependency facts, three PASS_CURRENT, historical security INVALIDATED for current reuse, fault_pre FAIL and three NOT_EXECUTED. Preserve profile before/after hash drift without assuming safe exclusions. Required post-mutation fault, guard, bounds/cancellation, fresh applicable security and final confidence remain blocking. Report/verdict/failure/cleanup/checkpoint evidence under docs/qa/evidence/TASK-0031/qa_cycle_2. Root owns routing/counter; no production changes/commit/push/merge.

### Independent QA cycle3 — FAIL

Fresh independent anchored Pre-QA99/99, four repository commands/453 Python and17 JS PASS. Native smoke20, v3 feature55, repaired pre-fault47, separate startup-fault21, post-fault47, security61, bounds/cancellation82 and final confidence15 all PASS with natural exit0 (348 assertions). Same editor service, actual lifecycle outcomes, deterministic RESET, TOR/HMI/logging, two sentinel positive controls/zero network dispatch, three resource cycles, real fault ownership/quarantine/orphan guards and native34-retained/two-reserved admission passed. Offline real-journal bounds16 PASS;16 durable receipts correlate exactly and server receive clock precedes2.406s owner delay.

Final coverage review added original-scope native legacy compatibility after the completed sequence. First failing assertion: v1_production_client_tls_status in compatibility_27af4db35c8642ee94aec620595c9be2, Kit32688. QA client incorrectly expected outcome='status'; actual preserved v1 status is direct {host_revision:1,state:'EMPTY',epoch:0,selected_id:null,ready:false}. Default v3 rejection/explicit loader acceptance, native v1 enrollment and audit-free startup passed. Recommend TEST_ERROR; no production defect demonstrated. Corrected v1 schema check, planned v1 disable assertion, native v2 compatibility and live v3 restoration remain NOT_EXECUTED. Stop-on-failure observed thereafter; no further runtime or helper repair. Final3/3 requires Root HUMAN_REVIEW_REQUIRED, no automatic fourth cycle.

Natural failed-probe exit1 and public stage/config/environment cleanup retained; all nine owned processes/children/listeners/credential directories gone. Source21/original USD/historical649/protected4982/baseline160/refs and frozen anchor remain unchanged. No Git/source/governance edits. Full report/verdict/failure/cleanup under docs/qa/evidence/TASK-0031/qa_cycle_3. Original phase_checkpoint_final.json f01373014d7699aca806e706ad1877fb4e8e76bf4578a0ae69d985fd0d8fc5fa remains byte-exact. New final FAIL checkpoint phase_checkpoint_final_compatibility.json 6f0b5000c331dadfc8ebe77b4042025532f09b062fd20348e833563c7a562e4c preserves7 PASS_CURRENT phases, failed compatibility phase with prior55 feature assertions, exact inputs/dependencies and required unexecuted cases. Raw profile drift is retained without exclusions; no automatic reuse exemption. Node verified-TLS native-control evidence only; owner-withdrawn Meta/interface requirement stays deferred and historical evidence unchanged.

### Independent owner-authorized QA cycle4 — PASS

The single explicitly authorized extra cycle completed PASS; original automatic3/3 and all earlier FAIL evidence remain unchanged. No production or accepted-source change. New QA helper validates v1 exact direct host_revision/state/epoch/selected_id/ready snapshot without outcome/status wrapper; v2 exact outcome/host_revision/status contract is retained. Immutable captured v1/v2 preflight and six negative format checks passed before launch. Native helper added only one fresh same-editor/available-status readiness assertion; public scene/frame/cleanup recipe unchanged.

Fresh independent frozen Pre-QA99/99, four repository commands/453 Python and17 JS PASS, with exact14-file runtime hashes before/after equal. Focused compatibility_5b4faff0237f48e1a6d8da2f55a9b15c, Kit17376, passed21 assertions/natural0: frame readiness and real editor authority first, default loader rejects v3, explicit pin accepts3, ordinary v1/v2 audited-free profiles and production verified-TLS status, clean public shutdown, restored v3 live status/safe rejection/claim release, private config/environment restoration and unsaved stage close. No required original-scope compatibility case remains unexecuted.

Independent existing-harness eligibility preserves initial raw-profile INVALIDATE and then applies only the guarded QA4 functional compatibility decision from section8. Every original source/helper/evidence fingerprint matches; all16 before/after comparisons have equal complete key inventories and only the documented numeric viewport.ready/shader_count leaf differs, with13 other runtime files equal. Installed public source hashes verified; fresh frame/owner health guards and full pinned launch receipt passed; post-run drift adds no other key. Raw hashes remain unequal and attached; no global exclusion or future reuse permission. Fresh offline suite closes missing historical executable snapshots without backfilling them.

Seven unaffected QA3 native phases are explicitly PASS_REUSED, preserving348 native assertions plus16 offline real-journal checks, including completed feature55 and final confidence15. Two phases are PASS_CURRENT (offline, compatibility); no redundant native suite or lifecycle-confidence rerun. New checkpoint qa_cycle_4/phase_checkpoint_final.json SHA256539554fbf59d57d97f73717d98a95c9d999339b63abb85e247538342eb4e8253, verdict SHA256e73459eafed7c6cb09d6c94b1611eade178bb2a7d0ade39d31736e9357215d92; full report, exact reuse provenance, coverage matrix, raw logs and cleanup in qa_cycle_4. Owned root/children/listener/credentials gone, natural0/error-free; source21/prior1291/protected4982/baseline160/refs and frozen99 unchanged. No Git by QA. Node verified-TLS native-control claim only; no browser/headset/media or startup-performance/clock-accuracy equivalence claim. Root owns packaging and manual-acceptance handoff.

## 11. Orchestrator routing decision

**Route:** Research proposes minimal integration; Root approves/freeze authority before Implementation.

**QA-triggered repair/retry cycles used:** 3 / 3

**Retry circuit breaker:** TRIPPED

Reason/evidence:

...

Count the initial QA failure as zero. Increment once when dispatching the first specialist for each
QA-triggered rework; all Research/Implementation/QA handoffs within that rework are one cycle. If cycle 3
also ends in QA FAIL, set status to `HUMAN_REVIEW_REQUIRED`, set the breaker to `TRIPPED`, stop automatic
specialist dispatches, and wait for researcher direction.

### Initial QA0 admission

Root independently ran the unchanged99-obligation gate with external read-only anchor and held canonical digest2608d3d2daabd92a26563b3fa4a666d3a92702903b89cf1df76725f4b647304f. First sandbox gate PRE_QA_NOT_READY at XR6-055/065 because installed pinned WebSocket package reads were denied (WinError5); no code defect or QA cycle. Authorized installed-runtime rerun is PRE_QA_READY, all99 passed, evidence orchestrator/pre_qa_initial_authorized_runtime.json. Root preservation passes4982 protected artifacts/all out-of-scope source/prior refs; evidence pre_qa_preservation.json. Final21-source checkpoint SHA25685ca31cb1cc63082a4c832fd114fcb358db4d82e9ec7c7d6775e6e13ec9b8465 independently held. Delegate fresh full CLASS_C independent QA0 under orchestrator/qa_scope.json and section8 current-task native/helper admissions. InitialQA does not consume a repair cycle; counter remains0/3. No researcher-ready/merge claim.

### Owner-expanded Meta QA requirement during initial QA0

Owner requests actual Omniverse connection and selection from Meta, clarifying installed Meta OpenXR Simulator rather than physical Quest. Require actual native viewing/visible frontend plus a genuine approved simulator scenario selection originating from the Meta client, correlated with validated WSS/existing service outcome. Node selection alongside viewing, desktop researcher selection or Meta synthetic-environment selection does not satisfy this gate. Original completed evidence stays preserved and accurately scoped. See orchestrator/qa_scope_meta_addendum.json. QA owns native launch and verdict; Root inspects actual Meta window through supported Computer Use APIs. No accepted adapter/Task2/source/vendor/security setting change or fake selector authorized by this QA request. Missing actual selector is a required-flow failure. Original99 source/test Pre-QA obligations unchanged; counter0/3, still initialQA0. No final PASS until this new required native gate executes successfully.

### Repair/review cycle1 dispatch after initial QA0

Initial QA0 FAIL at required actual_meta_scenario_selection, classified DESIGN_ERROR for the newly required Meta interaction missing from the API-only design. Native Meta connection and real visible cockpit delivery passed; actual selection could not execute because no participant selector is exposed. QA report SHA256855c356870f31cce26764d7539d6908b20dda30260821f5ccd714b5c2a9f346e; verdict SHA2561f7cece8cea6862533057b0f09f6a4cdda29cecdcb38c173bdd3b70c913ed9f8. Preserve all partial PASS/checkpoints and required Tier4 NOT_EXECUTED findings. Dispatch Research once to determine whether a genuine existing Meta selection route is available within the approved scope or identify the exact missing UI/scope decision. This first specialist rework dispatch consumes cycle1; no production repair, weakened gate, automatic new UI or further native run is authorized at this point. InitialQA itself counted zero. Breaker remains OPEN; no commit/push/merge.

### Cycle1 design-scope result / automatic work stopped

Research read-only review confirms no genuine existing Meta-originated scenario selection route within approved API-only R1. Actual Meta cockpit/highway delivery works, but the native view adapter owns empty gui/layers, the unaccepted Task2 page is streaming-only, and LifecycleClient exposes methods without a participant interface. Another QA rerun cannot create the missing production interaction. Completing the added Meta flow requires a real application-owned participant selector, Meta input binding, authenticated control-client integration and visible authoritative outcome, with separately reviewed scope and preserved accepted boundaries. Do not insert a fake selector into QA or silently expand production design inside an already-listed file.

Stop at HUMAN_REVIEW_REQUIRED for the owner scope decision. Cycle1 used for Research review; no implementation repair or downstream QA rerun. Breaker remains OPEN (not exhaustion); no further automatic dispatch until owner direction. All previous PASS portions and QA0 FAIL/NOT_EXECUTED evidence retained; all21 candidate source files remain at validated checkpoint,4982 protected artifacts and prior refs unchanged. No Task6 commit, push, merge or release. Current branch codex/xr-task-06-lifecycle-controls, HEAD remains accepted baseline de8f3f4d84645aa5ed1cfa5752a4c542fef28793. This is a blocked interaction scope, not manual acceptance of Task6 or evidence that unexecuted Tier4 passed.

### Owner withdrawal / cycle1 original scope restored

Owner explicitly directs: "my bad- interface design is not part of this task. carry on with this task without the interface requiremnt fro now" and "you can ignore my inital request of additional qa". Resume original approved API-only R1, exact21 source paths,99 frozen obligations and original full independent QA scope. The extra Meta/interface requirement is deferred; no interface implementation or additional Meta QA is required for current Task6 acceptance. This is owner scope direction, not a claim that the prior failed interaction was fixed or that pending security QA passed.

Preserve QA0 FAIL/report/verdict, all completed native/client/Meta findings and the historical addendum unchanged. Research scope review is complete with no production changes. Root records direction in orchestrator/owner_scope_restored_20261007.json and reruns the independently anchored readiness/preservation gates before downstream QA1. The already-counted Research review and downstream QA are one cycle:1/3, breaker OPEN. Required Tier4 and final confidence remain blocking; QA independently verifies any checkpoint reuse through the harness or runs fresh full applicable regression. No commit/push before final PASS and no Task6 merge before manual acceptance.

### Cycle1 QA admission after owner scope direction

Root fresh anchored gate reports PRE_QA_READY99/99 in orchestrator/pre_qa_repair_1_owner_restored_scope.json, using independently held canonical SHA2562608d3d2daabd92a26563b3fa4a666d3a92702903b89cf1df76725f4b647304f. Root preservation check passes all4982 protected artifacts,160 baseline-source fingerprints and prior refs in repair_1_owner_scope_preservation.json. No production change since checkpoint-after-02. Delegate independent QA1 under original qa_scope.json and explicit owner_scope_restored_20261007.json; preserve QA0 bytes and independently determine reuse or fresh full coverage. Counter remains1/3; no new rework dispatch counted. Required edge/adversarial coverage and confidence must actually pass before researcher-ready or commit/push.

### QA1 failure classification / cycle2 test-only routing

QA1 formally FAIL at Tier4 fault_client.mjs exact post-fault select error predicate: expected audit_failed, observed unavailable. Root classifies TEST_ERROR for an unrequired exact transport token, preserving uncertainty about the actual close cause. R1 permits independent fatal-error closure and does not guarantee a particular error receipt for unadmitted post-fault work. This classification does not establish the missing post-select no-mutation proof: that assertion was not reached and remains required. No production repair or authority change is justified. QA1 report SHA2563b96703c27e7a414d7cdbf121d278bc5bea882e44617edbf16afc597aea1f0a2 and verdict SHA256e06791164a2b2c49489796c209f4a62e389fded27f5c648ba6fa203879ab002b are immutable.

Authorize a new cycle2 QA-only helper correction in qa_cycle_2: capture transport close/error provenance, prove attempted post-latch admission is rejected with zero extra authoritative mutation, preserve receipt truth and status latch, explicitly reconnect before each new request so local disconnected-client rejection cannot masquerade as host validation. Do not accept arbitrary errors or infer unexecuted state checks. Native pre/post-mutation audit failure, stage/re-enable failed ownership, bounded admission/cancellation and final confidence remain required. Root reruns frozen readiness and preservation before dispatch. Source21/accepted tests/authority/governance remain unchanged. Cycle2 counts once when QA receives this routed test correction; maximum3, breaker OPEN. Independent harness decides valid checkpoint reuse or fresh full applicable coverage; initialQA0 and QA1 evidence remain intact. No commit/push/merge.

### Cycle2 QA admission

Root anchored gate PRE_QA_READY99/99: orchestrator/pre_qa_repair_2_test_only.json, same independently held external canonical digest2608d3d2daabd92a26563b3fa4a666d3a92702903b89cf1df76725f4b647304f. Preservation PASS4982/160/prior refs: repair_2_test_only_preservation.json. Dispatch QA cycle2 for the classified test-only helper correction and all required remaining coverage. Counter now2/3, breaker OPEN; no source, authority or accepted-evidence repair. Preserve QA1 FAIL bytes and provide failure-first corrected native probe plus independent harness scope decision and final confidence. No commit/push/merge before final PASS.

### Owner requests reusable completed-QA checkpoint during cycle2

Owner directs: "make a checkpoint so you donot have to rerun qa that has ben already done for future". Create task-aware machine checkpoints through existing harness APIs, sealing completed checks, exact source/helper/input/runtime/dependency hashes and evidence mappings. Keep FAIL/NOT_EXECUTED explicit; future PASS_REUSED requires independent verified provenance and unchanged relevant dependencies. No new implementation, QA repair count, authority replacement or governance/global harness edit is authorized or needed for this administration.

Root task-scoped map orchestrator/checkpoint_dependency_map.json SHA2567df3b9420ba4f29bb5256273af6821f15792be9b5461fede9cbd847da8e00a5b defines stable phase IDs and conservative source/dependency domains. Root independently verifies14 current executable/package/profile files, profile admission and accepted pinned Kit provenance in checkpoint_runtime_verification.json; QA runtime facts SHA25644b3f24eb85d92cf11e7873704567d1e4537d8e043112b9f19b7f1b34d481c84. Historical missing binary/profile hashes remain UNKNOWN, never retroactively supplied. QA independently evaluates checkpoint eligibility, maintains remaining fault/bounds/confidence coverage and seals fresh before/after runtime facts for future reuse. Checkpointing does not claim a failed phase fixed or an incomplete phase passed. Counter remains2/3, breaker OPEN.

### QA2 failure / final automatic cycle3 investigation

QA2 formally FAIL at native_fault.py:95 retained failed ownership re-enable guard. The public failed constructor retained a guard, then ordinary extension re-enable reached GatewayExtension.on_startup post-update composition after its guard and failed the compound ownership assertion. Individual module/owner/writer operands were not recorded; Root classifies investigation-required UNKNOWN rather than inventing a definitive cause. Corrected previous rejection probe passed actual transmitted select/START closure and zero mutation before/after reconnect and stage replacement. No production change yet. QA2 report SHA25696f09747d8355183bb438e207bc4f61a7c64ca30316ab3d5a9b1e6e10fbbc5b2; verdict SHA2567e73acae7b708e7cf5b97a4dcaeb2a23f257bbb8176055eeab9f00bfecb49de0; owner-requested final phase checkpoint SHA256019f4d21e6472e2a70ce528c6d7073f1063006d4624ce67b7fb1317541f682df. All prior evidence remains immutable.

Dispatch Research once for the smallest supported diagnosis/repair within Task6 ownership/audit scope. This consumes final automatic cycle3; Research -> approved Implementation -> independent QA3 is one cycle. No new interface/transport/scientific behavior/global governance/harness edit, private native registration or vendor patch. Preserve all accepted evidence, current checkpoints and old failed helpers. Root approves any narrow technical clarification before production changes and runs the frozen readiness/preservation gate before QA. QA3 must capture individual re-enable operands and actually complete all remaining audit-fault/bounds/cancellation/confidence obligations. Valid checkpoints remain available under the existing reuse rules, with historical/profile limitations explicit. If cycle3 also ends in QA FAIL, trip the breaker and stop at HUMAN_REVIEW_REQUIRED; no further automatic dispatch or commit/push/merge. Breaker remains OPEN during this final routed cycle.

### Cycle3 Implementation dispatch

Research diagnosis and public settings/typed ownership repair approved in section8. Delegate only this repair to Implementation, append section9, preserve all prior source checkpoints and QA evidence. Required four commands/all JS/frozen tests must freshly pass and final exact source/hash scope must be sealed before Root readiness/preservation and independent QA3. This is downstream of the already-counted cycle3 Research dispatch; no further cycle is added. No commit/push/merge before final independent PASS.

### Cycle3 independent QA admission

Root independently verified repair checkpoint `implementation/repair_3/checkpoint-after-01.json` SHA256 `ef4b0cf0f4e58599a496965d95c63d88687e27a153971fd47f2c5ccc7801a9c9` and all21 current source bytes. The approved four-path repair preserves the other17 source files. Fresh frozen gate `orchestrator/pre_qa_repair_3_ownership.json` is PRE_QA_READY99/99 using the unchanged external read-only anchor and Root-held canonical digest2608d3d2daabd92a26563b3fa4a666d3a92702903b89cf1df76725f4b647304f. Preservation passes4982 protected artifacts,160 baseline-source fingerprints and prior refs in `repair_3_implementation_preservation.json`. Root verifies all180/254/210 historical snapshot entries and the sealed valid QA2 checkpoint in `repair_3_sealed_evidence_verification.json`.

Delegate independent QA3 under original `qa_scope.json`, owner-restored scope, section8 approved repair/legacy clarification and the conservative checkpoint map. Run the corrected failed ownership probe first; record current module/core identities and every marker/owner/writer/resource operand independently. Use separate fresh native processes for quarantine fault/startup-failure phases, verify core-dependency re-enable and ordinary clean cycles without deleting quarantine, and complete all remaining required security/post-mutation/bounds/cancellation/confidence coverage. Assess reuse independently; changed gateway/core dependencies invalidate affected prior passes. Seal a fresh phase checkpoint with exact source/runtime/helper evidence for future reuse. Counter stays final3/3, breaker OPEN pending verdict; any final FAIL trips HUMAN_REVIEW_REQUIRED. No source repair after admission, commit/push/merge or researcher-ready claim.

QA3 observability admission: the actual public ExtensionManager disable/enable is verified through fresh imports and independent resource/ownership measurements. A separately labeled public GatewayExtension.on_startup diagnostic may expose its own failure_code against the retained marker; it is not the managed instance and must prove no new resources/mutations. No private Kit instance registry or invented public accessor is admitted. Required tier prerequisites precede the failed-probe-first ordering within Tier4.

### Final QA3 failure / automatic work stopped

QA3 reports FAIL in the added bounded native compatibility check. V1 ordinary audit-free startup and real TLS hello/status succeeded, then `compatibility_client.mjs` incorrectly required `result.status.outcome === 'status'`. The accepted v1 contract is the direct snapshot containing host_revision/state/epoch/selected_id/ready, without that outcome field. Root classifies this failure TEST_ERROR; this does not establish a production defect or a completed compatibility PASS. V2 and restored-v3 native compatibility portions remain NOT_EXECUTED. Kit32688 exited naturally1; QA reports public stage/config/environment and owned process/credential cleanup complete, subject to final sealed evidence verification.

Earlier QA3 coverage remains recorded exactly: frozen99, full453 Python/17 JavaScript, validators/build, eight native runs totaling348 passed assertions including production-client lifecycle round trips, security/sentinel, pre/post-mutation fault ownership, startup failures, bounds/cancellation and confidence; separate real-journal16 passed. The original `qa_cycle_3/phase_checkpoint_final.json` SHA256 `f01373014d7699aca806e706ad1877fb4e8e76bf4578a0ae69d985fd0d8fc5fa` is preserved, not overwritten or treated as final task approval after the coverage gap. Root independently verified its449 evidence files,24 helper files,208 reference files and unchanged99 obligations in `qa3_precompat_checkpoint_verification.json`. QA must seal a new FAIL checkpoint retaining those valid passed rows plus precise failed/incomplete compatibility coverage.

Counter stays3/3 and breaker is TRIPPED. Stop automatic Research/Implementation/QA dispatches, helper repairs and runtime launches; no fourth automatic cycle, code changes, commit, push or merge. Preserve current candidate, all prior FAIL/PASS evidence, source checkpoints, protected baseline and branch history. Complete only read-only sealing/preservation checks for the requested reusable checkpoint, then wait for explicit researcher direction. Task6 is not ready for manual acceptance.

### Verified final reusable checkpoint

Root independently validates both immutable QA3 checkpoints and their held hashes: original eight-PASS f01373014d7699aca806e706ad1877fb4e8e76bf4578a0ae69d985fd0d8fc5fa and final FAIL6f0b5000c331dadfc8ebe77b4042025532f09b062fd20348e833563c7a562e4c. `final_checkpoint_verification.json` verifies467 final evidence files,27 helpers,211 reference files, all21 current source files,644 entries across original historical snapshots and unchanged99 frozen obligations against Root-held external authority. Report SHA2567d2cb33373ba0d1c7d514f9cd928d2e7a90a588dbf0639954195155632b9c5ac; verdict SHAc2405dd007e4d931a5213a6225c256468ef61ddaad1b375a2b0cb547a2b9131f. Cleanup record PASS for all nine owned Kit roots/children, listener19443 and credential directories; final compatibility natural exit1 is retained honestly. `human_review_preservation.json` passes4982/160/prior refs. These were read-only evidence checks, not QA reruns.

Future authorized work must begin with `docs/qa/evidence/TASK-0031/orchestrator/LATEST_QA_CHECKPOINT.json` and `CURRENT_CHECKPOINT.md`. They link precise final disposition, separate completed eight-phase evidence and reuse rules, preventing lost context from restarting all QA. Preserve completed feature55 from the original checkpoint despite the grouped compatibility FAIL. Independently verify inputs/impact/mandatory coverage before PASS_REUSED; failed and unexecuted compatibility checks remain blocking. No further automatic cycle, source change, commit, push or merge.

### Explicit owner authorization for one additional QA cycle4

Owner: "i explicitly authorize one more qa cycle . focus on the wrong v1 response format. do not chnage anyhting thats already working unless required ." This resumes Task6 solely for one additional, explicitly authorized QA cycle4. The original automatic counter remains3/3 and its historical TRIPPED stop is preserved; no global retry-policy or harness change. One owner-authorized extra cycle is available and none has yet been dispatched. If QA4 fails, stop again at HUMAN_REVIEW_REQUIRED without another repair/launch. If QA4 passes, original Task6 commit/push authorization applies; stop for manual acceptance, no merge.

Root classifies the preserved QA3 failure TEST_ERROR and approves only a copied cycle4 QA helper correction: version1 must validate the direct snapshot contract (host_revision/state/epoch/selected_id/ready, without outcome); version2 retains its existing outcome/status contract. Do not change production protocol/client/host to satisfy the wrong assertion. Freeze/review the helper and prove its branch against captured v1 and existing production schemas before native launch. Complete the failed v1 assertion/cleanup and unexecuted ordinary v2/restored-v3 compatibility portions. Independently verify checkpoints and reuse valid unaffected completed results; broadening requires concrete invalidation/mandatory-coverage evidence, not a restart after context loss. No Research or Implementation reactivation is required for this known helper-only error.

Root preserves1291 prior evidence files before any edit in `orchestrator/owner_qa4_20261007/prior_evidence_checkpoint.json` SHA25609a279b62e0f760d7ac34f9da22b309d7cdc21663b6a4058bdca75f4046b5117 and the pre-authorization manifest copy. Owner scope receipt SHA2566193dc15636d386ee3e051c771de2572de469358a81d7cf92470b79d4784ce17. Source21 still exactly matches repair3 checkpoint ef4b0cf0f4e58599a496965d95c63d88687e27a153971fd47f2c5ccc7801a9c9; head remainsde8f3f4d84645aa5ed1cfa5752a4c542fef28793. All old checkpoints/notes, accepted XR evidence, current working code, scientific configuration, branch history and original99 frozen obligations remain protected. Root supplies the unchanged external canonical anchor2608d3d2daabd92a26563b3fa4a666d3a92702903b89cf1df76725f4b647304f and readiness/preservation evidence before QA4 handoff.

### Owner-authorized QA4 admission

Fresh Root gate is PRE_QA_READY99/99 in `orchestrator/owner_qa4_20261007/pre_qa_ready.json`, using the unchanged external read-only anchor and independently held canonical digest2608d3d2daabd92a26563b3fa4a666d3a92702903b89cf1df76725f4b647304f. `preservation_before.json` passes4982 protected artifacts,160 baseline-source fingerprints and all prior refs. All21 candidate bytes remain at ef4b0cf0f4e58599a496965d95c63d88687e27a153971fd47f2c5ccc7801a9c9. Delegate known TEST_ERROR directly to QA; no production repair or Research stage.

**Owner-authorized additional QA cycles used:** 1 / 1 (QA4 dispatch).

Total routed rework cycles4 = original3 automatic + this1 explicit owner cycle; the original automatic counter3/3 and TRIPPED history are not reset. Owner exception permits this one cycle despite the exhausted automatic breaker. QA4 must independently verify reuse provenance, freeze copied helper changes, run failed/incomplete compatibility coverage and issue PASS or FAIL. No unrelated edits, blanket restart or extra automatic cycle. Report any concrete dependency drift requiring expanded coverage before launching unaffected phases. On FAIL stop again; on PASS original task branch commit/push then manual acceptance only.


### Owner-authorized QA4 PASS / Root verification

Independent QA4 is PASS. Fresh gate99, four repository commands453 Python/17 JavaScript and focused native compatibility21 all pass; natural Kit exit0. Seven completed QA3 native phases348 assertions and16 real-journal checks are explicitly PASS_REUSED with verified provenance and the exact guarded raw-profile compatibility finding, not claimed freshly executed. No production change in QA4. Root read-only final_verification.json confirms21 source files,1291 prior evidence files,472 current evidence files,29 helper files,213 reference files and unchanged99 obligations. Preservation_after_native.json confirms4982 protected artifacts,160 baseline source fingerprints and accepted refs. Old QA3 FAIL and original checkpoint pointers remain unchanged.

Owner extra cycle1/1 is complete. Original automatic counter3/3 and historical TRIPPED entries remain; no further QA cycle is authorized. Original Task6 branch commit/push authorization applies now. Package only exact21 source paths, approved byte-preservation metadata, Task6 manifest and safe Task6 evidence. Do not include pre-existing Task2 or unrelated source, participant records, credentials or local raw logs. Stop for manual acceptance; no merge/tag/release. New active checkpoint is orchestrator/owner_qa4_20261007/LATEST_QA_CHECKPOINT.json; all old stop pointers are preserved historically.

## 12. Researcher handoff

**Ready for researcher:** YES � independent QA4 PASS; manual acceptance PENDING.

Development build produced by the required extension build. This remains a Task6 feature-branch candidate, not a validated release. Full architecture, exact21 changed source files, fresh/reused tests and manual checks are in `docs/qa/evidence/TASK-0031/orchestrator/owner_qa4_20261007/HANDOFF.md`. Native control round-trip evidence is in `qa_cycle_4/report.md`; no browser/headset/media/interface claim.

New reusable checkpoint: `orchestrator/owner_qa4_20261007/LATEST_QA_CHECKPOINT.json`; resume procedure: `CURRENT_CHECKPOINT.md`. All previous evidence/FAIL reports/pointers remain preserved. Commit/push Task6 branch only; never merge before later explicit manual acceptance.

## 13. Researcher decision

`PENDING | USER_ACCEPTED | USER_REJECTED`

Notes:

...

## 14. Explicit researcher acceptance - 2026-10-07

Researcher manually ACCEPTS XR Integration Task6 at source commit2c8cab935eada221cff5c3d0d41b875c5c60ca27 on codex/xr-task-06-lifecycle-controls. The owner expressly authorizes merging this accepted branch into xr-integration and creating xr/task-07-participant-interface from that updated baseline. This acceptance does not accept Task2, Task7 or new scientific behavior. No additional runtime execution or full manual inspection beyond the owner statement is inferred. All previous pending/failed QA statements remain historical.

Original manifest bytes and every prior Task6 evidence hash are preserved under orchestrator/manual_acceptance_20261007. No production/evidence/architecture decision is rewritten. Per DEVELOPMENT_WORKFLOW, this manifest moves to docs/tasks/completed. Older checkpoint verifiers referencing the former active path must use the preserved original manifest for historical verification; do not edit old checkpoint/helper evidence to fit the new location. The new accepted record supplies both paths and exact hashes. Acceptance-only Git metadata preserves completed manifest bytes.
