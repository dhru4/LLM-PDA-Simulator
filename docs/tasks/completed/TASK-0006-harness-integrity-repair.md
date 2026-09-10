# TASK-0006 - Harness Integrity Repair: TASK-0004 Path Resolution and Logger-Test Domain Mapping

**Status:** USER_ACCEPTED  
**Created:** 2026-09-10  
**Owner:** Orchestrator  
**Baseline:** accepted Harness Efficiency v1 commit `9451ec2`

## 1. Researcher request

Create one separate bounded deterministic/offline harness-maintenance task to repair only the two Harness
Efficiency defects blocking TASK-0005 QA: stale self-test references to TASK-0004 under `active/` after its
accepted move to `completed/`, and the missing narrow domain mapping for
`tests/test_experiment_logger.py`. Do not modify C0, simulator behavior, TASK-0002, TASK-0004 governance, or
CLASS A activation. After independent repair-task PASS, stop for Orchestrator scope verification, then
resume TASK-0005 QA from its existing checkpoint without consuming its repair counter. Do not run
Omniverse, commit, push, or begin F1.

## 2. Purpose / user value

Restore the accepted harness's own deterministic test integrity and allow the authorized C0 logger test to
participate in fail-closed scope analysis without weakening unknown-domain protection.

## 3. Classification and scope

**task_class:** `CLASS_B`  
**classification_rationale:** The CLASS A registry is empty. Both failures have exact local causes and the
researcher explicitly authorizes this bounded repair; no design/API uncertainty requires Research.  
**allow_list_pattern_id:** `N/A`  
**allow_list_pattern_version:** `N/A`  
**affected_domains:** `qa_harness`, `governance` harness configuration  
**protected_domains:** simulator runtime, scenes, scientific semantics, TASK-0002, TASK-0004 accepted
governance, TASK-0005 implementation/evidence/accounting, CLASS A registry state  
**expected_file_scope:** `tests/test_qa_harness.py`, `docs/qa/qa_harness_config.json`, this manifest;
Orchestrator-owned `docs/qa/pre_qa_anchors/TASK-0006-v1.json` is read-only to Implementation  
**known_pattern_reused:** `None`

### In scope

- Correct the two stale TASK-0004 manifest paths in harness self-tests to the authoritative completed path.
- Add one exact `logging_provenance` mapping for `tests/test_experiment_logger.py`.
- Add/adjust focused harness assertions proving the known mapping and genuinely unknown fail-closed behavior.

### Out of scope

- General harness refactoring or broader test globs.
- TASK-0005 production/tests/manifest, `experiment_logger.py`, TASK-0002, completed TASK-0004, runtime,
  scenes, traffic, ego, HMI, AI, Study/Scenario/Condition semantics, or CLASS A changes.
- Omniverse, commit/push, F1 or later migration phases.

## 4. Protected baseline behavior

- Harness classification, audit, checkpoint, fingerprint, retry, trust-anchor, and fail-closed behavior remain
  unchanged outside the two authorized corrections.
- Genuinely unmapped paths continue to return unknown-domain/uncertain scope results.
- TASK-0005 remains `BLOCKED`, preserves C0 PASS evidence and `PRE_QA_READY`, and stays at 0/3 repair cycles
  until this task passes and the Orchestrator resumes its QA.
- Pre-repair protected SHA-256 fingerprints:
  `experiment_logger.py=5bae75ee9656a9a04d5f73b3b6095cd63ee515e5cb456bb72f8e1a8a5af240aa`,
  `tests/test_experiment_logger.py=557e001627c740e75dfcfdf7ea6fffe9985b0b714452d743f85370c03fd25b7d`,
  `TASK-0002=e0e5a211fd09afd74826d4d440264af1b50e22a9de835050585d200ec908f75c`,
  `TASK-0005=b90042acca9d114b888e59f7502ad5ae98367b88c3eac1a5c5c52259390d06e8`.

## 5. Researcher-controlled decisions

- Any expansion beyond the two identified harness defects.
- Commit/push, CLASS A activation, TASK-0005 production changes, or F1.

## 6. Acceptance criteria

- [ ] AC-1 All stale TASK-0004 active-path assumptions use the authoritative completed-task location.
- [ ] AC-2 Existing harness behavior remains otherwise unchanged.
- [ ] AC-3 `tests/test_experiment_logger.py` maps only to the known `logging_provenance` domain.
- [ ] AC-4 The mapping is exact, not a broad `tests/**` glob.
- [ ] AC-5 Genuinely unmapped tests still fail closed as unknown/uncertain.
- [ ] AC-6 The ten previously failing TASK-0004 path-dependent harness tests pass.
- [ ] AC-7 Logger-test scope no longer reports `unknown_domain`.
- [ ] AC-8 All Harness Efficiency self-tests pass.
- [ ] AC-9 Completed TASK-0004 governance and CLASS A registry state remain unchanged/inactive.
- [ ] AC-10 TASK-0005 implementation/tests/evidence/accounting and TASK-0002 remain untouched during repair.
- [ ] AC-11 `git diff --check` passes; no Omniverse, commit, push, or F1 occurs.
- [ ] AC-12 Independent QA issues PASS or FAIL.

### Frozen Pre-QA obligations

**pre_qa_schema:** `llm_pda_pre_qa_v1`  
**pre_qa_obligations_frozen:** YES
**pre_qa_freeze_authority:** Orchestrator under explicit researcher TASK-0006 authorization  
**pre_qa_task_revision:** `V1`  
**pre_qa_source_commit:** `9451ec2eafcdacabb479e4d95426090889d3d081`  
**pre_qa_researcher_approval_reference:** `TASK-0006-HARNESS-INTEGRITY-REPAIR-2026-09-10`  
**pre_qa_obligation_digest:** `62bd9c25e4ec0d43dc9febf28db6fd4c29e22ca9be5b43e45497c61ec50f41d8`

Approved read-only anchor: `docs/qa/pre_qa_anchors/TASK-0006-v1.json`. Independently supplied canonical
anchor SHA-256: `7635f9a2a0ee498426e5b6bab98db68176d64b94913e86cd15b37b588f47f87c`.
Implementation must not edit or recreate the anchor.

```json
{"schema":"llm_pda_pre_qa_v1","task_id":"TASK-0006","obligations":[{"requirement_id":"PREQA-001","description":"Harness self-test module exists","verification_type":"file_exists","target":"tests/test_qa_harness.py","required":true},{"requirement_id":"PREQA-002","description":"Logger provenance tests have an exact narrow domain mapping","verification_type":"value_equals","target":"docs/qa/qa_harness_config.json#domain_paths","expected":{"governance":["AGENTS.md","PROJECT_RULES.md","docs/**"],"qa_harness":["tools/qa/**","tests/test_qa_harness.py"],"logging_provenance":["tests/test_experiment_logger.py"],"simulator_runtime":["extension/**"],"scenes":["scenes/**"],"scenarios":["scenarios/**"],"conditions":["conditions/**"],"participant_data":["participant_data/**","data/**"]},"required":true},{"requirement_id":"PREQA-003","description":"Narrow logger provenance domain regression exists","verification_type":"test_exists","target":"tests/test_qa_harness.py#test_logger_provenance_test_has_narrow_known_domain","required":true},{"requirement_id":"PREQA-004","description":"Narrow logger provenance domain regression passes","verification_type":"test_passes","target":"tests.test_qa_harness.ScopeFingerprintTests.test_logger_provenance_test_has_narrow_known_domain","required":true},{"requirement_id":"PREQA-005","description":"Unknown-domain behavior remains fail closed","verification_type":"test_passes","target":"tests.test_qa_harness.CheckpointRepairTests.test_repair_reuse_invalidate_continue_and_uncertain","required":true},{"requirement_id":"PREQA-006","description":"All Harness Efficiency self-tests pass including corrected TASK-0004 resolution","verification_type":"test_passes","target":"tests.test_qa_harness","required":true},{"requirement_id":"PREQA-007","description":"Accepted TASK-0004 record remains unchanged","verification_type":"path_unchanged","target":"docs/tasks/completed/TASK-0004-harness-efficiency-v1.md","reference":"9451ec2eafcdacabb479e4d95426090889d3d081","required":true},{"requirement_id":"PREQA-008","description":"No CLASS A pattern is activated","verification_type":"value_equals","target":"docs/qa/class_a_patterns.json#patterns","expected":[],"required":true},{"requirement_id":"PREQA-009","description":"Protected scene remains unchanged","verification_type":"path_unchanged","target":"scenes/highway_v4_physics.usda","reference":"9451ec2eafcdacabb479e4d95426090889d3d081","required":true}]}
```

## 7. Research / Solution Design

**Research Agent status:** NOT_INVOKED - researcher-directed bounded repair; no genuine uncertainty

### Current implementation relevant to task

`tests/test_qa_harness.py` lines 182 and 287 resolve TASK-0004 under `docs/tasks/active/`, while accepted
commit `9451ec2` correctly stores it under `docs/tasks/completed/`. `qa_harness_config.json` has no mapping
for the authorized `tests/test_experiment_logger.py`, so scope analysis reports `unknown_domain`.

### Recommended solution

Change only those two path components from `active` to `completed`; add exact
`"logging_provenance": ["tests/test_experiment_logger.py"]` under `domain_paths`; add a narrow regression
that loads the real config, proves this exact mapping, and proves another unmapped test remains unknown.

### Affected modules/files

- `tests/test_qa_harness.py`
- `docs/qa/qa_harness_config.json`

### Risks, required tests, and runtime applicability

- Broad mapping could weaken fail-closed behavior; exact path plus negative assertion is mandatory.
- Run focused mapping/path regressions, full `tests.test_qa_harness`, full discovery, project/USD/build checks
  as required by QA. Omniverse is not applicable because no runtime artifact may change.

### Research handoff

`RECOMMEND_DESIGN_REVIEW`

## 8. Orchestrator design decision

**Decision:** APPROVED  
**Approved design revision:** V1  
**Acceptance criteria frozen:** YES

Implementation is limited to the two expected harness/config files and its assigned manifest record.

## 9. Implementation record

**Implementation Agent status:** READY_FOR_PRE_QA

### Files changed

- `tests/test_qa_harness.py`
- `docs/qa/qa_harness_config.json`
- `docs/tasks/active/TASK-0006-harness-integrity-repair.md` (assigned implementation record/status only)

### Implementation summary

- Resolved both stale TASK-0004 self-test manifest references from `docs/tasks/active/` to the
  authoritative `docs/tasks/completed/` location.
- Added only the exact `tests/test_experiment_logger.py` path to the `logging_provenance` domain.
- Preserved fail-closed handling for genuinely unmapped tests and all protected pre-repair fingerprints.

### Tests added/updated

- Added frozen regression
  `ScopeFingerprintTests.test_logger_provenance_test_has_narrow_known_domain`, proving the exact known
  domain and that `tests/test_genuinely_unmapped.py` remains unmapped.
- Updated the two existing TASK-0004 path-dependent self-test fixtures to the completed manifest path.

### Commands executed

- Canonical anchor verification using `qa_harness.sha256_json`: PASS
  (`7635f9a2a0ee498426e5b6bab98db68176d64b94913e86cd15b37b588f47f87c`).
- Protected SHA-256 fingerprint verification before and after implementation: PASS; all four manifest
  fingerprints unchanged.
- `python -m unittest tests.test_qa_harness.ScopeFingerprintTests.test_logger_provenance_test_has_narrow_known_domain -v`: PASS (1 test).
- `python -m unittest tests.test_qa_harness.CheckpointRepairTests.test_repair_reuse_invalidate_continue_and_uncertain -v`: PASS (1 test).
- `python -m unittest tests.test_qa_harness -v`: PASS (39 tests).
- `python tools/validate_project.py`: PASS.
- `python tools/validate_usd_paths.py scenes/highway_v4_physics.usda`: PASS.
- `python -m unittest discover -s tests -v`: PASS (74 tests).
- `python tools/build_extension.py`: PASS (`dist/llm_pda.simulator-0.8.0.zip`).
- `git diff --check`: PASS.
- Baseline comparisons for completed TASK-0004, CLASS A registry, and protected scene against
  `9451ec2eafcdacabb479e4d95426090889d3d081`: PASS; CLASS A patterns remain empty.
- Omniverse: NOT_EXECUTED (out of scope).


### Deviations / blockers

- No design deviations or blockers. The Windows sandbox helper failed during reads/patch setup, so the
  authorized elevated read/test path and verified Codex patch engine were used as directed.

### Implementation handoff

`READY_FOR_PRE_QA: YES`  
`READY_FOR_QA: YES`

### Orchestrator Pre-QA readiness gate

- Result: `PRE_QA_READY`; PREQA-001 through PREQA-009 PASS; no failed required IDs.
- Protected anchor: `docs/qa/pre_qa_anchors/TASK-0006-v1.json`.
- Caller-supplied canonical anchor SHA-256:
  `7635f9a2a0ee498426e5b6bab98db68176d64b94913e86cd15b37b588f47f87c`.
- Candidate obligation-record digest:
  `62bd9c25e4ec0d43dc9febf28db6fd4c29e22ca9be5b43e45497c61ec50f41d8`.
- Initial `PRE_QA_NOT_READY` was an Orchestrator-authored declared-digest calculation error. Only that
  manifest field was corrected; the protected anchor and frozen obligations did not change. No QA repair
  cycle was consumed.

## 10. QA record

**QA Agent status:** COMPLETE  
**QA cycle:** 1  
**Overall verdict:** PASS

### Automated/offline validation

- Run timestamp: `2026-09-10T21:05:46.3097262Z` from repository root at exact HEAD
  `9451ec2eafcdacabb479e4d95426090889d3d081`.
- Independently anchored Pre-QA: `PRE_QA_READY`; caller-supplied canonical digest
  `7635f9a2a0ee498426e5b6bab98db68176d64b94913e86cd15b37b588f47f87c` matched, the exact
  TASK-0006/V1/source-commit/approval tuple matched, and PREQA-001 through PREQA-009 passed.
- Focused narrow-mapping plus unknown-impact tests: PASS, 2/2.
- `python -m unittest tests.test_qa_harness -v`: PASS, 39/39, including all ten formerly blocked
  `PreQaReadinessTests`.
- `python tools/validate_project.py`: PASS (`v0.8.0`; 16 modules; 8 scenarios; 5 conditions).
- `python tools/validate_usd_paths.py scenes/highway_v4_physics.usda`: PASS (USDA text fallback).
- `python -m unittest discover -s tests -v`: PASS, 74/74.
- `python tools/build_extension.py`: PASS; produced ignored deterministic artifact
  `dist/llm_pda.simulator-0.8.0.zip`.
- `git diff --check`: PASS.

### Scope, provenance, and adversarial evidence

- Candidate diff contains exactly two TASK-0004 path substitutions from `active` to `completed`, one exact
  `"logging_provenance": ["tests/test_experiment_logger.py"]` mapping, and one focused positive/negative
  regression. No broad `tests/**` mapping was introduced.
- Direct harness scope for `tests/test_experiment_logger.py`: `SCOPE_OK`, domain
  `logging_provenance`. Direct scope for `tests/test_genuinely_unmapped.py`: `SCOPE_VIOLATION` with
  `unknown_domain`; fail-closed behavior remains effective.
- Accepted `docs/tasks/completed/TASK-0004-harness-efficiency-v1.md` and
  `docs/qa/class_a_patterns.json` are unchanged from `9451ec2`; registry validation passed with
  `patterns: []`.
- Protected SHA-256 values independently matched the frozen manifest exactly:
  `experiment_logger.py=5bae75ee9656a9a04d5f73b3b6095cd63ee515e5cb456bb72f8e1a8a5af240aa`,
  `tests/test_experiment_logger.py=557e001627c740e75dfcfdf7ea6fffe9985b0b714452d743f85370c03fd25b7d`,
  `TASK-0002=e0e5a211fd09afd74826d4d440264af1b50e22a9de835050585d200ec908f75c`, and
  `TASK-0005=b90042acca9d114b888e59f7502ad5ae98367b88c3eac1a5c5c52259390d06e8`.
- HEAD remained `9451ec2`; no commit or push occurred.

### Omniverse/runtime environment

- Status: `NOT_EXECUTED` by design. TASK-0006 changes only deterministic harness tests/configuration and
  has no runtime artifact or runtime acceptance criterion; this is not represented as an executed PASS.
- Scene: not launched. No Kit log was generated.

### Evidence/logs

- Evidence location: this QA-cycle record and deterministic command output from repository root at the
  timestamp above.
- Failures: none.

### Failure classification recommendation

`NONE`

Recommended route: Orchestrator performs the authorized TASK-0006 scope verification, then resumes
TASK-0005 from its preserved checkpoint without charging TASK-0005's repair counter. Stop before F1; no
commit, push, or Omniverse execution is authorized by this PASS.

## 11. Orchestrator routing decision

**Route:** AWAITING_RESEARCHER_HARNESS_INTEGRITY_REVIEW

**QA-triggered repair/retry cycles used:** 0 / 3

**Retry circuit breaker:** OPEN

Reason/evidence: Independent QA cycle 1 issued PASS. Orchestrator scope verification confirmed exactly two
TASK-0004 `active` to `completed` substitutions, one exact logger-provenance mapping, one bounded
positive/negative regression, unchanged protected TASK-0005/TASK-0002/logger fingerprints, and clean diff.
The repair is approved for checkpoint use; TASK-0005 QA may resume without consuming its repair counter.

## 12. Researcher handoff

**Ready for researcher:** YES

Independent QA PASS and Orchestrator scope verification completed. TASK-0005 resumed from its checkpoint
and also reached QA PASS. Review this bounded harness repair together with the C0 handoff.

## 13. Researcher decision

`USER_ACCEPTED`

**Decision:** ACCEPTED  
**Accepted:** 2026-09-10

The researcher accepts the exact bounded TASK-0006 Harness Integrity Repair. Independent QA cycle 1 PASS,
the two TASK-0004 path corrections, the exact logger-provenance domain mapping, the negative fail-closed
coverage, and all preserved evidence remain authoritative. This acceptance does not broaden the repair,
activate a CLASS A pattern, authorize F1, or authorize additional simulator/runtime changes.
