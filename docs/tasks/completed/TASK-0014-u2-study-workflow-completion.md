# TASK-0014 - U2 Bounded Study Workflow Completion

**Status:** USER_ACCEPTED  
**Created:** 2026-09-11  
**Owner:** Orchestrator  
**Baseline version:** accepted U1 checkpoint `f367278dafd1bc679ecbc2e4c8e033c7c880e703`; TASK-0002 R2 parent

## 1. Researcher request

Start U2 under TASK-0002 from accepted U1. Create one bounded task, use existing governance/harness, preserve accepted F1-F4, U1, runtime modes and authority. Use Research only if R2 is insufficient. Run normal anchored Pre-QA and independent QA including real Kit for runtime/UI. No new routing/session-continuity machinery, hardware/vendor integrations, transports, RL/training, unrelated harness redesign, U3/later work, or push. If PASS stop at READY_FOR_USER and report scope, QA, Kit runs, limitations, files, proposed commit message.

## 2. Purpose / user value

Enable a local researcher to construct/select supported Study definitions, validate/preflight, explicitly resolve/freeze/arm/run through StudyService, inspect recorded evidence read-only, and check a deployment without editing core simulation code.

## 3. Classification and scope

**task_class:** `CLASS_B`
**classification_rationale:** Existing approved R2 application/UI workflow; researcher explicitly permits Research omission where R2 sufficient. No new runtime boundary, device capability, or exact ACTIVE CLASS A pattern. Full applicable QA required for interacting UI/service/files.
**allow_list_pattern_id:** `N/A`
**allow_list_pattern_version:** `N/A`
**affected_domains:** application workflow, local Study draft storage, researcher UI, privacy projections, read-only replay/deployment inspection, tests/docs
**protected_domains:** accepted F1-F4/U1 core, scientific definitions, participant data, scene, control authority/modes, harness/memory
**expected_file_scope:** new study_workflow.py; optional narrow StudyService methods; scenario_editor.py; extension.py only if required for same-window view visibility; tools/study_control.py; tests/test_study_workflow.py, tests/test_study_service.py; docs/U2_WORKFLOW.md; optional source fixtures under examples/u2/; this task, Orchestrator anchor, QA evidence. No other production edits.
**known_pattern_reused:** `None`

### In scope

- Source-preserved, exclusive/non-overwriting local Study bundles using existing versioned contracts and explicit Scenario/Condition/LabProfile/scene sources; stable validation and explicit mode/seed/plan ID.
- Compact researcher Studio controls on existing editor/service; validate, preflight, resolve, arm and run supported local trial, reset/abort via existing service. Authoring must reject changes while armed/running rather than mutate frozen plan.
- Application-owned participant projection with no study identity/condition/provider/diagnostics; optional allowlisted read-only observer projection and researcher command guard. Preserve approved Condition HMI and participant wording; never fabricate participant instructions. One UI/manager owner with existing shutdown.
- Preflight UX separates definition/capability readiness from live scene/backend/provider/storage checks; unknown checks remain explicit unavailable/blocking for run, no offline report falsely claims live readiness.
- Read-only recorded-event/metadata inspection with explicit provenance/digests and limitations; no playback/control reconstruction/equivalence claims or mutation of source data.
- Bounded local deployment checks for package layout/version, configured saved scene/interface, writable configured draft/output location via non-overwriting temporary probe; no installer/network/dependency redesign.
- Existing CLI extensions only as thin local application clients if useful.

### Out of scope

All user exclusions above; richer assignment/randomization builder, Condition/Scenario semantics changes, participant wording, replay playback, new control/routing/security framework, network sessions, actual hardware, clean-machine installer/lab certification, new providers and later roadmap.

## 4. Protected baseline behavior

Accepted U1 and F1-F4 source contracts, schemas/digests, ScenarioManager/PlatformRuntime, modes, world/traffic/PhysX ego, authority, device/time lifecycle and logging remain unchanged. Legacy editor trial controls remain compatible. HMI and scientific semantics unchanged. Drafts and participant logs never overwritten; inspections read-only. Sole manager/update ownership and deterministic reset/shutdown/re-enable retained. No push, merge, tag, or commit without further authorization.

## 5. Researcher-controlled decisions

Existing source values only; no new assignment, DV, threshold, calibration/loss policy, HMI intensity, prompts, participant wording, or safety behavior. Actual hardware/lab deployment and deeper replay remain deferred.

## 6. Acceptance criteria

- [x] AC-1 Supported source bundles construct/select/save/load without core edits, preserve raw source, use existing contracts, and never overwrite an existing bundle; malformed or incompatible sources fail closed.
- [x] AC-2 Compact UI drives validate/preflight/explicit mode and resolve/freeze/arm/run through the existing StudyService; authoring is blocked while frozen; existing legacy behavior remains compatible.
- [x] AC-3 Participant and observer projections are application-allowlisted; no participant/session IDs, condition/assignment/provider/private data/diagnostics escape. Read-only clients cannot invoke researcher lifecycle commands through the workflow surface.
- [x] AC-4 Preflight reports objective definition/binding and live scene/backend/provider/storage status; unavailable/failed run prerequisites block arming; no hidden fallback or mode change.
- [x] AC-5 Replay inspection reads actual existing log envelopes/metadata, handles malformed/incomplete data safely, reports provenance and limits, and never changes source files or claims PhysX reproduction.
- [x] AC-6 Deployment checks identify invalid package/version/interface/location and explicitly distinguish local checks from clean-machine/lab/hardware acceptance.
- [x] AC-7 Offline checks, real Kit smoke, full applicable legacy/U1/runtime regression and U2 GUI workflow, view isolation, active edit rejection, repeated reset/abort/re-enable, bad source/storage/replay cases pass independently.
- [x] AC-8 Actual diff stays within approved scope and preserves architecture/foundation/harness anchors; no excluded integrations or later work.

### Frozen Pre-QA obligations

**pre_qa_schema:** `llm_pda_pre_qa_v1`
**pre_qa_obligations_frozen:** YES
**pre_qa_freeze_authority:** Orchestrator under explicit bounded U2 authorization
**pre_qa_task_revision:** `U2-R1`
**pre_qa_source_commit:** `f367278dafd1bc679ecbc2e4c8e033c7c880e703`
**pre_qa_researcher_approval_reference:** `U2-WORKFLOW-AUTHORIZATION-2026-09-11`
**pre_qa_obligation_digest:** `19ba3c29cbb56286f61e60e6550ce7a07c840b2693210121980984fd469e038b`

Approved read-only anchor: `docs/qa/pre_qa_anchors/TASK-0014-v1.json`.
Expected canonical anchor SHA-256: `e0512b24c3c33da804512c2bb8cb77bf7cd30834855115fb386830e7dfb6c55b`, independently retained by Orchestrator and supplied in specialist handoff. Implementation must not edit anchor or frozen obligations.

```json
{"schema":"llm_pda_pre_qa_v1","task_id":"TASK-0014","obligations":[{"requirement_id":"PREQA-001","description":"U2 application workflow exists","verification_type":"file_exists","target":"extension/llm_pda.simulator/llm_pda_simulator/study_workflow.py","required":true},{"requirement_id":"PREQA-002","description":"Workflow or protected regression passes","verification_type":"test_passes","target":"tests.test_study_workflow","required":true},{"requirement_id":"PREQA-003","description":"Workflow or protected regression passes","verification_type":"test_passes","target":"tests.test_study_service","required":true},{"requirement_id":"PREQA-004","description":"Workflow or protected regression passes","verification_type":"test_passes","target":"tests.test_platform_runtime","required":true},{"requirement_id":"PREQA-005","description":"Workflow or protected regression passes","verification_type":"test_passes","target":"tests.test_platform_contracts","required":true},{"requirement_id":"PREQA-006","description":"Workflow or protected regression passes","verification_type":"test_passes","target":"tests.test_runtime_modes","required":true},{"requirement_id":"PREQA-007","description":"Workflow or protected regression passes","verification_type":"test_passes","target":"tests.test_ego_control_authority","required":true},{"requirement_id":"PREQA-008","description":"Workflow or protected regression passes","verification_type":"test_passes","target":"tests.test_device_contracts","required":true},{"requirement_id":"PREQA-009","description":"Workflow or protected regression passes","verification_type":"test_passes","target":"tests.test_device_hub","required":true},{"requirement_id":"PREQA-010","description":"Workflow or protected regression passes","verification_type":"test_passes","target":"tests.test_time_mapping","required":true},{"requirement_id":"PREQA-011","description":"Workflow or protected regression passes","verification_type":"test_passes","target":"tests.test_simulated_device_adapter","required":true},{"requirement_id":"PREQA-012","description":"Workflow or protected regression passes","verification_type":"test_passes","target":"tests.test_experiment_logger","required":true},{"requirement_id":"PREQA-013","description":"Workflow or protected regression passes","verification_type":"test_passes","target":"tests.test_world_control","required":true},{"requirement_id":"PREQA-014","description":"Workflow or protected regression passes","verification_type":"test_passes","target":"tests.test_traffic_provider","required":true},{"requirement_id":"PREQA-015","description":"Workflow or protected regression passes","verification_type":"test_passes","target":"tests.test_scenario_manager_authority","required":true},{"requirement_id":"PREQA-016","description":"Workflow or protected regression passes","verification_type":"test_passes","target":"tests.test_scenario_manager_seams","required":true},{"requirement_id":"PREQA-017","description":"Supported workflow and limitations documented","verification_type":"file_exists","target":"docs/U2_WORKFLOW.md","required":true},{"requirement_id":"PREQA-018","description":"Accepted architecture/foundation or harness unchanged","verification_type":"path_unchanged","target":"docs/tasks/active/TASK-0002-target-modular-platform-architecture.md","required":true,"reference":"f367278dafd1bc679ecbc2e4c8e033c7c880e703"},{"requirement_id":"PREQA-019","description":"Accepted architecture/foundation or harness unchanged","verification_type":"path_unchanged","target":"docs/tasks/completed/TASK-0013-u1-device-time-integration-foundation.md","required":true,"reference":"f367278dafd1bc679ecbc2e4c8e033c7c880e703"},{"requirement_id":"PREQA-020","description":"Accepted architecture/foundation or harness unchanged","verification_type":"path_unchanged","target":"scenes/highway_v4_physics.usda","required":true,"reference":"f367278dafd1bc679ecbc2e4c8e033c7c880e703"},{"requirement_id":"PREQA-021","description":"Accepted architecture/foundation or harness unchanged","verification_type":"path_unchanged","target":"docs/USD_PATHS.md","required":true,"reference":"f367278dafd1bc679ecbc2e4c8e033c7c880e703"},{"requirement_id":"PREQA-022","description":"Accepted architecture/foundation or harness unchanged","verification_type":"path_unchanged","target":"extension/llm_pda.simulator/llm_pda_simulator/platform_contracts.py","required":true,"reference":"f367278dafd1bc679ecbc2e4c8e033c7c880e703"},{"requirement_id":"PREQA-023","description":"Accepted architecture/foundation or harness unchanged","verification_type":"path_unchanged","target":"extension/llm_pda.simulator/llm_pda_simulator/platform_runtime.py","required":true,"reference":"f367278dafd1bc679ecbc2e4c8e033c7c880e703"},{"requirement_id":"PREQA-024","description":"Accepted architecture/foundation or harness unchanged","verification_type":"path_unchanged","target":"extension/llm_pda.simulator/llm_pda_simulator/scenario_manager.py","required":true,"reference":"f367278dafd1bc679ecbc2e4c8e033c7c880e703"},{"requirement_id":"PREQA-025","description":"Accepted architecture/foundation or harness unchanged","verification_type":"path_unchanged","target":"extension/llm_pda.simulator/llm_pda_simulator/runtime_mode.py","required":true,"reference":"f367278dafd1bc679ecbc2e4c8e033c7c880e703"},{"requirement_id":"PREQA-026","description":"Accepted architecture/foundation or harness unchanged","verification_type":"path_unchanged","target":"extension/llm_pda.simulator/llm_pda_simulator/ego_control_authority.py","required":true,"reference":"f367278dafd1bc679ecbc2e4c8e033c7c880e703"},{"requirement_id":"PREQA-027","description":"Accepted architecture/foundation or harness unchanged","verification_type":"path_unchanged","target":"extension/llm_pda.simulator/llm_pda_simulator/device_contracts.py","required":true,"reference":"f367278dafd1bc679ecbc2e4c8e033c7c880e703"},{"requirement_id":"PREQA-028","description":"Accepted architecture/foundation or harness unchanged","verification_type":"path_unchanged","target":"extension/llm_pda.simulator/llm_pda_simulator/device_hub.py","required":true,"reference":"f367278dafd1bc679ecbc2e4c8e033c7c880e703"},{"requirement_id":"PREQA-029","description":"Accepted architecture/foundation or harness unchanged","verification_type":"path_unchanged","target":"extension/llm_pda.simulator/llm_pda_simulator/time_mapping.py","required":true,"reference":"f367278dafd1bc679ecbc2e4c8e033c7c880e703"},{"requirement_id":"PREQA-030","description":"Accepted architecture/foundation or harness unchanged","verification_type":"path_unchanged","target":"extension/llm_pda.simulator/llm_pda_simulator/simulated_device_adapter.py","required":true,"reference":"f367278dafd1bc679ecbc2e4c8e033c7c880e703"},{"requirement_id":"PREQA-031","description":"Accepted architecture/foundation or harness unchanged","verification_type":"path_unchanged","target":"extension/llm_pda.simulator/llm_pda_simulator/experiment_logger.py","required":true,"reference":"f367278dafd1bc679ecbc2e4c8e033c7c880e703"},{"requirement_id":"PREQA-032","description":"Accepted architecture/foundation or harness unchanged","verification_type":"path_unchanged","target":"extension/llm_pda.simulator/llm_pda_simulator/hmi.py","required":true,"reference":"f367278dafd1bc679ecbc2e4c8e033c7c880e703"},{"requirement_id":"PREQA-033","description":"Accepted architecture/foundation or harness unchanged","verification_type":"path_unchanged","target":"extension/llm_pda.simulator/llm_pda_simulator/warning_decision.py","required":true,"reference":"f367278dafd1bc679ecbc2e4c8e033c7c880e703"},{"requirement_id":"PREQA-034","description":"Accepted architecture/foundation or harness unchanged","verification_type":"path_unchanged","target":"extension/llm_pda.simulator/llm_pda_simulator/condition_model.py","required":true,"reference":"f367278dafd1bc679ecbc2e4c8e033c7c880e703"},{"requirement_id":"PREQA-035","description":"Accepted architecture/foundation or harness unchanged","verification_type":"path_unchanged","target":"extension/llm_pda.simulator/llm_pda_simulator/scenario_model.py","required":true,"reference":"f367278dafd1bc679ecbc2e4c8e033c7c880e703"},{"requirement_id":"PREQA-036","description":"Accepted architecture/foundation or harness unchanged","verification_type":"path_unchanged","target":"tools/qa/qa_harness.py","required":true,"reference":"f367278dafd1bc679ecbc2e4c8e033c7c880e703"},{"requirement_id":"PREQA-037","description":"Accepted architecture/foundation or harness unchanged","verification_type":"path_unchanged","target":"tools/qa/run_runtime_probe.ps1","required":true,"reference":"f367278dafd1bc679ecbc2e4c8e033c7c880e703"},{"requirement_id":"PREQA-038","description":"Accepted architecture/foundation or harness unchanged","verification_type":"path_unchanged","target":"docs/qa/qa_harness_config.json","required":true,"reference":"f367278dafd1bc679ecbc2e4c8e033c7c880e703"},{"requirement_id":"PREQA-039","description":"Accepted architecture/foundation or harness unchanged","verification_type":"path_unchanged","target":"docs/memory/repository_memory_v1.json","required":true,"reference":"f367278dafd1bc679ecbc2e4c8e033c7c880e703"}]}
```

## 7. Research / Solution Design

**Research Agent status:** NOT_REQUIRED_BY_EXPLICIT_TASK_BOUNDED_EXCEPTION

TASK-0002 R2.11/R2.15/R2.16/R2.17 is sufficient. Implement a small application workflow helper importing pure existing contracts/StudyService, owning local bundle I/O, privacy projections, replay and deployment reports. UI delegates file/application operations to this helper and keeps existing single StudyService/manager. Existing core files are frozen. Accept LabProfile v1/v2 explicitly. Source data is separate from immutable resolved plans. No invented runtime readiness: use actual manager/service/provider/scene information; unavailable observations report unavailable. Use existing temporary storage semantics safely. Local role projections are an application boundary, not an OS/network authentication claim. Replay is inspection of existing actual outcomes only.

Implementation may choose names/UI layout inside exact file scope, but all ACs and frozen obligations apply. If existing API cannot satisfy scope, return DESIGN_BLOCKER to Orchestrator rather than changing core. QA must independently exercise GUI construction/callbacks and full Study rehearsal in Kit, plus privacy, frozen edits, source failures, replay, deployment, reset/abort/re-enable and accepted U1 cases. Keep logs on disk; no old FAIL evidence erased.

## 8. Orchestrator design decision

**Decision:** APPROVED
**Approved design revision:** U2-R1
**Acceptance criteria frozen:** YES

Research omission is scoped only to this task under explicit user instruction and sufficient approved R2. Full applicable independent QA required. Existing untracked extension/llm_pda.simulator.zip predates U2 and must remain excluded.

## 9. Implementation record

**Implementation Agent status:** READY_FOR_PRE_QA

### Files changed

- Added extension/llm_pda.simulator/llm_pda_simulator/study_workflow.py.
- Changed extension/llm_pda.simulator/llm_pda_simulator/study_service.py (read-only readiness/output-root observations only).
- Changed extension/llm_pda.simulator/llm_pda_simulator/scenario_editor.py.
- Added tests/test_study_workflow.py; changed tests/test_study_service.py.
- Added docs/U2_WORKFLOW.md.
- Updated this Implementation record/status; implementation logs under docs/qa/evidence/TASK-0014/implementation/.
- Generated ignored development package dist/llm_pda.simulator-0.8.0.zip; preexisting extension/llm_pda.simulator.zip untouched/excluded.

### Implementation summary

Added explicit five-source local draft selection, transactional compatibility validation, exclusive non-overwriting bundle save and digest-verified raw-byte-preserving load. A pure checker permits repeatable definition validation/preflight without changing authoritative lifecycle. Studio resolves/arms/runs the existing StudyService with explicit mode, seed and plan ID, and logs the resolved Condition ID. Read-only actual backend/scene/provider observations and actual logger-root/draft storage probes block unavailable/failed live prerequisites.

Existing-window Participant/Observer views hide the entire researcher console including view selectors; workflow and legacy callbacks reject read-only commands. Participant adds no wording/HMI; existing HMI remains sole owner. Observer exposes only application state. Frozen legacy edits/previews/start are rejected. Reset retains the exact ARMED plan; abort permits authoring. Orchestrator approved existing compatibility abort only for RESOLVED recovery (typed abort excludes it); other states use typed abort.

Researcher-only recording inspection consumes actual event/session envelopes with source digests, actual metadata/events, completion and explicit missing plan/control reconstruction limits. Local deployment checks cover package version/layout, configured saved scene/interfaces and exclusive storage probes. OpenUSD composition inspects exact paths when available; offline named declarations never claim exact composition readiness. No accepted core, harness, scene, anchor, obligations or scientific definitions changed.

### Tests added/updated

- 16 deterministic workflow tests: byte/digest roundtrip and non-overwrite, tampering/bad schema transactionality, repeatable offline truthfulness, exact frozen lifecycle/reset/abort/reload, resolved recovery, invalid arguments, provider/scene failures, explicit v2 parsing/required-device unavailability, allowlisted views/command guards, storage safety, actual/malformed/incomplete/session inspection, deployment failures/composition unavailability and GUI visibility/legacy guard structure.
- 2 StudyService observation tests verify missing/offline attributes remain unavailable and lifecycle/manager are untouched.

### Commands executed

- python tools/validate_project.py: PASS (v0.8.0; 30 modules compiled; 8 scenarios; 5 conditions).
- python tools/validate_usd_paths.py scenes/highway_v4_physics.usda: PASS (ASCII fallback).
- python -m unittest discover -s tests -v: PASS (205 tests; final run 8.277 s).
- python tools/build_extension.py: PASS.
- git diff --check: PASS; only routine CRLF normalization warnings.

Raw logs: docs/qa/evidence/TASK-0014/implementation/validate_project.log, validate_usd_paths.log, unittest.log, build_extension.log.

Development package version: 0.8.0.
Package SHA-256: 64dca837ecfd2301fe06690e36a5197e6835b6882b1f5a67ce0e7b9e5bebaeb1.

### Deviations / blockers

None. Narrow lifecycle reuse was explicitly approved by Orchestrator and is documented above. Required device readiness is unavailable/blocking through bounded Studio observations; accepted U1 service/device flows are preserved. Without OpenUSD exact saved-stage composition remains unavailable. Views are application isolation, not authentication; researcher restores view via active editor.set_application_role("researcher"). Replay is inspection only; no hardware/lab/clean-machine certification. No implementation Kit run or self-QA claim; independent real Kit/full applicable regression remains required.

### Implementation handoff

READY_FOR_PRE_QA: YES
READY_FOR_QA: NO (Orchestrator anchored readiness gate and independent QA pending).

## 10. QA record

**QA Agent status:** COMPLETE  
**QA cycle:** 4  
**Overall verdict:** PASS

### QA cycle 1 - independent initial QA (2026-09-12 UTC)

- Independent anchored readiness: PRE_QA_READY, all 39 obligations; supplied canonical SHA-256 e0512b24c3c33da804512c2bb8cb77bf7cd30834855115fb386830e7dfb6c55b and obligation digest 19ba3c29cbb56286f61e60e6550ce7a07c840b2693210121980984fd469e038b match; exact TASK-0014/U2-R1/accepted source/approval tuple verified by unchanged gate.
- Tier 1: validate_project, validate_usd_paths, unittest discovery (205 tests, 8.262 s), build_extension all exit 0. git diff --check PASS. Candidate SHA-256 matches 64dca837ecfd2301fe06690e36a5197e6835b6882b1f5a67ce0e7b9e5bebaeb1. Independent actual scope has no violations; preexisting untracked extension/llm_pda.simulator.zip preserved/excluded.
- Tier 2: real llmpda.sim 0.1.0 / Kit 110.2.0+feature.342835.698af100.gl, scenes/highway_v4_physics.usda, exact repository extension. Fresh run 20260912T054557084Z-97ec566329b74ce88e72538922272f89, own PID 34440. Ten internal smoke checks PASS (application, scene, prims, extension/provenance, play/stop, reopen/reset/state). Probe finalized; timeline stopped; stage close succeeded; post-quit and pre-shutdown observed; observers released 2 to 0.
- Required clean process shutdown FAILED: at 2026-09-12T05:46:05Z native carb HandleDatabase.h(1262) HandleDatabase::release assertion ((prev & kRefMask) >= 1), precondition failure: `mapped` is already destroyed. Process remained active after shutdown callbacks. Unchanged wrapper owns bounded 180 s timeout/forced termination; authoritative wrapper terminal status FAIL at 2026-09-12T05:48:57.9243361Z: timed_out=true, termination_kind=FORCED, forced_termination=true, has_exited=true, process_exit_code=-1. Wrapper exit 1; own PID no longer active. Full raw Kit log copied; terminal facts retained in wrapper_evidence.json.
- Tier 3 full F1-F4/U1 regression/U2 GUI workflow/privacy/replay/deployment acceptance: NOT_EXECUTED because Tier 2 failed.
- Tier 4 edge/adversarial tests: NOT_EXECUTED because earlier tier failed. No old PASS reuse and no production/test repairs.
- Evidence root: docs/qa/evidence/TASK-0014/qa_cycle_1/. Full stdout/stderr smoke_launcher.log and copied raw Kit log plus probe/lifecycle/wrapper evidence in tier2_smoke/run ID directory. Independent gate and scope/fingerprint JSON plus four offline raw logs retained.
- Failure classification recommendation: ENVIRONMENT_ERROR, native Kit shutdown assertion; production cause is not established. Orchestrator routes; QA does not retry.
- Approved nonblocking scope limitations remain required-device Studio readiness unavailable; no replay playback, clean-machine, hardware/lab certification. These do not excuse failed required clean shutdown.
### QA cycle 2 - routed unchanged-candidate reproduction (2026-09-12 UTC)

**Verdict:** FAIL. **Failure classification recommendation:** TEST_ERROR.

- Independent readiness PRE_QA_READY (39 obligations, supplied exact canonical digest/approval tuple and candidate equality verified). Tier 1 four required commands exit 0; 205 tests in 8.284 s; production fingerprints all equal cycle 1, package SHA-256 unchanged. Evidence independent_pre_qa.json and independent_candidate_freeze.json.
- Tier 2 real Kit fresh smoke PASS, run 20260912T055037665Z-6c52c36dfb5a4793bab96daca2649d07, own PID 14444, natural zero exit, no timeout/forced termination, zero unexpected errors, all unchanged wrapper gates PASS. Absolute evidence root/file-backed hidden wrapper. Cycle 1 native shutdown assertion did not recur in this single run; no cause claimed.
- Tier 3 fresh actual GUI probe FAIL, run 20260912T055231135Z-7d4ba15bc155431791b87c8cffe76eec at 2026-09-12T05:52:38Z. Exact repository provenance, saved scene, one actual extension GUI construction and SELECT SOURCES passed. QA-only ownership assertion then used nonexistent service._manager; actual service stores manager at service._runtime._manager. AttributeError: 'StudyService' object has no attribute '_manager', task_0014_kit_probe.py line 638. No production failure established. Kit natural exit 1, no timeout/forced termination; timeline stopped/stage closed and created manager shutdown succeeded.
- Remaining Tier 3 full accepted F1-F4/U1 and U2 lifecycle/privacy/recording/deployment assertions NOT_EXECUTED after first failure. Tier 4 NOT_EXECUTED. No candidate, implementation test, harness, anchor, obligation or criterion edits; no self-retry. Exact QA probe correction requires Orchestrator routing.
- Complete evidence/logs preserved under docs/qa/evidence/TASK-0014/qa_cycle_2/: four offline logs; smoke_stdout/stderr, smoke probe/lifecycle/final wrapper/raw Kit log; tier3 stdout/stderr and tier3_kit/run ID probe/final wrapper/raw Kit log; fresh QA probe/wrapper assets and launcher records.
- Approved limitations unchanged: required-device readiness unavailable through bounded Studio; inspection only, no replay playback or clean-machine/hardware/lab certification.
### QA cycle 3 - routed QA-only manager-access repair (2026-09-12 UTC)

**Verdict:** FAIL. **Failure classification recommendation:** TEST_ERROR (cached class identity after extension reload; production failure not established).

- Fresh exact QA repair in new cycle-owned probe: all service._manager references corrected to service._runtime._manager. Reviewed actual UI callback names, _set_combo_index, status enum values, armed_plan and logger Path/report keys. Run-scoped el/se/paths EXPERIMENT_DIR references consistently isolated actual logger/probe storage and were restored. No candidate/test/harness/anchor/obligation/criterion edits.
- Independent anchored gate PRE_QA_READY (39 obligations, externally supplied canonical digest/tuple/equality match). Four Tier 1 checks exit 0, 205 unit tests PASS; candidate before/after runtime production fingerprints and package SHA-256 remain exact unchanged.
- Fresh Tier 2 smoke PASS, absolute evidence and hidden file-backed wrapper, natural exit 0, no timeout/forced termination or unexpected errors. Initial cycle 1 native assertion did not recur; this is no root-cause proof.
- Tier 3 full applicable runtime PASS: run 20260912T055545811Z-f780e5fcaace42d59bd86c35a0ad08aa, 122 checks, natural exit 0, zero unexpected errors. Actual extension GUI constructed once, same service/manager ownership, exact source save/load/raw bytes, repeated pure validation/preflight, explicit VALIDATION mode/seed/plan, resolve/arm/run, frozen source and legacy guards, actual Participant/Observer whole-console visibility and allowlisted projections, all workflow/legacy read-only command rejection, RESET same exact ARMED plan, actual reset envelope inspection/digest/source immutability, repeated run/abort and RESOLVED recovery, exact saved USD composition/package/storage checks passed. Fresh accepted U1 participant/control/TOR/reset, deterministic mapped devices/nonoverwriting complete recordings, required loss abort/optional degradation/reconnect/cleanup/re-enable passed. Numeric six-actor displacement/ramp/reset/stale lease authority F3 checks and full accepted F4 modes/control/authority/lifecycle/cleanup/stage-reopen checks passed (fresh helper only replaced standalone quit scheduling with returned result; assertions unchanged).
- Tier 4 FAIL: run 20260912T055657305Z-75a0a4a9fb7742599645124363da1fd7, 83 checks (82 PASS before final failure), natural exit 1, no timeout/forced termination. Fresh accepted U1 adversarial malformed values/forgery/epoch/revision/mapping/unmapped-time/burst/error-abort/rollback/order cases passed. U2 actual GUI malformed source/digest transactionality, exclusive existing bundle save, missing exact live path/provider/required-device unavailable/storage mismatch arming rejection, three repeated run/reset/exact-plan/abort loops and old manager subscription/leases/device-hub shutdown passed.
- Final required assertion u2_edge_reenable_one_new_gui failed: expected one new UI owner with old callbacks absent; observed cached-class filtered count 0. QA-only task_0014_edge_probe.py line 794 uses isinstance(x, se.ScenarioEditor) on pre-reload cached module/class after extension disable/re-enable. Kit logs show fresh Python module import/on_startup/Startup completed successfully, no production traceback. Cached class identity is not a reliable cross-reload inventory. Valid new GUI ownership count remains NOT_EXECUTED; no PASS claimed for final re-enable acceptance. Stop after first failure, no self-retry.
- Evidence preserved under docs/qa/evidence/TASK-0014/qa_cycle_3/: gate, four offline logs, before/after candidate hashes, fresh QA probes/helpers/wrappers, launcher records and full stdout/stderr/raw Kit logs plus probe/wrapper evidence for three real Kit runs (smoke, Tier3, Tier4). Own launched Kit instances exited; shared Hub preserved.
- Approved limitations unchanged: required-device readiness unavailable through bounded Studio; recorded evidence inspection only; no replay playback or clean-machine/hardware/lab certification. Prior native shutdown FAIL remains preserved and undiagnosed.
### QA cycle 4 - final authorized QA-only current-class repair (2026-09-12 UTC)

**Verdict:** PASS. **QA Agent status:** COMPLETE. **Failure classification:** NONE for this cycle.

Exact fresh QA-only correction imports the current scenario_editor module after extension reload and counts instances of the current class, preserving the same one-new-GUI/subscription/old-owner-cleanup assertion. Remaining pre-reload references only shut down the retained old editor and restore its run-scoped globals; no further cached-class inventory occurs. exact_qa_repair_diff.json records this narrow change. No candidate, implementation-test, harness, anchor, obligation or acceptance edits.

- Independent anchored PRE_QA_READY: all 39 required obligations, caller-supplied canonical digest e0512b24c3c33da804512c2bb8cb77bf7cd30834855115fb386830e7dfb6c55b, obligation digest 19ba3c29cbb56286f61e60e6550ce7a07c840b2693210121980984fd469e038b and exact approved tuple/equality verified.
- Tier 1 PASS: python tools/validate_project.py; python tools/validate_usd_paths.py scenes/highway_v4_physics.usda; python -m unittest discover -s tests -v (205 tests, 8.413 s); python tools/build_extension.py. All exit 0. git diff --check PASS. Production before/after fingerprints unchanged; ZIP SHA-256 64dca837ecfd2301fe06690e36a5197e6835b6882b1f5a67ce0e7b9e5bebaeb1 unchanged; preexisting extension/llm_pda.simulator.zip preserved/excluded.
- Tier 2 fresh real Kit smoke PASS, ten required checks plus full natural-exit/error/lifecycle gates, exact repository source and saved scene, absolute evidence/file-backed hidden wrapper. Natural exit 0, no timeout/force, no unexpected errors.
- Tier 3 fresh full applicable runtime PASS, 122 assertions: actual extension GUI construction and corrected ownership; five explicit source paths/save/load/raw source/bundle immutability; repeated pure definition validation/preflight; explicit mode/seed/plan freeze/arm/run; frozen workflow and legacy edit/preview/start rejection; actual whole-console Participant/Observer hiding including selectors/private metadata and allowlisted projections; every workflow/legacy read-only command rejected; exact ARMED plan after reset; actual recorded reset envelopes/source digest/completion/limits and read-only inspection; repeat run/abort and RESOLVED recovery; actual composed saved scene/package/storage deployment. Accepted U1 legacy/F1-F4 parity, TOR/manual/no-warning, deterministic reset/log finalization/nonoverwrite, mapped simulated device samples, required loss one-shot abort, optional degraded continuity, reconnect and idempotent shutdown/re-enable; F3 six-actor displacement/speed ramp/deterministic reset/stale write lease rejection; full accepted F4 runtime modes/ego authority/TOR/manual/reset/logging/shutdown/stage reopen/extension re-enable passed freshly.
- Tier 4 fresh PASS, all 83 assertions. Accepted U1 malformed/secret values, forged plan, invalid order/epochs/revisions/mapping, unmapped time, bounded burst, adapter errors/one-shot abort, connect rollback and reset/abort cleanup order passed. Actual U2 GUI malformed source and tampered bundle draft preservation, existing save nonoverwrite, missing exact selected USD path and requested provider fail closed, required-device unavailability truthful/blocking, actual logger output root mismatch blocks arming, three repeated run/reset/exact ARMED plan/abort loops, old manager subscription/leases/hub release and exactly one new subscribed GUI after reload passed (observed count 1).
- Final confidence fresh real Kit unchanged-harness smoke PASS: natural exit 0, no timeout/force/unexpected errors, all lifecycle/observer-release gates PASS.
- All AC-1 through AC-8 PASS through applicable independent offline/actual runtime/edge checks above. Required NOT_EXECUTED: none. PASS reuse: none. All own Kit instances exited; shared Hub preserved. Four fresh Kit runs this cycle, ten total across preserved cycles.

#### Full Kit attempt history (including preserved failures)

| QA cycle / run | Run ID | Verdict | Kit exit | Forced |
|---|---|---|---:|---|
| 1 smoke | 20260912T054557084Z-97ec566329b74ce88e72538922272f89 | FAIL native shutdown | -1 | yes, 180 s timeout |
| 2 smoke | 20260912T055037665Z-6c52c36dfb5a4793bab96daca2649d07 | PASS | 0 | no |
| 2 Tier 3 | 20260912T055231135Z-7d4ba15bc155431791b87c8cffe76eec | FAIL QA attribute | 1 | no |
| 3 smoke | 20260912T055447417Z-81a7b11fca6148c9b97bd889b44b80c1 | PASS | 0 | no |
| 3 Tier 3 | 20260912T055545811Z-f780e5fcaace42d59bd86c35a0ad08aa | PASS | 0 | no |
| 3 Tier 4 | 20260912T055657305Z-75a0a4a9fb7742599645124363da1fd7 | FAIL QA cached class | 1 | no |
| 4 smoke | 20260912T055922169Z-cf07090fce204747bf3d945173eb39ca | PASS | 0 | no |
| 4 Tier 3 | 20260912T055949042Z-b4565bcf7fab4552badc62415f9c43a5 | PASS | 0 | no |
| 4 Tier 4 | 20260912T060021585Z-39759b74a7794812bc326e8c5ce25c1e | PASS | 0 | no |
| 4 final confidence | 20260912T060112135Z-95c35ca9712348ef99f9cd255a2286aa | PASS | 0 | no |

Evidence root: docs/qa/evidence/TASK-0014/qa_cycle_4/. qa_summary.json and all_kit_runs.json hold concise verdict/history; independent_pre_qa.json, independent_candidate_freeze.json and independent_candidate_after_runtime.json hold trust/hash checks. Four offline logs; QA-only probes/helper/wrappers/exact repair audit; launcher files and complete raw stdout/stderr/Kit logs/probe/lifecycle/wrapper JSON for smoke, Tier3, Tier4 and final confidence are preserved. All cycles 1-3 failures/raw evidence remain intact.

Approved limitations: required-device readiness unavailable/blocking through bounded Studio while accepted U1 device cases passed; recorded evidence inspection only, no replay playback/PhysX reconstruction/equivalence; no clean-machine/hardware/lab certification. Initial native Carb shutdown assertion did not recur in later runs, including final confidence; its cause remains unproven, with original FAIL/logs preserved. PASS permits researcher testing, not a validated release tag; manual researcher Omniverse acceptance remains required.
## 11. Orchestrator routing decision

**Route:** READY_FOR_USER_AFTER_QA_CYCLE_4_PASS

**QA-triggered repair/retry cycles used:** 3 / 3

**Retry circuit breaker:** OPEN

Reason/evidence:

Orchestrator ran all 39 frozen obligations: PRE_QA_READY. Evidence: docs/qa/evidence/TASK-0014/pre_qa_readiness.json. Independently retained expected canonical anchor SHA-256 e0512b24c3c33da804512c2bb8cb77bf7cd30834855115fb386830e7dfb6c55b. Full independent tiers including real Kit GUI/runtime; no PASS reuse requested. Initial QA cycle consumes zero repairs.

Count the initial QA failure as zero. Increment once when dispatching the first specialist for each
QA-triggered rework; all Research/Implementation/QA handoffs within that rework are one cycle. If cycle 3
also ends in QA FAIL, set status to `HUMAN_REVIEW_REQUIRED`, set the breaker to `TRIPPED`, stop automatic
specialist dispatches, and wait for researcher direction.

## 12. Researcher handoff

**Ready for researcher:** YES; READY_FOR_USER after independent QA cycle 4 PASS.

Implemented bounded U2: exact five-source Study bundles with byte preservation/non-overwrite, compact same-window Studio through existing StudyService, repeatable definition validation and observed live preflight, explicit mode/seed/plan resolve/freeze/arm/run/reset/abort, application-isolated Participant/Observer views, read-only actual recording inspection, and bounded package/scene/storage deployment checks. Accepted F1-F4/U1 core, authority/modes, scene, harness and scientific definitions unchanged. Research omitted only under this explicit task-bounded request because approved R2 sufficient.

Independent QA: frozen 39 obligations PRE_QA_READY; all four blocking commands; 205 tests; fresh real Kit Tier 3 122 checks; Tier 4 83 checks; final confidence PASS. No required NOT_EXECUTED or PASS reuse. QA evidence: docs/qa/evidence/TASK-0014/qa_cycle_4/qa_summary.json. Candidate production/test/doc/anchor hashes unchanged through QA.

Kit 110.2: ten total attempts, seven PASS and three preserved FAIL. Final four smoke/full-runtime/edge/confidence runs exited naturally 0 with zero unexpected errors and no forced termination. First run native Carb shutdown assertion caused timeout/forced termination; it did not recur and root cause remains unproven. Two later failures were QA-only manager-path and cached-class assertions; exact fixes preserved acceptance and did not edit production. All IDs/exits in docs/qa/evidence/TASK-0014/qa_cycle_4/all_kit_runs.json. No owned Kit instances remain.

Repair history remains 3 / 3 dispatched, final cycle PASS, breaker OPEN; no history reset. An approval-review state-write rejection miscounted QA cycle 3 as third repair failure; read-only checks confirmed initial QA is zero and only two repairs had failed, the manifest already READY_FOR_QA, and no rejected state write was performed. Authorized final third repair proceeded after verification and PASS.

Limitations/deferred: required-device Studio readiness explicitly unavailable/blocking; accepted U1 device flow remains unchanged and passed. Replay is recorded-evidence inspection, no playback/reconstruction/equivalence. Offline exact USD composition unavailable without pxr. Views provide local application isolation, not authentication. No new hardware/vendor/transport/training, installer/clean-machine/lab certification, routing/session-continuity machinery, or later roadmap work.

Files: new study_workflow.py, tests/test_study_workflow.py, docs/U2_WORKFLOW.md; changed scenario_editor.py, narrow observation-only study_service.py, tests/test_study_service.py; this task manifest, Orchestrator anchor, and QA evidence under TASK-0014. Preexisting extension/llm_pda.simulator.zip untouched/excluded.

Release-candidate artifact: dist/llm_pda.simulator-0.8.0.zip; SHA-256 64dca837ecfd2301fe06690e36a5197e6835b6882b1f5a67ce0e7b9e5bebaeb1. No version bump/tag/merge/commit/push. Branch codex/task-0014-u2-study-workflow; HEAD remains accepted U1 f367278.

Manual acceptance steps:

1. Import the QA-approved ZIP into intended Kit/lab setup and open scenes/highway_v4_physics.usda.
2. Follow docs/U2_WORKFLOW.md: select five supported sources, SAVE NEW BUNDLE, LOAD, VALIDATE/PREFLIGHT, choose explicit supported mode/seed/plan ID, RESOLVE/ARM/RUN. Verify frozen edits reject; RESET retains exact plan; ABORT permits authoring.
3. Switch to Participant/Observer and confirm console/view selectors/private data hidden; experimenter restores via active editor.set_application_role("researcher"). Verify existing Condition HMI remains correct.
4. Inspect actual finalized recording and local deployment reports, then explicitly accept/reject TASK-0014. Actual device/lab certification remains separately deferred.

Proposed commit message: TASK-0014: complete bounded U2 study workflow

## 13. Researcher decision

`USER_ACCEPTED`

Notes:

...

### Orchestrator routed repair/retry cycle 1

Initial QA FAIL preserved: real Kit internal smoke 10/10 and lifecycle/observer cleanup passed, followed by native Carb HandleDatabase::release assertion (`mapped` already destroyed), 180-second timeout and scoped forced exit -1. Tiers 3/4 NOT_EXECUTED. Native failure occurs after successful probe stage closure/post-quit/pre-shutdown; no U2 production traceback or scope drift. Route bounded unchanged-candidate smoke reproduction to QA as FLAKY_BEHAVIOR/environment diagnosis. This first specialist redispatch increments 1/3. No production, implementation-test, harness, anchor, obligation or acceptance edits authorized. A fresh independently verified readiness replay and Tier 1 precede smoke; only if smoke passes may normal downstream full U2/F1-F4/U1/edge QA continue. Repeated native failure returns FAIL with evidence, no self-retry. No weakening natural-exit/error gates. Preserve all prior logs; avoid killing unrelated processes.

### Orchestrator routed repair/retry cycle 2

Cycle 2 smoke PASS preserved: natural zero exit and no unexpected errors. Tier 3 stopped at QA-only AttributeError task_0014_kit_probe.py:638 after actual GUI construction/source selection passed: probe accessed StudyService._manager instead of existing StudyService._runtime._manager. Classification TEST_ERROR. Kit failure-path cleanup exited naturally 1 with no timeout/forced termination. Authorize only QA-owned probe correction in a new cycle-specific copy, preserving failing copy. Inspect all related QA-only attribute/type/serialization assumptions against existing runtime before relaunch without changing acceptance assertions or candidate files. Fresh independent QA strict tiers; only valid independently established unaffected PASS provenance may be reused, otherwise execute fresh. No production/tests/harness/anchor/obligations changed, so existing Orchestrator PRE_QA_READY remains applicable; QA independently verifies current equality/hash. This redispatch increments 2/3. No self-retry after downstream FAIL.

### Orchestrator routed repair/retry cycle 3 (final automatic cycle)

Cycle 3 Tier 3 PASS preserved: 122 fresh real-Kit assertions, natural zero exit/no unexpected errors. Tier 4 failed final post-re-enable GUI count after 82 preceding assertions passed including malformed sources/digest/existing-save/live-path/provider/device/storage, repeated reset/abort, old subscription/lease/hub release. Probe counted isinstance against pre-reload cached ScenarioEditor class; observed zero despite fresh extension startup success. Classification TEST_ERROR; candidate fault not established. Authorize only QA-owned post-reload class reference correction in a new copy (resolve current scenario_editor module/class), preserve all prior assertions/criteria and failed probe. Inspect related cached class/module assumptions before relaunch. Independently verify candidate/source freeze and anchored readiness, complete applicable strict QA plus exact re-enable failure and final real-Kit confidence. No production, implementation tests, harness, anchor, obligations or criteria edits. This final specialist redispatch increments 3/3. If downstream QA FAIL, immediately HUMAN_REVIEW_REQUIRED/TRIPPED and stop automatic specialist work. No push/commit/tag.

### Researcher acceptance and Git authorization - 2026-09-12

The researcher explicitly accepts TASK-0014 / U2 and authorizes finalization as USER_ACCEPTED, one clean scope-audited commit with message "TASK-0014: complete bounded U2 study workflow", and push of the current branch to origin. All prior QA/Kit PASS/FAIL, retry and approval-review history is preserved exactly. Accepted F1-F4/U1 core, harness and QA-approved ZIP are unchanged. No amend, squash, earlier-commit rewrite, validated tag, or later roadmap work is authorized. Task archived under docs/tasks/completed.
