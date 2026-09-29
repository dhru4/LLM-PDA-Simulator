# UI Guidelines

## Default: Researcher Control Panel

The normal UI is one compact panel for the fixed saved driving scene. It exposes only
the existing controls needed to configure and execute a trial:

- Participant ID
- Session ID
- Trial number
- Load Configuration, Save and Save As actions backed by one native Kit file
  picker, with a read-only associated-file status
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

Load replaces the complete simulator-behavior draft only after full validation;
it never replaces participant, session or trial identity and never applies or
resets a live trial. Save writes only the already associated configuration.
Save As exclusively creates a new local JSON file and never overwrites an
existing name. There is no editable path field or custom file browser.

Warning selectors may resolve only to the installed no-warning, Visual, Audio,
Visual + Audio or Tactile saved Condition. Unsupported combinations and missing,
malformed, invalid or mismatched files block START without fallback or file writes.

## Developer / Setup controls

These platform capabilities remain programmatic and are not constructed in the normal
researcher window:

- study source/bundle resolution and deployment inspection;
- separate Scenario and Condition authoring editors;
- HMI preview and warning-parameter editing;
- study-specific provider prompts/rules, manual profile assignment, and
  experimental-factor editing;
- controller gains, raw paths and developer diagnostics.

## Design rule

Every new visible control must answer: "Does the experimenter need this while running a
participant?" If not, keep it out of the default view.

## External LLM controls

The optional external integration stays in one collapsed section. It keeps three authorities visibly
separate:

- operational enable/disable and connection bounds;
- registry-derived fields the external system may read;
- existing Condition scopes that authorize message and/or modality influence.

Operational enablement never grants a Condition scope. New external configurations with no selected
warning-authorization scope are incomplete, and the no-network readiness action says that the endpoint is
contacted only at the first authorized TOR. Credentials, credential references, headers, provider/connector
implementation IDs, and raw transport bodies are never researcher-panel fields.
