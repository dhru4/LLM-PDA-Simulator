# TASK-0012 - F4 Ego Control Authority and Runtime Modes

**Status:** QA_PASSED
**Created:** 2026-09-10
**Owner:** Orchestrator
**Baseline version:** F3 phase commit `9f66be61d9e4de717089d8ed69fd8db77d9be4b3`

## 1. Researcher request

Under the standing TASK-0002 R2 F1-F4 program authorization, implement F4 only after F3 QA PASS and its
separate commit. Introduce EgoControlAuthority and explicit AUTHORING, PARTICIPANT, VALIDATION, and REPLAY
runtime modes; freeze the active run mode appropriately; distinguish takeover request, physical input,
authority transition, and actual control application provenance; preserve the current PhysX ego and
automated/manual/TOR behavior. Do not implement U1/U2, hardware adapters, or new takeover-study behavior.
Use independent real-Kit QA, close/checkpoint/commit F4 separately, then stop for researcher review.

## 2. Purpose / user value

Make ego mutation ownership and run intent explicit and auditable while retaining the calibrated working
vehicle controller and current study behavior.

## 3. Classification and scope

**task_class:** `CLASS_B`
**classification_rationale:** The independently checked CLASS A registry has no ACTIVE entries. F4 changes
runtime ego-control ownership, resolved-plan schema, lifecycle mode freeze, and logging provenance and
therefore requires independent real-Kit parity QA.
**allow_list_pattern_id:** `N/A`
**allow_list_pattern_version:** `N/A`
**affected_domains:** pure runtime-mode and ego-authority contracts, resolved trial plan, StudyService and
PlatformRuntime lifecycle, ScenarioManager ego wiring, control provenance events, offline tests and QA hooks
**protected_domains:** current PhysX ego algorithms/calibration/attributes, Scenario/Condition meaning,
takeover thresholds and timing, trial-state timing, HMI and WarningDecisionManager, traffic/scene/world seams,
Perception, participant-data non-overwrite, legacy CSV fields/semantics, U1/U2 and external adapters
**expected_file_scope:** new `runtime_mode.py` and `ego_control_authority.py`; bounded changes to
`platform_contracts.py`, `platform_runtime.py`, `study_service.py`, `scenario_manager.py`,
`scenario_editor.py`, `experiment_logger.py`, `tools/study_control.py`, packaging only if needed; new
focused `test_runtime_modes.py`, `test_ego_control_authority.py`,
`test_scenario_manager_authority.py`, and bounded existing-test updates
**known_pattern_reused:** `None`

### In scope

- Pure, vendor-neutral RuntimeMode and ego-control authority records with stable schema/version identifiers.
- Exact runtime modes: AUTHORING, PARTICIPANT, VALIDATION, REPLAY.
- Mode selected before resolution, frozen into an explicitly versioned resolved-plan representation and
  armed run, and rejected if changed while resolved/armed/running.
- EgoControlAuthority able to represent keyboard/manual, wheel/pedals, automation, scripted QA, replay, and
  future external-controller sources without implementing device/vendor adapters.
- At most one active ego source per epoch; stale, unregistered, conflicting, or non-active source requests
  fail closed and are auditable.
- Current EgoController retained as the sole PhysX compatibility actuator behind EgoControlAuthority.
- Current automated-on-run, manual start, TOR release-to-manual, explicit manual handoff, update, reset,
  abort/finalize, and shutdown routed through the authority without changed control values or timing.
- F3 actor ownership changes from the temporary `legacy-ego-controller` compatibility owner to
  `ego-control-authority`; reset invalidates/reacquires the current epoch lease and shutdown releases it.
- Minimum event-log provenance for distinct request/TOR issued, physical participant input detected,
  authority transition, and actual control application/acknowledgment facts. Reuse existing input thresholds.
- Preserve legacy CSV columns and existing first-driver-input/TOR response-time outputs.
- Proportionate real-Kit QA across all four modes, control parity, reset/abort/re-enable, natural exit, and
  exact repository extension provenance.

### Out of scope

- Real wheel/pedal, eye/LSL, ROS/CAN, vendor SDK, network/cloud, or other U1/U2 integrations.
- New takeover thresholds, debounce, policy, participant wording, emergency-stop behavior, or study factors.
- New ego control algorithms, physics values, input mapping, traffic, scene, HMI, AI, or Perception behavior.
- Full replay engine, new researcher UI, mode-specific pacing engine, or participant data migration.
- Alternate simulation backends, release/tag/push, U1, U2, or later roadmap phases.

## 4. Protected baseline behavior

- `EgoController` remains the accepted PhysX implementation; its throttle/brake/steering calculations,
  target gear, attribute mappings, reset pose/velocity, manual release, and control snapshots remain
  behaviorally identical.
- Existing Scenario event ordering and one-frame TOR-to-MANUAL transition remain unchanged.
- Existing input thresholds, first-driver-input event, takeover-response calculation, CSV schema/columns,
  Condition snapshot, and non-overwriting filenames remain unchanged.
- F1-F3 contracts and lifecycle/scene/traffic/ownership behavior remain passing except the explicit planned
  resolved-plan mode/version and ego-owner migration.
- Stable scene geometry/USD paths, deterministic traffic, HMI, WarningDecisionManager, and Perception remain
  unchanged.

## 5. Researcher-controlled decisions

No new decision identified. Exact takeover/safety thresholds and policies remain researcher-owned and are
not changed by this parity wrapper.

## 6. Acceptance criteria

- [ ] AC-1 Pure RuntimeMode exposes exactly AUTHORING, PARTICIPANT, VALIDATION, REPLAY and contains no Kit,
  pxr, UI, hardware/vendor, network, or cloud dependency.
- [ ] AC-2 ResolvedTrialPlan explicitly includes runtime mode under a versioned schema; canonical digest
  changes by mode; StudyService/PlatformRuntime freeze it through arm/run and reject illegal changes.
- [ ] AC-3 EgoControlAuthority registers typed source descriptors for manual/keyboard, wheel/pedals,
  automation, scripted QA, replay, and future external adapters without implementing U1 adapters.
- [ ] AC-4 Only one healthy registered current-epoch source has active authority; stale/unregistered/
  conflicting commands fail closed; reset invalidates stale requests; shutdown is idempotent.
- [ ] AC-5 ScenarioManager owns one authority as the sole ego mutation owner and routes reset/start/update,
  TOR/manual handoff, abort/finalize, and shutdown through it.
- [ ] AC-6 Current automated, manual, TOR, reset, and control-value behavior is preserved behind unchanged
  EgoController calculations and existing trial-state timing.
- [ ] AC-7 Event logging distinctly records request/takeover issued, participant physical input detected,
  authority transition, and actual control applied/acknowledged with mode/source/epoch/time provenance.
- [ ] AC-8 Existing first-driver-input thresholds/response time, legacy CSV fields, Condition snapshot, and
  participant-data non-overwrite behavior remain passing.
- [ ] AC-9 F1-F3, Scenario/Condition, traffic/world ownership, HMI, Perception, and lifecycle regressions pass;
  no U1/U2/device/vendor/alternate-backend implementation leaks.
- [ ] AC-10 Real-Kit QA explicitly exercises all four modes plus automation/manual/TOR parity, exclusive ego
  ownership, reset epoch/stale rejection, abort/finalize, stage reopen, disable/re-enable, natural exit, and
  zero unexpected runtime errors.
- [ ] AC-11 F4 receives Orchestrator closure, compact checkpoint, and separate commit; no push; program stops
  at `AWAITING_RESEARCHER_ARCHITECTURE_MIGRATION_REVIEW`.

### Frozen Pre-QA obligations

**pre_qa_schema:** `llm_pda_pre_qa_v1`
**pre_qa_obligations_frozen:** YES
**pre_qa_freeze_authority:** Orchestrator under explicit F1-F4 program authorization
**pre_qa_task_revision:** `F4-R1`
**pre_qa_source_commit:** `9f66be61d9e4de717089d8ed69fd8db77d9be4b3`
**pre_qa_researcher_approval_reference:** `F1-F4-PROGRAM-AUTHORIZATION-2026-09-10`
**pre_qa_obligation_digest:** `4cc046004b023c9b6ebe00fa96886e5755a7aa69f99949dc508a7e70b1f430c2`

Approved read-only anchor path: `docs/qa/pre_qa_anchors/TASK-0012-v1.json`
Expected canonical anchor SHA-256: `95a71c4e8bff90cb2fc7a1168060c8b818ebea67e26e283e3dda913f0aa5efa4`,
supplied independently by the Orchestrator handoff.

```json
{"schema":"llm_pda_pre_qa_v1","task_id":"TASK-0012","obligations":[{"requirement_id":"PREQA-001","description":"Pure RuntimeMode contract exposes exactly the four approved modes","verification_type":"file_exists","target":"extension/llm_pda.simulator/llm_pda_simulator/runtime_mode.py","required":true},{"requirement_id":"PREQA-002","description":"Pure EgoControlAuthority contract and compatibility boundary exist","verification_type":"file_exists","target":"extension/llm_pda.simulator/llm_pda_simulator/ego_control_authority.py","required":true},{"requirement_id":"PREQA-003","description":"All runtime mode and plan-freeze tests pass","verification_type":"test_passes","target":"tests.test_runtime_modes","required":true},{"requirement_id":"PREQA-004","description":"All ego authority exclusivity epoch and provenance tests pass","verification_type":"test_passes","target":"tests.test_ego_control_authority","required":true},{"requirement_id":"PREQA-005","description":"All ScenarioManager authority wiring and behavior-parity tests pass","verification_type":"test_passes","target":"tests.test_scenario_manager_authority","required":true},{"requirement_id":"PREQA-006","description":"Runtime modes are exactly AUTHORING PARTICIPANT VALIDATION REPLAY","verification_type":"test_passes","target":"tests.test_runtime_modes.RuntimeModeContractTests.test_exact_modes_and_pure_import_boundary","required":true},{"requirement_id":"PREQA-007","description":"Resolved plan schema is versioned mode is canonical and digest differs by mode","verification_type":"test_passes","target":"tests.test_runtime_modes.ResolvedPlanModeTests.test_mode_is_versioned_canonical_and_digest_bound","required":true},{"requirement_id":"PREQA-008","description":"StudyService and PlatformRuntime freeze mode through arm and run","verification_type":"test_passes","target":"tests.test_runtime_modes.RuntimeModeLifecycleTests.test_mode_is_explicit_and_frozen_through_arm_and_run","required":true},{"requirement_id":"PREQA-009","description":"Mode changes while resolved armed or running fail closed","verification_type":"test_passes","target":"tests.test_runtime_modes.RuntimeModeLifecycleTests.test_mode_change_is_rejected_after_resolution","required":true},{"requirement_id":"PREQA-010","description":"Authority represents all approved source categories without device implementations","verification_type":"test_passes","target":"tests.test_ego_control_authority.EgoAuthorityContractTests.test_source_categories_are_representable_without_adapters","required":true},{"requirement_id":"PREQA-011","description":"Only one healthy registered current-epoch source can command ego","verification_type":"test_passes","target":"tests.test_ego_control_authority.EgoAuthorityExclusivityTests.test_unregistered_stale_and_conflicting_sources_fail_closed","required":true},{"requirement_id":"PREQA-012","description":"Physical input is provenance evidence and does not transfer authority","verification_type":"test_passes","target":"tests.test_ego_control_authority.EgoAuthorityProvenanceTests.test_physical_input_is_evidence_not_implicit_transfer","required":true},{"requirement_id":"PREQA-013","description":"Four control provenance facts are distinct immutable records","verification_type":"test_passes","target":"tests.test_ego_control_authority.EgoAuthorityProvenanceTests.test_four_control_facts_are_distinct_and_epoch_scoped","required":true},{"requirement_id":"PREQA-014","description":"Reset invalidates stale requests and shutdown is idempotent","verification_type":"test_passes","target":"tests.test_ego_control_authority.EgoAuthorityLifecycleTests.test_reset_invalidates_stale_requests_and_shutdown_is_idempotent","required":true},{"requirement_id":"PREQA-015","description":"ScenarioManager routes all mutating ego lifecycle calls through one authority","verification_type":"test_passes","target":"tests.test_scenario_manager_authority.ScenarioManagerAuthorityWiringTests.test_all_ego_mutation_routes_through_single_authority","required":true},{"requirement_id":"PREQA-016","description":"Automation manual TOR update reset abort finalize behavior and ordering remain compatible","verification_type":"test_passes","target":"tests.test_scenario_manager_authority.ScenarioManagerControlParityTests.test_automation_manual_tor_reset_and_abort_parity","required":true},{"requirement_id":"PREQA-017","description":"F3 ego actor lease owner migrates exclusively to EgoControlAuthority","verification_type":"test_passes","target":"tests.test_scenario_manager_authority.ScenarioManagerAuthorityWiringTests.test_actor_registry_has_one_ego_authority_owner_per_epoch","required":true},{"requirement_id":"PREQA-018","description":"Event logger persists four provenance facts mode source epoch and time","verification_type":"test_passes","target":"tests.test_experiment_logger.ExperimentLoggerTests.test_control_authority_provenance_is_distinct_and_persisted","required":true},{"requirement_id":"PREQA-019","description":"Legacy CSV field ordering thresholds first input response and non-overwrite remain unchanged","verification_type":"test_passes","target":"tests.test_experiment_logger","required":true},{"requirement_id":"PREQA-020","description":"Existing EgoController unit behavior passes unchanged","verification_type":"test_passes","target":"discover:tests/test_ego_controller.py","required":true},{"requirement_id":"PREQA-021","description":"F1 platform contract regressions pass after explicit schema revision","verification_type":"test_passes","target":"tests.test_platform_contracts","required":true},{"requirement_id":"PREQA-022","description":"F2 StudyService and PlatformRuntime regressions pass","verification_type":"test_passes","target":"tests.test_study_service","required":true},{"requirement_id":"PREQA-023","description":"F3 world ownership traffic and manager seam regressions pass","verification_type":"test_passes","target":"tests.test_world_control","required":true},{"requirement_id":"PREQA-024","description":"F3 traffic provider regressions pass","verification_type":"test_passes","target":"tests.test_traffic_provider","required":true},{"requirement_id":"PREQA-025","description":"F3 manager seam regressions pass with planned ego-owner migration only","verification_type":"test_passes","target":"tests.test_scenario_manager_seams","required":true},{"requirement_id":"PREQA-026","description":"Approved TASK-0002 R2 parent authority remains unchanged","verification_type":"path_unchanged","target":"docs/tasks/active/TASK-0002-target-modular-platform-architecture.md","reference":"9f66be61d9e4de717089d8ed69fd8db77d9be4b3","required":true},{"requirement_id":"PREQA-027","description":"Saved highway scene geometry and protected paths remain unchanged","verification_type":"path_unchanged","target":"scenes/highway_v4_physics.usda","reference":"9f66be61d9e4de717089d8ed69fd8db77d9be4b3","required":true},{"requirement_id":"PREQA-028","description":"Stable USD path contract remains unchanged","verification_type":"path_unchanged","target":"docs/USD_PATHS.md","reference":"9f66be61d9e4de717089d8ed69fd8db77d9be4b3","required":true},{"requirement_id":"PREQA-029","description":"HMI WarningDecision Condition Scenario Perception and traffic implementation stay unchanged","verification_type":"test_passes","target":"tests.test_scenario_manager_authority.ProtectedDomainTests.test_protected_runtime_domains_are_unchanged","required":true},{"requirement_id":"PREQA-030","description":"No U1 U2 device vendor network cloud alternate backend or new takeover policy leaks into F4","verification_type":"test_passes","target":"tests.test_ego_control_authority.LaterPhaseBoundaryTests.test_no_u1_u2_or_external_adapter_implementation","required":true},{"requirement_id":"PREQA-031","description":"No CLASS A pattern is activated","verification_type":"value_equals","target":"docs/qa/class_a_patterns.json#patterns","expected":[],"required":true}]}
```

## 7. Research / Solution Design

**Research Agent status:** SKIPPED - R2 is approved and current local APIs resolve the bounded parity design.

### Current implementation relevant to task

F1 provides immutable deterministic trial contracts; F2 provides StudyService/PlatformRuntime lifecycle; F3
provides WorldPort, actor ownership, and an explicit temporary ego compatibility lease. ScenarioManager
currently invokes EgoController directly. ExperimentLogger already records TOR timing, manual control values,
first physical input under fixed thresholds, legacy CSV, and non-overwriting JSON metadata.

### Recommended solution

1. Add a pure RuntimeMode enum/parser and make mode explicit in a new version of ResolvedTrialPlan. Require
   StudyService callers to select it before resolution; bind it to runtime resolve/arm status/events and
   reject mutation after resolution until load/finalized/aborted lifecycle permits a new resolution.
2. Add pure immutable source/request/authorized-command/provenance records and EgoControlAuthority. It owns
   one source at a time in the current epoch and delegates actual PhysX effects only to the existing
   EgoController compatibility actuator.
3. Keep current policy exactly: `automated_on_run` selects automation; otherwise keyboard/manual; TOR with
   `release_automation=true` records the request and transfers to manual at the same existing point;
   physical input remains evidence and never independently transfers authority.
4. Replace direct ScenarioManager ego mutations with authority calls, migrate the F3 ego registry owner, and
   preserve the current frame order. Read-only status/control snapshots may still come from EgoController.
5. Extend event JSON/session provenance without removing/reordering legacy CSV fields. Share the existing
   threshold values/detection logic so response-time semantics do not drift.
6. Provide explicit PARTICIPANT selection in the current GUI compatibility path and explicit mode choice in
   canonical service/CLI flows. Do not silently infer modes for new resolved trials.
7. QA instrumentation may expose immutable snapshots/drained provenance events; it must not alter production
   timing or add a second ego writer.

### Alternatives considered

- Replacing EgoController with a new controller: rejected; violates the parity-first migration and risks
  physics behavior.
- Treating physical input as automatic authority transfer: rejected; R2 says it is evidence only.
- Storing mode only beside ResolvedTrialPlan: rejected; R2 requires it frozen into plan and armed run.
- Adding hardware/replay implementations now: rejected as U1/U2 scope.

### Affected modules/files

As listed in expected scope; no USD/scene, traffic-provider algorithm, HMI, AI, or Perception edits.

### Technical sources / API assumptions

- No external API assumption. Uses repository-owned Python contracts and the accepted EgoController.
- TASK-0002 R2.6, R2.7, R2.14, R2.17, R2.20-R2.21 are design authority.

### Risks and assumptions

- ResolvedTrialPlan schema must be explicitly versioned when adding mode; test canonical stability and update
  only internal F1/F2 fixtures.
- Logging could change existing scientific outputs; keep legacy fields/events and thresholds, add distinct
  provenance records, and test byte-level field ordering.
- Double-writer risk is controlled by actor ownership plus the authority being the only caller of mutating
  EgoController methods after construction.

### Required automated tests

Focused runtime-mode, authority, manager wiring/parity, logger provenance, service lifecycle/mode freeze,
existing ego/logger/F1-F3 regression, four release-blocking commands, deterministic build.

### Required Omniverse/runtime tests

Exact repository extension and saved scene; all four explicit modes; one ego authority/lease/source; numeric
automation controls; manual release; TOR request then unchanged one-frame transition; physical-input evidence
without implicit transfer; actual-application provenance; reset/new epoch/stale rejection; restart/abort/
finalize; stage reopen; disable/re-enable; natural zero exit; no unexpected ERROR/FATAL/assertion.

### Edge cases

Unregistered/stale/conflicting sources, duplicate acquisition, repeated reset/shutdown, zero-dt update,
manual-start scenario, TOR without release, mode-change attempt while resolved/armed/running, no physical
input, and inactive logger.

### Research handoff

`NOT_REQUIRED_APPROVED_R2_LOCAL_APIS`

## 8. Orchestrator design decision

**Decision:** APPROVED
**Approved design revision:** `F4-R1`
**Acceptance criteria frozen:** YES

The design is a compatibility wrapper, not a takeover-policy redesign. Implementation may revise internal
method names but may not weaken the frozen obligations, change the mode set, alter PhysX/TOR/input semantics,
or expand to U1/U2.

## 9. Implementation record

**Implementation Agent status:** READY_FOR_PRE_QA

### Files changed

- Added `extension/llm_pda.simulator/llm_pda_simulator/runtime_mode.py`.
- Added `extension/llm_pda.simulator/llm_pda_simulator/ego_control_authority.py`.
- Changed `extension/llm_pda.simulator/llm_pda_simulator/platform_contracts.py`.
- Changed `extension/llm_pda.simulator/llm_pda_simulator/platform_runtime.py`.
- Changed `extension/llm_pda.simulator/llm_pda_simulator/study_service.py`.
- Changed `extension/llm_pda.simulator/llm_pda_simulator/scenario_manager.py`.
- Changed `extension/llm_pda.simulator/llm_pda_simulator/scenario_editor.py`.
- Changed `extension/llm_pda.simulator/llm_pda_simulator/experiment_logger.py`.
- Changed `tools/study_control.py`.
- Added `tests/test_runtime_modes.py`.
- Added `tests/test_ego_control_authority.py`.
- Added `tests/test_scenario_manager_authority.py`.
- Added `tests/test_ego_controller.py`.
- Changed `tests/test_experiment_logger.py`.
- Changed `tests/test_platform_contracts.py`.
- Changed `tests/test_platform_runtime.py`.
- Changed `tests/test_study_service.py`.
- Changed `tests/test_study_control.py`.
- Changed `tests/test_scenario_manager_seams.py`.
- Changed `tests/test_qa_harness.py` only to make its frozen TASK-0008 hash-preservation assertion read the
  immutable accepted F1 commit `d95fd51f42067f88807fd4ad2fbec924e03509b1`; both historical expected
  digests remain unchanged.
- Changed only this Section 9 in
  `docs/tasks/active/TASK-0012-f4-ego-control-authority-runtime-modes.md`.

### Implementation summary

- Added the pure `RuntimeMode` contract with exactly `AUTHORING`, `PARTICIPANT`, `VALIDATION`, and `REPLAY`.
  `ResolvedTrialPlan` is now schema/version v2 and canonically binds the explicit mode into its digest.
- Added pure immutable ego source, lease, request, authorized-command, and provenance records plus
  `EgoControlAuthority`. The authority registers the six approved source categories, permits one healthy
  current-epoch source, rejects unregistered/stale/conflicting requests, and keeps physical input as evidence
  rather than an implicit authority transition.
- `StudyService` and `PlatformRuntime` require explicit canonical mode selection before resolution, preserve
  it through arm/run status and events, and reject changes while resolved, armed, running, or faulted. The
  current GUI path explicitly selects `PARTICIPANT`; the offline CLI requires `--runtime-mode`.
- `ScenarioManager` now routes reset, automation start/update, manual/TOR handoff, complete, abort, and
  shutdown mutations through one authority. F3 actor ownership migrated from `legacy-ego-controller` to
  `ego-control-authority`; reset advances the epoch, invalidates old source requests, and reacquires the one
  ego mutation lease. The accepted `EgoController` implementation and one-frame TOR trial-state transition
  order are unchanged.
- Logger JSON events now distinguish takeover request issued, physical participant input detected, authority
  transition, and actual control applied with runtime mode/source/epoch/time provenance. Existing threshold
  detection, first-driver-input/response-time logic, Condition snapshot, non-overwrite behavior, and legacy
  CSV field list/order are unchanged.
- A narrow governance compatibility update preserves TASK-0008's frozen hashes against its immutable accepted
  F1 commit rather than the intentionally evolving current F4 files. No frozen digest, prior evidence, or
  anchor was changed.

### Tests added/updated

- Added exact frozen-target coverage for all four modes, canonical digest binding, lifecycle freeze/rejection,
  ego source categories/exclusivity/stale epochs, immutable request/authorized-command/provenance records,
  physical-input evidence, shutdown idempotence, ScenarioManager authority wiring/parity, actor owner/epoch,
  protected domains, and unchanged EgoController calculations/manual release.
- Extended logger tests for four distinct persisted provenance facts and unchanged CSV field order.
- Updated F1-F3 service/runtime/contract/CLI/manager-seam regressions for explicit resolved-plan schema v2,
  explicit mode, and the planned ego-owner migration.

### Commands executed

- Canonical JSON SHA-256 of read-only `docs/qa/pre_qa_anchors/TASK-0012-v1.json` -> PASS,
  `95a71c4e8bff90cb2fc7a1168060c8b818ebea67e26e283e3dda913f0aa5efa4`.
- Focused F4 plus required F1-F3 regression modules -> PASS, 54 tests.
- `python -m unittest discover -s tests -v` initial run -> 162 PASS / 1 FAIL: the TASK-0009
  hash-preservation regression referenced mutable current F1 files. Corrected narrowly to read immutable
  commit `d95fd51...`; no expected digest changed.
- `python -m unittest tests.test_qa_harness.PreQaDiscoveryTargetTests.test_task_0008_candidate_hashes_are_preserved -v`
  -> PASS, 1 test.
- `python tools/validate_project.py` -> PASS: v0.8.0, 25 Python modules compiled, 8 scenarios, 5 conditions.
- `python tools/validate_usd_paths.py scenes/highway_v4_physics.usda` -> PASS using USDA text fallback.
- `python -m unittest discover -s tests -v` -> PASS, 163 tests (before adding the missing frozen
  `test_ego_controller.py` discovery target).
- `python tools/build_extension.py` -> PASS; deterministic artifact
  `dist/llm_pda.simulator-0.8.0.zip`.
- `python -m unittest discover -s tests -p test_ego_controller.py -v` -> PASS, 2 tests.
- Final `python -m unittest discover -s tests -v` -> PASS, 165 tests.
- `git diff --check` -> PASS.

### Deviations / blockers

- No design/scientific deviation or blocker.
- Tool-state intervention only: the normal workspace `apply_patch` helper repeatedly failed with
  `windows sandbox failed: helper_unknown_error: setup refresh had errors`, and an escalated central-manager
  patch was rejected using stale F3/recovery-only context. The Implementation Agent remained the code author
  in read-only/proposal mode; the Orchestrator mechanically applied the exact authored patch bundles under its
  emergency-edit provision. This changed no design authority, scope, acceptance criterion, or QA status.
- No Omniverse QA, commit, tag, or push was performed by Implementation.

### QA repair cycle 1 implementation record

- Authorized route: `IMPLEMENTATION_REPAIR_CYCLE_1`; classification: `IMPLEMENTATION_ERROR`; failed QA run: `20260911T053933473Z-494f0398e330439bb582bbc05ddeabd5`.
- Root cause: `ResolvedTrialPlan` correctly retained immutable `mappingproxy` snapshots, but the StudyService-to-legacy-manager arm boundary passed those snapshots directly to the legacy dict-only scenario normalizer. That normalizer consequently selected defaults, changing `ego.automated_on_run` from `false` to `true`.
- Narrow repair: `StudyService.arm()` now obtains `legacy_snapshots = self._resolved_plan.to_dict()` and passes its ordinary JSON-shaped `scenario` and `condition` dictionaries to `PlatformRuntime.arm()`. The canonical plan remains immutable and its values are preserved exactly; no policy, mode, threshold, controller, logger, scene, traffic, HMI, Perception, or schema behavior changed.
- Focused regression: `tests.test_study_service.StudyServiceContractTests.test_canonical_arm_thaws_exact_plain_json_for_legacy_manager` proves that canonical arm supplies exact ordinary dictionaries/lists to the manager while preserving `ego.automated_on_run=false` and a non-default nested Condition value.
- Required red run before the repair failed as expected because the manager received `mappingproxy` (`AssertionError: <class 'mappingproxy'> is not <class 'dict'>`). The same exact target passed after the repair.
- Post-repair focused validation: `python -m unittest tests.test_study_service tests.test_runtime_modes -v` — PASS (13 tests).
- Post-repair project validation: `python tools/validate_project.py` — PASS (version `0.8.0`; 25 Python modules; 8 scenarios; 5 conditions).
- Post-repair USD validation: `python tools/validate_usd_paths.py scenes/highway_v4_physics.usda` — PASS (USDA text fallback).
- Post-repair full unit discovery: `python -m unittest discover -s tests -v` — PASS (166 tests).
- Post-repair deterministic build: `python tools/build_extension.py` — PASS (`dist/llm_pda.simulator-0.8.0.zip`).
- Post-repair diff hygiene: `git diff --check` — PASS.
- Repair files: `extension/llm_pda.simulator/llm_pda_simulator/study_service.py`, `tests/test_study_service.py`, and this Section 9 record only. No Kit/QA run, commit, push, U1/U2 work, protected-domain edit, frozen-anchor edit, participant-data access, or deviation occurred.
- Tool-state intervention: the Implementation Agent authored both repair patches, and the Orchestrator applied them mechanically because the Implementation Agent's mutation helper remained unavailable with `helper_unknown_error: setup refresh had errors`. This was solely a tool-state intervention and introduced no design change.

### Implementation handoff

`READY_FOR_PRE_QA: YES`

## 10. QA record

**QA Agent status:** COMPLETE
**QA cycle:** 1
**Overall verdict:** FAIL
**First failing tier:** Tier 3 - Full runtime regression and feature acceptance

Evidence path: `docs/qa/evidence/TASK-0012/`

### Pre-QA readiness

- Result: `PRE_QA_READY`.
- Evidence: `docs/qa/evidence/TASK-0012/pre_qa_readiness.json`.
- Anchor digest: `95a71c4e8bff90cb2fc7a1168060c8b818ebea67e26e283e3dda913f0aa5efa4`.
- Obligation digest: `4cc046004b023c9b6ebe00fa96886e5755a7aa69f99949dc508a7e70b1f430c2`.
- PREQA-001 through PREQA-031 passed; no QA repair cycle consumed.

### Tier results

- Tier 1 PASS: both validators, all 165 discovery tests, independent PREQA-001..031 replay, exact scope and
  protected-path audit, `git diff --check`, and two deterministic extension builds passed. Both ZIPs were
  byte-identical with SHA-256 `D01EAAB59B7C7977AAC822EC75355B8B018157DF05FB74F15D07E0A00DA6716C`
  and contained 41 entries.
- Tier 2 PASS: fresh real-Kit smoke run
  `20260911T052831620Z-2f5039620b574a30889b46e720ba373c` used the exact repository devPath, saved highway
  scene and Kit `110.2.0+feature.342835.698af100.gl`; it passed all harness checks, emitted zero unexpected
  errors/TaskGroup signatures, and exited naturally with code 0.
- Tier 3 FAIL: focused real-Kit run
  `20260911T053933473Z-494f0398e330439bb582bbc05ddeabd5` selected explicit PARTICIPANT mode and resolved a
  plan whose frozen scenario correctly retained `ego.automated_on_run=false`. At arm, the manager's active
  scenario instead contained `automated_on_run=true`; start acquired source `automation`, reported
  `automation_active=true`, and applied accelerator `0.6499999761581421`. Expected was source
  `keyboard-manual`, automation false, and all control channels zero. Repository provenance, scene,
  validation, preflight, plan mode and plan snapshot all passed.
- The observed boundary is specific: the plan snapshot is a `mappingproxy`; applying current
  `normalize_scenario` to that snapshot returns defaults, including `automated_on_run=true`. This loses the
  resolved manual-start configuration before ScenarioManager run and violates AC-5/AC-6/AC-10.
- Tier 4 NOT_EXECUTED under the mandatory stop-at-first-genuine-failing-tier rule. Earlier broad-probe setup
  errors and the partial all-mode observation are preserved separately and are not used as the primary
  verdict.

### Failure evidence and route

- Cycle record: `docs/qa/evidence/TASK-0012/qa_cycle_1.json`.
- Focused evidence/log: `docs/qa/evidence/TASK-0012/tier3_manual_repro/20260911T053933473Z-494f0398e330439bb582bbc05ddeabd5/`.
- Failure classification recommendation: `IMPLEMENTATION_ERROR`.
- Recommended route: return to Implementation to preserve frozen Mapping scenario semantics across the
  canonical arm/prepare boundary, then rerun Pre-QA and a fresh full QA cycle. Do not start U1/U2.

No production or anchor file was edited by QA. No commit or push was created.

### QA cycle 2 - post-repair full rerun

**QA Agent status:** COMPLETE
**QA cycle:** 2
**Repair cycle:** 1 / 3
**Overall verdict:** PASS

- Post-repair frozen Pre-QA independently replayed `PREQA-001` through `PREQA-031`: `PRE_QA_READY` with
  canonical anchor SHA-256 `95a71c4e8bff90cb2fc7a1168060c8b818ebea67e26e283e3dda913f0aa5efa4`
  and obligation digest `4cc046004b023c9b6ebe00fa96886e5755a7aa69f99949dc508a7e70b1f430c2`.
- Tier 1 PASS: both validators, all 166 discovered tests, exact scope/protected-path audit, `git diff --check`,
  and two byte-identical 41-entry builds with SHA-256
  `8C2571B3DB9188E04DB29EDDCA91BCEB9934835C547E50D6EF4BFE109775FD25`.
- Tier 2 PASS: fresh accepted-harness Kit run
  `20260911T055433466Z-e0aaafc2ad14488982967da0e06ba7fe` used Kit
  `110.2.0+feature.342835.698af100.gl`, the exact repository extension and saved highway scene, and exited
  naturally with code 0, zero unexpected errors, and zero TaskGroup signatures.
- Tier 3 PASS: the failed cycle-1 path was retested first in run
  `20260911T055626584Z-0d4a174674fc4cf0aa1c7a59beaf70b4`. PARTICIPANT retained
  `automated_on_run=false` through arm, selected `keyboard-manual`, kept automation false, and left every
  control value at `0.0`.
- Tier 3 PASS: full F4 run `20260911T055859815Z-b836f09f3d424132a9f97a5533265e4c` exercised all four
  explicit modes, freeze/rejection, the sole ego authority/lease and unchanged EgoController actuator,
  automation/manual/TOR behavior, physical-input evidence without implicit transfer, reset/restart epochs and
  stale rejection, four persisted provenance facts, legacy CSV/Condition/non-overwrite, abort and finalize.
  Numeric automation was `0.6499999761581421` versus expected `0.65`; one-frame TOR reached
  `MANUAL_DRIVING`; Perception held no mutation registration or lease.
- Tier 3 PASS: six-traffic/world run `20260911T060049069Z-e69c51df5b824217bb98de6e5ef1a00c` verified all
  exact actors, no overlap/duplicates, configured numeric movement, zero reset error, restart movement,
  automation, reconnect, and QA-only experiment output.
- Tier 4 PASS within the ordered full F4 run: unregistered/conflicting sources, zero-dt update, stale request
  and actor authorization, repeated reset/start, abort/finalize, idempotent cleanup, stage reopen with a
  distinct manager, and extension disable/re-enable all passed without stale services or duplicate callbacks.
- All four Kit processes exited naturally with code 0. Cross-run bounded scans found zero unexpected
  `ERROR`/`FATAL`, zero `Destroying busy TaskGroup!`, and zero TaskGroup destructor signatures. No Kit process
  remained after QA.
- Evidence: `docs/qa/evidence/TASK-0012/qa_cycle_2.json` and its referenced run directories. Cycle-1 failure
  evidence remains preserved and unchanged.
- Route recommendation: `QA_PASSED`; close/checkpoint/commit F4 separately, do not push, do not start U1/U2,
  and stop for researcher architecture-migration review.

No production, implementation test, anchor, frozen requirement, or Orchestrator-routing record was modified
by QA cycle 2. No commit or push was created.

## 11. Orchestrator routing decision

**Route:** IMPLEMENTATION_REPAIR_CYCLE_1
**QA-triggered repair/retry cycles used:** 1 / 3
**Retry circuit breaker:** OPEN

### Orchestrator cycle-1 failure classification

- Classification: `IMPLEMENTATION_ERROR`.
- Exact failure: real-Kit run
  `20260911T053933473Z-494f0398e330439bb582bbc05ddeabd5` proved that the immutable
  `ResolvedTrialPlan.scenario_snapshot` reached legacy `normalize_scenario` as a `mappingproxy`. The
  legacy dict-only normalizer returned defaults, changing `ego.automated_on_run=false` to `true`,
  selecting automation, and applying accelerator `0.6499999761581421`.
- Approved repair scope: thaw the resolved scenario and Condition snapshots at the StudyService-to-legacy
  manager boundary, preserving their exact values; add a focused regression for false/manual and non-default
  Condition values. Do not change Scenario/Condition normalizers, frozen contracts/anchor, policy,
  EgoController, scene, traffic, HMI, or participant data.
- Evidence invalidation: obligation-relevant `study_service.py` changes require the full frozen Pre-QA gate
  and a fresh full QA cycle. Prior Tier 1/Tier 2 PASS evidence remains historical, not a substitute for the
  rerun.

### Post-repair Pre-QA readiness

- Repair cycle 1 full frozen gate result: `PRE_QA_READY`.
- Evidence: `docs/qa/evidence/TASK-0012/pre_qa_readiness_repair_cycle_1.json`.
- Approved anchor digest:
  `95a71c4e8bff90cb2fc7a1168060c8b818ebea67e26e283e3dda913f0aa5efa4`.
- Candidate obligation digest remained:
  `4cc046004b023c9b6ebe00fa96886e5755a7aa69f99949dc508a7e70b1f430c2`.
- PREQA-001 through PREQA-031 passed; F4 is authorized for fresh independent QA cycle 2.
- Route: `QA_CYCLE_2`; QA-triggered repair/retry cycles remain 1 / 3.

### Final Orchestrator decision

- Independent QA cycle 2 verdict: `PASS`.
- Final route: `PROGRAM_REVIEW`.
- QA-triggered repair/retry cycles used: 1 / 3.
- F4 is approved for separate checkpoint/closure/commit. No U1/U2 work or push is authorized.

## 12. Researcher handoff

**Ready for researcher:** YES

F4 independently passed. After its separate checkpoint/closure/commit, the authorized F1-F4 architecture
migration stops for researcher review.

## 13. Researcher decision

`PROGRAM_AUTHORIZED_F1_F4`; final architecture migration review deferred until F4.
