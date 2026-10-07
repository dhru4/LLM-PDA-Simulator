# TASK-0030 - XR Integration Task 5: participant status and scenario selection

**Status:** USER_ACCEPTED  
**Created:** 2026-10-07 UTC  
**Owner:** Orchestrator  
**Baseline version:** v0.8.0; accepted xr-integration `3d071404066b6849c418d2b956b7f9f753851a9f`

## 1. Researcher request

XR Integration Task5, not repository/main Task5. Researcher manually accepts Task4 and requires preserving all accepted evidence, QA results, branch history and architecture decisions. Task4 acceptance-only commit3d07140 is fast-forwarded to xr-integration; this Task5 branch `codex/xr-task-05-status-scenario-selection` starts there, matching recent Task3/4 naming. Task5 must not merge until its later manual acceptance; combined Task4/5 review may follow, but current express Task4 acceptance is preserved.

Connect the existing XR gateway to StudyService/PlatformRuntime/existing loading for read-only participant status, approved scenario/demo discovery and safe selection. No second XR lifecycle/state machine. Project only participant-relevant connected/scenario loaded/ready/running/completed/aborted/START allowed/reset allowed flags and concise safe readiness/error reason. Provide an allowlisted catalog of stable ID, participant-facing label and optional short description. Browser never receives filesystem browsing/arbitrary paths, researcher configuration, credentials, internal paths or unrestricted state. Selected IDs use existing service/loading; return structured success/rejection. Focused valid/unknown selection, invalid lifecycle, load failure, repeated selection, safe projection and arbitrary-input/path tests. Normal implementation -> initial QA -> up to3 automatic repair cycles -> PASS or HUMAN_REVIEW_REQUIRED; initial QA counts0. On PASS report changed files/tests, commit/push Task5 branch and stop for manual acceptance. Never merge Task5 until accepted.

## 2. Purpose / user value

Give the participant frontend minimal authoritative status and approved choices without exposing researcher internals or adding simulation authority.

## 3. Classification and scope

**task_class:** `CLASS_C`
**classification_rationale:** Participant security projection and lifecycle-dependent remote selection cross the existing authenticated protocol/service boundary; explicit design and native adversarial validation required. No exact ACTIVE CLASS_A match claimed.
**allow_list_pattern_id:** `N/A`
**allow_list_pattern_version:** `N/A`
**affected_domains:** Gateway participant projection/catalog/selection contract, bounded client decoding and focused tests/docs.
**protected_domains:** Accepted Task4 evidence/QA/decisions/history and architecture, accepted Task3/Task1, unaccepted Task2, governance, existing transport/security/session/bounds/thread ownership, simulator services/lifecycle/science/USD/physics/HMI/logger/conditions, participant data and desktop operation.
**expected_file_scope:** Exact19 implementation paths frozen in orchestrator/frozen_authority_handoff.json; Task5 manifest and evidence only outside those paths. No accepted artifact/core/science/governance change.
**known_pattern_reused:** `None`

### In scope

- Authoritative minimal participant status with exact safe fields/reasons and permission-aware allowed actions.
- Host-approved ID catalog; optional description only if locally supplied/approved, with bounded safe text.
- Safe lifecycle-aware selection through existing StudyService/loading, structured outcomes and focused/native QA.

### Out of scope

- New transport, media/headset/gaze capability, participant UI redesign or invented labels/wording.
- Scientific/lifecycle changes, arbitrary paths/code/methods/events, new simulator authority or bypasses.
- Task2 acceptance/repair, modification of accepted evidence or Task5 integration before manual acceptance.

## 4. Protected baseline behavior

CloudXR remains media; application control/status uses authenticated TLS/WSS -> bounded v1 protocol/session -> transport-agnostic narrow gateway -> existing editor-owned StudyService/PlatformRuntime. Preserve post-update single owned subscription, TLS/auth/sequence/replay/queue/rate/TTL/permission/freshness/teardown requirements. No generic client-selected Kit event. Existing START/RESET/ABORT remain strict existing lifecycle; no auto preparation, changed Conditions, synthetic providers or parallel services. Accepted architecture can evolve scoped participant contracts with explicit documented version compatibility; prior accepted decisions/evidence remain immutable.

Snapshot `docs/qa/evidence/TASK-0030/orchestrator/accepted_baseline.json` records protected file hashes, accepted source and refs. All437 priorTask4 evidence files and23 source hashes were verified before branch creation; Task3/Task2/current governance and unrelated changes also preserved. main unchanged; Task2 remains unaccepted.

## 5. Researcher-controlled decisions

Participant wording remains researcher-controlled: preserve existing operator-supplied/approved catalog labels and optional descriptions; do not invent participant prose. Safe readiness/error wire codes may be exact bounded technical tokens for frontend localization, without new participant copy. No study/Condition/threshold/HMI/personalization change authorized. Existing authorized native diagnostic input may inform the validation plan, but past task-specific acceptance waivers are not inherited.

## 6. Acceptance criteria

- [ ] AC-1 Status exposes only exact participant flags, selected stable ID where relevant, minimal freshness/correlation fields required by secure protocol, and bounded safe reason codes. No researcher-only config, identity, raw state/status dump, path, secret or exception text leaks in success/error/hello/catalog/selection responses.
- [ ] AC-2 Flags are derived read-only from existing authoritative service, preparation, permissions and connection validity; START/reset allowed agree with strict command eligibility and fail closed on missing/closed/stale state.
- [ ] AC-3 Catalog is a bounded host-approved allowlist: stable unique safe IDs, existing approved labels and optional bounded description; no browsing or network-defined scenario/context/Condition/path.
- [ ] AC-4 Valid selection loads through existing service and returns structured authoritative success. Unknown/arbitrary ID/input, invalid lifecycle and loading failures yield safe rejection without unintended mutation/retained false readiness.
- [ ] AC-5 Repeated selection has explicitly documented deterministic behavior using existing lifecycle, without extra services/controllers/listeners or automatic START.
- [ ] AC-6 Accepted TLS/auth/version/bounds/replay/permission/freshness/threading/reset/abort/reconnect/shutdown properties and desktop operation remain intact. Contract evolution is explicit/versioned; no silent reinterpretation of accepted Task4 evidence.
- [ ] AC-7 Focused requested cases, JS validation, four required repository commands and frozen Pre-QA pass; independent native/client testing proves safe projection/catalog/selection/rejection/repeat/load failure/current authoritative state and relevant security/lifecycle regression.
- [ ] AC-8 Preserve accepted Task4/Task3 evidence/QA/architecture/history, unaccepted Task2 and protected science/source; PASS branch committed/pushed only, Task5 stops for manual acceptance.

### Frozen Pre-QA obligations

**pre_qa_schema:** `llm_pda_pre_qa_v1`
**pre_qa_obligations_frozen:** YES
**pre_qa_freeze_authority:** Orchestrator approved TASK-0030 design-r1; researcher Task5 request TASK30-OWNER-XR5-20261007
**pre_qa_task_revision:** `TASK-0030-XR5-R1`
**pre_qa_source_commit:** `3d071404066b6849c418d2b956b7f9f753851a9f`
**pre_qa_researcher_approval_reference:** `TASK30-OWNER-XR5-20261007`
**pre_qa_obligation_digest:** `41704a80970013a754e13cfaf8f617272eb28bbfb266b27237b51f90c7ff27aa`

Independent read-only external anchor and Root-supplied expected canonical SHA256 are required; candidate files cannot supply/default authority.

```json
{
  "schema": "llm_pda_pre_qa_v1",
  "task_id": "TASK-0030",
  "obligations": [
    {
      "requirement_id": "XR5-001",
      "verification_type": "file_exists",
      "target": "app_exts/llmpda.xr.gateway/llmpda_xr_gateway/host.py",
      "required": true
    },
    {
      "requirement_id": "XR5-002",
      "verification_type": "file_exists",
      "target": "app_exts/llmpda.xr.gateway/llmpda_xr_gateway/protocol.py",
      "required": true
    },
    {
      "requirement_id": "XR5-003",
      "verification_type": "file_exists",
      "target": "app_exts/llmpda.xr.gateway/llmpda_xr_gateway/session.py",
      "required": true
    },
    {
      "requirement_id": "XR5-004",
      "verification_type": "file_exists",
      "target": "app_exts/llmpda.xr.gateway/llmpda_xr_gateway/dispatcher.py",
      "required": true
    },
    {
      "requirement_id": "XR5-005",
      "verification_type": "file_exists",
      "target": "app_exts/llmpda.xr.gateway/llmpda_xr_gateway/wss.py",
      "required": true
    },
    {
      "requirement_id": "XR5-006",
      "verification_type": "file_exists",
      "target": "app_exts/llmpda.xr.gateway/llmpda_xr_gateway/extension.py",
      "required": true
    },
    {
      "requirement_id": "XR5-007",
      "verification_type": "file_exists",
      "target": "app_exts/llmpda.xr.gateway/llmpda_xr_gateway/participant.py",
      "required": true
    },
    {
      "requirement_id": "XR5-008",
      "verification_type": "file_exists",
      "target": "clients/xr_gateway/protocol.js",
      "required": true
    },
    {
      "requirement_id": "XR5-009",
      "verification_type": "file_exists",
      "target": "clients/xr_gateway/wss_transport.js",
      "required": true
    },
    {
      "requirement_id": "XR5-010",
      "verification_type": "file_exists",
      "target": "clients/xr_gateway/participant_client.js",
      "required": true
    },
    {
      "requirement_id": "XR5-011",
      "verification_type": "file_exists",
      "target": "clients/xr_gateway/tests/participant.test.mjs",
      "required": true
    },
    {
      "requirement_id": "XR5-012",
      "verification_type": "file_exists",
      "target": "tools/create_xr_gateway_credentials.ps1",
      "required": true
    },
    {
      "requirement_id": "XR5-013",
      "verification_type": "file_exists",
      "target": "tools/launch_xr_participant.py",
      "required": true
    },
    {
      "requirement_id": "XR5-014",
      "verification_type": "file_exists",
      "target": "docs/XR_PARTICIPANT_STATUS.md",
      "required": true
    },
    {
      "requirement_id": "XR5-015",
      "verification_type": "file_exists",
      "target": "tests/test_xr_participant_projection.py",
      "required": true
    },
    {
      "requirement_id": "XR5-016",
      "verification_type": "file_exists",
      "target": "tests/test_xr_participant_selection.py",
      "required": true
    },
    {
      "requirement_id": "XR5-017",
      "verification_type": "file_exists",
      "target": "tests/test_xr_participant_protocol.py",
      "required": true
    },
    {
      "requirement_id": "XR5-018",
      "verification_type": "file_exists",
      "target": "tests/test_xr_participant_transport.py",
      "required": true
    },
    {
      "requirement_id": "XR5-019",
      "verification_type": "file_exists",
      "target": "tests/test_xr_participant_lifecycle.py",
      "required": true
    },
    {
      "requirement_id": "XR5-020",
      "verification_type": "test_exists",
      "target": "tests/test_xr_participant_projection.py#test_terminal_trial_state_overrides_runtime_running",
      "required": true
    },
    {
      "requirement_id": "XR5-021",
      "verification_type": "test_exists",
      "target": "tests/test_xr_participant_projection.py#test_ready_and_action_flags_share_admission_and_permissions",
      "required": true
    },
    {
      "requirement_id": "XR5-022",
      "verification_type": "test_exists",
      "target": "tests/test_xr_participant_projection.py#test_artifact_context_sources_and_local_changes_fail_closed",
      "required": true
    },
    {
      "requirement_id": "XR5-023",
      "verification_type": "test_exists",
      "target": "tests/test_xr_participant_projection.py#test_live_external_and_unknown_device_health_are_not_fabricated",
      "required": true
    },
    {
      "requirement_id": "XR5-024",
      "verification_type": "test_exists",
      "target": "tests/test_xr_participant_projection.py#test_unknown_unavailable_and_disconnected_views_are_safe",
      "required": true
    },
    {
      "requirement_id": "XR5-025",
      "verification_type": "test_passes",
      "target": "discover:tests/test_xr_participant_projection.py",
      "required": true
    },
    {
      "requirement_id": "XR5-026",
      "verification_type": "test_exists",
      "target": "tests/test_xr_participant_selection.py#test_valid_selection_calls_existing_prepare_once",
      "required": true
    },
    {
      "requirement_id": "XR5-027",
      "verification_type": "test_exists",
      "target": "tests/test_xr_participant_selection.py#test_unknown_id_and_invalid_state_preserve_binding_without_mutation",
      "required": true
    },
    {
      "requirement_id": "XR5-028",
      "verification_type": "test_exists",
      "target": "tests/test_xr_participant_selection.py#test_partial_load_failure_clears_binding_and_false_readiness",
      "required": true
    },
    {
      "requirement_id": "XR5-029",
      "verification_type": "test_exists",
      "target": "tests/test_xr_participant_selection.py#test_repeated_selection_reprepares_and_invalidates_warning",
      "required": true
    },
    {
      "requirement_id": "XR5-030",
      "verification_type": "test_exists",
      "target": "tests/test_xr_participant_selection.py#test_catalog_unique_ids_optional_description_and_utf8_budget",
      "required": true
    },
    {
      "requirement_id": "XR5-031",
      "verification_type": "test_passes",
      "target": "discover:tests/test_xr_participant_selection.py",
      "required": true
    },
    {
      "requirement_id": "XR5-032",
      "verification_type": "test_exists",
      "target": "tests/test_xr_participant_protocol.py#test_v1_shapes_remain_exact_and_v2_profile_is_pinned",
      "required": true
    },
    {
      "requirement_id": "XR5-033",
      "verification_type": "test_exists",
      "target": "tests/test_xr_participant_protocol.py#test_every_v2_response_rejects_researcher_fields_paths_and_exceptions",
      "required": true
    },
    {
      "requirement_id": "XR5-034",
      "verification_type": "test_exists",
      "target": "tests/test_xr_participant_protocol.py#test_v2_structured_outcomes_match_correlated_requests",
      "required": true
    },
    {
      "requirement_id": "XR5-035",
      "verification_type": "test_exists",
      "target": "tests/test_xr_participant_protocol.py#test_v2_text_duplicate_keys_types_and_size_boundaries",
      "required": true
    },
    {
      "requirement_id": "XR5-036",
      "verification_type": "test_passes",
      "target": "discover:tests/test_xr_participant_protocol.py",
      "required": true
    },
    {
      "requirement_id": "XR5-037",
      "verification_type": "test_exists",
      "target": "tests/test_xr_participant_transport.py#test_subprotocol_envelope_and_session_cannot_mix_or_downgrade",
      "required": true
    },
    {
      "requirement_id": "XR5-038",
      "verification_type": "test_exists",
      "target": "tests/test_xr_participant_transport.py#test_v2_permissions_replay_queue_and_closing_results",
      "required": true
    },
    {
      "requirement_id": "XR5-039",
      "verification_type": "test_exists",
      "target": "tests/test_xr_participant_transport.py#test_v2_error_projection_uses_cached_owner_snapshot",
      "required": true
    },
    {
      "requirement_id": "XR5-040",
      "verification_type": "test_passes",
      "target": "discover:tests/test_xr_participant_transport.py",
      "required": true
    },
    {
      "requirement_id": "XR5-041",
      "verification_type": "test_exists",
      "target": "tests/test_xr_participant_lifecycle.py#test_v2_projection_reads_only_same_owner_on_post_update",
      "required": true
    },
    {
      "requirement_id": "XR5-042",
      "verification_type": "test_exists",
      "target": "tests/test_xr_participant_lifecycle.py#test_local_completion_reset_abort_reconnect_and_stage_loss_freshness",
      "required": true
    },
    {
      "requirement_id": "XR5-043",
      "verification_type": "test_exists",
      "target": "tests/test_xr_participant_lifecycle.py#test_participant_helper_chooses_v2_and_legacy_defaults_stay_v1",
      "required": true
    },
    {
      "requirement_id": "XR5-044",
      "verification_type": "test_passes",
      "target": "discover:tests/test_xr_participant_lifecycle.py",
      "required": true
    },
    {
      "requirement_id": "XR5-045",
      "verification_type": "path_unchanged",
      "target": "tests/test_xr_gateway_protocol.py",
      "required": true,
      "reference": "3d071404066b6849c418d2b956b7f9f753851a9f"
    },
    {
      "requirement_id": "XR5-046",
      "verification_type": "test_passes",
      "target": "discover:tests/test_xr_gateway_protocol.py",
      "required": true
    },
    {
      "requirement_id": "XR5-047",
      "verification_type": "path_unchanged",
      "target": "tests/test_xr_gateway_host.py",
      "required": true,
      "reference": "3d071404066b6849c418d2b956b7f9f753851a9f"
    },
    {
      "requirement_id": "XR5-048",
      "verification_type": "test_passes",
      "target": "discover:tests/test_xr_gateway_host.py",
      "required": true
    },
    {
      "requirement_id": "XR5-049",
      "verification_type": "path_unchanged",
      "target": "tests/test_xr_gateway_session.py",
      "required": true,
      "reference": "3d071404066b6849c418d2b956b7f9f753851a9f"
    },
    {
      "requirement_id": "XR5-050",
      "verification_type": "test_passes",
      "target": "discover:tests/test_xr_gateway_session.py",
      "required": true
    },
    {
      "requirement_id": "XR5-051",
      "verification_type": "path_unchanged",
      "target": "tests/test_xr_gateway_dispatcher.py",
      "required": true,
      "reference": "3d071404066b6849c418d2b956b7f9f753851a9f"
    },
    {
      "requirement_id": "XR5-052",
      "verification_type": "test_passes",
      "target": "discover:tests/test_xr_gateway_dispatcher.py",
      "required": true
    },
    {
      "requirement_id": "XR5-053",
      "verification_type": "path_unchanged",
      "target": "tests/test_xr_gateway_wss.py",
      "required": true,
      "reference": "3d071404066b6849c418d2b956b7f9f753851a9f"
    },
    {
      "requirement_id": "XR5-054",
      "verification_type": "test_passes",
      "target": "discover:tests/test_xr_gateway_wss.py",
      "required": true
    },
    {
      "requirement_id": "XR5-055",
      "verification_type": "path_unchanged",
      "target": "tests/test_xr_gateway_lifecycle.py",
      "required": true,
      "reference": "3d071404066b6849c418d2b956b7f9f753851a9f"
    },
    {
      "requirement_id": "XR5-056",
      "verification_type": "test_passes",
      "target": "discover:tests/test_xr_gateway_lifecycle.py",
      "required": true
    },
    {
      "requirement_id": "XR5-057",
      "verification_type": "path_unchanged",
      "target": "AGENTS.md",
      "required": true,
      "reference": "3d071404066b6849c418d2b956b7f9f753851a9f"
    },
    {
      "requirement_id": "XR5-058",
      "verification_type": "path_unchanged",
      "target": "PROJECT_RULES.md",
      "required": true,
      "reference": "3d071404066b6849c418d2b956b7f9f753851a9f"
    },
    {
      "requirement_id": "XR5-059",
      "verification_type": "path_unchanged",
      "target": "docs/XR_WEBXR_GOVERNANCE.md",
      "required": true,
      "reference": "3d071404066b6849c418d2b956b7f9f753851a9f"
    },
    {
      "requirement_id": "XR5-060",
      "verification_type": "path_unchanged",
      "target": "exts",
      "required": true,
      "reference": "3d071404066b6849c418d2b956b7f9f753851a9f"
    },
    {
      "requirement_id": "XR5-061",
      "verification_type": "path_unchanged",
      "target": "scenarios",
      "required": true,
      "reference": "3d071404066b6849c418d2b956b7f9f753851a9f"
    },
    {
      "requirement_id": "XR5-062",
      "verification_type": "path_unchanged",
      "target": "conditions",
      "required": true,
      "reference": "3d071404066b6849c418d2b956b7f9f753851a9f"
    },
    {
      "requirement_id": "XR5-063",
      "verification_type": "path_unchanged",
      "target": "scenes",
      "required": true,
      "reference": "3d071404066b6849c418d2b956b7f9f753851a9f"
    },
    {
      "requirement_id": "XR5-064",
      "verification_type": "path_unchanged",
      "target": "apps",
      "required": true,
      "reference": "3d071404066b6849c418d2b956b7f9f753851a9f"
    },
    {
      "requirement_id": "XR5-065",
      "verification_type": "path_unchanged",
      "target": "tools/qa",
      "required": true,
      "reference": "3d071404066b6849c418d2b956b7f9f753851a9f"
    },
    {
      "requirement_id": "XR5-066",
      "verification_type": "path_unchanged",
      "target": "tools/launch_xr_gateway.py",
      "required": true,
      "reference": "3d071404066b6849c418d2b956b7f9f753851a9f"
    },
    {
      "requirement_id": "XR5-067",
      "verification_type": "path_unchanged",
      "target": "tools/launch_meta_xr_simulator.py",
      "required": true,
      "reference": "3d071404066b6849c418d2b956b7f9f753851a9f"
    },
    {
      "requirement_id": "XR5-068",
      "verification_type": "path_unchanged",
      "target": "clients/xr_gateway/tests/gateway.test.mjs",
      "required": true,
      "reference": "3d071404066b6849c418d2b956b7f9f753851a9f"
    },
    {
      "requirement_id": "XR5-069",
      "verification_type": "path_unchanged",
      "target": "docs/XR_PROTOCOL_GATEWAY.md",
      "required": true,
      "reference": "3d071404066b6849c418d2b956b7f9f753851a9f"
    },
    {
      "requirement_id": "XR5-070",
      "verification_type": "path_unchanged",
      "target": "docs/qa/evidence/TASK-0029",
      "required": true,
      "reference": "3d071404066b6849c418d2b956b7f9f753851a9f"
    },
    {
      "requirement_id": "XR5-071",
      "verification_type": "path_unchanged",
      "target": "docs/qa/evidence/TASK-0028",
      "required": true,
      "reference": "3d071404066b6849c418d2b956b7f9f753851a9f"
    },
    {
      "requirement_id": "XR5-072",
      "verification_type": "path_unchanged",
      "target": "docs/tasks/completed/TASK-0029-xr-task-04-protocol-gateway.md",
      "required": true,
      "reference": "3d071404066b6849c418d2b956b7f9f753851a9f"
    }
  ]
}
```

## 7. Research / Solution Design

**Research Agent status:** COMPLETE - RECOMMEND_DESIGN_REVIEW

### Current implementation relevant to task

Accepted Task4 baseline 3d071404066b6849c418d2b956b7f9f753851a9f already provides authenticated bounded WSS, immutable host catalog IDs, correlated commands, single editor-owned StudyService and post-update dispatch. Natural ScenarioManager COMPLETE can coexist with PlatformRuntime RUNNING. Existing prepare may partly mutate before a rejected load; no transactional rollback contract exists. Legacy v1 summaries expose operator runtime tokens unsuitable for participant use.

### Recommended solution

Pinned participant version2/subprotocol llmpda.xr.control.v2, default legacy1 unchanged. Exact safe participant dictionaries on every v2 result/error, shared projection/admission predicates, host-approved bounded catalog labels/optional descriptions and structured selection outcomes. Read only existing public service status/trial_status/preparation/artifact/context/backend/scene APIs. Keep strict existing prepare/start/reset/abort and the same lifecycle owner. Conservative LIVE_EXTERNAL v2 START denial is approved by current Root; no condition fallback/device-health inference. startAllowed expresses current admission, not guaranteed future I/O.

Authoritative design: docs/qa/evidence/TASK-0030/research/design-r1.md SHA256 c2422913f388bed60738b4f58c8c0a61195ba4f297c2f0d33b2f10e446e69df6. Source observations: docs/qa/evidence/TASK-0030/research/observations.json SHA256 223cfdbb40eeb1d2e17e73b6402c68651fa5ca8612484bf8dd22b3ad4781a1bc. Design bytes are preserved after Root freeze. Participant text restrictions apply to v2 catalog profile; legacy v1 accepted semantics stay unchanged.

### Alternatives considered

Rejected raw-state filtering, a second lifecycle/core mutation, implicit version downgrade, inferred device health, private manager inspection, transactional rollback invented at gateway, and copied prior-task QA approval. No new transport/vendor API is needed.

### Affected modules/files

Gateway host/protocol/session/dispatcher/wss/extension plus new participant.py; JS protocol/wss_transport plus participant_client.js; scoped credential helper and participant launcher; participant documentation; five new Python suites and participant JS suite. Exact approved paths/cases are in design-r1 and Root frozen authority. No scientific/core/governance/accepted apps, prior evidence, or existing Task4 test edits.

### Technical sources / API assumptions

Existing StudyService.status/trial_status/is_applied/active_scenario/warning_preparation_sources/preparation_status/prepared_warning/observe_readiness and existing lifecycle calls. Public immutable artifact copy/digest verification. Local source hashes and baseline comparison are recorded in observations.json. No new external API assumption; accepted Kit110.3/websockets12/post-update architecture remains.

### Risks and assumptions

Partial load can retain an applied old/partial world: clear selected binding and readiness, return safe load_failed, do not rollback. Terminal facts use authoritative trial token/logger activity as well as runtime. Context and artifact changes invalidate readiness; no clock/position-driven revision churn. All network-worker errors use owner-thread cached safe views. Version/subprotocol/session cannot mix or downgrade. Keep wire2048/payload1024/depth3/catalog2-per-page/all authentication/resource bounds.

### Required automated tests

Five exact suites: test_xr_participant_projection.py, test_xr_participant_selection.py, test_xr_participant_protocol.py, test_xr_participant_transport.py, test_xr_participant_lifecycle.py; twenty exact cases are specified in frozen design-r1. Add clients/xr_gateway/tests/participant.test.mjs. Retain unchanged legacy Python/JS tests and four release-blocking commands. New Task30 independently frozen Pre-QA authority controls delegation; Task29 anchors are not Task30 authority.

### Required Omniverse/runtime tests

Fresh verified TLS production-JS participant client into native same-owner Kit service, exact safe fields for all reply families, catalog/selection/repeat/unknown/path/invalid-state/load-failure/readiness/context/artifact/permission/terminal/START/RESET/ABORT behavior and relevant security/shutdown/reconnect regression. Current Root explicitly admits unchanged early_tor_fixture SHA2564995f0847781c07cb4df471c636c973df63aba05ba09ada45dc8aa5ae3fd93a2 and fixed visual Condition SHA2566bc38a3f67e337cd6a0f1cf726d154170497a4d1b01e42f969e8227833a7cb94 with fresh synthetic context; natural TOR3/end+8, bounded20sim/120wall/3000updates. Invalid local bundle is failure-test input only, never new study execution. Honest Node scope, no browser/headset/media qualification or TLS bypass. No prior PASS/waiver inherited.

### Edge cases

Permission-limited ready vs startAllowed, natural COMPLETE/runtimeRUNNING, reset-applied-world/no selection, partial prepare failure, repeat fresh/stale revision, LIVE_EXTERNAL conservative denial, unknown tokens/missing reads, stage/service/context loss, closing receipt then disconnected client, Unicode byte/control/path limits and optional-description omission.

### Research handoff

RECOMMEND_DESIGN_REVIEW. Root has approved/frozen r1 and dispatched Implementation; Research does not alter that decision or selfdispatch. No Research production edits, native launch or QA cycle occurred for Task30. No unresolved implementation API blocker within approved conservative scope.

### Repair1 Research continuation - native shutdown UNKNOWN

Read-only installed/public API investigation and exactly one Root-approved bounded diagnostic are complete. Report: docs/qa/evidence/TASK-0030/research/repair_1/report.md SHA256e37a94f05e7a4ef19f22eae01ce6bec540f6fcf7e36846602302b51e1eb69471; diagnostic_results.json SHA256f0927636e8cc9b45a2a63e32f67bd47d70485eb0c64a0bb1d8e0db8c34166fb5. Original QA0 remains FAIL/UNKNOWN; prior Task4 evidence unchanged.

Exact supported public readiness barrier: valid viewport.utility2.1 get_active_viewport(''), then asyncio.wait_for(UsdContext.next_frame_async(viewport=viewport,n_frames=2),timeout=30), installed omni.usd1.18 actual NEW_FRAME observer. Request profile disable is not a renderer fence; current autoStart=false/XRinactive needs no speculative disable. Native log suggests renderer startup/early quit race, not proven candidate cause. Public docs/installed path digests and frozen probe plan retained in repair_1.

One probe smoke_b4630a8109f4478e9a5cc93a53181cba returned both render barriers (8.516s and0.047s), XRfalse/displayfalse, naturalexit1/no busyTaskGroup, XR frame warning still present. Research made a helper relocation error: unchanged five-parent JS import in a six-parent evidence location caused ERR_MODULE_NOT_FOUND before verifiedTLS and remaining lifecycle smoke. Diagnostic completeness is QA_TEST_ERROR; not a successful repair/QA verdict. Frozen erroneous helpers/raw evidence preserved, no retry. All19source/USD hashes unchanged; no owned Kit/children/endpoints remain, credentials removed, no forced termination.

RECOMMEND_DESIGN_REVIEW: smallest scope new independent QA helpers with correct preflighted production JS import plus two actual frame barriers; no production/settings/core/vendor edits. Retain original14smoke checks/all tiers, actual naturalexit0/no assertions/owned cleanup required. Stage identity and timeout receipts must be recorded; no fixed sleep/quiescence claim or weakening gate. Root controls any fresh QA/routing within repair1/3. Frozen r1/authority/section8 unaffected.

## 8. Orchestrator design decision

**Decision:** APPROVED
**Approved design revision:** TASK-0030-XR5-R1 / research/design-r1.md
**Acceptance criteria frozen:** YES

Pinned participant v2 on the accepted transport; legacy v1 explicit compatibility profile unchanged. Minimal exact status/result/error dictionaries, host-approved bounded text, shared admission predicates and existing prepare/start/reset/abort only. Core/Task4 evidence/protected behavior remain unchanged. LIVE_EXTERNAL participant START conservatively unavailable; do not infer device health. Current startAllowed means supported public gateway admission, not guaranteed future I/O. No default profile downgrade or raw state on v2.

Root expressly admits the unchanged existing diagnostic early_tor_fixture.json SHA2564995f0847781c07cb4df471c636c973df63aba05ba09ada45dc8aa5ae3fd93a2 and fixed_visual_only Condition SHA2566bc38a3f67e337cd6a0f1cf726d154170497a4d1b01e42f969e8227833a7cb94 for fresh Task5 native completion/reset/HMI regression, using new synthetic context. No saved definition edit, forced TOR/end, prior task waiver or prior PASS inheritance. Node production participant/client modules over verified TLS into native Kit are admitted as control-channel round-trip evidence, explicitly not browser/headset/media validation. Native invalid local bundle for load rejection is QA input only, never an executed new study. QA must retain exact bounded helpers and current-task input/authority receipts.

Fresh independent four-tier CLASS_C QA required: all repository/JS checks, native smoke, all participant response/privacy/catalog/selection/repeat/loadfailure/terminal/permission/action cases, relevant existing simulator and WSS security/resource/lifecycle regression including live Kit sentinel and three reconnect/re-enable/shutdown cycles. InitialQA0 then at most3 repairs. Only PRE_QA_READY permits delegation. Task5 never merges before manual acceptance.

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

### Implementation handoff — approved r1 completed

**Implementation Agent status: READY_FOR_PRE_QA.** This appended record supersedes the pending placeholders above; independent Pre-QA and Omniverse QA remain pending. Baseline HEAD remains `3d071404066b6849c418d2b956b7f9f753851a9f`; no commit/push/merge or native QA verdict.

Implemented all 19 approved source paths exactly as enumerated and hashed in [implementation/report.md](../../qa/evidence/TASK-0030/implementation/report.md) and [checkpoint-after-02.json](../../qa/evidence/TASK-0030/implementation/checkpoint-after-02.json): six existing gateway modules plus new participant projection; Python/JS pinned v2 schemas and transport; participant client and JS cases; credential helper and participant launcher; participant documentation and all five new Python suites. Existing Task4 test files and evidence remain unchanged.

The safe immutable owner-thread projection and shared command predicates handle native completion, preparation/artifact/context/permission freshness, repeat selection and partial load failure. First local preparation may fill initially empty public identity without retiring the selected binding/session; it revises cached observation and rejects stale queued work. V2 LIVE_EXTERNAL START is denied conservatively. Legacy v1 defaults/shapes remain. Consumer callback failures cannot interrupt cleanup. Catalog punctuation correction preserves ordinary approved `Notice: demo` and `Demo:example`, with strict Python/JS parity for obvious URI, drive, control, scalar and byte restrictions.

Final command results (all exit 0; raw logs under `docs/qa/evidence/TASK-0030/implementation/`):

- Participant focused discover: **20 tests PASS**, `focused-06.log`, 3.063s; all 20 frozen names across five suites.
- Unchanged legacy gateway focused discover: **23 tests PASS**, `legacy-01.log`, additionally included in final full run.
- `node --test clients/xr_gateway/tests/gateway.test.mjs clients/xr_gateway/tests/participant.test.mjs`: **11 tests PASS**, `javascript-03.log` (five legacy, six participant).
- `python tools/validate_project.py`: PASS, `validate_project-02.log`.
- `python tools/validate_usd_paths.py scenes/highway_v4_physics.usda`: PASS, `validate_usd_paths-02.log`.
- `python -m unittest discover -s tests -v`: **433 tests PASS**, 42.941s, `unittest_full-02.log`.
- `python tools/build_extension.py`: PASS, `build_extension-02.log`.

The final before/after checkpoints match all 19 source SHA-256/byte entries. Final checkpoint file SHA-256: `01907d44a1de5a854fb066536caa5ea2b1f97d7e22cb341bec018319864c3268`. Exact commands/exits/timing are in `required-results-02.json`; machine handoff is `handoff.json`. No source edits overlapped the final validation run. Earlier implementation test failures and the earlier full passing run are retained, not replaced. Tracked source scope contains only approved modified paths plus preexisting `.gitignore`; unrelated dirty/untracked Task2 files were not edited. No frozen authority modification, no scientific/core change, no design blocker.

`READY_FOR_PRE_QA: YES`; `READY_FOR_QA: NO` until the Orchestrator's independently anchored gate returns `PRE_QA_READY`.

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

### Initial independent QA cycle 0 — 2026-10-07

**Overall verdict: FAIL. Recommended classification: UNKNOWN.** Independent external read-only authority with Root-supplied digest passes72 obligations; implementation checkpoint file SHA and19 source hashes match before/after. Fresh Tier1 fourcommands/433Python/11JS PASS. Evidence: `docs/qa/evidence/TASK-0030/qa_cycle_0/report.md`, verdict.json and full raw logs.

Tier2 run `smoke_694fc85493674a28935233f46da67d92` passes scene/ego, native same editor-owned service, production ParticipantClientv2 verifiedTLS hello/exact safe status, localprepare/start/reset, workers0/subscriptionNone/borrowedservicealive and unsaved stage closure. After APP.post_quit(0), native Kit emits carb TaskingUtils.h367 `Destroying busy TaskGroup!` at05:23:24Z (~7.695s), preceded by XR frame-scheduled-during-shutdown warning, and remains alive>50s. Requested exit0 is not natural exit success. Cause/candidate relationship unestablished; no speculative production/vendor/core repair.

Stop at first failed Tier2. Required full participant projection/catalog/selection/repeat/loadfailure/terminal/freshness/permissions, full nativebaseline, security/sentinel/threecycles/confidence are NOT_EXECUTED. Only Node control-channel smoke is claimed; browser/headset/media NOT_EXECUTED. No prior-task PASS or waiver reused.

Identity-checked cleanup terminated only owned Kit33088, telemetry17772 and pinnedruntimePython12068 after exact executable/CreationDate checks. Finalownedprocesses/listeners empty, externalcredentialsremoved, sourceUSD/19candidatefiles unchanged. Prior evidence preserved; no further runtime or productionrepair/commit/push/merge byQA. Root owns routing/counter; recommend bounded Research diagnosis of native shutdown failure.

### Independent repair QA cycle 1 — 2026-10-07

**Overall verdict: FAIL — TEST_ERROR / required coverage incomplete.** Fresh externalanchor gate72/source19 and Tier1fourcommands/433Python/11JS PASS. Exact failedsmoke `smoke_bf67c1119fcb4fed86ab16c9469936c0` passes original14 plus approvedactualrenderbarriers8.421s/0.047s, same stage/inactiveXR, preflightedproductionimport, naturalexit0 and no nativeassertion. Researchpartialprobe is not reused. Originalnativecause remains UNKNOWN; no comprehensivequiescence claim.

Tier3 `feature_5ad5691ac9da4cdfa86ca1c85b07ae47` stops at initial no-service status: hello succeeds; gateway returns correlated error unauthorized with exact safe view connectedtrue/allworld-actionflagsfalse/selectednull/reasonunavailable. Privacy/schema canaries pass. QA incorrectly awaited successful status Promise although no-service policy is default-empty and frozencriterion requires safe unavailable flags, not success-only. No productregression established. Recommend future Root-authorized QA-helper correction to check explicit structured denial/view before existingowner binding/reconnect; do not alter production or weaken remaininggates.

Remainingfullparticipant/selection/loadfailure/terminal/freshness/permission/nativebaseline and Tier4security/sentinel/threecycles/confidence NOT_EXECUTED. Smoke/feature naturalexits0/1; no nativeTaskGroupassertion/forcedtermination; stagesclosedunsaved, gatewayresourcesreleased, ownedprocesses/listenersabsent, credentialsremoved, sourceUSD/19filesunchanged. Evidence `docs/qa/evidence/TASK-0030/qa_cycle_1/report.md`, verdict.json and preserved fullrawlogs. No more native tests incycle1, no oldevidence/sourceedit; Root owns routing/counter.

### Independent repair QA cycle 2 — 2026-10-07

**Overall verdict: PASS.** Fresh independently anchored72-obligation gate,19source checkpoint before/after, fourrequiredcommands/433Python/11JS and allnative tiers/confidence pass. Evidence `docs/qa/evidence/TASK-0030/qa_cycle_2/report.md`, verdict.json, runtime_summary.json, final_cleanup.json and preserved fullrawlogs. No earlieroverallPASS or waiver reused.

Original14smoke+2boundedpublicrenderbarriers pass naturalexit0/noassertion. Exact cycle1 no-service case now requires correlated unauthorized error with exact unavailable safe view, revision0 andmatchingclientview. Feature run captures63 exactsafe/privacychecked v2 responses and passes catalog optionaldescription, existingselection/unknown/path/no-mutation/repeatonce/stale/loadfailure, initialidentitypreparation, context/source/LIVE/permission freshness and allSTART/RESET/ABORT/closing semantics. Actual visual/control schedulerTOR3.0->complete11.015505/11.002372s establishes completedtrue while runtimeRUNNING, strictreselection/STARTdenial, actualfrozenHMI/backend/nodisplaycontrol, exactresetafter3updates/transforms/perception/HMI and no-overwritecomplete/reset/abortlogs. BEFORE/DURING/AFTER independently viewed.

Tier4 native33securitycases pass including v2legacy/mixed/enveloperejection, auth/replay/size/depth/rate/queue/TTL/slow/idle/preTLSbounds; workersmax2/inputqueue32/outputqueue1. LiveKit sentinel two positivecontrols/zeroWSSnetworkdispatch. Three actual reconnect/disable-enablecycles, activeHMIreset, localreset/reprepare staleness, stage loss/replacement editorowner, desktopusability and finalfreshSTART/RESET confidence pass. Current m8 lead_brake6.029717s, minTTC716.05s through8.025448s remainsineligible; noforcedscience. Independent offline realHost/Dispatcher START-exception redaction probe passes with explicitservicedouble provenance; Root confirms no private native IOfault injection required byscope.

Allthree native runs naturalexit0, no nativeassertion/forcedtermination, ownedprocesses/listenersabsent, credentialsremoved, stagesclosedunsaved, sourceUSD/all19candidatefiles unchanged. Realgrant absent from64adversarialtextartifacts. No requiredcurrent-taskcase remainsunexecuted. Browser/headset/media explicitlyNOT_EXECUTED underapprovedNodealternative; no stockCloudXRrelay qualification. No source/science/old-evidence edits or commit/push/merge byQA; Rootowns packaging/manualacceptance and counter2/3.

## 11. Orchestrator routing decision

**Route:** Cycle2 QA PASS -> Root packaging/feature-branch commit and push -> researcher manual acceptance. Earlier routing remains recorded below.

**QA-triggered repair/retry cycles used:** 2 / 3

**Retry circuit breaker:** OPEN

Reason/evidence:

...

Count the initial QA failure as zero. Increment once when dispatching the first specialist for each
QA-triggered rework; all Research/Implementation/QA handoffs within that rework are one cycle. If cycle 3
also ends in QA FAIL, set status to `HUMAN_REVIEW_REQUIRED`, set the breaker to `TRIPPED`, stop automatic
specialist dispatches, and wait for researcher direction.

## 12. Researcher handoff

**Ready for researcher:** YES — independent cycle2 PASS; manual acceptance pending.

Release-candidate artifact:

`codex/xr-task-05-status-scenario-selection`; [review handoff](../../qa/evidence/TASK-0030/orchestrator/release_handoff.md), [independent QA report](../../qa/evidence/TASK-0030/qa_cycle_2/report.md). Exact19-file checkpoint and file table remain in implementation evidence. No version/tag or Task5 merge before acceptance.

Manual acceptance steps:

1. Review branch/source/QA records and provision private authenticated TLS/WSS v2 configuration with locally approved catalog.
2. Launch the accepted Kit profile using the participant launcher, create the normal editor-owned service, and connect the production ParticipantClient.
3. Check minimal status/catalog, approved selection, local preparation, START/completion/RESET/ABORT and safe unknown/path/repeat rejection.
4. Verify reconnect/resource ownership and intended browser/headset/media behavior separately; follow the detailed review handoff.
5. Explicitly accept or reject Task5; do not merge until accepted.

## 13. Researcher decision

`USER_ACCEPTED`

Notes:

...

## 14. Orchestrator Pre-QA and initial QA authorization

Implementation handoff verified: final19 source hashes match checkpoint-after-02.json SHA25601907d44a1de5a854fb066536caa5ea2b1f97d7e22cb341bec018319864c3268. Final20 focused/23 legacy/11 JS/433 full tests and allfourcommands pass. Research design and frozen obligations remain unchanged; protected4555 files, accepted source outside approvedscope and branchrefs preserved.

Root initial frozen gate pre_qa_initial.json was PRE_QA_NOT_READY only XR5-040/054 because the sandbox denied stat/read of the installed public pinned NVIDIA pip_prebundle (WinError5), not a candidate failure. Raw diagnosis retained; Implementation informed, no source repair or QA cycle consumed. The same72 obligations, exact externalread-onlyanchor and independentlyheld expectedcanonicalSHA2562f468625d90d428190e043a040d6a6ef36cbc293c56066ab0e7beaab0ddf1eb1 were rerun with narrowly authorized installed-runtime access: pre_qa_initial_authorized_runtime.json is PRE_QA_READY, all72 PASS. Root preservation and complete source scope audit is pre_qa_preservation.json, PASS.

Authorize independent Omniverse QA initialcycle0 only on this unchanged19-file candidate, approveddesign-r1 and orchestrator/qa_scope.json. Allapplicablefourtiers required; no prior PASS/waiver substitution. QA owns tests and evidence only, no production repair. InitialQA0 and repairs0/3; Task5 merge/manualacceptance remain pending.

## 15. Initial QA failure and repair cycle1 Research routing

Independent initialcycle0 FAIL confirmed by qa_cycle_0/report.md and verdict.json. Tier1 and72 independentPreQA passed; all14 native smoke operational assertions passed (v2 verifiedTLS/safe fields/sharedservice/locallifecycle/ownedgateway teardown/stageclose), then carb TaskingUtils.h367 asserted Destroying busy TaskGroup after XR rendering-in-shutdown warning. Kit33088 did not exit naturally. QA identity-checked onlyownedKit/telemetry/Python, removed ownedcredentials/listener, retained logs; all19 sourcehashes/originalUSD unchanged. Tiers3/4 remain NOT_EXECUTED, no PASS readiness claim.

Root classification UNKNOWN requiring API/lifecycle investigation. Increment repair counter once to1/3 when dispatching Research; all subsequent Research/Implementation/QA handoffs in this rework share cycle1. Protected4555 artifacts/acceptedrefs remain unchanged (qa_cycle_0_preservation.json). No accepted Task4 evidence is reinterpreted; this is a fresh Task5 shutdown failure.

Research may investigate exact supported public native shutdown/viewing contracts and smallest candidate/test-harness correction. No production edit/vendor patch/private API/config weakening, no ignoring assertions or reducing required shutdown gate. Read concise failure evidence and current helper tail; return bounded supported design before native exploration or implementation. Do not silently modify frozen r1/PreQAauthority or oldQA files. QA helpers may be corrected only with Root-reviewed current-cycle evidence and unchanged acceptance criteria. Root reruns frozenPreQA before independentcycle1 QA. Max3 repairs, no Task5 merge.
## 16. Repair1 bounded public render-barrier investigation approval

Root approves exactlyone Research helper-only nativeprobe, not independentQA or a PASS substitution. Exact supported public candidate API: viewport=omni.kit.viewport.utility.get_active_viewport(''); requirevalidviewport; awaitasyncio.wait_for(omni.usd.get_context().next_frame_async(viewport=viewport,n_frames=2),timeout=30), aftersceneopen and again afterstop/reset while stageopen, then originalstageclose/post_quit. Observe actualStageRendering NEW_FRAME completion; do not equate it to comprehensivevendorTaskGroupquiescence. RecordinactiveXR flags; no disable/settings change.

Freezewrittenplan/helper/inputs/19-source hashes beforelaunch; retain exactinstalledAPI andprimaryNVIDIAdoc references. Useoriginalapp/scenario/verifiedTLS/14smoke operations, uniqueownedcredentials and outputTASK0030/research/repair_1 only. Totalprocessdeadline240s, perbarrier30s; identitychecked onlyownedcleanup ifneeded. Naturalexit0/zeroassert required, oneprobe only/no unapproved retry. Production/core/science/vendorcode/evidence/anchor remain unchanged. Counter1/3; Research returnsdiagnosis andRootroutesindependentQA afterfreshPreQA.
## 17. Repair1 independent QA routing after supported helper review

Research report repair_1/report.md SHA256e37a94f05e7a4ef19f22eae01ce6bec540f6fcf7e36846602302b51e1eb69471 retained. Original native assertion cause remains UNKNOWN; installed renderer startup and earlyquit ordering is a hypothesis. Singleapprovedprobe observed actualrender waits8.516s/0.047s and naturalexit1 withoutassertion, but relocatedJS import failed beforeWSS/lifecycle checks. This avoidableResearch QA_TEST_ERROR does not validate original14smoke or qualify as PASS. Frozenerroneoushelper/probe/result/cleanup evidence remains immutable; no secondResearchlaunch. All19source/USD remain unchanged.

Root approves only fresh independentcycle1 QA helper/harness improvement using exactsupported publicNEW_FRAME barrier from section16, validviewport/same-stage checks and correctedpreflightedproductionmodule import. Retain original14smoke and allremainingtiers, bounded30sbarriers/240sprocess, no rendering/fastShutdown/parallelStartup/profile settings change, suppressedassertion or comprehensiveTaskGroupdrain claim. No productionrepair/Implementation dispatch needed. Naturalexit0/zeroassertions/completeownedcleanup remain blocking.

Root reran frozen72PreQA on unchangedsource with originalindependentanchor/digest: pre_qa_repair_1.json PRE_QA_READY72/72. repair_1_preservation.json PASS4555protectedfiles/acceptedsource/ref/scope. Authorize independentQAcycle1 now; counterstill1/3, not2. Failedsmoke first afterfreshofflinechecks, then requiredremainingfeature/fullnative/security/lifecycle/confidence; previouspartialsmoke/Researchprobe cannotreplace any gate. Sourcecheckpoint01907d44... and allacceptancecriteria unchanged. NoTask5merge/manualacceptance.

## 18. Repair cycle2 QA-helper correction routing

Cycle1 independent verdict FAIL confirmed in qa_cycle_1/report.md and verdict.json; classification TEST_ERROR. Fresh72 gate,19-source checkpoint,433 Python/11 JS and original14 smoke plus two bounded public frame barriers PASS, natural smoke exit0. Tier3 feature_5ad5691ac9da4cdfa86ca1c85b07ae47 stopped at a QA success-only assumption for no-service status. Actual exact v2 structured error code unauthorized, reason unavailable, connected true, all seven world/action flags false and selected_id null is consistent with initial empty policy; privacy inspection passed. Native feature exit1 reflects QA assertion, no native shutdown assertion. Remaining feature/regression/adversarial coverage is incomplete, not waived. Cleanup/source/scene unchanged, no forced termination.

Root routes TEST_ERROR directly to QA, no Research/Implementation or production correction justified. Increment once to2/3 for this QA-triggered rework. Preserve all cycle0/1 and Research evidence. Only new cycle2 helpers may correct the initial expectation to explicitly verify the exact error receipt/safe unavailable view and then bind/reconnect. Review remaining receipt/state assumptions against pinned public code before launch, preflight production imports, freeze helpers/inputs/checkpoints. Original acceptance criteria and full remaining coverage unchanged; no arbitrary-error acceptance or synthetic product mutations. Rerun original independently anchored Pre-QA before native QA admission. Original bounded public render barriers and natural-exit/zero-assertion/cleanup gates remain required. No Task5 commit/push/release until independent overall PASS; no merge until manual acceptance.

Root fresh pre_qa_repair_2.json is PRE_QA_READY, all72 obligations PASS with the original external read-only anchor and independently held canonical digest2f468625d90d428190e043a040d6a6ef36cbc293c56066ab0e7beaab0ddf1eb1. repair_2_preservation.json confirms4555 protected artifacts,19-file approved scope and accepted refs preserved. Authorize fresh independent cycle2 QA on unchanged checkpoint01907d44a1de5a854fb066536caa5ea2b1f97d7e22cb341bec018319864c3268, full original qa_scope.json. Counter2/3; exact failed no-service feature first after admission/required tiers, remaining required regression/security/lifecycle and confidence coverage still mandatory. No inherited overall PASS.

Cycle2 coverage provenance clarification before verdict: native successful START and readiness/context/permission/stale rejection are required and exercised. Underlying post-admission START exception redaction may be verified by an independent QA-only offline real Host/Dispatcher fixture, with unit provenance explicitly reported; no private native fault patch allowed. AC7 native projection/catalog/selection/repeat/load failure/current-state and relevant lifecycle/security requirements remain unchanged. This is planned coverage completion in cycle2, not a new repair or a claim of native I/O exception injection. Native logging/no-overwrite, zero forbidden network sentinel events with positive controls, exact reset, source integrity and complete natural-exit cleanup still require objective evidence before overall PASS.

## 19. Orchestrator release-candidate review

Independent cycle2 QA PASS confirmed by report SHA256247c3af7fd04a2ff965db3c7fab847566e870a2a7e6848af9b1d729d93d17e7b and verdict SHA256406259ce139005f7eb5e42b5a189666c988394c1e9458214353ca707f476f84c. Allfourtiers/confidence PASS, fresh72gate/433Python/11JS;63 safe participant replies/33 native security cases/three lifecycle cycles/two sentinel positive controls/zero forbidden network events. Allthree native processes exited naturally0; source19/USD unchanged and owned cleanup complete. Offline START-exception provenance and browser/headset/media NOT_EXECUTED are explicit. Previous failed cycles and Research findings preserved; no production repair during QA.

Root qa_cycle_2_preservation.json PASS4555 protected artifacts/acceptedrefs/exactsource scope. State QA_PASSED -> READY_FOR_USER; counter2/3, breaker OPEN, no further repair needed. Review handoff records architecture, exact changed files/hashes, tests/evidence, limitations and manual steps. Commit/push only this feature branch's19 source paths plus Task5 manifest/eligible evidence after final staging/source audit; never include preexisting .gitignore/unaccepted Task2/credentials/runtime participant data. Preserve raw ignored logs on disk. No Task5 merge or tag; researcher decision pending. AC1–7 satisfied by QA; AC8 preservation verified and Git packaging recorded by the branch history.

Post-QA packaging exception: Root authorizes one additional Git metadata file, .gitattributes, with append-only -text rules limited exactly to the19 QA-approved source paths, current Task5 manifest and TASK0030 evidence subtree. Existing global/accepted Task3 rules remain byte-preserved. This follows the accepted Task3 byte-preservation precedent: ordinary Git normalization would change CRLF JSON/receipt bytes and JS/PS1 checkout bytes despite unchanged product semantics. No source, QA finding, frozen obligation/tuple/digest or protected artifact is rewritten. Preserve the original strict19 scope audit and disclose this sole packaging exception separately, with independent QA metadata review, fresh original72PreQA and exact staged-blob/raw-file hash audit. Final changed scope is19 source paths plus this Git metadata and Task5 records; no wider permission is inferred.

Fresh original pre_qa_packaging.json PASS72. final_package_byte_audit.json verifies all339 then-staged blobs exactly equal raw working bytes, protected4555/acceptedrefs and original attributes prefix intact. Source-only staged diff --check PASS. Full metadata diff --check retains frozen QA-helper trailing EOF blank lines and intentional Markdown hard breaks; these are preserved evidence bytes, not production source faults. Initial regular-add index normalization mismatch and supported scoped --renormalize correction are recorded in byte_audit_initial_failure.json; no working source bytes, tests, verdict or repair count changed. Independent QA packaging metadata receipt will be included alongside these Root audits before the branch commit.

Independent packaging metadata audit PASS: qa_cycle_2/packaging_metadata_audit.json SHA2567f258ea20425edaaa0c6a01377d669b3de94132690b97e9e45284c1f8f48881e. Exact21 appended rules equal19 sources plus currentmanifest/evidence subtree; original accepted attribute prefix unchanged, all19 source/six final QA receipts and339 audited staged originals verified. Only pending Root administrative manifest append required restaging. Root final byte audit/restage precedes commit/push. No runtime rerun or new repair; independent overall QA PASS remains unchanged. Task5 manual acceptance remains PENDING and xr-integration stays3d07140.

## 20. Explicit researcher acceptance — 2026-10-07

Researcher states: ‘I have not manually inspected everything but I do explicitly authorize this task as manully accepted.’ Root records this explicit Task5 acceptance of source2489e40 without claiming complete manual inspection or additional browser/headset/media validation. Original manifest bytes are preserved in orchestrator/manual_acceptance_20261007/manifest_before_acceptance.md; all prior QA/evidence/source bytes and history remain unchanged. This acceptance authorizes Task5 advancement to xr-integration as the baseline for requested XR Integration Task6. It does not accept Task6, Task2, future work or new scientific semantics. Earlier pending-acceptance statements are historical; this dated owner decision supersedes them only.
