# Test Matrix

## Automated / CI

| Area | Required regression |
|---|---|
| Syntax | All extension Python compiles without importing Omniverse |
| Versioning | `VERSION` equals `extension.toml` package version |
| Scenarios | JSON parses; old schema normalization does not silently enable events |
| Conditions | JSON parses and validates under fixed provider |
| WarningPlan | Fixed provenance and provider-scope isolation |
| TTC/event timing | TOR and after-event timing deterministic |
| State machine | READY -> AUTO -> HAZARD -> TOR -> MANUAL -> COMPLETE |
| USD interface | Required prim names/paths present in saved USDA |
| Packaging | ZIP root contains `config/extension.toml` and Python module |

## Manual Omniverse acceptance

Automated tests do not replace runtime acceptance. For each release verify at minimum:

1. extension imports/enables with no duplicate window/callback;
2. saved scene opens and connects;
3. START TRIAL resets and runs deterministically;
4. ego automation holds intended lane/speed;
5. traffic/events/TTC work;
6. TOR releases automation;
7. selected Condition produces the correct HMI (or none);
8. RESET TRIAL is deterministic;
9. logger safely finalizes complete/reset/abort runs;
10. disabling/re-enabling the extension leaves no active old callbacks.
