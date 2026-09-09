# UI Guidelines

## Default: Experimenter View

The normal participant-running UI should expose only controls needed to execute the
study reliably:

- Participant ID
- Session ID
- Trial number
- Scenario selection
- Condition selection
- START TRIAL
- RESET TRIAL
- NEXT TRIAL
- ABORT
- compact trial/logging status

Do not make researchers operate internal development steps such as validate/apply/run
separately during data collection.

## Developer / Setup controls

Detailed controls should be collapsed or placed in a developer mode:

- scenario editor;
- condition editor;
- HMI preview;
- perception diagnostics;
- ego/controller tuning;
- raw USD paths;
- event-scheduler diagnostics;
- logger diagnostics.

## Design rule

Every new visible control must answer: "Does the experimenter need this while running a
participant?" If not, keep it out of the default view.
