# XR application foundation (XR workstream Task 1 / TASK-0025)

This is a source/configuration foundation on `xr/task-01-app-foundation`.
It is pending independent runtime QA and manual review, with no headset, stereo,
pose, gaze, hand-input, or timing capability established. The owner-controlled
[XR governance](XR_WEBXR_GOVERNANCE.md) applies to every follow-up task.
The latest owner-approved r2 configuration is the minimal profile-off foundation
described at the end of this document. Earlier five-dependency observations and
failed QA cycles remain historical evidence; r2 runtime acceptance is pending.

## Actual application and provenance

The existing runtime probe in `tools/qa/run_runtime_probe.ps1` uses the external
`D:/ov/kit-app-template/_build/windows-x86_64/release/kit/kit.exe` and its sibling
`apps/llmpda.sim.kit`. The actual source is
`D:/ov/kit-app-template/source/apps/llmpda.sim.kit`. Source and built app bytes
match SHA-256 `30c0bff301d86ac888cc540a9ed7508334f089330632591666517994a5409da0`.

The repository's `apps/llmpda.sim.kit` preserves its notices, package version
0.1.0, 50 dependencies, 26 enabled version locks, and effective settings for
Kit 110.2.0+feature.342835.698af100.gl. The only representation changes are LF
newlines and replacing the first `[settings.app.exts]`/`folders.'++'` declaration
with `[settings.app.exts.folders]`/`'++'`, allowing strict TOML parsing alongside
the generated enabled-lock table. `.gitattributes` preserves LF for `.kit` files.
Canonical effective configuration SHA-256 is
`6c91532c1b9380d39ca90f5e632435807b99041dda6b0a4982714a7a4bf20c9a`.
`apps/application_provenance.json` records provenance; the offline validator
checks frozen observed hashes independently of that metadata.

The initial r1 `apps/llmpda.sim.xr.kit` inherited exact `llmpda.sim` 0.1.0, then added
`omni.kit.xr.core`, `omni.kit.xr.ui.window.profile`,
`omni.kit.xr.ui.window.viewport`, `omni.kit.xr.ui.stage`, and
`omni.kit.xr.cloudxr`. That revision overrode only the window title. It added no
profile/session activation, scene loading, trial start, physics/world controls,
or flat 2D streaming declarations. At the initial 2026-10-02 observation these
were source declarations with unavailable vendor packages; their transitive
graph, defaults, listeners, profile state and world-message handlers were
unverified. The authorized resolver-only follow-up below establishes package
availability. XR startup remains `NOT_EXECUTED` because independent desktop
full-shutdown smoke failed before the XR tier. No package versions or XR
locks have been invented. Desktop has no XR dependency.

## Local launch and offline checks

From the repository root, with Python 3.11 or newer:

```powershell
python tools/validate_applications.py
python -m unittest discover -s tests -p test_xr_application_foundation.py -v
python tools/launch_simulator.py --kit-root "D:/ov/kit-app-template/_build/windows-x86_64/release" --dry-run
python tools/launch_simulator.py --kit-root "D:/ov/kit-app-template/_build/windows-x86_64/release" --mode xr --dry-run
```

Dry run checks local paths and prints argv JSON without starting a process or
resolving packages. Both modes select repository extension source through the
existing `--/app/exts/devPaths` override and `--enable llm_pda.simulator`.
The launcher appends absolute runtime `exts`, runtime `extscache`, and repository
`apps` search folders with three repeated `--ext-folder <path>` flags, preserving
existing Kit/kernel/user search locations. Relocating the app changes `${app}`;
the last folder makes the single-file base dependency discoverable.
Both app files share one directory. No scene or camera copy is created.

`--mode` defaults to `desktop`. A built release containing `kit/kit.exe`, `exts`
and `extscache` must be supplied explicitly; the selected app, inherited base
for XR, and repository extension config must exist. Real launch uses an argv
list with `shell=False` and waits for Kit's exit. XR failure returns its exit
status without a desktop fallback. Interrupting the launcher returns 130 and
leaves Kit shutdown to its normal UI; Kit may still be running. Close Kit
normally so its lifecycle callbacks and logger can finalize. The launcher does
not rewrite environment/user settings, download packages, issue remote commands,
or auto-open a scene/trial. Normal Kit configuration, registry behavior and
user preferences still apply; the launcher is not an offline/runtime sandbox.
Existing launchers and runtime probes are preserved.

## Existing scientific and lifecycle ownership

The current code path is `ScenarioEditor._ensure_manager()` in
`extension/llm_pda.simulator/llm_pda_simulator/scenario_editor.py` ->
`StudyService.for_stage()` in `study_service.py` -> `PlatformRuntime.for_stage()`
and its lazy manager factory in `platform_runtime.py` -> `ScenarioManager` in
`scenario_manager.py`. The researcher UI uses the existing compatibility calls
`prepare_trial`, `prepare_warning`, `run`, `reset_trial`, and `abort_trial`.
StudyService also exposes the typed load/validate/preflight/resolve/arm/start/
reset/abort boundary. An eventual XR frontend must reuse its checks and
authoritative outcomes; Task 1 implements no frontend or new lifecycle.

Current saved-configuration loading follows
`ScenarioEditor._on_load_configuration()` -> file picker ->
`_load_configuration_draft()` -> `experiment_configuration.load_configuration`,
`materialize_scenario`, and `materialize_condition`. It validates saved JSON and
the installed Condition into the UI draft without applying it to the world.
`_read_scenario_draft()` supplies preparation; `prepare_trial`/`prepare_warning`
then `run` preserve the prepared-input boundary. Future XR selections must be
host-resolved allowlisted scenario IDs; Task 1 accepts no browser file paths.

ScenarioManager owns `OmniverseWorldAdapter`, `DeterministicTrafficProvider`,
PhysX ego control/authority, read-only perception, DeviceHub, warning preparation,
Condition/WarningPlan/HMI execution, and ExperimentLogger. App selection adds
no alternate owner. `scenes/highway_v4_interface.json` maps `ego.camera` to
`/World/WizardVehicle1/Vehicle/DriverCamera`; ego remains
`/World/WizardVehicle1/Vehicle`. Task 1 does not modify saved camera/view/physics
state or the USD. Headset view transforms must stay separate in a future task.

`paths.py` keeps user definitions under `~/LLM_PDA_Simulator_Data/scenarios`,
`conditions`, and `experiments` (with logs/configs/diagnostics/HMI siblings).
Example installation copies only absent files. This launch path does not
overwrite definitions or participant recordings.

Future gaze integration seams are the `DeviceAdapter` protocol and timestamp/
capability/binding contracts in `device_contracts.py`, `DeviceHub` in
`device_hub.py`, `ClockMapping` and `time_mapping.py`, and existing device/time
events in `experiment_logger.py`. No XR gaze schema or browser clock
synchronization exists. A later approved task must distinguish eye/head/test/
invalid/unavailable sources and source/receive/mapped/simulator time; these
existing seams establish no headset measurement accuracy.

## Unverified dependencies and manual runtime review

The initial 2026-10-02 external release cache contained no `omni.kit.xr.*` packages;
this historical observation is retained in `application_provenance.json` and the
original QA failure evidence. The authorized follow-up below changes availability.
Static tests and dry runs cannot prove resolution, compatibility, effective
inherited settings, or profile-off startup. Base `rtx.ecoMode.enabled=true` is
preserved, while NVIDIA's XR example recommends disabling eco mode. Rendering
and performance suitability remain unresolved and require separately approved
work if changes are needed.

Independent QA must first inspect the resolved graph, local package versions,
vendor defaults and user preferences, including profile activation, network
listeners, view ownership and any world-command handlers. Do not activate a
profile/session or connect hardware before that review. Missing packages were
an explicit blocker under the original source-only scope. The researcher later
authorized genuine dependency setup for Task 1; synthetic extensions remain
prohibited as runtime evidence.

After the applicable QA authorization and dependency/default review, the local
launch commands are:

```powershell
python tools/launch_simulator.py --kit-root "D:/ov/kit-app-template/_build/windows-x86_64/release" --mode desktop
python tools/launch_simulator.py --kit-root "D:/ov/kit-app-template/_build/windows-x86_64/release" --mode xr
```

On desktop, check repository extension provenance; open the existing scene
manually, inspect the saved driver camera, and run required baseline lifecycle/
deterministic reset/abort/re-enable/shutdown and non-overwriting log checks from
[TEST_MATRIX.md](TEST_MATRIX.md) and [QA_PROTOCOL.md](qa/QA_PROTOCOL.md).
XR runtime must additionally resolve the genuine packages and establish its
base reuse and actual effective defaults without an auto-started trial. This
task does not authorize a headset session or research trial over unvalidated XR.
The existing external app and `tools/qa/run_runtime_probe.ps1` legacy launch
path remain intact and available. Preserve logs and
failures. Offline validation is not Omniverse QA PASS; hardware/stereo/pose/
gaze/hand/timing tests are outside this foundation. No validated release is
created without independent QA and researcher acceptance.

## Authorized resolver-only follow-up - 2026-10-02

The researcher authorized genuine NVIDIA dependency setup for Task 1 on the same
branch. The existing launcher's XR argv was run hidden with `shell=False`, adding
`--ext-precache-mode`, `registryEnabled=true`,
`registryCacheFull=D:/ov/kit-app-template/_build/windows-x86_64/release/extscache`,
`loadUserConfig=false`, `persistent=false`, `generateVersionLock=false`, detailed
solver logging and a unique task log. These are CLI settings under
`/app/extensions`, `/app/settings` and `/log`, recorded exactly in
`environment_resumption/implementation/20261002T193454Z/resolver_command.json`
under `docs/qa/evidence/TASK-0025/`. They follow the installed Kit
`kit/dev/tools/repoman/precache_exts.py` helper; version-lock generation was
disabled to preserve source configs. No SDK upgrade or `--update-exts` was used.

Resolver exit was naturally 0 in 9 seconds. It downloaded genuine registry
archives into Kit's normal per-user `ov/data/exts/v2` store and linked 12 new
packages into the intended release cache (200 -> 212 entries; none removed):

```text
omni.kit.scene_view.xr-1.0.4+698af100.wx64.r.cp312
omni.kit.scene_view.xr_utils-1.0.2+698af100
omni.kit.ui_test-1.4.6+698af100
omni.kit.uiapp-0.0.0+698af100
omni.kit.xr.cloudxr-6.0.7+109.0.2.wx64.r.cp312
omni.kit.xr.core-109.0.0+698af100.wx64.r.cp312
omni.kit.xr.system.openxr-109.0.0+698af100.wx64.r.cp312
omni.kit.xr.system.simulatedxr-109.0.0+698af100.wx64.r.cp312
omni.kit.xr.ui.stage-109.0.0+698af100
omni.kit.xr.ui.window.profile-109.0.0+698af100
omni.kit.xr.ui.window.viewport-109.0.0+698af100
omni.ui_query-1.1.12+698af100
```

Manifest, native-binary and package-tree fingerprints, resolved store paths,
before/after inventories and raw resolver logs are adjacent in that evidence
directory. Kernel config, external source/built app and repository app hashes
remained unchanged. App declarations and initial observation provenance remain
unchanged. All six offline checks passed before and after setup, including 17
foundation tests, the full 347-test suite and the normal deterministic build.

Downloaded source confirms XR persistence defaults to true. The profile wrapper
selects `/xr` versus `/persistent/xr` using `/xr/persistence/enabled`; the core
profile API writes `/xr/profile/<name>/enabled`. Defaults name `vr`, `ar` and
`tabletar`. Stage startup registers Grab/Select/Teleport/Navigation/Menu/Move
tools and hand/controller GUI components. Core startup conditionally adds
zeroconf; CloudXR and OpenXR load native plugins. The vendor CloudXR integration
test explicitly selects its runtime and enables `vr` to start service/signaling.
These observations reveal real vendor capabilities and do not establish inert
startup or listener absence. A Python scan found none of the four documented
USD Viewer command tokens in the newly downloaded non-test source; native code
and other handlers remain unverified.

First independent QA startup is proposed with evidence-only CLI guards:
`registryEnabled=false`, `loadUserConfig=false`, `persistent=false`,
`generateVersionLock=false`, `/app/fastShutdown=false`,
`/xr/persistence/enabled=false` and all three
`/xr/profile/{vr,ar,tabletar}/enabled=false`. The exact proposed argv is in
`candidate_qa_startup_plan.json`; these flags are not app/source patches. QA must
observe genuine enabled graph/base/source reuse, every actual profile's disabled
state, empty current profile, XR disabled state, native errors and process-owned
listeners before/during/after, then await full normal shutdown and verify desktop
usability. Guarded QA does not establish normal saved-user preferences. No normal
XR startup, profile/session/headset connection or research trial has executed;
runtime approval remains pending independent QA.

## Independent QA closure - 2026-10-02, cycle 1

Independent [QA cycle 1 report](qa/evidence/TASK-0025/environment_resumption/qa_cycle_1/qa_report.md)
records `FAIL / ENVIRONMENT_ERROR`. Fresh verification passed the 15 frozen
obligations, application validator, 17 foundation tests, all 347 regressions,
all four required repository commands and both dry runs. Genuine XR dependencies
are now available. The required desktop smoke failed during full shutdown with
`/app/fastShutdown=false`, stopping progression before the XR tier.

Two unchanged vendor packages raised exceptions: `omni.kit.dev.utilities.bundle`
0.2.1, `extension.py:88`, passes a bound method to callback removal whose native
API requires an integer handle; `omni.kit.debug.python` 1.0.2, `python.py:184`,
calls `debugpy.log_to` after logging has already started. Natural process exit 0
and successful simulator/observer cleanup did not satisfy the strict clean-error
gate. XR startup, actual profile states, native shutdown and desktop-after
verification remain `NOT_EXECUTED`.

Independent Research confirmed both installed sources match official registry
archives byte-for-byte. The inspected current registry provided no bounded
compatible fix or supported configuration-only remedy for these calls. The
minimum external action is official NVIDIA-compatible fixes for both packages,
or a separately researcher-approved baseline change. Retain full shutdown and
strict error gates; do not substitute fake packages, patch vendor code, ignore
the errors or silently remove baseline dependencies. No further runtime or
repair attempt was performed for this documentation closure.

## NVIDIA technical sources

- [Kit configuration](https://docs.omniverse.nvidia.com/kit/docs/kit-manual/latest/guide/configuring.html): app files and command-line settings.
- [Kit single-file extensions and exact versions](https://docs.omniverse.nvidia.com/kit/docs/kit-manual/107.3.0/guide/extensions_advanced.html): a `.kit` file can be a dependency; `version = "=0.1.0"` selects exactly that version.
- [Omniverse Spatial](https://docs.omniverse.nvidia.com/xr/omniverse-spatial-docs/latest/index.html): explicit Spatial extension stack; the USD Viewer setup sample accepts stage/file and prim-path commands. Its command path is not reused here because future browser commands must follow project allowlists and the existing lifecycle.
- [Spatial XR settings](https://docs.omniverse.nvidia.com/xr/omniverse-spatial-docs/latest/server/03-xr-settings.html): profile, interaction and rendering guidance, including eco-mode tuning. Examples do not establish installed package defaults.

## Independent QA update - 2026-10-02, cycle 3

The [cycle 3 report](qa/evidence/TASK-0025/environment_resumption/qa_cycle_3/qa_report.md)
supersedes earlier XR `NOT_EXECUTED` statements only for the startup and smoke
observations actually executed in this cycle. Overall verdict remains
`FAIL / ENVIRONMENT_ERROR`; inheritance interpretation is a separate open
diagnosis. The researcher-approved one-line string-type guard was applied only
to a new evidence-local QA observer; the failing cycle 2 observer and its results
remain unchanged. Fresh frozen readiness, 17 foundation tests, all 347 regressions,
project/USD validation, deterministic build and both dry runs passed. Desktop-before
qualified as task-local PASS under the exact owner-approved two-signature shutdown
exception; its raw strict wrapper remained FAIL.

The genuine XR app reached app-ready at 5.345 seconds. All five required packages
were enabled: `omni.kit.xr.core`, `omni.kit.xr.ui.window.profile`,
`omni.kit.xr.ui.window.viewport` and `omni.kit.xr.ui.stage` 109.0.0+698af100,
and `omni.kit.xr.cloudxr` 6.0.7+109.0.2.wx64.r.cp312. Transitive OpenXR and
SimulatedXR 109.0.0 were also enabled. The actual repository XR app, base
`llmpda.sim` 0.1.0 and simulator source were selected. Observed ar/tabletar/vr
profiles were disabled, current profile empty, and XR/display/viewport inactive.
Scene/camera/timeline play-stop/reopen checks passed before a late observation
assertion; these observations establish neither hardware nor study-trial behavior.

Complete stability and inheritance checks did not pass. The assertion found XR
environment name `default` versus the desktop name, the font token versus its
resolved desktop path, and an enabled-array difference including the missing
curve lock entry and simulator-pin ordering. Preliminary Research confirms that
`omni.anim.curve.core` 1.6.0 is the same actual enabled package/path despite its
missing array entry. That finding alone does not establish inheritance PASS or
resolve the other differences; full interpretation remains with Research.

Full XR shutdown raised a new, unapproved
`AttributeError: 'carb.eventdispatcher._eventdispatcher.ObserverGuard' object has no attribute 'unsubscribe'`
in `omni.kit.scene_view.xr_utils` 1.0.2+698af100,
`sceneview_manager.py:114`, propagating through `extension.py:29`. The exact
prior two-signature owner exception cannot cover this error. Runtime exited
naturally with code 1, partly due to the observer assertion. Source/runtime
fingerprints remained unchanged and delayed identity-checked observation found
zero remaining owned processes; neither finding establishes clean XR shutdown
or native callback cardinality. Repeat/re-enable and desktop-after remain
`NOT_EXECUTED`. No profile/session, headset, participant trial, source mutation,
vendor patch or new exception was introduced.

The preserved [manual profile-off reproduction](qa/evidence/TASK-0025/environment_resumption/qa_cycle_3/manual_profile_off_launch.md)
records exact commands and limits, without authorizing another failed-tier run.
The supported remedy and inherited-setting diagnosis remain pending Research.
Task 1 acceptance, merge, release and Task 2 remain blocked by this FAIL.

## Owner-approved r2 minimal foundation - 2026-10-02

The owner's dependency investigation and Orchestrator-approved revision
`xr-task-01-r2-minimal-foundation` change only the requested Task 1 app surface.
The current direct dependencies are exactly:

```toml
[dependencies]
"llmpda.sim" = { version = "=0.1.0" }
"omni.kit.xr.core" = {}
"omni.kit.xr.cloudxr" = {}
```

Research traced the complete installed cycle 3 graph and its manifest hashes.
The sole path to the failing utility is
`llmpda.sim.xr -> omni.kit.xr.ui.stage -> omni.kit.scene_view.xr_utils`.
Core, CloudXR and the unchanged desktop base do not require this utility.
CloudXR requires OpenXR, which requires core. Stage UI requires SimulatedXR;
profile/viewport UI declare it optional. The approved profile-off foundation
omits those three XR UI roots because their scene tools, XR menu/panel and XR
viewport controls are outside Task 1. Desktop UI/viewport remain in the base.
OpenXR remains a legitimate mandatory transitive dependency; no SimulatedXR
root is added. The installed cache and all vendor sources remain unchanged.

Classification is **A, optional dependency problem for this bounded foundation**,
supported by actual NVIDIA metadata and shipped core/CloudXR test architecture.
Those vendor tests were inspected, not executed. This scope correction does not
repair or suppress the published utility teardown defect: any occurrence still
fails QA, and the exact two prior baseline exceptions remain unchanged. The
NVIDIA reference SDK compatibility test was not performed because that utility
is not required by the selected Task 1 scope; no runtime baseline was replaced.

The [full NVIDIA Spatial application guide](https://docs.omniverse.nvidia.com/xr/omniverse-spatial-docs/latest/server/01-create-kit-xr-app.html)
requires all five extensions in its application dependency tree. Reduced r2 is
an owner-approved profile-off foundation inference, rather than a claim that
NVIDIA approves a complete streaming set with only these roots. The existing
core -> OpenXR -> CloudXR path remains for later review; Task 2 streaming,
interaction, client, hardware and timing requirements remain unverified.
The [dependency trace](qa/evidence/TASK-0025/environment_resumption/dependency_minimization/research/dependency_trace.json)
and [primary-source support and limits](qa/evidence/TASK-0025/environment_resumption/dependency_minimization/research/primary_source_support_and_limits.json)
preserve the evidence and documentary limits.

The only current app settings are the intentional XR window title and
`app.environment.name = "LLM PDA Simualator"`, echoed exactly from the unchanged
hash-frozen desktop base to correct the observed top-level metadata drift.
No profile/session, renderer, physics, scientific or auto-start setting is added.
The static validator enforces the exact reduced dependency set and exact settings,
with the environment name tied to the base. All 17 foundation test methods remain;
independent literal assertions and negative cases reject missing core/CloudXR,
optional flags, UI reintroduction, bundles, unapproved roots, metadata drift and
scientific/start overrides.

Independent QA must establish the new actual graph, same resolved font path,
all 26 actual locked selections and desktop package IDs/paths, retaining the raw
enabled-array differences. Current graph parity cannot prove future version-lock
enforcement. Require profile-off stability/registration observations, repeat or
re-enable as applicable, full shutdown and desktop-before/after under the exact
existing baseline exception. No source/app change creates a runtime PASS;
acceptance, merge and release remain pending the new anchored gate and QA cycle.

## Independent QA outcome - 2026-10-02, cycle 4

Independent [cycle 4 QA](qa/evidence/TASK-0025/dependency_minimization/qa_cycle_4/qa_report.md)
issued **PASS for the owner-approved r2 minimal profile-off Task 1 foundation**.
This supersedes earlier pending acceptance statements within that bounded scope;
all prior failures and evidence remain preserved. Fresh 20-obligation anchored
readiness, 17 foundation tests, all 347 regressions, application/project/USD
validation, deterministic build and both dry runs passed.

Desktop-before, XR-first, a separate XR restart and desktop-after all passed the
task-local assessment. Each exited naturally 0 with zero remaining observed
owned processes, unchanged source/runtime and stable profile-off observations.
The raw strict wrappers still reported only the two exact previously
owner-approved vendor shutdown exceptions; complete signature/condition checks
qualified them separately. No new exception or global suppression was added,
and no xr_utils shutdown error occurred.

Kit remains `110.2.0+feature.342835.698af100.gl`. Actual enabled XR core and OpenXR
are `109.0.0+698af100.wx64.r.cp312`; CloudXR is
`6.0.7+109.0.2.wx64.r.cp312`. Repository base/XR apps 0.1.0 and simulator source
0.8.0 were selected. All 205 desktop package IDs/paths and all 26 current locked
selections matched in both XR runs; resolved font paths/bytes and environment
metadata matched, with only the intentional window-title difference. Profiles
remained disabled, current profile empty and XR/display/viewport inactive.

All three XR UI roots, SceneView XR/xr_utils and SimulatedXR stayed disabled
without cache deletion or forced disabling. The sole prior utility chain was
`llmpda.sim.xr -> omni.kit.xr.ui.stage -> omni.kit.scene_view.xr_utils`.
Classification **A, optional dependency problem**, is now supported for this
bounded foundation. The full five-extension NVIDIA deployment and reference-SDK
UI-stack compatibility remain separate; this PASS validates neither a complete
streaming set nor a future Task 2 client/hardware subset.

See the [exact verdict and evidence](qa/evidence/TASK-0025/dependency_minimization/qa_cycle_4/qa_verdict.json)
and [guarded manual foundation review](qa/evidence/TASK-0025/dependency_minimization/qa_cycle_4/manual_profile_off_launch.md).
Manual researcher acceptance remains pending. Saved-user defaults, future lock
enforcement, loaded font-face timing, in-process hot re-enable, native callback
cardinality and exhaustive listener/resource cleanup were not established.
Headset/session, stereo, streaming, browser/frontend, gaze/hand input, participant
controls, remote lifecycle, timing and scientific trials remain unvalidated.
No merge, validated release or Task 2 follows automatically from this PASS.
