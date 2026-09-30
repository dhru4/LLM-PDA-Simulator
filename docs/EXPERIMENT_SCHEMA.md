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

Loading a v1 file associates that file with the draft. Save retains v1 when
external controls remain untouched; Save As creates a separate v1 file without
changing the source. Choosing external settings, disclosure fields, or warning
authorization explicitly creates v2. Loading v2 and saving it retains v2 even
when its external enable flag is off.

## WarningPlan

Schema: `llm_pda_warning_plan_v1`

Generated during explicit pretrial warning preparation from the selected Condition plus optional decision
provider output. A validated canonical copy is frozen with source digests and a preparation generation;
TOR later executes a fresh copy through HMI. Execution time is logged separately from preparation time.

An explicitly loaded `llm_pda_warning_stimulus_library_v1` can also resolve
caller-supplied message and delivery IDs into a fresh WarningPlan v1. That
standalone API preserves the base plan's unrelated identity/provenance and adds
library ID/version/digest, both selected IDs and independent selection sources.
Approved audio is an additive `approved_audio` modality naming one hashed,
packaged PCM WAV; the resolved plan disables legacy generated tone playback.
Development fixed and external provider v1 routing do not call this resolver. Saved
Scenario and Condition schemas and semantics remain unchanged. See
`docs/WARNING_STIMULI.md`.

An opt-in `llm_pda_research_selection_binding_v1` now binds approved catalog
IDs and a frozen library to one prepared trial. Its distinct
`llm_pda_llm_research_request_v1` and `llm_pda_llm_research_response_v1`
contracts select IDs only; the Kit thread resolves them into this WarningPlan
before START. The legacy external v1 development contract remains unchanged.
The selected-only `llm_pda_research_disclosure_v1` event is locally committed
to a unique provisional participant event file before research transport submission. START adopts that file
without truncating the disclosure. See `docs/EXTERNAL_LLM_PIPELINE.md`.

`StudyService.prepare_warning(...)` initiates preparation while the timeline is stopped. Its status is
`NOT_PREPARED`, `PREPARING`, `PREPARED`, `FAILED`, or `STALE`. A changed Condition, Scenario, profile,
binding/library, captured preparation context, or provider policy invalidates the artifact. Fixed and
disabled plans use the same freeze and TOR execution boundary without opening a pretrial event file.

Warning execution mode is an operator runtime choice, independent of the saved Scenario and Condition schemas:
`PREPARED` (default) or explicitly selected `LIVE_EXTERNAL`. In prepared mode START seals revision 0 after
current-input validation. A running research trial may optionally request selected-traffic reevaluation using
the existing Condition authorization scopes and binding. Its exact typed response is `keep` or `replace` with
approved stimulus IDs. A valid replacement becomes a new immutable revision before TOR; otherwise the last
valid revision remains. TOR executes the frozen current revision and logs its digest and actual HMI backend
outcome. The update request is not a Scenario event and adds no fixed timing, study assignment, or wording.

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

## Researcher experiment configuration

`llm_pda_experiment_configuration_v1` remains supported exactly for the fixed saved-Condition workflow.
`llm_pda_experiment_configuration_v2` is additive and persists the researcher-visible external enable flag,
endpoint, model/deployment name, timeout, minimum request interval, the exact namespaced Condition selection,
and the two existing Condition warning-authorization booleans. On load, the runtime Condition is materialized
from the installed saved Condition plus those Condition-owned fields.

V2 does not persist credential values or references, authorization headers, connector/provider implementation
IDs, configuration/selection digests, runtime epochs/tokens, or participant/session identifiers. Enabling the
external pipeline without selecting at least one warning-authorization scope is invalid rather than receiving
a scientific default.

## Pretrial preparation context

The optional `llm_pda_personalization_context_v1` is an operator-assigned category object,
independent of participant/session identity. Assign it after preparing a trial with
`StudyService.load_personalization_context(mapping)`, or pass `personalization_context`
to the ScenarioManager preparation seam. Assignment is rejected during an active trial.
Every fresh preparation clears the prior profile; RESET and rerun of the same prepared
trial retain its frozen identity. A profile is not required for fixed trials.

The exact required keys are `schema` and `profile_category_id`. Optional keys are
`visual_availability`, `auditory_availability`, `preferred_modality`,
`workload_category`, `driving_familiarity`, `automation_familiarity`, and
`personalization_rule_version`. Category and rule IDs are 1–64 ASCII characters,
start with a letter, and then use only letters, digits, underscore, period, or dash.
The profile category must describe a group, never a person. Availability values are
`available`, `limited`, `unavailable`, `unspecified`; modality values are `visual`,
`auditory`, `tactile`, `none`, `unspecified`; workload values are `low`, `medium`,
`high`, `unspecified`; familiarity values are `none`, `basic`, `experienced`,
`unspecified`. These are assigned labels without simulator decision semantics. Missing
optional keys stay missing; `unspecified` is an explicit value. Extra keys, free text,
nested values, and identity keys are rejected.

The simulator also projects `llm_pda_scenario_preparation_v1` from the validated loaded
Scenario. It contains the scenario schema, SHA-256 of the full normalized Scenario,
the random seed when it is an integer, and bounded summaries of enabled traffic speed change events:
approved target, trigger type/value, and target speed. A scenario name appears only if
it meets the same safe token rule. Unsafe names remain in the local Scenario but are
unavailable from the external preparation source. No arbitrary event text, Condition,
or TOR measurements enter the projection.

Both preparation objects are copied and frozen. Their digest is SHA-256 of canonical
UTF-8 JSON over the exact versioned values, with sorted keys and compact separators.
The trial event file stores a separate `personalization_context` and
`scenario_preparation` audit object, each with `digest` and exact `values` used. The
local participant/session metadata remains separate. Neither ID is copied into a
preparation object or automatically sent externally. Future changes in category meaning
require a new context/source version rather than reinterpretation of old trials.
