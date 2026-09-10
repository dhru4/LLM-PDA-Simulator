# Multi-Agent Development Workflow

## Authority hierarchy

```text
Researcher
    |
    v
Orchestrator
    |
    +--> Research / Solution Agent
    |
    +--> Implementation Agent
    |
    `--> Omniverse QA Agent
```

The researcher normally communicates only with the Orchestrator for design and feature work.
Specialist agents do not bypass the Orchestrator.

## Core rule

A feature progresses through **research/design -> implementation -> independent QA -> researcher
acceptance**. A specialist may return a blocker, but may not silently skip a stage.

## Task manifest

For each non-trivial change, the Orchestrator creates:

`docs/tasks/active/TASK-XXXX-short-name.md`

using `docs/tasks/TEMPLATE.md`.

The task manifest is the shared source of truth for:

- original researcher request;
- scope and non-goals;
- protected baseline behavior;
- acceptance criteria;
- research findings and design;
- implementation record;
- QA evidence and verdict;
- failure routing;
- researcher acceptance.

## Allowed task states

Use exactly one of these states in the task manifest:

1. `DRAFT`
2. `RESEARCHING`
3. `DESIGN_REVIEW`
4. `READY_FOR_IMPLEMENTATION`
5. `IMPLEMENTING`
6. `READY_FOR_PRE_QA`
7. `READY_FOR_QA`
8. `QA_RUNNING`
9. `QA_FAILED`
10. `QA_PASSED`
11. `READY_FOR_USER`
12. `USER_REJECTED`
13. `USER_ACCEPTED`
14. `HUMAN_REVIEW_REQUIRED`
15. `BLOCKED`
16. `CANCELLED`

Completed/accepted tasks move to `docs/tasks/completed/`. Cancelled or intentionally rejected work may
move to `docs/tasks/rejected/` with the reason preserved.

## Task classification and reuse gate

Every non-trivial task records its class, rationale, affected/protected domains, expected file scope, and
optional exact pattern ID/version.

- `CLASS_A`: an exact repeat of a researcher-approved `ACTIVE` registry pattern. Both Orchestrator and QA
  independently run the deterministic eligibility, Git-scope, baseline/dependency, required-QA, and audit
  checks. Any missing fact, stale state, drift, or uncertainty makes it ineligible and routes it to CLASS B.
- `CLASS_B`: the standard workflow below. Research is required when technical uncertainty exists; it may
  be skipped only by an objective CLASS A match or an explicit, task-bounded researcher exception.
- `CLASS_C`: the full workflow with deeper design and QA review appropriate to novel/high-risk work.

Only the researcher may approve an exact registry pattern/version into `ACTIVE`, or reactivate a
`SUSPENDED`/`REQUIRES_REVALIDATION` entry after correction and independent QA. Approval of a task is scoped
to that task and does not approve future tasks or registry entries. Material pattern revisions require a
new exact version and renewed approval.

Before reusing QA, persist Git history/diff evidence, actual versus declared scope, baseline fingerprints,
dependencies, and a valid checkpoint. Targeted QA is the union of declared and actual impact. Every
`SKIPPED` or `PASS_REUSED` result is auditable; invalid or uncertain provenance broadens QA. Repair resume
runs failures first, then invalidated related checks, then required `NOT_EXECUTED` checks, and finally a
confidence gate for repaired runtime candidates. Valid unrelated PASS results need not rerun.

For CLASS A, expanded audit is mandatory for first post-activation use; pattern, dependency, QA, baseline,
or Kit-assumption change; prior unexpected failure; scope drift; or researcher request. Deterministic
SHA-256 sampling additionally audits approximately 20 percent of otherwise eligible uses. Audit failures
downgrade the entry to `SUSPENDED` or `REQUIRES_REVALIDATION`; agents cannot reactivate it.

Independently of CLASS A auditing, full applicable regression is mandatory for a release candidate; scene
structural or physics change; architecture-boundary change; Kit/Omniverse-version change; dependency-map or
accepted-baseline change; major schema change; multiple interacting subsystems; unexpectedly broad repair;
indeterminate impact; CLASS A audit uncertainty; or researcher request. Unrecognized trigger/impact facts
fail closed to full regression.

## Standard flow

### 1. Requirement capture - Orchestrator

The Orchestrator translates the researcher's request into a task manifest without changing its intent.
It records:

- requested behavior;
- scientific/product purpose;
- constraints;
- non-goals;
- known protected behavior;
- questions that can be resolved from the repo/documentation without asking the researcher;
- explicit acceptance criteria where already known.

State: `DRAFT` -> `RESEARCHING`.

### 2. Technical research/design - Research Agent

The Orchestrator delegates the task to the Research / Solution Agent.

The Research Agent:

- reads the current implementation and relevant tests;
- checks current NVIDIA/Omniverse/OpenUSD/PhysX documentation when relevant;
- checks external device/API documentation when relevant;
- identifies implementation options and compatibility risks;
- recommends one solution;
- identifies files/modules likely to change;
- defines edge cases and QA requirements;
- cites or records source links used for material API/design claims.

The Research Agent does not edit production code.

State: `RESEARCHING` -> `DESIGN_REVIEW`.

### 3. Design decision - Orchestrator

The Orchestrator checks the proposed solution against:

- the user's request;
- `PROJECT_RULES.md`;
- current architecture boundaries;
- baseline regression requirements;
- research validity.

The Orchestrator may send the task back for more research. Once approved, it freezes the approved
implementation plan and acceptance criteria in the task manifest.

State: `DESIGN_REVIEW` -> `READY_FOR_IMPLEMENTATION`.

### 4. Implementation - Implementation Agent

The Implementation Agent receives the approved task manifest and implements only the approved scope.
It:

- edits production/config/test files as needed;
- preserves all protected baseline behavior unless the task explicitly approves a change;
- adds or updates deterministic automated tests where practical;
- runs relevant offline checks;
- documents changed files, commands run, known limitations, and any design blocker.

If the approved design cannot be implemented as specified, the agent must stop the affected part and
return a `DESIGN_BLOCKER` to the Orchestrator rather than inventing a new architecture.

State: `READY_FOR_IMPLEMENTATION` -> `IMPLEMENTING` -> `READY_FOR_PRE_QA`.

### 4a. Deterministic Pre-QA readiness - Orchestrator

Before initial QA delegation, the Orchestrator runs the task's compact machine-readable obligation set,
which must be frozen by the approved design before Implementation and bound to an Orchestrator/researcher-
owned anchor. The Orchestrator and QA supply the expected canonical anchor SHA-256 independently; the gate
must not read or default it from the candidate manifest or anchor. It verifies the anchor hash and exact
task/revision/source-commit/approval-reference tuple, requires candidate obligations to equal the verified
anchor, and evaluates only the verified anchor obligations. V1 supports only `file_exists`,
`config_key_exists`, `schema_valid`, `test_exists`, `test_passes`,
`path_unchanged`, and `value_equals`; no model interprets general requirement language. A failed required
obligation emits `PRE_QA_NOT_READY` with requirement IDs/evidence and returns to
Implementation without consuming a QA-triggered repair cycle. Only `PRE_QA_READY` permits QA delegation.

State on gate PASS: `READY_FOR_PRE_QA` -> `READY_FOR_QA`. State on gate failure remains
`READY_FOR_PRE_QA` and returns to Implementation without starting QA.

Run the gate again after any repair affecting obligation-relevant artifacts. Pre-QA determines readiness
and checkpoint reuse/invalidation eligibility; it never replaces independent QA. Implementation may not
edit/recreate the approved anchor, generate/update anchors through the CLI, or delete, make optional, or
otherwise weaken a frozen required obligation. Legitimate changes require normal design authority plus a
new researcher-approved tuple, anchor, and externally preserved digest.

### 5. Independent QA - Omniverse QA Agent

The QA Agent independently validates the result. It does not repair production code.

It performs validation in strict tiers and stops at the first failing tier:

1. offline/static/unit validation;
2. a minimal Omniverse smoke suite, only if tier 1 passes;
3. full applicable runtime regression and task acceptance, only if smoke passes;
4. relevant edge/adversarial cases, only if all earlier tiers pass.

It issues only `PASS` or `FAIL` for the QA verdict and records evidence in the task manifest.
Full raw Omniverse/Kit logs remain on disk and are not copied into handoffs by default.

State: `READY_FOR_QA` -> `QA_RUNNING` -> `QA_PASSED` or `QA_FAILED`.

### 6. Failure routing - Orchestrator

The QA Agent recommends a failure classification. The Orchestrator owns the routing decision.

- `DESIGN_ERROR` -> Research Agent
- `API_ASSUMPTION_ERROR` -> Research Agent
- `IMPLEMENTATION_ERROR` -> Implementation Agent
- `REGRESSION_ERROR` -> normally Implementation Agent; Research Agent if architecture is implicated
- `TEST_ERROR` -> QA Agent
- `ENVIRONMENT_ERROR` -> Orchestrator resolves environment or escalates to researcher
- `FLAKY_BEHAVIOR` -> QA Agent reproduces; then Orchestrator routes based on evidence
- `UNKNOWN` -> Research Agent investigates first unless evidence points elsewhere

After rework, the task must return through the required downstream stages. A code fix never inherits a
previous QA PASS.

### QA-triggered retry circuit breaker

A **QA-triggered repair/retry cycle** starts when, after the initial QA failure, the Orchestrator
automatically re-invokes the first specialist to diagnose, repair, or retest that failure. Increment the
task's retry counter exactly once at that dispatch. Research -> Implementation -> QA handoffs performed as
part of the same routed rework count as one cycle, not as separate retries. The initial QA failure does not
count.

- Maximum automatic repair/retry cycles after the initial QA failure: **3 per task**.
- A cycle succeeds only when its downstream QA cycle issues PASS.
- If the first, second, or third repair cycle fails QA, preserve that failure evidence before considering
  another route.
- Immediately after the third failed repair cycle, stop automatic retries, set the task status to
  `HUMAN_REVIEW_REQUIRED`, and present the researcher a concise summary of the three failed repair cycles,
  current blocker, and available decisions.
- Once the breaker trips, do not spawn or re-invoke Research, Implementation, or QA automatically. Work
  resumes only after explicit researcher direction.
- `DESIGN_ERROR` and `API_ASSUMPTION_ERROR` may route directly to Research rather than first consuming an
  Implementation attempt. A QA-triggered Research dispatch still consumes one repair/retry cycle.

The task manifest must record the counter, each counted dispatch, the downstream QA result, and whether the
circuit breaker is `OPEN` or `TRIPPED`.

Checkpoint reuse does not reset or reduce this three-cycle counter.

### 7. Researcher handoff

After QA PASS, the Orchestrator may produce the release-candidate ZIP using the existing deterministic
packaging process and present:

- what changed;
- QA verdict;
- tests executed;
- known limitations;
- exact manual acceptance steps for the researcher.

State: `QA_PASSED` -> `READY_FOR_USER`.

The researcher then accepts or rejects the result.

- accepted -> `USER_ACCEPTED`
- rejected -> `USER_REJECTED`, then Orchestrator creates/reroutes work as appropriate

A Git tag/release is allowed only after `USER_ACCEPTED`.

## Communication rules

- Specialist agents report findings to the Orchestrator through the task manifest plus a concise handoff.
- Pass only the minimum context needed for the assigned delta: the task manifest, approved design,
  acceptance criteria, relevant changed files or Git diff, concise failure evidence, and applicable
  baseline/QA rules.
- Do not repeatedly send full chat history, unrelated research, unrelated repository documentation, or
  full prior QA history.
- Preserve full raw QA logs as evidence on disk. A normal handoff contains only the failing test/scenario,
  exact failed assertion, relevant traceback/error snippet, affected module/prim/USD path/extension,
  timestamp/run ID, and small surrounding context needed for diagnosis. Inspect full logs only when
  explicitly needed.
- Do not rely on conversational memory for requirements that can be written into the task manifest.
- Do not erase previous failure evidence; append the new cycle and mark superseded conclusions clearly.
- If two instructions conflict, direct researcher instructions take precedence, then this repository's
  governing rules, then role-specific preferences.
- The Orchestrator must disclose blockers or untested areas rather than representing them as passed.

## Research isolation during rework

Once the Orchestrator approves a Research Agent design, do not re-invoke Research during normal
Implementation <-> QA correction loops. Re-invoke Research only for:

- `DESIGN_ERROR`;
- `API_ASSUMPTION_ERROR`; or
- `UNKNOWN` failures that require renewed technical investigation.

When Research is re-invoked, provide only the task manifest plus the minimum relevant failure evidence.
Do not provide full raw logs or the full prior QA history unless the Research Agent explicitly identifies
why that material is necessary.

## Concise specialist handoffs

- Research: recommended design, rationale, risks, required tests, and an optional fallback.
- Implementation: changed files, implementation summary, tests run, and blockers/deviations.
- QA: PASS/FAIL, failing assertions, minimum evidence, failure classification, and recommended route.

Use additional narrative only when it is required for technical correctness or an auditable safety,
scientific, or data-integrity decision.

## Governance-update continuity

New governance rules take effect immediately for future delegations, retry cycles, and QA handoffs,
including tasks already in progress. Existing task manifests, completed stage results, and QA evidence
remain authoritative. Do not erase, rewrite, invalidate, restart, or repeat an earlier stage unless the new
rule directly makes that result invalid. Resume an in-progress task from its persisted workflow state when
the researcher authorizes continuation.

## Small changes

The Orchestrator may classify a change as `TRIVIAL` only when it cannot affect simulator behavior,
scientific semantics, participant data, packaging, runtime ownership, device behavior, or release safety
(e.g. correcting a typo in developer documentation).

Trivial changes may skip specialist delegation but still must preserve repository rules. Any uncertainty
means the normal workflow applies.
