# Experiment Data Model

## Scenario

Schema: `llm_pda_scenario_v2`

Owns:

- ego target state / automation configuration;
- traffic placement and speed;
- hazard/event definitions;
- TOR trigger;
- trial-end trigger.

Scenario must not own warning/HMI condition semantics.

## Condition

Schema: `llm_pda_condition_v1`

Owns:

- condition ID/label/description;
- arbitrary experimental factor tags;
- warning enabled/disabled;
- fixed message baseline;
- visual/audio/tactile configuration;
- decision-provider ID;
- independent authorization for delivery and message personalization;
- future study-specific extensions.

## WarningPlan

Schema: `llm_pda_warning_plan_v1`

Generated at warning/TOR time from the selected Condition plus optional decision
provider output. It records provenance and contains the exact message/modalities to be
executed by HMI.

## Logging principle

Record both the selected Condition snapshot and the actual WarningPlan/HMI execution
result. Analysis must be able to distinguish nominal assignment from what was actually
delivered.
