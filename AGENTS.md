# AGENTS.md - LLM-PDA Simulator Multi-Agent Contract

This repository is a human-factors research simulator. Experimental validity,
repeatability, data integrity, deterministic behavior, and safe shutdown are first-class
requirements.

## Operating model

This project uses exactly four development roles:

1. **Orchestrator** - the only role that receives normal feature/design requests from the researcher.
2. **Research / Solution Agent** - investigates the repo, NVIDIA/Omniverse documentation,
   external technical sources, and proposes an implementation design. It does not edit production code.
3. **Implementation Agent** - makes approved code/file changes and adds implementation-level tests.
4. **Omniverse QA Agent** - independently runs validation and Omniverse/runtime tests. It does not
   repair production code and issues only PASS or FAIL for a QA cycle.

The researcher communicates feature/design updates to the **Orchestrator only**. Specialist agents
report to the Orchestrator. A specialist must not redefine the user's requirement or bypass the
Orchestrator.

No feature is presented as ready for researcher testing until the Omniverse QA Agent has issued PASS.
No validated release is tagged until the researcher manually accepts it in Omniverse.

## Required reading

Before doing work, read the documents relevant to your role:

- `PROJECT_RULES.md` - non-negotiable simulator and scientific rules.
- `docs/PRODUCT_VISION.md` - product direction and scope.
- `docs/ARCHITECTURE.md` - current simulator architecture.
- `docs/USD_PATHS.md` - stable USD/prim interfaces.
- `docs/EXPERIMENT_SCHEMA.md` - experiment configuration semantics.
- `docs/DEVELOPMENT_WORKFLOW.md` - multi-agent state machine and handoff rules.
- `docs/TEST_MATRIX.md` - automated and runtime validation requirements.
- `docs/RELEASE_PROCESS.md` - release gates.
- `docs/XR_WEBXR_GOVERNANCE.md` - owner-controlled policy; required before every XR, WebXR,
  Meta XR, Omniverse Spatial, CloudXR, or headset-gaze task. Implementation tasks must not edit,
  weaken, delete, or bypass it without explicit researcher instruction to update governance.
- `docs/agents/<role>.md` - role-specific authority and restrictions.

## Architecture invariants

- **Scenario** describes the driving world and event sequence.
- **Condition** describes the experimental manipulation.
- **Perception** is read-only and derives state from the USD/physics world.
- **Traffic** is deterministic and kinematic unless the researcher approves a design change.
- **Ego** is the real PhysX vehicle at `/World/WizardVehicle1/Vehicle`.
- **WarningDecisionManager** converts a Condition + live state into a `WarningPlan`.
- **HMI** executes a `WarningPlan`; it must not decide the experimental condition.
- AI/LLM providers produce decision outputs only through the provider-neutral interface.
- Logger records what actually happened, not merely what was intended.

## Non-negotiable runtime rules

- Every subscription/callback created at startup must be released at shutdown.
- Every reset must be deterministic and clear transient HMI/event/perception state.
- Code changes must be rerun-safe. Never create duplicate UI, callbacks, traffic controllers,
  or stale runtime objects after reload/re-enable.
- Never silently fall back from a requested personalized/AI condition to a fixed one.
- Never silently change semantics of existing scenario or condition JSON.
- Never overwrite existing participant data.
- Never run legacy Script Editor traffic/perception/scenario controllers together with the extension.
- Keep participant-facing and experimenter-facing UI minimal. Diagnostics belong in a
  developer-only/collapsed area.

## Task control

Every non-trivial feature, refactor, bug fix, device integration, behavior change, or release candidate
must have a task manifest created from `docs/tasks/TEMPLATE.md` and stored under
`docs/tasks/active/` while work is in progress.

The task manifest is the authoritative handoff record. Agents must update their assigned sections,
not replace prior findings without explanation.

Allowed workflow states are defined in `docs/DEVELOPMENT_WORKFLOW.md`.

Every task also records a `CLASS_A`, `CLASS_B`, or `CLASS_C` classification, its rationale, affected and
protected domains, expected file scope, and any exact CLASS A pattern/version. CLASS A is available only
through an independently verified exact `ACTIVE` entry in `docs/qa/class_a_patterns.json`; uncertainty
falls back to CLASS B. Approval of one task never approves a future task or a CLASS A pattern.

Before initial QA, and again after a repair changes an obligation-relevant artifact, the Orchestrator must
run the task's frozen deterministic Pre-QA Readiness Gate. Only `PRE_QA_READY` permits QA delegation;
`PRE_QA_NOT_READY` returns to Implementation without consuming a QA repair cycle.
The gate requires the approved read-only anchor and the expected canonical SHA-256 supplied from the
Orchestrator/researcher handoff; it must never trust or default that digest from candidate-controlled files.

## Release-blocking validation

From repository root, the implementation and QA stages must preserve these checks:

```bash
python tools/validate_project.py
python tools/validate_usd_paths.py scenes/highway_v4_physics.usda
python -m unittest discover -s tests -v
python tools/build_extension.py
```

Passing these checks does **not** constitute Omniverse QA approval. Runtime acceptance requirements
are defined in `docs/TEST_MATRIX.md` and `docs/qa/QA_PROTOCOL.md`.

A release candidate must not be presented to the researcher if required automated validation fails
or the Omniverse QA Agent has not issued PASS.

## Researcher-controlled decisions

No agent may invent or change these without explicit researcher approval:

- study design or experimental conditions;
- dependent-variable definitions;
- takeover-response thresholds;
- HMI intensity levels used in a study;
- LLM/RAG prompts, knowledge-base scope, or personalization logic;
- safety-relevant vehicle behavior;
- participant-facing wording;
- architecture changes that intentionally break a validated baseline invariant.
