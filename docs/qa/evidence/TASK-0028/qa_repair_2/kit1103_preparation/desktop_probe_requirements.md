# Concrete desktop probe preparation and remaining admission gaps

No tests, native runs, gate, installs or verdict executed. `desktop_regression_probe.py` and
`desktop_regression_runner.py` are unexecuted preparation, not a ready runtime entry. Final syntax/self-test
and live preflight await Root-reviewed phaseB receipt + fresh supplemental readiness and exact delegation.
They contain no native module-load imports, scheduled task or service/manager constructor. `run_suite` and the
runner CLI deliberately refuse automatic execution until the missing assembly/reference/fixture approvals exist.

## Reusable evidence and limits

| Existing artifact/interface | Safe preparation use | Limitation / work required before dispatch |
|---|---|---|
| `tools/qa/kit_runtime_probe.py`, `run_runtime_probe.ps1` | Public stage/app/timeline observations, independent lifecycle/raw-log preservation; preserve files unchanged. | Required checks cover scene/timeline/reopen, not full START/TOR/PhysX/scientific trial acceptance. Runner has110.2 default paths; new identity must be supplied explicitly under phaseB, not silently reused. |
| `tools/qa/task_0003_traffic_probe.py` | Read-only actor observations; existing count/kinematic/collision checks and traffic movement0.05m/reset0.01m tolerance provenance can be proposed only for their exact original traffic scope. | Tolerances are not ego/PV/steering/TTC or cross-version scientific acceptance tolerances. Its six-traffic fixture cannot validate arbitrary saved cases with actors disabled. Do not import auto-running portions or transplant controller writes. |
| TASK0024 `qa_cycle_6/task_0024_remaining_probe.py` | Existing Connector/Secret bounded local provider-fixture semantics and recorded warning/digest/backend/logger expectations are useful design references. | It constructs ScenarioManager, shortens event triggers, patches logger EXPERIMENT_DIR, mutates conditions/internal HMI backends and uses private drains/TOR triggers. **Do not execute wholesale** for unchanged-science migration proof. Rebind only reviewed fixture semantics through real sole public service; dedicated QA external fixtures need their own explicit approval, never claimed as unchanged saved-condition traces. |
| StudyService `prepare_trial`, `prepare_warning`, `run`, `reset_trial`, `abort_trial`, `complete_trial`, `trial_status`, `preparation_status`, `status/events`, `configured_output_location`, `shutdown` | Existing public control/status facade; trial_status supplies real automation/perception/events/Condition/HMI/backend/logger observations. | No public live-owner getter in normal extension. Extension privately owns ScenarioEditor; editor.manager is a public attr, but its lazy `_ensure_manager` is a private project assembly method. Root has **not** approved calling it. No constructor/fallback/duplicate manager in the new probe. |
| Public configuration `load_configuration`, `canonical_json`, `materialize_scenario/condition`, `save_configuration_as` | Supported pure/normal filesystem config boundaries; use exact pinned existing TASK0021 saved v1/v2 fixtures for proposed load/materialization/roundtrip/non-overwrite cases. | Fixtures must be selected/hash-frozen individually after review, against exact unchanged installed Condition directory. Native UI Load/Save and draft/apply parity need admitted normal editor or owner UI evidence; pure roundtrip cannot claim UI acceptance. No previous fixture overwrite. |

## Exact proposed saved-case matrix

Core has eleven proposed cases, with byte-pinned files and no edits to scenario name/events/seed/Condition:

1. `ego_automation_test` / fixed_visual_only — target lane/speed/steering and actual PhysX/world observation; no event trigger invented.
2. `perception_ttc_test` / fixed_visual_only — actual traffic/gap/closing speed/TTC and read-only observation.
3. `example_lead_vehicle` / fixed_visual_only — legacy normalization and disabled/default event semantics.
4. `m5_event_demo` / fixed_visual_only — saved6s brake,5s TTC threshold and12s after-TOR end.
5. `m5_event_demo_v2` / fixed_visual_only — original saved enabled events, without shortening.
6. `m6_logging_demo` / fixed_visual_only — event trace plus actual complete/reset/abort logger proof.
7. `m7_hmi_demo` / fixed_visual_only — exact saved Scenario versus explicit saved Condition separation; legacy inline-HMI normalization needs an additional separately specified raw-condition=None case, not silently equated to this explicit Condition case.
8. `m8_condition_demo` / fixed_visual_only.
9–11. `m8_condition_demo` / fixed_audio_only, fixed_visual_audio, no_warning_control — actual selected delivery/no-warning behavior and takeover regardless of HMI.

`tactile_adapter_example` requires explicit required-backend scope and actual device/adapter proof, not a successful
mock warning record. Existing external/selection/update/failure/delayed/reset fixture coverage remains mandatory
as applicable; it is **not implemented/claimed covered** by the eleven saved cases. Separate configuration,
legacy default, abort/reset-mid-HMI, re-enable, duplicate owner, collision/non-overwrite, full external-provider
and final-confidence subprobes must be completed/reviewed before baseline PASS is possible. Partial case PASS
is explicitly `PASS_CASE_PENDING_FULL_MATRIX`, never full migration or Task3 approval.

## Admission and logging authority needed

Research/Root must choose and approve one binding. Preferred: normal owner Connect action creates the existing
service; approved **read-only project-object observation** borrows it, then only public service methods drive
cases. Any gc/object observation must have exact project class/module/path/type/sole-owner guards and be labeled
whitebox QA admission, not a public product API or vendor introspection. Private `_ensure_manager` call is not
approved. Alternative public `StudyService.for_stage` assembly is possible only if Research proves no live editor
service/controller and exclusive ownership/cleanup, and Root explicitly approves; current probe never constructs
one. No new production getter or private callback patch. Missing/ambiguous owner fails admission honestly.

Use participant_id `QA_TASK0028_MIGRATION`, fresh run UUID/session and unique per-case trial numbers; exact saved
condition_id. Read `service.configured_output_location()` and freeze its canonical root. Existing default is
`C:/Users/Dhru/LLM_PDA_Simulator_Data/experiments`. Root must authorize the exact new developer session subtree
and allowed runtime filesystem access before participant-mode logger tests; no logger module patch, user-root
override or existing participant overwrite. Refuse an existing session before any preparation and use the real
logger's normal unique reservation semantics. Public logger status yields current/last saved file paths; copy
only exact owned session files into new evidence, preserving original bytes and complete/reset/abort metadata.

## Assertions and references

Core assertion provenance is written beside each result: exact saved enabled event IDs, public RUNNING receipt,
monotonic simulation time, saved TOR release_automation, selected fixed message/history count, prepared fixed
plan/readiness, reset clock/HMI clearing, actual logger inactivity/owned output paths, protected disk hashes.
Collect actual raw Condition/WarningPlan/backend result and CSV/event/frame/time metadata for the stronger
HMI/semantic/timing assertions. Metadata/history count alone is not heard-audio or physical tactile proof.

Scientific numeric checks and reset equivalence are deliberately provided by a separately reviewed evaluator
with exact existing reference/tolerance provenance, **not new constants**. Current core refuses missing reference.
No old complete110.2 physics/science equivalence trace has been established by Task1 timeline foundation smoke.
Use saved configs/current accepted assertions and matched authoritative control cases; uncertain speed/lane,
steering, event-frame timing, TTC or cross-version PhysX differences require Research/Root resolution. Existing
traffic tolerances cannot be widened or used as universal scientific thresholds. Record actual movement/velocity/
control/perception values at comparable simulation-time/frame provenance; no QA transform/velocity/input write.

Proposed per-case collection ceiling for Root freeze:180s wall,120s simulation,18,000 update calls, at most2,048
detached state samples, record-on-change/checkpoint rather than expensive per-frame file writes. These are QA
scheduling limits, not a permission to shorten configured scenario times. Failure to reach a saved trigger/end
within the reviewed window is explicit FAIL/NOT_EXECUTED. Normal stop/cleanup retains existing30s deadline,
natural exit30s, candidate/QA callbacks0, exact owned-birth absence and no inherited110.2 exception. Receipt
fields remain unfilled until the exact phaseB runtime/graph/argv/bounds/fixture authority exists.

## Source/ISO and teardown

Read-only main-thread source reader must retain whole loaded canonical layer hashes/identities/edit target,
authored ISO presence/default/composed value/types and authored ego-camera transforms, plus exact disk closure
and UsdUtils agreement. Paused/open/activation/exit/head-only guard is exact. During real existing-authority trial
motion, compare canonical changes to approved same-control/frame provenance; do not misclassify baseline traffic
authoring or waive XR changes. Keep phase-specific text/diffs when a guard fails; no source save/repair/routing
experiment by QA. ISO100 composed value cannot stand in for preserved authored default.

Cleanup records each normal abort/stop, public status, source and disk predicate independently even after failure.
Outer entry (pending binding approval) must add actual normal extension disable/re-enable/3rd-party callback
release, stage close, ordinary quit and process/listener/owner frontend observations. Borrowed live service is
not independently shut down behind the normal extension owner's back. Existing prepared per-step collector and
finite WinError5 writer/primitive-awaitable fix can be reused only in new copies; no old harness/evidence edit.

## Unavoidable owner input / unsupported evidence

Native desktop CUA is disabled. If no approved automatic sole-owner assembly is proven, exact owner action is
the normal desktop **Connect** control once the reviewed app/scene is ready, followed by QA read-only binding.
Actual manual takeover responsiveness/steering, audible warning and tactile output may need owner/device evidence;
logger/perceived controls alone do not prove physical input or heard output. Meta head rotation/translation later
requires supported owner Meta input after stereo smoke PASS. No owner action is requested now, no UI automation
bypass/framework or synthetic pose setter. Required gaps remain blocking until explicit admission/coverage approval.
