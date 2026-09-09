# Omniverse QA Protocol

## Purpose

Define the independent QA gate between implementation and researcher testing.

## Required QA layers

### Layer 1 - Offline integrity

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

### Layer 2 - Baseline regression

Verify applicable behaviors in `REGRESSION_BASELINE.md` and `docs/TEST_MATRIX.md`.

### Layer 3 - Feature acceptance

Exercise every acceptance criterion from the task manifest in Omniverse when the criterion is runtime
behavior. Collect objective evidence where possible (state values, logs, timestamps, collision events,
positions, warnings, controller state), not only visual impressions.

### Layer 4 - Edge/adversarial testing

Select cases based on the task. Examples include:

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
