# LLM-PDA Simulator Project Rules

## Baseline

The validated baseline in this repository is **v0.8.0 / Milestone 8**.
Do not treat earlier milestone ZIPs as source code.

## Core simulator rules

1. Perception is read-only.
2. Surrounding traffic is deterministic and kinematic.
3. Ego vehicle remains a PhysX vehicle.
4. Scenario and Condition are independent concepts.
5. HMI executes `WarningPlan`; it does not decide the condition.
6. Decision providers (future LLM/RAG/rules) use the provider-neutral interface.
7. Experimental data must never be overwritten.
8. Existing JSON semantics must not change silently.
9. All callbacks/subscriptions must be released on shutdown.
10. All runtime modules must be rerun/re-enable safe.
11. RESET TRIAL must restore deterministic trial state and clear transient outputs.
12. Experimenter UI is primary; diagnostics are secondary and hidden/collapsed.
13. Every release is built from this repo and is a direct-import Omniverse ZIP.
14. A failed automated test or failed Omniverse acceptance test blocks release tagging.
15. Scientific changes require researcher/professor approval, not agent discretion.

## Multi-agent governance rules

16. The researcher normally communicates feature/design changes only to the Orchestrator.
17. Non-trivial work must use a task manifest under `docs/tasks/active/`.
18. Research Agent proposes designs but does not edit production code.
19. Implementation Agent writes production code but does not self-approve QA.
20. QA Agent tests independently and does not repair production code.
21. QA may issue PASS only when all required runtime tests actually executed and passed.
22. QA failure evidence must be preserved; fixes require a new QA cycle.
23. The Orchestrator owns design approval, failure routing, and researcher handoff.
24. No specialist may change researcher-controlled requirements or acceptance criteria on its own.
25. QA PASS permits a release candidate for researcher testing, not a validated Git tag.
26. Only researcher acceptance permits validated release tagging.

## Current runtime ownership

While the extension is enabled, do **not** run legacy Script Editor versions of:

- traffic controller;
- perception controller;
- scenario editor/manager;
- ego automation controller.

Development scripts under `development/` are scene/cockpit/camera authoring utilities,
not normal experiment runtime components.
