# TASK-0008 - F1 Pure Platform Contracts and Deterministic Trial Resolution

**Status:** QA_PASSED
**Created:** 2026-09-10
**Owner:** Orchestrator
**Baseline version:** accepted C0 and Repository Memory v1 at commit `66c30d0`

## 1. Researcher request

Implement the approved TASK-0002 Design Revision R2 architecture foundation through the bounded F1 phase,
then independently validate and commit F1 before continuing to F2. F1 establishes pure platform/domain
contracts and deterministic resolution without deeply rewiring the active simulator. The standing F1-F4
program authorization does not authorize U1, U2, post-MVP adapters, new devices, new AI/traffic/scene
behavior, intentional physics changes, release, tag, push, or a big-bang migration.

## 2. Purpose / user value

Create a portable, deterministic, auditable per-trial specification boundary that later runtime phases can
consume while the currently working simulator remains unchanged and usable.

## 3. Classification and scope

**task_class:** `CLASS_B`
**classification_rationale:** No exact ACTIVE CLASS A pattern exists. F1 is a new architecture-boundary
implementation, but its design is already approved in TASK-0002 R2 and fully bounded by the current
researcher authorization; no unresolved external API or runtime research is required.
**allow_list_pattern_id:** `N/A`
**allow_list_pattern_version:** `N/A`
**affected_domains:** pure platform contracts, deterministic study resolution, offline tests, task evidence
**protected_domains:** active runtime lifecycle, scenes/USD, traffic behavior, ego/physics, perception, HMI,
AI/providers, scientific timing/semantics, participant data, Harness/Memory authority, F2-F4 runtime wiring
**expected_file_scope:** new
`extension/llm_pda.simulator/llm_pda_simulator/platform_contracts.py`, new
`tests/test_platform_contracts.py`, this manifest, Orchestrator-owned
`docs/qa/pre_qa_anchors/TASK-0008-v1.json`, renewed Orchestrator-owned
`docs/qa/pre_qa_anchors/TASK-0008-v1.1.json`, phase QA evidence, and the final compact F1 program checkpoint
**known_pattern_reused:** `None`

### In scope

- Frozen pure definitions for Study, Scenario, Condition, LabProfile, SceneInterfaceManifest, and
  ResolvedTrialPlan.
- Explicit schema/version identifiers, strict stable IDs, canonical serialization, content digests,
  deterministic normalization, validation, and resolution.
- Compatibility wrapping of current Scenario v2 and Condition v1 normalization semantics without wiring the
  new contracts into ScenarioManager, GUI, Kit, or mutable simulator state.
- LabProfile capability bindings as logical declarations only; scene manifest roles as logical mappings only.
- Offline unit/adversarial tests and exact phase evidence.

### Out of scope

- StudyService, PlatformRuntime, GUI/CLI lifecycle routing, WorldPort, OmniverseWorldAdapter,
  ActorOwnershipRegistry, TrafficProvider, EgoControlAuthority, runtime modes, control provenance, U1/U2,
  devices/vendor SDKs, network/cloud clients, scene edits, traffic/ego/HMI/AI changes, or participant data.

## 4. Protected baseline behavior

- Scenario remains the physical world/event sequence; Condition remains the experimental manipulation.
- Current deterministic kinematic traffic, spawn/spacing/speeds, PhysX ego behavior, perception, warnings,
  HMI, AI, logging safety, and scientific timing semantics remain unchanged.
- Existing scenario/condition JSON semantics remain compatible and no active runtime path consumes F1 yet.
- Repository Memory remains informational and Harness authority remains fail-closed.

## 5. Researcher-controlled decisions

All F1 requirements are explicitly authorized. Any need to change scientific semantics, add dependencies,
weaken authority, or expand into F2-F4 is a stop condition requiring researcher direction.

## 6. Acceptance criteria

- [ ] AC-1 The six required public F1 definitions exist with explicit schema/version constants and strict,
  stable object identifiers.
- [ ] AC-2 All domain objects are frozen/immutable at their public boundary and expose deterministic canonical
  serialization and SHA-256 content digests.
- [ ] AC-3 ScenarioDefinition uses current Scenario v2 normalization without accepting Condition warning/
  manipulation content; ConditionDefinition uses current Condition v1 normalization without world/traffic
  content.
- [ ] AC-4 LabProfile expresses deterministic logical capability bindings only and fails closed on missing,
  duplicate, ambiguous, or unknown required capabilities.
- [ ] AC-5 SceneInterfaceManifest maps logical roles to existing-style absolute USD paths without editing or
  resolving the live stage.
- [ ] AC-6 Resolution validates Study references, selected Scenario/Condition, LabProfile, manifest, seed,
  and required capabilities, then returns one deterministic immutable ResolvedTrialPlan with complete
  canonical snapshots and provenance digests.
- [ ] AC-7 Equivalent mappings with different insertion order resolve identically; meaningful content changes
  change the appropriate digest.
- [ ] AC-8 The pure module imports no omni, pxr, PhysX/Kit UI, vendor SDK, hardware, network, or cloud client and
  touches no mutable simulator state.
- [ ] AC-9 No F2-F4 runtime boundary type or behavior is introduced and no existing active entry point is
  rewired.
- [ ] AC-10 Focused tests, legacy Scenario/Condition tests, all applicable release-blocking offline commands,
  exact scope review, and independent QA pass. Omniverse remains NOT_EXECUTED unless QA finds concrete
  unexpected runtime impact.
- [ ] AC-11 F1 receives Orchestrator closure, a compact program checkpoint, and one separate commit; no push;
  next phase is F2 only after PASS and commit.

### Frozen Pre-QA obligations

**pre_qa_schema:** `llm_pda_pre_qa_v1`
**pre_qa_obligations_frozen:** YES
**pre_qa_freeze_authority:** Orchestrator under explicit F1-F4 program authorization
**pre_qa_task_revision:** `F1-R1.1`
**pre_qa_source_commit:** `66c30d0692e681ebe15121d3133efb15bb5832c1`
**pre_qa_researcher_approval_reference:** `F1-PRE-QA-RENEWAL-2026-09-10`
**pre_qa_obligation_digest:** `fd826114699f8b996fcefd9c97afb817418d7d9a6cfe6fd873e0bdec8fcd7d8b`

Approved read-only anchor: `docs/qa/pre_qa_anchors/TASK-0008-v1.1.json`.
Expected canonical anchor SHA-256:
`a00b77ca8ac0a9819061525bd4b038223a42e463170907253b4968a80dbccaf7` (supplied independently by the
Orchestrator; never derived by Implementation or QA from candidate-controlled files).

The frozen obligation set is the exact `obligations` array in the approved anchor. PREQA-001 through
PREQA-018 are required and no candidate may delete, weaken, substitute, or make them optional.

The original `TASK-0008-v1.json` anchor is superseded only for invocation metadata. Under explicit
researcher authorization, V1.1 changes the task revision/approval reference and replaces PREQA-010/011's
incompatible dotted legacy-suite invocations with exact discovery targets. All 18 required obligations and
their substantive scientific, architecture, scope, and authority meaning are unchanged.

```json
{"schema":"llm_pda_pre_qa_v1","task_id":"TASK-0008","obligations":[{"requirement_id":"PREQA-001","description":"Pure F1 platform contracts module exists","verification_type":"file_exists","target":"extension/llm_pda.simulator/llm_pda_simulator/platform_contracts.py","required":true},{"requirement_id":"PREQA-002","description":"Focused F1 platform contract tests exist","verification_type":"file_exists","target":"tests/test_platform_contracts.py","required":true},{"requirement_id":"PREQA-003","description":"All focused F1 contract and resolver tests pass","verification_type":"test_passes","target":"tests.test_platform_contracts","required":true},{"requirement_id":"PREQA-004","description":"F1 code has no forbidden Omniverse runtime, UI, device, network, or cloud imports","verification_type":"test_passes","target":"tests.test_platform_contracts.PurityBoundaryTests.test_module_has_no_forbidden_runtime_imports","required":true},{"requirement_id":"PREQA-005","description":"Resolution is deterministic and digest-stable across input key order","verification_type":"test_passes","target":"tests.test_platform_contracts.DeterministicResolutionTests.test_resolution_and_digests_are_key_order_invariant","required":true},{"requirement_id":"PREQA-006","description":"ResolvedTrialPlan is immutable and contains complete separated snapshots","verification_type":"test_passes","target":"tests.test_platform_contracts.ResolvedTrialPlanTests.test_plan_is_immutable_and_snapshots_are_complete","required":true},{"requirement_id":"PREQA-007","description":"Scenario remains physical world/events and Condition remains manipulation","verification_type":"test_passes","target":"tests.test_platform_contracts.SeparationInvariantTests.test_scenario_and_condition_snapshots_remain_separate","required":true},{"requirement_id":"PREQA-008","description":"Missing or ambiguous capability bindings fail closed","verification_type":"test_passes","target":"tests.test_platform_contracts.ValidationTests.test_required_capability_resolution_fails_closed","required":true},{"requirement_id":"PREQA-009","description":"F2 through F4 runtime boundary types do not leak into F1","verification_type":"test_passes","target":"tests.test_platform_contracts.PurityBoundaryTests.test_later_phase_runtime_types_are_absent","required":true},{"requirement_id":"PREQA-010","description":"Existing Scenario normalization regressions pass","verification_type":"test_passes","target":"discover:tests/test_scenario_model.py","required":true},{"requirement_id":"PREQA-011","description":"Existing Condition validation regressions pass","verification_type":"test_passes","target":"discover:tests/test_condition_model.py","required":true},{"requirement_id":"PREQA-012","description":"Approved TASK-0002 R2 parent authority remains unchanged","verification_type":"path_unchanged","target":"docs/tasks/active/TASK-0002-target-modular-platform-architecture.md","reference":"200f07993a3619afb5899071eb90c22bac48140a","required":true},{"requirement_id":"PREQA-013","description":"Existing USD scene remains unchanged","verification_type":"path_unchanged","target":"scenes/highway_v4_physics.usda","reference":"66c30d0692e681ebe15121d3133efb15bb5832c1","required":true},{"requirement_id":"PREQA-014","description":"Existing runtime lifecycle manager remains unchanged","verification_type":"path_unchanged","target":"extension/llm_pda.simulator/llm_pda_simulator/scenario_manager.py","reference":"66c30d0692e681ebe15121d3133efb15bb5832c1","required":true},{"requirement_id":"PREQA-015","description":"Existing ego controller remains unchanged","verification_type":"path_unchanged","target":"extension/llm_pda.simulator/llm_pda_simulator/ego_controller.py","reference":"66c30d0692e681ebe15121d3133efb15bb5832c1","required":true},{"requirement_id":"PREQA-016","description":"Existing HMI remains unchanged","verification_type":"path_unchanged","target":"extension/llm_pda.simulator/llm_pda_simulator/hmi.py","reference":"66c30d0692e681ebe15121d3133efb15bb5832c1","required":true},{"requirement_id":"PREQA-017","description":"Accepted C0 logging implementation remains unchanged","verification_type":"path_unchanged","target":"extension/llm_pda.simulator/llm_pda_simulator/experiment_logger.py","reference":"047e4bc7cc1f3c61d25d93c995c009286154e813","required":true},{"requirement_id":"PREQA-018","description":"No CLASS A pattern is activated","verification_type":"value_equals","target":"docs/qa/class_a_patterns.json#patterns","expected":[],"required":true}]}
```

## 7. Research / Solution Design

**Research Agent status:** SKIPPED - approved R2 plus explicit F1 requirements resolve the bounded design;
no Omniverse/API uncertainty is involved.

### Current implementation relevant to task

`scenario_model.py` and `condition_model.py` are pure JSON normalization modules and remain the legacy
semantic authority. The extension has no platform-contract/resolver boundary today.

### Recommended solution

Add one dependency-free `platform_contracts.py` module using frozen dataclasses, enums/constants only where
needed, recursively canonical JSON-compatible snapshots, strict identifiers/paths, and SHA-256 canonical
digests. ScenarioDefinition and ConditionDefinition adapt the existing pure normalizers. Resolve only exact
references and capability bindings into an immutable ResolvedTrialPlan; raise deterministic validation
errors on invalid/ambiguous input. Do not wire any runtime owner or later-phase facade.

### Alternatives considered

- JSON-only schemas were rejected because later in-process code needs typed immutable contracts.
- Runtime-manager integration was rejected as F2 scope leakage.
- New schema/dependency frameworks were rejected because F1 must stay dependency-free and deterministic.

### Affected modules/files

Only the exact expected file scope above.

### Technical sources / API assumptions

- Approved TASK-0002 R2 sections R2.3, R2.5, R2.10, R2.15, R2.17, and R2.20.
- Python standard library only; no external API assumption.

### Risks and assumptions

- Nested mutability is a primary risk; public snapshots must not expose writable nested dictionaries/lists.
- Existing legacy normalization may supply defaults; tests must prove that this does not merge Scenario and
  Condition meaning.
- Digest input must exclude relocation, timestamps, and mapping insertion order.

### Required automated tests

PREQA-003 through PREQA-011 plus full offline discovery and release-blocking validators/build.

### Required Omniverse/runtime tests

None expected: F1 is an unused pure shadow boundary and protected runtime files must remain unchanged.

### Edge cases

Invalid IDs/paths, duplicate refs/bindings, missing capabilities, unknown selections, reordered input,
nested mutation attempts, non-finite numbers, and later-phase type leakage.

### Research handoff

`RECOMMEND_DESIGN_REVIEW` (Research skipped; approved parent design adopted exactly.)

## 8. Orchestrator design decision

**Decision:** APPROVED
**Approved design revision:** F1-R1
**Acceptance criteria frozen:** YES

The bounded design is approved for Implementation under the standing F1-F4 program authorization. The
protected anchor and its expected digest remain Orchestrator-controlled.

## 9. Implementation record

**Implementation Agent status:** READY_FOR_PRE_QA

### Files changed

- Added `extension/llm_pda.simulator/llm_pda_simulator/platform_contracts.py`.
- Added `tests/test_platform_contracts.py`.
- Updated only this Implementation record in the TASK-0008 manifest.

### Implementation summary

Implemented the approved F1-R1 pure stdlib boundary: the six versioned frozen definitions, recursive
JSON-compatible immutable snapshots, canonical JSON/SHA-256 digests, strict stable IDs and USD prim paths,
legacy Scenario v2/Condition v1 normalization adapters with domain separation, logical LabProfile and scene
role bindings, and deterministic fail-closed `resolve_trial_plan`. No runtime entry point, scene, provider,
device, UI, network/cloud, or F2-F4 type was added or rewired.

### Tests added/updated

- Added 13 deterministic tests covering all six schemas/versions, strict IDs/paths, non-finite rejection,
  schema mismatch, key-order-invariant resolution/digests, meaningful digest changes, deep immutability,
  complete separated snapshots, provenance-digest consistency, unknown selections, missing scene roles,
  invalid seeds, and missing/ambiguous/unknown/duplicate capability bindings.
- Added the exact frozen PREQA-004 through PREQA-009 test names.

### Commands executed

- `python -m unittest tests.test_platform_contracts -v` -> PASS, 13/13.
- Exact PREQA-004 through PREQA-009 dotted unittest targets -> PASS, 6/6.
- `python -m py_compile extension/llm_pda.simulator/llm_pda_simulator/platform_contracts.py tests/test_platform_contracts.py` -> PASS.
- `python -m unittest discover -s tests -p test_scenario_model.py -v` -> PASS, 6/6.
- `python -m unittest discover -s tests -p test_condition_model.py -v` -> PASS, 4/4.
- `python tools/validate_project.py` -> PASS (`v0.8.0`; 17 modules; 8 scenarios; 5 conditions).
- `python tools/validate_usd_paths.py scenes/highway_v4_physics.usda` -> PASS (USDA text fallback).
- `python -m unittest discover -s tests -v` -> BLOCKED, 114 run / 111 pass / 3 errors; exact unrelated
  evidence is recorded below.
- `python tools/build_extension.py` -> PASS; built `dist/llm_pda.simulator-0.8.0.zip`.
- `python -m unittest tests.test_scenario_model tests.test_condition_model -v` -> BLOCKED before test
  execution by the pre-existing root-import issue recorded below; discovery forms above pass.
- `git diff --check` -> PASS.

### Deviations / blockers

- No implementation deviation from F1-R1.
- External release-blocking regression: full discovery ran 114 tests with 111 passing and 3 errors in
  `test_repository_memory.PacketTests` (`test_current_task_hash_and_roles_fail_closed`,
  `test_default_and_hard_maximum_bounds_are_enforced`, and
  `test_packet_is_deterministic_bounded_and_authority_neutral`). Each hard-codes
  `docs/tasks/active/TASK-0007-repository-memory-v1.md`; TASK-0007 now exists at
  `docs/tasks/completed/TASK-0007-repository-memory-v1.md`, so each errors with `FileNotFoundError` before
  exercising F1 code.
- External frozen-gate invocation blocker: the Pre-QA runner invokes dotted unittest targets from repository
  root. Existing `tests.test_scenario_model` and `tests.test_condition_model` import `_bootstrap` as a
  top-level module and both error with `ModuleNotFoundError` in that invocation mode, although their discovery
  suites pass 6/6 and 4/4. The new F1 tests support both invocation modes.
- Scope protections prohibit repairing Repository Memory tests, legacy test bootstraps, the approved anchor,
  or QA harness/config in this implementation. The sandbox filesystem helper also failed during editing;
  after attempting the required `apply_patch` tool first, edits used the same local Codex patch engine outside
  the broken helper. No scope was expanded.

### Implementation handoff

`READY_FOR_PRE_QA: YES`
`READY_FOR_QA: NO`

## 10. QA record

**QA Agent status:** COMPLETE
**QA cycle:** 1
**Overall verdict:** PASS

### Automated/offline validation

- Frozen V1.1 anchor replay -> PASS, PREQA-001 through PREQA-018.
- Focused F1 contracts -> PASS, 13/13.
- Scenario discovery -> PASS, 6/6; Condition discovery -> PASS, 4/4.
- Harness/Repository Memory integrity -> PASS, 73/73.
- Full unit discovery -> PASS, 121/121.
- Project validator, USD-path validator, deterministic build, and git diff check -> PASS.

### Omniverse/runtime environment

- application/build: existing accepted baseline
- scene: `scenes/highway_v4_physics.usda`
- runtime test status: `NOT_EXECUTED` (not applicable: F1 is an unused pure shadow boundary; source/hash/scope
  review found no runtime, scene, lifecycle, physics, HMI, device, provider, or participant-data change)

### Regression tests

- Existing Scenario/Condition behavior, full repository discovery, repaired Harness/Repository Memory
  integrity, and all protected runtime/scene/C0 paths passed.

### Feature tests

- Six public contracts, strict identifiers/USD paths, canonical serialization/SHA-256 digests, immutable
  separated snapshots, exact Study selections, logical scene roles, and fail-closed capability resolution
  passed. No F2-F4 type or active-entry-point wiring exists.

### Edge/adversarial tests

- PASS: reordered mappings, meaningful digest changes, nested immutability/detached copies, provenance
  mismatch, unknown selections, missing roles/capabilities, ambiguous/duplicate bindings, duplicate IDs/roles,
  malformed keys, non-finite numbers, schema mismatch, invalid paths, and invalid seeds.

### Evidence/logs

- Full raw logs/evidence path on disk: `docs/qa/evidence/TASK-0008/`
- Concise handoff excerpt/run ID: `TASK-0008-F1-QA-CYCLE-1-PASS`
- Evidence: `docs/qa/evidence/TASK-0008/qa_cycle_1.json`

### Pre-QA readiness

- Result: `PRE_QA_READY`
- Gate evidence: `docs/qa/evidence/TASK-0008/pre_qa_readiness_v1.1.json`
- Approved V1.1 anchor digest: `a00b77ca8ac0a9819061525bd4b038223a42e463170907253b4968a80dbccaf7`
- Candidate obligation digest: `fd826114699f8b996fcefd9c97afb817418d7d9a6cfe6fd873e0bdec8fcd7d8b`
- PREQA-001 through PREQA-018 passed; F1 remains at 0/3 repair cycles.

### Failure details

None.

### Failure classification recommendation

`NOT_APPLICABLE` (PASS; no failure to classify).

## 11. Orchestrator routing decision

**Route:** NEXT_PHASE_F2

**QA-triggered repair/retry cycles used:** 0 / 3

**Retry circuit breaker:** OPEN

Reason/evidence: The prior blockers were resolved and independently QA-passed by separate TASK-0009 at
commit `7eebc10`. The F1 production/test hashes remain exact, no F1 Implementation restart occurred, and no QA
cycle was consumed. The researcher explicitly authorized V1.1 renewal of only PREQA-010/011 invocation
metadata and resumption at Pre-QA. F1 therefore routes directly to the renewed frozen readiness gate at 0/3.

## 12. Researcher handoff

**Ready for researcher:** NO

Program continues automatically to F2 only after F1 independent QA PASS, closure, checkpoint, and separate
commit. No push is authorized.

### F1 phase closure

- Independent QA cycle 1: `PASS`.
- Compact program checkpoint: `docs/program_checkpoints/TASK-0002-F1.json`.
- Phase state: complete under the standing F1-F4 program authorization; final researcher migration review
  remains deferred until F4 and this is not a release acceptance or tag authorization.
- Next authorized phase after the separate F1 commit: F2 only.

## 13. Researcher decision

`PROGRAM_AUTHORIZED_F1_F4`; phase acceptance pending final migration review after F4.
