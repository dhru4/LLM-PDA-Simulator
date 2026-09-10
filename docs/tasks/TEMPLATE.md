# TASK-XXXX - Short descriptive title

**Status:** DRAFT  
**Created:** YYYY-MM-DD  
**Owner:** Orchestrator  
**Baseline version:** v0.8.0 unless superseded by an accepted release

## 1. Researcher request

Preserve the request faithfully. Do not reinterpret scientific intent.

## 2. Purpose / user value

Why this change is needed for the simulator/research workflow.

## 3. Scope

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
