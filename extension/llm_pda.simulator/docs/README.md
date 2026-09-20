# LLM-PDA Driving Simulator - Milestone 8

Version: 0.8.0

## Purpose

M8 separates **driving scenarios** from **experimental conditions** so the
simulator can support many different studies without hard-coding warning logic
into each scenario.

A Scenario defines what happens in the driving world:

- ego starting state and automation;
- traffic arrangement and speed;
- hazard events;
- TOR trigger;
- trial end.

A Condition defines how the experimental manipulation is delivered:

- warning on/off;
- fixed message;
- visual, auditory and tactile modality settings;
- modality intensity/duration parameters;
- arbitrary factor tags;
- decision-provider ID;
- whether a future provider may personalize delivery and/or message content.

The same scenario can therefore be run under many conditions without
duplicating traffic or event definitions.

## M8 architecture

    Scenario Manager -------------------+
                                         |
    Perception / Live State              |
                 |                       |
                 +--> Condition Manager -+
                          |
                          +--> Warning Decision Manager
                                  |
                                  +--> WarningPlan
                                          |
                                          +--> HMI Manager
                                                |- Visual text
                                                |- Auditory tone
                                                `- Tactile adapter

The HMI layer no longer decides *what* to present. It only executes a
standardized WarningPlan.

## Future-provider interface

M8 ships with a fixed decision policy. A later module can register a provider
such as an LLM, RAG system, rules engine, or personalization model. Conditions
already include two independent scopes:

- Provider controls delivery
- Provider controls message

This supports experiments that independently manipulate message
personalization and modality/intensity personalization.

If personalization is enabled before the requested provider is actually
registered, M8 blocks the trial rather than silently falling back to a
different warning.

## Condition files

Condition files are stored at:

    C:\Users\<username>\LLM_PDA_Simulator_Data\conditions\

M8 includes:

- `no_warning_control`
- `fixed_visual_audio`
- `fixed_visual_only`
- `fixed_audio_only`
- `tactile_adapter_example`

Example condition structure:

```json
{
  "condition_id": "fixed_visual_audio",
  "factors": {
    "delivery": "visual_audio",
    "message": "fixed"
  },
  "decision": {
    "provider_id": "fixed",
    "personalize_delivery": false,
    "personalize_message": false
  },
  "warning": {
    "enabled": true,
    "message": {
      "enabled": true,
      "text": "TAKE OVER NOW"
    },
    "modalities": {
      "visual_text": {
        "enabled": true,
        "duration_s": 4.0
      },
      "auditory_tone": {
        "enabled": true,
        "frequency_hz": 1000.0,
        "duration_ms": 500,
        "intensity": 1.0
      },
      "tactile": {
        "enabled": false,
        "intensity": 1.0,
        "duration_ms": 500,
        "pattern": "single"
      }
    }
  }
}
```

## Reproducibility rule

START TRIAL loads the selected Condition from its saved JSON file. This avoids
running a trial under an unsaved/accidentally edited condition. Use Condition
Configuration -> SAVE CONDITION after editing.

The event log records both:

- the complete condition snapshot used for the trial;
- the exact WarningPlan generated at TOR and the HMI execution result.

So later analysis can verify what was *actually* delivered, not merely the
nominal condition label.

## Backward compatibility

Old M7 scenarios may still contain an `hmi` block. M8 intentionally ignores
that block. Warning behavior comes only from the separately selected Condition.
This prevents a scenario from carrying a hidden experimental manipulation.

Old traffic/perception/scenario Script Editor controllers must still not be run
while the extension is active.

## First validation test

1. Disable M7 and import `llm_pda.simulator-0.8.0.zip`.
2. Open the normal saved simulator scene.
3. Scenario: `m8_condition_demo` -> LOAD.
4. Condition: `fixed_visual_audio` -> LOAD.
5. Expand Condition Configuration and press PREVIEW CONDITION.
6. Verify the visual warning and beep.
7. Press START TRIAL and verify the same warning occurs at TOR.
8. After completion, leave the scenario unchanged.
9. Change Condition to `no_warning_control` -> LOAD.
10. START TRIAL again. The hazard and TOR should be the same, automation should
    still release, but no warning HMI should appear.

That A/B test validates that scenario behavior and condition behavior are now
independent.

## Reset behavior

RESET TRIAL remains deterministic and keeps the same trial number and active
condition. It resets ego, traffic, perception history, event scheduler, state
machine, decision-plan history and active HMI outputs.

## Tactile status

Tactile configuration remains fully represented in Conditions and WarningPlans,
but physical tactor actuation still requires the future hardware adapter.

## Researcher external LLM integration

The single researcher panel supports existing `llm_pda_experiment_configuration_v1` files and additive v2
files that persist external enablement, endpoint/model timing settings, exact registry-selected Condition
context, and the existing independent message/delivery authorization scopes. Credentials remain outside saved
configuration.

The collapsed **External LLM / AI Integration** section separates enablement, **Data sent to LLM**, and
**LLM Role / Warning Authorization**. **Test Connection** performs a no-network configuration, secret, and
worker readiness preflight; Ready explicitly means the endpoint is first contacted on an authorized TOR.
