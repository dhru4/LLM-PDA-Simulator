# LLM-PDA Driving Simulator

Research-oriented driving-simulator software built on NVIDIA Omniverse Kit for
reproducible human-factors experiments involving automated driving, takeover events,
multimodal HMI, and future AI/LLM personalization.

## Validated baseline

- Simulator extension: **v0.8.0 (Milestone 8)**
- Custom Kit application: **llmpda.sim 0.1.0**
- Kit: **110.2.0+feature.342835.698af100.gl**
- Python in Kit: **3.12.13**
- OS used for validation: **Windows 11 (10.0.26200)**
- Main scene: `scenes/highway_v4_physics.usda`

See `docs/ENVIRONMENT.md` for the frozen environment record.

## Repository layout

```text
extension/llm_pda.simulator/   Omniverse extension source
apps/                          Observed desktop app and isolated XR source foundation
scenes/                        Saved participant-facing USD scene
scenarios/                     Canonical scenario JSON definitions
conditions/                    Canonical condition JSON definitions
development/                   Rerun-safe scene/cockpit/camera authoring tools
tools/                         Validation and deterministic release build tools
tests/                         Pure-Python regression tests
docs/                          Architecture, schemas, UI and release documentation
```

## First local setup

```bash
git clone <your-private-github-url>
cd LLM-PDA-Simulator
python tools/validate_project.py
python tools/validate_usd_paths.py scenes/highway_v4_physics.usda
python -m unittest discover -s tests -v
python tools/build_extension.py
```

The extension ZIP is created under `dist/` and can be imported directly into the
LLM-PDA Omniverse application.

For explicit local desktop/XR launch commands, actual architecture traces, app
provenance, and unresolved runtime dependencies, see
[XR application architecture](docs/XR_APPLICATION_ARCHITECTURE.md). XR Task 1
is a source foundation pending runtime QA and manual review.

## Important

The repository is the source of truth. Do not edit a built ZIP and then treat it as
new source code. Make changes here, run validation, build a new ZIP, test in Omniverse,
and only then tag the validated version.

Participant logs are local runtime data and are intentionally excluded from Git.

## Codex multi-agent development workflow

This repository uses a controlled four-role workflow for non-trivial development:

**Researcher -> Orchestrator -> Research/Solution Agent -> Implementation Agent -> Omniverse QA Agent -> Researcher**

QA failures return to the Orchestrator, which routes them to the appropriate specialist. Only QA-approved
work is presented as a release candidate, and only researcher-accepted work becomes a validated release.

Start with `AGENTS.md` and `docs/CODEX_WORKFLOW.md`. Detailed role contracts live under `docs/agents/`,
task manifests under `docs/tasks/`, and independent QA rules under `docs/qa/`.
