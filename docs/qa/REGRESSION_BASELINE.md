# Validated Regression Baseline

## Baseline

**Version:** v0.8.0 / Milestone 8  
**Primary scene:** `scenes/highway_v4_physics.usda`  
**Ego prim:** `/World/WizardVehicle1/Vehicle`

This file records behavior that future tasks must preserve unless the researcher explicitly approves a
breaking change.

## Architecture baseline

- Ego remains the PhysX vehicle.
- Surrounding traffic remains deterministic and kinematic.
- Perception is read-only.
- Scenario and Condition remain independent.
- WarningDecisionManager/provider logic determines a standardized `WarningPlan`.
- HMI executes the `WarningPlan` rather than selecting the experimental condition.
- Logger records actual trial behavior.
- Legacy Script Editor runtime controllers are not run together with the extension.

## Runtime regression baseline

For affected areas, confirm at minimum:

1. extension imports/enables without duplicate window/callback creation;
2. validated scene opens and connects to expected prims;
3. START TRIAL resets and starts deterministically;
4. ego automation holds its intended behavior before takeover;
5. manual control/takeover remains available as designed;
6. deterministic traffic and scheduled events execute;
7. perception/TTC remains read-only and correctly observes world state;
8. TOR/event timing remains deterministic;
9. selected Condition produces its intended HMI behavior or control/no-warning behavior;
10. RESET TRIAL restores deterministic state and clears transient HMI/event/perception state;
11. experiment logging finalizes complete/reset/abort runs without overwriting participant data;
12. disabling/re-enabling leaves no active stale callbacks/subscriptions/controllers.

## Baseline-change rule

A task may intentionally change a baseline item only when:

- the researcher explicitly requests/approves the change;
- the task manifest identifies the item as an intentional breaking/behavioral change;
- Research Agent documents implications;
- Implementation updates relevant docs/tests;
- QA validates the new baseline;
- researcher accepts the result.

After researcher acceptance, update this file to the new validated baseline version.
