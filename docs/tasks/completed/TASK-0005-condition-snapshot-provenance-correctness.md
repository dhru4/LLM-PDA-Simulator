# TASK-0005 - Condition Snapshot Provenance Correctness Fix

**Status:** USER_ACCEPTED  
**Created:** 2026-09-10  
**Owner:** Orchestrator  
**Parent roadmap:** TASK-0002 R2 / C0  
**Baseline version:** v0.8.0 plus accepted TASK-0003 and TASK-0004 commit `9451ec2`

## 1. Researcher request

Begin C0 only. Correct the documented `ExperimentLogger` defect where the complete normalized Condition
object passed to `start_trial` is overwritten by/reduced to the condition ID before trial/run provenance is
recorded. Preserve the complete Condition snapshot and keep the condition ID separately available. Do not
redesign logging or change simulator behavior. Use Harness Efficiency v1, deterministic Pre-QA, independent
QA, and valid accepted-evidence reuse. Do not run real Omniverse unless genuinely required. Stop after QA
PASS at `AWAITING_RESEARCHER_C0_REVIEW`. Do not commit or push.

## 2. Purpose / user value

Restore scientific provenance correctness before the approved architecture migration begins, so recorded
trial metadata proves the full normalized Condition that actually governed the trial rather than retaining
only its identifier.

## 3. Classification and scope

**task_class:** `CLASS_B`  
**classification_rationale:** The CLASS A registry contains no patterns, so CLASS A is unavailable. The
defect is already documented in TASK-0002 R2 and directly visible as local parameter shadowing in
`ExperimentLogger.start_trial`; no external API or architecture uncertainty exists. The researcher gave a
task-bounded direction that Research is needed only for genuine uncertainty, so Research is skipped.  
**allow_list_pattern_id:** `N/A`  
**allow_list_pattern_version:** `N/A`  
**affected_domains:** `simulator_runtime` logging provenance; focused offline tests; task/anchor governance  
**protected_domains:** driving behavior, traffic, ego/PhysX, scenes/USD paths, HMI, AI/providers,
Scenario/Condition semantics, participant-data non-overwrite behavior, TASK-0001/TASK-0003 evidence  
**expected_file_scope:** `extension/llm_pda.simulator/llm_pda_simulator/experiment_logger.py`,
`tests/test_experiment_logger.py`, this manifest; Orchestrator-owned
`docs/qa/pre_qa_anchors/TASK-0005-v1.json` is read-only to Implementation  
**known_pattern_reused:** `None`

### In scope

- Remove the local shadowing that replaces the `condition` snapshot with the condition-ID string.
- Preserve the complete normalized Condition input in `condition_snapshot`.
- Preserve the separate existing `condition_id` field and compatible logging structure.
- Add focused deterministic regression tests for snapshot fidelity and non-overwrite suffix behavior.

### Out of scope

- Driving, traffic, ego physics/control, scene, HMI, AI, warning, event, or runtime lifecycle changes.
- F1/F2/F3/F4/U1/U2 architecture work.
- Broad logger redesign, schema migration, participant-data migration, or changes to existing data.
- Omniverse execution unless independent QA establishes a genuine runtime-only requirement.
- Commit or push.

## 4. Protected baseline behavior

- Existing condition ID validation, filenames, CSV fields, event/session metadata, and finalization remain
  compatible except for correcting `condition_snapshot` from an ID string to the supplied normalized object.
- Existing output files and participant data are never overwritten; repeat trial names retain run suffixes.
- Scenario/Condition independence and all runtime/scientific invariants remain unchanged.
- Accepted TASK-0001 and TASK-0003 runtime evidence remains authoritative when deterministic impact analysis
  confirms it is unaffected.

## 5. Researcher-controlled decisions

- Any expansion beyond the exact C0 provenance defect.
- Any logging schema redesign or compatibility break.
- Authorization to commit/push or begin F1.

## 6. Acceptance criteria

- [ ] AC-1 The complete supplied normalized Condition mapping is preserved in trial/run
  `condition_snapshot` provenance.
- [ ] AC-2 The condition ID remains separately present in the existing `condition_id` field.
- [ ] AC-3 Existing compatible logging fields and structures remain unchanged except where strictly necessary
  to correct the defect.
- [ ] AC-4 Existing participant-data non-overwrite behavior is preserved, including repeat-run suffixes.
- [ ] AC-5 A focused regression proves the corrected snapshot and separate ID behavior; a second regression
  protects non-overwrite behavior. The implementation record identifies the exact pre-fix failing assertion.
- [ ] AC-6 No unrelated simulator/runtime behavior or protected domain changes.
- [ ] AC-7 Harness Efficiency v1 records which accepted TASK-0001/TASK-0003 evidence is valid for reuse;
  uncertainty fails closed.
- [ ] AC-8 Omniverse QA is `NOT_EXECUTED` unless independent QA demonstrates deterministic logging/unit
  validation cannot establish the changed behavior.
- [ ] AC-9 The frozen deterministic Pre-QA gate returns `PRE_QA_READY` before QA delegation.
- [ ] AC-10 No commit or push occurs; QA PASS routes only to `AWAITING_RESEARCHER_C0_REVIEW`.

### Frozen Pre-QA obligations

**pre_qa_schema:** `llm_pda_pre_qa_v1`  
**pre_qa_obligations_frozen:** YES
**pre_qa_freeze_authority:** Orchestrator under explicit researcher C0 authorization  
**pre_qa_task_revision:** `C0-V1`  
**pre_qa_source_commit:** `9451ec2eafcdacabb479e4d95426090889d3d081`  
**pre_qa_researcher_approval_reference:** `TASK-0002-R2-C0-AUTHORIZATION-2026-09-10`  
**pre_qa_obligation_digest:** `ad4b3b3273e8d9fdd3693a8bbd52e8071778a01f50e2300219f495453ab0f609`

Approved read-only anchor path: `docs/qa/pre_qa_anchors/TASK-0005-v1.json`. Expected canonical anchor
SHA-256 is supplied independently by the Orchestrator in Implementation and QA handoffs and never defaulted
from this manifest or anchor. Implementation must not edit or recreate the anchor.

```json
{"schema":"llm_pda_pre_qa_v1","task_id":"TASK-0005","obligations":[{"requirement_id":"PREQA-001","description":"ExperimentLogger implementation remains present","verification_type":"file_exists","target":"extension/llm_pda.simulator/llm_pda_simulator/experiment_logger.py","required":true},{"requirement_id":"PREQA-002","description":"Focused ExperimentLogger regression test module exists","verification_type":"file_exists","target":"tests/test_experiment_logger.py","required":true},{"requirement_id":"PREQA-003","description":"Complete Condition snapshot and separate ID regression exists","verification_type":"test_exists","target":"tests/test_experiment_logger.py#test_start_trial_preserves_complete_condition_snapshot_and_separate_id","required":true},{"requirement_id":"PREQA-004","description":"Complete Condition snapshot and separate ID regression passes","verification_type":"test_passes","target":"tests.test_experiment_logger.ExperimentLoggerTests.test_start_trial_preserves_complete_condition_snapshot_and_separate_id","required":true},{"requirement_id":"PREQA-005","description":"Non-overwrite logging regression exists","verification_type":"test_exists","target":"tests/test_experiment_logger.py#test_start_trial_keeps_existing_non_overwrite_run_suffix_behavior","required":true},{"requirement_id":"PREQA-006","description":"Non-overwrite logging regression passes","verification_type":"test_passes","target":"tests.test_experiment_logger.ExperimentLoggerTests.test_start_trial_keeps_existing_non_overwrite_run_suffix_behavior","required":true},{"requirement_id":"PREQA-007","description":"Protected scene remains unchanged from the accepted baseline","verification_type":"path_unchanged","target":"scenes/highway_v4_physics.usda","reference":"9451ec2eafcdacabb479e4d95426090889d3d081","required":true},{"requirement_id":"PREQA-008","description":"Protected HMI remains unchanged from the accepted baseline","verification_type":"path_unchanged","target":"extension/llm_pda.simulator/llm_pda_simulator/hmi.py","reference":"9451ec2eafcdacabb479e4d95426090889d3d081","required":true},{"requirement_id":"PREQA-009","description":"Protected ScenarioManager remains unchanged from the accepted baseline","verification_type":"path_unchanged","target":"extension/llm_pda.simulator/llm_pda_simulator/scenario_manager.py","reference":"9451ec2eafcdacabb479e4d95426090889d3d081","required":true}]}
```

## 7. Research / Solution Design

**Research Agent status:** NOT_INVOKED - task-bounded researcher direction; no genuine uncertainty

### Current implementation relevant to task

`ExperimentLogger.start_trial(context, scenario, condition, ...)` reassigns its `condition` parameter to
the stripped `context["condition_id"]` string, then writes that string to both `condition_id` and
`condition_snapshot`. The complete normalized Condition argument is therefore lost from provenance.

### Recommended solution

Keep the supplied `condition` mapping intact. Store the validated context identifier in a distinct local
such as `condition_id`, use it for `self.context` and the separate metadata ID field, and store the supplied
Condition mapping in `condition_snapshot`. Add focused filesystem-isolated tests that redirect the logger's
experiment output root to a temporary directory.

### Alternatives considered

- Broad metadata/schema redesign: rejected as outside C0 and unnecessary.
- Reconstructing a snapshot from the ID: rejected because it cannot prove the actual normalized input.

### Affected modules/files

- `extension/llm_pda.simulator/llm_pda_simulator/experiment_logger.py`
- `tests/test_experiment_logger.py`

### Technical sources / API assumptions

- Repository-local Python behavior only; no external API assumption.

### Risks and assumptions

- Tests must close/finalize files and isolate output paths to avoid residue.
- Preserve the supplied mapping without broad copy/serialization semantic changes.

### Required automated tests

- Snapshot fidelity plus separate condition ID.
- Existing non-overwrite run suffix behavior.
- Focused logger test module and directly affected regression coverage.

### Required Omniverse/runtime tests

- None expected: the defect and correction are deterministic pure-Python metadata construction and file I/O.
  Independent QA must fail closed if actual impact differs.

### Edge cases

- Condition ID differs from other Condition contents.
- Repeated participant/session/trial/condition/scenario uses a new suffix and does not overwrite prior files.

### Research handoff

`RECOMMEND_DESIGN_REVIEW`

## 8. Orchestrator design decision

**Decision:** APPROVED  
**Approved design revision:** C0-V1  
**Acceptance criteria frozen:** YES

The design is a minimal defect correction with no architecture or runtime-behavior expansion. Implementation
is limited to the expected file scope and may not edit the protected Pre-QA anchor.

## 9. Implementation record

**Implementation Agent status:** READY_FOR_PRE_QA

### Files changed

- `extension/llm_pda.simulator/llm_pda_simulator/experiment_logger.py`
- `tests/test_experiment_logger.py` (added)
- `docs/tasks/active/TASK-0005-condition-snapshot-provenance-correctness.md`

### Implementation summary

Replaced the shadowing local `condition` ID string with a distinct `condition_id` local. The complete
supplied Condition mapping now remains available to the existing `condition_snapshot` metadata field,
while the validated identifier continues through the existing context and `condition_id` metadata field.
No logging structure, filename rule, or other runtime behavior was changed.

### Tests added/updated

- Added `test_start_trial_preserves_complete_condition_snapshot_and_separate_id`, which finalizes a
  filesystem-isolated trial and verifies the persisted complete nested mapping and separate ID.
- Added `test_start_trial_keeps_existing_non_overwrite_run_suffix_behavior`, which verifies `_run02`
  CSV/event names and byte-for-byte preservation of the first run files.
- Exact pre-fix evidence: `self.assertEqual(condition, metadata["condition_snapshot"])` failed because
  the expected complete mapping differed from actual `'condition-alpha'`.

### Commands executed

- `python -m unittest tests.test_experiment_logger.ExperimentLoggerTests.test_start_trial_preserves_complete_condition_snapshot_and_separate_id -v`
  before the production fix: expected FAIL at the snapshot equality assertion above (1 test, 1 failure).
- `python -m unittest tests.test_experiment_logger -v`: PASS (2 tests).
- `python -m unittest discover -s tests -v`: TASK-0005 and 61 other tests passed; 10 unrelated existing
  `PreQaReadinessTests` errored because they reference missing
  `docs/tasks/active/TASK-0004-harness-efficiency-v1.md` (73 run; 10 errors). No out-of-scope repair made.
- `python tools/validate_project.py`: PASS (`v0.8.0`; 16 modules; 8 scenarios; 5 conditions).
- `python tools/validate_usd_paths.py scenes/highway_v4_physics.usda`: PASS.
- `python tools/build_extension.py`: PASS; produced `dist/llm_pda.simulator-0.8.0.zip`.
- Canonical JSON SHA-256 of the read-only TASK-0005 anchor independently verified as
  `a4146a9190043d6b531e95118dba94d26fbce42f52f1631539ed2a7584b65ec2`; anchor not modified.
- `git diff --check -- extension/llm_pda.simulator/llm_pda_simulator/experiment_logger.py tests/test_experiment_logger.py`:
  PASS.

### Deviations / blockers

No design deviation or implementation blocker. The unrelated full-suite TASK-0004 active-path errors are
reported for Orchestrator/QA disposition. Deterministic impact inspection found no TASK-0001/TASK-0003
runtime artifact changes; their accepted evidence appears eligible for independent QA reuse, but
Implementation does not claim `PASS_REUSED`. Omniverse was not run.

### Implementation handoff

`READY_FOR_PRE_QA: YES`  
`READY_FOR_QA: YES`

### Orchestrator Pre-QA readiness gate

- Result: `PRE_QA_READY`
- Approved anchor: `docs/qa/pre_qa_anchors/TASK-0005-v1.json`
- Caller-supplied canonical anchor SHA-256:
  `a4146a9190043d6b531e95118dba94d26fbce42f52f1631539ed2a7584b65ec2`
- Candidate obligation digest:
  `ad4b3b3273e8d9fdd3693a8bbd52e8071778a01f50e2300219f495453ab0f609`
- PREQA-001 through PREQA-009: PASS; failed required IDs: none.
- The gate initially returned `PRE_QA_NOT_READY` for Orchestrator-authored manifest digest/frozen-state
  syntax, which the Orchestrator corrected without changing the protected anchor or obligations. This was
  pre-QA readiness correction and consumed no QA repair cycle.

## 10. QA record

**QA Agent status:** COMPLETE  
**Latest QA cycle:** 2  
**Overall verdict:** PASS

### QA cycle 1 - 2026-09-10T20:48:06.6276327Z - FAIL

### Automated/offline validation

- Run timestamp: `2026-09-10T20:48:06.6276327Z` from repository root at exact HEAD
  `9451ec2eafcdacabb479e4d95426090889d3d081`.
- Independently anchored Pre-QA command: `PRE_QA_READY`; caller-supplied canonical digest
  `a4146a9190043d6b531e95118dba94d26fbce42f52f1631539ed2a7584b65ec2` matched, the exact
  `TASK-0005` / `C0-V1` / source-commit / approval-reference tuple matched, and PREQA-001 through
  PREQA-009 passed.
- `python -m unittest tests.test_experiment_logger -v`: PASS, 2/2. The persisted complete nested
  Condition mapping remained distinct from `condition_id`, and repeat execution produced `_run02` files
  without changing the first run's bytes.
- `python tools/validate_project.py`: PASS (`v0.8.0`; 16 modules; 8 scenarios; 5 conditions).
- `python tools/validate_usd_paths.py scenes/highway_v4_physics.usda`: PASS (USDA text fallback).
- `python -m unittest discover -s tests -v`: FAIL (73 run; 10 errors). Every error is in
  `test_qa_harness.PreQaReadinessTests.setUp`, before its assertion, because
  `tests/test_qa_harness.py:182` loads the nonexistent
  `docs/tasks/active/TASK-0004-harness-efficiency-v1.md`.
- `python tools/build_extension.py`: NOT_EXECUTED. QA stopped at the first failing tier as required; the
  Implementation result is not represented as an independent QA PASS.

### Omniverse/runtime environment

- application/build: NOT_EXECUTED
- scene: `scenes/highway_v4_physics.usda` (static USD sentinel only)
- runtime test status: `NOT_EXECUTED` because Tier 1 failed; QA did not launch Omniverse. The C0 code path
  itself is deterministic Python metadata/file I/O, but a failed required offline tier forbids proceeding.

### Regression tests

- PASS_CURRENT: 63 discovery tests, including all C0 logger tests.
- FAIL: 10 accepted harness Pre-QA regressions could not execute their assertions because their shared
  fixture uses the stale TASK-0004 active-manifest path.
- Baseline provenance check: exact commit `9451ec2` already stores TASK-0004 under `docs/tasks/completed/`
  while the same commit's `tests/test_qa_harness.py` still hard-codes `docs/tasks/active/`; harness source
  and tests are unchanged in the TASK-0005 working tree. This is not caused by the C0 logger patch.
- Harness Efficiency scope result: `SCOPE_VIOLATION` for new `tests/test_experiment_logger.py` because the
  accepted domain map has no mapping for that path (`unknown_domain`). This uncertainty cannot support
  evidence reuse or convert the known full-suite failure into PASS.
- `PASS_REUSED`: none claimed. Existing TASK-0001/TASK-0003 runtime evidence was not needed or revalidated
  after the Tier-1 stop.

### Feature tests

- PASS_CURRENT: AC-1, AC-2, and AC-5 focused snapshot/separate-ID regression behavior.
- PASS_CURRENT: AC-4 repeat-run suffix and byte-preservation behavior.
- Static diff inspection found the production change limited to replacing the shadowing local with
  `condition_id`; protected scene, HMI, and ScenarioManager paths are unchanged from `9451ec2`.

### Edge/adversarial tests

- PASS_CURRENT: nested Condition fields whose contents differ from the ID are preserved in finalized JSON.
- PASS_CURRENT: identical participant/session/trial/scenario identifiers produce a distinct `_run02` CSV
  and event JSON without overwriting first-run bytes.
- Remaining tiers: NOT_EXECUTED after mandatory Tier-1 failure.

### Evidence/logs

- Evidence location: this QA-cycle record plus deterministic command output from repository root at
  `2026-09-10T20:48:06.6276327Z`; no Kit log exists because Omniverse was not launched.
- Concise failure excerpt:
  `FileNotFoundError: docs/tasks/active/TASK-0004-harness-efficiency-v1.md` from
  `PreQaReadinessTests.setUp` at `tests/test_qa_harness.py:182` (10 errors).

### Failure details

- Test/scenario: required Tier-1 `python -m unittest discover -s tests -v`.
- Expected: all repository tests execute and pass.
- Observed: 63 tests completed successfully and 10 harness tests errored during setup; aggregate result
  was `FAILED (errors=10)`.
- Reproduction: run the discovery command from exact HEAD `9451ec2` with the current candidate. The same
  commit proves the lifecycle mismatch: TASK-0004 is in `completed/`, while the test fixture names
  `active/`.
- Blocking decision: yes. `PROJECT_RULES.md` and Tier 1 of `docs/qa/QA_PROTOCOL.md` do not permit QA PASS
  with a failed mandatory automated command; Harness Efficiency also forbids treating stale or uncertain
  evidence as PASS.
- Suspected component: accepted QA harness test fixture/path lifecycle, not
  `ExperimentLogger` production behavior.

### Failure classification recommendation

`TEST_ERROR`

Recommended route: Orchestrator authorizes a bounded correction of the accepted harness tests/domain
mapping outside this QA agent's no-repair assignment, preserves this failure evidence, then returns
TASK-0005 through the applicable Pre-QA/independent QA sequence. No C0 production repair is indicated by
this cycle, and F1, commit, push, packaging, and real Omniverse remain unauthorized/not executed.

### QA cycle 2 - checkpoint resume - 2026-09-10T21:08:39.2571174Z

**Verdict:** PASS  
**Failure classification recommendation:** `NONE`

#### Rerun checks

- Direct Harness Efficiency scope classification for `tests/test_experiment_logger.py`: `SCOPE_OK`; the
  only resolved domain is the exact `logging_provenance` mapping.
- Adversarial classification for `tests/test_genuinely_unmapped.py`: `SCOPE_VIOLATION` with
  `unknown_domain`; genuinely unknown paths remain fail closed.
- Previously blocked `python -m unittest discover -s tests -v`: PASS, 74/74. Discovery necessarily
  recollected and passed both TASK-0005 logger tests; this is current-cycle PASS evidence in addition to
  the preserved focused checkpoint.

#### Auditable reused checks

- `PASS_REUSED` - focused C0 logger tests, source TASK-0005 QA cycle 1 / commit `9451ec2`, evidence digest
  `8e7f398c6750d7334312692006a1d5c31aaa767f2423d0a67b74365c2b5ee71d`. Current C0 fingerprints remain
  `experiment_logger.py=5bae75ee9656a9a04d5f73b3b6095cd63ee515e5cb456bb72f8e1a8a5af240aa` and
  `tests/test_experiment_logger.py=557e001627c740e75dfcfdf7ea6fffe9985b0b714452d743f85370c03fd25b7d`;
  TASK-0006 changed only harness tests/config. The full discovery above independently reran both tests.
- `PASS_REUSED` - anchored `PRE_QA_READY`, source TASK-0005 QA cycle 1 / commit `9451ec2`, evidence digest
  `5d9c97e0954e7734f82e2c164a48fab57a6089523f52ff0fd76df80c083dba69`. No TASK-0005 obligation artifact,
  gate implementation, or protected anchor changed; canonical anchor digest remains
  `a4146a9190043d6b531e95118dba94d26fbce42f52f1631539ed2a7584b65ec2` and obligation digest remains
  `ad4b3b3273e8d9fdd3693a8bbd52e8071778a01f50e2300219f495453ab0f609`.
- `PASS_REUSED` - project validation, source TASK-0005 QA cycle 1 / commit `9451ec2`, evidence digest
  `ea7ed0dc715b561e6fb329631af8e261fae2bc616a0c764650732a760ebc59e6`. Its production/scenario/condition
  inputs and Python 3.12 dependency are unchanged by TASK-0006.
- `PASS_REUSED` - USD path validation, source TASK-0005 QA cycle 1 / commit `9451ec2`, evidence digest
  `858fbd050337098c3f8d8c2b2372f7bb5eb42def99d306f42729f82ac1c2b8a0`. The unchanged scene SHA-256 is
  `22ec6c5951943de46c3c1cacf11971486def1b31194f1ee241dc12b9d20a1266`; the static validator dependency
  is unchanged.
- `PASS_REUSED` - extension build, source TASK-0006 QA cycle 1 / commit `9451ec2`, evidence digest
  `c024f0d5d20960f351bedd464e2f5dc598070e2eeb0877db7009f4a56ac118b7`. TASK-0006 built the same current
  C0 candidate; only task-manifest records changed afterward, so packaging inputs remain unchanged.

#### Scope, runtime, and route

- The only extension diff from `9451ec2` remains the authorized C0 `experiment_logger.py` correction;
  the production and focused-test fingerprints above match their pre-TASK-0006 values. HEAD remains
  `9451ec2`; no commit, push, F1 work, scene change, or protected simulator change occurred.
- Omniverse: `NOT_EXECUTED`. Deterministic logger/file-I/O tests establish C0, TASK-0006 changed no runtime
  or scene artifact, and no runtime-only uncertainty remains. This is not represented as executed runtime
  PASS.
- No unrelated passed checks were rerun. TASK-0005's QA-triggered repair/retry count remains `0 / 3` because
  TASK-0006 was a separate researcher-authorized prerequisite repair.
- Evidence location: this QA-cycle record and deterministic command output from repository root at the
  timestamp above. No Kit log was generated.

Recommended route: `AWAITING_RESEARCHER_C0_REVIEW`. This QA PASS authorizes only C0 researcher review; it
does not authorize F1, commit, push, release tagging, or Omniverse execution.

## 11. Orchestrator routing decision

**Route:** AWAITING_RESEARCHER_C0_REVIEW

**QA-triggered repair/retry cycles used:** 0 / 3

**Retry circuit breaker:** OPEN

Reason/evidence: QA cycle 1's `TEST_ERROR` was repaired by separately authorized TASK-0006, which received
independent QA PASS and Orchestrator scope verification. Resumed QA cycle 2 issued PASS: exact logger-test
scope is known, genuinely unmapped paths still fail closed, and full discovery passed 74/74. Unaffected C0,
Pre-QA, project/USD, and current-candidate build evidence was reused with recorded provenance. Omniverse was
not applicable. TASK-0005's repair count remains 0/3. Stop for researcher C0 review; F1 is not authorized.

## 12. Researcher handoff

**Ready for researcher:** YES

Release-candidate artifact: Not applicable; C0 is a bounded correctness fix and no packaging was authorized.

Manual acceptance steps:

1. Review the C0 fix, TASK-0006 prerequisite repair, and independent PASS evidence.
2. Accept or reject TASK-0005. F1 requires a separate future authorization.

## 13. Researcher decision

`USER_ACCEPTED`

**Decision:** ACCEPTED  
**Accepted:** 2026-09-10

The researcher accepts the exact bounded TASK-0005 C0 Condition Snapshot Provenance Correctness Fix.
Resumed QA cycle 2 PASS, the 0/3 QA repair accounting, all `PASS_REUSED` provenance, and Omniverse
`NOT_EXECUTED` applicability remain authoritative. This acceptance does not authorize F1, commit/push of
future work, or any behavior beyond the reviewed Condition-snapshot correction.
