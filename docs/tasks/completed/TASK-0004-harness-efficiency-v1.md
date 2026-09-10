# TASK-0004 - Harness Efficiency v1: Incremental, Task-Aware QA and Agent Usage Reduction

**Status:** USER_ACCEPTED
**Created:** 2026-09-10
**Owner:** Orchestrator
**Baseline version:** v0.8.0 plus accepted TASK-0003 commit `5f3c517`

## 1. Researcher request

Create one bounded governance/QA-harness task that immediately reduces Codex token/credit use, repeated
reasoning, repeated Omniverse execution, and development time while preserving or improving QA integrity,
scientific correctness, reproducibility, traceability, fail-closed behavior, and Implementation/QA
independence.

This is not a simulator feature. Implement objective task classification, a researcher-approved CLASS A
pattern registry and transition guard, independent eligibility verification, deterministic sampling audits,
task/Git scope checks, cryptographic baseline fingerprints, persistent QA checkpoints, repair-diff
invalidation, targeted QA resume, compact machine-generated reuse evidence, and deterministic self-tests.
Do not implement TASK-0002 or change simulator scientific/runtime behavior. Do not commit or push. Stop at
`AWAITING_RESEARCHER_HARNESS_REVIEW` after independent QA and Orchestrator review.

## 2. Purpose / user value

Move repeated, known QA decisions from model reasoning and expensive runtime execution into small,
deterministic, auditable tools. Preserve full validation where risk, drift, uncertainty, or researcher
direction requires it.

## 3. Classification and scope

**task_class:** CLASS_B
**classification_rationale:** No version-controlled ACTIVE CLASS A registry/pattern exists yet; this task
creates governance and executable tooling and therefore cannot use the fast path it is establishing. The
requirements are complete and use familiar repository-local Python/JSON/documentation mechanisms, so no
architectural or external-API uncertainty requires CLASS C or Research delegation.
**allow_list_pattern_id:** N/A
**allow_list_pattern_version:** N/A
**affected_domains:** governance, QA harness/tooling, QA metadata/checkpoint formats, deterministic tests
**protected_domains:** simulator runtime, scenes, scientific semantics, participant data, accepted QA
evidence, TASK-0002
**expected_file_scope:** `AGENTS.md`, `docs/DEVELOPMENT_WORKFLOW.md`, `docs/TEST_MATRIX.md`,
`docs/qa/**` excluding accepted evidence content, `docs/tasks/TEMPLATE.md`, `docs/agents/**`, `tools/qa/**`,
`tests/**`, and this TASK-0004 manifest only
**known_pattern_reused:** None

### In scope

- Minimum governance documentation and task/role/QA template changes needed to make classification,
  targeted QA, baseline reuse, checkpointing, repair invalidation, and concise delta-only handoffs binding.
- A small version-controlled CLASS A pattern registry; new entries default to `DRAFT` or
  `PENDING_RESEARCHER_APPROVAL`, never `ACTIVE`.
- One small deterministic Python harness utility (or equivalently bounded modules) providing registry and
  transition validation, eligibility, sampling, scope comparison, fingerprints, checkpoint load/save and
  validation, invalidation/resume planning, audit downgrade, and compact reuse evidence.
- A small explicit test/domain/dependency mapping sufficient for current tests; unknown impact returns
  `UNCERTAIN` and broadens QA.
- Offline harness self-tests covering every enumerated case in Section 6.
- Independent QA focused on offline/static behavior. Real Omniverse must not run unless QA finds a behavior
  that cannot be established offline.

### Out of scope

- Simulator features or changes to driving, traffic, ego physics, Scenario/Condition, HMI, AI,
  participant-data semantics, production extension modules, configuration semantics, or scene content.
- TASK-0002 implementation or modification; TASK-0002 remains `DESIGN_REVIEW`, decision `PENDING`.
- Reopening or invalidating accepted TASK-0001/TASK-0003 evidence without objective invalidation.
- Generalized test-impact analysis, dependency-graph engines, ML selectors, cost optimizers, distributed QA,
  concurrent Kit workers, full USD mutation monitoring, generalized baseline databases, Scenic/SUMO/ROS, or
  any large testing platform.
- Creating or activating an ACTIVE CLASS A pattern in this task.
- Committing, pushing, tagging, releasing, or beginning another task.

## 4. Protected baseline behavior

- All `AGENTS.md` and `PROJECT_RULES.md` scientific/runtime invariants remain binding.
- `scenes/**`, `extension/**`, `scenarios/**`, `conditions/**`, `development/**`, version/package outputs, and
  participant data are unchanged.
- TASK-0001 and TASK-0003 completed manifests/evidence remain authoritative.
- TASK-0002 content and state are byte-for-byte untouched.
- Implementation and QA remain independent; QA never repairs production code and Implementation never
  self-approves.
- Required checks cannot become PASS when unexecuted, stale, invalidated, or uncertain.
- The existing three-cycle repair circuit breaker remains unchanged.

## 5. Researcher-controlled decisions

- Only the researcher may approve an exact CLASS A pattern/version into `ACTIVE`.
- Only the researcher may reactivate `SUSPENDED` or `REQUIRES_REVALIDATION` patterns after investigation,
  correction, independent QA, and presentation of evidence.
- Any material broadening/revision of a pattern requires a new exact version and renewed approval.
- Approval of TASK-0004 does not approve any CLASS A pattern. No candidate pattern is authorized by this
  manifest.

## 6. Acceptance criteria

### Governance and classification

- [ ] AC-1 Every future non-trivial task records task class, rationale, affected/protected domains, expected
  file scope, and optional exact pattern ID/version; uncertain CLASS A eligibility becomes CLASS B.
- [ ] AC-2 CLASS A is allowed only through an exact, ACTIVE, independently verified registry match with
  recorded researcher approval for that exact pattern/version and all objective scope/baseline/dependency/
  QA requirements satisfied. Orchestrator confidence or cost is never sufficient.
- [ ] AC-3 CLASS B follows Research (when required) -> Orchestrator design review -> Implementation -> QA;
  CLASS C uses the full workflow with deeper review/QA as warranted. Research may be skipped only by an
  objective ACTIVE CLASS A match or explicit researcher-scoped exception such as this fully specified task.
- [ ] AC-4 Governance requires persisted history/diff/fingerprint evidence before reuse, targeted QA from
  declared plus actual impact, auditable `SKIPPED`/`PASS_REUSED`, failure-first repair retesting, a final
  confidence gate for repaired runtime candidates, and full regression on the enumerated high-risk triggers.
- [ ] AC-5 Delta-only specialist context and concise handoffs are documented; raw logs remain on disk.
- [ ] AC-6 The existing repair circuit breaker remains three QA-triggered repair cycles and is not reset by
  checkpoint reuse.

### Executable registry, approval, and auditing

- [ ] AC-7 A small version-controlled registry records at least: pattern ID/version, description,
  source task/design/commit, allowed domains/paths, protected domains, forbidden paths, required acceptance
  criteria/QA checks, baseline requirements, dependencies, status, approval state, and approval reference.
- [ ] AC-8 Supported statuses include `DRAFT`, `PENDING_RESEARCHER_APPROVAL`, `ACTIVE`, `SUSPENDED`,
  `REQUIRES_REVALIDATION`, and `RETIRED`; the persisted registry contains no newly ACTIVE pattern.
- [ ] AC-9 A deterministic transition guard allows proposals/downgrades but rejects every transition into
  ACTIVE without explicit exact-version researcher approval, including DRAFT/PENDING/SUSPENDED/
  REQUIRES_REVALIDATION -> ACTIVE; material revisions lose ACTIVE eligibility.
- [ ] AC-10 Eligibility returns `CLASS_A_ELIGIBLE` or `CLASS_A_INELIGIBLE` with reasons and validates the
  exact ACTIVE pattern, exact approval, task scope, actual Git scope, protected paths/domains, baseline,
  dependencies, required QA, and stale/suspended states. QA independently reruns this check.
- [ ] AC-11 Deterministic SHA-256 sampling over persisted task/baseline/pattern inputs yields stable
  `CLASS_A_AUDIT_REQUIRED` or `CLASS_A_NORMAL_QA` at approximately 20%, outside Orchestrator discretion.
- [ ] AC-12 Expanded audit is mandatory for first post-activation use, pattern/dependency/QA/baseline/Kit
  assumption changes, prior unexpected failure, scope drift, or researcher request.
- [ ] AC-13 Failed audit risk automatically downgrades an unsafe pattern to `SUSPENDED` or
  `REQUIRES_REVALIDATION`; no agent may restore ACTIVE without exact-version researcher approval.

### Scope, fingerprints, checkpoints, and resume

- [ ] AC-14 A deterministic task/Git scope checker returns `SCOPE_OK` or `SCOPE_VIOLATION` with offending
  paths/domains; CLASS A scope violations also fail eligibility.
- [ ] AC-15 A bounded SHA-256 fingerprint tool covers immediately useful baseline scene, referenced/static
  QA/config inputs where practical, and compatibility metadata, and objectively reports reuse/invalidation.
- [ ] AC-16 A machine-readable checkpoint persists `PASS_CURRENT`, `PASS_REUSED`, `FAIL`, `INVALIDATED`,
  `SKIPPED`, and `NOT_EXECUTED` with origin, candidate/reference state, domains/dependencies, validity, and
  invalidation reason; invalid PASS_REUSED without provenance is rejected.
- [ ] AC-17 Repair impact returns `REUSE`, `INVALIDATE`, `CONTINUE`, or `UNCERTAIN` from repair diff,
  checkpoint, simple mappings, protected domains, and fingerprints. `UNCERTAIN` broadens QA.
- [ ] AC-18 Targeted resume orders exact failures first, then invalidated related checks, then required
  NOT_EXECUTED checks, then a final confidence gate; valid unrelated PASS checks are not rerun.
- [ ] AC-19 Compact PASS_REUSED evidence is machine-generated with source task/cycle/commit, current
  candidate, fingerprint/dependency facts, and reason.

### Required deterministic self-tests

- [ ] AC-20 Tests prove: valid exact ACTIVE+approved match is eligible; missing, DRAFT, PENDING, ACTIVE
  without approval, SUSPENDED, and REQUIRES_REVALIDATION patterns are ineligible.
- [ ] AC-21 Tests reject autonomous DRAFT/SUSPENDED/REQUIRES_REVALIDATION -> ACTIVE, and reject a materially
  revised formerly ACTIVE pattern without renewed approval.
- [ ] AC-22 Tests prove out-of-scope CLASS A rejection, stable sampling, approximately 20% synthetic sampling,
  allowed scope PASS, and protected scope violation.
- [ ] AC-23 Tests prove matching/changed fingerprints yield reuse/invalidation; unrelated repair reuses PASS;
  related repair invalidates PASS; uncertainty broadens QA.
- [ ] AC-24 Tests prove failed tests run first, required NOT_EXECUTED tests continue afterward,
  PASS_REUSED requires provenance, and the repair counter behavior is unchanged.
- [ ] AC-25 Tests prove sampled tasks get expanded QA, failed audits downgrade patterns, and downgraded
  patterns cannot autonomously reactivate.

### Scope and validation gates

- [ ] AC-26 `git diff` shows no changes to simulator/scientific/scene/participant-data behavior and no change
  to TASK-0002, completed TASK-0001/TASK-0003 records, or their evidence.
- [ ] AC-27 Implementation is not documentation-only; all harness self-tests and applicable offline project
  validation pass; `git diff --check` passes.
- [ ] AC-28 Independent QA issues PASS or FAIL. Omniverse is not launched for purely deterministic harness
  logic; any skipped/reused/not-executed item is explicitly justified and never represented as PASS.
- [ ] AC-29 No commit or push occurs. Final task route is `AWAITING_RESEARCHER_HARNESS_REVIEW`; any candidate
  CLASS A patterns are listed separately and remain non-ACTIVE.
- [ ] AC-30 Before QA delegation, the Orchestrator runs a deterministic Pre-QA Readiness Gate over a compact,
  frozen, machine-readable obligation set created from the approved acceptance criteria before Implementation.
- [ ] AC-31 Supported v1 obligation checks remain bounded to explicit deterministic types such as
  `file_exists`, `config_key_exists`, `schema_valid`, `test_exists`, `test_passes`,
  `path_unchanged`, `value_equals`, and `artifact_exists`; no LLM or general requirements language
  determines PASS/FAIL.
- [ ] AC-32 The gate emits machine-readable `PRE_QA_READY` or `PRE_QA_NOT_READY` with failed required
  requirement IDs and concise evidence. Any required failure returns to Implementation before QA and does
  not consume a QA repair cycle.
- [ ] AC-33 Implementation cannot delete or weaken frozen required obligations. Legitimate revision routes
  through normal task/design authority and produces a newly frozen obligation set.
- [ ] AC-34 After a repair affecting requirements-relevant artifacts, Pre-QA runs before QA; only
  `PRE_QA_READY` permits checkpoint invalidation/reuse and QA delegation. Independent QA remains a
  separate correctness gate and is never replaced.
- [ ] AC-35 A deterministic regression proves omission/substitution of the general full-regression trigger
  set by the CLASS A mandatory-audit set yields `PRE_QA_NOT_READY` before QA delegation.

### Frozen Pre-QA obligations

**pre_qa_schema:** `llm_pda_pre_qa_v1`
**pre_qa_obligations_frozen:** YES
**pre_qa_freeze_authority:** Orchestrator, researcher-approved TASK-0004 revision V1.1
**pre_qa_task_revision:** `V1.1`
**pre_qa_source_commit:** `5f3c51710be00b42dc6c35e4bdecfadc1bbaca5c`
**pre_qa_researcher_approval_reference:** `TASK-0004-PRE-QA-V1.1-HUMAN-EXCEPTION-2026-09-10`
**pre_qa_obligation_digest:** `e7a075f294e5a65dcd8a41221a9a693ef3c93864e7526b3f058efd3f77dec077`

```json
{
  "schema": "llm_pda_pre_qa_v1",
  "task_id": "TASK-0004",
  "obligations": [
    {"requirement_id": "PREQA-001", "description": "Deterministic harness exists", "verification_type": "file_exists", "target": "tools/qa/qa_harness.py", "required": true},
    {"requirement_id": "PREQA-002", "description": "CLASS A registry exists and is schema-valid", "verification_type": "schema_valid", "target": "docs/qa/class_a_patterns.json", "required": true},
    {"requirement_id": "PREQA-003", "description": "Bounded harness configuration exists", "verification_type": "file_exists", "target": "docs/qa/qa_harness_config.json", "required": true},
    {"requirement_id": "PREQA-004", "description": "CLASS A mandatory expanded-audit triggers are explicit", "verification_type": "config_key_exists", "target": "docs/qa/qa_harness_config.json#class_a_mandatory_audit_triggers", "required": true},
    {"requirement_id": "PREQA-005", "description": "General full-regression triggers are explicit", "verification_type": "config_key_exists", "target": "docs/qa/qa_harness_config.json#full_regression_triggers", "required": true},
    {"requirement_id": "PREQA-006", "description": "General full-regression triggers equal the approved set and do not substitute the CLASS A audit set", "verification_type": "value_equals", "target": "docs/qa/qa_harness_config.json#full_regression_triggers", "expected": ["release_candidate", "scene_structural_change", "physics_change", "architecture_boundary_change", "kit_omniverse_version_change", "dependency_map_change", "accepted_baseline_change", "major_schema_change", "multiple_interacting_subsystems", "repair_scope_unexpectedly_broad", "impact_uncertain", "class_a_audit_uncertainty", "researcher_request"], "required": true},
    {"requirement_id": "PREQA-007", "description": "Pre-QA omission regression exists", "verification_type": "test_exists", "target": "tests/test_qa_harness.py#test_pre_qa_gate_catches_missing_general_full_regression_triggers", "required": true},
    {"requirement_id": "PREQA-008", "description": "Pre-QA omission regression passes", "verification_type": "test_passes", "target": "tests.test_qa_harness.PreQaReadinessTests.test_pre_qa_gate_catches_missing_general_full_regression_triggers", "required": true},
    {"requirement_id": "PREQA-009", "description": "TASK-0002 remains untouched", "verification_type": "path_unchanged", "target": "docs/tasks/active/TASK-0002-target-modular-platform-architecture.md", "reference": "5f3c517", "required": true},
    {"requirement_id": "PREQA-010", "description": "Registry contains no ACTIVE pattern", "verification_type": "value_equals", "target": "docs/qa/class_a_patterns.json#patterns", "expected": [], "required": true}
  ]
}
```

## 7. Research / Solution Design

**Research Agent status:** COMPLETE - HUMAN-EXCEPTION TRUST-ANCHOR REVISION

### Current implementation relevant to task

The repository has tiered QA governance and a robust real-Kit probe/wrapper, but no task classification
record, CLASS A registry, objective eligibility/approval guard, audit sampler, scope checker, baseline reuse
format, persistent checkpoint, repair invalidator, or targeted resume planner. Existing QA tests are offline
`unittest` tests plus real-Kit tooling under `tools/qa/`.

### Approved solution

Implement one small standard-library-only deterministic QA harness, preferably under `tools/qa/`, with a
version-controlled JSON registry/config under `docs/qa/` and focused `unittest` coverage. Keep functions
pure where practical and provide a small CLI for machine-readable results. Use normalized forward-slash repo
paths, explicit schemas/versions, atomic checkpoint writes, SHA-256, strict status/approval validation, and
fail-closed `UNCERTAIN` results when mappings or provenance are incomplete.

Update only the minimum governance/template/role/QA documents necessary to bind use of these mechanisms.
Do not modify or invoke the existing Kit probe for this offline-only task. Keep the simple domain/test mapping
declarative and bounded; do not infer a generalized dependency graph.

### Alternatives considered

- Documentation only: rejected because the request requires immediate executable savings.
- Large dependency/test-impact platform: rejected as an explicit non-goal.
- Reusing TASK-0003 as an ACTIVE pattern: rejected because no separate exact-version researcher approval
  exists and this task must not autonomously create an ACTIVE pattern.

### Affected modules/files

- Governance/template/role/QA docs in the allowed scope.
- New small registry/config and deterministic harness tooling under `docs/qa/` and `tools/qa/`.
- New focused offline tests under `tests/`.
- This manifest.

### Technical sources / API assumptions

- Python 3.12 standard library (`hashlib`, `json`, `pathlib`, atomic `os.replace`, `unittest`).
- Git supplies candidate/diff inputs; task declarations never override actual diff evidence.
- No Omniverse, NVIDIA, external service, network, or new dependency API is involved.

### Risks and controls

- False reuse from incomplete mapping: return `UNCERTAIN` and broaden QA.
- Approval spoofing: require exact pattern/version, approval state/reference, approved content digest, and
  fail closed on material digest change.
- Path bypasses: normalize repository-relative paths and reject absolute/outside-root traversal.
- Stale checkpoint: bind records to candidate/reference state and fingerprints.
- Governance drift: QA independently executes eligibility and deterministic sampling.

### Required automated tests

- All AC-20 through AC-25 cases plus CLI/schema/checkpoint/path-normalization edge cases as practical.
- `python tools/validate_project.py`
- `python tools/validate_usd_paths.py scenes/highway_v4_physics.usda` only as a cheap protected-scene
  sentinel/fingerprint consistency check if Implementation or QA determines it is applicable.
- `python -m unittest discover -s tests -v`
- `git diff --check`

### Required Omniverse/runtime tests

None. This task changes no runtime/scene/extension behavior and the requested deterministic harness logic is
fully testable offline. Launching Omniverse would provide no additional evidence for the changed behavior.

### Research handoff

`NOT_REQUIRED_REQUIREMENTS_FULLY_SPECIFIED` (V1.1 conclusion; superseded only for the trust-anchor
design by the human-authorized V1.2 re-invocation below.)

### Human-exception design revision V1.2 - independent Pre-QA approval anchor

**Recommendation.** Keep the existing manifest obligation block as the candidate record, but stop treating
its co-located digest as authority. Add one canonical JSON approval-anchor file, for example
`docs/qa/pre_qa_anchors/TASK-0004-v1.1.json`, containing the already approved task ID/revision, exact
pre-Implementation source commit `5f3c51710be00b42dc6c35e4bdecfadc1bbaca5c`, approval reference, and the
full frozen obligation set. Before Implementation, the Orchestrator records the SHA-256 of that canonical
anchor in its researcher-approved handoff. That expected hash is a mandatory, caller-supplied gate input;
it must not be read from the candidate manifest or from a self-declared field in the anchor. The anchor file,
its expected hash, and its approval reference are Orchestrator/researcher-owned protected inputs outside
Implementation's modification authority.

**Trust model and interface.** Extend `run_pre_qa_gate` to require an `approved_anchor` plus
`expected_anchor_digest`, and extend `pre-qa` with mandatory equivalents. Fail closed if either is absent,
the anchor bytes/canonical content do not match the expected digest, task/revision/source commit/approval
reference is incomplete, the approved source commit is not the exact recorded commit, or the manifest's
canonical obligations differ from the anchor. Evaluate obligations from the verified anchor, never from the
candidate alone. The expected digest used by Orchestrator and QA comes from the pre-Implementation approved
handoff, not an Implementation-authored command or current manifest field. SHA-256 is content identity, not
signing; no PKI is warranted for the stated role-boundary threat model.

Because TASK-0004 is untracked at `5f3c517`, that commit cannot contain this task's obligations. A
commit-only `git show <commit>:<anchor>` design is therefore impossible without violating the no-commit
constraint. The `(source commit, task revision, approval reference, external anchor digest)` tuple is the
smallest exact Git/task-state anchor for this exception. Once anchors are committed in later work, the same
interface may read them directly from an approved commit.

**Transition flow.** Orchestrator freezes V1.1 into the anchor and records its digest before handing off.
Implementation may change only the gate/tool, tests, templates/governance, and candidate manifest wiring;
it may not change the anchor tuple. Pre-QA compares current candidate obligations to the independently
supplied approved anchor. Any legitimate requirement change yields `PRE_QA_NOT_READY` until Research/design
review and researcher approval create a new revision, approval reference, anchor content, and recorded
digest. There is no automatic anchor generation/update path in Implementation or the CLI.

**Exact affected files.** Add the one anchor JSON; modify only `tools/qa/qa_harness.py`,
`tests/test_qa_harness.py`, the minimum Pre-QA authority text in `AGENTS.md`,
`docs/DEVELOPMENT_WORKFLOW.md`, `docs/tasks/TEMPLATE.md`, affected role/QA protocol documents, and this
manifest. Do not touch runtime, scenes, TASK-0002, registry status, or full-regression configuration.

**Required regressions.** Add deterministic tests proving: (1) deleting `PREQA-006` and recomputing the
candidate digest still fails anchor comparison; (2) any approved-obligation mutation fails closed; (3)
changed anchor content fails against the pre-approved external digest; (4) changed requirements/revision
with the old approval tuple fail and only a newly supplied researcher-approved tuple succeeds; and (5) the
unchanged V1.1 anchor returns `PRE_QA_READY`. Also cover missing anchor arguments and CLI fail-closed output.

**Targeted QA.** Reuse all prior PASS evidence outside the trust-anchor/Pre-QA dependency cone. Rerun only
the new five regressions, affected `PreQaReadinessTests`/CLI checks, the actual anchored TASK-0004 gate, and
the minimum integrity checks: `git diff --check`, protected-scope/TASK-0002 unchanged, exact source commit,
and registry still containing no ACTIVE pattern. Do not rerun project/USD/build/full discovery or launch
Omniverse. Preserve the automatic breaker at TRIPPED 3/3 and consume only this one human exception; failure
returns to `HUMAN_REVIEW_REQUIRED`, while PASS routes to `AWAITING_RESEARCHER_HARNESS_REVIEW`.

**Risks.** The Orchestrator/QA must preserve and supply the approved digest rather than copying it from the
post-Implementation tree. Treat mismatch or provenance uncertainty as not ready. No simulator lifecycle,
determinism, logging, data, performance, or runtime behavior is affected.

`RECOMMEND_DESIGN_REVIEW`

## 8. Orchestrator design decision

**Decision:** APPROVED - HUMAN EXCEPTION V1.2
**Approved design revision:** V1.2
**Acceptance criteria frozen:** YES

The researcher supplied a complete bounded design and explicitly directed Research use only for genuine
uncertainty. Repository inspection found no unfamiliar API, architecture, scientific-method, or external
hardware uncertainty. CLASS B Implementation and independent QA are authorized. No CLASS A pattern is
approved or activated by this decision. Revision V1.1 adds the bounded deterministic Pre-QA Readiness Gate
and freezes the obligation set above before its implementation.

### V1.2 Orchestrator design review

Research's smallest external-digest anchor design is approved with these mandatory controls:

- Approved anchor: `docs/qa/pre_qa_anchors/TASK-0004-v1.1.json`.
- Exact baseline commit: `5f3c51710be00b42dc6c35e4bdecfadc1bbaca5c`.
- Researcher approval reference:
  `TASK-0004-PRE-QA-V1.1-HUMAN-EXCEPTION-2026-09-10`.
- Canonical approved anchor SHA-256:
  `51933e901b1b6ddf42f0b19928ca9be7d75f4e713520019c43495b09fac62f86`.
- The anchor file, approval tuple, and expected digest are Orchestrator/researcher-owned protected inputs.
  Implementation may read but must not edit, recreate, replace, or derive a substitute for them.
- Pre-QA and QA must receive the exact expected digest as a trusted caller input. They may not read or
  default it from the current manifest, candidate tree, or an anchor self-declaration.
- The current manifest obligation block must exactly match the verified anchor. Gate evaluation uses the
  verified anchor obligations. Missing/mismatched input fails closed.
- No anchor-generation/update CLI is permitted. Legitimate requirement revision requires a newly
  researcher-approved revision, reference, anchor, and externally preserved digest before Implementation.

The approved design satisfies the researcher's role-separation threat model without signing/PKI. It changes
no simulator behavior and authorizes only the single remaining human-exception implementation/Pre-QA/QA
sequence.

## 9. Implementation record

**Implementation Agent status:** COMPLETE

### Files changed

- `AGENTS.md`
- `docs/DEVELOPMENT_WORKFLOW.md`
- `docs/TEST_MATRIX.md`
- `docs/agents/implementation_agent.md`
- `docs/agents/orchestrator.md`
- `docs/agents/qa_agent.md`
- `docs/qa/QA_PROTOCOL.md`
- `docs/qa/class_a_patterns.json` (new)
- `docs/qa/qa_harness_config.json` (new)
- `docs/tasks/TEMPLATE.md`
- `tools/qa/qa_harness.py` (new)
- `tests/test_qa_harness.py` (new)
- `docs/tasks/active/TASK-0004-harness-efficiency-v1.md`

### Implementation summary

Implemented a standard-library-only, deterministic QA harness with normalized repository paths, exact
pattern/version approval digests, transition guards, independent eligibility inputs, SHA-256 audit
sampling, declared/actual scope checks, bounded baseline fingerprints, atomic checkpoint persistence,
repair invalidation, targeted resume ordering, automatic audit downgrade, and compact reuse evidence.
Added a versioned empty registry with no ACTIVE pattern and a bounded domain/check/fingerprint config.
Updated the minimum governance, task-template, and role contracts to make classification and fail-closed
reuse binding. Approval remains task-bounded: TASK-0004 approval does not approve a future task or any
CLASS A pattern.

### Tests added/updated

- Added `tests/test_qa_harness.py` with 21 deterministic tests covering AC-20 through AC-25 plus path
  traversal rejection, atomic checkpoint round-trip, machine-readable CLI output, and empty-registry state.

### Commands executed

- `python tools/validate_project.py` - PASS.
- `python tools/validate_usd_paths.py scenes/highway_v4_physics.usda` - PASS (USDA text fallback).
- `python -m unittest discover -s tests -v` - PASS, 54 tests.
- `python tools/build_extension.py` - PASS; deterministic ZIP created under ignored `dist/`.
- `git diff --check` - PASS.
- `python tools/qa/qa_harness.py validate-registry docs/qa/class_a_patterns.json` - PASS; registry valid
  and contains no ACTIVE pattern.
- Scope review with `git status`, protected-path diffs, and TASK-0002 diff - PASS; no protected simulator,
  scene, scientific, completed-task/evidence, or TASK-0002 change.

### Deviations / blockers

None. No Omniverse/runtime process was launched, as required by the approved offline-only design.

### Implementation handoff

`READY_FOR_QA: YES`

### Repair cycle 1 - QA cycle 1 transition-guard findings

- Fixed retained pre-downgrade approval reuse: `SUSPENDED` and `REQUIRES_REVALIDATION` -> `ACTIVE` now
  requires a new explicit `REACTIVATION` researcher approval bound to the exact downgraded status, exact
  pattern/version, and SHA-256 digest of the current downgraded state.
- Fixed same-version material revision: any material pattern-content change now requires a new exact
  version even if approval reference and approved digest are refreshed; ACTIVE additionally retains exact
  renewed-approval validation.
- Added the two exact failure regressions plus positive tests for a fresh state-bound reactivation and a
  new-version exact approval. Harness coverage is now 25 tests; repository discovery is 58 tests.
- Exact failed tests first: PASS, 2 tests.
- Related harness suite: PASS, 25 tests.
- `validate_project`, USD path sentinel, 58-test discovery, deterministic build, `git diff --check`, and
  registry validation: PASS.
- Deviations/blockers: None. No Omniverse/runtime process was launched and no pattern was activated.

`REPAIR_CYCLE_1_READY_FOR_QA: YES`

### Repair cycle 2 - QA cycle 2 reactivation provenance finding

- Closed the copied-reference bypass: a reactivation approval reference must now be nonempty through the
  existing exact approval checks and objectively distinct from the approval reference retained in the
  current downgraded record. The existing `REACTIVATION` kind, exact downgraded status, exact current-state
  digest, exact pattern/version, and approved content digest bindings remain required.
- Added the exact adversarial regression that copies the pre-downgrade reference and adds agent-computable
  reactivation fields; it is rejected. The positive regression uses a genuinely distinct recorded decision
  reference and remains allowed.
- Exact failed test first: PASS, 1 test. Related transition tests: PASS, 10 tests. Harness suite: PASS,
  26 tests. Full repository discovery: PASS, 59 tests.
- `validate_project`, USD path sentinel, deterministic build, `git diff --check`, and registry validation:
  PASS.
- Deviations/blockers: None. No Omniverse/runtime process was launched and no pattern was activated.

`REPAIR_CYCLE_2_READY_FOR_QA: YES`

### Repair cycle 3 - V1.1 trigger completeness and deterministic Pre-QA readiness

- Renamed the CLASS A-only list to `class_a_mandatory_audit_triggers` and added the distinct frozen
  `full_regression_triggers` key with the exact 13-value PREQA-006 set. General full regression now fails
  closed for any recognized trigger or unknown/indeterminate trigger input.
- Added bounded `llm_pda_pre_qa_v1` manifest parsing and verification for only `file_exists`,
  `config_key_exists`, `schema_valid`, `test_exists`, `test_passes`, `path_unchanged`, and `value_equals`.
  The gate emits `PRE_QA_READY`/`PRE_QA_NOT_READY`, failed required IDs, concise evidence, frozen authority,
  and obligation digest. Missing/mismatched digest, authority, schema, unsupported checks, duplicate IDs, or
  weakened required obligations fail closed before evaluation.
- Persisted the Orchestrator/researcher-approved V1.1 obligation authority and digest
  `e7a075f294e5a65dcd8a41221a9a693ef3c93864e7526b3f058efd3f77dec077`; added pre-QA flow to the minimum
  governance, task-template, and specialist-role contracts.
- Exact AC-35 omission/substitution regression: PASS. Focused Pre-QA ready/frozen-required plus distinct
  trigger/general-uncertainty tests: PASS, 5 tests.
- Actual frozen TASK-0004 gate: `PRE_QA_READY`; PREQA-001 through PREQA-010 PASS with no failed IDs.
  Registry/config parse and `git diff --check`: PASS.
- Targeted checkpoint handling: prior QA-cycle-3 PASS evidence unaffected by this governance/config-only
  repair was not rerun (simulator validation, USD sentinel, packaging, prior transition/eligibility,
  checkpoint, scope, and fingerprint mechanics). The changed trigger/config/governance and Pre-QA paths
  were retested. Independent QA must verify reuse/invalidation; Implementation does not self-issue
  `PASS_REUSED`.
- Deviations/blockers: None. No full-suite restart, Omniverse/runtime process, pattern activation, commit,
  or push occurred.

`REPAIR_CYCLE_3_PRE_QA_READY: YES`

### Human-exception V1.2 implementation - independent approval anchor

- Updated `run_pre_qa_gate` and `pre-qa` to require an approved anchor plus a caller-supplied expected
  canonical SHA-256. There is no default from the manifest/anchor and no anchor generation/update path.
- The gate verifies the canonical anchor digest, complete exact task/revision/trust-design/source-commit/
  researcher-approval tuple, exact candidate tuple, exact candidate-to-anchor obligation equality, and the
  bounded obligation schema before evaluating obligations from the verified anchor only. Missing or
  mismatched trust inputs return machine-readable `PRE_QA_NOT_READY` under `PRE_QA_TRUST_ANCHOR`; the CLI
  exits nonzero.
- Added candidate manifest wiring for the exact approved V1.1 task revision, baseline commit, and approval
  reference. Updated only minimum Pre-QA governance/template/role text and added `READY_FOR_PRE_QA` as the
  Implementation-to-Orchestrator gate state.
- Exact five regressions: PASS. They prove recomputing the candidate digest after deleting PREQA-006 still
  fails, any candidate approved-obligation mutation fails, changed anchor content fails the external
  digest, revised requirements fail with the old tuple and pass only with a newly supplied tuple/digest,
  and the unchanged V1.1 anchor is ready.
- Directly affected `PreQaReadinessTests`: PASS, 10 tests, including missing anchor/digest and CLI
  fail-closed output.
- Actual anchored gate using caller-supplied digest
  `51933e901b1b6ddf42f0b19928ca9be7d75f4e713520019c43495b09fac62f86`: `PRE_QA_READY`; PREQA-001 through
  PREQA-010 PASS with the exact approved tuple.
- Minimum integrity checks: `git diff --check` PASS; HEAD equals exact baseline
  `5f3c51710be00b42dc6c35e4bdecfadc1bbaca5c`; TASK-0002/protected diffs empty; registry validation PASS with
  no ACTIVE pattern.
- Protected anchor remained byte-for-byte unchanged (raw SHA-256
  `fae9ecef5ed151abf25659201a57314926b9533a6f94a888f58cfb3d329781a0`) and its canonical SHA-256 remained
  the supplied value above. Implementation did not edit, recreate, or replace it.
- Targeted validation reused all prior PASS evidence outside the trust-anchor/Pre-QA dependency cone; no
  full discovery, project/USD/build/prior suite, Omniverse/runtime process, commit, or push occurred.
- Deviations/blockers: None.

`READY_FOR_PRE_QA: YES`

## 10. QA record

**QA Agent status:** COMPLETE
**QA cycle:** 5
**Overall verdict:** PASS

### QA cycle 1 - 2026-09-10T16:05:29.747Z

- Offline gates: `validate_project`, `validate_usd_paths`, 54-test unittest discovery,
  `build_extension`, and `git diff --check` all PASS.
- Scope: HEAD and `origin/main` remain `5f3c517`; TASK-0002, simulator/runtime/scenes/scientific files,
  completed TASK-0001/TASK-0003 records, and accepted evidence are untouched. Registry validation passes
  and contains no ACTIVE pattern. No commit or push occurred.
- Omniverse/runtime: `NOT_EXECUTED` because the frozen task is offline-only and has no applicable runtime
  behavior; this is not represented as PASS.
- FAIL (`AC-13`, `AC-25`): after `downgrade_after_failed_audit()` changes an ACTIVE pattern to SUSPENDED,
  its prior approval remains, and `guard_transition()` accepts autonomous SUSPENDED -> ACTIVE by changing
  only `status` (`{"allowed": true, "reasons": []}`). Expected: new exact-version researcher reactivation
  approval is mandatory.
- FAIL (`AC-9`, Section 5): a materially broadened formerly ACTIVE pattern can keep the same version and,
  after refreshing its approval digest/reference, `guard_transition()` again returns
  `{"allowed": true, "reasons": []}`. Expected: a material revision requires a new exact version and renewed
  researcher approval.
- Existing self-tests miss these cases by clearing approval before downgrade reactivation and exercising
  only a stale digest for material revision.
- Evidence: deterministic reproductions executed from repository root at the timestamp above; no Kit log
  exists because Omniverse was not launched.

**Failure classification recommendation:** `IMPLEMENTATION_ERROR`

### QA cycle 3 - repair cycle 2 - 2026-09-10T16:22:39.706Z

- Exact QA-cycle-2 copied-reference bypass executed first: PASS; a retained pre-downgrade approval
  reference cannot be reused for reactivation.
- Related transition/eligibility/audit groups: 15 tests PASS. Full harness suite: 26 tests PASS.
- Adversarial binding matrix PASS for both `SUSPENDED` and `REQUIRES_REVALIDATION`: a distinct fresh
  reference with exact downgraded status/state, exact pattern/version, and exact content digest is allowed;
  old reference, wrong status, wrong state digest, wrong approval version, wrong content digest, and
  same-version material revision are each rejected with the expected reason.
- Full repository discovery: 59 tests PASS.
- `python tools/validate_project.py` - PASS (`v0.8.0`; 16 modules, 8 scenarios, 5 conditions).
- `python tools/validate_usd_paths.py scenes/highway_v4_physics.usda` - PASS (USDA text fallback).
- `python tools/build_extension.py` - PASS; ignored deterministic artifact
  `dist/llm_pda.simulator-0.8.0.zip` produced.
- Registry validation and `git diff --check` - PASS; the registry contains no ACTIVE pattern.
- Protected-scope and TASK-0002 diffs against `5f3c517` are empty. HEAD and `origin/main` remain
  `5f3c51710be00b42dc6c35e4bdecfadc1bbaca5c`; no commit or push occurred. Completed TASK-0001/TASK-0003
  records and accepted evidence remain untouched.
- Bounded baseline fingerprint digest:
  `c13cec213df2a410c7ce3075085465355c365e3a6a3f83f83ad797f805187b4a` for the configured VERSION,
  extension metadata, scene, registry, harness config, and explicit offline compatibility metadata.
- Checkpoint/reuse decision: repair changes invalidate transition/harness checks. Cycle-1 candidate
  fingerprints were insufficient for auditable `PASS_REUSED`, so the inexpensive applicable gates were
  rerun instead; no unsupported reuse claim was made.
- Omniverse/runtime: `NOT_EXECUTED` because TASK-0004 remains purely deterministic offline governance and
  harness logic with no concrete runtime applicability. This is explicitly justified and not represented
  as an executed runtime PASS.
- Evidence location: this QA-cycle record and command output from repository root at the timestamp above.
  No Kit log was generated.

**Failure details:** None.

**Failure classification recommendation:** `NONE`

### QA cycle 2 - repair cycle 1 - 2026-09-10T16:17:20.116Z

- Exact cycle-1 failures executed first: PASS. Retained unchanged downgrade approval is rejected, and a
  same-version material revision with refreshed digest/reference is rejected.
- Invalidated related transition/eligibility/audit groups: 14 tests PASS, including the new positive
  state-bound reactivation and new-version approval cases.
- FAIL (`AC-13`, `AC-25`, Section 5): the positive reactivation path does not require a genuinely new
  approval reference. Starting from an ACTIVE pattern approved by `old-activation-decision`, downgrading it
  to SUSPENDED, then retaining that same approval/reference and adding only agent-supplied `kind`,
  `from_status`, and computed `from_state_digest` fields makes `guard_transition()` return
  `{"allowed": true, "reasons": []}`. Expected: reinstatement requires a new explicit researcher approval,
  objectively distinct from the pre-downgrade activation approval.
- Reproduction: construct a valid ACTIVE pattern; call `downgrade_after_failed_audit(pattern, "scope")`;
  copy the retained approval unchanged; add `kind="REACTIVATION"`, `from_status="SUSPENDED"`, and
  `from_state_digest=pattern_state_digest(downgraded)`; propose ACTIVE; call `guard_transition()`.
- The new positive test uses a different reference but does not assert that the guard rejects reuse of the
  old reference, so it does not establish the required safeguard.
- `git diff --check` PASS; HEAD and `origin/main` remain `5f3c51710be00b42dc6c35e4bdecfadc1bbaca5c`.
- Unaffected cycle-1 project/USD/build/scope results were not rerun after this first related-tier failure and
  are not represented as new PASS. Cycle-1 evidence remains persisted; no PASS_REUSED claim is made because
  cycle 1 did not persist sufficient candidate fingerprints for machine-verifiable reuse provenance.
- Omniverse/runtime: `NOT_EXECUTED` because the task remains offline-only and no runtime applicability arose.
- Evidence location: this QA-cycle record; deterministic reproduction ran from repository root at the
  timestamp above. No Kit log was generated.

**Failure classification recommendation:** `IMPLEMENTATION_ERROR`

### QA cycle 4 - targeted V1.1 / repair cycle 3 - 2026-09-10T16:50:35.562Z

- Actual-manifest deterministic command: `PRE_QA_READY`; PREQA-001 through PREQA-010 passed with frozen
  authority and declared digest `e7a075f294e5a65dcd8a41221a9a693ef3c93864e7526b3f058efd3f77dec077`.
- Exact AC-35 missing/general-trigger-substitution regression: PASS.
- Directly affected focused tests: 5 PASS (`PreQaReadinessTests` plus the distinct-trigger and general
  trigger/uncertainty tests).
- Config/registry parse and exact-set check: PASS. CLASS A audit set has exactly 9 unique values, general
  full-regression set has exactly 13 unique approved values, the sets are distinct, and the registry has no
  ACTIVE pattern.
- FAIL (`AC-30`, `AC-33`, `AC-34`): the frozen obligation set has no trust anchor outside its editable
  manifest block. QA removed required `PREQA-006`, recomputed `declared_digest` with
  `pre_qa_obligation_digest()`, and ran `run_pre_qa_gate()`; observed `PRE_QA_READY` with
  `failed_required_ids=[]` and recomputed digest
  `bd9e5f231e17518b992468fd040efea8e6daa623ded1ca2f37ffa6662fabf98c`. Expected: deletion or weakening of
  a pre-Implementation frozen required obligation is rejected unless normal design authority supplies a
  separately trusted newly frozen obligation set.
- Reproduction: parse the actual manifest; remove the obligation whose `requirement_id` is `PREQA-006`;
  set `declared_digest = pre_qa_obligation_digest(record)`; execute `run_pre_qa_gate()` against the repo.
  Because the gate trusts the co-located recomputed digest and does not require the approved external
  digest/required-ID set, the deletion passes silently.
- Governance text still states that Pre-QA does not replace independent QA, but this fail-open freeze check
  can silently remove a required obligation before delegation and therefore does not enforce that boundary.
- `PASS_REUSED` from TASK-0004 QA cycle 3, source/reference commit `5f3c517`, current candidate repair cycle
  3: simulator/project validation, USD sentinel, packaging, prior transition/eligibility/checkpoint/
  fingerprint mechanics, and Omniverse non-applicability. Repair-impact rationale: V1.1 changes are bounded
  to Pre-QA/general-trigger governance, config, harness additions, and focused tests; no simulator, scene,
  packaging, prior transition approval, checkpoint, or fingerprint behavior was changed. Source cycle-3
  fingerprint digest: `c13cec213df2a410c7ce3075085465355c365e3a6a3f83f83ad797f805187b4a`.
- The minimum final integrity gate was not executed after this first targeted-tier failure and is not
  represented as PASS. No full discovery, project/USD/build command, prior suite, or Omniverse process was
  run in this cycle, as required by the targeted plan.
- Evidence location: this QA-cycle record and deterministic command output from repository root at the
  timestamp above. No Kit log was generated.

**Failure classification recommendation:** `DESIGN_ERROR`

### QA cycle 5 - V1.2 human exception 1/1 - 2026-09-10T20:07:21.270Z

- Actual anchored Pre-QA command: `PRE_QA_READY`. QA independently supplied protected anchor
  `docs/qa/pre_qa_anchors/TASK-0004-v1.1.json` and external canonical digest
  `51933e901b1b6ddf42f0b19928ca9be7d75f4e713520019c43495b09fac62f86`; PREQA-001 through PREQA-010
  passed with no failed IDs.
- Exact approval tuple PASS: task `TASK-0004`, task revision `V1.1`, trust-design revision `V1.2`, source
  commit `5f3c51710be00b42dc6c35e4bdecfadc1bbaca5c`, and researcher reference
  `TASK-0004-PRE-QA-V1.1-HUMAN-EXCEPTION-2026-09-10`.
- Five mandatory trust regressions PASS: deleting PREQA-006 plus recomputing the candidate digest fails;
  mutating an approved obligation fails; changed anchor content fails against the retained external digest;
  the old tuple rejects a revision while a newly approved tuple/digest accepts it; and the unchanged V1.1
  anchor is ready.
- Directly dependent `PreQaReadinessTests`: 10 PASS, including missing anchor, missing expected digest, and
  CLI missing-input fail-closed JSON/nonzero behavior. No changed Pre-QA/trust-anchor check was reused or
  left unexecuted.
- Minimum governance confidence gate PASS: canonical anchor digest and tuple match independently supplied
  values; HEAD and `origin/main` equal the exact source commit; TASK-0002 and protected simulator/scene/
  scientific/completed-evidence paths are unchanged; registry has no ACTIVE pattern; actual working-tree
  paths remain within TASK-0004 scope; `git diff --check` passes; no commit or push occurred.
- `PASS_REUSED` with auditable provenance from TASK-0004 QA cycle 3, source/reference commit `5f3c517`,
  current candidate V1.2 human exception: project validation, USD sentinel, deterministic packaging, prior
  transition/eligibility/audit/checkpoint/fingerprint/scope mechanics, and Omniverse non-applicability.
  Repair-impact rationale: V1.2 changes are confined to the external Pre-QA trust anchor, gate/CLI,
  directly dependent tests, and minimum governance text; they do not change those previously passed
  domains. Source cycle-3 bounded fingerprint digest:
  `c13cec213df2a410c7ce3075085465355c365e3a6a3f83f83ad797f805187b4a`.
- As authorized, no full unittest discovery, project/USD/build command, unrelated prior suite, or
  Omniverse/runtime process ran. Runtime remains `NOT_EXECUTED` because this task has no runtime behavior;
  it is not represented as an executed runtime PASS.
- The deterministic Pre-QA gate remains only a prerequisite and does not replace this independent QA
  verdict. The candidate cannot silently weaken frozen required obligations because equality is checked
  against the separately trusted anchor/digest supplied by Orchestrator/QA.
- Evidence location: this QA-cycle record and targeted command output from repository root at the timestamp
  above. No Kit log was generated.

**Failure details:** None.

**Failure classification recommendation:** `NONE`

## 11. Orchestrator routing decision

**Route:** AWAITING_RESEARCHER_HARNESS_REVIEW

**QA-triggered repair/retry cycles used:** 3 / 3

**Retry circuit breaker:** TRIPPED

**Human-authorized exception:** 1 additional bounded Research -> Orchestrator review -> Implementation ->
Pre-QA -> targeted QA sequence, authorized 2026-09-10 solely for the Pre-QA frozen-obligation trust anchor.
The automatic 3/3 breaker remains TRIPPED and is not reset. No other automatic repair is authorized.

**Human-exception Pre-QA result:** `PRE_QA_READY`. The Orchestrator supplied protected anchor
`docs/qa/pre_qa_anchors/TASK-0004-v1.1.json` and externally preserved digest
`51933e901b1b6ddf42f0b19928ca9be7d75f4e713520019c43495b09fac62f86`. The exact V1.1/V1.2/baseline/
approval tuple matched, PREQA-001 through PREQA-010 passed, and no required IDs failed. Targeted independent
QA is authorized; unrelated prior PASS evidence remains eligible for checkpoint reuse.

### Reconciled QA and repair history

1. QA cycle 1: FAIL, `IMPLEMENTATION_ERROR` in activation/revision guards; initial failure, no repair count.
2. Automatic repair cycle 1 -> QA cycle 2: FAIL, copied activation approval could authorize reactivation.
3. Automatic repair cycle 2 -> QA cycle 3: PASS for the corrected activation/revision safeguards.
4. Automatic repair cycle 3 -> QA cycle 4: FAIL, `DESIGN_ERROR`; co-located obligations/digest lacked an
   independent trust anchor. The automatic breaker reached 3/3 and remained TRIPPED.
5. Researcher authorized one separate bounded exception. Research V1.2, Orchestrator review, Implementation,
   anchored `PRE_QA_READY`, and targeted QA cycle 5 completed; QA cycle 5: PASS.

The separate human exception is consumed 1/1. The automatic breaker remains TRIPPED and no further automatic
repair is authorized. Final Orchestrator integrity review confirmed the protected anchor digest, bounded
working-tree scope, TASK-0002 and protected-path non-change, empty/non-ACTIVE registry, and
`git diff --check`.

## 12. Researcher handoff

**Ready for researcher:** YES

TASK-0004 Harness Efficiency v1, including the V1.2 external trust anchor and deterministic Pre-QA gate, is
ready for researcher review. No release candidate is applicable because this is governance/offline harness
work. No simulator behavior, scene, scientific semantics, participant-data behavior, TASK-0002 state,
completed task/evidence, ACTIVE CLASS A pattern, commit, or push changed. Omniverse was not launched because
runtime behavior was not in scope.

**Handoff route:** `AWAITING_RESEARCHER_HARNESS_REVIEW`

Acceptance of TASK-0004 does not approve a future task or activate/reinstate any CLASS A pattern.

## 13. Researcher decision

`USER_ACCEPTED`

**Decision:** ACCEPTED
**Accepted:** 2026-09-10
**Human-approved TASK-0004 anchor digest:**
`51933e901b1b6ddf42f0b19928ca9be7d75f4e713520019c43495b09fac62f86`

The researcher explicitly accepts the final TASK-0004 implementation and researcher-facing governance
behavior. This approval applies only to the exact TASK-0004 trust-anchor version and content represented by
the digest above. A changed obligation set, changed anchor, materially revised anchor version, or different
digest is not approved and must fail closed until separately approved where governance requires it.

This acceptance does not approve or activate any CLASS A pattern. Every future CLASS A pattern still
requires separate explicit researcher approval of its exact pattern/version. The automatic breaker remains
TRIPPED at 3/3, the human-authorized exception remains consumed 1/1, and targeted QA cycle 5 remains PASS.

The researcher agrees with QA cycle 4's `DESIGN_ERROR` and authorizes exactly one bounded human-approved
repair sequence. Required property: frozen Pre-QA obligations and/or their integrity reference must be
verified against a researcher-approved pre-Implementation Git/task state that Implementation cannot edit
and recompute together with the obligations. Prefer the smallest Git-baseline design; do not add signing
infrastructure unless necessary. A legitimate requirements revision requires a new researcher-approved
baseline before Implementation continues.

Final QA must reuse unaffected TASK-0004 PASS evidence, invalidate/rerun only trust-anchor, Pre-QA, directly
dependent checks, and a minimal governance integrity gate, and must not launch Omniverse or rerun unrelated
tests. If it fails, return to `HUMAN_REVIEW_REQUIRED` and stop. Approval of this exception does not activate
any CLASS A pattern, authorize TASK-0002, simulator behavior, Omniverse execution, commit, or push.
