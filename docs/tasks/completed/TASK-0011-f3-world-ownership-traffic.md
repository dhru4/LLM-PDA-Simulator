# TASK-0011 - F3 World, Scene, Actor Ownership, and Traffic Boundaries

**Status:** QA_PASSED
**Created:** 2026-09-10
**Owner:** Orchestrator
**Baseline version:** F2 phase commit `0b5c605`

## 1. Researcher request

Under the standing TASK-0002 R2 F1-F4 program authorization, implement F3 only after F2 QA PASS and its
separate commit. Introduce WorldPort, the sole OmniverseWorldAdapter, runtime SceneInterfaceManifest
resolution, ActorOwnershipRegistry, and DeterministicTrafficProvider while preserving the current scene and
traffic behavior. Independently validate in real Omniverse, close/checkpoint/commit F3 separately, then
continue automatically to F4 only on PASS.

## 2. Purpose / user value

Make world mutation and actor ownership explicit and auditable without replacing the working Omniverse
backend or changing the simulator's current kinematic traffic behavior.

## 3. Classification and scope

**task_class:** `CLASS_B`
**classification_rationale:** No ACTIVE CLASS A pattern exists. F3 changes runtime world/traffic mutation
seams under approved R2 and requires independent real-Kit behavior-preservation evidence.
**allow_list_pattern_id:** `N/A`
**allow_list_pattern_version:** `N/A`
**affected_domains:** WorldPort, Omniverse adapter, scene-role runtime resolution, actor ownership,
deterministic traffic provider, ScenarioManager integration, tests/evidence
**protected_domains:** scene geometry/USD paths, traffic speeds/spacing/spawn/ramp semantics, PhysX ego,
perception outputs/read-only authority, Scenario/Condition meaning, HMI/AI/logger/data, F4/U1/U2, alternate
backends/dependencies
**expected_file_scope:** new `world_port.py`, `actor_ownership.py`, `traffic_provider.py`,
`omniverse_world_adapter.py`, new `scenes/highway_v4_interface.json`, focused tests
`test_world_control.py`, `test_traffic_provider.py`, `test_scenario_manager_seams.py`, bounded modifications to
`scenario_manager.py`, bounded `tools/build_extension.py` packaging of the exact manifest, this manifest,
Orchestrator anchor, QA evidence and F3 checkpoint
**known_pattern_reused:** `None`

### In scope

- Pure, versioned WorldPort command/read/verification contracts with no Omniverse types in public signatures.
- OmniverseWorldAdapter as the sole MVP backend adapter and sole new module touching USD/PhysX mutations.
- Load and runtime-resolve a highway-v4 logical manifest against exact protected paths, validating required
  role existence/uniqueness and stage units without editing the scene.
- ActorOwnershipRegistry registrations plus exclusive epoch-scoped mutation leases, prohibited read-only
  owners, deterministic rejection/audit, reset invalidation, and reverse-order shutdown release.
- Attach the existing ego actor to a compatibility owner representing current EgoController until F4; do not
  wrap/change ego behavior yet.
- Attach all six current traffic actors to one DeterministicTrafficProvider. Six is authoritative current
  repository state even where older R2 prose says five.
- Move/wrap current traffic placement, visibility/collision, speed ramp, step, snapshot, reset, and stop
  mutations behind provider + adapter while preserving equations, names, paths, order, timing, and results.
- ScenarioManager composes exactly one adapter, registry, and provider and keeps its existing external API and
  lifecycle ordering.

### Out of scope

- CARLA, BeamNG, SUMO or any other backend; reactive/replay traffic; scene redesign/edit; new actor spawn;
traffic algorithm/config change; EgoControlAuthority/runtime modes/control provenance; new UI/device/AI/HMI;
scientific or participant-data change; dependency; release/tag/push.

## 4. Protected baseline behavior

- `scenes/highway_v4_physics.usda` and every stable path in `docs/USD_PATHS.md` remain byte-unchanged.
- Current six traffic roots, lane X values, initial Y/Z, enabled/visibility/collision behavior, placement
math, speeds, ramp integration, update order, reset positions, and event behavior remain unchanged.
- ScenarioManager keeps its public methods and update ordering: HMI, ego, traffic, Perception, events, live
state, logger/finalize.
- EgoController remains the calibrated PhysX implementation and is only registered as current compatibility
mutation owner; F4 performs its control-authority wrapping.
- Perception consumes read-only world state and cannot acquire leases or submit mutations.
- Scenario/Condition, warning/HMI/AI, logger/non-overwrite, and F1/F2 behavior remain unchanged.

## 5. Researcher-controlled decisions

No study semantics, traffic behavior, ego behavior, scene/physics change, or new backend is authorized. Any
need for one is a mandatory program stop condition.

## 6. Acceptance criteria

- [ ] AC-1 Pure WorldPort contracts expose only backend-neutral immutable commands/read models/reports; only
  OmniverseWorldAdapter imports omni/pxr and no alternate backend exists.
- [ ] AC-2 The highway manifest maps exact protected ego/camera/cabin/collision and all six traffic roots;
  runtime resolution fails closed on missing, duplicate, invalid, wrong-stage-unit, or unavailable roles.
- [ ] AC-3 ActorOwnershipRegistry records stable actor identity/kind/backend path/owner/scope/run/epoch,
  rejects duplicate/overlap/stale/prohibited-owner mutation, and audits acquire/reject/release/apply.
- [ ] AC-4 Reset invalidates old epoch leases and deterministically reacquires current owners; shutdown releases
  in reverse order with no stale authority.
- [ ] AC-5 DeterministicTrafficProvider is the sole traffic mutation owner and preserves the exact current six-
  actor attach, prepare, placement, speed/ramp, step, snapshot, reset, and stop behavior with seed `none`.
- [ ] AC-6 ScenarioManager composes one adapter/registry/provider, preserves its external API and update/lifecycle
  order, and routes traffic mutations through the authorized seam.
- [ ] AC-7 Ego remains current PhysX behavior under a registered compatibility owner; Perception/UI/AI/HMI/
  recorder/devices have no world mutation lease.
- [ ] AC-8 F2 StudyService/PlatformRuntime and existing Scenario/Condition/traffic-probe regressions pass; no F4
  type or behavior leaks into F3.
- [ ] AC-9 Offline focused/adversarial suites, full discovery, project/USD validators, build, exact scope,
  protected-path and meaningful-diff checks pass.
- [ ] AC-10 Independent real-Kit QA proves scene/roles, ego and six traffic actors, exact movement/ramp/reset,
  ownership exclusivity/epoch reset/release, repeated start/reset/re-enable, no duplicate/stale runtime objects,
  no unexpected errors, and natural exit with exact repository-extension provenance.
- [ ] AC-11 F3 receives Orchestrator closure, compact checkpoint, and separate commit; no push; F4 begins only
  after PASS and commit.

### Frozen Pre-QA obligations

**pre_qa_schema:** `llm_pda_pre_qa_v1`
**pre_qa_obligations_frozen:** YES
**pre_qa_freeze_authority:** Orchestrator under explicit F1-F4 program authorization
**pre_qa_task_revision:** `F3-R1`
**pre_qa_source_commit:** `0b5c605c70b8b5933aac6041ed5515ea41ab27dc`
**pre_qa_researcher_approval_reference:** `F1-F4-PROGRAM-AUTHORIZATION-2026-09-10`
**pre_qa_obligation_digest:** `827ac51019cd40ca3cbd0fcf1b1b50e4ce15f9956738bda3e718cad7832b59a4`

Approved read-only anchor: `docs/qa/pre_qa_anchors/TASK-0011-v1.json`.
Expected canonical anchor SHA-256:
`5a22681ca1df6dd61f8198ad00450e3bc6fb584b9d9f4dfd79e3e804cee1a5e8`.
PREQA-001 through PREQA-028 are required.

```json
{"schema":"llm_pda_pre_qa_v1","task_id":"TASK-0011","obligations":[{"requirement_id":"PREQA-001","description":"Pure WorldPort contract exists","verification_type":"file_exists","target":"extension/llm_pda.simulator/llm_pda_simulator/world_port.py","required":true},{"requirement_id":"PREQA-002","description":"ActorOwnershipRegistry exists","verification_type":"file_exists","target":"extension/llm_pda.simulator/llm_pda_simulator/actor_ownership.py","required":true},{"requirement_id":"PREQA-003","description":"TrafficProvider and deterministic compatibility provider exist","verification_type":"file_exists","target":"extension/llm_pda.simulator/llm_pda_simulator/traffic_provider.py","required":true},{"requirement_id":"PREQA-004","description":"Sole Omniverse World adapter exists","verification_type":"file_exists","target":"extension/llm_pda.simulator/llm_pda_simulator/omniverse_world_adapter.py","required":true},{"requirement_id":"PREQA-005","description":"Highway v4 logical scene interface manifest exists","verification_type":"file_exists","target":"scenes/highway_v4_interface.json","required":true},{"requirement_id":"PREQA-006","description":"All world port ownership and manifest tests pass","verification_type":"test_passes","target":"tests.test_world_control","required":true},{"requirement_id":"PREQA-007","description":"All deterministic traffic provider parity tests pass","verification_type":"test_passes","target":"tests.test_traffic_provider","required":true},{"requirement_id":"PREQA-008","description":"All ScenarioManager seam and read-only perception tests pass","verification_type":"test_passes","target":"tests.test_scenario_manager_seams","required":true},{"requirement_id":"PREQA-009","description":"Duplicate overlapping and prohibited read-only ownership fails closed","verification_type":"test_passes","target":"tests.test_world_control.OwnershipRegistryTests.test_duplicate_overlapping_and_read_only_owners_fail_closed","required":true},{"requirement_id":"PREQA-010","description":"Reset invalidates old epoch leases and shutdown releases reverse order","verification_type":"test_passes","target":"tests.test_world_control.OwnershipRegistryTests.test_reset_invalidates_epoch_leases_and_reverse_release","required":true},{"requirement_id":"PREQA-011","description":"World contracts are pure and contain no Omniverse pxr UI device network or cloud dependency","verification_type":"test_passes","target":"tests.test_world_control.WorldPortContractTests.test_pure_contract_has_no_forbidden_runtime_imports","required":true},{"requirement_id":"PREQA-012","description":"Highway manifest resolves exact protected ego camera cabin collision and six traffic roles","verification_type":"test_passes","target":"tests.test_world_control.SceneManifestTests.test_highway_manifest_resolves_exact_protected_roles","required":true},{"requirement_id":"PREQA-013","description":"Missing duplicate or invalid runtime scene roles fail closed","verification_type":"test_passes","target":"tests.test_world_control.SceneManifestTests.test_runtime_role_resolution_fails_closed","required":true},{"requirement_id":"PREQA-014","description":"Deterministic provider placement ramp step and reset match current reference behavior","verification_type":"test_passes","target":"tests.test_traffic_provider.TrafficProviderParityTests.test_placement_ramp_step_and_reset_match_reference","required":true},{"requirement_id":"PREQA-015","description":"Traffic provider requires exact current-epoch ownership for every mutation","verification_type":"test_passes","target":"tests.test_traffic_provider.TrafficProviderOwnershipTests.test_mutation_requires_exact_current_epoch_lease","required":true},{"requirement_id":"PREQA-016","description":"ScenarioManager wires one adapter registry and deterministic provider while retaining order","verification_type":"test_passes","target":"tests.test_scenario_manager_seams.ScenarioManagerWiringTests.test_manager_wires_single_world_ownership_and_traffic_seam","required":true},{"requirement_id":"PREQA-017","description":"Perception remains read-only and cannot acquire or submit world mutation","verification_type":"test_passes","target":"tests.test_scenario_manager_seams.PerceptionBoundaryTests.test_perception_has_no_world_mutation_authority","required":true},{"requirement_id":"PREQA-018","description":"F2 StudyService and PlatformRuntime regressions pass","verification_type":"test_passes","target":"tests.test_study_service","required":true},{"requirement_id":"PREQA-019","description":"Existing Scenario normalization regressions pass","verification_type":"test_passes","target":"discover:tests/test_scenario_model.py","required":true},{"requirement_id":"PREQA-020","description":"Existing traffic QA probe tests remain passing","verification_type":"test_passes","target":"tests.test_task_0003_traffic_probe","required":true},{"requirement_id":"PREQA-021","description":"Approved TASK-0002 R2 parent authority remains unchanged","verification_type":"path_unchanged","target":"docs/tasks/active/TASK-0002-target-modular-platform-architecture.md","reference":"200f07993a3619afb5899071eb90c22bac48140a","required":true},{"requirement_id":"PREQA-022","description":"Saved highway scene geometry and protected paths remain unchanged","verification_type":"path_unchanged","target":"scenes/highway_v4_physics.usda","reference":"0b5c605c70b8b5933aac6041ed5515ea41ab27dc","required":true},{"requirement_id":"PREQA-023","description":"Stable USD path contract remains unchanged","verification_type":"path_unchanged","target":"docs/USD_PATHS.md","reference":"0b5c605c70b8b5933aac6041ed5515ea41ab27dc","required":true},{"requirement_id":"PREQA-024","description":"Existing ego HMI and accepted C0 logger remain unchanged","verification_type":"path_unchanged","target":"extension/llm_pda.simulator/llm_pda_simulator/ego_controller.py","reference":"0b5c605c70b8b5933aac6041ed5515ea41ab27dc","required":true},{"requirement_id":"PREQA-025","description":"Existing HMI remains unchanged","verification_type":"path_unchanged","target":"extension/llm_pda.simulator/llm_pda_simulator/hmi.py","reference":"0b5c605c70b8b5933aac6041ed5515ea41ab27dc","required":true},{"requirement_id":"PREQA-026","description":"Accepted C0 experiment logger remains unchanged","verification_type":"path_unchanged","target":"extension/llm_pda.simulator/llm_pda_simulator/experiment_logger.py","reference":"0b5c605c70b8b5933aac6041ed5515ea41ab27dc","required":true},{"requirement_id":"PREQA-027","description":"No alternate backend or F4 EgoControlAuthority/runtime-mode implementation leaks into F3","verification_type":"test_passes","target":"tests.test_scenario_manager_seams.LaterPhaseBoundaryTests.test_no_alternate_backend_or_f4_types_leak","required":true},{"requirement_id":"PREQA-028","description":"No CLASS A pattern is activated","verification_type":"value_equals","target":"docs/qa/class_a_patterns.json#patterns","expected":[],"required":true}]}
```

## 7. Research / Solution Design

**Research Agent status:** SKIPPED - R2.2-R2.3 and R2.8-R2.10 define the seam; current ScenarioManager already
contains the exact known Omniverse APIs and traffic algorithms to wrap. No unfamiliar external API is needed.

### Repository Memory context

Repository Memory v1 was queried against `0b5c605`. It returned TASK-0001 runtime QA, TASK-0002 R2, and
TASK-0004 harness pointers. All decisions/experiences were `REQUIRES_REVALIDATION` and were not used as
authority or PASS-reuse authorization.

### Approved F3-R1 design

Keep pure ownership and world command contracts separate from the Omniverse adapter. World mutations name a
stable actor ID, epoch, lease identity and narrow command family. The adapter resolves manifest roles to
opaque internal handles and verifies every mutation through the registry before touching USD. Public pure
modules must not expose prims, stages, Usd types, or Kit event objects.

The versioned JSON highway manifest records the existing exact paths and required status. Resolve root layer,
path validity/uniqueness, expected actor role, and positive meters-per-unit; explicitly mark undefined road/
spawn roles unavailable rather than guessing. Do not edit USD.

Register current actors before arm: ego to `legacy-ego-controller` compatibility ownership and all six traffic
roots to `deterministic-traffic`. Perception and other read-only/non-owner components are prohibited. Leases
are exclusive per actor/scope/epoch. Reset invalidates then reacquires; stop/shutdown releases reverse order.

Extract or wrap the existing traffic equations byte-faithfully where practical. The provider owns traffic
state; ScenarioManager may expose its mapping for compatibility but must delegate prepare/apply/speed/step/
reset/stop mutations. Preserve manager update sequencing and messages. Seed/provenance reports `none` because
the current provider uses no RNG. Do not introduce a generic backend registry or future provider scaffolding.

### Required automated tests

Exact PREQA tests plus exhaustive lease identity/overlap/epoch/prohibited-owner cases, manifest path/duplicate/
missing/unit failures, fake-world command authorization, numeric parity at ramp boundaries, disabled actors,
speed events/reset/snapshot, ScenarioManager AST/seam/update-order checks, Perception non-ownership, full
discovery and release checks.

### Required Omniverse/runtime tests

Real Kit is mandatory. Use correct repository devPath/application/scene provenance. Resolve every required
role; verify ego and six traffic prims; exercise prepare/start/movement/speed ramp/reset/restart/abort and
numeric parity; inspect ownership registrations/leases/epoch/audit and reverse release; repeat stage/extension
lifecycle; prove no duplicate writers/callbacks/stale objects, no unexpected errors, and natural exit.

### Research handoff

`RECOMMEND_DESIGN_REVIEW` (Research skipped; approved R2 adopted exactly.)

## 8. Orchestrator design decision

**Decision:** APPROVED
**Approved design revision:** F3-R1
**Acceptance criteria frozen:** YES

Implementation is authorized only within this bounded design. Anchor/digest remain Orchestrator-controlled.

### F3-R1 packaging clarification DC-1

Before Implementation handoff, review found that repository devPath resolution worked but the accepted
direct-import ZIP builder omitted the new runtime manifest. Existing AC-9 already requires a usable
deterministic build, and PREQA-008 already runs the complete seam-test module. Therefore F3 scope includes a
bounded `tools/build_extension.py` change that copies the exact authoritative
`scenes/highway_v4_interface.json` into the ZIP and validates its presence, plus a regression in the already
authorized `tests/test_scenario_manager_seams.py`. This changes no frozen obligation, anchor, runtime/scientific
semantics, dependency, or phase boundary.

## 9. Implementation record

**Implementation Agent status:** COMPLETE

### Files changed

- `extension/llm_pda.simulator/llm_pda_simulator/world_port.py` (new)
- `extension/llm_pda.simulator/llm_pda_simulator/actor_ownership.py` (new)
- `extension/llm_pda.simulator/llm_pda_simulator/traffic_provider.py` (new)
- `extension/llm_pda.simulator/llm_pda_simulator/omniverse_world_adapter.py` (new)
- `extension/llm_pda.simulator/llm_pda_simulator/scenario_manager.py` (bounded integration)
- `scenes/highway_v4_interface.json` (new authoritative runtime manifest)
- `tools/build_extension.py` (DC-1 exact-manifest packaging only)
- `tests/test_world_control.py` (new)
- `tests/test_traffic_provider.py` (new)
- `tests/test_scenario_manager_seams.py` (new)
- `docs/tasks/active/TASK-0011-f3-world-ownership-traffic.md` (Section 9 only)

### Implementation summary

Added immutable backend-neutral world commands/read models/reports and a pure WorldPort protocol. Added a
fail-closed registry with stable registrations, prohibited read-only owners, exclusive deterministic
run/epoch/lease identities, hierarchical path-overlap rejection, mutation audit, epoch invalidation, and
reverse release. Added the sole F3 pxr/USD adapter, which resolves the exact highway-v4 roles and stage
metadata before privately holding any prims, verifies each command's exact active lease, and contains all
extracted traffic USD/PhysX mutations.

Added the pure deterministic six-actor traffic provider with seed provenance `none`; current attach,
kinematic preparation, visibility/collision, lane/placement, speed/ramp integration, step order, snapshot,
reset, and stop behavior were preserved. ScenarioManager now composes one adapter/registry/provider, exposes
the provider mapping for compatibility, registers the unchanged EgoController as `legacy-ego-controller`,
invalidates/reacquires leases on reset, and preserves HMI -> ego -> traffic -> Perception -> events -> live
state -> logger/finalize update order. DC-1 packages the exact manifest byte-for-byte for direct import.

### Tests added/updated

- `tests/test_world_control.py`: pure contract, exact manifest roles, missing/duplicate/invalid/unit failure,
  ownership duplicate/overlap/prohibited owner, exact lease, audit, epoch invalidation, reverse release.
- `tests/test_traffic_provider.py`: six-actor attach/apply, disabled actor, placement, continuous speed ramp
  boundaries, step/reset/snapshot, stale/current epoch authorization.
- `tests/test_scenario_manager_seams.py`: single seam composition, update order, read-only Perception, later-
  phase/backend exclusion, and exact authoritative manifest packaging.

### Commands executed

- `python -m unittest tests.test_world_control tests.test_traffic_provider tests.test_scenario_manager_seams tests.test_study_service tests.test_task_0003_traffic_probe -v` -> PASS (24 tests).
- `python -m unittest discover -s tests -p test_scenario_model.py -v` -> PASS (6 tests).
- Exact dotted PREQA-009 through PREQA-017 and PREQA-027 targets -> PASS (10 tests).
- `python tools/validate_project.py` -> PASS (23 Python modules, 8 scenarios, 5 conditions).
- `python tools/validate_usd_paths.py scenes/highway_v4_physics.usda` -> PASS.
- `python -m unittest discover -s tests -v` -> PASS (147 tests).
- `python tools/build_extension.py` -> PASS; two consecutive builds were byte-identical,
  SHA-256 `B413A71827FF300A259C0E5E0CDAFA92DCEBC96826F49DB2C2FD6726DDC1D685`.
- Packaged `scenes/highway_v4_interface.json` byte-identity assertion -> PASS.
- `git diff --check`, exact expected-scope audit, protected-path diff, forbidden dependency/backend/F4 scans
  -> PASS. The Orchestrator-owned anchor was read-only and not modified.

### Deviations / blockers

None. DC-1 was approved and recorded by the Orchestrator before its bounded packaging edit. No scene, stable
USD path, traffic algorithm/order, ego/HMI/logger/perception behavior, Scenario/Condition meaning, alternate
backend, F4 type, dependency, commit, push, or QA action was introduced.

### Implementation handoff

`READY_FOR_PRE_QA: YES`
`READY_FOR_QA: NO`

## 10. QA record

**QA Agent status:** COMPLETE
**QA cycle:** 1
**Overall verdict:** FAIL
**First failing tier:** Tier 2 - Minimal Omniverse smoke

### Evidence/logs

- `docs/qa/evidence/TASK-0011/`
- Cycle record: `docs/qa/evidence/TASK-0011/qa_cycle_1.json`
- Initial failing real-Kit run: `20260911T040817241Z-8b3240e58b1040afae2d396de5b9e523`

### Pre-QA readiness

- Result: `PRE_QA_READY`
- Evidence: `docs/qa/evidence/TASK-0011/pre_qa_readiness.json`
- Anchor digest: `5a22681ca1df6dd61f8198ad00450e3bc6fb584b9d9f4dfd79e3e804cee1a5e8`
- Obligation digest: `827ac51019cd40ca3cbd0fcf1b1b50e4ce15f9956738bda3e718cad7832b59a4`
- PREQA-001 through PREQA-028 passed; no QA repair cycle consumed.

### Tier results

- Tier 1 PASS: both validators, independent PREQA-001..028 replay, all 147 discovery tests, focused F3/F2/
  traffic-probe regressions, `git diff --check`, exact scope/protected-path/later-phase scans, and two
  deterministic extension builds passed. Both ZIPs had SHA-256
  `B413A71827FF300A259C0E5E0CDAFA92DCEBC96826F49DB2C2FD6726DDC1D685`; the packaged scene manifest was
  byte-identical.
- Tier 2 FAIL: the initial real `llmpda.sim 0.1.0` / Kit
  `110.2.0+feature.342835.698af100.gl` run passed probe-level repository provenance, exact scene, controls,
  stage close, and observer cleanup, but terminal shutdown asserted `Destroying busy TaskGroup`, emitted two
  unexpected errors, and exited `-2147483645`. No timeout/forced termination occurred and no Kit process
  remained. Bounded timing places the assertion after run-end/post-quit/pre-shutdown and extension shutdown,
  during renderer/GPU plugin teardown: fast renderer shutdown reported waiting for parallel startup, Hydra
  initialized its default engine, then the TaskGroup destructor asserted 101 ms later.
- Researcher-directed comparison: candidate reproductions
  `20260911T041049001Z-c6852dc77e9946aabfb967056e3b310e` and
  `20260911T041228568Z-25ac5249b69a4bc592d4ad1eee9934ff` passed naturally with zero unexpected errors.
  Identical detached-`0b5c605` baseline runs
  `20260911T041136711Z-5ef7077487b34d89b1733ccfc28bcac7` and
  `20260911T041212211Z-cd1fd16b3bd146bb88447a3f1651205e` also passed. Thus the assertion is
  non-reproducible in this comparison, not proven baseline behavior, and not evidence-supported as an F3
  production regression. The strongest log hypothesis is outstanding renderer/Hydra parallel-start work,
  but the owner is not conclusively identified and the failed required natural-zero-exit check cannot be
  waived.
- Tiers 3-4 NOT_EXECUTED under the stop-at-first-failing-tier rule. Required F3 real-Kit role/six-actor
  numeric parity, speed ramp, ownership epoch/audit/reverse release, ego/Perception boundaries, F2 seam
  regression, restart/abort, and repeated stage/extension lifecycle checks remain blocking.

**Failure classification recommendation:** `FLAKY_BEHAVIOR`

Recommended route: Orchestrator classification of the non-reproducible Kit shutdown race. Do not repair F3
production without evidence tying the outstanding task to F3. Any authorized fresh QA cycle must restart at
Tier 1 and obtain a clean smoke before executing feature runtime tiers.

### Researcher-authorized diagnostic continuation and final F3 verdict

**Diagnostic result:** Case C - `NON_REPRODUCIBLE_RUNTIME_TEARDOWN_INCIDENT`
**Final independent F3 verdict:** PASS
**QA-triggered repair/retry cycles used:** 0 / 3

- The original cycle-1 FAIL and `HUMAN_REVIEW_REQUIRED` evidence above remain preserved. This continuation
  was bounded diagnostic QA, not a production repair or repair-cycle increment.
- Configuration equivalence was confirmed for the unchanged runtime probe/launcher, exact Kit
  `110.2.0+feature.342835.698af100.gl`, experience and scene. Five F3-candidate and five detached accepted-
  baseline `0b5c605c70b8b5933aac6041ed5515ea41ab27dc` shutdown runs all reached healthy probe state, observed
  post-quit/pre-shutdown, released lifecycle observers, exited naturally with code 0, emitted no unexpected
  errors, displayed no modal assertion, and contained zero TaskGroup signatures. The standard smoke did not
  instrument the extension callback itself; this is recorded explicitly rather than inferred.
- The initial assertion is classified as non-reproducible, with attribution unconfirmed. Bounded timing still
  most strongly suggests renderer/Hydra/Carbonite terminal teardown, but does not tie it to F3 production.
- Tier 1 is `PASS_REUSED` under the researcher-authorized valid checkpoint: PREQA-001..028, validators, all
  147 tests, protected/scope checks, and deterministic build SHA-256
  `B413A71827FF300A259C0E5E0CDAFA92DCEBC96826F49DB2C2FD6726DDC1D685`; the production candidate fingerprint
  remained unchanged during continuation.
- Tiers 3-4 PASS in real Kit run
  `20260911T043139290Z-12253e8bfeb94b61b5a789cf5ce40866`: exact repository provenance, scene, ten manifest
  roles/units, one manager/adapter/registry/provider, six traffic actors, ego compatibility owner, exclusive
  leases/current epoch/audit, Perception rejection, prepare/start, six-actor numeric movement, speed-ramp
  parity, zero-error reset, stale-lease rejection, seven reacquired leases, reverse release, restart/abort and
  F2 event order all passed. Stage reopen created a distinct manager; extension disable/re-enable left both
  services closed with no stale subscription/runtime manager or duplicate authority. The bounded full log had
  no unexpected Error/Fatal/TaskGroup signature and the process exited naturally with code 0.
- Three earlier feature-probe attempts are retained as `TEST_ERROR` because the QA-only probe respectively
  chose a nonexistent scenario filename, selected an accepted five-active-actor scenario, and omitted the
  deliberate `compatibility_prepare` event from its oracle. None is a candidate failure.
- Complete comparison, per-run timestamps/results, final runtime evidence and log locations:
  `docs/qa/evidence/TASK-0011/qa_diagnostic_continuation.json`.

No production or anchor file was edited by QA. No commit or push was created, and F4 was not started by QA.

## 11. Orchestrator routing decision

**Route:** NEXT_PHASE_F4
**QA-triggered repair/retry cycles used:** 0 / 3
**Retry circuit breaker:** OPEN

### Orchestrator failure classification and stop decision

- Classification: `FLAKY_BEHAVIOR` with F3 impact unresolved.
- The initial candidate smoke failed natural shutdown with Carbonite
  `TaskGroup::~TaskGroup(): Destroying busy TaskGroup!`, two unexpected errors, and exit
  `-2147483645` after extension shutdown during renderer/GPU teardown.
- Bounded log evidence most strongly implicates renderer/Hydra parallel-start work surviving fast terminal
  shutdown: renderer init reported fast shutdown waiting for parallel startup, Hydra initialized its default
  engine, and the assertion followed 101 ms later. The exact owning NVIDIA task group is not conclusively
  identified.
- Two candidate reproductions passed cleanly. Two identical detached accepted-baseline `0b5c605` runs also
  passed cleanly. The event is therefore not reproducible, not proven F3-introduced, and not confirmed as
  accepted baseline behavior.
- The required natural-zero-exit check failed and cannot be waived. Tiers 3-4 remain NOT_EXECUTED. No F3
  production repair is evidence-authorized, and a baseline-debt record would be unsupported.
- The standing program stop condition `QA cannot confidently establish impact` applies. F4 is not started;
  F3 is not closed or committed. Explicit researcher direction is required for any fresh QA retry or other
  route.

### Researcher-authorized bounded diagnostic continuation

- Authority reference: `F3-RUNTIME-TEARDOWN-DIAGNOSTIC-2026-09-10`.
- This is diagnostic QA, not an implementation repair and not a new repair/retry cycle; counter remains 0/3.
- Preserve original FAIL/HUMAN_REVIEW_REQUIRED evidence. Extend the controlled comparison to exactly five
  candidate and five accepted-baseline shutdown runs, normally adding three plus three matching runs.
- No production or frozen-anchor changes are permitted. Per-run bounded evidence must capture provenance,
  healthy runtime state, shutdown timing, assertion signature, exit/modal/clean-shutdown result and log window.
- Apply the researcher's Cases A-D exactly. Only Case B or Case C permits targeted resume from valid QA
  checkpoints into previously NOT_EXECUTED F3 runtime tiers. Do not restart valid Tier 1 evidence.
- F3 requires a new independent final PASS after all remaining runtime obligations pass before closure/commit.
- Case D or any other master stop condition returns to `HUMAN_REVIEW_REQUIRED`; F4 remains unopened.

## 12. Researcher handoff

**Ready for researcher:** NO

Continue automatically to F4 after F3 closure, checkpoint, and separate commit.

### Authorized F3 diagnostic continuation and phase closure

- The original QA cycle 1 `FAIL` / `HUMAN_REVIEW_REQUIRED` record above is preserved.
- Controlled diagnostic shutdown comparison reached the fixed cap: candidate `5/5` clean and accepted
  pre-F3 baseline `5/5` clean; the Carbonite `Destroying busy TaskGroup!` signature occurred in `0/5`
  candidate and `0/5` baseline diagnostic runs.
- Authorized Case C applies: `NON_REPRODUCIBLE_RUNTIME_TEARDOWN_INCIDENT`. Exact ownership remains
  unconfirmed; bounded log timing most strongly indicates renderer/Hydra/Carbonite terminal teardown.
  The evidence does not establish an F3 regression or confirmed accepted-baseline runtime debt.
- Tier 1 was reused from the unchanged candidate fingerprint. Resumed Tiers 2-4 passed, including the
  14/14 real-Kit F3 lifecycle run
  `20260911T043139290Z-12253e8bfeb94b61b5a789cf5ce40866`, natural exit code 0, and zero unexpected
  errors or TaskGroup signatures.
- Final independent F3 verdict: `PASS`; QA-triggered production repair cycles remain `0 / 3`.
- Diagnostic evidence: `docs/qa/evidence/TASK-0011/qa_diagnostic_continuation.json`.
- Compact program checkpoint: `docs/program_checkpoints/TASK-0002-F3.json`.
- Phase state: complete under standing F1-F4 authorization; final researcher review remains deferred until
  F4. This is not release acceptance or tag/push authorization.
- Next authorized phase after the separate F3 commit: F4 only.

## 13. Researcher decision

`F3_RUNTIME_TEARDOWN_DIAGNOSTIC_AUTHORIZED`; standing `PROGRAM_AUTHORIZED_F1_F4` remains valid if F3 passes.
