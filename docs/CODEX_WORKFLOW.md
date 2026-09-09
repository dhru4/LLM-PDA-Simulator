# Using This Repository with Codex

## Goal

Run Codex with one main Orchestrator and three specialist subagents. The researcher talks to the main
Orchestrator; specialists perform research, implementation, and independent Omniverse QA.

## Start a new Codex session

Open this repository as the Codex working folder. The root `AGENTS.md` is the persistent project contract.
For the first turn, tell Codex to act as the Orchestrator and follow the repository workflow.

Suggested initial instruction:

```text
Act as the Orchestrator for this repository.

Read AGENTS.md, PROJECT_RULES.md, docs/PRODUCT_VISION.md,
docs/ARCHITECTURE.md, docs/DEVELOPMENT_WORKFLOW.md, and
docs/agents/orchestrator.md before doing feature work.

I will give design/feature requests only to you. For each non-trivial request:
1. create/update a task manifest from docs/tasks/TEMPLATE.md;
2. delegate technical research/design to a subagent that follows
   docs/agents/research_agent.md;
3. review/approve the design;
4. delegate implementation to a separate subagent that follows
   docs/agents/implementation_agent.md;
5. delegate independent testing to a separate QA subagent that follows
   docs/agents/qa_agent.md;
6. if QA fails, classify and route the failure according to
   docs/qa/FAILURE_CLASSIFICATION.md;
7. only after QA PASS, package/present the release candidate to me for manual testing.

Do not let specialist agents redefine my requirements or bypass you.
Do not claim runtime QA unless Omniverse actually ran the required tests.
```

## Specialist context

When spawning/delegating a specialist, the Orchestrator should explicitly tell it which role document to
follow and provide the current task-manifest path. A specialist should receive enough task context to work
without needing to infer requirements from the main conversation.

Example research delegation:

```text
You are the Research / Solution Agent for TASK-0012.
Read docs/agents/research_agent.md and the task manifest first.
Do not edit production code. Research the current repository and authoritative technical documentation,
then write the required solution-design handoff into the task manifest and report back to the Orchestrator.
```

Example implementation delegation:

```text
You are the Implementation Agent for TASK-0012.
Read docs/agents/implementation_agent.md and the approved task manifest first.
Implement only the approved design. Add/update appropriate tests, run offline validation, update the
implementation record, and return control to the Orchestrator. Do not self-approve QA.
```

Example QA delegation:

```text
You are the independent Omniverse QA Agent for TASK-0012.
Read docs/agents/qa_agent.md, docs/qa/QA_PROTOCOL.md, docs/qa/REGRESSION_BASELINE.md, and the task manifest.
Do not repair production code. Run required offline and actual Omniverse/runtime tests, attempt relevant
edge cases, collect evidence, and issue exactly PASS or FAIL. If required runtime testing cannot execute,
do not issue PASS.
```

## Worktrees / isolation

When Codex supports isolated worktrees/branches for delegated agents, prefer isolation for the
Implementation Agent. The QA Agent should validate the exact implementation/release-candidate commit or
worktree being proposed, not a different moving checkout.

Do not allow multiple agents to independently edit the same production files at the same time.

## What the researcher should see

The researcher should normally see only the Orchestrator's concise summary:

- what was requested;
- approved design at a high level;
- what changed;
- QA PASS/FAIL and key evidence;
- release-candidate ZIP after PASS;
- manual acceptance steps.

Detailed specialist findings remain in the task manifest and QA evidence for traceability.
