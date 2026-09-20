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

## External LLM context extension

The top-level Condition schema remains `llm_pda_condition_v1`. For an explicitly configured external
decision provider, selected disclosure is stored only under
`extensions["llm_pda.external_context_v1"]` using schema `llm_pda_external_context_v1` and a non-empty list of
exact `{source_id, fields}` entries. Source IDs and fields are unique, explicitly allowlisted, and sorted for
canonical digesting. Unrelated extensions and legacy fixed Conditions retain their existing semantics.

Endpoint, model, timeout, request interval, byte limits, and opaque credential reference belong to separate
operator configuration schema `llm_pda_llm_provider_config_v1`; credential values never belong to experiment
configuration. External requests use `llm_pda_llm_request_v1`; accepted remote responses use exact
`llm_pda_llm_response_v1`; and only typed proposals may enter WarningDecisionManager.
