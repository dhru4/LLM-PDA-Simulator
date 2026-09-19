# UI Guidelines

## Default: Researcher Control Panel

The normal UI is one compact panel for the fixed saved driving scene. It exposes only
the existing controls needed to configure and execute a trial:

- Participant ID
- Session ID
- Trial number
- read-only live trial, perception, HMI/backend and logging status
- ego Start Z, lane, automated speed, start-automated and lane-hold settings
- enabled/lane/front-or-rear/Gap-TTC-Z/speed settings for the six saved traffic actors
- existing hazard, TOR, automation-release and after-TOR trial-end settings
- Visual, Audio and Tactile selectors resolved to exact installed saved Conditions
- START TRIAL, RESET TRIAL and ABORT / STOP

Do not make researchers operate internal development steps such as validate/apply/run
separately during data collection. Do not expose scene selection, traffic density,
traffic spawning, add/remove actor, or Scenario/Condition authoring in this panel.

Editable controls are a draft sampled by START. RESET after preparation always reuses
the applied immutable Scenario and Condition snapshots. The panel must make that
distinction visible and must show `front_gap_m` as gap/distance, never time headway.

Warning selectors may resolve only to the installed no-warning, Visual, Audio,
Visual + Audio or Tactile saved Condition. Unsupported combinations and missing,
malformed, invalid or mismatched files block START without fallback or file writes.

## Developer / Setup controls

These platform capabilities remain programmatic and are not constructed in the normal
researcher window:

- study source/bundle resolution and deployment inspection;
- Scenario and Condition load/save editors;
- HMI preview and warning-parameter editing;
- provider/personalization and experimental-factor editing;
- controller gains, raw paths and developer diagnostics.

## Design rule

Every new visible control must answer: "Does the experimenter need this while running a
participant?" If not, keep it out of the default view.
