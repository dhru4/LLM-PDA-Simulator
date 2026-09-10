# Omniverse QA Protocol

## Purpose

Define the independent QA gate between implementation and researcher testing.

## Required QA tiers

QA begins only after the Orchestrator supplies machine-readable `PRE_QA_READY` evidence from the task's
frozen obligation set. The gate runs before initial QA and after relevant repairs; `PRE_QA_NOT_READY`
returns to Implementation and is not a QA failure/retry cycle. QA remains independent and must not treat
Pre-QA readiness as correctness evidence or a replacement for applicable tiers.
QA receives the approved anchor plus expected canonical SHA-256 independently from the Orchestrator. Never
default the expected digest from the candidate manifest/anchor. Verify the canonical hash, exact approval
tuple, and candidate-obligation equality, then evaluate only verified anchor obligations.

Execute tiers in order. Stop at the first failing tier, issue FAIL, and return concise evidence. Do not
spend Omniverse/runtime resources after an offline failure, and do not run full regression or edge cases
after a smoke failure.

### Tier 1 - Offline/static/unit integrity

At minimum run from repository root:

```bash
python tools/validate_project.py
python tools/validate_usd_paths.py scenes/highway_v4_physics.usda
python -m unittest discover -s tests -v
```

For a release candidate also verify deterministic packaging with:

```bash
python tools/build_extension.py
```

If any required offline command fails, stop. Do not launch Omniverse.

### Tier 2 - Minimal Omniverse smoke

Only after tier 1 passes, execute the smallest runtime suite that proves the test environment and affected
integration path are operational. As applicable, verify:

- the intended Kit application launches;
- the required scene loads;
- the target extension enables from the intended source;
- basic start/stop/reset control works;
- stage/runtime state and current-run logs are observable;
- Python/Kit errors are detectable; and
- the launched runtime shuts down cleanly.

Any required smoke check that fails or is `NOT_EXECUTED` stops QA before full regression.

### Targeted resume and reuse

QA independently reruns the harness eligibility and deterministic audit decisions; it does not accept an
Orchestrator assertion as evidence. For an eligible targeted resume, run exact failures first, invalidated
related checks second, required `NOT_EXECUTED` checks third, and the final confidence gate last when a
runtime candidate was repaired. Preserve valid unrelated PASS checkpoints. Unknown mappings, scope drift,
stale fingerprints, incomplete provenance, and required high-risk triggers expand to full applicable QA.

Record nonexecuted decisions only as `SKIPPED`, `PASS_REUSED`, or `NOT_EXECUTED`, never as newly executed
PASS. A failed expanded audit must produce FAIL evidence and downgrade the unsafe pattern; QA cannot repair
or reactivate the pattern.

CLASS A mandatory expanded-audit triggers are not the repository's general full-regression triggers. Run
full applicable regression for a release candidate; scene structural or physics change;
architecture-boundary change; Kit/Omniverse-version change; dependency-map or accepted-baseline change;
major schema change; multiple interacting subsystems; unexpectedly broad repair; indeterminate impact;
CLASS A audit uncertainty; or researcher request. An unknown trigger or indeterminate mapping broadens to
full regression.

### Tier 3 - Full runtime regression and feature acceptance

Verify applicable behaviors in `REGRESSION_BASELINE.md` and `docs/TEST_MATRIX.md`.

Exercise every acceptance criterion from the task manifest in Omniverse when the criterion is runtime
behavior. Collect objective evidence where possible (state values, logs, timestamps, collision events,
positions, warnings, controller state), not only visual impressions.

### Tier 4 - Relevant edge/adversarial testing

Only after all earlier tiers pass, select cases based on the task. Examples include:

- repeated extension enable/disable;
- repeated trial reset/start;
- reset during an active event/HMI;
- extreme/minimum valid values;
- malformed or missing optional configuration;
- no traffic / dense traffic;
- stopped or unexpectedly moving actors;
- simultaneous inputs or state transitions;
- low/high frame timing where timing dependence is a risk;
- missing/disconnected optional device;
- device reconnect;
- delayed/stale external data;
- provider timeout or unavailable AI service;
- logging path/file collision;
- aborted trial.

These are examples, not a fixed checklist. The Research Agent and QA Agent must derive task-specific cases.

## Log preservation and pruning

Preserve complete raw Omniverse/Kit logs as evidence on disk. Do not paste or pass full logs to the
Orchestrator or other specialists by default. QA handoffs contain only:

- failing test/scenario;
- exact failed assertion;
- relevant traceback/error snippet;
- affected module, prim, USD path, or extension;
- timestamp/run ID;
- small surrounding context required for diagnosis.

Inspect or transmit a full log only when an agent or the Orchestrator explicitly identifies why it is
needed.

## Evidence standard

For every required test record:

- scenario/configuration;
- expected result;
- observed result;
- pass/fail;
- logs/screenshots/output path if generated;
- relevant numeric values/timestamps when available.

Do not use screenshots alone when state/log evidence can establish correctness more reliably.

## PASS rule

PASS requires:

- all applicable release-blocking offline checks pass;
- all protected baseline behavior affected by the task passes regression;
- all acceptance criteria pass;
- all required Omniverse runtime tests execute and pass;
- no unresolved safety, data-integrity, or determinism failure remains.

If required runtime testing cannot execute because Omniverse, GPU, scene, device, or dependency access is
unavailable, the QA Agent must not issue PASS.

## Rework rule

Any production-code change after QA begins invalidates that cycle's PASS. Run a new QA cycle.

QA does not initiate rework. The Orchestrator classifies the failure, counts any QA-triggered repair/retry
cycle under `docs/DEVELOPMENT_WORKFLOW.md`, and decides whether another specialist may be invoked.
