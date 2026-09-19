# TASK-0015 - Researcher Control Panel Redesign

**Status:** USER_ACCEPTED
**Created:** 2026-09-19
**Owner:** Orchestrator
**Baseline version:** current `main` at `d38f29ae01b1c670eeb8e90c6ed005a7ba93ff23`; validated baseline rules remain applicable

## 1. Researcher request

Replace the current Study Studio / Participant-Observer / Scenario-Condition-heavy normal UI with one
simple researcher-facing control panel for the single fixed driving scene. Reuse existing capabilities to
provide per-vehicle controls for traffic already present in the scene; relevant ego/automation controls;
Takeover Event trigger, target, behavior, automation-release and trial-end controls; simple Visual / Audio /
Tactile warning-modality controls through the existing Condition/HMI architecture; a compact read-only live
trial monitor; and primary START TRIAL, RESET TRIAL and ABORT/STOP controls. Hide/remove normal access to
Participant/Observer switching, Study Studio, Lab Profile, Scene Manifest, bundle, Resolve/Arm/Preflight/
Authoring, explicit Scenario/Condition editors and developer-oriented controls. Do not add traffic-density or
traffic-spawning controls. Do not change core architecture or scientific semantics. First, the Research /
Solution Agent must inspect the current implementation and propose the UI structure and exact mappings before
Implementation begins.

## 2. Purpose / user value

Give the researcher a direct, compact trial-control workflow for the one fixed scene without exposing the
platform's internal authoring abstractions or developer workflow, while preserving deterministic behavior,
data integrity and the validated runtime ownership model.

## 3. Classification and scope

**task_class:** `CLASS_B`
**classification_rationale:** No ACTIVE CLASS A pattern exists. This is a substantial but architecture-preserving researcher UI/workflow redesign that reuses existing traffic, ego, event, Condition/HMI, perception and lifecycle capabilities. Technical discovery is required to identify safe mappings and the actual file/test scope.
**allow_list_pattern_id:** `N/A`
**allow_list_pattern_version:** `N/A`
**affected_domains:** researcher UI, UI-to-existing-runtime mappings, traffic/ego/event configuration presentation, warning-modality presentation, live read-only monitoring, lifecycle controls, UI tests and runtime QA
**protected_domains:** Scenario/Condition scientific semantics, deterministic traffic and existing scene actors, PhysX ego ownership, read-only perception, WarningDecisionManager/WarningPlan/HMI boundary, logger/data integrity, runtime ownership, reset/shutdown/re-enable behavior, schemas and participant-facing wording
**expected_file_scope:** `extension/llm_pda.simulator/llm_pda_simulator/scenario_editor.py`; new pure `extension/llm_pda.simulator/llm_pda_simulator/researcher_control.py`; new `tests/test_researcher_control.py`; only obsolete GUI assertions in `tests/test_study_workflow.py`; researcher workflow text in `extension/llm_pda.simulator/docs/README.md`, `docs/UI_GUIDELINES.md`, and `docs/U2_WORKFLOW.md`; this manifest, the Orchestrator-owned anchor, and stage evidence. No other production/runtime/schema/Condition/scene/harness edits.
**known_pattern_reused:** `None`

### In scope

- One normal researcher-facing control panel for the fixed saved driving scene.
- Per-vehicle enable/disable and supported lane, placement/gap/TTC/Z and speed controls for traffic vehicles
  already in the scene, using existing traffic/scenario capabilities.
- Existing relevant ego and automation controls.
- Existing Takeover Event configuration for hazard/TOR trigger, trigger value, target vehicle,
  braking/change behavior, automation release and trial end.
- Simple Visual / Audio / Tactile selection mapped through existing Condition -> WarningDecisionManager ->
  WarningPlan -> HMI behavior.
- Compact read-only live monitor for available ego speed, TTC, headway/distance, automation, TOR, event and
  trial state from existing authoritative runtime/perception sources.
- START TRIAL, RESET TRIAL and ABORT/STOP using existing lifecycle behavior.
- Hide or remove developer/platform-authoring workflow from the normal researcher UI.
- Deterministic automated tests and independent Omniverse/runtime acceptance for the redesigned workflow.

### Out of scope

- Traffic-density, traffic-spawning, scene selection or multi-scene workflow.
- New traffic vehicles, new hazard/event semantics, new takeover thresholds, new HMI content/intensity, new
  participant wording or new experimental conditions.
- Architecture or schema redesign; changes to Scenario-versus-Condition ownership.
- Mutating perception, replacing deterministic kinematic traffic, replacing the PhysX ego, bypassing
  WarningDecisionManager/WarningPlan, or changing logging/data-overwrite behavior.
- New providers, devices, network/session/authentication systems, replay, deployment, bundle authoring or
  developer diagnostics in the primary UI.

## 4. Protected baseline behavior

- Scenario remains the owner of physical situation, traffic, ego setup, hazards/TOR and trial-end semantics.
- Condition remains the owner of warning/HMI manipulation; the UI may construct/select existing values but
  must not collapse or bypass the internal separation.
- Traffic remains deterministic and kinematic; controls address only existing stable scene vehicles.
- Ego remains the PhysX vehicle at `/World/WizardVehicle1/Vehicle` under existing authority rules.
- Perception remains read-only and is the source for live measurements; the monitor cannot command the world.
- WarningDecisionManager creates WarningPlan and HMI only executes it.
- Logger records actual outcomes and never overwrites participant data.
- START, RESET and ABORT/STOP retain existing deterministic lifecycle and finalization semantics.
- Startup, shutdown, reload and re-enable retain single ownership with no duplicate UI, callbacks,
  subscriptions, traffic controllers or stale runtime objects.
- Existing scenario and condition JSON semantics remain unchanged.
- Existing participant-facing wording remains unchanged.

## 5. Researcher-controlled decisions

None identified for the requested reuse-only redesign. If inspection shows that any requested control lacks an
existing unambiguous mapping and would require a new threshold, behavior, warning definition, intensity,
message or safety-relevant semantic, Research must flag it for explicit researcher decision rather than
inventing one.

## 6. Acceptance criteria

- [x] AC-1 The normal extension UI presents one compact researcher control panel and does not expose normal
  Participant/Observer switching, Study Studio, Lab Profile, Scene Manifest, bundle, Resolve/Arm/Preflight/
  Authoring, explicit Scenario/Condition editor or developer-oriented workflow controls.
- [x] AC-2 Traffic controls enumerate only the existing fixed-scene traffic vehicles and reuse supported
  per-vehicle enable/disable, lane, placement/gap/TTC/Z and speed behavior without density/spawn controls or
  changed deterministic semantics.
- [x] AC-3 Ego Vehicle and Takeover Event sections expose only existing supported automation, hazard/TOR
  trigger/value, target, braking/change, automation-release and trial-end behavior with exact internal
  Scenario mappings documented and tested.
- [x] AC-4 Visual / Audio / Tactile controls resolve only to an exact installed saved-Condition signature
  (none, visual, audio, visual+audio, or tactile), verify the loaded signature, and preserve Condition ->
  WarningDecisionManager -> WarningPlan -> HMI ownership. Unsupported combinations or missing/mismatched
  files block START explicitly; no Condition is synthesized, changed, overwritten or silently substituted.
- [x] AC-5 Live Trial Monitor is compact and read-only, reports available authoritative ego speed, TTC,
  front gap/distance, automation, TOR, event and trial status, and represents unavailable values explicitly
  rather than calculating a new headway measure, fabricating values or mutating state.
- [x] AC-6 START TRIAL, RESET TRIAL and ABORT/STOP call existing lifecycle behavior; repeated start/reset/
  abort and extension disable/re-enable are deterministic, finalize logging safely and create no duplicate
  owners, callbacks, subscriptions or UI.
- [x] AC-7 Existing Scenario/Condition schemas and semantics, six stable traffic prim paths, PhysX ego,
  read-only perception, WarningPlan/HMI boundary, logging, runtime ownership and participant data safety remain
  regression-clean.
- [x] AC-8 Required offline validation and task-specific real Omniverse UI/runtime, feature, regression and
  edge/adversarial tests execute and pass before researcher handoff; no required runtime test is left
  `NOT_EXECUTED`.

### Frozen Pre-QA obligations

**pre_qa_schema:** `llm_pda_pre_qa_v1`
**pre_qa_obligations_frozen:** YES
**pre_qa_freeze_authority:** Orchestrator technical gate correction TASK-0015-R2
**pre_qa_task_revision:** `TASK-0015-R2`
**pre_qa_source_commit:** `d38f29ae01b1c670eeb8e90c6ed005a7ba93ff23`
**pre_qa_researcher_approval_reference:** `TASK-0015-REQUEST-2026-09-19-R2-GATE-TARGET-CORRECTION`
**pre_qa_obligation_digest:** `190801ff4d4254fdcedb1d2a59ca427c8e33c5b5f8ca78ef9905f3be17dbe87c`

Approved read-only anchor path: `docs/qa/pre_qa_anchors/TASK-0015-v2.json`.
Expected canonical anchor SHA-256: `9a3b17f18096650f34f8d5f9effae1dc8d2d4aa2f20c8bdcda08422927ac529b`,
retained independently by the Orchestrator and supplied in specialist handoffs. Implementation must not edit
the anchor, frozen obligations, or protected paths. The failed v1 anchor and PRE_QA_NOT_READY evidence remain
preserved; v2 corrects only deterministic test-target syntax and discovery invocation.

```json
{"schema":"llm_pda_pre_qa_v1","task_id":"TASK-0015","obligations":[{"requirement_id":"PREQA-001","description":"Pure researcher control mapping module exists","verification_type":"file_exists","target":"extension/llm_pda.simulator/llm_pda_simulator/researcher_control.py","required":true},{"requirement_id":"PREQA-002","description":"Researcher control UI contract test exists","verification_type":"test_exists","target":"tests/test_researcher_control.py#test_single_panel_hierarchy_actions_and_removed_surfaces","required":true},{"requirement_id":"PREQA-003","description":"Researcher control mappings, modality resolution and UI contract pass","verification_type":"test_passes","target":"tests.test_researcher_control","required":true},{"requirement_id":"PREQA-004","description":"Protected programmatic StudyWorkflow behavior passes","verification_type":"test_passes","target":"tests.test_study_workflow","required":true},{"requirement_id":"PREQA-005","description":"StudyService lifecycle facade passes","verification_type":"test_passes","target":"tests.test_study_service","required":true},{"requirement_id":"PREQA-006","description":"Scenario normalization and validation passes","verification_type":"test_passes","target":"discover:tests/test_scenario_model.py","required":true},{"requirement_id":"PREQA-007","description":"Condition normalization and validation passes","verification_type":"test_passes","target":"discover:tests/test_condition_model.py","required":true},{"requirement_id":"PREQA-008","description":"Event scheduling and timing passes","verification_type":"test_passes","target":"discover:tests/test_event_scheduler.py","required":true},{"requirement_id":"PREQA-009","description":"Trial state transitions pass","verification_type":"test_passes","target":"discover:tests/test_trial_state.py","required":true},{"requirement_id":"PREQA-010","description":"Deterministic traffic provider behavior passes","verification_type":"test_passes","target":"tests.test_traffic_provider","required":true},{"requirement_id":"PREQA-011","description":"PhysX ego controller behavior passes","verification_type":"test_passes","target":"tests.test_ego_controller","required":true},{"requirement_id":"PREQA-012","description":"Ego authority behavior passes","verification_type":"test_passes","target":"tests.test_ego_control_authority","required":true},{"requirement_id":"PREQA-013","description":"WarningPlan decision behavior passes","verification_type":"test_passes","target":"discover:tests/test_warning_decision.py","required":true},{"requirement_id":"PREQA-014","description":"Logger non-overwrite and finalization behavior passes","verification_type":"test_passes","target":"tests.test_experiment_logger","required":true},{"requirement_id":"PREQA-015","description":"Platform runtime lifecycle passes","verification_type":"test_passes","target":"tests.test_platform_runtime","required":true},{"requirement_id":"PREQA-016","description":"World control boundaries pass","verification_type":"test_passes","target":"tests.test_world_control","required":true},{"requirement_id":"PREQA-017","description":"Fixed saved scene remains unchanged","verification_type":"path_unchanged","target":"scenes/highway_v4_physics.usda","required":true,"reference":"d38f29ae01b1c670eeb8e90c6ed005a7ba93ff23"},{"requirement_id":"PREQA-018","description":"Stable USD interface remains unchanged","verification_type":"path_unchanged","target":"docs/USD_PATHS.md","required":true,"reference":"d38f29ae01b1c670eeb8e90c6ed005a7ba93ff23"},{"requirement_id":"PREQA-019","description":"Scenario schema semantics remain unchanged","verification_type":"path_unchanged","target":"extension/llm_pda.simulator/llm_pda_simulator/scenario_model.py","required":true,"reference":"d38f29ae01b1c670eeb8e90c6ed005a7ba93ff23"},{"requirement_id":"PREQA-020","description":"Condition schema semantics remain unchanged","verification_type":"path_unchanged","target":"extension/llm_pda.simulator/llm_pda_simulator/condition_model.py","required":true,"reference":"d38f29ae01b1c670eeb8e90c6ed005a7ba93ff23"},{"requirement_id":"PREQA-021","description":"ScenarioManager runtime ownership remains unchanged","verification_type":"path_unchanged","target":"extension/llm_pda.simulator/llm_pda_simulator/scenario_manager.py","required":true,"reference":"d38f29ae01b1c670eeb8e90c6ed005a7ba93ff23"},{"requirement_id":"PREQA-022","description":"StudyService facade remains unchanged","verification_type":"path_unchanged","target":"extension/llm_pda.simulator/llm_pda_simulator/study_service.py","required":true,"reference":"d38f29ae01b1c670eeb8e90c6ed005a7ba93ff23"},{"requirement_id":"PREQA-023","description":"PlatformRuntime remains unchanged","verification_type":"path_unchanged","target":"extension/llm_pda.simulator/llm_pda_simulator/platform_runtime.py","required":true,"reference":"d38f29ae01b1c670eeb8e90c6ed005a7ba93ff23"},{"requirement_id":"PREQA-024","description":"Deterministic traffic implementation remains unchanged","verification_type":"path_unchanged","target":"extension/llm_pda.simulator/llm_pda_simulator/traffic_provider.py","required":true,"reference":"d38f29ae01b1c670eeb8e90c6ed005a7ba93ff23"},{"requirement_id":"PREQA-025","description":"PhysX ego controller remains unchanged","verification_type":"path_unchanged","target":"extension/llm_pda.simulator/llm_pda_simulator/ego_controller.py","required":true,"reference":"d38f29ae01b1c670eeb8e90c6ed005a7ba93ff23"},{"requirement_id":"PREQA-026","description":"Ego authority remains unchanged","verification_type":"path_unchanged","target":"extension/llm_pda.simulator/llm_pda_simulator/ego_control_authority.py","required":true,"reference":"d38f29ae01b1c670eeb8e90c6ed005a7ba93ff23"},{"requirement_id":"PREQA-027","description":"Read-only perception remains unchanged","verification_type":"path_unchanged","target":"extension/llm_pda.simulator/llm_pda_simulator/perception.py","required":true,"reference":"d38f29ae01b1c670eeb8e90c6ed005a7ba93ff23"},{"requirement_id":"PREQA-028","description":"Event scheduler remains unchanged","verification_type":"path_unchanged","target":"extension/llm_pda.simulator/llm_pda_simulator/event_scheduler.py","required":true,"reference":"d38f29ae01b1c670eeb8e90c6ed005a7ba93ff23"},{"requirement_id":"PREQA-029","description":"Trial state semantics remain unchanged","verification_type":"path_unchanged","target":"extension/llm_pda.simulator/llm_pda_simulator/trial_state.py","required":true,"reference":"d38f29ae01b1c670eeb8e90c6ed005a7ba93ff23"},{"requirement_id":"PREQA-030","description":"WarningDecisionManager and WarningPlan behavior remain unchanged","verification_type":"path_unchanged","target":"extension/llm_pda.simulator/llm_pda_simulator/warning_decision.py","required":true,"reference":"d38f29ae01b1c670eeb8e90c6ed005a7ba93ff23"},{"requirement_id":"PREQA-031","description":"HMI executor remains unchanged","verification_type":"path_unchanged","target":"extension/llm_pda.simulator/llm_pda_simulator/hmi.py","required":true,"reference":"d38f29ae01b1c670eeb8e90c6ed005a7ba93ff23"},{"requirement_id":"PREQA-032","description":"Experiment logger remains unchanged","verification_type":"path_unchanged","target":"extension/llm_pda.simulator/llm_pda_simulator/experiment_logger.py","required":true,"reference":"d38f29ae01b1c670eeb8e90c6ed005a7ba93ff23"},{"requirement_id":"PREQA-033","description":"Extension single-window ownership remains unchanged","verification_type":"path_unchanged","target":"extension/llm_pda.simulator/llm_pda_simulator/extension.py","required":true,"reference":"d38f29ae01b1c670eeb8e90c6ed005a7ba93ff23"},{"requirement_id":"PREQA-034","description":"Programmatic StudyWorkflow remains unchanged","verification_type":"path_unchanged","target":"extension/llm_pda.simulator/llm_pda_simulator/study_workflow.py","required":true,"reference":"d38f29ae01b1c670eeb8e90c6ed005a7ba93ff23"},{"requirement_id":"PREQA-035","description":"Platform contracts remain unchanged","verification_type":"path_unchanged","target":"extension/llm_pda.simulator/llm_pda_simulator/platform_contracts.py","required":true,"reference":"d38f29ae01b1c670eeb8e90c6ed005a7ba93ff23"},{"requirement_id":"PREQA-036","description":"No-warning saved Condition remains unchanged","verification_type":"path_unchanged","target":"conditions/no_warning_control.json","required":true,"reference":"d38f29ae01b1c670eeb8e90c6ed005a7ba93ff23"},{"requirement_id":"PREQA-037","description":"Visual saved Condition remains unchanged","verification_type":"path_unchanged","target":"conditions/fixed_visual_only.json","required":true,"reference":"d38f29ae01b1c670eeb8e90c6ed005a7ba93ff23"},{"requirement_id":"PREQA-038","description":"Audio saved Condition remains unchanged","verification_type":"path_unchanged","target":"conditions/fixed_audio_only.json","required":true,"reference":"d38f29ae01b1c670eeb8e90c6ed005a7ba93ff23"},{"requirement_id":"PREQA-039","description":"Visual plus audio saved Condition remains unchanged","verification_type":"path_unchanged","target":"conditions/fixed_visual_audio.json","required":true,"reference":"d38f29ae01b1c670eeb8e90c6ed005a7ba93ff23"},{"requirement_id":"PREQA-040","description":"Tactile saved Condition remains unchanged","verification_type":"path_unchanged","target":"conditions/tactile_adapter_example.json","required":true,"reference":"d38f29ae01b1c670eeb8e90c6ed005a7ba93ff23"},{"requirement_id":"PREQA-041","description":"QA harness remains unchanged","verification_type":"path_unchanged","target":"tools/qa/qa_harness.py","required":true,"reference":"d38f29ae01b1c670eeb8e90c6ed005a7ba93ff23"},{"requirement_id":"PREQA-042","description":"Runtime probe launcher remains unchanged","verification_type":"path_unchanged","target":"tools/qa/run_runtime_probe.ps1","required":true,"reference":"d38f29ae01b1c670eeb8e90c6ed005a7ba93ff23"},{"requirement_id":"PREQA-043","description":"QA harness configuration remains unchanged","verification_type":"path_unchanged","target":"docs/qa/qa_harness_config.json","required":true,"reference":"d38f29ae01b1c670eeb8e90c6ed005a7ba93ff23"},{"requirement_id":"PREQA-044","description":"Repository memory remains unchanged","verification_type":"path_unchanged","target":"docs/memory/repository_memory_v1.json","required":true,"reference":"d38f29ae01b1c670eeb8e90c6ed005a7ba93ff23"},{"requirement_id":"PREQA-045","description":"Approved platform architecture task remains unchanged","verification_type":"path_unchanged","target":"docs/tasks/active/TASK-0002-target-modular-platform-architecture.md","required":true,"reference":"d38f29ae01b1c670eeb8e90c6ed005a7ba93ff23"},{"requirement_id":"PREQA-046","description":"Researcher UI guidance remains present","verification_type":"file_exists","target":"docs/UI_GUIDELINES.md","required":true},{"requirement_id":"PREQA-047","description":"Programmatic StudyWorkflow guidance remains present","verification_type":"file_exists","target":"docs/U2_WORKFLOW.md","required":true},{"requirement_id":"PREQA-048","description":"Extension usage guidance remains present","verification_type":"file_exists","target":"extension/llm_pda.simulator/docs/README.md","required":true}]}
```
## 7. Research / Solution Design

**Research Agent status:** COMPLETE

### Current implementation relevant to task

The normal window is created once by `extension.py`, which constructs one `ScenarioEditor` inside one
scrolling frame and delegates shutdown to it. `ScenarioEditor.build_ui()` currently creates Participant and
Observer view buttons, an expanded Study Studio, and a collapsed legacy Scenario / Condition editor. Study
Studio exposes five source paths (including Lab Profile and Scene Manifest), bundle load/save, validation,
preflight, runtime-mode/seed/plan resolution, arm/run/reset/abort, recording inspection and deployment
checks. The legacy editor contains the actual session, Scenario, Condition, lifecycle and live-monitor
controls. `set_application_role()` switches visible stacks, and `_require_legacy_authoring()` prevents the
legacy authoring callbacks while a StudyWorkflow plan is frozen.

The fixed scene already has exactly six attached traffic controller prims, in deterministic dictionary
order, at the stable paths in `TRAFFIC_PATHS` / `docs/USD_PATHS.md`: CenterFrontVehicle,
CenterRearVehicle, LeftFrontVehicle, LeftRearVehicle, RightFrontVehicle and RightRearVehicle. For each,
Scenario v2 already owns `enabled`, `lane`, `relation`, `placement_mode`, `placement_value` and `speed_mps`.
The current UI exposes all six fields. `ScenarioManager.resolve_vehicle_placement()` maps `Gap` to a
bumper gap, `TTC` to a gap using the closing speed (and rejects non-closing configurations), and
`Absolute Z` to a world longitudinal coordinate. `DeterministicTrafficProvider.apply()` only attaches to
these existing prims: disabled actors are hidden with collision off; enabled actors are placed, shown,
collision-enabled and assigned their base speed. `step()` applies the deterministic kinematic equation,
`reset()` restores each enabled actor's applied start pose/speed, and `stop()` releases ownership. There is
no spawn or density capability in this path.

Existing relevant ego controls map directly to Scenario v2 `ego.start_z_m`, `ego.target_lane`,
`ego.target_speed_mps`, `ego.automated_on_run` and `ego.lane_hold_enabled`; the current UI also mirrors the
target speed to compatibility field `ego_reference_speed_mps`. All controller gains and the calibrated
steering sign remain hidden preserved values. At run, the existing ego authority resets the real PhysX ego,
starts automation only when `automated_on_run` is true, and otherwise releases to manual. Lane hold uses the
selected target lane only when enabled.

The current event controls map exactly as follows:

| Panel concept | Existing Scenario v2 field / fixed value |
|---|---|
| Hazard enabled | event `id=lead_brake`.`enabled` |
| Hazard trigger | `.trigger.type`, current UI allowlist `time` or `front_ttc_below` |
| Hazard trigger value | `.trigger.value` |
| Hazard target | `.action.target`, one of the six fixed traffic names |
| Braking/change target speed | `.action.target_speed_mps` |
| Braking/change rate | `.action.rate_mps2`; action type remains `traffic_speed_change` |
| TOR enabled | event `id=tor`.`enabled` |
| TOR trigger/value | `.trigger.type` / `.trigger.value`, same current two-value allowlist |
| Automation release | `.action.release_automation`; action type remains `tor` |
| Trial auto-end | event `id=trial_end`.`enabled` |
| End delay | `.trigger.value`; trigger remains `after_event`, `event_id=tor` |
| End behavior | action remains `end_trial` with `stop_timeline=true` |

Unknown event records are currently preserved when these three named records are rebuilt. Runtime supports
additional trigger types, but exposing them would expand the current researcher UI contract; this redesign
should preserve the current `time` / `front_ttc_below` choices and fixed TOR-relative trial-end semantics.

Condition v1 already owns warning enabled/message/modalities. The five installed saved Conditions cover
these existing modality signatures without creating a new condition: none -> `no_warning_control`, visual
only -> `fixed_visual_only`, audio only -> `fixed_audio_only`, visual+audio ->
`fixed_visual_audio`, and tactile only -> `tactile_adapter_example`. Each carries the existing fixed
provider, message, durations, intensity/frequency/pattern and factor metadata. At TOR,
`ConditionManager` passes the active Condition to `WarningDecisionManager`, which creates the exact
`WarningPlan`; `HMIManager` only executes it. Tactile currently records a hardware-neutral request but
returns backend failure while no tactor backend is connected. Audio likewise records a backend error if
the Windows tone path is unavailable. Both actual backend results are part of the HMI record and warning
log.

The authoritative live-monitor path is `StudyService.trial_status()` ->
`PlatformRuntime.compatibility_trial_status()` -> `ScenarioManager.trial_status()`. Ego speed comes from
read-only `PerceptionManager` world-transform/frame-delta observation. `front_gap_m` is the bumper-to-bumper
longitudinal distance to the nearest enabled same-lane front vehicle; `front_ttc_s` exists only when both
motions are valid and closing speed is greater than 0.10 m/s. There is no existing time-headway field, so
the panel must label the available value `Front gap / distance`, not calculate or claim a new headway DV.
Automation comes from `EgoControlAuthority.automation_active`; TOR/event status comes from the trial state
machine's `state`/`last_event` and the scheduler's `events_fired`; trial time/state and logger/HMI status are
also already present. `None`, no manager, no stage, first-frame invalid motion, no same-lane front actor and
non-closing TTC must be shown explicitly as unavailable (`--` / `Unavailable`), never as zero.

Current lifecycle behavior is already suitable. START validates identity/trial inputs, prepares Scenario +
Condition through `StudyService`, then runs in `RuntimeMode.PARTICIPANT`; the manager deterministically
resets before starting automation/timeline/logging. RESET finalizes an active log as ABORTED, increments the
ownership epoch, restores applied ego/traffic state, clears perception history, event/HMI/decision transient
state, returns the trial state to READY, preserves the applied Scenario/Condition and trial number, and does
not reread changed draft widgets. ABORT releases automation, clears HMI, stops the timeline, records ABORTED
and safely finalizes the log. Editor shutdown releases its UI update subscription and cascades through
StudyService/PlatformRuntime/ScenarioManager shutdown, including active-log finalization and traffic,
perception, HMI, ego, device and ownership cleanup.

### Recommended solution

Replace `ScenarioEditor`'s current multi-surface construction with one researcher-only control panel while
keeping `StudyService.for_stage(stage)` as the sole UI facade and the current ScenarioManager as the sole
runtime owner. Do not construct a `StudyWorkflow`, role-switching stacks, Study Studio, or a nested legacy
editor. Keep the existing lazy stage binding and 250 ms monitor subscription, including stage-change
shutdown/rebind behavior.

Use this single top-to-bottom hierarchy:

1. **Trial Setup** (expanded): Participant ID, Session ID and Trial number. Do not expose scene/scenario
   selection. A small read-only line identifies the fixed saved scene expectation and the resolved saved
   warning Condition.
2. **Live Trial Monitor** (expanded, compact): trial state/time, ego speed, front gap/distance, TTC,
   automation ACTIVE/RELEASED, TOR FIRED/NOT FIRED, last event/fired event IDs, actual HMI/backend summary,
   and logging state/last saved file. Use only the authoritative fields listed above.
3. **Ego Vehicle** (expanded): Start Z, lane, automated speed, Start automated, Lane hold.
4. **Traffic Vehicles** (collapsed): exactly six fixed named subframes; each exposes Enabled, Lane,
   Position relative (front/rear), Placement (Gap/TTC/Absolute Z), context-labelled placement value, and
   Initial speed. No add/remove/spawn/count/density control.
5. **Takeover Event** (expanded): Hazard enabled/trigger/value/target/target speed/change rate; TOR
   enabled/trigger/value/release automation; Trial auto-end/end-after-TOR seconds. The action types and
   after-event link remain fixed and hidden.
6. **Warning Modalities** (expanded): three simple Visual, Audio and Tactile selectors plus a read-only
   resolved saved-Condition ID/status. The selectors resolve only the existing signatures listed above.
   START loads that exact saved JSON, normalizes and validates it, verifies that its modality signature still
   matches the selection, and passes the untouched snapshot to `prepare_trial`. Unsupported signatures
   (visual+tactile, audio+tactile, or all three with the current files), missing/invalid files, or a mismatched
   configuration block START with an explicit error. There is no fallback, automatic Condition creation,
   save/overwrite, or hidden change to message/intensity.
7. **Primary actions** (always visible): START TRIAL, RESET TRIAL, ABORT / STOP, followed by one compact
   status/error label. NEXT TRIAL is removed; trial number remains directly editable between trials.

Treat all editable values as a draft sampled only by START (or by RESET before any trial has ever been
prepared, preserving the current behavior). START uses a pure mapping function to clone/normalize the
baseline Scenario, update only the exposed ego/traffic/three named event fields, preserve hidden controller
parameters and unrelated events, and return Scenario v2. RESET always reuses the already-applied immutable
Scenario/Condition snapshots. UI edits during a running or READY applied trial therefore affect only the
next START and cannot mutate the live world. The manager remains responsible for validation, application,
reset, warning generation, logging and shutdown.

Implement the mapping/signature logic in a small Omniverse-independent module so exact UI-to-schema
behavior is unit-testable without importing Kit. The UI module should only extract widget values, call the
pure mapper/resolver, invoke the existing `StudyService` methods, and format status. The pure resolver may
read only the specifically mapped saved Condition file; it must not enumerate ambiguous alternatives,
write a Condition, or select a fallback.

Remove normal construction and callbacks for Participant/Observer switching, Study Studio, source/Lab
Profile/Scene Manifest fields, bundle operations, Validate/Preflight/Resolve/Arm/Run authoring workflow,
recording/deployment tools, Scenario/Condition load/save editors, provider/personalization/factor/message/
intensity/duration/pattern editors, preview/clear, random seed, file-path diagnostics, developer controls and
NEXT TRIAL. The underlying platform/study modules remain available programmatically and unchanged; this
task removes their normal UI entry points, not their contracts.

### Alternatives considered

- Keep Study Studio and collapse it: rejected because normal access still violates the explicit simplified
  panel request and continues to expose internal authoring workflow.
- Reuse the current legacy editor with cosmetic relabelling: rejected because it retains Scenario/Condition
  load/save/edit surfaces and developer parameters, and cannot meet the hidden-surface acceptance criteria.
- Build an in-memory Condition directly from three checkboxes: rejected because it would bypass the current
  saved-Condition-on-START reproducibility rule, require inventing/overloading a condition ID, and could
  silently create unapproved message/intensity/factor combinations.
- Automatically save/generated Conditions for every checkbox combination: rejected because it adds new
  experimental conditions and file-write/overwrite/data-provenance policy outside this reuse-only task.
- Modify ScenarioManager, perception, event scheduling, traffic, ego, Condition/WarningPlan/HMI, or logger:
  rejected because all requested runtime capability already exists and those are protected domains.

### Affected modules/files

Recommended minimum production scope:

- `extension/llm_pda.simulator/llm_pda_simulator/scenario_editor.py`: replace the constructed surfaces with
  the single panel, route lifecycle calls, format monitor values and release the one UI subscription.
- New narrow pure module, suggested name
  `extension/llm_pda.simulator/llm_pda_simulator/researcher_control.py`: Scenario control-value mapping,
  fixed modality-signature -> saved-Condition mapping, signature verification and explicit unsupported-state
  errors. It must import no `omni`/`pxr` APIs and must not write files.
- New `tests/test_researcher_control.py`: executable mapping/resolution tests.
- `tests/test_study_workflow.py`: replace only obsolete GUI assertions that require role switching/legacy
  callbacks; retain all StudyWorkflow service tests because the programmatic capability remains protected.
- `extension/llm_pda.simulator/docs/README.md`, `docs/UI_GUIDELINES.md`, and `docs/U2_WORKFLOW.md`: update
  user-facing workflow descriptions so they do not instruct researchers to use removed normal surfaces;
  retain architecture/reproducibility statements and describe StudyWorkflow as programmatic/non-primary.

No change is recommended to schemas, saved Scenario/Condition examples, USD, stable paths,
`extension.py`, StudyService/PlatformRuntime, ScenarioManager, traffic, ego, perception, event scheduler,
Condition/WarningDecision/HMI, logger, devices, packaging or release version. If implementation finds one of
those files necessary, it is a design-scope deviation requiring Orchestrator review before editing.

### Technical sources / API assumptions

- No external API claim is needed. Current repository implementation and tests establish the only Kit
  assumptions used: one `ui.Window`, `ui` widget/model construction, one update-event subscription released
  by dropping its reference, and the existing StudyService/manager lifecycle. No NVIDIA/Omniverse/OpenUSD/
  PhysX documentation was consulted, and no version-specific API change is proposed.
- Local authoritative sources: `scenario_editor.py`, `scenario_model.py`, `scenario_manager.py`,
  `traffic_provider.py`, `ego_controller.py`, `ego_control_authority.py`, `perception.py`,
  `event_scheduler.py`, `trial_state.py`, `platform_runtime.py`, `study_service.py`, `condition_model.py`,
  `condition_manager.py`, `warning_decision.py`, `hmi.py`, `experiment_logger.py`, installed Condition JSON,
  and the existing tests/QA baseline. Version assumption remains the pinned current repository baseline
  `d38f29ae01b1c670eeb8e90c6ed005a7ba93ff23` / extension 0.8.0.

### Risks and assumptions

- Modality selection is intentionally limited to signatures already represented by installed Conditions.
  Supporting visual+tactile, audio+tactile or all-three requires an explicitly researcher-approved saved
  Condition; the implementation must block rather than synthesize or fall back.
- `tactile_adapter_example` does not actuate hardware in the baseline. The UI/monitor must say the backend is
  unavailable and logging must preserve `backend_status=false`; it must not imply delivered vibration.
- Audio depends on the existing Windows asynchronous tone backend and may report an execution error. The
  selected Condition and actual backend result must remain distinguishable.
- `front_gap_m` is distance, not time headway. Adding calculated headway would define a new measurement/DV
  and requires a separate researcher decision.
- A TOR based on TTC never fires when there is no valid closing same-lane front vehicle; disabling TOR while
  leaving after-TOR trial end enabled also prevents automatic completion. These are existing semantics and
  must remain visible through monitor/status, not silently corrected.
- Targeting a disabled traffic actor currently produces a validation warning, not an error, and the runtime
  ignores its speed command. Preserve this behavior unless the researcher separately approves a semantic
  change; show validation warnings in status so the researcher can correct the draft.
- Draft widget changes after START/RESET do not alter the applied trial. The panel should state this compactly
  or visually distinguish DRAFT versus APPLIED to avoid operator confusion, without adding a second
  lifecycle.
- Removing normal Studio/view access is a presentation change only. Programmatic StudyWorkflow tests and
  contracts must remain regression-clean so this UI task does not accidentally delete platform capability.
- The UI update callback currently owns monitor refresh at 4 Hz. Construction/re-enable must still create
  exactly one subscription and shutdown/stage replacement must release the old service/manager chain.

### Required automated tests

- Pure mapping tests for every exposed ego field, all six traffic entries and each named event field; assert
  fixed action types/after-event link, mirrored ego reference speed, preservation of hidden ego parameters
  and unrelated events, normalization to Scenario v2, and no Scenario-owned HMI data.
- Placement/validation regressions: Gap, TTC, Absolute Z, front/rear sign, impossible/non-closing TTC,
  negative speeds/trigger values, overlaps, target disabled/unknown, and deterministic six-actor ordering.
- Modality resolver tests for the five supported signatures and exact IDs/files; assert the loaded normalized
  Condition remains source-derived, fixed provider/no personalization, signature match, no file write, and
  explicit failure for unsupported signature, missing/malformed/mismatched file or invalid warning
  parameters. Verify no silent fallback.
- UI source/AST contract test that the normal hierarchy includes Trial Setup, Live Trial Monitor, Ego
  Vehicle, Traffic Vehicles, Takeover Event, Warning Modalities and the three lifecycle actions, and does not
  construct role switches, Study Studio, Lab Profile, Scene Manifest, bundle, Resolve/Arm/Preflight,
  explicit Scenario/Condition editors, preview/save/load/NEXT, density/spawn or developer controls.
- UI routing test that ScenarioEditor constructs `StudyService.for_stage`, never imports/constructs
  ScenarioManager directly, uses `prepare_trial` + `run`, `reset_trial`, `abort_trial`, and owns exactly one
  update subscription that is dropped on shutdown/stage change.
- Monitor formatter tests for exact values and `None`/missing/no-stage/no-manager cases: ego speed,
  front-gap distance, TTC, automation, TOR, last/fired events, trial state/time, actual HMI/backend and logger.
  Assert no world-mutation call and no calculated headway.
- Lifecycle facade tests for START/START, START/RESET/START, RESET-before-START, repeated RESET, repeated ABORT,
  ABORT then START, and shutdown with active logging; assert preserved trial number/active Condition on RESET,
  distinct non-overwriting log paths, active log finalization reasons, transient clearing and legal runtime
  states.
- Preserve all existing Scenario/Condition normalization, WarningPlan provenance/provider isolation,
  event timing, state-machine, traffic provider, ego authority, perception read-only, logger overwrite safety,
  stable-path, service/runtime, packaging and protected-domain tests. Run all four repository release-blocking
  commands before QA.

### Required Omniverse/runtime tests

1. Enable the extension on `scenes/highway_v4_physics.usda`; verify exactly one compact panel/window and one
   manager/update owner, all required sections/actions, all six named vehicles, and absence of every removed
   normal surface/control.
2. For each vehicle, apply a distinct valid enabled/lane/relation/Gap-or-TTC-or-Absolute-Z/speed combination;
   START and objectively compare Scenario snapshot, resolved initial pose, visibility/collision and kinematic
   movement. Disable selected actors and verify they are hidden/non-colliding/not perceived; verify no actor
   is created and all six stable prim paths remain.
3. Exercise ego Start Z/lane/speed/start-automated/lane-hold combinations and confirm reset pose, PhysX ego
   ownership, automation/manual state and lane/speed behavior without exposing or altering controller gains.
4. Exercise time-triggered and TTC-triggered hazard/TOR, each target actor, target speed/rate, release true and
   false, auto-end enabled/disabled and end delay. Compare scheduler timestamps, traffic speed ramp,
   authority provenance, state transitions, timeline stop and logs.
5. Run each supported modality signature. Verify exact saved Condition ID/snapshot, WarningPlan provenance,
   visual/audio behavior and actual HMI record. For tactile, verify request/logging plus explicit unavailable
   backend rather than claiming physical delivery. Run the no-warning Condition and verify TOR/automation
   behavior is unchanged with no presented modality. Attempt each unsupported signature and a missing or
   mismatched Condition file and verify START is blocked with no fallback or partial run.
6. Compare monitor values to authoritative manager/perception snapshots during READY, automated, hazard,
   TOR, manual, complete and aborted states. Include first frame, no same-lane front actor and non-closing
   traffic; verify distance/TTC show unavailable rather than zero and the monitor performs no mutation.
7. Exercise START twice, repeated RESET, reset during active hazard/visual/audio output, RESET then START,
   repeated ABORT, ABORT then START, automatic complete and extension shutdown during a run. Verify exact
   deterministic poses/events, cleared HMI/perception/history, applied Condition preservation, correct
   final-state/reason records and unique non-overwritten log files.
8. Close/change/reopen the stage and disable/re-enable the extension repeatedly. Verify old UI and both UI/
   manager subscriptions disappear, audio/visual outputs clear, traffic/ego ownership releases, no legacy
   controller co-runs, and the new instance reconnects once.
9. Run full applicable baseline regression because this panel crosses UI, traffic, ego, event, Condition/HMI,
   perception, lifecycle and logging integration. No required runtime item may remain `NOT_EXECUTED`.

### Edge cases

- No stage/wrong stage/missing stable prim; stage replaced while manager exists.
- Blank participant/session, trial number below 1, invalid numeric fields and manager/Condition validation
  errors; START must not partially apply/run/log.
- All traffic disabled; no same-lane front actor; actor between lanes/off road; equal/non-closing speeds;
  TTC placement impossible; overlapping placements; values outside the warning-only road range.
- Hazard target disabled; hazard disabled; TOR disabled; trial end enabled without a TOR; simultaneous hazard
  and TOR in one scheduler update; zero-time triggers; event order preserved.
- Automation initially off; TOR release true when already manual; TOR release false while automated; reset in
  the one-frame TOR state.
- Warning none, warning visual, audio, visual+audio and tactile; unsupported combinations; saved Condition
  missing/malformed/edited to a different signature; audio backend failure; tactile backend disconnected.
- Draft controls edited while RUNNING or after RESET; applied world must remain unchanged until next START.
- Log filename collision/repeated same participant-session-condition-trial; reset/abort/shutdown must create or
  finalize unique evidence and never overwrite participant data.
- Repeated build/shutdown, repeated stage bind/unbind and exceptions during shutdown; no duplicate callbacks,
  stale managers, visible warning window or active sound.

### Unresolved researcher-controlled decisions

None blocks this reuse-only design. The panel deliberately does not expose unsupported tactile combinations
or calculate time headway. If the researcher requires visual+tactile, audio+tactile, all-three delivery, a
new warning message/parameter, or a time-headway measure, that is a separate researcher-controlled Condition
or dependent-variable decision and must not be inferred under TASK-0015.

### Research handoff

`RECOMMEND_DESIGN_REVIEW`

## 8. Orchestrator design decision

**Decision:** APPROVED
**Approved design revision:** TASK-0015-R2
**Acceptance criteria frozen:** YES

Approve the Research Agent's recommended single-panel design and exact mappings in Section 7. The UI must
remain a thin client over `StudyService`; the new pure mapper may clone/normalize draft Scenario values and
resolve exact saved Conditions but must not own runtime state or write files. Only the five installed
Condition signatures are authorized. Unsupported modality combinations must fail explicitly. `front_gap_m`
must be presented as front gap/distance, not as a newly defined headway measure. The exact file scope in
Section 3 is frozen. Any need to edit a protected runtime/schema/Condition/scene/harness file is a
`DESIGN_BLOCKER` and returns to the Orchestrator before that edit.

R2 changes no product design, acceptance criterion or candidate file. It supersedes only the frozen Pre-QA
gate artifact after v1 correctly failed closed: PREQA-002 lacked the required `file#test_name` selector and
PREQA-006/007/008/009/013 invoked discovery-only test modules as dotted imports. Anchor v1 and its
`PRE_QA_NOT_READY` evidence are preserved. Anchor v2 uses the exact named UI-contract test and the harness's
supported `discover:tests/<exact_file>.py` targets; it does not weaken or remove any substantive check.
## 9. Implementation record

**Implementation Agent status:** COMPLETE

### Files changed

- `extension/llm_pda.simulator/llm_pda_simulator/scenario_editor.py`
- `extension/llm_pda.simulator/llm_pda_simulator/researcher_control.py` (new)
- `tests/test_researcher_control.py` (new)
- `tests/test_study_workflow.py`
- `extension/llm_pda.simulator/docs/README.md`
- `docs/UI_GUIDELINES.md`
- `docs/U2_WORKFLOW.md`
- `docs/tasks/active/TASK-0015-researcher-control-panel-redesign.md` (status and Section 9 only)

### Implementation summary

- Replaced the normal multi-surface editor with the approved single fixed-scene researcher panel containing
  Trial Setup, Live Trial Monitor, Ego Vehicle, exactly six Traffic Vehicle frames, Takeover Event, Warning
  Modalities and the three lifecycle actions.
- Kept `StudyService.for_stage(stage)` as the sole UI facade, preserved lazy stage binding and shutdown, and
  retained exactly one 250 ms UI update subscription.
- Added an Omniverse-independent pure mapper that normalizes Scenario v2, updates only approved ego/traffic/
  named-event fields, preserves hidden ego parameters and unrelated events, fixes action types/after-event
  linkage, mirrors ego reference speed and excludes Scenario-owned HMI data.
- Added an exact signature-to-file resolver for the five authorized installed saved Conditions. It reads only
  the mapped path, validates schema/ID/fixed provider/no personalization/parameters/signature, and blocks
  unsupported, missing, malformed, invalid or mismatched selections without fallback or writes.
- Preserved draft-versus-applied lifecycle behavior: START samples the draft; RESET-before-first-prepare may
  prepare the draft; all later RESET operations reuse applied Scenario/Condition snapshots; ABORT/STOP and
  shutdown remain delegated to the existing manager chain.
- Added a read-only formatter for authoritative trial/perception/event/HMI-backend/logger fields. It labels
  `front_gap_m` as front gap/distance, displays unavailable values explicitly and calculates no headway.
- Updated researcher-facing workflow documentation while retaining StudyWorkflow as an unchanged
  programmatic, non-primary capability.

### Tests added/updated

- Added pure Scenario mapping coverage for every exposed ego field, all six ordered traffic actors, all named
  events, fixed action/link semantics, hidden-value preservation, unrelated-event preservation, normalization
  and removal of legacy Scenario HMI data.
- Added placement and current-manager validation regressions for Gap/TTC/Absolute Z, front/rear sign,
  impossible/non-closing TTC, negative values, overlap, disabled and unknown event targets.
- Added all five saved-Condition mapping/resolution cases, no-write evidence and explicit unsupported,
  missing, malformed, mismatched and invalid-file failures.
- Added monitor formatting coverage for no stage/no manager, unavailable values, authoritative measurements,
  TOR/automation/events, actual HMI backend outcomes and logging state.
- Added StudyService lifecycle routing coverage and UI source/AST contracts for hierarchy, removed surfaces,
  facade-only routing, one released update subscription and read-only monitoring.
- Replaced only the obsolete GUI-construction assertion in `tests/test_study_workflow.py`; all protected
  programmatic StudyWorkflow tests remain intact.

### Commands executed

- `python -m py_compile extension/llm_pda.simulator/llm_pda_simulator/researcher_control.py extension/llm_pda.simulator/llm_pda_simulator/scenario_editor.py` - PASS.
- `python -m unittest tests.test_researcher_control tests.test_study_workflow -v` - PASS, 32 tests.
- One intermediate hand-picked multi-module `python -m unittest ...` invocation produced five import errors
  because those legacy test modules import `_bootstrap` only in discovery mode; the same modules and all
  repository tests subsequently passed under the mandated discovery command below.
- `python tools/validate_project.py` - PASS: v0.8.0, 31 Python modules compiled, 8 scenarios, 5 conditions.
- `python tools/validate_usd_paths.py scenes/highway_v4_physics.usda` - PASS using the USDA text fallback.
- `python -m unittest discover -s tests -v` - PASS, 221 tests.
- `python tools/build_extension.py` - PASS; produced `dist/llm_pda.simulator-0.8.0.zip`, containing both
  `scenario_editor.py` and `researcher_control.py`.
- `git diff --check` - PASS.

### Deviations / blockers

- No design deviations or blockers.
- No protected runtime/schema/Condition/scene/harness file was edited. The approved Pre-QA anchor and frozen
  obligation block/digest were not edited.
- Real Omniverse/runtime acceptance was not executed by Implementation; it remains required for independent
  QA. The Implementation Agent did not run the anchored Pre-QA gate.

### Implementation handoff

`READY_FOR_PRE_QA: YES`

## 10. QA record

**QA Agent status:** FAILED
**QA cycle:** 0
**Overall verdict:** FAIL

### Automated/offline validation

- Independent frozen-gate verification: `PRE_QA_READY`; supplied canonical anchor SHA-256
  `9a3b17f18096650f34f8d5f9effae1dc8d2d4aa2f20c8bdcda08422927ac529b`, exact
  TASK-0015-R2 approval tuple, candidate-obligation digest and all 48 required obligations matched.
- `python tools/validate_project.py` - PASS: v0.8.0, 31 Python modules, 8 scenarios, 5 Conditions.
- `python tools/validate_usd_paths.py scenes/highway_v4_physics.usda` - PASS using USDA text fallback.
- `python -m unittest discover -s tests -v` - PASS, 221 tests.
- `python tools/build_extension.py` - PASS; `dist/llm_pda.simulator-0.8.0.zip` produced.
- Approved candidate scope, protected-path diff and `git diff --check` integrity - PASS.

### Omniverse/runtime environment

- application/build: real local `llmpda.sim` Kit 110.2 via
  `D:\ov\kit-app-template\_build\windows-x86_64\release\kit\kit.exe` and
  `D:\ov\kit-app-template\_build\windows-x86_64\release\apps\llmpda.sim.kit`
- scene: `scenes/highway_v4_physics.usda`
- Tier 2 smoke: PASS, run `20260919T195254744Z-24de53abb6824fc98ab02047aa889b22`; 10/10 checks,
  repository extension provenance, scene/load/play/stop/reopen, lifecycle evidence and observer cleanup passed;
  natural exit 0, no forced termination.
- Tier 3: FAIL at first failing assertion, run
  `20260919T201108493Z-f859bf8b7a7f46d5b822d9a1ae752c7d`; 23 checks passed before one QA-oracle
  failure; natural exit 1, no forced termination. Strict stop applied. Tier 4 `NOT_EXECUTED`.

### Regression tests

- Passed before strict stop: real repository extension and fixed scene; one actual compact panel/window and
  one update subscription; required controls and exactly six stable traffic actors; removed-surface runtime
  state absent; six-actor deterministic movement/no-spawn; disabled-actor hiding; PhysX ego mapping and
  automation/manual start; authoritative read-only monitor; time hazard/TOR/release/auto-end for all six
  targets; TTC-trigger ordering; unique complete-run logs.
- Full baseline helper and remaining downstream regression were `NOT_EXECUTED` after the Tier 3 failure.

### Feature tests

- Passed before strict stop: exact saved no-warning, visual, audio, visual+audio and tactile Conditions;
  fixed WarningPlan provenance; actual HMI/backend records including explicit unavailable tactile backend;
  unsupported visual+tactile selection blocked with no fallback; monitor unavailable values rendered
  explicitly; RESET observed READY, HMI cleared, applied Condition preserved, logger inactive, and the log
  finalized `ABORTED` / `researcher_reset_trial`.

### Edge/adversarial tests

- Tier 4 `NOT_EXECUTED` because strict-tier policy required stopping at the Tier 3 failure.

### Evidence/logs

- Evidence root: `docs/qa/evidence/TASK-0015/qa_cycle_0/`.
- Summary: `docs/qa/evidence/TASK-0015/qa_cycle_0/qa_summary.json`.
- Independent gate and Tier 1: `pre_qa_independent.log`, `tier1_validate_project.log`,
  `tier1_validate_usd_paths.log`, `tier1_unittest_discover.log`, `tier1_build_extension.log`,
  `tier1_scope_diff_integrity.json`.
- Tier 2 raw evidence/logs:
  `tier2_smoke/20260919T195254744Z-24de53abb6824fc98ab02047aa889b22/`.
- Tier 3 raw evidence/logs:
  `tier3_kit/20260919T201108493Z-f859bf8b7a7f46d5b822d9a1ae752c7d/` and
  `tier3_launcher.log`.

### Failure details

- Failed test: `reset_during_hmi_deterministic_cleanup`.
- Expected by the probe: reset positions equal a baseline sampled immediately after TOR.
- Observed: reset correctly returned all six actors to the applied Absolute-Z starts
  (`6000`, `-2500`, `8000`, `-3000`, `10000`, `-3500` stage units), while the probe's baseline had been
  sampled after traffic had already moved. All other conjuncts passed: `READY`, time `0.0`, cleared HMI,
  preserved `fixed_visual_audio`, inactive logger, and `ABORTED` / `researcher_reset_trial` finalization.
- Minimum repro: run
  `powershell -File docs/qa/evidence/TASK-0015/qa_cycle_0/run_task_0015_probe.ps1 -Tier 3` and inspect the
  named assertion in the recorded run. This is a QA-oracle error, not evidence of a candidate reset defect.
- Strict stop: no probe repair, self-retry, full-baseline continuation or Tier 4 execution in cycle 0.

### Failure classification recommendation

`TEST_ERROR` - the QA probe compared reset coordinates with moving post-TOR coordinates instead of the
applied start pose. Recommended route: QA Agent in a new orchestrator-authorized QA cycle; candidate production
and implementation-test files require no change based on this failure.

### QA repair/retry cycle 1

**QA Agent status:** FAILED
**QA cycle:** 1
**Overall verdict:** FAIL

- Authorized route: `QA_AGENT_TEST_REPAIR_CYCLE_1`; retry counter `1 / 3`.
- Cycle-0 evidence remains preserved unchanged. Candidate and all protected artifacts remain frozen.
- New evidence root: `docs/qa/evidence/TASK-0015/qa_cycle_1/`.

#### Independent anchor, candidate, and reused-checkpoint verification

- PASS: independently canonicalized anchor SHA-256 exactly matched the externally supplied
  `9a3b17f18096650f34f8d5f9effae1dc8d2d4aa2f20c8bdcda08422927ac529b`; the exact
  TASK-0015-R2 approval tuple, candidate-obligation digest
  `190801ff4d4254fdcedb1d2a59ca427c8e33c5b5f8ca78ef9905f3be17dbe87c`, and all 48
  frozen obligations matched preserved `PRE_QA_READY` evidence.
- PASS: the approved seven-file candidate scope matched exactly, candidate fingerprint aggregate
  `a6c583da099a7b67be86191015c02d202f8af7fe8700aa36ada2c11efabe41f4` was unchanged,
  packaged extension bytes matched the current runtime files, and the protected tracked diff was empty.
- Tier 1: `PASS_REUSED` from cycle 0, commit `d38f29ae01b1c670eeb8e90c6ed005a7ba93ff23`:
  four release-blocking commands, 221 tests, and scope/diff integrity. It was not rerun, per explicit
  researcher direction.
- Tier 2: `PASS_REUSED` from cycle-0 real-Kit run
  `20260919T195254744Z-24de53abb6824fc98ab02047aa889b22`: 10/10 checks, exit 0, no forced
  termination, with the same Kit executable and experience still present. It was not rerun, per explicit
  researcher direction.

#### Corrected failure and Tier 3

- Corrected focused failure PASS: real-Kit run
  `20260919T201900815Z-43fbe14af39249819fd4f7c694a2f585`, 3/3 checks, natural exit 0,
  no forced termination. `reset_during_hmi_deterministic_cleanup` compared all six reset poses with the
  applied configured starts and also verified READY, cleared HMI, preserved Condition, inactive logger,
  and `ABORTED` / `researcher_reset_trial` finalization.
- Tier 3 PASS: real-Kit run `20260919T201919786Z-f5a3399076114f6ab9685944ded81b93`,
  26/26 task checks plus 10/10 full baseline regression checks; natural exit 0, no forced termination,
  no unexpected errors.
- Tier 3 covered repository/runtime provenance; real `scenes/highway_v4_physics.usda`; actual compact
  single-panel UI and absence of removed surfaces; all six traffic controls, movement, no-spawn and
  disable behavior; PhysX ego automation/manual control; authoritative read-only monitor; time and TTC
  hazards/TOR/release/end; all five exact saved Conditions and explicit unsupported-selection blocking;
  actual HMI/backend records; logging, unique non-overwriting files, reset/restart/abort, stage reopen,
  shutdown, and baseline disable/re-enable ownership.
- Application/build: real local `llmpda.sim` Kit 110.2 via
  `D:\ov\kit-app-template\_build\windows-x86_64\release\kit\kit.exe` and
  `D:\ov\kit-app-template\_build\windows-x86_64\release\apps\llmpda.sim.kit`.

#### Tier 4 strict failure

- Tier 4 FAIL at the first new failing assertion, real-Kit run
  `20260919T202118661Z-78f0739271084dfa96bd484fed8b73ea`; 14 adversarial checks passed before
  `reenable_no_duplicate_ui_or_callback` failed. The process exited 1 naturally; it was not forcibly
  terminated and no Kit process remained.
- Passed before strict stop: all unsupported modality signatures; missing/mismatched Conditions; invalid
  identity, trial number and numeric inputs; impossible nonclosing TTC; reset-before-start and repeated
  reset; draft immutability; repeated abort/restart/nonoverwrite; stage close, wrong-stage blocking and
  stage reopen; disable-during-run cleanup with `ABORTED` / `extension_shutdown` logging.
- Minimum assertion: expected one newly re-enabled `ScenarioEditor`, one visible researcher-control window,
  and one update subscription. Observed `enable=true`, `editors=0`, `windows=1`.
- Minimum repro: run
  `powershell -File docs/qa/evidence/TASK-0015/qa_cycle_1/run_task_0015_probe.ps1 -Tier 4` and inspect
  `tier4_kit/20260919T202118661Z-78f0739271084dfa96bd484fed8b73ea/task_0015_evidence.json`.
- Strict stop applied: QA did not alter the probe or rerun Tier 4. The downstream
  `repeated_reenable_single_owner` check is `NOT_EXECUTED` because it followed the first failing assertion.
  The requested final confidence smoke was omitted because the researcher explicitly directed that Tier 2
  not be rerun for this unchanged candidate.

#### Failure classification recommendation

`TEST_ERROR` - the Tier 4 probe retained the pre-disable `scenario_editor` module/class reference and used
`isinstance` after the extension had been unloaded and re-imported. The re-enabled extension logged successful
startup and exposed exactly one visible researcher-control window, while the independently executed Tier 3
baseline `extension_disable_reenable_no_duplicate_or_stale_runtime` check passed in this same QA cycle. The
stale class identity therefore failed to discover the new editor instance; this evidence does not establish a
candidate production defect. Return to the Orchestrator; no QA self-repair or retry is authorized in this cycle.

#### Cycle-1 evidence/logs

- Summary: `docs/qa/evidence/TASK-0015/qa_cycle_1/qa_summary.json`.
- Anchor/candidate/reuse verification: `independent_reuse_verification.json`.
- QA-only probe delta: `task_0015_kit_probe.py`; focused correction probe/launcher:
  `task_0015_reset_probe.py`, `run_task_0015_reset_probe.ps1`.
- Corrected failure raw evidence:
  `corrected_failure_kit/20260919T201900815Z-43fbe14af39249819fd4f7c694a2f585/`.
- Tier 3 raw evidence: `tier3_kit/20260919T201919786Z-f5a3399076114f6ab9685944ded81b93/`
  and `tier3_launcher.log`.
- Tier 4 raw evidence: `tier4_kit/20260919T202118661Z-78f0739271084dfa96bd484fed8b73ea/`
  and `tier4_launcher.log`.
- Post-run candidate/protected-scope/process integrity: `post_run_integrity.json`.

### QA repair/retry cycle 2

**QA Agent status:** PASSED
**QA cycle:** 2
**Overall verdict:** PASS

- Authorized route: `QA_AGENT_TEST_REPAIR_CYCLE_2`; retry counter `2 / 3`.
- Cycles 0 and 1 remain preserved unchanged. Candidate and all protected artifacts remain frozen.
- New evidence root: `docs/qa/evidence/TASK-0015/qa_cycle_2/`.

#### Independent provenance and reused checkpoints

- PASS: independently computed canonical anchor SHA-256 exactly matched externally supplied
  9a3b17f18096650f34f8d5f9effae1dc8d2d4aa2f20c8bdcda08422927ac529b. The exact
  TASK-0015-R2 approval tuple, candidate-obligation digest
  190801ff4d4254fdcedb1d2a59ca427c8e33c5b5f8ca78ef9905f3be17dbe87c, all 48
  obligation IDs/pass states, and preserved PRE_QA_READY evidence matched.
- PASS: all seven approved candidate fingerprints matched aggregate
  a6c583da099a7b67be86191015c02d202f8af7fe8700aa36ada2c11efabe41f4; approved scope
  was exact and the protected tracked diff was empty before and after runtime.
- Tier 1: PASS_REUSED from cycle 0, commit d38f29ae01b1c670eeb8e90c6ed005a7ba93ff23:
  all four release-blocking commands, 221 unit tests and scope/diff integrity. Not rerun per researcher direction.
- Tier 2: PASS_REUSED from cycle-0 real-Kit run
  20260919T195254744Z-24de53abb6824fc98ab02047aa889b22: 10/10 checks, exit 0, no
  forced termination. Not rerun per researcher direction.
- Tier 3: PASS_REUSED from cycle-1 real-Kit run
  20260919T201919786Z-f5a3399076114f6ab9685944ded81b93: 26/26 task checks plus
  10/10 full applicable baseline regression checks, exit 0, no forced termination or unexpected errors.
- The first 14 unaffected Tier-4 checkpoints from cycle-1 run
  20260919T202118661Z-78f0739271084dfa96bd484fed8b73ea were accepted only after source
  evidence hashing and the independent unchanged-candidate verification. The corrected cycle-2 run also
  reconfirmed these prerequisite checks before reaching the repaired and remaining assertions.

#### Corrected Tier 4 and overall coverage

- Tier 4 PASS: fresh real-Kit run 20260919T203200048Z-9bf2a524a9d14aff8ffafd182c79a2c9,
  16/16 checks, natural exit 0, no timeout, no forced termination, no unexpected errors, stage closed,
  timeline stopped and no residual Kit process.
- The corrected reenable_no_duplicate_ui_or_callback assertion resolved the current post-reload
  scenario_editor.ScenarioEditor identity and verified exactly one live editor, one visible window and
  one update subscription. The remaining repeated_reenable_single_owner case passed after two more
  disable/re-enable cycles. No required Tier-3 or Tier-4 case remains NOT_EXECUTED.
- Regression/feature coverage includes the actual compact UI and removed-surface absence; exactly six
  deterministic traffic actors; PhysX ego automation/manual transfer; time/TTC hazard, TOR, release and
  end behavior; all five exact saved Conditions plus unsupported-selection blocking; authoritative monitor;
  actual HMI/backend records; unique logging, reset/restart/abort/shutdown; stage close/reopen; invalid input,
  missing/mismatched Condition and impossible-TTC blocking; repeated reset/abort/re-enable; draft immutability;
  and single lifecycle ownership without stale callbacks.
- Application/build: real local llmpda.sim Kit 110.2 via
  D:\ov\kit-app-template\_build\windows-x86_64\release\kit\kit.exe and
  D:\ov\kit-app-template\_build\windows-x86_64\release\apps\llmpda.sim.kit.
  Scene: scenes/highway_v4_physics.usda.
- Permitted limitation: no final confidence smoke was run because the researcher explicitly directed that
  Tier 2 not be rerun for this unchanged candidate. This leaves no required runtime acceptance case unexecuted.

#### Cycle-2 evidence/logs

- Summary: docs/qa/evidence/TASK-0015/qa_cycle_2/qa_summary.json.
- Independent anchor/candidate/reuse verification: independent_reuse_verification.json.
- QA-only correction provenance: probe_delta.json, task_0015_kit_probe.py,
  run_task_0015_probe.ps1.
- Tier 4 raw evidence/logs:
  tier4_kit/20260919T203200048Z-9bf2a524a9d14aff8ffafd182c79a2c9/ and
  tier4_launcher.log.
- Post-run candidate/protected-scope/process integrity: post_run_integrity.json.

## 11. Orchestrator routing decision

**Route:** USER_ACCEPTED_AFTER_RESEARCHER_REVIEW

**QA-triggered repair/retry cycles used:** 2 / 3

**Retry circuit breaker:** OPEN

Reason/evidence:

Initial QA cycle 0 and repair cycle 1 FAIL evidence remain preserved. Both were classified and routed as
QA-only `TEST_ERROR` with no production or implementation-test change: cycle 0 compared reset against
post-motion traffic positions; cycle 1 used a stale pre-reload class identity after extension re-import.

QA repair cycle 2 independently verified the exact TASK-0015-R2 anchor, all 48 obligations, seven unchanged
candidate fingerprints, exact approved scope and empty protected diff. Per explicit researcher direction,
unchanged Tier 1 and Tier 2 checkpoints were recorded `PASS_REUSED`; full Tier 3 from cycle 1 was also
validly reused. Fresh corrected Tier 4 run
`20260919T203200048Z-9bf2a524a9d14aff8ffafd182c79a2c9` passed 16 / 16, exited naturally 0,
reported no unexpected errors or forced termination, left no residual Kit process, and left no required
`NOT_EXECUTED` case. Overall independent verdict: PASS. Evidence:
`docs/qa/evidence/TASK-0015/qa_cycle_2/qa_summary.json`. PASS permits researcher testing, not a validated
tag or release.
## 12. Researcher handoff

**Ready for researcher:** YES

Release-candidate artifact:

- `dist/llm_pda.simulator-0.8.0.zip`
- SHA-256: `a0bb0c6ebcbd6f1f293ff0ad80212fba4361ebe33aa752aca02083428e86c94a`

Implemented one fixed-scene researcher control panel with Trial Setup, compact read-only monitoring, existing
ego controls, exactly six existing traffic-vehicle controls, existing hazard/TOR/release/trial-end controls,
exact saved-Condition-backed Visual/Audio/Tactile selectors, and START/RESET/ABORT. Normal Study Studio,
Participant/Observer switching, Lab Profile, Scene Manifest, bundle, Resolve/Arm/Preflight/Authoring,
explicit Scenario/Condition editor and developer workflow controls are no longer constructed. Core runtime,
schemas, saved Conditions, scene/USD, traffic, ego, perception, WarningPlan/HMI, logger and ownership paths
remain unchanged.

Independent QA: cycle 2 PASS after two preserved QA-oracle TEST_ERROR cycles; Tier 1 four blocking commands
and 221 tests PASS_REUSED from the unchanged candidate, Tier 2 real Kit smoke PASS_REUSED, Tier 3 26 / 26 plus
10 / 10 baseline PASS_REUSED, fresh Tier 4 16 / 16 PASS. No required runtime case remains unexecuted.

Known approved limitations: the baseline tactile Condition records a request but reports unavailable without a
connected tactor backend; unsupported Visual+Tactile, Audio+Tactile and all-three combinations block START
because no approved saved Condition exists; the monitor reports front gap/distance, not a newly defined time
headway; actual audio backend failure remains visible in HMI/log evidence.

Manual acceptance steps:

1. Import `dist/llm_pda.simulator-0.8.0.zip` into the intended Kit/lab setup and open
   `scenes/highway_v4_physics.usda`. Verify one compact researcher panel and no removed Studio/role/editor
   surfaces.
2. Enter participant/session/trial IDs; configure ego and all six existing traffic actors with representative
   lane, relation, Gap/TTC/Absolute-Z and speed values. START and compare the live monitor with actual state.
3. Exercise hazard and TOR time/TTC triggers, target speed/rate, automation release on/off and trial auto-end.
   Confirm RESET restores deterministic applied state and ABORT / STOP safely finalizes the active log.
4. Run no-warning, Visual, Audio, Visual+Audio and Tactile selections. Confirm the exact saved Condition ID,
   WarningPlan/HMI result and backend status in the monitor/log. Confirm an unsupported tactile combination
   blocks START without fallback.
5. Confirm repeated runs create unique non-overwritten log files, then explicitly accept or reject TASK-0015.
## 13. Researcher decision

`USER_ACCEPTED`

Notes:

**Accepted:** 2026-09-19

The researcher explicitly reviewed the Researcher Control Panel in Omniverse and accepted the
implementation. This acceptance applies to TASK-0015 only. The accepted release-candidate artifact remains
`dist/llm_pda.simulator-0.8.0.zip` with SHA-256
`a0bb0c6ebcbd6f1f293ff0ad80212fba4361ebe33aa752aca02083428e86c94a`; the final independent QA record
remains `docs/qa/evidence/TASK-0015/qa_cycle_2/qa_summary.json` with SHA-256
`78d53de899afdd545fe0bbc9e8748810cdd5b45b4e23b6c6d45cec6ceb64cddf`.

The prior TASK-0016 numbering attempt was not a separate task. Its stale ignored evidence tree was removed
during acceptance finalization so this implementation has one authoritative ID and history: TASK-0015.
The TASK-0015 manifest, both frozen Pre-QA anchors, failed and passing readiness evidence, and QA cycles 0-2
remain preserved. No production, implementation-test, schema, scene, Condition, runtime, or QA-result file
was changed during acceptance finalization. Per the researcher's earlier direction, unchanged Tier 1 and
Tier 2 results were not rerun. No next task, merge, tag, release, or push was started; the branch is prepared
for a normal commit after this manifest is archived under `docs/tasks/completed/`.
