# XR application foundation (XR workstream Task 1 / TASK-0025)

This is a source/configuration foundation on `xr/task-01-app-foundation`.
It is pending independent runtime QA and manual review, with no headset, stereo,
pose, gaze, hand-input, or timing capability established. The owner-controlled
[XR governance](XR_WEBXR_GOVERNANCE.md) applies to every follow-up task.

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

`apps/llmpda.sim.xr.kit` inherits exact `llmpda.sim` 0.1.0, then adds
`omni.kit.xr.core`, `omni.kit.xr.ui.window.profile`,
`omni.kit.xr.ui.window.viewport`, `omni.kit.xr.ui.stage`, and
`omni.kit.xr.cloudxr`. The app overrides only the window title. It adds no
profile/session activation, scene loading, trial start, physics/world controls,
or flat 2D streaming declarations. These are source declarations; unavailable
vendor packages mean their transitive graph, defaults, listeners, profile state,
and world-message handlers have not been verified. No package versions or XR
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

The observed external release cache contains no `omni.kit.xr.*` packages.
Static tests and dry runs cannot prove resolution, compatibility, effective
inherited settings, or profile-off startup. Base `rtx.ecoMode.enabled=true` is
preserved, while NVIDIA's XR example recommends disabling eco mode. Rendering
and performance suitability remain unresolved and require separately approved
work if changes are needed.

Independent QA must first inspect the resolved graph, local package versions,
vendor defaults and user preferences, including profile activation, network
listeners, view ownership and any world-command handlers. Do not activate a
profile/session or connect hardware before that review. Missing packages are
an explicit blocker; do not install them or synthesize extensions as Task 1
runtime evidence.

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

## NVIDIA technical sources

- [Kit configuration](https://docs.omniverse.nvidia.com/kit/docs/kit-manual/latest/guide/configuring.html): app files and command-line settings.
- [Kit single-file extensions and exact versions](https://docs.omniverse.nvidia.com/kit/docs/kit-manual/107.3.0/guide/extensions_advanced.html): a `.kit` file can be a dependency; `version = "=0.1.0"` selects exactly that version.
- [Omniverse Spatial](https://docs.omniverse.nvidia.com/xr/omniverse-spatial-docs/latest/index.html): explicit Spatial extension stack; the USD Viewer setup sample accepts stage/file and prim-path commands. Its command path is not reused here because future browser commands must follow project allowlists and the existing lifecycle.
- [Spatial XR settings](https://docs.omniverse.nvidia.com/xr/omniverse-spatial-docs/latest/server/03-xr-settings.html): profile, interaction and rendering guidance, including eco-mode tuning. Examples do not establish installed package defaults.
