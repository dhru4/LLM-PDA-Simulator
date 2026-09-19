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

## Experiment configuration

Schema: `llm_pda_experiment_configuration_v1` (version `1`)

This user-facing JSON envelope persists the fixed-scene researcher panel draft
without merging the Scenario and Condition domains. Its exact root keys are:

- `schema`, `version`, `simulator_version` and `fixed_scene`;
- `scenario`, using `llm_pda_researcher_scenario_controls_v1`; and
- `condition`, containing the selected modality booleans, exact Condition ID
  and complete normalized installed saved-Condition snapshot.

The Scenario-controls payload contains `random_seed` provenance, the five
exposed ego values, all six fixed traffic records, hazard, TOR and trial-end
controls. The current compatibility runtime does not draw from
`random_seed`; it is preserved for auditability and future reproducibility,
not advertised as current randomization behavior.

Participant/session/trial identity, log destinations, runtime state, monitor
values, HMI/event transients, callbacks and internal controller values are not
configuration. Loading validates the whole envelope and exact installed
Condition snapshot before changing any draft control. It materializes a
Scenario only through the fixed-scene researcher mapper and does not apply the
draft to the world; START remains the application boundary.

Configuration JSON is UTF-8 without BOM, sorted, two-space indented and ends
with one newline. Missing or unknown keys, duplicate keys, unsupported
versions/scenes/modalities, invalid types/ranges, non-finite numbers, actor-set
changes and Condition drift fail closed. There is no silent migration or
Condition substitution.

## WarningPlan

Schema: `llm_pda_warning_plan_v1`

Generated at warning/TOR time from the selected Condition plus optional decision
provider output. It records provenance and contains the exact message/modalities to be
executed by HMI.

## Logging principle

Record both the selected Condition snapshot and the actual WarningPlan/HMI execution
result. Analysis must be able to distinguish nominal assignment from what was actually
delivered.
