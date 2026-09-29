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

## Researcher control panel

The normal extension window is one fixed-scene researcher panel. It provides:

- participant, session and directly editable trial identifiers;
- a compact read-only live monitor;
- existing ego settings and controls for the six saved traffic actors;
- the existing hazard, TOR and after-TOR trial-end settings;
- Visual, Audio and Tactile selectors backed only by saved Conditions; and
- Load Configuration, Save and Save As through the native Kit file picker; and
- START TRIAL, RESET TRIAL and ABORT / STOP.

Editable values are a draft. START samples that draft and prepares the trial.
RESET reuses the already-applied Scenario and Condition, so edits made during a
trial do not alter the live world. The fixed scene remains
`highway_v4_physics.usda`; the panel does not select scenes or create traffic.

### Reusable experiment configurations

The three configuration actions persist a versioned JSON envelope in the local
simulator configuration folder. The v1 envelope retains separate Scenario controls and an
exact installed Condition snapshot. It includes all six fixed traffic actors,
ego, hazard, TOR, trial-end controls and the Scenario `random_seed` provenance.
Participant/session/trial identity and runtime/log/HMI state are deliberately
excluded.

With external controls selected, the additive v2 envelope also stores operational
endpoint/model timing settings, exact selected data fields, and the existing
Condition warning-authorization scopes. Credentials and profile values remain
outside configuration files. Loading and saving a v1 file keeps v1 when external
controls are untouched; v1 Save As preserves the loaded source. A loaded v2 file
retains v2 on Save or Save As even when external enablement is off.

Load and Save As use one reusable native file picker; the associated path is
read-only in the panel. A successful Load changes only the draft and becomes
active on the next START. Save writes the currently associated file. Save As
appends `.json` when needed and refuses to overwrite an existing file, so
load -> edit -> Save As leaves the loaded source unchanged. Invalid,
unsupported, malformed or Condition-drifted files fail before any draft value
or association changes.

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

## Decision-provider interface

Fixed Conditions retain the synchronous decision policy. The optional external
LLM provider uses an explicitly selected, bounded request at TOR; no RAG system
is integrated. Conditions include two independent scopes:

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

START TRIAL resolves the three modality selectors to exactly one installed saved
Condition JSON file and verifies its ID, fixed-provider policy, warning state,
modality signature and warning parameters. The supported selections are none,
Visual, Audio, Visual + Audio and Tactile. Visual + Tactile, Audio + Tactile and
all three are blocked because no approved saved Condition represents them.
Missing, malformed, invalid or mismatched files also block START. The panel does
not create, edit, overwrite or silently substitute a Condition.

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

1. Import `llm_pda.simulator-0.8.0.zip` and open
   `scenes/highway_v4_physics.usda`.
2. Enter Participant ID, Session ID and Trial number.
3. Leave Visual, Audio and Tactile off, then press START TRIAL.
4. Verify the resolved saved Condition is `no_warning_control`; hazard and TOR
   behavior still run and no warning modality is presented.
5. ABORT / STOP, enable Visual and Audio, and press START TRIAL again.
6. Verify the resolved saved Condition is `fixed_visual_audio` and the visual
   warning and audio request occur at TOR.
7. Compare the live monitor and saved logs with the actual HMI/backend result.

This A/B test validates that Scenario behavior and saved-Condition behavior
remain independent.

## Reset behavior

RESET TRIAL remains deterministic and keeps the same trial number and active
condition. It resets ego, traffic, perception history, event scheduler, state
machine, decision-plan history and active HMI outputs. Draft control changes are
not applied by RESET after a trial has been prepared; press START TRIAL to apply
the next draft.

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
