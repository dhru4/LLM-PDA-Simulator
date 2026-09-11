# TASK-0010 - F2 StudyService and PlatformRuntime Compatibility Boundary

**Status:** QA_PASSED
**Created:** 2026-09-10
**Owner:** Orchestrator
**Baseline version:** F1 phase commit `d95fd51`

## 1. Researcher request

Under the standing TASK-0002 R2 F1-F4 program authorization, implement F2 only after F1 QA PASS and its
separate commit. Introduce the approved StudyService/Control API and PlatformRuntime compatibility boundary,
preserve current entry points and simulator behavior, independently validate F2, close/checkpoint/commit it
separately, then continue automatically to F3 only on PASS.

## 2. Purpose / user value

Make lifecycle operations available through one non-widget-owned application facade while retaining the
accepted ScenarioManager behavior behind a reversible compatibility boundary.

## 3. Classification and scope

**task_class:** `CLASS_B`
**classification_rationale:** No ACTIVE CLASS A pattern exists. F2 adds a new application/runtime lifecycle
seam under approved TASK-0002 R2 and touches the GUI construction path, requiring independent offline and
proportionate real-Kit validation.
**allow_list_pattern_id:** `N/A`
**allow_list_pattern_version:** `N/A`
**affected_domains:** StudyService control API, PlatformRuntime lifecycle ownership, ScenarioEditor routing,
offline control CLI, tests/evidence
**protected_domains:** Scenario/Condition meaning, ScenarioManager algorithms/order, world/traffic/ego/HMI/AI,
scene/USD, physics, participant data, C0 provenance, F3-F4/U1-U2, external adapters/dependencies
**expected_file_scope:** new `extension/llm_pda.simulator/llm_pda_simulator/platform_runtime.py`, new
`extension/llm_pda.simulator/llm_pda_simulator/study_service.py`, new `tools/study_control.py`, new
`tests/test_platform_runtime.py`, `tests/test_study_service.py`, `tests/test_study_control.py`, minimal
`scenario_editor.py` routing changes, this manifest, Orchestrator anchor, F2 QA evidence/checkpoint
**known_pattern_reused:** `None`

### In scope

- Versioned, immutable command/status/event/report values and fail-closed lifecycle transitions.
- PlatformRuntime as the sole owner of one current ScenarioManager compatibility instance, its epoch,
  lifecycle sequencing, and idempotent shutdown.
- StudyService as the authoritative Python facade for load, validate, preflight, resolve, arm, start, reset,
  abort, finalize, status, and ordered read-only event exposure.
- Explicit rejection of pause because current pause semantics are not supported/approved.
- Deterministic F1 contract resolution and exact plan-digest arming; no post-arm plan mutation.
- An explicit compatibility surface for the current prepare/run/reset/abort/status/preview/clear-HMI operations,
  preserving original manager call order and return/error behavior.
- ScenarioEditor creates and uses StudyService rather than constructing ScenarioManager directly.
- Thin offline CLI for validate, preflight, resolve, and status without importing or starting Kit.

### Out of scope

- Future researcher UI, remote API, authentication, F3 WorldPort/adapter/ownership/traffic seams, F4 modes or
ego authority, U1/U2, vendor/device/network/cloud clients, new pause policy, scientific defaults, new study
features, scene/physics/traffic/ego/HMI/AI changes, participant-data changes, release/tag/push.

## 4. Protected baseline behavior

- Existing ScenarioManager remains the active compatibility implementation and its algorithms/order are not
  changed in F2.
- GUI actions keep current validation, prepare, logging, start, reset, abort, preview, clear-HMI, monitor, and
  shutdown behavior through explicit StudyService methods.
- Scenario remains world/events; Condition remains experimental manipulation; the F1 immutable plan remains
  the only new resolution artifact.
- Runtime manager creation remains lazy per open stage, stage change releases the old runtime, and extension
  shutdown releases subscriptions/outputs once.
- No silent fallback, participant-data overwrite, new device/provider behavior, or hidden scientific default.

## 5. Researcher-controlled decisions

No new researcher-controlled decision is introduced. Pause is rejected rather than assigned invented timing
semantics. Any required change to Scenario/Condition meaning, traffic/ego/physics behavior, participant-facing
wording, or lifecycle scientific timing is a program stop condition.

## 6. Acceptance criteria

- [ ] AC-1 StudyService and PlatformRuntime exist as documented local boundaries with versioned immutable
  receipts/reports/status/events and no Kit/UI/vendor/network types in their public signatures.
- [ ] AC-2 PlatformRuntime alone owns exactly one manager instance, enforces explicit legal transitions,
  increments epoch on reset, orders immutable events, and releases its manager exactly once on shutdown.
- [ ] AC-3 StudyService provides load, validate, preflight, resolve, arm, start, reset, abort, finalize,
  status/events; illegal commands and unsupported pause fail explicitly and do not mutate state.
- [ ] AC-4 Pure load/validate/preflight/resolve uses the exact F1 definitions and returns the same deterministic
  immutable ResolvedTrialPlan/digest; arm requires that exact digest and freezes the plan.
- [ ] AC-5 Current raw Scenario/Condition GUI flow is preserved through an explicit compatibility facade whose
  prepare/start/reset/abort/finalize/status ordering matches ScenarioManager.
- [ ] AC-6 ScenarioEditor no longer constructs ScenarioManager directly; stage changes and shutdown close the
  service/runtime safely without duplicate managers or callbacks.
- [ ] AC-7 The thin CLI validates/preflights/resolves canonical F1 input and emits deterministic machine-readable
  output/status without importing Kit or mutating runtime/world state.
- [ ] AC-8 F3/F4 types and behavior do not leak into F2; ScenarioManager, scene, traffic, ego, HMI, AI, logger,
  Scenario/Condition semantics, and participant-data protections remain unchanged.
- [ ] AC-9 Offline focused/adversarial suites, full discovery, project/USD validators, build, exact scope, and
  cleanup tests pass.
- [ ] AC-10 Independent QA performs proportionate real-Kit lifecycle validation of extension enable, lazy
  service creation, prepare/start/reset/abort, stage-change/shutdown cleanup, no duplicate callbacks, and no
  unexpected errors. Reuse unrelated accepted evidence only when fingerprint-valid.
- [ ] AC-11 F2 receives Orchestrator closure, compact checkpoint, and one separate commit; no push; F3 begins
  only after F2 PASS and commit.

### Frozen Pre-QA obligations

**pre_qa_schema:** `llm_pda_pre_qa_v1`
**pre_qa_obligations_frozen:** YES
**pre_qa_freeze_authority:** Orchestrator under explicit F1-F4 program authorization
**pre_qa_task_revision:** `F2-R1`
**pre_qa_source_commit:** `d95fd51f42067f88807fd4ad2fbec924e03509b1`
**pre_qa_researcher_approval_reference:** `F1-F4-PROGRAM-AUTHORIZATION-2026-09-10`
**pre_qa_obligation_digest:** `d493342e4e8d1f771f5c1d9fcef648fa0656e2aa35a617c67f5f21a064937f86`

Approved read-only anchor: `docs/qa/pre_qa_anchors/TASK-0010-v1.json`.
Expected canonical anchor SHA-256:
`7fe53802051b07d676abbf92fb48a75f82ac3e60d358cd78fbe98723f403a6ff`.
PREQA-001 through PREQA-023 are required.

```json
{"schema":"llm_pda_pre_qa_v1","task_id":"TASK-0010","obligations":[{"requirement_id":"PREQA-001","description":"PlatformRuntime compatibility boundary exists","verification_type":"file_exists","target":"extension/llm_pda.simulator/llm_pda_simulator/platform_runtime.py","required":true},{"requirement_id":"PREQA-002","description":"StudyService public control facade exists","verification_type":"file_exists","target":"extension/llm_pda.simulator/llm_pda_simulator/study_service.py","required":true},{"requirement_id":"PREQA-003","description":"Thin offline Study control CLI exists","verification_type":"file_exists","target":"tools/study_control.py","required":true},{"requirement_id":"PREQA-004","description":"All PlatformRuntime lifecycle tests pass","verification_type":"test_passes","target":"tests.test_platform_runtime","required":true},{"requirement_id":"PREQA-005","description":"All StudyService control and compatibility tests pass","verification_type":"test_passes","target":"tests.test_study_service","required":true},{"requirement_id":"PREQA-006","description":"All offline control CLI tests pass","verification_type":"test_passes","target":"tests.test_study_control","required":true},{"requirement_id":"PREQA-007","description":"Runtime solely owns one manager and shutdown releases it exactly once","verification_type":"test_passes","target":"tests.test_platform_runtime.PlatformRuntimeLifecycleTests.test_runtime_owns_one_manager_and_shutdown_is_idempotent","required":true},{"requirement_id":"PREQA-008","description":"Lifecycle transitions fail closed and unsupported pause is explicit","verification_type":"test_passes","target":"tests.test_platform_runtime.PlatformRuntimeLifecycleTests.test_illegal_transitions_and_unsupported_pause_fail_closed","required":true},{"requirement_id":"PREQA-009","description":"Reset creates a new epoch and ordered immutable status events","verification_type":"test_passes","target":"tests.test_platform_runtime.PlatformRuntimeLifecycleTests.test_reset_advances_epoch_and_events_are_ordered_immutable","required":true},{"requirement_id":"PREQA-010","description":"Study load validate preflight resolve and arm preserve exact deterministic F1 plan","verification_type":"test_passes","target":"tests.test_study_service.StudyServiceContractTests.test_load_validate_preflight_resolve_and_arm_exact_plan","required":true},{"requirement_id":"PREQA-011","description":"Compatibility facade preserves current prepare start reset abort and status call order","verification_type":"test_passes","target":"tests.test_study_service.CompatibilityFacadeTests.test_current_trial_lifecycle_delegates_in_original_order","required":true},{"requirement_id":"PREQA-012","description":"ScenarioEditor routes manager creation through StudyService","verification_type":"test_passes","target":"tests.test_study_service.GuiRoutingTests.test_scenario_editor_constructs_study_service_not_scenario_manager","required":true},{"requirement_id":"PREQA-013","description":"Service runtime and CLI boundaries have no direct forbidden Kit UI device network or cloud imports","verification_type":"test_passes","target":"tests.test_study_service.PurityBoundaryTests.test_f2_boundaries_do_not_import_forbidden_clients","required":true},{"requirement_id":"PREQA-014","description":"F1 contracts and deterministic resolution remain passing","verification_type":"test_passes","target":"tests.test_platform_contracts","required":true},{"requirement_id":"PREQA-015","description":"Existing Scenario and Condition normalization regressions remain passing","verification_type":"test_passes","target":"discover:tests/test_scenario_model.py","required":true},{"requirement_id":"PREQA-016","description":"Approved TASK-0002 R2 parent authority remains unchanged","verification_type":"path_unchanged","target":"docs/tasks/active/TASK-0002-target-modular-platform-architecture.md","reference":"200f07993a3619afb5899071eb90c22bac48140a","required":true},{"requirement_id":"PREQA-017","description":"Existing ScenarioManager implementation remains unchanged behind facade","verification_type":"path_unchanged","target":"extension/llm_pda.simulator/llm_pda_simulator/scenario_manager.py","reference":"d95fd51f42067f88807fd4ad2fbec924e03509b1","required":true},{"requirement_id":"PREQA-018","description":"Existing scene ego HMI and accepted C0 logger remain unchanged","verification_type":"path_unchanged","target":"scenes/highway_v4_physics.usda","reference":"d95fd51f42067f88807fd4ad2fbec924e03509b1","required":true},{"requirement_id":"PREQA-019","description":"Existing ego controller remains unchanged","verification_type":"path_unchanged","target":"extension/llm_pda.simulator/llm_pda_simulator/ego_controller.py","reference":"d95fd51f42067f88807fd4ad2fbec924e03509b1","required":true},{"requirement_id":"PREQA-020","description":"Existing HMI remains unchanged","verification_type":"path_unchanged","target":"extension/llm_pda.simulator/llm_pda_simulator/hmi.py","reference":"d95fd51f42067f88807fd4ad2fbec924e03509b1","required":true},{"requirement_id":"PREQA-021","description":"Accepted C0 experiment logger remains unchanged","verification_type":"path_unchanged","target":"extension/llm_pda.simulator/llm_pda_simulator/experiment_logger.py","reference":"d95fd51f42067f88807fd4ad2fbec924e03509b1","required":true},{"requirement_id":"PREQA-022","description":"No F3 or F4 world ownership traffic ego authority or runtime mode implementation leaks into F2","verification_type":"test_passes","target":"tests.test_study_service.PurityBoundaryTests.test_f3_f4_types_are_absent","required":true},{"requirement_id":"PREQA-023","description":"No CLASS A pattern is activated","verification_type":"value_equals","target":"docs/qa/class_a_patterns.json#patterns","expected":[],"required":true}]}
```

## 7. Research / Solution Design

**Research Agent status:** SKIPPED - TASK-0002 R2.2-R2.4, R2.16, and R2.20 plus the current explicit program
authorization fully resolve this bounded compatibility design; no unfamiliar external API is required.

### Repository Memory context

Repository Memory v1 was queried against `d95fd51`. It returned the authoritative TASK-0002 approved-design
pointer and accepted TASK-0004/TASK-0006 harness pointers. All decision/experience records were excluded as
`REQUIRES_REVALIDATION`; none was treated as authority or PASS-reuse authorization.

### Approved F2-R1 design

Implement PlatformRuntime with dependency injection plus a narrow stage factory so tests remain pure and the
runtime, not the widget, constructs/owns ScenarioManager. Its state machine is a compatibility subset of R2:
empty/loaded/validated/preflighted/resolved/armed/running/finalized/aborted/faulted, with reset producing a new
epoch. Existing operations are delegated in their current order; no algorithm moves out of ScenarioManager.

Implement StudyService above it. The pure F1 workflow stores exact typed definitions, validates references,
preflights required declared bindings/roles without world mutation, resolves via `resolve_trial_plan`, and
arms only the exact digest. The raw compatibility workflow exposes explicit named methods used by the current
ScenarioEditor. Do not use an unrestricted `__getattr__` escape hatch.

Use immutable snapshots/tuples for status and event exposure, monotonically ordered event sequence numbers,
explicit command rejection, and idempotent shutdown. A client timeout does not authorize silent retry
semantics; keep any request-ID support deterministic and bounded. `pause` returns/raises explicit unsupported
without touching timeline or trial time.

The CLI imports only pure F1/StudyService functionality, accepts explicit JSON sources, emits canonical JSON,
and never creates a stage manager. ScenarioEditor changes only its import/construction route and continues to
use the compatibility methods; do not redesign widgets.

### Required automated tests

Exact PREQA tests plus state-machine transition/adversarial cases, one-owner/idempotent cleanup, event/status
immutability/order, deterministic plan parity, wrong-digest/post-arm rejection, compatibility trace parity,
GUI AST routing, CLI success/failure/canonical output, full discovery and release checks.

### Required Omniverse/runtime tests

Targeted real-Kit F2 lifecycle run: correct repository extension provenance, extension enable, open saved
scene, lazy service/runtime creation through GUI-compatible path, prepare/start/update/reset/abort, stage
change or recreation, extension shutdown, natural exit, no duplicate callbacks/managers, no unexpected ERROR,
and behavior/status/log parity sufficient for the touched lifecycle seam. Do not redo unrelated historical
runtime work when fingerprint-valid evidence can be reused.

### Research handoff

`RECOMMEND_DESIGN_REVIEW` (Research skipped; parent design adopted exactly.)

## 8. Orchestrator design decision

**Decision:** APPROVED
**Approved design revision:** F2-R1
**Acceptance criteria frozen:** YES

The bounded design is approved for Implementation under the standing F1-F4 program authorization. The
anchor and expected digest are Orchestrator-controlled and must not be edited by Implementation or QA.

## 9. Implementation record

**Implementation Agent status:** COMPLETE - READY_FOR_PRE_QA

### Files changed

- `extension/llm_pda.simulator/llm_pda_simulator/platform_runtime.py` (new)
- `extension/llm_pda.simulator/llm_pda_simulator/study_service.py` (new)
- `extension/llm_pda.simulator/llm_pda_simulator/scenario_editor.py` (minimal routing)
- `tools/study_control.py` (new)
- `tests/test_platform_runtime.py` (new)
- `tests/test_study_service.py` (new)
- `tests/test_study_control.py` (new)
- `docs/tasks/active/TASK-0010-f2-study-service-platform-runtime.md` (section 9 only)

### Implementation summary

Added immutable/versioned lifecycle receipts, status, events, validation reports, and preflight reports.
PlatformRuntime lazily constructs and solely owns one injected ScenarioManager compatibility instance,
enforces the approved fail-closed lifecycle, advances epoch on deterministic reset, rejects unsupported
pause without mutation, and shuts down idempotently. StudyService stores exact F1 definitions, validates
study references, preflights declared capabilities/scene roles without world access, resolves through the
F1 resolver, arms only the exact plan digest, and exposes only explicit current-GUI compatibility methods.
ScenarioEditor now constructs StudyService for each open stage while retaining its existing action order.
The offline CLI emits canonical JSON and never creates a stage manager.

### Tests added/updated

- Added PlatformRuntime ownership, transition rejection, exact-digest, epoch, immutable-event, and cleanup
  coverage, including exact PREQA-007 through PREQA-009 test names.
- Added StudyService deterministic plan parity, exact arm, post-arm rejection, typed runtime start,
  compatibility trace, GUI AST routing, purity, and later-phase leak coverage, including exact PREQA-010
  through PREQA-013 and PREQA-022 test names.
- Added CLI canonical success, machine-readable failure, and offline status/no-manager coverage.

### Commands executed

- `python -m unittest tests.test_platform_runtime tests.test_study_service tests.test_study_control -v`
  - PASS (14 tests at initial focused boundary).
- `python -m unittest tests.test_platform_runtime tests.test_study_service tests.test_study_control tests.test_platform_contracts -v`
  - PASS for all 28 selected F2/F1 tests; a separately included legacy dotted
    `tests.test_scenario_model` target was not importable because that existing file supports discovery
    bootstrapping, so its frozen discovery-form target was run next.
- `python -m unittest discover -s tests -p test_scenario_model.py -v`
  - PASS (6 tests).
- Exact PREQA-007 through PREQA-013 and PREQA-022 dotted test targets
  - PASS (8 tests).
- `python -m unittest discover -s tests -v`
  - PASS (136 tests).
- `python tools/validate_project.py`
  - PASS (19 modules compiled; 8 scenarios; 5 conditions).
- `python tools/validate_usd_paths.py scenes/highway_v4_physics.usda`
  - PASS.
- `python tools/build_extension.py`
  - PASS; produced `dist/llm_pda.simulator-0.8.0.zip`.
- `git diff --check`
  - PASS.
- Exact protected-path diff and prohibited import/F3-F4 symbol audit
  - PASS; no protected implementation path changed and no prohibited boundary import/type was found.

### Deviations / blockers

None. The initial unsupported dotted invocation of the existing Scenario test was a command-shape issue,
not an implementation failure; the exact frozen discovery target and full discovery both passed.

### Implementation handoff

`READY_FOR_PRE_QA: YES`
`READY_FOR_QA: NO`

## 10. QA record

**QA Agent status:** COMPLETE
**QA cycle:** 1
**Overall verdict:** PASS

### Evidence/logs

- `docs/qa/evidence/TASK-0010/`
- Cycle summary: `docs/qa/evidence/TASK-0010/qa_cycle_1.json`
- Base Kit smoke: `docs/qa/evidence/TASK-0010/tier2_base/20260911T033053010Z-2e7133eb17894a72adef04f16a172c23/`
- Targeted F2 Kit lifecycle: `docs/qa/evidence/TASK-0010/tier3_f2/20260911T033504308Z-1bcf99a00f434ff0928e83b9e60e9db9/`

### Pre-QA readiness

- Result: `PRE_QA_READY`
- Evidence: `docs/qa/evidence/TASK-0010/pre_qa_readiness.json`
- Anchor digest: `7fe53802051b07d676abbf92fb48a75f82ac3e60d358cd78fbe98723f403a6ff`
- Obligation digest: `d493342e4e8d1f771f5c1d9fcef648fa0656e2aa35a617c67f5f21a064937f86`
- PREQA-001 through PREQA-023 passed; no QA repair cycle consumed.

### Independent QA cycle 1

- Tier 1 PASS: frozen-anchor replay, 28 focused F2/F1 tests, 6 Scenario discovery tests, 136 full
  discovery tests, project/USD validators, deterministic build, exact scope/protected-path audit,
  lifecycle ownership/cleanup/idempotency, immutable ordered events/status, exact-plan parity,
  compatibility/CLI/purity and F3-F4 exclusion.
- Tier 2 PASS: Kit `llmpda.sim.kit` opened `scenes/highway_v4_physics.usda`, selected only the
  repository `llm_pda.simulator-0.8.0`, passed play/stop/reopen/stage-close and observer cleanup,
  recorded zero unexpected errors, and exited naturally with code 0.
- Tiers 3-4 PASS: the targeted real-Kit F2 run created a GUI-compatible StudyService lazily, owned one
  ScenarioManager, validated/preflighted/resolved/armed digest
  `015b9cb65643ba2d97e54084150c298da6fc8e10cb676433351412724fae8363`, then passed
  start/update/reset/restart/abort status and log parity. Reset advanced epoch to 1; events 1-9 preserved
  exact order; both old and recreated manager subscriptions released; stage recreation and extension
  disable/on_shutdown/re-enable completed without duplicate/stale test services; the process exited
  naturally with code 0 and the targeted marker span contained no ERROR/FATAL/traceback.
- Acceptance: AC-1 through AC-10 PASS. AC-11 remains the Orchestrator's post-QA closure action.
- Failure classification: `NOT_APPLICABLE`.
- Recommended route: F2 closure, compact checkpoint, separate commit, then F3.

## 11. Orchestrator routing decision

**Route:** NEXT_PHASE_F3
**QA-triggered repair/retry cycles used:** 0 / 3
**Retry circuit breaker:** OPEN

## 12. Researcher handoff

**Ready for researcher:** NO

Continue automatically to F3 only after F2 independent QA PASS, closure, checkpoint, and separate commit.

### F2 phase closure

- Independent QA cycle 1: `PASS` with targeted real-Kit lifecycle evidence.
- Compact program checkpoint: `docs/program_checkpoints/TASK-0002-F2.json`.
- Phase state: complete under standing F1-F4 authorization; final researcher review remains deferred until
  F4. This is not release acceptance or tag/push authorization.
- Next authorized phase after the separate F2 commit: F3 only.

## 13. Researcher decision

`PROGRAM_AUTHORIZED_F1_F4`; final architecture migration review deferred until F4.
