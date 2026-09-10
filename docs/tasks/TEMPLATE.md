# TASK-XXXX - Short descriptive title

**Status:** DRAFT  
**Created:** YYYY-MM-DD  
**Owner:** Orchestrator  
**Baseline version:** v0.8.0 unless superseded by an accepted release

## 1. Researcher request

Preserve the request faithfully. Do not reinterpret scientific intent.

## 2. Purpose / user value

Why this change is needed for the simulator/research workflow.

## 3. Classification and scope

**task_class:** `CLASS_A | CLASS_B | CLASS_C`
**classification_rationale:** ...
**allow_list_pattern_id:** `N/A` or exact ID
**allow_list_pattern_version:** `N/A` or exact version
**affected_domains:** ...
**protected_domains:** ...
**expected_file_scope:** ...
**known_pattern_reused:** `None` or exact ID/version

### In scope

- ...

### Out of scope

- ...

## 4. Protected baseline behavior

List current behavior that must remain unchanged.

- ...

## 5. Researcher-controlled decisions

List any decisions that require explicit researcher approval. If none: `None identified`.

## 6. Acceptance criteria

Use objective, observable criteria whenever possible.

- [ ] AC-1 ...
- [ ] AC-2 ...

### Frozen Pre-QA obligations

Before Implementation, the approved design must freeze a compact deterministic obligation set. Record its
schema, authority, SHA-256 digest, and machine-readable JSON here. All v1 obligations are explicit required
checks; do not use general requirement language or model interpretation.

**pre_qa_schema:** `llm_pda_pre_qa_v1`
**pre_qa_obligations_frozen:** `NO | YES`
**pre_qa_freeze_authority:** ...
**pre_qa_task_revision:** `...`
**pre_qa_source_commit:** `...`
**pre_qa_researcher_approval_reference:** `...`
**pre_qa_obligation_digest:** `PENDING`

Approved read-only anchor path: `...`
Expected canonical anchor SHA-256: supplied independently by the Orchestrator/researcher handoff, never
defaulted from this candidate manifest or from the anchor. Do not provide an anchor generation/update CLI.

```json
{"schema": "llm_pda_pre_qa_v1", "task_id": "TASK-XXXX", "obligations": []}
```

## 7. Research / Solution Design

**Research Agent status:** PENDING

### Current implementation relevant to task

...

### Recommended solution

...

### Alternatives considered

...

### Affected modules/files

...

### Technical sources / API assumptions

- ...

### Risks and assumptions

- ...

### Required automated tests

- ...

### Required Omniverse/runtime tests

- ...

### Edge cases

- ...

### Research handoff

`PENDING | RECOMMEND_DESIGN_REVIEW | BLOCKED_NEEDS_RESEARCHER_DECISION | BLOCKED_TECHNICAL_UNCERTAINTY`

## 8. Orchestrator design decision

**Decision:** PENDING  
**Approved design revision:** N/A  
**Acceptance criteria frozen:** NO

Notes:

...

## 9. Implementation record

**Implementation Agent status:** PENDING

### Files changed

- ...

### Implementation summary

...

### Tests added/updated

- ...

### Commands executed

- ...

Record concise commands/results here; keep raw logs and machine-generated reuse/checkpoint evidence in the
task's QA evidence location.

### Deviations / blockers

`None` or describe `DESIGN_BLOCKER`.

### Implementation handoff

`READY_FOR_QA: NO`

## 10. QA record

**QA Agent status:** PENDING  
**QA cycle:** 0  
**Overall verdict:** PENDING

Append a new QA-cycle subsection for each rerun. Preserve prior cycles and their evidence.

### Automated/offline validation

- ...

### Omniverse/runtime environment

- application/build: ...
- scene: `scenes/highway_v4_physics.usda`
- runtime test status: `PENDING | EXECUTED | NOT_EXECUTED`

### Regression tests

- ...

### Feature tests

- ...

### Edge/adversarial tests

- ...

### Evidence/logs

- Full raw logs/evidence path on disk: ...
- Concise handoff excerpt/run ID: ...

### Failure details

If PASS: `None`.

### Failure classification recommendation

`NONE | DESIGN_ERROR | API_ASSUMPTION_ERROR | IMPLEMENTATION_ERROR | REGRESSION_ERROR | TEST_ERROR | ENVIRONMENT_ERROR | FLAKY_BEHAVIOR | UNKNOWN`

## 11. Orchestrator routing decision

**Route:** PENDING

**QA-triggered repair/retry cycles used:** 0 / 3

**Retry circuit breaker:** OPEN

Reason/evidence:

...

Count the initial QA failure as zero. Increment once when dispatching the first specialist for each
QA-triggered rework; all Research/Implementation/QA handoffs within that rework are one cycle. If cycle 3
also ends in QA FAIL, set status to `HUMAN_REVIEW_REQUIRED`, set the breaker to `TRIPPED`, stop automatic
specialist dispatches, and wait for researcher direction.

## 12. Researcher handoff

**Ready for researcher:** NO

Release-candidate artifact:

...

Manual acceptance steps:

1. ...

## 13. Researcher decision

`PENDING | USER_ACCEPTED | USER_REJECTED`

Notes:

...
