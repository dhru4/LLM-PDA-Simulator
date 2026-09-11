# TASK-0009 - Harness and Repository Memory Task-Identity Integrity Repair

**Status:** USER_ACCEPTED
**Created:** 2026-09-10
**Owner:** Orchestrator
**Baseline version:** `66c30d0` plus preserved uncommitted TASK-0008 F1 candidate

## 1. Researcher request

Create one separate bounded infrastructure repair that removes the two blockers preventing TASK-0008 F1
from reaching Pre-QA: task-state-path coupling in Repository Memory tests and incompatible dotted legacy-test
targets in TASK-0008's frozen anchor. Preserve the completed F1 candidate exactly, independently QA this
repair, renew only TASK-0008 PREQA-010/011 invocation metadata under explicit researcher authority, then
resume TASK-0008 from Pre-QA without returning it to Implementation.

## 2. Purpose / user value

Make task identity stable across active/completed lifecycle movement and make Pre-QA execute repository tests
through a deterministic discovery-compatible form without weakening required checks.

## 3. Classification and scope

**task_class:** `CLASS_B`
**classification_rationale:** No ACTIVE CLASS A pattern exists. This is a bounded offline integrity repair to
accepted harness/memory tooling with explicit requirements and no unresolved external API.
**allow_list_pattern_id:** `N/A`
**allow_list_pattern_version:** `N/A`
**affected_domains:** qa_harness, repository_memory, governance tests/documentation
**protected_domains:** TASK-0008 F1 production/tests, simulator runtime, scene, physics, traffic, ego, HMI,
AI, Scenario/Condition semantics, participant data, F2-F4, U1-U2, CLASS A activation
**expected_file_scope:** `tools/memory/repository_memory.py`, `tests/test_repository_memory.py`,
`tools/qa/qa_harness.py`, `tests/test_qa_harness.py`, `docs/memory/README.md`, this manifest, repair QA
evidence; Orchestrator-only anchors `TASK-0009-v1.json` and `TASK-0008-v1.1.json`
**known_pattern_reused:** `None`

### In scope

- Exact task-ID manifest resolver over `docs/tasks/active/` and `docs/tasks/completed/` with deterministic
  missing/duplicate failure.
- Repository Memory packet tests use identity resolution rather than TASK-0007 lifecycle state.
- Narrow executable invariant tests covering active, completed, moved, duplicate, and missing IDs.
- Pre-QA discovery target syntax with exact file validation, nonzero test execution, and failure propagation.
- Concise README distinction between verified experience and executable invariant.

### Out of scope

- Any TASK-0008 production/test change, memory catalog redesign/promotion, runtime/scene/scientific change,
later migration phase, dependency, Omniverse run, commit/push before independent repair QA PASS.

## 4. Protected baseline behavior

- TASK-0008 candidate hashes remain `platform_contracts.py` =
  `1630cdeed5283049e82b5ffa3ceaea96344d116b9f868c8198f50adb93600438` and
  `test_platform_contracts.py` = `c567053854cb3cbf8317ef8f3e63350e533a9529e58a88cb8a50b770ea5cc422`.
- Repository Memory remains informational and all authority flags remain false.
- Existing dotted unittest targets retain behavior; new discovery syntax is additive and fail-closed.
- No current simulator behavior or accepted task authority changes.

## 5. Researcher-controlled decisions

The researcher explicitly authorizes only TASK-0008 anchor renewal from V1 to V1.1 for PREQA-010/011
invocation metadata. No substantive F1 obligation may change.

## 6. Acceptance criteria

- [ ] AC-1 Exact task-ID resolution finds one active or completed manifest without callers knowing state.
- [ ] AC-2 Missing and duplicate IDs fail closed; no fuzzy lookup or task database is introduced.
- [ ] AC-3 Moving an accepted task between lifecycle directories preserves identity resolution.
- [ ] AC-4 Repository Memory tests no longer require TASK-0007's former active path and all memory authority
  boundaries remain unchanged.
- [ ] AC-5 Pre-QA `discover:tests/<exact_test_file>.py` executes the intended nonzero test module
  deterministically; missing/mistyped/zero-test/failing targets fail closed.
- [ ] AC-6 Existing dotted test targets and harness tests remain compatible.
- [ ] AC-7 Full discovery and all applicable offline release-blocking checks pass; Omniverse is not executed.
- [ ] AC-8 TASK-0008 implementation/test hashes, its 0/3 counter, and F2-F4 not-started state remain unchanged.
- [ ] AC-9 README records that verified experience is advisory while an executable invariant enforces the
  lifecycle-path lesson; no memory authority or automatic promotion is added.
- [ ] AC-10 Independent repair QA PASS is required before TASK-0008 anchor V1.1 is activated or F1 resumes.

### Frozen Pre-QA obligations

**pre_qa_schema:** `llm_pda_pre_qa_v1`
**pre_qa_obligations_frozen:** YES
**pre_qa_freeze_authority:** Orchestrator under explicit repair authorization
**pre_qa_task_revision:** `V1`
**pre_qa_source_commit:** `66c30d0692e681ebe15121d3133efb15bb5832c1`
**pre_qa_researcher_approval_reference:** `HARNESS-MEMORY-INTEGRITY-REPAIR-2026-09-10`
**pre_qa_obligation_digest:** `cf65f90e16a3ae8ec5af0bbb1b3f8aa282c06b8f7a041e125f37cf89560768d2`

Approved read-only anchor: `docs/qa/pre_qa_anchors/TASK-0009-v1.json`.
Expected canonical anchor SHA-256:
`c5691fe54f171fc715fcde7ad9fe22844270a4d0e61783be32fb58cd61941803`.
PREQA-001 through PREQA-012 in that anchor are required.

```json
{"schema":"llm_pda_pre_qa_v1","task_id":"TASK-0009","obligations":[{"requirement_id":"PREQA-001","description":"Repository Memory exposes deterministic task-manifest resolution","verification_type":"test_passes","target":"tests.test_repository_memory.TaskManifestResolverTests.test_resolves_active_and_completed_without_state_path","required":true},{"requirement_id":"PREQA-002","description":"Duplicate and missing task identities fail closed","verification_type":"test_passes","target":"tests.test_repository_memory.TaskManifestResolverTests.test_duplicate_and_missing_task_ids_fail_closed","required":true},{"requirement_id":"PREQA-003","description":"Packet context no longer hard-codes TASK-0007 task-state path","verification_type":"test_passes","target":"tests.test_repository_memory.TaskManifestResolverTests.test_packet_context_uses_identity_resolution","required":true},{"requirement_id":"PREQA-004","description":"All Repository Memory tests pass","verification_type":"test_passes","target":"tests.test_repository_memory","required":true},{"requirement_id":"PREQA-005","description":"Discovery-compatible Pre-QA target executes intended tests","verification_type":"test_passes","target":"tests.test_qa_harness.PreQaDiscoveryTargetTests.test_discovery_target_executes_intended_tests","required":true},{"requirement_id":"PREQA-006","description":"Missing mistyped and zero-test discovery targets fail closed","verification_type":"test_passes","target":"tests.test_qa_harness.PreQaDiscoveryTargetTests.test_invalid_discovery_targets_fail_closed","required":true},{"requirement_id":"PREQA-007","description":"All Harness Efficiency tests pass","verification_type":"test_passes","target":"tests.test_qa_harness","required":true},{"requirement_id":"PREQA-008","description":"TASK-0008 F1 candidate hashes remain exactly preserved","verification_type":"test_passes","target":"tests.test_qa_harness.PreQaDiscoveryTargetTests.test_task_0008_candidate_hashes_are_preserved","required":true},{"requirement_id":"PREQA-009","description":"No CLASS A pattern is activated","verification_type":"value_equals","target":"docs/qa/class_a_patterns.json#patterns","expected":[],"required":true},{"requirement_id":"PREQA-010","description":"Approved TASK-0002 parent authority remains unchanged","verification_type":"path_unchanged","target":"docs/tasks/active/TASK-0002-target-modular-platform-architecture.md","reference":"200f07993a3619afb5899071eb90c22bac48140a","required":true},{"requirement_id":"PREQA-011","description":"Simulator runtime lifecycle remains unchanged","verification_type":"path_unchanged","target":"extension/llm_pda.simulator/llm_pda_simulator/scenario_manager.py","reference":"66c30d0692e681ebe15121d3133efb15bb5832c1","required":true},{"requirement_id":"PREQA-012","description":"USD scene remains unchanged","verification_type":"path_unchanged","target":"scenes/highway_v4_physics.usda","reference":"66c30d0692e681ebe15121d3133efb15bb5832c1","required":true}]}
```

## 7. Research / Solution Design

**Research Agent status:** SKIPPED - exact failure mechanisms and bounded stdlib repair are known.

### Recommended solution

Expose `resolve_task_manifest(root, task_id)` from Repository Memory tooling. Normalize only exact uppercase
`TASK-NNNN` identity, enumerate the two permitted lifecycle directories in fixed order, match exact filename
identity, and raise MemoryValidationError for zero or multiple matches. Use it in packet test context.

Extend the Pre-QA default test runner with additive `discover:tests/<basename>.py` syntax. Validate that the
target is an exact existing file directly under `tests/`, invoke unittest discovery for that exact basename,
and require both exit zero and a parsed `Ran N tests` count greater than zero. Preserve dotted-target behavior.

### Required tests

The exact PREQA-001 through PREQA-008 tests, full memory/harness suites, full discovery, validators/build,
authority non-escalation, actual diff/scope, and meaningful whitespace checks.

### Required Omniverse/runtime tests

None; runtime and scene paths are protected and this repair is offline-only.

### Research handoff

`RECOMMEND_DESIGN_REVIEW` (Research skipped; bounded design resolved.)

## 8. Orchestrator design decision

**Decision:** APPROVED
**Approved design revision:** V1
**Acceptance criteria frozen:** YES

TASK-0008 old anchor: `TASK-0008-v1.json`; canonical digest
`a8396a05a38c092973656505f8f823115f22268f92e8c55f3f6ed4b97d097070`.
Renewed anchor: `TASK-0008-v1.1.json`; canonical digest
`a00b77ca8ac0a9819061525bd4b038223a42e463170907253b4968a80dbccaf7`; obligation digest
`7b7359d4e8b9b50cf02117ff15f3826be312a10cf2f657fed14676fe2fe8fc71`. Only task revision,
approval reference, and PREQA-010/011 target/description metadata change; all 18 required obligations and
their substantive meaning remain.

## 9. Implementation record

**Implementation Agent status:** READY_FOR_PRE_QA

### Files changed

- Modified `tools/memory/repository_memory.py`.
- Modified `tests/test_repository_memory.py`.
- Modified `tools/qa/qa_harness.py`.
- Modified `tests/test_qa_harness.py`.
- Modified `docs/memory/README.md`.
- Updated only this Implementation record in
  `docs/tasks/active/TASK-0009-harness-memory-integrity-repair.md`.

### Implementation summary

- Added exported `resolve_task_manifest(root, task_id)` with exact uppercase `TASK-NNNN` validation,
  fixed-order active/completed enumeration, exact filename identity matching, repository-boundary checking,
  and deterministic missing/duplicate failure through `MemoryValidationError`.
- Changed Repository Memory packet context to accept task identity plus manifest digest and derive the current
  lifecycle path from the resolver. No caller-supplied lifecycle path or TASK-0007 active-state assumption
  remains in packet tests.
- Added exact `discover:tests/<basename>.py` Pre-QA execution. The runner accepts only a Python filename
  directly under the repository `tests/` directory, invokes unittest discovery with that exact basename,
  requires exactly one parsed positive `Ran N tests` count and exit zero, and propagates nonzero execution.
  Existing dotted unittest target behavior is unchanged.
- Documented that verified experience remains advisory while executable invariants enforce lifecycle-safe
  behavior; Repository Memory authority and promotion behavior remain unchanged.

### Tests added/updated

- Added the exact frozen `TaskManifestResolverTests` PREQA-001 through PREQA-003 methods, covering active,
  completed, moved, duplicate, missing, malformed-case, non-fuzzy identity, and packet resolution behavior.
- Added the exact frozen `PreQaDiscoveryTargetTests` PREQA-005, PREQA-006, and PREQA-008 methods, plus dotted
  target compatibility. Coverage includes exact-file selection, missing/mistyped/nested/zero-test rejection,
  failing-test propagation, and protected TASK-0008 hashes.
- Updated packet/authority-boundary tests for identity-only context and the new read-only exported resolver.

### Commands executed

- `python -m py_compile tools/memory/repository_memory.py tests/test_repository_memory.py tools/qa/qa_harness.py tests/test_qa_harness.py` -> PASS.
- `python -m unittest tests.test_repository_memory -v` -> PASS (30 tests).
- `python -m unittest tests.test_qa_harness -v` -> PASS (43 tests).
- Direct runner checks for `discover:tests/test_repository_memory.py`,
  `discover:tests/test_qa_harness.py`, and a dotted method target -> PASS (30, 43, and 1 tests respectively).
- `python tools/validate_project.py` -> PASS (`v0.8.0`; 17 modules; 8 scenarios; 5 conditions).
- `python tools/validate_usd_paths.py scenes/highway_v4_physics.usda` -> PASS (USDA text fallback).
- `python -m unittest discover -s tests -v` -> PASS (121 tests).
- `python tools/build_extension.py` -> PASS (`dist/llm_pda.simulator-0.8.0.zip`).
- Repository Memory authority-boundary focused suite -> PASS (2 tests); all authority flags remain false.
- TASK-0008 protected SHA-256 checks -> PASS:
  `1630cdeed5283049e82b5ffa3ceaea96344d116b9f868c8198f50adb93600438` and
  `c567053854cb3cbf8317ef8f3e63350e533a9529e58a88cb8a50b770ea5cc422`.
- Canonical anchor digest checks -> PASS for TASK-0009 V1, TASK-0008 V1, and TASK-0008 V1.1 against the
  externally supplied digests. TASK-0008 remains at 0/3 repair cycles with F2-F4 not started.
- `git diff --name-only` -> PASS: only the five approved tracked implementation/test/documentation files
  before this assigned manifest-record update; `git diff --check` -> PASS.
- Omniverse/runtime -> NOT_EXECUTED (explicitly out of scope).

### Deviations / blockers

- No design deviations or blockers. The Windows workspace sandbox helper failed during setup, so the same
  Codex `apply_patch` executable and read/test commands were invoked through the approved host execution
  path. No anchor, TASK-0008 file, protected production/test file, commit, or push was changed or performed.
- The independently anchored Pre-QA gate was not run; it remains Orchestrator-owned.

### Implementation handoff

`READY_FOR_PRE_QA: YES`
`READY_FOR_QA: NO`

## 10. QA record

**QA Agent status:** COMPLETE
**QA cycle:** 1
**Overall verdict:** PASS

### Evidence/logs

- `docs/qa/evidence/TASK-0009/`
- Cycle 1 evidence: `docs/qa/evidence/TASK-0009/qa_cycle_1.json`
- Frozen anchor independently verified: canonical SHA-256
  `c5691fe54f171fc715fcde7ad9fe22844270a4d0e61783be32fb58cd61941803`; candidate obligation SHA-256
  `cf65f90e16a3ae8ec5af0bbb1b3f8aa282c06b8f7a041e125f37cf89560768d2`; PREQA-001 through PREQA-012
  independently replayed PASS.
- Focused suites: Repository Memory 30/30 PASS; QA Harness 43/43 PASS.
- Adversarial cases: exact active/completed/moved identity resolution PASS; duplicate, missing, malformed, and
  non-fuzzy identities fail closed; discovery exact-file and dotted compatibility PASS; missing, mistyped,
  nested, zero-test, and failing discovery targets fail closed.
- Full discovery: 121/121 PASS.
- `python tools/validate_project.py` -> PASS (`v0.8.0`; 17 modules; 8 scenarios; 5 conditions).
- `python tools/validate_usd_paths.py scenes/highway_v4_physics.usda` -> PASS (USDA text fallback).
- `python tools/build_extension.py` -> PASS (`dist/llm_pda.simulator-0.8.0.zip`).
- Repository Memory validation -> PASS (`VALID`; all authority flags false); no CLASS A pattern activated.
- Actual implementation delta is exactly the five approved harness/memory files; `git diff --check` PASS;
  runtime and scene paths unchanged.
- Protected TASK-0008 hashes -> PASS: `platform_contracts.py`
  `1630cdeed5283049e82b5ffa3ceaea96344d116b9f868c8198f50adb93600438`; tests
  `c567053854cb3cbf8317ef8f3e63350e533a9529e58a88cb8a50b770ea5cc422`. TASK-0008 remains 0/3 with
  F2-F4 not started.
- Omniverse/runtime: `SKIPPED` as explicitly not applicable; this offline-only repair changes no simulator
  runtime, scene, physics, or scientific behavior.
- Limitations: none.
- Recommended route: close and separately commit TASK-0009, then activate the renewed TASK-0008 V1.1 anchor
  and resume F1 at Pre-QA without returning to Implementation.

### Pre-QA readiness

- Result: `PRE_QA_READY`
- Gate evidence: `docs/qa/evidence/TASK-0009/pre_qa_readiness.json`
- Approved anchor digest: `c5691fe54f171fc715fcde7ad9fe22844270a4d0e61783be32fb58cd61941803`
- Candidate obligation digest: `cf65f90e16a3ae8ec5af0bbb1b3f8aa282c06b8f7a041e125f37cf89560768d2`
- All PREQA-001 through PREQA-012 passed; this did not consume a QA repair cycle.

## 11. Orchestrator routing decision

**Route:** USER_ACCEPTED
**QA-triggered repair/retry cycles used:** 0 / 3
**Retry circuit breaker:** OPEN

## 12. Researcher handoff

**Ready for researcher:** N/A - closed under the researcher's explicit contingent authorization after QA PASS.

After repair QA PASS, resume existing TASK-0008 at renewed Pre-QA; do not return F1 to Implementation.

### Closure

- Independent QA cycle 1: `PASS`.
- Researcher-authorized contingent action: close and commit this repair separately, activate
  `TASK-0008-v1.1.json`, and resume TASK-0008 at Pre-QA.
- No release tag, push, runtime migration, or later phase is authorized by this repair closure itself.

## 13. Researcher decision

`REPAIR_AND_EXACT_F1_ANCHOR_RENEWAL_AUTHORIZED`
