# AGENTS.md - LLM-PDA Simulator Agent Contract

This repository is a human-factors research simulator. Treat experimental validity,
repeatability, data integrity, and safe shutdown as first-class requirements.

## Before changing code

1. Read `PROJECT_RULES.md`.
2. Read `docs/ARCHITECTURE.md`, `docs/USD_PATHS.md`, and `docs/EXPERIMENT_SCHEMA.md`.
3. Read the relevant module and its tests before editing.
4. Do not change scientific definitions, experimental factors, thresholds, or study
   logic unless the researcher explicitly requests the change.

## Architecture boundaries

- **Scenario** describes the driving world and event sequence.
- **Condition** describes the experimental manipulation.
- **Perception** is read-only and derives state from the USD/physics world.
- **Traffic** is deterministic and kinematic unless a future design explicitly changes it.
- **Ego** is the real PhysX vehicle at `/World/WizardVehicle1/Vehicle`.
- **WarningDecisionManager** converts a Condition + live state into a `WarningPlan`.
- **HMI** executes a `WarningPlan`; it must not decide the experimental condition.
- AI/LLM providers may produce decision outputs only through the provider interface.
- Logger records what actually happened, not merely what was intended.

## Non-negotiable runtime rules

- Every subscription/callback created at startup must be released at shutdown.
- Every reset must be deterministic and clear transient HMI/event/perception state.
- Code changes must be rerun-safe. Never create duplicate UI, callbacks, traffic
  controllers, or stale runtime objects after reload/re-enable.
- Never silently fall back from a requested personalized/AI condition to a fixed one.
- Never silently change semantics of existing scenario or condition JSON.
- Never overwrite existing participant data.
- Never run legacy Script Editor traffic/perception/scenario controllers together with
  the extension.
- Keep participant-facing and experimenter-facing UI minimal. Diagnostics belong in a
  developer-only/collapsed area.

## Required validation before producing a release

Run from repository root:

```bash
python tools/validate_project.py
python tools/validate_usd_paths.py scenes/highway_v4_physics.usda
python -m unittest discover -s tests -v
python tools/build_extension.py
```

A release ZIP must not be produced/accepted if any required validation fails.

## Release rules

- Source of truth is this repository, not an old ZIP.
- Update `VERSION`, `CHANGELOG.md`, `config/extension.toml`, and runtime version
  constants together.
- Build using `tools/build_extension.py`.
- Generated ZIP must be directly importable by the user's Omniverse/Kit extension
  importer: `config/extension.toml` must be at the ZIP root.
- Validated releases are tagged `vX.Y.Z` only after the researcher completes the
  Omniverse acceptance test.

## Researcher-controlled decisions

Do not invent or change these without explicit approval:

- study design or experimental conditions;
- dependent-variable definitions;
- takeover-response thresholds;
- HMI intensity levels used in a study;
- LLM/RAG prompts, knowledge-base scope, or personalization logic;
- safety-relevant vehicle behavior;
- participant-facing wording.
