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
6. `READY_FOR_QA`
7. `QA_RUNNING`
8. `QA_FAILED`
9. `QA_PASSED`
10. `READY_FOR_USER`
11. `USER_REJECTED`
12. `USER_ACCEPTED`
13. `BLOCKED`
14. `CANCELLED`

Completed/accepted tasks move to `docs/tasks/completed/`. Cancelled or intentionally rejected work may
move to `docs/tasks/rejected/` with the reason preserved.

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

State: `READY_FOR_IMPLEMENTATION` -> `IMPLEMENTING` -> `READY_FOR_QA`.

### 5. Independent QA - Omniverse QA Agent

The QA Agent independently validates the result. It does not repair production code.

It performs:

- required offline validation;
- regression testing;
- feature-specific testing;
- runtime Omniverse testing when the local environment supports it;
- edge-case/adversarial scenarios appropriate to the change;
- reset/re-enable checks when relevant;
- log/evidence collection.

It issues only `PASS` or `FAIL` for the QA verdict and records evidence in the task manifest.

State: `READY_FOR_QA` -> `QA_RUNNING` -> `QA_PASSED` or `QA_FAILED`.

### 6. Failure routing - Orchestrator

The QA Agent recommends a failure classification. The Orchestrator owns the routing decision.

- `DESIGN_ERROR` -> Research Agent
- `IMPLEMENTATION_ERROR` -> Implementation Agent
- `REGRESSION_ERROR` -> normally Implementation Agent; Research Agent if architecture is implicated
- `TEST_ERROR` -> QA Agent
- `ENVIRONMENT_ERROR` -> Orchestrator resolves environment or escalates to researcher
- `FLAKY_BEHAVIOR` -> QA Agent reproduces; then Orchestrator routes based on evidence
- `UNKNOWN` -> Research Agent investigates first unless evidence points elsewhere

After rework, the task must return through the required downstream stages. A code fix never inherits a
previous QA PASS.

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
- Do not rely on conversational memory for requirements that can be written into the task manifest.
- Do not erase previous failure evidence; append the new cycle and mark superseded conclusions clearly.
- If two instructions conflict, direct researcher instructions take precedence, then this repository's
  governing rules, then role-specific preferences.
- The Orchestrator must disclose blockers or untested areas rather than representing them as passed.

## Small changes

The Orchestrator may classify a change as `TRIVIAL` only when it cannot affect simulator behavior,
scientific semantics, participant data, packaging, runtime ownership, device behavior, or release safety
(e.g. correcting a typo in developer documentation).

Trivial changes may skip specialist delegation but still must preserve repository rules. Any uncertainty
means the normal workflow applies.
