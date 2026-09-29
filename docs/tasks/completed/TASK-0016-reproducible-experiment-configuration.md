# TASK-0016 - Reproducible Experiment Configuration System

**Status:** USER_ACCEPTED
**Created:** 2026-09-19  
**Owner:** Orchestrator  
**Baseline version:** accepted Task 15 branch commit `e05d3e72acc33318dba1b81f0978cc27b1430031`; validated baseline rules remain applicable

## 1. Researcher request

Extend the Task 15 researcher control panel with a simple **Load Configuration**, **Save**, and **Save As**
workflow. Use a native Omniverse/Kit file browser or picker rather than requiring an exact typed path. A
loaded configuration must repopulate the current control-panel values, and the researcher must be able to
load, modify, and save it under a new name. The clear, versioned user-facing configuration (for example,
JSON) must contain all researcher-controlled trial settings required to reproduce a run: each fixed traffic
vehicle's enabled state and supported parameters, ego settings, takeover-event/hazard/TOR settings, warning
modalities, and every deterministic/randomization value such as seeds that affects reproducibility. Loading
must validate the file and report understandable missing, invalid, or unsupported values. Internally,
Scenario and Condition must remain separate. Do not change PhysX ownership, perception, the
WarningDecisionManager -> WarningPlan -> HMI flow, logging, reset behavior, or scientific/runtime semantics,
and do not reintroduce Study Studio, bundle, or manual scenario-name workflow into the primary UI. Inspect
Task 15 and existing serialization/loading code and propose the smallest compatible design before production
changes.

## 2. Purpose / user value

Allow a researcher to capture, reopen, modify, and fork the exact researcher-controlled setup used for a
trial without exposing internal authoring abstractions or relying on error-prone manual path/name entry.

## 3. Classification and scope

**task_class:** `CLASS_B`  
**classification_rationale:** No independently verified exact ACTIVE CLASS A pattern has been established.
The task adds a new versioned aggregate configuration boundary and native Kit file-picker lifecycle to the
accepted Task 15 UI while preserving existing runtime architecture; repository and current Kit API research
are required before design approval.  
**allow_list_pattern_id:** `N/A`  
**allow_list_pattern_version:** `N/A`  
**affected_domains:** researcher UI, configuration serialization/validation, UI model hydration, native Kit
file picker lifecycle, deterministic trial setup, tests, documentation, runtime acceptance  
**protected_domains:** Scenario/Condition semantics and schemas, fixed scene and USD paths, deterministic
kinematic traffic, PhysX ego ownership, read-only perception, event/TOR semantics,
WarningDecisionManager/WarningPlan/HMI, logging/data integrity, reset/shutdown/re-enable behavior, participant
wording, Task 15 removal of Study Studio/bundle/manual scenario-name workflow  
**expected_file_scope:** new
`extension/llm_pda.simulator/llm_pda_simulator/experiment_configuration.py`; narrow changes to
`researcher_control.py`, `scenario_editor.py`, and `config/extension.toml`; new
`tests/test_experiment_configuration.py`; focused updates to `tests/test_researcher_control.py`;
documentation updates limited to `docs/EXPERIMENT_SCHEMA.md`, `docs/UI_GUIDELINES.md`, and
`extension/llm_pda.simulator/docs/README.md`; this manifest, the Orchestrator-owned
`docs/qa/pre_qa_anchors/TASK-0016-v1.json`, Pre-QA readiness evidence, and QA-only evidence/probes. No other
production/runtime/schema/Condition/scene/harness edits are approved.  
**known_pattern_reused:** `None`

### In scope

- Load Configuration, Save, and Save As actions in the accepted Task 15 researcher control panel.
- A native Omniverse/Kit file picker for selecting load and save destinations.
- A clear versioned aggregate configuration file that preserves internal Scenario and Condition separation.
- Complete capture and restoration of all researcher-editable Task 15 trial controls and any effective
  determinism/randomization inputs.
- Validation with actionable researcher-facing errors and fail-closed handling of unsupported content.
- Load -> edit -> Save As workflow without changing the loaded source file until an explicit Save.
- Deterministic pure-Python tests plus independent Kit/Omniverse UI and runtime QA.

### Out of scope

- Study Studio, bundle authoring/loading, manual scenario-name entry, scene selection, traffic spawning, or
  traffic-density controls in the primary UI.
- New study factors, thresholds, event behavior, warning content/intensity, conditions, randomization rules,
  or participant-facing wording.
- Changes to Scenario/Condition schema semantics or runtime ownership/physics/perception/logging/reset flows.
- Automatic migration of unknown future formats or silent fallback/substitution for invalid values.

## 4. Protected baseline behavior

- The accepted Task 15 single-panel workflow and its fixed six scene traffic actors remain the UI baseline.
- Scenario continues to own physical world, ego, traffic, hazards/TOR, and trial-end configuration.
- Condition continues to own warning/HMI manipulation; a combined file is only a user-facing persistence
  envelope and must be separated before existing runtime APIs are called.
- Traffic remains deterministic and kinematic; ego remains the PhysX vehicle at
  `/World/WizardVehicle1/Vehicle`; perception remains read-only.
- WarningDecisionManager creates WarningPlan and HMI executes it; saved/loaded configuration cannot bypass
  or synthesize new warning semantics.
- Logging records actual behavior and never overwrites participant data.
- START, RESET, ABORT/STOP, shutdown, reload, and re-enable retain existing deterministic lifecycle and
  single-subscription/owner behavior.
- Existing scenario/condition JSON semantics, scene file, stable prim paths, participant wording, and saved
  Condition files remain unchanged unless a later researcher-approved design explicitly says otherwise.

## 5. Researcher-controlled decisions

None presently identified. Research must not invent a new seed, randomization behavior, naming policy,
overwrite policy, experimental factor, warning signature, or safety-relevant setting. Any required choice
that cannot be derived from the accepted Task 15 behavior or authoritative Kit API must be returned to the
Orchestrator.

## 6. Acceptance criteria

- [x] AC-1 The primary researcher panel exposes **Load Configuration**, **Save**, and **Save As** without
  restoring Study Studio, bundle, scene-name, Scenario editor, or Condition editor workflow.
- [x] AC-2 Load and Save As use a native supported Omniverse/Kit file picker; the picker is single-instance,
  closes/cancels safely, and leaves no callbacks or stale UI objects after shutdown/re-enable.
- [x] AC-3 A successfully loaded supported file atomically repopulates every current researcher-controlled
  panel value: participant/session/trial fields only if they are scientifically intended configuration,
  ego, all six traffic vehicles, hazard/TOR/trial-end, warning modalities, and every effective deterministic
  or randomization input identified by Research.
- [x] AC-4 The versioned JSON persistence envelope retains an explicit Scenario payload and Condition
  selection/snapshot boundary; loading feeds existing Task 15 Scenario mapping and exact saved-Condition
  resolution/verification rather than collapsing or changing internal semantics.
- [x] AC-5 Save writes the current validated panel state to the currently associated configuration path;
  Save As chooses a new path; load -> modify -> Save As creates a distinct configuration and does not modify
  the loaded source before an explicit Save to that source.
- [x] AC-6 Missing files, malformed JSON, unsupported schema/version, missing/unknown keys, invalid types or
  ranges, unsupported traffic actors/modalities/Condition signatures, and I/O errors fail closed and produce
  understandable researcher-facing errors without partially mutating the current panel.
- [x] AC-7 Saved output is deterministic/canonical enough for reproducibility review and contains no runtime
  transient state, secrets, logger output paths, stale callbacks, or internal objects.
- [x] AC-8 PhysX ownership, traffic/perception behavior, event/TOR semantics,
  WarningDecisionManager -> WarningPlan -> HMI, logging, reset/shutdown/re-enable behavior, fixed scene, USD
  paths, Scenario/Condition schemas, and Task 15 supported trial behavior remain regression-clean.
- [x] AC-9 Required offline validation and task-specific real Omniverse UI/runtime, feature, regression, and
  edge/adversarial tests execute and pass before researcher handoff; no required runtime test is
  `NOT_EXECUTED`.

### Frozen Pre-QA obligations

**pre_qa_schema:** `llm_pda_pre_qa_v1`  
**pre_qa_obligations_frozen:** YES  
**pre_qa_freeze_authority:** Orchestrator TASK-0016-R1 design freeze approved by researcher 2026-09-19  
**pre_qa_task_revision:** `TASK-0016-R1`  
**pre_qa_source_commit:** `e05d3e72acc33318dba1b81f0978cc27b1430031`  
**pre_qa_researcher_approval_reference:** `TASK-0016-RESEARCHER-APPROVAL-2026-09-19`  
**pre_qa_obligation_digest:** `f6cf17d6a94e665d99fa49035d175f590c4de24d2b53812addd2fd8a18278921`

Approved read-only anchor path: `docs/qa/pre_qa_anchors/TASK-0016-v1.json`  
Expected canonical anchor SHA-256: `e62f9d90b1f9a92babfe03ab1debd5d44ac238c6da7b45b61c39790c0cbf1e4e`;
retained independently by the Orchestrator and supplied directly in Implementation/QA handoffs. It must
never be defaulted from candidate-controlled files. Implementation must not edit/recreate the anchor,
frozen obligations, or protected paths.

```json
{"obligations":[{"description":"Pure versioned experiment configuration module exists","required":true,"requirement_id":"PREQA-001","target":"extension/llm_pda.simulator/llm_pda_simulator/experiment_configuration.py","verification_type":"file_exists"},{"description":"Complete researcher-control and seed round-trip test exists","required":true,"requirement_id":"PREQA-002","target":"tests/test_experiment_configuration.py#test_round_trip_preserves_every_researcher_control_and_seed","verification_type":"test_exists"},{"description":"Native picker action and shutdown lifecycle contract test exists","required":true,"requirement_id":"PREQA-003","target":"tests/test_researcher_control.py#test_configuration_actions_native_picker_and_shutdown_contract","verification_type":"test_exists"},{"description":"Versioned configuration validation and persistence tests pass","required":true,"requirement_id":"PREQA-004","target":"tests.test_experiment_configuration","verification_type":"test_passes"},{"description":"Researcher panel mappings, picker lifecycle and hydration tests pass","required":true,"requirement_id":"PREQA-005","target":"tests.test_researcher_control","verification_type":"test_passes"},{"description":"Protected programmatic StudyWorkflow behavior passes","required":true,"requirement_id":"PREQA-006","target":"tests.test_study_workflow","verification_type":"test_passes"},{"description":"StudyService lifecycle facade passes","required":true,"requirement_id":"PREQA-007","target":"tests.test_study_service","verification_type":"test_passes"},{"description":"Scenario normalization and validation passes","required":true,"requirement_id":"PREQA-008","target":"discover:tests/test_scenario_model.py","verification_type":"test_passes"},{"description":"Condition normalization and validation passes","required":true,"requirement_id":"PREQA-009","target":"discover:tests/test_condition_model.py","verification_type":"test_passes"},{"description":"Event scheduling and timing passes","required":true,"requirement_id":"PREQA-010","target":"discover:tests/test_event_scheduler.py","verification_type":"test_passes"},{"description":"Trial state transitions pass","required":true,"requirement_id":"PREQA-011","target":"discover:tests/test_trial_state.py","verification_type":"test_passes"},{"description":"Deterministic traffic provider behavior passes","required":true,"requirement_id":"PREQA-012","target":"tests.test_traffic_provider","verification_type":"test_passes"},{"description":"PhysX ego controller behavior passes","required":true,"requirement_id":"PREQA-013","target":"tests.test_ego_controller","verification_type":"test_passes"},{"description":"Ego authority behavior passes","required":true,"requirement_id":"PREQA-014","target":"tests.test_ego_control_authority","verification_type":"test_passes"},{"description":"WarningPlan decision behavior passes","required":true,"requirement_id":"PREQA-015","target":"discover:tests/test_warning_decision.py","verification_type":"test_passes"},{"description":"Logger non-overwrite and finalization behavior passes","required":true,"requirement_id":"PREQA-016","target":"tests.test_experiment_logger","verification_type":"test_passes"},{"description":"Platform runtime lifecycle passes","required":true,"requirement_id":"PREQA-017","target":"tests.test_platform_runtime","verification_type":"test_passes"},{"description":"World-control boundaries pass","required":true,"requirement_id":"PREQA-018","target":"tests.test_world_control","verification_type":"test_passes"},{"description":"Fixed saved scene remains unchanged","reference":"e05d3e72acc33318dba1b81f0978cc27b1430031","required":true,"requirement_id":"PREQA-019","target":"scenes/highway_v4_physics.usda","verification_type":"path_unchanged"},{"description":"Stable USD interface remains unchanged","reference":"e05d3e72acc33318dba1b81f0978cc27b1430031","required":true,"requirement_id":"PREQA-020","target":"docs/USD_PATHS.md","verification_type":"path_unchanged"},{"description":"Scenario schema semantics remain unchanged","reference":"e05d3e72acc33318dba1b81f0978cc27b1430031","required":true,"requirement_id":"PREQA-021","target":"extension/llm_pda.simulator/llm_pda_simulator/scenario_model.py","verification_type":"path_unchanged"},{"description":"Condition schema semantics remain unchanged","reference":"e05d3e72acc33318dba1b81f0978cc27b1430031","required":true,"requirement_id":"PREQA-022","target":"extension/llm_pda.simulator/llm_pda_simulator/condition_model.py","verification_type":"path_unchanged"},{"description":"ScenarioManager runtime ownership remains unchanged","reference":"e05d3e72acc33318dba1b81f0978cc27b1430031","required":true,"requirement_id":"PREQA-023","target":"extension/llm_pda.simulator/llm_pda_simulator/scenario_manager.py","verification_type":"path_unchanged"},{"description":"StudyService facade remains unchanged","reference":"e05d3e72acc33318dba1b81f0978cc27b1430031","required":true,"requirement_id":"PREQA-024","target":"extension/llm_pda.simulator/llm_pda_simulator/study_service.py","verification_type":"path_unchanged"},{"description":"PlatformRuntime remains unchanged","reference":"e05d3e72acc33318dba1b81f0978cc27b1430031","required":true,"requirement_id":"PREQA-025","target":"extension/llm_pda.simulator/llm_pda_simulator/platform_runtime.py","verification_type":"path_unchanged"},{"description":"Deterministic traffic implementation remains unchanged","reference":"e05d3e72acc33318dba1b81f0978cc27b1430031","required":true,"requirement_id":"PREQA-026","target":"extension/llm_pda.simulator/llm_pda_simulator/traffic_provider.py","verification_type":"path_unchanged"},{"description":"PhysX ego controller remains unchanged","reference":"e05d3e72acc33318dba1b81f0978cc27b1430031","required":true,"requirement_id":"PREQA-027","target":"extension/llm_pda.simulator/llm_pda_simulator/ego_controller.py","verification_type":"path_unchanged"},{"description":"Ego authority remains unchanged","reference":"e05d3e72acc33318dba1b81f0978cc27b1430031","required":true,"requirement_id":"PREQA-028","target":"extension/llm_pda.simulator/llm_pda_simulator/ego_control_authority.py","verification_type":"path_unchanged"},{"description":"Read-only perception remains unchanged","reference":"e05d3e72acc33318dba1b81f0978cc27b1430031","required":true,"requirement_id":"PREQA-029","target":"extension/llm_pda.simulator/llm_pda_simulator/perception.py","verification_type":"path_unchanged"},{"description":"Event scheduler remains unchanged","reference":"e05d3e72acc33318dba1b81f0978cc27b1430031","required":true,"requirement_id":"PREQA-030","target":"extension/llm_pda.simulator/llm_pda_simulator/event_scheduler.py","verification_type":"path_unchanged"},{"description":"Trial state semantics remain unchanged","reference":"e05d3e72acc33318dba1b81f0978cc27b1430031","required":true,"requirement_id":"PREQA-031","target":"extension/llm_pda.simulator/llm_pda_simulator/trial_state.py","verification_type":"path_unchanged"},{"description":"WarningDecisionManager and WarningPlan behavior remain unchanged","reference":"e05d3e72acc33318dba1b81f0978cc27b1430031","required":true,"requirement_id":"PREQA-032","target":"extension/llm_pda.simulator/llm_pda_simulator/warning_decision.py","verification_type":"path_unchanged"},{"description":"HMI executor remains unchanged","reference":"e05d3e72acc33318dba1b81f0978cc27b1430031","required":true,"requirement_id":"PREQA-033","target":"extension/llm_pda.simulator/llm_pda_simulator/hmi.py","verification_type":"path_unchanged"},{"description":"Experiment logger remains unchanged","reference":"e05d3e72acc33318dba1b81f0978cc27b1430031","required":true,"requirement_id":"PREQA-034","target":"extension/llm_pda.simulator/llm_pda_simulator/experiment_logger.py","verification_type":"path_unchanged"},{"description":"Extension single-window ownership remains unchanged","reference":"e05d3e72acc33318dba1b81f0978cc27b1430031","required":true,"requirement_id":"PREQA-035","target":"extension/llm_pda.simulator/llm_pda_simulator/extension.py","verification_type":"path_unchanged"},{"description":"Programmatic StudyWorkflow remains unchanged","reference":"e05d3e72acc33318dba1b81f0978cc27b1430031","required":true,"requirement_id":"PREQA-036","target":"extension/llm_pda.simulator/llm_pda_simulator/study_workflow.py","verification_type":"path_unchanged"},{"description":"Platform contracts remain unchanged","reference":"e05d3e72acc33318dba1b81f0978cc27b1430031","required":true,"requirement_id":"PREQA-037","target":"extension/llm_pda.simulator/llm_pda_simulator/platform_contracts.py","verification_type":"path_unchanged"},{"description":"Existing data directory and installation behavior remain unchanged","reference":"e05d3e72acc33318dba1b81f0978cc27b1430031","required":true,"requirement_id":"PREQA-038","target":"extension/llm_pda.simulator/llm_pda_simulator/paths.py","verification_type":"path_unchanged"},{"description":"No-warning saved Condition remains unchanged","reference":"e05d3e72acc33318dba1b81f0978cc27b1430031","required":true,"requirement_id":"PREQA-039","target":"conditions/no_warning_control.json","verification_type":"path_unchanged"},{"description":"Visual saved Condition remains unchanged","reference":"e05d3e72acc33318dba1b81f0978cc27b1430031","required":true,"requirement_id":"PREQA-040","target":"conditions/fixed_visual_only.json","verification_type":"path_unchanged"},{"description":"Audio saved Condition remains unchanged","reference":"e05d3e72acc33318dba1b81f0978cc27b1430031","required":true,"requirement_id":"PREQA-041","target":"conditions/fixed_audio_only.json","verification_type":"path_unchanged"},{"description":"Visual-plus-audio saved Condition remains unchanged","reference":"e05d3e72acc33318dba1b81f0978cc27b1430031","required":true,"requirement_id":"PREQA-042","target":"conditions/fixed_visual_audio.json","verification_type":"path_unchanged"},{"description":"Tactile saved Condition remains unchanged","reference":"e05d3e72acc33318dba1b81f0978cc27b1430031","required":true,"requirement_id":"PREQA-043","target":"conditions/tactile_adapter_example.json","verification_type":"path_unchanged"},{"description":"QA harness remains unchanged","reference":"e05d3e72acc33318dba1b81f0978cc27b1430031","required":true,"requirement_id":"PREQA-044","target":"tools/qa/qa_harness.py","verification_type":"path_unchanged"},{"description":"Runtime probe launcher remains unchanged","reference":"e05d3e72acc33318dba1b81f0978cc27b1430031","required":true,"requirement_id":"PREQA-045","target":"tools/qa/run_runtime_probe.ps1","verification_type":"path_unchanged"},{"description":"QA harness configuration remains unchanged","reference":"e05d3e72acc33318dba1b81f0978cc27b1430031","required":true,"requirement_id":"PREQA-046","target":"docs/qa/qa_harness_config.json","verification_type":"path_unchanged"},{"description":"Repository memory remains unchanged","reference":"e05d3e72acc33318dba1b81f0978cc27b1430031","required":true,"requirement_id":"PREQA-047","target":"docs/memory/repository_memory_v1.json","verification_type":"path_unchanged"},{"description":"Approved platform architecture task remains unchanged","reference":"e05d3e72acc33318dba1b81f0978cc27b1430031","required":true,"requirement_id":"PREQA-048","target":"docs/tasks/active/TASK-0002-target-modular-platform-architecture.md","verification_type":"path_unchanged"},{"description":"Researcher UI guidance remains present","required":true,"requirement_id":"PREQA-049","target":"docs/UI_GUIDELINES.md","verification_type":"file_exists"},{"description":"Experiment configuration schema documentation remains present","required":true,"requirement_id":"PREQA-050","target":"docs/EXPERIMENT_SCHEMA.md","verification_type":"file_exists"},{"description":"Extension workflow guidance remains present","required":true,"requirement_id":"PREQA-051","target":"extension/llm_pda.simulator/docs/README.md","verification_type":"file_exists"}],"schema":"llm_pda_pre_qa_v1","task_id":"TASK-0016"}
```

## 7. Research / Solution Design

**Research Agent status:** COMPLETE

### Current implementation relevant to task

The accepted Task 15 panel is a thin client over `StudyService`. `ScenarioEditor._read_scenario_draft()`
samples the current models, `map_researcher_scenario()` clones/normalizes its baseline and changes only the
five exposed ego values, the six fixed traffic records and the three named event records, and
`resolve_saved_condition()` maps the Visual/Audio/Tactile signature to one exact installed saved Condition.
Only START applies those draft values. RESET reuses the already-applied immutable Scenario/Condition and a
draft edit never mutates the live trial. This remains the correct runtime boundary for configuration load
and save.

The complete Task 15 editable behavior surface is:

- ego `start_z_m`, `target_lane`, `target_speed_mps`, `automated_on_run` and `lane_hold_enabled`;
- for each exact actor in `TRAFFIC_NAMES`, `enabled`, `lane`, `relation`, `placement_mode`,
  `placement_value` and `speed_mps`;
- hazard enabled/trigger type/value/target/target speed/change rate;
- TOR enabled/trigger type/value/release-automation;
- trial-end enabled/end-after-TOR delay; and
- the three modality booleans, which resolve only to the five installed fixed Conditions.

Participant ID, session ID and trial number are run/log identity, not simulator-behavior configuration.
Persisting them would encourage accidental identity reuse when forking a setup and is unnecessary to
reproduce physical/HMI behavior. They therefore remain in the panel but are deliberately not saved or
changed by Load. Logger destinations, current trial/runtime state, monitor values, current time, event/HMI
transients, applied ownership state and the associated configuration path are also not configuration.

The determinism audit found one Scenario field named `random_seed`, currently inherited as `1001` from
`scenario_model.DEFAULTS`. No Task 15 compatibility-run code consumes that field, and the fixed traffic,
ego, perception and event paths contain no random draw. `DeterministicTrafficProvider` reports seed
`"none"`. The separate programmatic StudyWorkflow can resolve a plan/device seed, and the simulated device
adapter has its own RNG seed, but Task 15 does not construct StudyWorkflow or a device plan; neither is an
effective input to this panel. The aggregate file should nevertheless preserve and validate the Scenario
`random_seed` for provenance and forward auditability, without adding a seed editor or claiming that it
changes current behavior. Hidden ego gains, calibrated steering sign and vehicle length are software
baseline constants, not researcher-controlled values; arbitrary files must not be allowed to change them.

Existing serialization paths do not fit this request. Scenario/Condition JSON are separate authoring
artifacts; the removed `StudyWorkflow` bundle embeds five sources and provenance for a different
programmatic workflow. Reusing either would reintroduce hidden authoring surfaces or permit configuration
files to alter protected values. `paths.CONFIG_DIR` already provides the intended local configuration
directory and is created at extension startup.

### Recommended solution

Add one Omniverse-independent `experiment_configuration.py` persistence/validation module and keep
`ScenarioEditor` as the only Kit-facing adapter. The aggregate file is a user-facing persistence envelope,
not a replacement runtime Scenario or Condition schema. Use this exact v1 shape (illustrative values):

```json
{
  "schema": "llm_pda_experiment_configuration_v1",
  "version": 1,
  "simulator_version": "0.8.0",
  "fixed_scene": "highway_v4_physics.usda",
  "scenario": {
    "schema": "llm_pda_researcher_scenario_controls_v1",
    "random_seed": 1001,
    "ego": {
      "start_z_m": 0.0,
      "target_lane": "center",
      "target_speed_mps": 12.0,
      "automated_on_run": true,
      "lane_hold_enabled": true
    },
    "traffic": {
      "CenterFrontVehicle": {
        "enabled": true,
        "lane": "center",
        "relation": "front",
        "placement_mode": "Gap",
        "placement_value": 19.8,
        "speed_mps": 8.0
      }
    },
    "hazard": {
      "enabled": true,
      "trigger_type": "time",
      "trigger_value": 8.0,
      "target": "CenterFrontVehicle",
      "target_speed_mps": 1.0,
      "rate_mps2": 4.0
    },
    "tor": {
      "enabled": true,
      "trigger_type": "front_ttc_below",
      "trigger_value": 5.0,
      "release_automation": true
    },
    "trial_end": {"enabled": true, "delay_s": 12.0}
  },
  "condition": {
    "condition_id": "no_warning_control",
    "selection": {"visual": false, "audio": false, "tactile": false},
    "snapshot": {"schema": "llm_pda_condition_v1"}
  }
}
```

The real `traffic` object must contain all six exact actors and `snapshot` is the complete normalized,
validated installed Condition, not the abbreviated example above. Root, Scenario-control and selection
objects use exact-key validation: missing or unknown keys fail. JSON decoding must reject duplicate object
keys, non-standard constants (`NaN`, `Infinity`) and non-object roots. Booleans must be actual JSON booleans;
numbers must be finite; `random_seed` must be a non-boolean integer in `0..2**63-1`; enum values must match
the existing allowlists; and all six actors must be present with no extras. Apply the existing runtime
constraints to all stored values, including disabled draft records: non-negative ego/traffic/target speeds,
positive speed-change rate, non-negative Gap, positive and physically closing TTC, non-negative event
triggers, positive trial-end delay, and no enabled same-lane initial overlap. Values outside the current
road warning range remain warnings/valid exactly as today; a disabled hazard target remains a warning, not
an error. This persistence validation is stricter for dormant fields only so an invalid hidden value cannot
be saved and later become active merely by toggling Enabled; it does not change runtime semantics.

Validate the Condition boundary independently from the Scenario boundary. Derive the modality signature,
call the existing `resolve_saved_condition()` for that exact signature, and require the declared ID and
normalized snapshot to equal the currently installed validated saved Condition. An unsupported signature,
missing/edited installed file, fixed-provider/personalization mismatch, or snapshot mismatch fails closed.
The runtime still receives the existing saved Condition through `_resolve_condition_draft()` on START; the
aggregate loader neither authors nor substitutes a Condition.

Expose three compact actions in Trial Setup: **Load Configuration**, **Save**, and **Save As**, plus a
read-only associated-file/status line. There is no editable path field. Load/Save As use one lazily created
native `FilePickerDialog` kept in `self._configuration_picker`; a generic callback consults a current
`load`/`save_as` mode. Reusing one hidden dialog avoids duplicate windows and avoids destroying a Kit window
inside its own button callback. Initialize it at existing `CONFIG_DIR`, restrict/prefer local JSON files,
and prefill the current filename for Save As. Apply/cancel callbacks hide the dialog; editor shutdown hides,
calls `destroy()`, clears the reference/mode, and then performs the existing manager/subscription cleanup.
Load/save callbacks must reject empty names, directories, non-`.json` load selections, and non-local URL
schemes because the persistence implementation is local `pathlib`, not `omni.client` storage.

File-path semantics are explicit:

- successful Load atomically hydrates the draft and associates the selected absolute local path;
- Load failure changes no UI model, `_loaded_scenario`, modality selection or associated path;
- Save with an associated path validates/serializes the current draft and atomically replaces that same
  configuration file; without an association, Save dispatches Save As;
- Save As appends `.json` when absent, rejects a conflicting extension and uses exclusive creation so it
  never silently overwrites an existing file; after success the new file becomes associated; and
- load -> edit -> Save As therefore leaves the loaded source byte-for-byte unchanged. Overwriting an
  existing configuration is possible only through the explicit Save action after that exact path was
  successfully loaded or created by this panel.

Serialization is UTF-8 without BOM, `indent=2`, `sort_keys=True`, `ensure_ascii=False`, `allow_nan=False`,
and one trailing newline. Build and validate the complete envelope before opening a target. Save should
write a same-directory temporary file, flush/fsync where supported, and `os.replace` it for the associated
path; remove only its own temporary file after failure. Save As must use exclusive creation and remove its
own partial new file on write failure. It must never touch Condition files, Scenario examples, participant
logs or a different existing configuration.

For hydration, the pure module returns a fully validated detached draft. Materialize a Scenario only by
calling the existing `map_researcher_scenario()` against normalized built-in Task 15 defaults, then set the
validated `random_seed`; this prevents an aggregate file from injecting hidden gains, steering sign,
vehicle length, unrelated events or HMI data. Snapshot current widget values and `_loaded_scenario`, apply
all model/combo values only after full validation, and restore the snapshot if any setter unexpectedly
fails. Set the associated path only after all hydration succeeds. A loaded configuration is always a draft:
loading while READY/RUNNING does not call `prepare_trial`, invalidate the current manager, reset, run, alter
the world or touch logging. The next START remains the only application point.

Declare `"omni.kit.window.filepicker" = {}` explicitly in `config/extension.toml`; the accepted app happens
to provide it transitively through `omni.kit.uiapp`, but relying on that is not a valid package contract.
Use the documented core constructor/callback API first. If a Kit build rejects optional convenience kwargs,
retry construction with only title/apply/cancel handlers and configure current directory, filename and
extension through methods detected with `hasattr`. If the module or core `FilePickerDialog` API is absent,
report `Native configuration file picker is unavailable in this Kit build` and leave state unchanged. Do
not fall back to a typed path, custom browser or automatic default path.

### Alternatives considered

- Save a full `llm_pda_scenario_v2` plus Condition and apply it directly: rejected because an edited file
  could change hidden ego controller/safety values or inject unrelated events, bypassing the Task 15 mapper.
- Reuse the U2 StudyWorkflow bundle: rejected because it requires Study/LabProfile/SceneManifest sources,
  seed/plan resolution and the removed authoring workflow; it is not the simple fixed-scene panel setup.
- Save only raw widget values or only a Condition ID: rejected because this omits the explicit
  Scenario/Condition boundary, seed provenance and the exact Condition snapshot needed for audit.
- Store participant/session/trial identity: rejected because those values identify a run/log rather than
  configure simulator behavior and would be unsafe defaults when a setup is forked.
- Add a manual path field or a home-grown browser: rejected by the native-picker requirement and Task 15
  minimal-primary-UI rule.
- Construct/destroy a new picker on every click: rejected because it risks duplicate windows and Kit window
  destruction from inside UI callbacks; one reusable owned picker has a simpler auditable lifecycle.
- Silently load older/future/partial formats, coerce strings to numbers, ignore unknown keys, or substitute
  the nearest Condition: rejected because reproducibility must fail closed. A later migration requires a
  separately versioned, reviewed converter.

### Affected modules/files

Recommended exact implementation scope:

- new `extension/llm_pda.simulator/llm_pda_simulator/experiment_configuration.py`: strict v1 envelope,
  extraction/materialization, full validation, canonical JSON, local load and safe save primitives; no
  `omni`, `pxr` or `carb` imports and no runtime ownership;
- `extension/llm_pda.simulator/llm_pda_simulator/researcher_control.py`: add only pure inverse extraction /
  public modality-signature helpers and finite/strict configuration validation seams needed by the new
  module; preserve all Task 15 mappings and saved-Condition behavior;
- `extension/llm_pda.simulator/llm_pda_simulator/scenario_editor.py`: three actions, associated-path label,
  one picker owner, transactional model hydration and save/load callbacks;
- `extension/llm_pda.simulator/config/extension.toml`: explicit file-picker dependency;
- new `tests/test_experiment_configuration.py` and focused updates to
  `tests/test_researcher_control.py` for exact coverage, UI/picker/source contracts and rollback semantics;
- `docs/EXPERIMENT_SCHEMA.md`, `docs/UI_GUIDELINES.md`, and
  `extension/llm_pda.simulator/docs/README.md`: document the v1 envelope and user workflow; and
- this manifest, the later Orchestrator-owned frozen Pre-QA anchor/readiness evidence, and QA evidence.

No change is recommended to `paths.py` (`CONFIG_DIR` already exists), Scenario/Condition schemas or
examples, StudyWorkflow/StudyService/PlatformRuntime, ScenarioManager, traffic, ego, perception, event
scheduler, warning decision/HMI, logger, devices, extension window ownership, scene/USD, stable paths,
packaging logic or release version. A need to edit one of those protected runtime/data paths is a
`DESIGN_BLOCKER` requiring Orchestrator review.

### Technical sources / API assumptions

- NVIDIA, `FilePickerDialog` current API:
  https://docs.omniverse.nvidia.com/kit/docs/omni.kit.window.filepicker/latest/omni.kit.window.filepicker/omni.kit.window.filepicker.FilePickerDialog.html
  documents `(filename, dirname)` apply/cancel callbacks, `show(path)`, `hide()`, `destroy()`, filename /
  current-directory setters and a visibility listener.
- NVIDIA Kit 110 SDK extension registry:
  https://docs.omniverse.nvidia.com/kit/docs/kit-manual/110.0.0/guide/kit_exts.html lists
  `omni.kit.window.filepicker` as the popup/embeddable file-picker extension.
- Installed accepted runtime evidence: Kit 110.2 contains
  `D:\ov\kit-app-template\_build\windows-x86_64\release\extscache\omni.kit.window.filepicker-3.0.5+698af100`.
  Its `config/extension.toml` reports version 3.0.5; `dialog.py` confirms constructor callbacks,
  `show(path)`, `hide()`, and `destroy()` canceling the pending show task, destroying widget/window and
  clearing the visibility listener. Its changelog also documents deferred destruction for dialogs closed
  from an event/draw callback; the recommended reuse-until-editor-shutdown lifecycle avoids that hazard.
- Python JSON documentation: https://docs.python.org/3/library/json.html supports sorted/indented UTF-8
  serialization, `allow_nan=False`, `parse_constant` and `object_pairs_hook` used for strict decoding.
  Python `os.replace` documentation: https://docs.python.org/3/library/os.html#os.replace.
- Local authoritative implementation evidence: `scenario_editor.py`, `researcher_control.py`,
  `scenario_model.py`, `scenario_manager.py`, `condition_model.py`, installed Condition JSON,
  `traffic_provider.py`, `study_workflow.py`, `study_service.py`, `paths.py`, Task 15 manifest/tests and
  accepted Task 15 QA evidence, all at source commit `e05d3e72acc33318dba1b81f0978cc27b1430031`.

### Risks and assumptions

- The Scenario `random_seed` is provenance only in the current Task 15 compatibility path. It must round-trip
  exactly but the UI/docs must not imply that changing it randomizes traffic or current trials. If a later
  runtime begins consuming it, that behavior requires separate design/QA.
- Exact Condition snapshot equality intentionally makes configuration loading fail after an installed saved
  Condition changes. Silent migration would defeat reproducibility; a future version needs an explicit
  migration/revalidation decision.
- JSON object order is not semantic. Canonical sorted output supports review/diffing, while actor identity is
  validated as an exact set and materialized in `TRAFFIC_NAMES` order.
- Python/Omni numeric models can otherwise admit `NaN`/infinity or bool-as-int. Strict finite/type checks are
  mandatory before mapping or writing.
- The picker can browse remote schemes in some Kit builds, but this task implements local safe file I/O.
  Reject remote selections explicitly rather than mis-handling an `omniverse://` URL as a local path.
- A hidden reusable picker retains callbacks to the editor by design. It must be owned exactly once and
  destroyed before the editor reference is released on shutdown/re-enable.
- Save intentionally overwrites only its already-associated configuration. Save As never overwrites. This
  follows the requested explicit Save semantics while preserving non-overwrite behavior for a new name.
- Configuration load/save is draft-only and must remain usable without starting or mutating a stage. Full
  runtime validation still occurs independently at START; persistence validation cannot claim a real scene,
  physics, HMI backend or device is available.

### Required automated tests

- Round-trip every ego field, all six actors and every field, all hazard/TOR/trial-end fields,
  `random_seed`, all five supported modality signatures, exact Condition ID and complete snapshot. Assert
  participant/session/trial, paths, runtime/monitor/logger/HMI/transient/internal objects are absent.
- Canonical serialization is byte-identical for equivalent inputs and repeated saves: exact UTF-8,
  sorted keys, two-space indent, one newline, and no `NaN`/infinity.
- Strict decoder/validator matrix: missing/extra keys at each owned level, duplicate keys, malformed/non-object
  JSON, BOM/encoding errors, schema/version/simulator/fixed-scene mismatch, bool/numeric confusion,
  non-finite numbers, seed bounds, enum errors, missing/extra traffic actor, negative/zero invalid ranges,
  impossible TTC, overlap, unknown target and invalid extension.
- Condition failures: unsupported signatures, declared ID/signature/snapshot disagreement, missing/malformed /
  edited installed Condition, non-fixed/personalized provider and invalid modality parameters; no fallback.
- Atomic load tests with fake UI models: validation or setter failure leaves every prior model,
  `_loaded_scenario`, modality and associated path unchanged; success hydrates every value while leaving
  participant/session/trial unchanged.
- File semantics in temporary directories: failed load/save leaves association/source unchanged; Save As is
  exclusive; load -> edit -> Save As preserves source bytes; Save atomically replaces only the associated
  path; temporary files are cleaned after errors.
- UI source/AST contracts: three exact actions and read-only path status; one lazy `FilePickerDialog` owner;
  no typed path field; callbacks only hide/reuse; shutdown destroys/clears it and the existing update
  subscription; `extension.toml` explicitly declares `omni.kit.window.filepicker`; no direct
  ScenarioManager/StudyWorkflow construction.
- Cross-check representative persistence validation results against current ScenarioManager behavior so
  placement/event validation does not drift; preserve the existing Task 15 mapping, Condition, lifecycle,
  monitor and removed-surface tests.
- Run the four release-blocking commands and all protected Scenario/Condition, traffic, ego, event/state,
  WarningPlan/HMI, logging, service/runtime, USD and packaging regression tests.

### Required Omniverse/runtime tests

1. In the accepted Kit 110.2 runtime, verify the three actions and associated-file status appear in the one
   Task 15 panel without any Study Studio/bundle/manual Scenario/Condition/path surface. Open Load and Save As
   repeatedly; verify exactly one native picker window, local JSON selection, correct starting directory /
   filename, cancel/Escape/window-close safety and no state change.
2. Set distinct valid values for every panel field and each supported modality signature, Save As through
   the native picker, and inspect the actual file for the exact envelope, seed and installed Condition
   snapshot. Verify deterministic repeated Save bytes except for intentionally edited values.
3. Load each valid configuration and objectively compare every hydrated widget/combo, `_loaded_scenario`
   materialization, selected saved Condition and associated path. Confirm participant/session/trial remain
   the operator's current values. Modify, Save As, and prove the source file is unchanged and the new file
   is associated; then Save and prove only that associated file changes.
4. For malformed, missing, future-version, unknown-key, invalid-range, impossible-TTC, actor-set,
   unsupported-modality and Condition-snapshot mismatch fixtures, verify an understandable error, identical
   pre/post draft values and path, no partial file, and no call to prepare/run/reset/abort or logging.
5. Load a valid draft while a trial is READY and RUNNING. Verify the applied world/Condition/log remains
   unchanged, RESET restores the previously applied trial, and only a subsequent START applies the loaded
   Scenario and exact saved Condition. Then exercise START/RESET/ABORT/complete and compare poses, event
   timing, WarningPlan/HMI and unique logs with the loaded values.
6. Exercise Save with no association (opens Save As), existing-destination Save As, deleted/renamed source,
   missing parent, read-only/unwritable destination and interrupted/I/O-error paths. Verify fail-closed status,
   no unrelated overwrite and no false association update.
7. Close/reopen stage, disable/re-enable the extension with picker visible and hidden, and repeat cycles.
   Verify picker window/tasks/listeners/callbacks are gone, exactly one new editor/window/update subscription
   exists, and existing manager/traffic/ego/HMI/logger shutdown behavior remains clean.
8. Run full applicable runtime regression because configuration hydration crosses all Task 15 draft inputs
   and lifecycle integration. No required case may remain `NOT_EXECUTED`.

### Edge cases

- Picker callback provides empty filename/dirname, slash-containing filename, a directory, mixed-case
  `.JSON`, filename without extension, conflicting extension, Windows drive path or remote URL.
- File disappears or changes between picker selection and read; permission denied; invalid UTF-8/BOM;
  duplicate JSON keys; huge/deep input; disk-full/replace failure; stale same-directory temporary file.
- Load/Save/Save As clicked repeatedly or while the picker is already visible; cancel by button, Escape or
  window close; shutdown occurs while navigation/show work is pending.
- Configuration loaded while no/wrong stage is open, while a manager exists, during HMI/audio output, after
  RESET and while RUNNING; the operation remains draft-only.
- All traffic disabled; target actor disabled; non-closing/equal speed TTC; Absolute-Z negative; same-lane
  overlap; zero-time hazard/TOR; disabled events containing invalid dormant values; auto-end enabled with TOR
  disabled. Preserve current runtime warning/trigger meaning and never silently repair values.
- Every supported and unsupported modality combination; saved Condition missing or edited after config was
  saved; same ID/signature but different message/intensity/duration/factors/extensions.
- `random_seed` at 0 and `2**63-1`, bool, negative, too large and non-integer; confirm it round-trips but has
  no current behavioral claim. Study/device seeds remain out of this inactive workflow.
- Draft setter exception during hydration, Save before any Load/Save As, Save after source deletion, and
  repeated same-value saves. Participant/session/trial must never be overwritten by Load.

### Unresolved researcher-controlled decisions

None. The design does not add a randomization behavior, experimental factor, warning content/intensity,
participant wording, safety control or Condition. It preserves the currently inert Scenario seed only as
provenance and uses the requested explicit Save action as the sole overwrite authorization for an already
associated configuration.

### Research handoff

`RECOMMEND_DESIGN_REVIEW`

## 8. Orchestrator design decision

**Decision:** APPROVED AND FROZEN  
**Approved design revision:** `TASK-0016-DESIGN-V1`  
**Acceptance criteria frozen:** YES

Notes:

- Orchestrator review finds the recommended design technically compatible with the researcher's request,
  Task 15, the Scenario/Condition boundary, runtime ownership, reproducibility, and data integrity.
- Researcher approval received on 2026-09-19 with explicit authorization to implement and proceed through
  deterministic Pre-QA and independent real-Kit QA. No scope expansion or further panel redesign is
  authorized.
- Orchestrator Pre-QA gate result: `PRE_QA_READY`; all 51 required obligations passed against the approved
  anchor and independently retained digest. Evidence:
  `docs/qa/evidence/TASK-0016/pre_qa_readiness_v1.json`.

## 9. Implementation record

**Implementation Agent status:** COMPLETE

### Files changed

- Added `extension/llm_pda.simulator/llm_pda_simulator/experiment_configuration.py`.
- Updated `extension/llm_pda.simulator/llm_pda_simulator/researcher_control.py`.
- Updated `extension/llm_pda.simulator/llm_pda_simulator/scenario_editor.py`.
- Updated `extension/llm_pda.simulator/config/extension.toml`.
- Added `tests/test_experiment_configuration.py`.
- Updated `tests/test_researcher_control.py`.
- Updated `docs/EXPERIMENT_SCHEMA.md`.
- Updated `docs/UI_GUIDELINES.md`.
- Updated `extension/llm_pda.simulator/docs/README.md`.
- Updated this Implementation record only in
  `docs/tasks/active/TASK-0016-reproducible-experiment-configuration.md`.

### Implementation summary

- Implemented the strict `llm_pda_experiment_configuration_v1` aggregate
  envelope with exact-key/type/range validation, all six fixed actors,
  Scenario `random_seed` provenance, exact installed saved-Condition snapshot
  verification, canonical JSON, local-only path validation, atomic Save and
  exclusive/non-overwriting Save As.
- Added pure inverse extraction/materialization through the existing Task 15
  mapper so hidden controller/runtime fields cannot be injected.
- Added Load Configuration, Save and Save As to Trial Setup with one lazy,
  reusable native `FilePickerDialog`, read-only association status,
  transactional model hydration/rollback and shutdown destruction. Load remains
  draft-only and does not call runtime lifecycle, world or logging APIs.
- Declared the file-picker extension dependency and documented the exact v1
  boundary and workflow.

### Tests added/updated

- Added strict schema/decoder/type/range/actor/TTC/overlap/Condition tests,
  all-five-signature full control/seed round trips, canonical serialization,
  local-path and file failure semantics, source-preserving load/edit/Save As,
  atomic replacement and temporary/partial-file cleanup.
- Added inverse mapping, duplicate/malformed saved-Condition, provider-policy,
  native-picker ownership/shutdown/source-contract and injected-setter
  transactional hydration tests. The frozen named tests are present exactly:
  `test_round_trip_preserves_every_researcher_control_and_seed` and
  `test_configuration_actions_native_picker_and_shutdown_contract`.

### Commands executed

- `python -m unittest tests.test_experiment_configuration tests.test_researcher_control -v`
  - PASS (29 tests).
- `python tools/validate_project.py` - PASS (v0.8.0; 32 Python modules compiled;
  8 scenarios; 5 conditions).
- `python tools/validate_usd_paths.py scenes/highway_v4_physics.usda` - PASS.
- `python -m unittest discover -s tests -v` - PASS (234 tests).
- `python tools/build_extension.py` - PASS; produced
  `dist/llm_pda.simulator-0.8.0.zip`.

### Deviations / blockers

`None`

### Implementation handoff

`READY_FOR_PRE_QA: YES`

## 10. QA record

**QA Agent status:** COMPLETE  
**QA cycle:** 0  
**Overall verdict:** PASS

### Automated/offline validation

- Independently verified canonical anchor SHA-256
  `e62f9d90b1f9a92babfe03ab1debd5d44ac238c6da7b45b61c39790c0cbf1e4e`, exact approval tuple,
  candidate-obligation equality and all 51 required obligations; independent replay returned
  `PRE_QA_READY`.
- `python tools/validate_project.py` - PASS (32 Python modules, 8 scenarios, 5 Conditions).
- `python tools/validate_usd_paths.py scenes/highway_v4_physics.usda` - PASS.
- `python -m unittest discover -s tests -v` - PASS (234 tests).
- `python tools/build_extension.py` - PASS (`dist/llm_pda.simulator-0.8.0.zip`).
- Focused configuration/researcher-panel suite - PASS (29 tests).
- Actual scope exactly matched the approved 11 candidate paths; all 30 protected paths were unchanged and
  `git diff --check` passed.

### Omniverse/runtime environment

- application/build: `llmpda.sim` / Kit `110.2.0+feature.342835.698af100.gl` via
  `D:\ov\kit-app-template\_build\windows-x86_64\release\kit\kit.exe` and
  `D:\ov\kit-app-template\_build\windows-x86_64\release\apps\llmpda.sim.kit`
- scene: `scenes/highway_v4_physics.usda`
- runtime test status: `PASS`; repository extension provenance verified, natural zero exits, clean stage/timeline
  shutdown, and zero unexpected Kit/Python errors in the accepted Tier 2, Tier 3 and Tier 4 runs.

### Regression tests

- PASS: minimal launch/scene/extension/play/stop/reopen smoke.
- PASS: full Task 15 and F4 runtime baseline, six deterministic kinematic traffic actors, PhysX ego,
  time/TTC events, TOR/manual release, all five saved Conditions, WarningPlan/HMI, complete/reset/abort logs,
  stage close/reopen, and repeated extension disable/re-enable ownership cleanup.

### Feature tests

- PASS: one native reusable `FilePickerDialog`, three actions and read-only association status; repeated open,
  Escape/cancel/window-close safety, correct initial directory/filter, and visible/hidden shutdown cleanup.
- PASS: exact canonical Save/Load for every control, seed and all five supported modality signatures;
  participant/session/trial identity preserved; exact Condition snapshot/materialized Scenario verified.
- PASS: load-edit-Save As preserved source bytes, Save changed only the associated fork, repeated Save was
  byte-identical, and association/status semantics were exact.
- PASS: valid loads while RUNNING and READY remained draft-only; RESET restored the prior applied trial and
  only the next START applied the loaded Scenario/Condition through traffic, ego, events, HMI and unique logs.

### Edge/adversarial tests

- PASS: missing/malformed/duplicate/BOM/deep/oversize/future/unknown/invalid-range/impossible-TTC/actor-set/
  unsupported-modality/Condition-drift/seed/dormant-invalid files failed closed with unchanged draft/path and
  no prepare/run/reset/abort/log call.
- PASS: injected native-model setter failure rolled back transactionally; empty/slashed/conflicting/remote/
  directory/existing selections failed safely; mixed-case and appended extensions behaved as specified.
- PASS: deleted source, missing parent, replace/permission failure, interrupted write, stale temp, exclusive
  Save As, seed endpoints, all-traffic-disabled, negative Absolute-Z, zero triggers and repeated-save cases.

- PASS: valid configuration loads during active visual/audio HMI and with no/wrong stage remained pure
  draft-only operations without changing the live Condition/HMI/log/world or constructing a runtime manager.

### Evidence/logs

- Full raw logs/evidence path: `docs/qa/evidence/TASK-0016/qa_cycle_0/`
- Tier 2 smoke run: `20260919T214347298Z-b0078415871b405ab6e0dfa3a64df184`.
- Accepted Tier 3 run: `20260919T215446425Z-fe05f4bb96674443b4abb678b27c3488` (46 PASS checks).
- Accepted Tier 4 run: `20260919T220032268Z-47118a05cb894dec93ce80a61cdd6946` (27 PASS checks).
- Two earlier Tier 3 attempts are preserved as superseded QA-probe defects: one used a nonexistent inspection
  attribute, and one accidentally auto-started the imported Task 15 helper. Neither contained a candidate
  assertion failure; the clean full rerun passed with zero unexpected errors.

### Failure details

None.

### Failure classification recommendation

`NONE`
## 11. Orchestrator routing decision

**Route:** QA PASS -> READY_FOR_USER

**QA-triggered repair/retry cycles used:** 0 / 3

**Retry circuit breaker:** OPEN

Reason/evidence:

- Initial QA cycle PASS. No repair/retry cycle was required. All frozen acceptance criteria, release-blocking
  offline checks, real-Kit feature/regression tests, and adversarial checks passed; scope and protected-path
  integrity remained clean.

## 12. Researcher handoff

**Ready for researcher:** YES

Release-candidate artifact:

`dist/llm_pda.simulator-0.8.0.zip`

Manual acceptance steps:

1. Import/enable `dist/llm_pda.simulator-0.8.0.zip` in the intended lab Kit/Omniverse environment and open
   `scenes/highway_v4_physics.usda`.
2. Confirm the Task 15 panel layout is unchanged except for **Load Configuration**, **Save**, **Save As**,
   and the read-only associated-file status in Trial Setup.
3. Set distinctive ego, six-vehicle, hazard/TOR/trial-end, and supported modality values; choose **Save As**
   through the native picker and verify a JSON configuration is created.
4. Change the panel, then **Load Configuration** and verify all saved experiment controls return while the
   current Participant ID, Session ID, and Trial number remain unchanged.
5. Modify one control and use **Save As** to a new filename; verify the source file is unchanged. Then use
   **Save** and verify only the newly associated file changes.
6. Start, reset, and abort a trial from the loaded configuration; confirm the fixed scene, traffic, ego,
   TOR/warning behavior, HMI and unique logging behave as expected.
7. Disable/re-enable the extension with the picker both closed and open; confirm no duplicate panel,
   callback, picker or runtime owner remains.

## 13. Researcher decision

`USER_ACCEPTED`

Notes:

**Accepted:** 2026-09-19

The researcher explicitly reviewed and accepted the Reproducible Experiment Configuration System. This
acceptance applies to TASK-0016 only. The accepted release-candidate artifact is
`dist/llm_pda.simulator-0.8.0.zip` with SHA-256
`dd5b2b05a4805c71a9f2812259736cd81ab86b75fbb729f1804224b90605664e`. The final independent QA record is
`docs/qa/evidence/TASK-0016/qa_cycle_0/qa_summary.json` with SHA-256
`4105c2d2bc66c07a04e1dc160d20ac34bc27217b59dfc354d5d9da2374b0e9a9` and verdict PASS.

Acceptance finalization changes only this task record and the TASK-0016 researcher-acceptance evidence; no
production, implementation-test, schema, scene, Condition, runtime, or QA-result file is changed. Task 16
will be archived under `docs/tasks/completed/` and pushed on its own
`codex/task-0016-reproducible-experiment-config` branch. No merge to `main`, pull request, tag, or new task is
authorized or performed.
