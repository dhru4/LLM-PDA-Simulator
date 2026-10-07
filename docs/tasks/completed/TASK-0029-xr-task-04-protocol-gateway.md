# TASK-0029 - XR Integration Task 4: protocol and Omniverse gateway

**Status:** USER_ACCEPTED  
**Created:** 2026-10-06  
**Owner:** Orchestrator  
**Baseline version:** v0.8.0; accepted XR integration `d46d3e423fb54dc0b7797fe568b2e9f3a7eabcdb`

## 1. Researcher request

This is XR Integration Task 4, not main-project Task 4. Preserve all XR Task 3 evidence, QA reports, acceptance results, runtime notes, and branch history without modification or reinterpretation. Create `codex/xr-task-04-protocol-gateway` from the latest accepted `xr-integration`, never main. Do not merge before manual acceptance.

Build a secure, versioned XR/WebXR-to-Omniverse communication boundary using the existing XR application and simulator architecture. Separate protocol/transport from business logic. Bound the envelope with protocol version, message type, client/session ID, request ID where needed, increasing sequence, bounded payload, and optional timestamp. Support hello/connect, simulator status, scenario/demo catalog, scenario selection, START, RESET, ABORT, and command result/error. No research gaze transport. Explicitly allowlist versions/types/commands, reject malformed/oversized input, and forbid arbitrary Python, method names, filesystem paths, or USD paths. Use the supported existing XR/WebRTC/Kit application-data mechanism. Validate before a narrow internal API; raw network input must never manipulate USD or invoke ScenarioManager. Prevent duplicate subscriptions across reconnect. Add focused validation/bounds/invalid-input/sequencing/reconnect tests. Run implementation, initial independent QA, up to three automatic repair cycles, ending PASS or HUMAN_REVIEW_REQUIRED; initial QA counts zero. On PASS report changed files/tests, commit/push Task 4 branch, stop for manual acceptance. On terminal FAIL stop/report. Never merge without acceptance.

## 2. Purpose / user value

Provide a bounded frontend command boundary while Omniverse retains authoritative lifecycle, scientific behavior, and actual command outcomes.

## 3. Classification and scope

**task_class:** `CLASS_C`  
**classification_rationale:** New network command and versioned schema boundary reaches existing simulator lifecycle; requires deeper security/lifecycle review and native QA.  
**allow_list_pattern_id:** `N/A`  
**allow_list_pattern_version:** `N/A`  
**affected_domains:** Additive XR protocol, transport adapter, narrow host lifecycle facade, focused tests, documentation, Task 4 evidence.  
**protected_domains:** XR Task 3 and Task 2 source/evidence/history; governance; USD/physics/traffic/perception/Scenario/Condition/TOR/HMI/LLM/logger semantics and participant data; desktop usability.  
**expected_file_scope:** PENDING Research; new XR gateway extension/protocol tests/docs and minimal XR-only application wiring. Existing streaming code is discovery input only until accepted baseline is resolved.  
**known_pattern_reused:** None

### In scope

- Strict versioned protocol, bounded transport handoff, validated allowlisted host commands and authoritative responses.
- Connection/session/sequence ownership, replay rejection, reset/reconnect invalidation, bounded work, cleanup.
- Native application-data validation with applicable regression and adversarial tests.

### Out of scope

- Research gaze, participant UI wording, independent trial lifecycle, arbitrary remote code/paths/methods, scientific changes.
- Reopening/reinterpreting Task 2 or Task 3, changing governance/vendor code/global runtime settings, merging/tagging before acceptance.

## 4. Protected baseline behavior

- Reuse StudyService / PlatformRuntime lifecycle and its existing preparation/readiness/authority gates.
- Preserve source USD, real PhysX ego, deterministic kinematic traffic, read-only perception, existing Condition/HMI/decision/logging semantics.
- Preserve all pre-existing dirty/untracked work. Never stage unrelated files.
- Preserve XR Task 3 evidence and branch refs. New evidence lives only under `docs/qa/evidence/TASK-0029/`.

## 5. Researcher-controlled decisions

Baseline decision required: fetched `origin/xr-integration` and local `xr-integration` both resolve to `663bc46017d6ddff83acb283a8615e2e9c90b546` (accepted Task 1). Current `codex/xr-task-03-meta-xr-simulator` is `1afcf11559b4b8cf8c8ec78ba8fbfc93e5a23e83`, with Task 3 QA_PASSED but pending manual acceptance. Task 4 must not implicitly accept/merge Task 3 or branch from it. Orchestrator asked the researcher whether to wait for accepted integration or explicitly use current accepted Task 1 baseline. Read-only research may proceed; branch creation/implementation remain pending.

## 6. Acceptance criteria

- [ ] AC-1 Correct Task 4 branch descends from researcher-confirmed accepted xr-integration, no main baseline or unauthorized merge.
- [ ] AC-2 All earlier XR evidence/source/history and unrelated changes preserved exactly.
- [ ] AC-3 Strict allowlisted envelope supports required messages with bounded bytes/payload/types/IDs/sequence and optional timestamp.
- [ ] AC-4 Unknown versions/types/commands, malformed/oversized/replayed/stale/unauthorized inputs reject before any host mutation.
- [ ] AC-5 Supported XR/WebRTC/Kit application-data adapter verified against actual installed/runtime API, separated from simulator logic.
- [ ] AC-6 Narrow validated host API reuses StudyService/PlatformRuntime; no raw network USD/ScenarioManager, dynamic method/code/path dispatch.
- [ ] AC-7 Connect/disconnect/reconnect/reset/shutdown release or invalidate owned state without duplicate subscriptions or stale commands; work/queues bounded.
- [ ] AC-8 Required focused unit tests and four normal repository validation/build commands pass.
- [ ] AC-9 Independent native/runtime QA executes applicable lifecycle/transport/adversarial/regression requirements and issues PASS.
- [ ] AC-10 On PASS commit/push only scoped Task 4 artifacts; stop for manual acceptance, no merge/tag. Initial QA counts zero; maximum three repair cycles, preserve all failures.

### Frozen Pre-QA obligations

**pre_qa_schema:** `llm_pda_pre_qa_v1`  
**pre_qa_obligations_frozen:** YES  
**pre_qa_freeze_authority:** Orchestrator; owner-approved WSS architecture; design r3  
**pre_qa_task_revision:** `TASK-0029-WSS-R3`  
**pre_qa_source_commit:** `d46d3e423fb54dc0b7797fe568b2e9f3a7eabcdb`  
**pre_qa_researcher_approval_reference:** `TASK29-OWNER-EXPLICIT-WSS-20261006`  
**pre_qa_obligation_digest:** `5c714d5ac4a5fd1818d57377e85f94923fb0c78daf5c5c39cf14604e93909184`

Approved read-only anchor: `C:/Users/Dhru/.codex/visualizations/2026/10/07/01a11432-1596-7fc2-a2e5-e6fe562ebbaa/task29-wss-r3-preqa-anchor.json`. Expected canonical SHA-256 supplied independently by Orchestrator handoff; candidate must not generate/update authority. Prior unfrozen placeholder preserved in wss_resumption_20261006/manifest_before_wss.md.

```json
{
  "schema": "llm_pda_pre_qa_v1",
  "task_id": "TASK-0029",
  "obligations": [
    {
      "requirement_id": "XR4-001",
      "description": "Approved WSS artifact exists",
      "verification_type": "file_exists",
      "target": "app_exts/llmpda.xr.gateway/config/extension.toml",
      "required": true
    },
    {
      "requirement_id": "XR4-002",
      "description": "Approved WSS artifact exists",
      "verification_type": "file_exists",
      "target": "app_exts/llmpda.xr.gateway/llmpda_xr_gateway/__init__.py",
      "required": true
    },
    {
      "requirement_id": "XR4-003",
      "description": "Approved WSS artifact exists",
      "verification_type": "file_exists",
      "target": "app_exts/llmpda.xr.gateway/llmpda_xr_gateway/protocol.py",
      "required": true
    },
    {
      "requirement_id": "XR4-004",
      "description": "Approved WSS artifact exists",
      "verification_type": "file_exists",
      "target": "app_exts/llmpda.xr.gateway/llmpda_xr_gateway/session.py",
      "required": true
    },
    {
      "requirement_id": "XR4-005",
      "description": "Approved WSS artifact exists",
      "verification_type": "file_exists",
      "target": "app_exts/llmpda.xr.gateway/llmpda_xr_gateway/host.py",
      "required": true
    },
    {
      "requirement_id": "XR4-006",
      "description": "Approved WSS artifact exists",
      "verification_type": "file_exists",
      "target": "app_exts/llmpda.xr.gateway/llmpda_xr_gateway/dispatcher.py",
      "required": true
    },
    {
      "requirement_id": "XR4-007",
      "description": "Approved WSS artifact exists",
      "verification_type": "file_exists",
      "target": "app_exts/llmpda.xr.gateway/llmpda_xr_gateway/wss.py",
      "required": true
    },
    {
      "requirement_id": "XR4-008",
      "description": "Approved WSS artifact exists",
      "verification_type": "file_exists",
      "target": "app_exts/llmpda.xr.gateway/llmpda_xr_gateway/extension.py",
      "required": true
    },
    {
      "requirement_id": "XR4-009",
      "description": "Approved WSS artifact exists",
      "verification_type": "file_exists",
      "target": "clients/xr_gateway/protocol.js",
      "required": true
    },
    {
      "requirement_id": "XR4-010",
      "description": "Approved WSS artifact exists",
      "verification_type": "file_exists",
      "target": "clients/xr_gateway/wss_transport.js",
      "required": true
    },
    {
      "requirement_id": "XR4-011",
      "description": "Approved WSS artifact exists",
      "verification_type": "file_exists",
      "target": "clients/xr_gateway/tests/gateway.test.mjs",
      "required": true
    },
    {
      "requirement_id": "XR4-012",
      "description": "Approved WSS artifact exists",
      "verification_type": "file_exists",
      "target": "tools/launch_xr_gateway.py",
      "required": true
    },
    {
      "requirement_id": "XR4-013",
      "description": "Approved WSS artifact exists",
      "verification_type": "file_exists",
      "target": "tools/create_xr_gateway_credentials.ps1",
      "required": true
    },
    {
      "requirement_id": "XR4-014",
      "description": "Approved WSS artifact exists",
      "verification_type": "file_exists",
      "target": "docs/XR_PROTOCOL_GATEWAY.md",
      "required": true
    },
    {
      "requirement_id": "XR4-015",
      "description": "Focused protocol suite passes",
      "verification_type": "test_passes",
      "target": "discover:tests/test_xr_gateway_protocol.py",
      "required": true
    },
    {
      "requirement_id": "XR4-016",
      "description": "Frozen required focused case",
      "verification_type": "test_exists",
      "target": "tests/test_xr_gateway_protocol.py#test_exact_envelope_and_payload_shapes",
      "required": true
    },
    {
      "requirement_id": "XR4-017",
      "description": "Frozen required focused case",
      "verification_type": "test_exists",
      "target": "tests/test_xr_gateway_protocol.py#test_utf8_duplicate_keys_unknown_fields_nonfinite_and_bool_int_rejected",
      "required": true
    },
    {
      "requirement_id": "XR4-018",
      "description": "Frozen required focused case",
      "verification_type": "test_exists",
      "target": "tests/test_xr_gateway_protocol.py#test_wire_payload_depth_and_catalog_boundaries",
      "required": true
    },
    {
      "requirement_id": "XR4-019",
      "description": "Frozen required focused case",
      "verification_type": "test_exists",
      "target": "tests/test_xr_gateway_protocol.py#test_versions_types_commands_and_path_code_gaze_injection_rejected",
      "required": true
    },
    {
      "requirement_id": "XR4-020",
      "description": "Focused session suite passes",
      "verification_type": "test_passes",
      "target": "discover:tests/test_xr_gateway_session.py",
      "required": true
    },
    {
      "requirement_id": "XR4-021",
      "description": "Frozen required focused case",
      "verification_type": "test_exists",
      "target": "tests/test_xr_gateway_session.py#test_authenticated_hello_deadline_permissions_and_second_client",
      "required": true
    },
    {
      "requirement_id": "XR4-022",
      "description": "Frozen required focused case",
      "verification_type": "test_exists",
      "target": "tests/test_xr_gateway_session.py#test_request_correlation_sequences_replay_and_expiry",
      "required": true
    },
    {
      "requirement_id": "XR4-023",
      "description": "Frozen required focused case",
      "verification_type": "test_exists",
      "target": "tests/test_xr_gateway_session.py#test_reconnect_uses_new_session_without_resending_mutations",
      "required": true
    },
    {
      "requirement_id": "XR4-024",
      "description": "Focused host suite passes",
      "verification_type": "test_passes",
      "target": "discover:tests/test_xr_gateway_host.py",
      "required": true
    },
    {
      "requirement_id": "XR4-025",
      "description": "Frozen required focused case",
      "verification_type": "test_exists",
      "target": "tests/test_xr_gateway_host.py#test_existing_service_only_no_parallel_manager_or_logger",
      "required": true
    },
    {
      "requirement_id": "XR4-026",
      "description": "Frozen required focused case",
      "verification_type": "test_exists",
      "target": "tests/test_xr_gateway_host.py#test_selection_resolves_only_host_approved_bundles",
      "required": true
    },
    {
      "requirement_id": "XR4-027",
      "description": "Frozen required focused case",
      "verification_type": "test_exists",
      "target": "tests/test_xr_gateway_host.py#test_start_requires_current_preparation_mode_context_and_permissions",
      "required": true
    },
    {
      "requirement_id": "XR4-028",
      "description": "Frozen required focused case",
      "verification_type": "test_exists",
      "target": "tests/test_xr_gateway_host.py#test_host_observes_local_reset_reprepare_artifact_and_stage_changes",
      "required": true
    },
    {
      "requirement_id": "XR4-029",
      "description": "Frozen required focused case",
      "verification_type": "test_exists",
      "target": "tests/test_xr_gateway_host.py#test_authoritative_receipts_and_redacted_errors",
      "required": true
    },
    {
      "requirement_id": "XR4-030",
      "description": "Focused dispatcher suite passes",
      "verification_type": "test_passes",
      "target": "discover:tests/test_xr_gateway_dispatcher.py",
      "required": true
    },
    {
      "requirement_id": "XR4-031",
      "description": "Frozen required focused case",
      "verification_type": "test_exists",
      "target": "tests/test_xr_gateway_dispatcher.py#test_queue_rate_ttl_and_update_work_bounds",
      "required": true
    },
    {
      "requirement_id": "XR4-032",
      "description": "Frozen required focused case",
      "verification_type": "test_exists",
      "target": "tests/test_xr_gateway_dispatcher.py#test_revision_rechecked_at_dispatch_and_reset_invalidates_pending",
      "required": true
    },
    {
      "requirement_id": "XR4-033",
      "description": "Focused wss suite passes",
      "verification_type": "test_passes",
      "target": "discover:tests/test_xr_gateway_wss.py",
      "required": true
    },
    {
      "requirement_id": "XR4-034",
      "description": "Frozen required focused case",
      "verification_type": "test_exists",
      "target": "tests/test_xr_gateway_wss.py#test_pre_tls_slots_bound_pending_handshakes",
      "required": true
    },
    {
      "requirement_id": "XR4-035",
      "description": "Frozen required focused case",
      "verification_type": "test_exists",
      "target": "tests/test_xr_gateway_wss.py#test_tls_required_origin_path_headers_and_subprotocol",
      "required": true
    },
    {
      "requirement_id": "XR4-036",
      "description": "Frozen required focused case",
      "verification_type": "test_exists",
      "target": "tests/test_xr_gateway_wss.py#test_huge_frame_header_rejected_before_payload_allocation",
      "required": true
    },
    {
      "requirement_id": "XR4-037",
      "description": "Frozen required focused case",
      "verification_type": "test_exists",
      "target": "tests/test_xr_gateway_wss.py#test_fragments_binary_compression_slowloris_and_flood_rejected",
      "required": true
    },
    {
      "requirement_id": "XR4-038",
      "description": "Frozen required focused case",
      "verification_type": "test_exists",
      "target": "tests/test_xr_gateway_wss.py#test_verified_tls_roundtrip_and_no_secret_logging",
      "required": true
    },
    {
      "requirement_id": "XR4-039",
      "description": "Focused lifecycle suite passes",
      "verification_type": "test_passes",
      "target": "discover:tests/test_xr_gateway_lifecycle.py",
      "required": true
    },
    {
      "requirement_id": "XR4-040",
      "description": "Frozen required focused case",
      "verification_type": "test_exists",
      "target": "tests/test_xr_gateway_lifecycle.py#test_shutdown_reenable_and_partial_startup_release",
      "required": true
    },
    {
      "requirement_id": "XR4-041",
      "description": "Frozen required focused case",
      "verification_type": "test_exists",
      "target": "tests/test_xr_gateway_lifecycle.py#test_service_owner_not_shutdown_and_desktop_remains_usable",
      "required": true
    },
    {
      "requirement_id": "XR4-042",
      "description": "Protected accepted/scientific/authority bytes unchanged",
      "verification_type": "path_unchanged",
      "target": "AGENTS.md",
      "required": true,
      "reference": "d46d3e423fb54dc0b7797fe568b2e9f3a7eabcdb"
    },
    {
      "requirement_id": "XR4-043",
      "description": "Protected accepted/scientific/authority bytes unchanged",
      "verification_type": "path_unchanged",
      "target": "PROJECT_RULES.md",
      "required": true,
      "reference": "d46d3e423fb54dc0b7797fe568b2e9f3a7eabcdb"
    },
    {
      "requirement_id": "XR4-044",
      "description": "Protected accepted/scientific/authority bytes unchanged",
      "verification_type": "path_unchanged",
      "target": "docs/XR_WEBXR_GOVERNANCE.md",
      "required": true,
      "reference": "d46d3e423fb54dc0b7797fe568b2e9f3a7eabcdb"
    },
    {
      "requirement_id": "XR4-045",
      "description": "Protected accepted/scientific/authority bytes unchanged",
      "verification_type": "path_unchanged",
      "target": "scenes",
      "required": true,
      "reference": "d46d3e423fb54dc0b7797fe568b2e9f3a7eabcdb"
    },
    {
      "requirement_id": "XR4-046",
      "description": "Protected accepted/scientific/authority bytes unchanged",
      "verification_type": "path_unchanged",
      "target": "apps",
      "required": true,
      "reference": "d46d3e423fb54dc0b7797fe568b2e9f3a7eabcdb"
    },
    {
      "requirement_id": "XR4-047",
      "description": "Protected accepted/scientific/authority bytes unchanged",
      "verification_type": "path_unchanged",
      "target": "tools/qa/qa_harness.py",
      "required": true,
      "reference": "d46d3e423fb54dc0b7797fe568b2e9f3a7eabcdb"
    },
    {
      "requirement_id": "XR4-048",
      "description": "Protected accepted/scientific/authority bytes unchanged",
      "verification_type": "path_unchanged",
      "target": "tools/launch_simulator.py",
      "required": true,
      "reference": "d46d3e423fb54dc0b7797fe568b2e9f3a7eabcdb"
    },
    {
      "requirement_id": "XR4-049",
      "description": "Protected accepted/scientific/authority bytes unchanged",
      "verification_type": "path_unchanged",
      "target": "tools/launch_meta_xr_simulator.py",
      "required": true,
      "reference": "d46d3e423fb54dc0b7797fe568b2e9f3a7eabcdb"
    },
    {
      "requirement_id": "XR4-050",
      "description": "Protected accepted/scientific/authority bytes unchanged",
      "verification_type": "path_unchanged",
      "target": "tools/launch_kit1103.py",
      "required": true,
      "reference": "d46d3e423fb54dc0b7797fe568b2e9f3a7eabcdb"
    },
    {
      "requirement_id": "XR4-051",
      "description": "Protected accepted/scientific/authority bytes unchanged",
      "verification_type": "path_unchanged",
      "target": "app_exts/llmpda.xr.meta_simulator",
      "required": true,
      "reference": "d46d3e423fb54dc0b7797fe568b2e9f3a7eabcdb"
    },
    {
      "requirement_id": "XR4-052",
      "description": "Protected accepted/scientific/authority bytes unchanged",
      "verification_type": "path_unchanged",
      "target": "tests/test_meta_xr_simulator.py",
      "required": true,
      "reference": "d46d3e423fb54dc0b7797fe568b2e9f3a7eabcdb"
    },
    {
      "requirement_id": "XR4-053",
      "description": "Protected accepted/scientific/authority bytes unchanged",
      "verification_type": "path_unchanged",
      "target": "docs/XR_META_SIMULATOR.md",
      "required": true,
      "reference": "d46d3e423fb54dc0b7797fe568b2e9f3a7eabcdb"
    },
    {
      "requirement_id": "XR4-054",
      "description": "Protected accepted/scientific/authority bytes unchanged",
      "verification_type": "path_unchanged",
      "target": "docs/qa/evidence/TASK-0028",
      "required": true,
      "reference": "d46d3e423fb54dc0b7797fe568b2e9f3a7eabcdb"
    },
    {
      "requirement_id": "XR4-055",
      "description": "Protected accepted/scientific/authority bytes unchanged",
      "verification_type": "path_unchanged",
      "target": "docs/tasks/completed/TASK-0028-xr-task-03-meta-xr-simulator.md",
      "required": true,
      "reference": "d46d3e423fb54dc0b7797fe568b2e9f3a7eabcdb"
    },
    {
      "requirement_id": "XR4-056",
      "description": "Protected accepted/scientific/authority bytes unchanged",
      "verification_type": "path_unchanged",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/study_service.py",
      "required": true,
      "reference": "d46d3e423fb54dc0b7797fe568b2e9f3a7eabcdb"
    },
    {
      "requirement_id": "XR4-057",
      "description": "Protected accepted/scientific/authority bytes unchanged",
      "verification_type": "path_unchanged",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/platform_runtime.py",
      "required": true,
      "reference": "d46d3e423fb54dc0b7797fe568b2e9f3a7eabcdb"
    },
    {
      "requirement_id": "XR4-058",
      "description": "Protected accepted/scientific/authority bytes unchanged",
      "verification_type": "path_unchanged",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/scenario_manager.py",
      "required": true,
      "reference": "d46d3e423fb54dc0b7797fe568b2e9f3a7eabcdb"
    },
    {
      "requirement_id": "XR4-059",
      "description": "Protected accepted/scientific/authority bytes unchanged",
      "verification_type": "path_unchanged",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/condition_model.py",
      "required": true,
      "reference": "d46d3e423fb54dc0b7797fe568b2e9f3a7eabcdb"
    },
    {
      "requirement_id": "XR4-060",
      "description": "Protected accepted/scientific/authority bytes unchanged",
      "verification_type": "path_unchanged",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/scenario_model.py",
      "required": true,
      "reference": "d46d3e423fb54dc0b7797fe568b2e9f3a7eabcdb"
    },
    {
      "requirement_id": "XR4-061",
      "description": "Protected accepted/scientific/authority bytes unchanged",
      "verification_type": "path_unchanged",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/ego_controller.py",
      "required": true,
      "reference": "d46d3e423fb54dc0b7797fe568b2e9f3a7eabcdb"
    },
    {
      "requirement_id": "XR4-062",
      "description": "Protected accepted/scientific/authority bytes unchanged",
      "verification_type": "path_unchanged",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/traffic_provider.py",
      "required": true,
      "reference": "d46d3e423fb54dc0b7797fe568b2e9f3a7eabcdb"
    },
    {
      "requirement_id": "XR4-063",
      "description": "Protected accepted/scientific/authority bytes unchanged",
      "verification_type": "path_unchanged",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/perception.py",
      "required": true,
      "reference": "d46d3e423fb54dc0b7797fe568b2e9f3a7eabcdb"
    },
    {
      "requirement_id": "XR4-064",
      "description": "Protected accepted/scientific/authority bytes unchanged",
      "verification_type": "path_unchanged",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/experiment_logger.py",
      "required": true,
      "reference": "d46d3e423fb54dc0b7797fe568b2e9f3a7eabcdb"
    }
  ]
}
```

## 7. Research / Solution Design

**Research Agent status:** COMPLETE; preimplementation transport/API blocker

Design and sources: [Research design r1](../../qa/evidence/TASK-0029/research/design-r1.md). Installed read-only API/hash evidence: [observations r1](../../qa/evidence/TASK-0029/research/installed-api-observations-r1.json), SHA-256 `74135d320203f9843b8166837d0e6a936b1f3e8bbcccd835a5f5ace2a4881e55`.

The supported installed route has CloudXR opaque RX and the NVIDIA-documented `omni.kit.cloudxr.send_message` TX relay. Client 6.1 uses `availableMessageChannels`, `sendServerMessage(Uint8Array)`, and `receiveMessage()`. The accepted Kit110.3 graph pins OpenXR/XRCore109.1.0 and CloudXR extension6.0.8; exact round-trip execution remains unverified. Preserve those apps/provenance/launchers and all Task2/3 source/evidence unchanged. Task2 client declarations were read-only discovery and are not an approved Task4 dependency.

**Decisive blocker:** Native CloudXR converts client-selected outer `type` directly to a global Kit bus event before gateway validation. A namespaced listener, HMAC or paired client cannot enforce the requested whole-message allowlist or prevent bypass through another event name. No supported installed public Python raw receive/custom UUID ownership API or pre-dispatch type filter was found in the inspected declarations/settings/wrappers/public tokens. The raw SDK opaque API is documented, but its safe Kit integration/exclusion of the default relay is not established. `livestream.messaging` is absent from the pinned graphs and its outbound registration does not solve inbound global dispatch.

The primary opaque-channel documentation specifies1000 bytes/message; candidate protocol uses900 total UTF-8 bytes, no fragmentation, payload256 bytes, depth3, bounded/paginated catalog, queues32/32, at most one mutation plus four reads/update, rate16/s burst8 and2-second dispatch TTL. These proposed limits remain design-review inputs. Installed native byte enforcement/backlog remains unverified; own queue bounds do not bound preceding native parsing/dispatch work.

Conditional design: pure strict version1 envelope plus separate admitted transport/session/dispatcher/host facade; hello/status/catalog/selection/START/RESET/ABORT/result/error, safe bounded IDs, request correlation, strictly increasing sequences, explicit permissions and actual host results. Fresh host sessions/generations and authoritative host revisions invalidate old work after reset/abort/reprepare/stage change/reconnect. Bind only the existing local StudyService and approved host-owned catalog/context; never create another manager/logger, dispatch remote method names, accept paths/code/gaze, or invent trial authority. Existing shared service is privately editor-owned, so supported explicit local composition also needs verification.

Conditional file list, exact focused test names, installed scope, lifecycle behavior, alternatives and native QA cases are in design r1. New gateway/client/docs/tests only after transport isolation and Orchestrator approval; no disabled placeholder or unsafe bus feature recommended. Required native tests include forbidden outer-event pre-dispatch rejection, raw byte/flood bounds, actual SDK-host-SDK round trip, unauthorized second client, deterministic lifecycle, external/local reset staleness, three reconnect/re-enable cycles and applicable baseline regression. Kit-bus injection cannot replace the actual network route.

Smallest unblock: obtain a vendor-supported isolated custom channel or pre-dispatch filter that excludes unauthorized global relay and verifies native payload/backlog limits. A dedicated authenticated encrypted bounded application-data endpoint with the same narrow existing-service facade is a concrete alternative scope for explicit researcher approval. Research did not contact NVIDIA, change production/tests, launch runtime or issue a QA verdict. Initial QA and repair cycles remain unexecuted.

**Research handoff:** BLOCKED_TECHNICAL_UNCERTAINTY

### Research continuation r2: owner requires CloudXR isolation

**Research continuation status:** COMPLETE; BLOCKED_TECHNICAL_UNCERTAINTY for the complete pinned isolation contract. [Report r2](../../qa/evidence/TASK-0029/research/isolation-r2/report.md), [installed observations r2](../../qa/evidence/TASK-0029/research/isolation-r2/installed-api-observations.json), and [NVIDIA support question draft](../../qa/evidence/TASK-0029/research/isolation-r2/nvidia-support-question.md). R1 files and findings are preserved as historical evidence.

**Correction/narrowing of r1:** Installed public `openxr_wrapper.py` explicitly exports borrowed instance/session/space handles, `get_instance_proc_addr_function()` and extension registration callbacks, and documents public OpenXR/ctypes interoperation. `IOpenXRExtension.h`, `IOpenXRComponentBase.h`, and `IOpenXRComponent.h` provide public C++ registry/instance/proc/system/lifecycle seams. R1's assertion that no public Kit Python API was found to obtain the handles was incorrect; absent direct raw-channel convenience wrappers does not imply absent public interop. Documented public handles and public extension calls are viable candidates, not guessed/private mechanisms.

Official NVIDIA raw-channel implementation at immutable commit `1860d7407539c9c549e21fe4ed472dea730a51c6` resolves the six NV functions and public `xrGetSystem`, creates a custom UUID and receives raw bytes. In-memory source SHA-256 `46c8d889cfc4ce89d0ee7f7b7cd84975ebddb86448d45309593cc6aff975078c`; no vendor source/binary copied. Current repository redirects from IsaacTeleop to IsaacCapture. Report distinguishes this example proof from support in the installed Kit110.3/OpenXR109.1/CloudXR6.0.8 stack and JS6.1 route.

**Remaining blocker:** No complete supported installed contract was established for excluding the default/legacy JSON-to-global-Kit-event relay while operating an app-owned dedicated UUID. `/xr/openxr/preferNVOpaqueDataChannel=false` is a preference, not a demonstrated relay disable. Public C++ `getAvailableComponents()` enumeration can reveal registered component IDs through an ordinary SDK extension, but was not executed, and names alone cannot prove relay ownership or safe exclusion. No relay ID is guessed or vendor object unregistered. Bounded receive/dequeue/oversize/native backlog/thread/handle-loss/shutdown/peer contracts also need exact-version qualification. This is not a claim that no CloudXR mechanism exists globally.

Retain mandatory WebXR -> dedicated CloudXR/OpenXR channel -> bounded raw bytes -> authentication/strict validation -> narrow gateway -> same existing StudyService/PlatformRuntime. Proposed r1 envelopes/messages/session/reset/reconnect limits remain candidate design only;900 total bytes includes authentication framing and no fragmentation. New additive SDK component or documented typed Python adapter requires Root review of actual public header/build/lifecycle and relay-control contracts. Accepted Task3 apps/provenance/source remain immutable; Task2 remains unaccepted and is not a dependency. R1's separate endpoint/security-relaxation alternatives are superseded and prohibited by the resumed CloudXR-only instruction.

Support draft supplies the exact matrix, canonical setting paths, missing contract checklist, immutable sources, non-executed sentinel reproduction and required native acceptance plan. Research prepared content only and did not send/upload, launch native runtime, load DLLs, compile plugins, modify production/tests, or execute QA. Initial QA and repairs remain NOT_EXECUTED, counter0/3. Root decides implementation gate and final workflow routing.

### Research continuation r3: owner-approved authenticated WSS control

**Research continuation status:** COMPLETE; implementable design supplied for Orchestrator approval. The explicit owner WSS instruction supersedes r2's CloudXR-only control constraint. Historical r1/r2 evidence remains unchanged. CloudXR continues media; WSS control does not claim to disable or secure NVIDIA's stock relay.

[Design r3](../../qa/evidence/TASK-0029/research/wss-r3/design.md), SHA-256 `021bd51cd26cf85509f50df4bfaca2bfd8b09b050d11b135eb5743dcda55f12b`; [installed findings r3](../../qa/evidence/TASK-0029/research/wss-r3/installed-findings.json), SHA-256 `779448d53889fed462da25c99c5eb96f34a1bd235dd4a94a0cf463f6a8d2016d`. Installed Kit110.3 Python import-only probe confirms Python3.12.13, OpenSSL3.0.20, TLS1.3 support and bundled public `websockets12.0` Sans-I/O `ServerProtocol`. Findings record exact dependency/SSL/core-source paths, SHA-256 digests, public API signatures and primary documentation. No installation, credential generation, socket listener, Kit launch, production edit or QA occurred during this research.

The chosen transport owns stdlib TLS sockets with admission slots before TLS: at most2 pending/active connections, one authenticated session, three transport threads, backlog4. Guard headers before the public parser (8192 bytes total,4096/line,32 headers); exact path/origin/Host/subprotocol, TLS1.2 minimum, no compression/fragmentation/binary. Explicit TLS/upgrade/hello/frame/write/idle deadlines and bounded reads prevent unbounded pre-authentication or incomplete-frame work. The strict version1 transport-neutral envelope allows hello/status/catalog/select/START/RESET/ABORT/results/errors only,2048 wire bytes,1024 payload bytes, depth3; authenticated first-frame hello uses a private ephemeral256-bit grant rather than query/header workarounds. Session/request IDs, monotonic sequences, nonces, permissions, expiry, bounded replay caches, rates,32-entry queues and one mutation plus four reads/update are specified exactly in r3, including immediate rejection of a huge frame header before payload allocation.

Use explicit local `bind_host(existing_service, stage_identity, approved_catalog, context_supplier, permission_policy)`. Minimal composition accessors `get_existing_study_service()` in ScenarioEditor and its owning extension return the existing service without `_ensure_manager()` or creating a second lifecycle. Host-approved selection resolves fixed local bundles through existing `prepare_trial`; START/RESET/ABORT call existing `start/reset/abort` with current local context and readiness. Dispatcher rechecks service/stage identity, runtime state/epoch/event_sequence/closed, plan/mode, preparation generation/artifact/digests/is_applied, context and permission revisions on the Kit thread. No network thread touches simulator services; no generic Kit event is used. Local changes and reconnect/shutdown invalidate stale work; shutdown releases every transport/update/stage callback without shutting down the editor-owned service.

Scope and exact named cases are frozen from r3 by Orchestrator: new `app_exts/llmpda.xr.gateway/`, `clients/xr_gateway/`, `tools/launch_xr_gateway.py`, `tools/create_xr_gateway_credentials.ps1`, `docs/XR_PROTOCOL_GATEWAY.md`, six focused Python suites `test_xr_gateway_protocol.py`, `test_xr_gateway_session.py`, `test_xr_gateway_host.py`, `test_xr_gateway_dispatcher.py`, `test_xr_gateway_wss.py`, `test_xr_gateway_lifecycle.py`, and production-client JavaScript tests. Only the two composition accessors touch existing core files; StudyService/PlatformRuntime business methods, scientific domains, Task3 pinned apps/launchers/provenance, governance and unaccepted Task2 remain protected.

Native QA must exercise verified TLS/WSS with the production browser-compatible JS client against native Kit and the same service, all operations/rejections, freshness/resource bounds and three reconnect/re-enable/shutdown cycles, plus the existing validation/build/regression gates. A diagnostic Node adapter with explicit Origin and `NODE_EXTRA_CA_CERTS` may supply trusted ephemeral CA coverage when real-browser trust is unavailable; evidence must name that runtime and cannot claim browser/headset testing. No TLS bypass or machine/browser trust-store mutation. The old CloudXR raw-channel sentinel is historical research, not a WSS-path acceptance obligation. Residual stock relay exposure remains separately documented. Orchestrator controls the frozen Pre-QA gate, implementation handoff and independent QA; research emits no QA verdict.

### Research continuation repair2: deterministic reset callback phase

**Research continuation status:** COMPLETE; RECOMMEND_DESIGN_REVIEW, with Root approval of the exact phase repair recorded separately. [Targeted report](../../qa/evidence/TASK-0029/research/repair_2/report.md), [installed/source observations](../../qa/evidence/TASK-0029/research/repair_2/observations.json), and [native phase trace](../../qa/evidence/TASK-0029/research/repair_2/phase_4a483db5a0db4d51aa3626d78a4f4a14/native.json). Native trace SHA-256 `75a2a92f10e2a8b302feb8a1cb0b1337a56565f5193edfa4a02c24fbc0a0cdd3`. Historical r1/r2/r3 design, cycle1 failure/assertions, frozen64 obligations and all protected tasks remain unchanged.

After QA confirmed cycle1 cleanup, the bounded native comparison invoked the same editor-owned StudyService reset in ordinary versus post-update callbacks without production patches or a network listener. Ordinary reset returned time0 while the timeline remained playing, then advanced exactly one callback dt0.017264: front z4420 ->4437.264cm and perception gap40.17m. Post-update reset retained time0/events empty/cleared perception and prepared ego/front transforms for three subsequent observations with timeline stopped. This establishes the observed phase cause; it is not independent QA or a new WSS round-trip claim. A failed scratch import setup was preserved separately and exited naturally after cleanup.

Recommended smallest repair: replace only the gateway extension's ordinary `get_update_event_stream()` accessor with public installed `get_post_update_event_stream()`, retaining its existing single bounded callback, subscription API/default order and unsubscribe ownership. Installed `_app.pyi`, IApp.h, AppTypes.h and KitUpdateOrder.h establish the public phase/order contract and are hashed in observations. [NVIDIA timeline frame-integrity docs](https://docs.omniverse.nvidia.com/kit/docs/omni.timeline/latest/FRAME_INTEGRITY.html) describe deferred state changes; [public IApp API](https://docs.omniverse.nvidia.com/kit/docs/kit-manual/latest/omni.kit.app/omni.kit.app.IApp.html) and [legacy stream mapping](https://docs.omniverse.nvidia.com/kit/docs/kit-manual/latest/guide/legacy_events.html) support the post-update seam. No magic priority, force commit, timeline takeover, repeated reset, delay state machine, generic network Kit event, or simulator/scientific change.

Strengthen the existing lifecycle startup/shutdown test through an injected public App/stream seam to prove actual post-phase selection, ordinary-phase nonuse, exactly one subscription and cleanup/re-enable. Independent QA must rerun the unchanged exact failed verified-TLS production-JS RESET case and related START/ABORT/freshness/lifecycle plus remaining frozen obligations. Research changed no production/test file and no Root manifest section. Diagnostic sourceUSD hashes match, stages closed without saving and subscriptions released; identity-aware final child check found no remaining owned children and killed none. Unique synthetic ExperimentLogger outputs were retained/hashes recorded. Root's concurrent Implementation changes are distinguished in the post-diagnosis candidate comparison. This investigation belongs to existing repair2/3; no additional QA cycle or verdict is issued.

### Research continuation repair3: existing exact TOR diagnostic QA input

**Research continuation status:** COMPLETE; RECOMMEND_DESIGN_REVIEW. [Exact QA recipe/report](../../qa/evidence/TASK-0029/research/repair_3/report.md) and [read-only provenance](../../qa/evidence/TASK-0029/research/repair_3/observations.json). No native launch or production/test/scientific/accepted-evidence edit by Research. The unchanged23-file repair2 candidate and64 obligations remain authority; this is the existing final repair3/3, not an additional cycle.

Cycle2's45s all-events expectation is a QA_TEST_ERROR: saved m8 TOR requires actual TTC<=5, and trial_end requires its source TOR; absent TTC makes neither eligible. Do not increase a timeout, fabricate TTC or infer a production defect. Keep cycle2 failure/evidence unchanged and corrected saved-scenario observation distinct from missing mechanism coverage.

Exact already existing diagnostic input: `TASK-0028/owner_override_5_20261004/qa/early_tor_1/early_tor_fixture.json`, SHA-256 `4995f0847781c07cb4df471c636c973df63aba05ba09ada45dc8aa5ae3fd93a2`, unchanged name `TASK0028_QA_DIAGNOSTIC_EARLY_TOR_3S`, time TOR3s and end8s after actual TOR. Unchanged fixed_visual_only SHA`6bc38a3f67e337cd6a0f1cf726d154170497a4d1b01e42f969e8227833a7cb94`; no_warning_control SHA`69077a68268736516ee488bef570c0d6d09c2993aa528c605d33215be1272089`. Root's distinct current-task admission in section25 under owner-authorized Task29 native/control QA permits this exact existing input. Task3's old additional5 instruction/acceptance/coverage waiver alone does not approve or waive Task29.

Recipe: same UI-owned StudyService and private approved catalog; production-JS verified WSS select exact diagnostic ID; normal local prepare_warning with unique synthetic host context; observe stale START rejection and fresh-revision status; strict WSS START through existing service.start (no Task3 compatibility run/binder); actual AUTO before3s, one scheduled TOR/authority release, sealed saved visual plan/HMI execution, MANUAL_DRIVING, natural diagnostic COMPLETE around11sim seconds, correct unique logger CSV/events and plan/context/timing hashes. Native window evidence uses already-supported public main-swapchain capture when required. Preserve actual time/state distinctions and mode-labelled VALIDATION QA. No source trigger/threshold change, forced hazard/direct TOR/HMI or second lifecycle. Retain conservative20sim/120wall/3000update per-trial resource ceilings without relaxing success assertions.

Fresh affected WSS/TOR/HMI/complete and every remaining command/security/lifecycle/full applicable gate are still required. Prior Task3 mechanism evidence supplies input/provenance only; it cannot substitute for the new gateway integration. Valid current checkpoints or objectively unaffected dependency facts may be PASS_REUSED only after independent machine fingerprint/impact audit, never by copying Task3's waiver. The report maps these distinctions and preserves NOT_EXECUTED coverage. Root/QA control final admission, frozen Pre-QA and verdict; cycle3 FAIL or an unresolved required gate stops automatic work.

## 8. Orchestrator design decision

**Decision:** Transport design cannot be approved under current supported API/security facts.  
**Approved design revision:** N/A; conditional Research r1 only  
**Acceptance criteria frozen:** NO

Accepted baseline was resolved in section14. Research r1 is a conditional protocol/design plan, not an approved secure transport. No implementation is dispatched.

## 9. Implementation record

**Implementation Agent status:** PENDING  
**Files changed:** None in production. Task 4 manifest/evidence only.  
**Tests added/updated:** None yet.  
**Commands executed:** Read-only repository/doc/ref inspection; `git fetch origin xr-integration` succeeded after filesystem elevation. Remote remains 663bc46.  
**Deviations / blockers:** Baseline resolved. Installed native bridge dispatches client-selected global Kit event types before gateway validation; no verified supported pre-dispatch isolation/raw receive ownership was found. See section15.  
**Implementation handoff:** READY_FOR_QA: NO

### WSS r3 implementation handoff (2026-10-07)

The historical PENDING/CloudXR-only implementation record above is superseded by the owner-approved section19 WSS scope. **Implementation Agent status: complete; READY_FOR_PRE_QA: YES.** Independent QA and native runtime validation remain pending; no QA approval is claimed.

Implemented strict transport-neutral v1 protocol/session ownership, bounded two-slot pre-TLS WSS workers using pinned public websockets12 Sans-I/O, exact TLS/Origin/Host/path/subprotocol validation, narrow same-service selection/start/reset/abort facade, freshness/revision checks, and bounded Kit-thread dispatch. Added production browser-compatible JavaScript client with in-memory enrollment, correlated results, one socket generation, no mutation replay, and disposal. Added optional extension composition, additive accepted-launcher wrapper, private ephemeral certificate/config tooling and operator documentation. The existing extension publishes a weak read-only owner reference after successful normal startup and clears only its own publication on shutdown/failure; editor accessor never creates a service. This minimal publication wiring was explicitly approved by the Orchestrator during implementation. The gateway never owns or shuts down StudyService and has no generic Kit event ingress/egress.

Exact 23 production/config/client/tool/docs/test files and SHA256 values are recorded in `docs/qa/evidence/TASK-0029/implementation/wss-r3/source-checkpoint.json`. New files: `app_exts/llmpda.xr.gateway/config/extension.toml`; `app_exts/llmpda.xr.gateway/llmpda_xr_gateway/{__init__,protocol,session,host,dispatcher,wss,extension}.py`; `clients/xr_gateway/{package.json,protocol.js,wss_transport.js,tests/gateway.test.mjs}`; `tools/{launch_xr_gateway.py,create_xr_gateway_credentials.ps1}`; `docs/XR_PROTOCOL_GATEWAY.md`; all six `tests/test_xr_gateway_{protocol,session,host,dispatcher,wss,lifecycle}.py`. Existing source modifications are limited to `extension/llm_pda.simulator/llm_pda_simulator/{extension,scenario_editor}.py`. `package.json` is the minimal new-directory ESM module helper permitted by section19. This section and new implementation evidence are additional task records. No commits, pushes, merges, authority/anchor changes, prior XR evidence edits or scientific/runtime-owner modifications were made.

Final validation: `focused-04.log` reports all21 frozen Python cases PASS; `js-03.log` reports5 JavaScript cases PASS. `validate_project-02.log`, `validate_usd_paths-02.log` (USDA text fallback), `unittest_full-02.log` (411 tests,41.216s), and `build_extension-02.log` all exit0. `git diff --check` for existing source changes exits0. `source-checkpoint-after.json` verifies all23 source/checkpoint files unchanged after the final full run. The artifact build remains the existing `dist/llm_pda.simulator-0.8.0.zip`; the additive gateway is loaded from app_exts by its launcher.

Initial focused21 and JS5 runs passed. A repeated focused run and full-suite01 observed a pre-TLS rejection-counter race: the socket closed just before its bounded diagnostic counter incremented. Counter recording now precedes close. Failed `focused-02.log` and `unittest_full-01.log` are preserved, followed by the clean final runs; these were implementation checks before initial QA and consume no QA repair cycle. Final dispatch also seals RESET/ABORT's closing generation until its correlated result is delivered, preventing post-reset queued mutation before socket closure.

Implementation environment: bundled Python3.12.14, Node24.19.0, installed pinned websockets12.0 prebundle documented in Research findings, PowerShell7.6.5. WSS tests create an external temporary ACL-restricted CA/key/config, verify TLS with that CA, use bounded public Sans-I/O clients and remove their temporary data. They do not launch Kit. For independent native diagnostic JS QA, installed `C:/Users/Dhru/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright-core/lib/utilsBundle.js` exposes `.ws`; enclosing playwright-core version1.62.1. A diagnostic adapter must supply the exact approved Origin, disable per-message deflate, and use trusted CA configuration such as `NODE_EXTRA_CA_CERTS` without disabling verification. This is not browser/headset validation or a production dependency.

**Blockers/deviations:** No known implementation blocker. Native same-editor-service JS/WSS operation, scientific/runtime regressions, repeated re-enable and required independent adversarial acceptance remain for QA. Source USD, existing semantics, Task2/3 history/evidence, `.gitignore`'s prior dirty content and the independent frozen anchor remain protected. Root alone runs the anchored Pre-QA gate and delegates QA.

### Automatic repair cycle 1 implementation handoff (2026-10-07)

**READY_FOR_PRE_QA: YES.** Addressed QA cycle0's runtime-state projection failure without changing the simulator's lifecycle or frozen wire schema. Exact existing lowercase RuntimeState values now map through an explicit ten-entry allowlist to the uppercase wire labels. Observation, readiness and status publication use the mapping; selection's RUNNING check receives the mapped snapshot. Unknown values fail unavailable rather than being normalized speculatively.

Repair source scope is exactly `app_exts/llmpda.xr.gateway/llmpda_xr_gateway/host.py` and `tests/test_xr_gateway_host.py`. The shared test service now returns the repository's actual RuntimeStatus, RuntimeState and RuntimeMode types, so dispatcher/WSS/lifecycle tests also exercise that real contract. A new regression covers all10 real states, exact wire projection, ARMED-only readiness and unknown/uppercase raw-state rejection with zero business mutation. Existing frozen test names and assertions remain intact.

New evidence is exclusively `docs/qa/evidence/TASK-0029/implementation/repair_1/`. `focused.log`:22 tests PASS (3.426s); `js.log`:5 tests PASS; `validate_project.log`, `validate_usd_paths.log` (USDA text fallback), `unittest_full.log` (412 tests,41.044s) and `build_extension.log` all exit0. Existing-source `git diff --check` exits0. `source-checkpoint.json` records all23 final candidate hashes; `changed-files.json` lists only the two repair files relative to the prior implementation checkpoint; `source-checkpoint-after.json` confirms all23 remained unchanged through final validation. No implementation repair test failed.

No known implementation blocker or design deviation. QA cycle0 failure evidence and all prior implementation records remain preserved. No protected core enum/lifecycle/scientific code, QA fixture, governance, frozen obligation or anchor was edited. No native QA, commit, push or merge was performed. Root reruns its independently anchored gate before QA cycle1; independent native validation remains required.

### Automatic repair cycle 2 implementation handoff (2026-10-07)

**READY_FOR_PRE_QA: YES.** Implemented the section23 approved callback-phase continuation: new gateway extension uses public `get_post_update_event_stream()` for its existing single owned pop subscription. It retains the same bounded dispatcher and borrowed service, with no priority, manual timeline commit, core reset/scientific behavior change or second lifecycle. The source comment documents why deferred timeline stop requires this gateway phase.

Exact repair source scope: `app_exts/llmpda.xr.gateway/llmpda_xr_gateway/extension.py` (SHA256 `9d8bf02885579db44d4f7ca8ee4d7937bfe653d7e0c329e007e0fde791039124`) and `tests/test_xr_gateway_lifecycle.py` (`b9ed7fb936f0d4c8973e8674026abc34aff14cd400450b7284d0fc73fa7fb9e8`). The new regression executes actual extension startup/shutdown and real GatewayOwner with injected test transport/Kit stream, requires post-update, checks same-service binding, duplicate enable refusal, one owned subscription/server, unsubscribe and three re-enable cycles. Existing frozen tests remain intact.

New evidence/report is exclusively under `docs/qa/evidence/TASK-0029/implementation/repair_2/`. Focused23 tests PASS3.640s; JS5 PASS; all four required commands exit0, including full413 tests PASS40.329s. USD path validation used the existing USDA text fallback. `source-checkpoint.json` records all23 final candidate hashes, `changed-files.json` proves the two-file delta from repair1, and `source-checkpoint-after.json` confirms no source drift through validation. No implementation repair test failed.

No blocker or deviation. Prior QA/research/implementation evidence, protected simulator/scientific files and independent frozen64 authority remain unchanged. No native QA, commit, push or merge performed. Root runs anchored Pre-QA before independent QA cycle2; the already-counted repair remains2/3, with no additional increment for this continuation.

## 10. QA record

**QA Agent status:** PENDING  
**QA cycle:** 0  
**Overall verdict:** PENDING

Offline/native/feature/adversarial validation: NOT_EXECUTED; no QA verdict is implied by preflight. No Omniverse launch performed.

Evidence: `docs/qa/evidence/TASK-0029/` (new Task 4 records only).

### Initial WSS QA cycle 0 — 2026-10-07

**Overall verdict: FAIL. Recommended classification: IMPLEMENTATION_ERROR.** Prior PENDING text above is historical. Independent anchor/tuple/obligation verification passes all64; all four required commands pass (411 Python tests), JS5 pass. Evidence: `docs/qa/evidence/TASK-0029/qa_cycle_0/report.md` and raw logs.

Stopped at Tier2 native smoke run `smoke_a66b9cc36d2044d69d8fe886efad154b`. Kit110.3, source scene, ego prim, gateway enablement and exact same editor-owned StudyService identity pass. Gateway remains UNAVAILABLE: `host.token` returns actual RuntimeState's lowercase `.value`, then `_read` rejects it against uppercase protocol.STATES; all10 real RuntimeState values fail. Implementation unit double uses uppercase strings and masks the mismatch. ProductionJS/native roundtrip, local start/reset, Tier3 fullfeature/regression and Tier4 adversarial are NOT_EXECUTED. No PASS or researcher readiness.

Gateway teardown workers0/subscriptionNone and borrowed service still open pass. App clean shutdown unverified: QA probe omitted stage closure before post_quit; only exact ownedKit/directtelemetrychild required forcedcleanup, finalownedprocesses/endpoints empty. External credentials removed; sourceUSD and23 frozen candidate artifacts unchanged. NextQA must correct unused QA state assertions and close stage before quit; no production repair performed byQA. Root owns routing/counter/status.

### WSS repair QA cycle 1 — 2026-10-07

**Overall verdict: FAIL. Classification recommendation: UNKNOWN; Research diagnosis of native update-phase/reset behavior.** Independent unchanged authority/gate64 and23-file checkpoint verified; Tier1 fourcommands/412Python/5JS PASS. Tier2 native repaired availability, same editorservice, actual productionJS verifiedTLS hello/status, localprepare/start/reset and clean teardown PASS. OriginalQA enum expectation and stageclose fixture issues corrected only in new cycle1 assets.

Tier3 run `feature_edcdf95fff594fe1a167ec7a309d21b6` fails deterministic remoteRESET: after correlated ARMED/epoch1 reply and3Kitupdates, trial_status time_s=0.03313 instead of0; front_gap_m40.33 versus prepared40.0, events empty, stoppedtimeline, clearedHMI. Actual verifiedTLS JS select/readiness/notready/stale/START/RESET behavior up to that point executed. Existing reset_all explicitly sets0 and clears perception; precise cause remains unestablished, deferredstop/updateorder is a hypothesis. Do not change scientific reset semantics to accommodate it.

Stop at firstfailedTier3; remainingfullbaseline/ABORT/sentinel/adversarial/3cycles/confidencegate NOT_EXECUTED. SmokeKit naturalexit0, failedfeature naturalexit1, QAstageclosednosave; ownedprocesses/endpoints absent, credentialsremoved, sourceUSD and23candidatefiles unchanged. No productionrepair or forcedtermination byQA. Evidence `docs/qa/evidence/TASK-0029/qa_cycle_1/report.md`, verdict.json, rawnative/client/loggerlogs. Root ownsclassification/routing/counter.

### WSS repair QA cycle 2 — 2026-10-07

**Overall verdict: FAIL — TEST_ERROR / required coverage incomplete.** Independent unchanged anchor/gate64/checkpoint23 and Tier1 fourcommands/413Python/JS5 PASS. Tier2 native same-service/verifiedTLSproductionJS/localcontrols/cleanup PASS. Exact prior remoteRESET failure independently passes in real productionJS/TLS/native path: after3updates time0/events[]/stoppedtimeline and preparedego/fronttransforms restored.

Tier3 next stops on QA's unconditional m8demo completion assertion at45s. Actual HAZARD/time45.109849/ego2.81mps/gap116.16m/TTCnull and lead_brakeonly;400samples have no finiteTTC. Thus TTC<=5 trigger never became eligible. Root points to acceptedTask3 sections72–78 recording this prior QA_TEST_ERROR and conditional nontrigger at120s; its separate owner-approved earlyTOR diagnostic is not automatically inherited here. No new production/slowego regression established; do not alter scientific inputs to satisfy QA. Required actualTOR/HMI/completion/ABORT/remainingbaseline/Tier4/sentinel/3cycles/confidence NOT_EXECUTED, so no PASS.

Evidence `docs/qa/evidence/TASK-0029/qa_cycle_2/report.md`, verdict.json, feature_f712eb510caf4f5abbc7cd4141211c82 native/client/rawlogs/400samples/copiedactualtriallogs. SmokeKit natural0/feature natural1, stageclosednosave, noownedprocesses/endpoints, credentialsremoved; sourceUSD/23candidatefiles unchanged. No further runtime after failedtier or productionrepair. Root owns admissible fixture/continuation and retryaccounting.

### WSS repair QA cycle 3 — 2026-10-07

**Overall verdict: PASS.** Final Root-authorized cycle3 freshly passes independent read-only anchor/gate64, exact23-file checkpoint before/after, all four required commands/413Python/5JS, strict native smoke, full applicable feature/regression and adversarial tiers, and final confidence gate. Evidence: `docs/qa/evidence/TASK-0029/qa_cycle_3/report.md`, verdict.json, runtime_summary.json and full raw logs. Earlier FAIL records remain historical and preserved.

Actual productionJS/Node24.19.0 with verifiedTLS, exact Origin and ephemeral CA exercised every operation and rejection against the identical editor-owned service. Exact remoteRESET after3updates remains time0/events[]/clearedperception/HMI/preparedtransforms. Under explicit current-task admission of the unchanged hashed earlyTOR fixture and saved visual/control conditions, actual schedulerTOR3s releases automation, exact frozen warning plan executes or suppresses HMI appropriately, native BEFORE/DURING/AFTER captures confirm visual display/clearance, end+8s completes and logs finalize without overwrite. Saved m8 independently fires lead_brake at6.016241s; TTC minimum578.86s through8.002972s never satisfies<5, so no unconditionalTOR assertion or forced science.

Native26securitycases PASS; observedworkers2/inputqueue32/outputqueue1, actual slow/idle/rate/queue/auth/replay/hugeframe/permission bounds. Live WSS forbidden-event sentinel receives zero network events and both local positive controls. Three actual disconnect/reconnect/extension disable-enable cycles, activeHMIreset, localreset/reprepare staleness, stage loss/reopen, same editor replacement identity, desktopservice survival and finalfreshSTART/RESET confidence all PASS. Oldowners release in0.625–0.656s with no duplicate acceptor/subscription.

All three Kit processes exit naturally0, stages close unsaved, ownedprocesses/endpoints absent, credentialsremoved, sourceUSD and23candidatefiles unchanged. No productionrepair, prior evidence/scientific edits, commit/push/merge/tag. Browser/headset/media NOT_EXECUTED under the explicitly admitted Node alternative; no stockCloudXRrelay security claim. No required current-task coverage remains unexecuted. Root owns state/counter/packaging/manualacceptance routing.

## 11. Orchestrator routing decision

**Route:** Stop before Implementation for supported transport/security prerequisite; HUMAN_REVIEW_REQUIRED. No QA-triggered repair dispatched.  
**QA-triggered repair/retry cycles used:** 0 / 3  
**Retry circuit breaker:** OPEN

Initial QA does not count. Freeze Pre-QA before implementation, run before every relevant QA delegation. At third repair QA FAIL set HUMAN_REVIEW_REQUIRED and stop automatically.

## 12. Researcher handoff

**Ready for researcher:** YES — independent cycle3 PASS; manual acceptance pending.

Current handoff: docs/qa/evidence/TASK-0029/orchestrator/wss_resumption_20261006/manual_acceptance.md. Earlier preimplementation stop/readiness fields are historical and superseded by section27.

## 13. Researcher decision

Task3 expressly USER_ACCEPTED and integrated per section14. Task2 acceptance withdrawn before modification. Task4 decision pending; no Task4 acceptance or merge authorized.

## 14. Orchestrator: accepted baseline resolved

Researcher manually accepted Task3 and authorized saving/integrating it first. Existing Task3 QA/source commit1afcf11 plus acceptance-only commitd46d3e4 is fast-forwarded into xr-integration and pushed. Working branch codex/xr-task-04-protocol-gateway descends fromd46d3e4. Task1 acceptance was already recorded. Researcher briefly offered Task2 acceptance, then explicitly withdrew it ("no dont accept 2 than") before any Task2 edit/staging/integration. Task2 remains BLOCKED/unaccepted with prior CloudXR failures; no Task2 repair is authorized. Task2 preflight snapshot is preservation only.

New accepted_baseline_preservation.json verifies3371 prior Task3 evidence files unchanged and876 Task2 evidence/manifest files unchanged. Task3 manifest prior bytes differ only by current status and appended explicit acceptance, with exact original saved. Main and prior Task2 branch unchanged. No Task4 implementation or native QA occurred during this administrative integration. Earlier pending baseline paragraphs are historical and superseded by this resolution.

## 15. Orchestrator: preimplementation API/security blocker; stop

Research r1 (`docs/qa/evidence/TASK-0029/research/design-r1.md`) returns BLOCKED_TECHNICAL_UNCERTAINTY. Root independently checked NVIDIA's versioned Spatial Event System documentation: client outer type is translated by the native OpenXR plugin into a Kit event before custom handlers run; the handler lacks originating-client distinction. Installed declarations/settings examined by Research provide no verified pre-dispatch allowlist or isolated raw receive ownership that excludes the default global relay. A fixed gateway event subscription validates its own messages but does not reject client-selected events routed around it. Native custom data support and an outgoing send event alone do not establish this security boundary. No exploit or actual native round trip was executed in this research stage.

The conditional report defines proposed exact envelopes/messages/limits, authorization/session/replay/reset ownership, narrow existing-service facade, file scope, focused unit tests and required native QA. None is implemented or approved as a complete solution. A disabled placeholder, client-only filtering, global event suppression, private native handles or vendor patch is not an authorized substitute. Existing pinned Task3 application/provenance and shared StudyService ownership remain protected.

State RESEARCHING -> DESIGN_REVIEW -> HUMAN_REVIEW_REQUIRED for this preimplementation technical/security conflict. This is not an independent QA FAIL and not an exhausted repair breaker. Implementation, frozen Pre-QA, initial QA, runtime QA and automatic repairs are NOT_EXECUTED; counter0/3 and prior unrelated task histories remain unchanged. No task4 commit/push/merge or tag. Stop under the researcher instruction to report failure rather than silently weakening the secure boundary.

Smallest unblock: a supported isolated/filtered native application-data receive route with enforced payload/backlog limits and exclusion of arbitrary global dispatch; alternatively, explicit researcher authorization for a separate authenticated bounded transport/integration scope. No support message/upload, vendor change, runtime replacement or Task2 repair is authorized or performed.

Task3 acceptance-only commitd46d3e4 and original source/QA commit1afcf11 are saved on origin/xr-integration. Task4 branch codex/xr-task-04-protocol-gateway exists at accepted baselined46d3e4. Task2 remains unaccepted/stopped. Task4 changes consist only of its manifest, research report/evidence and preservation records; no production/test edits.

## 16. Orchestrator: owner resumes supported CloudXR isolation research

On 2026-10-06 the researcher explicitly directs retaining CloudXR and obtaining a supported isolated receive path before any client-selected global Kit event dispatch. Prioritize XR_NV_opaque_data_channel, public dedicated UUID ownership, bounded raw receive callbacks, pre-dispatch filtering/allowlisting and supported exclusion of the default global relay. The mandatory path is WebXR -> dedicated CloudXR/OpenXR channel -> bounded raw bytes -> validation/authentication -> narrow gateway -> existing StudyService/PlatformRuntime. No unvalidated client-selected event name may reach the global bus.

Separate transport, weakened security, patched NVIDIA DLLs, guessed/private handles or ABI/vtable hacks, governance/USD/physics/scientific or accepted-task changes remain prohibited. A documented public API is evaluated on its actual support/ownership contract rather than excluded merely because it uses C/C++ or exposes a handle. No production design is approved yet.

State HUMAN_REVIEW_REQUIRED -> RESEARCHING under this explicit instruction. Research checks additional installed public headers/components/settings and primary NVIDIA documentation. If a supported complete isolation mechanism is found, Root reviews the smallest integration, freezes Pre-QA, then dispatches Implementation and independent QA. Native QA must prove forbidden outer events never reach a sentinel Kit listener before validation. If unsupported/unestablished in the installed stack, stop at HUMAN_REVIEW_REQUIRED and prepare the exact NVIDIA support question/package. Preparing the package does not authorize transmitting it. No separate transport is a fallback.

Prior r1 research/stop records remain immutable. Snapshot under orchestrator/isolation_resumption_20261006 records prior Task4 files/manifest/refs/status. This is preimplementation technical research, not a QA-triggered repair: initialQA NOT_EXECUTED, repair counter0/3 unchanged. Task2 remains unaccepted; accepted Task3/integration/main are unchanged.

## 17. Orchestrator: supported-API investigation result and NVIDIA package

Research r2 establishes public Kit interoperability candidates that the initial search missed: documented borrowed instance/session/space handles, the public procedure resolver and extension callbacks, and C++ component initialization with instance/system/procedure/lifecycle interfaces. NVIDIA's pinned public sample demonstrates dedicated UUID raw receive through the NV extension. The earlier broad assertion that public handle access was absent is corrected by this additive record and section7 continuation; prior r1 evidence is preserved verbatim.

The complete required security mechanism remains unestablished in the inspected installed stack. A dedicated UUID does not exclude the default or legacy JSON-to-global-Kit-event relay. Neither the preference setting nor public component enumeration provides a documented exact relay identity, exclusion guarantee, or safe pre-dispatch filter. No speculative setting, component removal, private handle, ABI hack or DLL patch was attempted. This is a bounded research finding, not a claim that no supported NVIDIA mechanism can exist. Exact installed receive/backlog/thread/shutdown and peer-binding contracts also require clarification.

State RESEARCHING -> DESIGN_REVIEW -> HUMAN_REVIEW_REQUIRED. No production design is approved and no implementation is delegated. Frozen Pre-QA, initial QA, native sentinel validation and repairs are NOT_EXECUTED; repair counter remains0/3. No QA PASS/FAIL is inferred from this research stop. Normal implementation and independent QA remain required if the supported contract is obtained. No Task4 commit/push/merge/tag is performed without the requested PASS gate.

Prepared package: `docs/qa/evidence/TASK-0029/support/nvidia-cloudxr-receive-isolation-20261006/` and adjacent ZIP. It contains the exact NVIDIA support question, sanitized pinned-version/API metadata, primary-source references, and a NOT_EXECUTED native sentinel plan covering dedicated/default/legacy channels, unauthorized peers, malformed/oversized messages, replay, bounded work and reconnect/shutdown. Receipt/rejection evidence and positive controls prevent silent packet loss or a disabled listener from being counted as successful isolation. SHA256SUMS.json and the separate packaging receipt record integrity. Package preparation does not transmit anything; no external message/upload occurred.

The owner-authorized next step is obtaining NVIDIA's exact supported receive/isolation contract, followed by the smallest approved CloudXR integration and frozen Pre-QA/independent QA. Separate transports remain prohibited. Existing accepted Task1/Task3 baseline and evidence, unaccepted Task2 history, governance, USD/physics/scientific behavior and main are protected. Current preservation verification is recorded separately under `orchestrator/isolation_resumption_20261006/` without editing prior checks.

## 18. Orchestrator: owner-approved WSS control architecture

The researcher explicitly approves a separate authenticated TLS/WSS transport for application control/status while CloudXR continues to handle XR media/streaming. This supersedes the prior CloudXR-only control constraint and the stop awaiting a native opaque-channel isolation contract. It does not claim to disable NVIDIA's stock relay or validate accepted streaming behavior. No control commands use a generic Kit event path. Prior research, support package and stop evidence remain immutable.

Target: WebXR/Meta client -> authenticated WSS -> bounded versioned protocol validation -> transport-agnostic narrow XR gateway -> existing StudyService / PlatformRuntime. Retain hello/connect, status, scenario/demo catalog, selection, START, RESET, ABORT, result/error. Enforce TLS only, authentication, exact allowlists, bounded messages/queues/rates, monotonic sequences/replay protection, single ownership across reconnect and shutdown. No arbitrary code/method/path/USD/event dispatch, vendor patch/private OpenXR API, scientific behavior change, or duplicate simulator lifecycle. Future supported CloudXR raw transport should replace only the transport adapter.

State HUMAN_REVIEW_REQUIRED -> RESEARCHING. CLASS_C remains. Research defines exact WSS dependencies, authentication, local binding, limits, source scope and native/client tests; Orchestrator approves and freezes independent Pre-QA authority before Implementation. Normal initial QA then up to3 repair cycles applies; initial QA NOT_EXECUTED and repair count0/3 remain. PASS requires actual required native/client round-trip and regressions, then commit/push this Task4 branch and stop for manual acceptance. No Task4 merge is authorized. Task1/Task3 acceptance and Task2 unaccepted state remain unchanged.

## 19. Orchestrator: WSS r3 design approval and frozen acceptance

Approved Research wss-r3/design.md under the explicit owner WSS instruction. Scope is its exact new gateway/client/tool/docs/test files plus read-only composition accessors in simulator extension.py and scenario_editor.py. StudyService/PlatformRuntime/scientific behavior, accepted XR apps/provenance/launchers/evidence and Task2 artifacts remain unchanged. No vendor changes, installs, insecure TLS, arbitrary network dispatch or second lifecycle. Locally supplied approved catalog/context may be parsed only from private operator configuration; remote selection uses IDs only. Minimal module/helper additions inside the approved new gateway/client directories are allowed when necessary to implement the same design; no unrelated changes.

AC-5 is superseded by authenticated TLS/WSS control using pinned public websockets12 Sans-I/O and stdlib TLS; CloudXR handles media only. AC-3/4/6/7 additionally require the precise r3 limits, permission/session/replay/freshness gates, one authoritative service and bounded resource ownership. AC-8 includes all six frozen Python suites plus JS production-client tests and the four normal commands. AC-9 requires actual verified TLS/WSS JS-client to native Kit/shared-service round trips, every supported operation and rejection, same-service proof, WSS-path forbidden-event sentinel controls, three reconnect/re-enable/shutdown cycles and applicable full baseline regression. Native/client evidence may execute the production browser-compatible JS module using a diagnostic Node WebSocket adapter with explicit Origin and trusted ephemeral CA; it must identify exact runtime and not claim browser/headset validation. Actual headset/media qualification is unchanged and out of this WSS control scope. Never bypass TLS verification or modify trust stores to pass QA. Required unexecuted native/client cases block PASS.

The old CloudXR-channel isolation test remains preserved historical research, not a gate on WSS bytes. WSS must never publish or consume generic Kit events. Residual NVIDIA relay exposure is documented without declaring WSS a complete CloudXR deployment security solution.

State RESEARCHING -> DESIGN_REVIEW -> READY_FOR_IMPLEMENTATION. Independent read-only Pre-QA anchor is frozen before dispatch. Initial QA not executed, repairs0/3. Root alone owns its expected digest and supplies it separately; Implementation may not edit authority/obligations. QA scope is recorded under orchestrator/wss_resumption_20261006/qa_scope.json.

### WSS composition clarification during implementation

The existing simulator module exports no live extension instance. Root approves a module-level weak owner reference published explicitly after normal editor startup, cleared on matching-owner shutdown/failed startup, and a fixed read-only get_existing_study_service accessor delegating to that owner. This is minimal composition wiring in the already-approved extension.py site, not a new simulator/service or remote method facility. No __new__ interception or guessed Kit manager instance API. The editor accessor returns only its existing service/current stage identity, with unavailable/closed/missing stage fail-closed. Required lifecycle tests cover stale owner and repeated startup/shutdown. No acceptance criterion, frozen obligation or protected scientific file changes.

## 20. Orchestrator: initial WSS Pre-QA and independent QA dispatch

Implementation r3 reports READY_FOR_PRE_QA with23 scoped source/docs/test files frozen and unchanged across final checks. Final focused21 Python and5 JS cases pass; full411 tests and all four required commands pass. Earlier implementation counter-ordering failures remain preserved and were repaired before initial independent QA; they consume zero QA repair cycles.

Root independently ran the existing qa_harness.run_pre_qa_gate with the read-only authority and externally retained canonical digest959119aa784dc14c087897a7deb53febea12ace532cf93ae80ea407e6d2d384f. Result PRE_QA_READY:64 obligations, zero failures. Evidence: orchestrator/wss_resumption_20261006/pre_qa_initial.json. Protected preservation checks verified3371 Task3 evidence files,876 Task2 evidence/manifest files,23 priorTask4 artifacts and27 unaccepted source/dependency files unchanged.

READY_FOR_PRE_QA -> READY_FOR_QA. Delegate initial independent QA cycle0 with exact final checkpoint, design/acceptance, independently supplied anchor/digest and strict tier order. No QA PASS is implied by Pre-QA. Required verified TLS/native JS round-trip, shared-service authority, all operations, WSS sentinel, full applicable runtime regression and lifecycle/adversarial cases remain unexecuted until QA records them. Repairs0/3; initial QA does not count.

## 21. Orchestrator: initial QA FAIL and automatic repair cycle1

Initial QA cycle0 FAIL at Tier2. Independent Pre-QA64 and tier1 required commands/411 Python/5 JS tests passed. Native pinned Kit launched and loaded the scene/ego; gateway bound the identical editor-owned service. The gateway reported UNAVAILABLE because real RuntimeState enum values are lowercase, while host.py compared them directly against uppercase wire STATES. The test double used uppercase and missed this integration error. No native client/feature/full regression/adversarial PASS is claimed; tiers3/4 remain NOT_EXECUTED. Evidence: qa_cycle_0/report.md, verdict.json and smoke_a66b9cc36d2044d69d8fe886efad154b/native.json.

Classification IMPLEMENTATION_ERROR. Route bounded repair to Implementation: explicit exact mapping of existing runtime state values to the frozen wire labels, plus regression coverage using actual RuntimeState/RuntimeStatus from the repository. Do not change platform lifecycle, enum semantics, protocol schema, scientific files, accepted XR work or frozen obligations. Review all state-dependent readiness/selection/status branches for the same mismatch. Existing exact tests may be strengthened; no weakening. Run relevant focused tests and four required commands, then new frozen Pre-QA and independent QA.

Increment automatic QA-triggered repair count at this dispatch to1/3; initial QA itself counts0. Breaker OPEN. State QA_RUNNING -> QA_FAILED -> IMPLEMENTING. No renewed Research is needed: the approved architecture remains valid.

QA also found its smoke fixture used uppercase expectations for the native enum and omitted the standard timeline/stage close before app quit. Those QA-only fixture issues must be corrected in the next cycle under the accepted harness cleanup pattern, without rewriting cycle0. Gateway workers/subscription cleanup and borrowed-service survival passed, but Kit required forced cleanup, so clean application exit remains unproven. Final cleanup confirms no owned Kit/telemetry processes or endpoints and external credentials removed. Candidate23 files and sourceUSD unchanged.

## 22. Orchestrator: repair1 Pre-QA ready; independent QA cycle1

Implementation repair1 changed only new gateway host.py and its host test. Exact runtime state mapping retains the wire schema and uses actual repository runtime enum/status types in regression. Focused22/JS5/full412 and all four commands pass; final23-file source checkpoint unchanged. Root reran unchanged frozen authority with the independently held digest: PRE_QA_READY64/64, evidence pre_qa_repair_1.json. No obligation/authority changes.

READY_FOR_PRE_QA -> READY_FOR_QA -> QA_RUNNING. Independent QA cycle1 first rechecks exact failed native availability, then invalidated related checks, remaining required native/client/regression/adversarial checks and confidence gate under strict tiers. QA-only probe corrects lowercase expectations and uses standard timeline/stage close without savingUSD; previous logs remain immutable. Automatic repaircount remains1/3 for this downstream cycle. No PASS/merge/tag is implied.

## 23. Orchestrator: QA cycle1 FAIL; repair2 phase investigation

Independent cycle1 passed frozen Pre-QA64, four required commands/full412 and JS5. Tier2 native availability, identical editor-owned service, verifiedTLS productionJS hello/status, local lifecycle and natural Kit shutdown passed. Tier3 real remote hello/status/catalog/select, readiness/stale rejection, START and correlated RESET ran. Reset regression then failed: after three Kit updates runtime ARMED/READY and timeline stopped, events empty, but simulation time0.03313 and frontgap40.33 instead of time0/prepared40.0. Evidence feature_edcdf95fff594fe1a167ec7a309d21b6 under qa_cycle_1. Remaining baseline/Tier4 were not executed. Prior cycle0 and all accepted evidence remain preserved.

Classification UNKNOWN requiring public Kit callback/timeline phase investigation; gateway execution on the ordinary update stream may run before the existing manager callback while timeline.stop is deferred. This is a hypothesis, not established cause. No simulator reset/scientific change or weakened assertion is authorized. Route Research to establish supported callback ordering or phase for existing service mutation, compare the accepted local operation path, and propose the smallest gateway-only integration repair. No vendor/privateAPI patch or additional lifecycle. Research may write new investigation evidence/probes only, without production edits; no broad QA beyond reproducing the exact cause. Implementation/QA follow only after Root design approval and unchanged frozen Pre-QA gate.

State QA_RUNNING -> QA_FAILED -> RESEARCHING. Increment automatic repair count once at Research dispatch to2/3; any subsequent Implementation and independent QA in this repair are the same cycle. Breaker OPEN. Initial QA counts0. No PASS, commit/push, merge or tag. QA completes cycle1 preservation and owned-resource cleanup separately.

### Repair2 design approval: public post-update composition

Research exact native comparison phase_4a483db5a0db4d51aa3626d78a4f4a14 establishes the deferred-stop ordering cause: ordinary-update reset sets time0 but timeline still reports playing; next sample advances by exactly that event dt0.017264 and front transform4420->4437.264cm. Post-update reset on the same existing service remains time0/events[]/perceptionnull and exact prepared transforms for three later samples, with stopped timeline. Research ran diagnostic probes only, not acceptance QA, and changed no candidate source.

Root refines classification to API_ASSUMPTION_ERROR in gateway callback phase. Approve only the gateway extension composition subscription moving from public get_update_event_stream to public get_post_update_event_stream, retaining the same single owned pop subscription and bounded dispatcher. No magic priority, timeline commit/stop ownership changes, new lifecycle, dispatcher/business changes, or simulator/scientific edits. Strengthen lifecycle test at actual extension startup seam to require post-update and prove unsubscribe/re-enable; update scoped protocol guide with phase rationale if needed. Same64 frozen obligations/independent authority apply unchanged. Implementation validates focused cases and four commands, then Root Pre-QA and independent cycle2 rechecks exact failed reset plus required remaining tiers. Counter stays2/3 for this same repair chain. State RESEARCHING -> DESIGN_REVIEW -> IMPLEMENTING.

## 24. Orchestrator: repair2 Pre-QA ready; independent QA cycle2

Implementation repair2 changed only gateway extension.py phase selection and the lifecycle test;23-file checkpoint is stable. Focused23, JS5, full413 and all four required commands pass. Root reran unchanged frozen authority with independently retained canonical SHA256959119aa784dc14c087897a7deb53febea12ace532cf93ae80ea407e6d2d384f: PRE_QA_READY64/64, zero failures, saved as pre_qa_repair_2.json. No authority/obligation change.

State IMPLEMENTING -> READY_FOR_PRE_QA -> READY_FOR_QA -> QA_RUNNING. Delegate independent cycle2 with strict tiers, exact failed realTLS productionJS RESET assertion first in affected feature checks, related phase/lifecycle checks and remaining required feature/full baseline/adversarial cases. Research phase comparison establishes cause only; it is not acceptance QA. Previous failures remain immutable. Repair count2/3, breaker OPEN; no PASS/commit/push/merge/tag yet.

## 25. Orchestrator: cycle2 coverage failure; final automatic repair3

Independent cycle2 passes Pre-QA64, four commands/full413/JS5, native smoke and exact repaired RESET regression: after three updates time0/events[]/prepared transforms unchanged. Later feature probe's45second bound expired without m8_condition_demo TTC becoming eligible. Only lead_brake fired; finiteTTC was never observed and gap increased. Its assertion requiring TOR and dependent trial_end by45s is not a scenario guarantee. QA stopped Tier3; remaining feature/baseline/Tier4 are NOT_EXECUTED. Logs/cleanup/source hashes remain preserved; no production regression is inferred from an ineligible conditional event.

Root identified accepted Task3 section73 onward documenting the same conditional-eligibility gap, prior QA_TEST_ERROR and separately owner-authorized earlyTOR diagnostic. Those accepted findings/evidence are immutable. Task3 acceptance or its narrowed coverage exception does not automatically approve this task or waive Task4 coverage. Classification QA_TEST_ERROR for the unsupported all-events deadline, with remaining required TOR/HMI coverage unresolved. Route bounded read-only Research to identify the exact existing accepted diagnostic artifact/lifecycle recipe, applicability and smallest Task4 QA correction under frozen requirements. Do not change saved scenario thresholds, scientific behavior, governance, production or accepted evidence; do not fabricate eligibility, waive required coverage, silently reuse stale evidence or investigate unrelated slow-ego behavior already documented in Task3. No native launch until Root reviews the evidence-based QA design.

State QA_RUNNING -> QA_FAILED -> RESEARCHING. Increment final automatic repair/retry count once at Research dispatch to3/3; this Research->QA fixture correction/QA chain is one cycle. Breaker remains OPEN while this final cycle runs; if independent cycle3 FAIL, mark HUMAN_REVIEW_REQUIRED and stop automatic work. Initial QA counts0. No production repair is presently authorized, no PASS/commit/push/merge/tag.

### Repair3 current-task QA input admission

Root admits the exact existing QA-only earlyTOR artifact from accepted Task3 as a diagnostic input for the owner's currently authorized full native Task4 QA: docs/qa/evidence/TASK-0028/owner_override_5_20261004/qa/early_tor_1/early_tor_fixture.json, SHA2564995f0847781c07cb4df471c636c973df63aba05ba09ada45dc8aa5ae3fd93a2. Root independently verified these unchanged bytes. This is selection of an existing diagnostic test input under the current explicit QA request, not a new study scenario/threshold decision, reinterpretation of accepted evidence or inheritance of Task3's narrowed acceptance waiver. No saved scenario, fixture, condition, governance, protocol, source behavior or frozen obligation changes. Prior Task3 approval alone would not approve Task4.

QA may load this exact object into the private local operator catalog with unchanged saved fixed_visual_only and no_warning_control definitions and unique synthetic context, then exercise production JS authenticated WSS selection/START with normal local warning preparation and existing scheduler/services. No forced direct TOR, private field/state mutation, altered source thresholds, monkeypatch or fabricated TTC is permitted. Required fresh evidence includes actual TOR release, selected HMI or no-warning outcome, exact logged lifecycle/timing and normal diagnostic completion, plus the remaining Task4 commands/security/lifecycle cases. m8 scenario coverage must reflect its real conditional eligibility; no all-events-by45s guarantee may be asserted. No claim of saved-study TTC-trigger eligibility or full media/headset qualification follows from the diagnostic.

No production change is authorized or needed for this QA test error. Source candidate remains repair2 checkpoint23; all required gates remain. This is the same final automatic repair3/3. Research finishes exact input provenance/recipe; Root reruns frozen Pre-QA, then independent QA cycle3 under strict tiers. An unresolved required gate or cycle3 FAIL ends automatic work at HUMAN_REVIEW_REQUIRED.

## 26. Orchestrator: final cycle3 Pre-QA ready and QA handoff

Research repair3 report/provenance records exact admitted fixture/condition bytes and same-service productionWSS recipe; Root approves it as the QA correction under section25, with all original remaining gates retained. No production repair was needed.23 candidate files still match implementation/repair_2/source-checkpoint.json. Root reran unchanged frozen authority/digest959119aa784dc14c087897a7deb53febea12ace532cf93ae80ea407e6d2d384f: PRE_QA_READY64, saved pre_qa_repair_3.json. No authority/obligation/source changes.

State RESEARCHING -> DESIGN_REVIEW -> READY_FOR_PRE_QA -> READY_FOR_QA -> QA_RUNNING. Independent cycle3 uses exact diagnostic input freshly through WSS and applies saved m8 conditional eligibility honestly. Preserve all prior cycle records; strict tiers and stop first failing tier. Prove full remaining command/security/sentinel/bounds/staleness/reconnect/re-enable/shutdown and applicable baseline cases; no PASS for required unexecuted coverage. Any checkpoint reuse requires independent machine provenance; indeterminate impact expands tests. QA does not repair production. Final automatic counter3/3; if this cycle FAIL, HUMAN_REVIEW_REQUIRED and stop. No additional repair authorized.

## 27. Orchestrator: independent PASS and manual-acceptance candidate

Root verified final QA cycle3 verdict/report hashes and all23 candidate hashes. All four tiers and confidence PASS; Pre-QA64, full413 Python/5 JS,26 native security cases,3 lifecycle cycles and all required current-task cases executed. Actual productionJS/verifiedTLS reached the existing native service for every command; live sentinel had two positive controls and zero forbidden WSS dispatches. Exact post-update RESET, fresh unchanged diagnostic TOR/HMI/control/completion/logging, local/stage freshness and clean teardown pass. All3 Kit exits natural0, no owned process/endpoints/credentials remain. No browser/headset/media or stockCloudXRrelay security claim.

State QA_RUNNING -> QA_PASSED -> READY_FOR_USER. Automatic repair count3/3; final cycle PASS, breaker not tripped. Initial failure and cycles1/2 remain immutable, including QA test error and diagnostic admission. No further automatic repair is being dispatched. Current readiness supersedes earlier historical stop fields; Task4 awaits explicit manual acceptance.

Root packages only the exact23 source/docs/test files plus TASK-0029 manifest/evidence, commits and pushes the XR Task4 feature branch under the owner's explicit PASS instruction. Exclude preexisting .gitignore/Task2 sources and unrelated artifacts; retain ignored raw logs/data on disk. Preserve accepted Task3 and unaccepted Task2 evidence/refs. Do not merge xr-integration/main, create a validated tag, or mark USER_ACCEPTED. Manual steps and exact changed-file list are in orchestrator/wss_resumption_20261006/manual_acceptance.md; source hashes/QA metadata in release_candidate.json. Commit/push receipt follows actual successful Git operations.

### Source commit and packaging audit

Task4 source/manifest/evidence commit eac01998ba8f8e5591345c90e582333303d1381c contains345 scoped files, including exactly23 implementation/test/guide files; no unrelated/Task2/.gitignore changes. Root verified all23 working-source hashes against QA and a clean source-only whitespace check. Whole-history formatting warnings are confined to preserved Markdown hardbreaks and QA-probe blank EOF lines. The initial receipt-generation check stopped on those additional historical formatting warnings before the commit; postcommit/prepush scope/hash verification completed and is recorded in git_packaging_review.json. A follow-up audit commit preserves this receipt without rewriting history. Push remains to the Task4 branch only; integration/main unchanged and manual acceptance pending.

## 28. Researcher manual acceptance and accepted baseline integration

On 2026-10-07 UTC the researcher states: "I manually accept this task. Preserve all accepted evidence, QA results, branch history, and architecture decisions" and requests XR Integration Task5 from the latest accepted xr-integration. Task4 is USER_ACCEPTED. Prior QA cycles, final PASS, architecture/design decisions, acceptedsource and raw evidence are preserved without modification or reinterpretation. Original active manifest bytes and full prior-evidence/source hash snapshot are saved additively in orchestrator/manual_acceptance_20261007/.

Only current manifest status and this appended acceptance record change; move the accepted manifest to docs/tasks/completed. Save acceptance-only history on the Task4 branch, then fast-forward accepted xr-integration to that branch before creating the Task5 branch. No main change or validated tag; no Task2 acceptance or source repair. Task5 remains separate and will require independent QA and later manual acceptance before its own integration. Earlier pending acceptance and no-merge paragraphs are historical and superseded only for accepted Task4.
