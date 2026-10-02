# TASK-0025 - XR workstream Task 1: application foundation

**Status:** USER_ACCEPTED
**Created:** 2026-10-02  
**Owner:** Orchestrator  
**Baseline version:** v0.8.0; source commit `ed505ed37ea917c95188d1f9576020e803150406`

This is **Task 1 under `xr-integration`**, not Task 1 of the overall simulator.
`TASK-0025` is only the repository-wide handoff record identifier.

## 1. Researcher request

Establish the XR application architecture by inspecting the actual application,
extension, lifecycle, device, scene, camera, logger, and clock infrastructure.
Bring only the minimum real application configuration under reproducible control;
prepare an XR Kit application that reuses desktop and isolates XR dependencies.
Do not invent a replacement app, implement a frontend/gaze/participant controls/
remote lifecycle, edit USD, or change scientific behavior. Preserve governance.
Run relevant existing and new tests, commit and push only XR Task 1, then stop
for manual/runtime review. Do not merge or begin XR Task 2.

### Task 1 environment acceptance resumption - 2026-10-02

The researcher explicitly authorizes resolving the missing real NVIDIA XR runtime
through the normal supported Kit dependency mechanism, then independent Task 1
application QA. Keep the current branch; do not merge or start Task 2. Original
no-install restrictions below describe the previous run and are superseded only
for legitimate Task 1 dependency setup and application startup/shutdown in this
resumption. No frontend, gaze, participant controls, remote lifecycle, headset
session, USD or scientific behavior changes are authorized. Avoid repository code
changes when the cause is external. If resolution remains blocked, preserve exact
evidence and report the minimum external action rather than fabricating packages
or weakening validation. Existing frozen source obligations remain unchanged.

Git workflow: update `main`, create/safely synchronize and push `xr-integration`,
create `xr/task-01-app-foundation` from its latest accepted tip, and do all edits
on that task branch. The explicit branch names supersede the usual prefix.

## 2. Purpose / user value

Make the observed Kit application reproducible and give XR its own application
entry point without adding dependencies or alternate ownership to the simulator.

## 3. Classification and scope

**task_class:** `CLASS_C`
**classification_rationale:** New application boundary and unresolved vendor dependencies require explicit provenance, isolation tests, and runtime review. No exact ACTIVE CLASS A pattern is claimed.
**allow_list_pattern_id:** `N/A`
**allow_list_pattern_version:** `N/A`
**affected_domains:** Application configuration, local launch tooling, application tests/documentation.
**protected_domains:** Simulator extension, USD/scenes, scenarios/conditions, physics, traffic, TOR, automation, HMI science, participant data, lifecycle/device/time/logger implementations, XR governance, existing QA harness/tests.
**expected_file_scope:** `apps/llmpda.sim.kit`, `apps/llmpda.sim.xr.kit`, `apps/application_provenance.json`, `tools/launch_simulator.py`, `tools/validate_applications.py`, `tests/test_xr_application_foundation.py`, `docs/XR_APPLICATION_ARCHITECTURE.md`, `README.md`, `.gitattributes` (one `.kit` LF rule), this manifest, and task-specific provenance/offline/runtime QA evidence under `docs/qa/evidence/TASK-0025/`.
**known_pattern_reused:** `None`

### In scope

- Preserve the real base app dependencies/settings and observed version locks.
- Normalize its repeated TOML table declaration without changing effective values.
- XR depends on desktop as a single-file Kit extension and declares documented Spatial dependencies.
- Explicit local launcher with dry-run output, runtime folder validation, and repository extension selection.
- Static provenance/isolation checks, full offline regression, and documented runtime gaps.

### Out of scope

- XR sessions, frontend, gaze, remote messages/controls, hand interaction, camera transforms.
- USD edits, scientific core changes, runtime/device schema changes, new managers/services.
- Installing/downloading vendor packages, upgrading Kit, claiming XR/runtime QA PASS, or merging/tagging.

## 4. Protected baseline behavior

- Desktop works without XR packages; no XR import/dependency enters the extension.
- Existing PhysX ego, kinematic traffic, scenario/condition separation and WarningPlan/HMI boundary.
- Existing StudyService/PlatformRuntime/ScenarioManager lifecycle remains the only trial owner.
- DeviceHub/DeviceAdapter, ExperimentLogger, ClockMapping remain the future integration seams.
- Saved scene/camera roles, participant files, existing tests and governance remain unchanged.

## 5. Researcher-controlled decisions

None introduced. The request authorizes this architecture foundation and the
specified development branch pushes, not study/hardware acceptance or a validated release.

## 6. Acceptance criteria

- [x] AC-1: Source base app is derived from the actual observed app with equivalent effective TOML and provenance.
- [x] AC-2: XR app reuses the base and isolates only documented XR dependencies; no science overrides or auto-start.
- [x] AC-3: Launcher selects repository source and has independent desktop/XR paths, dry run, and missing-runtime errors.
- [x] AC-4: Architecture documentation traces actual code and states unresolved dependencies/manual verification.
- [x] AC-5: New configuration/launcher tests and all four required offline checks pass without weakening existing tests.
- [x] AC-6: Governance, extension, USD/scenes, scenarios and conditions are unchanged.
- [ ] AC-7: Commit/push only the task branch; leave integration unmerged and record runtime/QA limitations.

### Frozen Pre-QA obligations

**pre_qa_obligations_frozen:** YES
**pre_qa_freeze_authority:** Orchestrator
**pre_qa_schema:** `llm_pda_pre_qa_v1`
**pre_qa_task_revision:** `xr-task-01-r2-minimal-foundation`
**pre_qa_source_commit:** `f34eecfd766dad50f2775a24645e18f7e5e0e1f0`
**pre_qa_researcher_approval_reference:** `2026-10-02-owner-43a4b17f-minimal-task1-dependency-request`
**pre_qa_obligation_digest:** `0096958a18d0790b62bd748a65148089dcf81b6b74295b273969960f42e538b9`

Approved owner-controlled anchor: `C:/Users/Dhru/.codex/visualizations/2026/10/02/01a0fdd8-fcf1-7f50-a466-f6613c798d40/xr-task-01-r2-minimal-foundation-preqa-anchor.json`.
Canonical SHA-256 independently frozen before Implementation: `eac7b49a814f460f73532f1ae6cd81380d1aafc6e62033e216c89d9eb0da14e5`.
Never use this audit reference as a candidate-sourced caller default.
All15 r1 obligations remain required; r2 adds the exact owner-authorized minimal
application specification, unchanged base/provenance/launcher and preserved
fail-closed dependency test. R1 frozen block, anchor and complete pre-r2 task
snapshot are preserved in dependency_minimization/orchestrator; the original
external anchor/digest and prior QA history remain unchanged.

```json
{"schema":"llm_pda_pre_qa_v1","task_id":"TASK-0025","obligations":[{"requirement_id":"XR1-FILE-1","verification_type":"file_exists","target":"apps/llmpda.sim.kit","required":true},{"requirement_id":"XR1-FILE-2","verification_type":"file_exists","target":"apps/llmpda.sim.xr.kit","required":true},{"requirement_id":"XR1-FILE-3","verification_type":"file_exists","target":"apps/application_provenance.json","required":true},{"requirement_id":"XR1-FILE-4","verification_type":"file_exists","target":"tools/launch_simulator.py","required":true},{"requirement_id":"XR1-FILE-5","verification_type":"file_exists","target":"tools/validate_applications.py","required":true},{"requirement_id":"XR1-FILE-6","verification_type":"file_exists","target":"tests/test_xr_application_foundation.py","required":true},{"requirement_id":"XR1-FILE-7","verification_type":"file_exists","target":"docs/XR_APPLICATION_ARCHITECTURE.md","required":true},{"requirement_id":"XR1-CONFIG-AND-LAUNCH-TESTS","verification_type":"test_passes","target":"discover:tests/test_xr_application_foundation.py","required":true},{"requirement_id":"XR1-PROTECTED-1","verification_type":"path_unchanged","target":"extension","reference":"ed505ed37ea917c95188d1f9576020e803150406","required":true},{"requirement_id":"XR1-PROTECTED-2","verification_type":"path_unchanged","target":"scenes","reference":"ed505ed37ea917c95188d1f9576020e803150406","required":true},{"requirement_id":"XR1-PROTECTED-3","verification_type":"path_unchanged","target":"scenarios","reference":"ed505ed37ea917c95188d1f9576020e803150406","required":true},{"requirement_id":"XR1-PROTECTED-4","verification_type":"path_unchanged","target":"conditions","reference":"ed505ed37ea917c95188d1f9576020e803150406","required":true},{"requirement_id":"XR1-PROTECTED-5","verification_type":"path_unchanged","target":"docs/XR_WEBXR_GOVERNANCE.md","reference":"ed505ed37ea917c95188d1f9576020e803150406","required":true},{"requirement_id":"XR1-PROTECTED-6","verification_type":"path_unchanged","target":"AGENTS.md","reference":"ed505ed37ea917c95188d1f9576020e803150406","required":true},{"requirement_id":"XR1-PROTECTED-7","verification_type":"path_unchanged","target":"tools/qa","reference":"ed505ed37ea917c95188d1f9576020e803150406","required":true},{"requirement_id":"XR1-R2-APP-SPEC","verification_type":"value_equals","target":"docs/qa/evidence/TASK-0025/dependency_minimization/orchestrator/approved_application_spec.json","expected":{"dependencies":{"llmpda.sim":{"version":"=0.1.0"},"omni.kit.xr.core":{},"omni.kit.xr.cloudxr":{}},"settings":{"app":{"window":{"title":"LLM-PDA Simulator XR"},"environment":{"name":"LLM PDA Simualator"}}}},"required":true},{"requirement_id":"XR1-R2-UNCHANGED-1","verification_type":"path_unchanged","target":"apps/llmpda.sim.kit","reference":"f34eecfd766dad50f2775a24645e18f7e5e0e1f0","required":true},{"requirement_id":"XR1-R2-UNCHANGED-2","verification_type":"path_unchanged","target":"apps/application_provenance.json","reference":"f34eecfd766dad50f2775a24645e18f7e5e0e1f0","required":true},{"requirement_id":"XR1-R2-UNCHANGED-3","verification_type":"path_unchanged","target":"tools/launch_simulator.py","reference":"f34eecfd766dad50f2775a24645e18f7e5e0e1f0","required":true},{"requirement_id":"XR1-R2-NEGATIVE-TEST-PRESERVED","verification_type":"test_exists","target":"tests/test_xr_application_foundation.py#test_xr_dependency_changes_fail_closed","required":true}]}
```

## 7. Research / Solution Design

**Research Agent status:** Independent Research / Solution Agent review completed 2026-10-02 after researcher authorized specialists. Earlier Orchestrator findings below are preserved; this review supplements them. Independent QA is not claimed.

### Current implementation relevant to task

No `.kit` application was tracked at the starting commit. The existing
`tools/qa/run_runtime_probe.ps1` launches
`D:/ov/kit-app-template/_build/windows-x86_64/release/kit/kit.exe` with the sibling
`apps/llmpda.sim.kit`. Real source lives at
`D:/ov/kit-app-template/source/apps/llmpda.sim.kit`; built and source bytes match
SHA-256 `30c0bff301d86ac888cc540a9ed7508334f089330632591666517994a5409da0`.
The app reports 0.1.0 and Kit 110.2.0+feature.342835.698af100.gl.
Its two `[settings.app.exts]` headers are accepted by the observed Kit but need
representation normalization for strict TOML parsing. Preserve all values.

The installed runtime's `extscache` has no `omni.kit.xr.*` entries. No XR package
version/lock or runtime success can be established. This task prepares source
declarations; registry resolution/transitive settings and XR launch remain unverified.

### Recommended solution

Copy the observed base app with retained notices and only TOML table normalization.
Record raw and effective hashes/provenance. Put an XR `.kit` beside it using a
versioned dependency on `llmpda.sim` and the documented Spatial stack. Use a local
launcher to supply runtime exts/cache and this app directory explicitly, and the
existing `devPaths` override to select this repository extension. Do not copy
simulator logic or add app startup behavior. Preserve the legacy launcher as-is.

### Alternatives considered

- Inventing a reduced base app: rejected because it could omit real scientific runtime dependencies/settings.
- Replacing the USD Viewer template with a new simulator: rejected; the real app uses Kit Base Editor.
- Adding flat 2D livestream dependencies: rejected; NVIDIA distinguishes those from stereo Spatial streaming.
- Upgrading/installing XR or making simulated XR stand in for hardware: outside Task 1 and would not prove compatibility.

### Affected modules/files

Only the declared application/tool/test/documentation scope in section 3.

### Technical sources / API assumptions

- NVIDIA Kit configuration: https://docs.omniverse.nvidia.com/kit/docs/kit-manual/latest/guide/configuring.html
- Single-file app dependency semantics: https://docs.omniverse.nvidia.com/kit/docs/kit-manual/107.3.0/guide/extensions_advanced.html
- NVIDIA Spatial extension list: https://docs.omniverse.nvidia.com/xr/omniverse-spatial-docs/latest/index.html
- Actual local source/built app and existing runtime wrapper; architecture traces will be in `docs/XR_APPLICATION_ARCHITECTURE.md`.

### Risks and assumptions

Local search-folder checks and valid TOML do not prove extension dependency resolution.
Inherited XR extension settings/interactions must be inspected before any research use.
The original external application is not edited; the new source-controlled entry
point changes `${app}` location and supplies runtime folders explicitly.

### Required automated tests

Base effective hash/lock parity, XR dependency isolation/no science settings,
argument-list construction with paths containing spaces, missing app/runtime and
invalid mode, and dry-run never starts a process. Run all existing offline checks.

### Required Omniverse/runtime tests

Desktop app launch/source provenance/scene/lifecycle/shutdown, followed by XR
dependency resolution/base reuse/profile-off app launch. Hardware/stereo/pose
validation is deferred; no capability claim is made. No fake extensions or
simulated runtime evidence is allowed to establish success.

### Edge cases

Missing Kit app/cache/executable, missing source app or extension, unexpected
mode, path spaces, unresolved vendor XR dependencies, source/base settings drift.

### Independent Research review (2026-10-02)

**Recommendation:** Retain the approved source-only design. Use an exact base dependency
`"llmpda.sim" = { version = "=0.1.0" }` and these five explicit vendor dependencies:

```toml
"omni.kit.xr.core" = {}
"omni.kit.xr.ui.window.profile" = {}
"omni.kit.xr.ui.window.viewport" = {}
"omni.kit.xr.ui.stage" = {}
"omni.kit.xr.cloudxr" = {}
```

These are NVIDIA's documented Spatial application declarations. Explicit declarations
make the intended direct surface auditable; they do not prove the smallest transitive
package set. Do not invent XR package versions or locks. The documented generic bundle
is an alternative, but its broader package/settings surface is unnecessary for this
bounded foundation. Do not additionally declare OpenXR or SimulatedXR without inspecting
the actual resolved graph; the documented stack manages its own transitive dependencies.
The app should contain no XR profile/runtime/render/navigation settings or startup code;
an XR window title is the only optional settings delta. No device or scene API is needed.

The Research Agent independently reconfirmed the task branch, source/built raw SHA-256,
and absence of `omni.kit.xr.*` entries in the observed release cache. Preserve both external
files unchanged. Normalize only the first `[settings.app.exts]` header and its next assignment
into `[settings.app.exts.folders]` plus `'++' = [...]`; the generated second header remains
`[settings.app.exts]`. This preserves the same nested folders/append value and enabled locks
while becoming strict TOML. Root's independent canonical effective hash is
`6c91532c1b9380d39ca90f5e632435807b99041dda6b0a4982714a7a4bf20c9a`
(sorted JSON keys, compact separators, UTF-8, `ensure_ascii=False`), with 50 direct desktop
dependencies and 26 generated enabled locks. Tests should compare parsed semantics and
the frozen effective hash, not only the provenance file's self-reported hash.

Kit's documented single-file extension mechanism supports this composition. A positional
`.kit` becomes the top-level app; the app folder/name also controls app tokens and separate
user data/config locations. Explicit launcher search paths must supply the repository app
folder and the actual release `exts`/`extscache` folders because `${app}` relocates. Use the
existing direct `devPaths` source override for `extension/llm_pda.simulator`, plus enable
`llm_pda.simulator`. Kit deliberately prioritizes developer paths and ignores their version
checks: this is source selection, not proof of a installed/packaged release. Preserve the
existing QA wrapper. Construct argument lists with `shell=False`, validate required paths,
and expose the exact command in dry run without starting Kit. Unknown mode and missing
paths must fail explicitly; an unavailable XR app must never become a desktop fallback.

Existing ownership remains `StudyService` -> `PlatformRuntime` -> `ScenarioManager`;
`DeviceHub`/`DeviceAdapter`, `ClockMapping`/`time_mapping`, and `ExperimentLogger` remain
future device/time/recording seams. This task adds no callbacks, threads, workers, devices,
commands, scene mutations, scientific inputs, logging schema, or lifecycle owner. It does
not claim a frontend, gaze, synchronization, pose, hand input, or stereoscopic runtime.

**Material risk:** Direct XR dependencies still enable vendor code, UI, settings, and
transitive packages. Actual versions/defaults are unavailable locally. No settings-free
app file can establish that vendor startup is inert. Saved user preferences and global
configs can override defaults. NVIDIA's settings guide includes profile activation,
controller/navigation settings, and renderer tuning; do not copy its examples into this
foundation. The observed desktop `rtx.ecoMode.enabled=true` is preserved even though the
XR guide recommends disabling it for XR performance; measure/tune in a separately scoped
runtime task. The new app name may use different saved preferences from the old desktop
entry point. Preserve proprietary notices in the observed application.

Reject USD Viewer `setup` and its arbitrary stage/prim commands, 2D livestream extensions,
API scripts that enable profiles, simulated runtime as hardware evidence, and copied
viewer/frontend logic. Official vendor runtime/client lists are documentation claims, not
verification of the installed Kit build or research headset/browser combination.

**Sources checked:**

- [NVIDIA Omniverse Spatial overview](https://docs.omniverse.nvidia.com/xr/omniverse-spatial-docs/latest/index.html), updated April 24, 2026: direct XR stack; manual profile API; Base Editor versus USD Viewer message ownership; incompatibility of flat livestream extensions.
- [Kit single-file extensions and dependency rules](https://docs.omniverse.nvidia.com/kit/docs/kit-manual/107.3.0/guide/extensions_advanced.html): `.kit` composition, exact `=version` requirement, search priority, developer-path behavior. These are documented Kit semantics; verify on observed Kit 110.2.0 at runtime.
- [Kit configuration](https://docs.omniverse.nvidia.com/kit/docs/kit-manual/latest/guide/configuring.html): relocated app path, settings application, user/global config and persistent preferences.
- [Spatial XR settings reference](https://docs.omniverse.nvidia.com/xr/omniverse-spatial-docs/latest/server/03-xr-settings.html): default/preference distinction, profile and interaction examples, renderer performance tuning. This is not an exact package-default inventory.

**Implementation sequence:** Normalize/import base and provenance; add minimal composed XR
app; add local launcher/validator and targeted tests; write actual architecture traces and
runtime limitations; run targeted tests and all four repository checks; return to Orchestrator
for the frozen Pre-QA gate and independent QA. No implementation edits are made by Research.

**Additional acceptance checks:** Validator rejects any unexpected XR dependency/settings
or base semantic drift. Cover strict TOML, notices, fixed semantic hash/counts/locks, mode
isolation, source selection, dry-run non-execution, space/Unicode paths, missing app/runtime,
invalid mode, and no protected-domain changes. Runtime QA must first establish desktop
launch, selected repository extension path, scene connection, deterministic trial/reset and
callback-free shutdown/re-enable. XR QA must inspect resolved versions/configs/transitive
handlers, prove reuse of the repository base, and observe startup with no active profile or
automatic session/remote control before any headset test. Check shutdown and subsequent
desktop usability. Missing XR packages keep those runtime checks `NOT_EXECUTED`; no fake
extension or offline substitute can satisfy them. No new researcher-controlled decision is
introduced by this recommendation.
### Research resumption - 2026-10-02: authorized environment unblock

This subsection supplements earlier findings under the researcher's new authorization
for genuine package installation/configuration and startup on the same Task 1 branch.
Research performed read-only inspection/network research and no Kit launch, package
installation/extraction/import, environment change, production edit, commit or push.
The frozen design/Pre-QA obligations and earlier failure evidence are unchanged.

**Root cause:** Cycle 0 establishes that the five XR packages were absent locally and
not registered. It does not establish failed dependency resolution, inaccessible
registries, or incompatible Kit: no XR resolution was attempted under the old no-install
scope. Actual template `repo.toml` precaches only `source/apps/llmpda.sim.kit` (desktop).
Installed `kit/kernel/config/kit-core.json` already enables the genuine Nucleus registry
provider and uses `${data}/exts` as its default installation cache. QA had disabled registry
downloads explicitly for its desktop smoke. Do not describe that deliberate scope guard
as a broken installation or change it retrospectively in cycle 0 evidence.

**Actual configured public registries:** tokens independently captured in the genuine
smoke log are `kit_version_short=110.2` and `kit_git_hash=698af100`:

- `https://ovextensionsprod.blob.core.windows.net/exts/kit/prod/110.2/shared`
- `https://ovextensionsprod.blob.core.windows.net/exts/kit/prod/sdk/110.2/698af100`

The installed provider uses `/v2/registry.gz` followed by `/v2/packages/<name>.gz`.
Both exact indexes returned HTTP 200 during read-only Research inspection. Initial
requests to `<registry>/registry.gz` returned 404 because that omitted the provider's
`v2` subfolder; this was a Research URL-construction mistake, not a registry outage.
No alternate registry URL is needed or recommended.

Registry metadata advertises these real candidate IDs:

- `omni.kit.xr.core-109.0.0+698af100.wx64.r.cp312`
- `omni.kit.xr.ui.window.profile-109.0.0+698af100`
- `omni.kit.xr.ui.window.viewport-109.0.0+698af100`
- `omni.kit.xr.ui.stage-109.0.0+698af100`
- `omni.kit.xr.cloudxr-6.0.7+109.0.2.wx64.r.cp312`

The four SDK packages target exact build hash `698af100`. Core and OpenXR/SimulatedXR
native candidates target Windows x86_64, release, Python cp312; pure UI packages are
build-hash constrained. CloudXR's metadata targets Kit `109.0.2`, release, Windows x86_64,
cp312; its advertised manifest uses `writeTarget.kit=true` with a minimum-version comment.
Leave compatibility to the installed resolver; never rewrite targets, bypass constraints,
force packages across SDK hashes, or upgrade Kit to mask a solver failure. UI stage's
metadata requires SimulatedXR transitively. Installing that genuine dependency is not
permission to activate it or use it as hardware evidence.

**Recommended Implementation command:** reuse `tools.launch_simulator.build_command`
for the actual release root and `mode="xr"`; append this argv (new log path under the
resumption evidence directory):

```text
--ext-precache-mode
--/app/extensions/registryEnabled=true
--/app/extensions/registryCacheFull=D:/ov/kit-app-template/_build/windows-x86_64/release/extscache
--/app/settings/loadUserConfig=false
--/app/settings/persistent=false
--/log/file=<new absolute resolver log path>
--/log/flushStandardStreamOutput=true
```

Use argument-list execution with `shell=False` and a hidden Windows process window;
await natural completion. Snapshot existing release-cache directory/package fingerprints
first and compare afterward so desktop dependency drift is observable. Preserve source
and built external applications, repository application fingerprints, SDK/kernel, and
existing caches. No `--update-exts`, version-lock generation, clean rebuild, custom registry,
manual archive placement, fake package or system OpenXR installation is needed. Keep
existing desktop locks authoritative. Resolver exit 0 plus verified genuine downloaded
manifests is required before startup review; a partially populated cache is not success.

The destination override is source-backed: installed template
`tools/repoman/airgap/precache_exts.py` lines 54-57 uses `--ext-precache-mode`, registry
activation and `registryCacheFull`; provider e2e test `tests/test_registry_e2e.py` line 99
uses the same full-cache override. The kernel's default `registryCache` is token-relative;
`registryCacheFull` pins the exact release cache shared by normal launcher search paths.
Installed `tools/repoman/post_build.py` lines 183-184 uses disabled persistent saving and
user-config loading for deterministic dependency preparation. Do not run its broader
internal airgap workflow or the lock-update helper; those have unrelated scope/settings.
The proposed command deliberately omits a `generateVersionLock` override: absence of
lock generation is preferred to relying on an unverified native default toggle.

**Read-only vendor source inspection:** registry-advertised archives were read into memory
only, with no extraction/import/execution. Observed archive SHA-256 values:

- Core: `88615bcdda00440258b67c00d18ac89b9722f218a6907cddd4c30156b8c19574`.
- OpenXR: `aa764ccfb323c57b642169cc8e90f4f511551b66dbc86d30145bf16f9a74b5d9`.
- CloudXR: `0606476aba66121697846222e060c97509d4098416cf66f248d9f2beea3e59d8`.

Core `config/extension.toml` enables XR preference persistence. Its wrapper
`omni/kit/xr/core/scripts/xr_class_wrappers/xrcore_class_wrapper.py` line 323 requests
activation by setting `/xr/profile/<name>/enabled=true`, and line 331 disables that key.
The vendor tests explicitly use `/xr/persistence/enabled=false`. Therefore the first
QA-only startup can use the real keys `/xr/profile/vr/enabled=false`,
`/xr/profile/ar/enabled=false`, `/xr/profile/tabletar/enabled=false`, plus
`/xr/persistence/enabled=false`, disabled user-config loading/saving, and registry downloads
disabled after successful precache. Do not use guessed `defaults.xr.activeProfile` values
as an off-switch. These are startup guards, not changes to the committed app design.
Inspect all actually downloaded manifest/Python/native-module declarations first,
including profile registration and transitive SceneView/SimulatedXR components. Static
source cannot prove native plugins open no listener or start no session.

**Required validation:** preserve before/after core/application/desktop-package fingerprints;
record resolver argv, actual registry URLs, returned errors or package IDs, installation
paths and target metadata. Inspect actual downloaded startup/defaults/handlers. Then QA
runs genuine profile-off XR startup, records enabled graph/settings/profile state, checks
process-owned listeners and session inactivity, confirms repository base/simulator reuse,
scene/lifecycle/shutdown, desktop usability afterward, and all still-required runtime tiers.
First guarded startup does not establish normal-user preferences behavior. No headset,
profile/session activation, frontend, hand/gaze input, remote message/control, participant
trial/data, scientific change, or source USD save is authorized by this environment unblock.
If the genuine resolver fails, retain the exact incompatibility/network error and route it
through the Orchestrator rather than substituting another application/runtime.

**Primary documentation checked:**

- [Kit extension precache and target filtering](https://docs.omniverse.nvidia.com/kit/docs/kit-manual/latest/guide/extensions_advanced.html#pre-downloading-extensions): dependency-only download without app extension startup and target-aware resolution.
- [Kit 110.2 SDK registry](https://docs.omniverse.nvidia.com/kit/docs/kit-registry-reference/latest/110.2/110.2.0/sdk.html): exact build hash/public URL and four direct SDK XR package names.
- [Kit 110.2 shared registry](https://docs.omniverse.nvidia.com/kit/docs/kit-registry-reference/latest/110.2/shared.html): matching public URL and CloudXR 6.0.7.
- [Spatial build/launch workflow](https://docs.omniverse.nvidia.com/xr/omniverse-spatial-docs/latest/server/02-build-and-launch.html): genuine app build workflow; session-start steps remain outside this resumption.
- Actual configured provider and the exact public metadata/archive URLs above; official archive source is version-specific evidence, not runtime acceptance.

`RECOMMEND_DESIGN_REVIEW` for dependency-only genuine provisioning followed by independent
profile-off startup QA. No new researcher-controlled scientific decision is introduced.
### Research resumption - 2026-10-02: cycle 1 vendor shutdown blockers

Read-only Research traced both failures in independent QA's genuine desktop-before log
`docs/qa/evidence/TASK-0025/environment_resumption/qa_cycle_1/desktop_before/20261002T195023847Z-66df420f9606408ba3fd7af1098d4bc0/kit_run.log`.
Lines 5825/5836 record the developer-utilities TypeError and failed extension teardown;
lines 6543/6553 record the debugger RuntimeError and failed teardown. Thus the wrapper's
four unexpected errors comprise two original failures and their two shutdown wrappers.
Natural process exit 0 and simulator-owned observer release do not satisfy complete
shutdown. No XR startup was performed in that cycle; the strict failure is preserved.

**Verified inherited chain:** `llmpda.sim` -> `omni.kit.developer.bundle-0.2.0` ->
`omni.kit.dev.utilities.bundle-0.2.1` -> `omni.kit.debug.vscode-0.1.7` ->
`omni.kit.debug.python-1.0.2+698af100.wx64.r.cp312`. These failures predate XR activation
and originate in the observed desktop dependency graph, not simulator production code.

**Debugger root cause:** installed `omni/kit/debug/python.py` line 159 unconditionally
calls `debugpy.configure`, whose bundled `debugpy/server/api.py` line 84 calls
`ensure_logging`; lines 57-59 mark logging initialized. Debugger shutdown unconditionally
calls `debugpy.log_to("")` at line 184, and bundled `api.py` lines 69-71 reject that call
after initialization. The supported `debugpyLogging=false` default only guards the
optional startup logging call at lines 153-154. It cannot prevent this duplicate shutdown
configuration. Documented modes are `listen` and `connect`; neither provides a disabled
lifecycle, and an invented mode still leaves unconditional configure/shutdown calls.
[Official debugger settings](https://docs.omniverse.nvidia.com/kit/docs/omni.kit.debug.python/latest/SETTINGS.html)
confirm the exposed configuration and false logging default.

**Developer-utilities root cause:** installed
`omni/kit/dev/utilities/bundle/extension.py` line 64 registers a Workspace visibility
callback without retaining its returned handle; shutdown line 88 passes the bound
method to `remove_window_visibility_changed_callback`. The actual native signature in
QA's TypeError accepts an integer handle. Registration and removal are unconditional;
window visibility settings cannot fix the argument mismatch or complete teardown.

**Package provenance and available remedy:** read-only queries of the actual configured
110.2 shared/698af100 SDK `/v2/packages/<name>.gz` indexes found only utilities 0.2.1
and Windows release cp312 debugger 1.0.2 for this graph. The exact registry-advertised
NVIDIA ZIP members were compared in memory with installed source/config bytes; all
matched. Relevant source SHA-256 values are:

- Utilities `extension.py`: `4c0173ec637d2aae55fb16bfd582f42fae12eb2f8adc188d1621c9560132286d`.
- Debugger `python.py`: `9e865dbc5975a5e143866e422eb320541aaf2b573ecc80f5be452f70c20ecc20`.
- Bundled debugpy `server/api.py`: `b019c724a3bf2b06f1b724bd7ac48f27992edaf52312110ad62a094a4061cdbd`.

This establishes genuine upstream defects; reinstalling the same packages will reproduce
them. No supported setting or currently advertised compatible replacement was found.
Research performed no Kit launch, package installation/extraction/import, vendor patch,
production/test edit, branch change, commit, or push.

**Recommendation:** retain cycle 1 FAIL and request official NVIDIA corrected packages
compatible with build `698af100`/Windows release/cp312 for both teardown defects.
Any replacement of the protected utilities 0.2.1 base lock requires a separately approved
baseline/design revision, followed by the frozen readiness gate and independent full
shutdown QA. Do not disable/strip inherited bundles, patch or monkeypatch vendor code,
use invalid debugger modes, reverse `fastShutdown=false`, suppress errors, weaken gates,
or assume a Kit upgrade. A researcher-approved baseline redesign is a separate decision,
not an environment-only repair. Research reports `BLOCKED_TECHNICAL_UNCERTAINTY` for a
supported bounded correction; the Orchestrator owns task state and external escalation.
### Research resumption - 2026-10-02: cycle 3 XR teardown and inheritance diagnosis

Bounded read-only `API_ASSUMPTION_ERROR`/`UNKNOWN` investigation, routed under section 15.
Historical/resumed counters and all QA findings remain unchanged. New evidence only:
`docs/qa/evidence/TASK-0025/environment_resumption/research_cycle_3/source_registry_graph_evidence.json`
and `settings_semantics_findings.json`. No runtime launch, package/vendor/app/source/test/
governance change, branch switch, commit or push was performed.

**New unapproved vendor failure:** cycle 3 XR run
`20261002T203433775Z-9622e8a59ee04a48aaac1695ed45c004/kit_run.log` lines 6041-6053
records the ObserverGuard AttributeError and failed `shutdown_extensions`, at 20:36:36Z,
122.778 seconds. Installed xr_utils `sceneview_manager.py` `_set_extension_id` obtains
an ObserverGuard from `carb.eventdispatcher.observe_event` for GLOBAL_EVENT_POST_UPDATE;
its annotation still says legacy `carb.events.ISubscription`. `_shutdown_extension` line
114 calls legacy `unsubscribe()`, which is absent on this actual object. Kernel
`carb/eventdispatcher/_eventdispatcher.pyi` lines 503-510 and
[official ObserverGuard API](https://docs.omniverse.nvidia.com/kit/docs/kit-manual/latest/carb.eventdispatcher/carb.eventdispatcher.ObserverGuard.html)
provide `reset()` or object collection to stop observation. This is an upstream API
migration error, not an unsupported simulator API call.

The error prevents line 115 clearing the class-owned guard reference and line 118
processing the remaining deferred-deletion queue. Earlier viewport-frame cleanup may
already have executed. Do not claim that releasing one observer proves complete scene
view/queue cleanup, deterministic re-enable, or callback-free shutdown.

The exact configured SDK `/v2/packages/omni.kit.scene_view.xr_utils.gz` offers only
`omni.kit.scene_view.xr_utils-1.0.2+698af100`; the matching shared index has no such
package (HTTP 404). The advertised NVIDIA archive is
`https://d4i3qtqj3r0z5.cloudfront.net/omni.kit.scene_view.xr_utils-79243322b1df2217.zip`.
In-memory source/config comparison found exact byte matches. Installed and advertised
`sceneview_manager.py` SHA-256 is
`627d2fe30afb78c25b0aceb21564aa83fc3dbeb04da31f86f346820a272849f5`.
No supported setting disables this unconditional lifecycle registration/teardown.
No currently advertised compatible correction was found. Minimum external action is
an official NVIDIA corrected package compatible with SDK hash 698af100, implementing
ObserverGuard release and completing subsequent cleanup, plus explicit researcher
package-change authorization. No vendor patch, replacement install, SDK upgrade,
new waiver, gate suppression or automatic further runtime QA is recommended.

**Inheritance observation:** compare the fresh cycle 3 desktop-before run
`20261002T203354697Z-bcfebd80cad84ae0bf906b050adca38f` with the XR run above.
[Kit single-file and extension settings semantics](https://docs.omniverse.nvidia.com/kit/docs/kit-manual/latest/guide/extensions_advanced.html)
apply extension settings as defaults, retaining pre-existing conflicting values in
reverse startup order. A dependency on a `.kit` app unrolls its extension graph; it
is not a guarantee that its defaults replace top-level application initialization.
XR's Applied configs includes kernel config and only the top-level XR file. This
corrects the earlier assumption that nested base dependency alone proves all effective
settings equivalent; source/config preservation remains independently established.

- Font: raw `${fonts}/OpenSans-SemiBold.ttf` expands through the XR log's line 45 fonts
  token to exactly the desktop-recorded release font path. Installed native consumer
  `kit/dev/include/omni/ui/IGlyphManager.h` line 32 uses `/app/font/file`. The header has
  no implementation or loaded-path getter, so same referenced file is established;
  actual loaded/rendered font equivalence and initialization timing remain unverified.
- Environment: `LLM PDA Simualator` versus `default` is genuine effective scalar drift.
  [IApp API](https://docs.omniverse.nvidia.com/kit/docs/kit-manual/110.0.0/omni.kit.app/omni.kit.app.IApp.html)
  identifies this as application environment, distinct from title/name. Prior native
  initialization plus non-overriding nested defaults is a plausible cause; the exact
  native initializer is unavailable. Do not silently exempt this protected value or
  automatically edit the XR app to repair it.
- Enabled array: CLI simulator appears first; nested defaults retain base entries 1-25,
  omitting the first curve lock entry. This list is not the complete enabled graph.
  All 26 imported locks have identical enabled package IDs and paths in both runs,
  including curve.core 1.6.0. All 205 desktop-enabled packages remain enabled in XR
  (217 total), with no changed package IDs. This proves current selection equivalence,
  not future curve-lock enforcement; the missing requested lock remains an obligation
  to inspect rather than normalize away. Source lock entries remain byte-preserved.

**QA semantic correctness requirements:** keep raw evidence; use fresh paired baselines,
record runtime token resolution and font-consumer evidence before asserting equivalent
paths, and compare canonical lock obligations to actual enabled IDs/paths rather than
array order alone. Retain environment drift and missing lock-request evidence as
separate findings. Negative checks must still detect changed resolved font files,
disabled/version-changed locked extensions, and environment changes. This is a proposed
QA observation clarification, not authorization to weaken a gate or ignore config drift.
Even a separately approved observation repair cannot resolve the new shutdown failure.
Research reports `BLOCKED_TECHNICAL_UNCERTAINTY` for a supported bounded runtime remedy;
external vendor action and any protected design change remain Orchestrator/researcher
controlled. No further QA retry should run solely to rediscover this unapproved error.

### Research resumption - 2026-10-02: owner-directed minimal dependency design candidate r2

Read owner attachment `43a4b17f-f607-4e21-8aef-a4a6223d674b/Pasted text.txt`, current
section 16, governance and role instructions. Branch remains `xr/task-01-app-foundation`;
HEAD remains `f34eecfd766dad50f2775a24645e18f7e5e0e1f0`. This continues resumed rework
2/3; no new runtime/QA cycle occurred. Research edits only this section and creates new
evidence under `environment_resumption/dependency_minimization/research/`.

**Complete trace:** installed manifests for all 217 enabled cycle 3 XR selections were
parsed and hashed against the recorded graph, including nested filtered dependencies.
Exactly one dependency path reaches the failing package:
`llmpda.sim.xr -> omni.kit.xr.ui.stage -> omni.kit.scene_view.xr_utils`.
Core, CloudXR, profile UI, viewport UI and the desktop base have no path to that utility.
Stage UI also requires `omni.kit.scene_view.xr`, profile UI, viewport UI and SimulatedXR.
CloudXR requires OpenXR; OpenXR requires core. SimulatedXR is required by stage UI and
optional in profile/viewport UI, not required by the core/CloudXR runtime chain.
`dependency_trace.json` preserves every manifest dependency table/path/hash, each direct
root's path result and a conservative closure including enabled optional metadata edges.
Static closure counts are not predictions for kernel/CLI-rooted enabled runtime counts.

**Recommended exact direct dependencies for r2:**

```toml
[dependencies]
"llmpda.sim" = { version = "=0.1.0" }
"omni.kit.xr.core" = {}
"omni.kit.xr.cloudxr" = {}
```

OpenXR remains a genuine mandatory transitive dependency. Omit the three XR UI tooling
roots and their unneeded SimulatedXR/SceneView closure for this profile-off server
foundation. Preserve the unchanged desktop app and repository simulator source override.
No native package is removed from cache, replaced, patched or force-disabled. This changes
the project-owned requested feature set; the omitted stage widgets, XR menu/panel,
XR viewport controls, tools and GUI layers are outside Task 1's foundation requirements.
The existing desktop viewport/UI remains. Core still owns profiles/frame scheduling and
its singleton/components; CloudXR still supplies its runtime plugin through OpenXR.
Future Task 2 retains that real rendering/transport path but has no streaming acceptance
from this investigation. Its required interaction/UI/runtime setup must be reviewed then.

**Primary evidence and documentary limit:**

- Genuine CloudXR 6.0.7 `config/extension.toml` depends only on OpenXR. Its shipped
  `tests/cloudxr_test.py` lines 34-66 starts the service through core's programmatic
  profile helper and checks runtime/signaling logs; `registration_test.py` lines 21-35
  queries registered OpenXR runtime services. Neither tests nor core test helpers import
  or dynamically enable the three UI modules or xr_utils. These tests were inspected,
  not executed. `primary_source_support_and_limits.json` records exact source hashes.
- [Spatial core concepts](https://docs.omniverse.nvidia.com/xr/omniverse-spatial-docs/latest/development/core-concepts.html)
  describes core-owned profiles/system plugins/scheduling and SimulatedXR's development
  purpose; [Kit extension roles](https://docs.omniverse.nvidia.com/kit/docs/kit-manual/110.0.0/guide/kit_exts.html)
  distinguishes runtime infrastructure from stage/profile/viewport tooling.
- [XR settings reference](https://docs.omniverse.nvidia.com/xr/omniverse-spatial-docs/latest/server/03-xr-settings.html)
  explicitly says “Disable the default XR UI (for headless or custom UI)”. That setting
  alone does not unload xr_utils or cure its shutdown; no such setting override is proposed.
- [Build/launch](https://docs.omniverse.nvidia.com/xr/omniverse-spatial-docs/latest/server/02-build-and-launch.html)
  documents headless operation with programmatic activation. Task 1 activates no profile
  and adds no headless, session, runtime-selection, world or networking command.
- The [full Spatial app-creation guide](https://docs.omniverse.nvidia.com/xr/omniverse-spatial-docs/latest/server/01-create-kit-xr-app.html)
  says “the following extensions must be present in your application’s dependency tree”
  and lists all five. Accordingly, reduced r2 is a bounded Task 1 foundation inference
  supported by actual vendor metadata/test architecture; it is not claimed to be NVIDIA's
  complete guide-conformant streaming deployment or a validated future Task 2 subset.

Classification recommendation is **A, optional dependency problem for this bounded
profile-off Task 1 foundation**, approved as that scope interpretation by the Orchestrator.
The bad shutdown call remains a genuine published source defect in the omitted tooling,
and remains fatal whenever it occurs; no new waiver is introduced. A separate 109.0.3
reference SDK installation/test is **NOT_PERFORMED** because the failing UI utility is
not required for the chosen Task 1 foundation. B/C classification for the complete UI
stack/reference environment remains unresolved; do not infer a supported hardware result.
Current runtime stays Kit 110.2.0+feature.342835.698af100.gl, core/OpenXR/UI 109.0.0,
CloudXR 6.0.7+109.0.2, with no install/update/runtime-baseline change.

**Inheritance correction:** permit only the existing XR window title and a top-level
application metadata echo of `app.environment.name = "LLM PDA Simualator"`, exactly from
the independently hash-frozen unchanged desktop base. This repairs the real observed
scalar drift without reasserting physics/rendering/science defaults. No other setting
is added. Keep ecoMode true and all protected scientific values untouched. Profile-off
QA guards remain in place; no auto-start declaration is added. Raw settings/list values
stay in evidence. QA must resolve font strings with the actual running tokens interface
before comparing referenced paths; same file is not proof of loaded font-face equality.
Validate all 26 enabled locked package IDs/paths and all 205 fresh desktop graph selections
in the XR run, rather than equating `/app/exts/enabled` array order with the full graph.
The mutable array remains auditable; future lock enforcement is not established by
current selection parity. Unexpected drift still fails, including environment-name drift.

**Implementation scope and tests:** Orchestrator should freeze r2 before implementation.
Expected edits are `apps/llmpda.sim.xr.kit`, exact dependency/settings expectations in
`tools/validate_applications.py`, meaningful corresponding existing foundation tests in
`tests/test_xr_application_foundation.py`, and `docs/XR_APPLICATION_ARCHITECTURE.md`.
Do not edit the normalized base/provenance hashes, simulator extension, USD, general QA
policy, vendor packages or governance. Validator independently binds metadata echo to the
approved base and permits only that echo/title. Tests reject missing core/CloudXR/base,
reintroduced UI or streaming/world dependencies, changed metadata echo and extra settings;
retain all existing foundation/regression protections. Update only new task-local QA
observers to the approved r2 graph/owners, retaining old observers and raw failures.

**Pre-QA r2 obligations:** preserve source provenance/50 dependencies/26 locks, desktop
isolation, launcher source/search-path semantics and protected file/domain fingerprints.
Freeze the exact three-entry XR dependency map and title/environment settings allowlist
in a new externally supplied anchor/digest; preserve r1 anchors/history. Runtime checks
require core/OpenXR/CloudXR selected from genuine existing packages; omitted UI/SceneView/
SimulatedXR packages disabled, one core Python owner and its observed component set,
registered CloudXR runtime evidence where available, profiles all disabled/current empty,
XR inactive, no unintended session/listener, exact desktop/lock graph and protected-setting
parity, scene/reset/camera integrity, full shutdown, repeated launch and desktop-after.
Do not require absent stage tool/GUI registration counts or pretend native cardinality is
observable. Application/project/USD validation, all existing 17 foundation tests, all 347
regression tests, deterministic build and fresh independent desktop/XR QA remain required.
Both exact existing owner exceptions remain unchanged; every new unapproved error fails.
Research issues `RECOMMEND_DESIGN_REVIEW` for r2; runtime result remains unverified.

### Research handoff

`RECOMMEND_DESIGN_REVIEW` for statically verifiable source foundation; runtime remains unverified.

## 8. Orchestrator design decision

**Decision:** APPROVED within the user's bounded source/configuration task  
**Approved design revision:** xr-task-01-r1  
**Acceptance criteria frozen:** YES

Independent Research / Solution review confirmed revision xr-task-01-r1 after
the researcher authorized subagents. Use the explicit five-extension NVIDIA
Spatial list and exact base dependency `version = "=0.1.0"`; no broad bundle or
XR settings beyond an optional title. No frozen obligation changed.

Implementation review identified Windows `core.autocrlf=true` and no `.kit` rule
in the existing `.gitattributes`. Approve one `*.kit text eol=lf` entry so the
observed normalized source fingerprint remains stable after checkout. Existing
attributes are preserved. Also prohibit launcher terminate/kill on interruption:
normal Kit shutdown must retain callback cleanup and logger finalization.

Full implementation regression found a pre-existing Task 0 stale AGENTS.md
source-reference fingerprint in the memory catalog. The researcher explicitly
approved the exact reference repair and resuming XR Task 1 on this branch.
TASK-0026 records that separately approved metadata follow-up; XR Task 1 is held
while it runs. No XR Task 2 or new branch is introduced. The original two failed
tests and evidence remain preserved; no frozen obligation or protected policy
is changed by the repair.

TASK-0026 independent QA cycle 0 issued PASS for that exact metadata repair.
XR Task 1 resumes from IMPLEMENTING with its source design unchanged. Before
application QA, append actual runtime/app folders through documented
`--ext-folder` flags instead of replacing the existing search-folder list;
preserve Kit's existing default/user folders. Update its argv tests and docs,
then rerun the frozen XR readiness gate. This does not change obligations.

Prepare the real application layer; do not enable a profile or introduce runtime
logic. Stop at a pushed development branch with explicit manual/QA gaps. Do not
represent this branch as a QA-approved feature or release candidate.

The Orchestrator reran the independently anchored deterministic gate after the
launcher correction: `PRE_QA_READY`, all 15 obligations satisfied, including the
17 new offline tests. Machine output is preserved in
`docs/qa/evidence/TASK-0025/pre_qa_ready.json`. Independent application QA cycle 0
is authorized with the root-supplied anchor digest. Required runtime checks that
cannot execute must remain explicit and cannot produce an overall QA PASS.

### Approved environment investigation - 2026-10-02

Use the genuine installed Kit resolver without changing the source app contract.
The installed NVIDIA `kit/dev/tools/repoman/precache_exts.py` uses
`--ext-precache-mode`, `registryEnabled`, `registryCacheFull`, persistent/user
configuration controls and detailed solver explanations. Official Kit documentation
states this mode downloads dependencies without starting application extensions.
Approve existing XR launcher argv plus those resolver controls, an explicit normal
release `extscache` destination, no version-lock generation and unique task logs.
Do not invoke update/clean/rebuild helpers or upgrade Kit. Snapshot the existing
cache/manifests and source configuration before mutation. Preserve normal registries.

After resolution, inspect genuine package manifests/startup/defaults before XR
application startup; no profile/session activation or browser/hardware is in scope.
An unsuccessful resolution must report actual solver/network/platform evidence,
not an inferred package absence. Environment changes do not authorize source
science changes or weakening frozen readiness obligations. Independent QA will
receive the same root-owned read-only anchor and external expected digest.

The resumed source readiness gate is `PRE_QA_READY`: all 15 unchanged frozen
obligations passed, including all 17 foundation tests. Evidence is
`docs/qa/evidence/TASK-0025/environment_resumption/pre_qa_ready.json`.
Approve independent cycle 1 runtime execution using the vendor-backed profile-off
guards in the implementation handoff, actual source apps, full normal shutdown,
and evidence-only observation/probe copies. Required genuine XR resolution,
startup, base reuse, desktop usability and clean shutdown must pass. The current
researcher request defines acceptance as the Task 1 application foundation:
frontend, stereo browser client, gaze, participant controls, remote commands and
hardware sessions are outside this cycle. No release or scientific-trial acceptance
is inferred from this scoped application result.

### Implementation r2 handoff - 2026-10-02

Implemented only the owner-directed r2 minimal application design. Changed
`apps/llmpda.sim.xr.kit`, `tools/validate_applications.py`,
`tests/test_xr_application_foundation.py`, `docs/XR_APPLICATION_ARCHITECTURE.md`,
this assigned handoff append and new task-specific evidence. Direct dependencies now
match the independently approved spec exactly: base `=0.1.0`, XR core and CloudXR.
Removed only the three optional XR UI roots. The only settings are the approved XR
title and the exact unchanged base environment-name metadata echo. No profile/session,
science, renderer or auto-start setting was added.

The validator enforces the exact minimal dependency set and ties the metadata echo
to the independently hash-frozen base. All 17 test methods remain, including the
frozen fail-closed dependency method. Independent literal expectations and expanded
negative cases reject missing core/CloudXR, optional flags, UI/OpenXR/SimulatedXR
reintroduction as direct roots, bundles/unapproved roots, metadata drift and existing
scientific/start/world-setting violations. No existing general tests or QA gate changed.

Fresh application validation, all 17 foundation tests, project validation, USD validation,
all 347 regression tests, normal extension build and both actual-path dry runs PASS.
Complete commands/outputs, before/after fingerprints and reviewed source diff:
`docs/qa/evidence/TASK-0025/dependency_minimization/implementation/20261002T205822Z/`.
Exact candidate dependency/settings spec comparison passes. All 1,789 protected
production/source/vendor/runtime records and all 212 cache names are unchanged.
Normal ZIP SHA-256 remains
`584fc605a3ff8e77fe98e9bedef57fc2f8d98426f88c3eaa184377a6a4f281c4`.

Base app, provenance, launcher, scientific sources, governance, general QA, catalog
and genuine package/kernel baseline remain untouched. No runtime, reference SDK test,
install/update, fake vendor package, suppression, new exception, branch, commit, push,
merge or Task 2 work occurred. Historical QA failures remain authoritative; the r2
choice is classification A only for this profile-off foundation, not complete NVIDIA
five-extension streaming guidance or an accepted hardware/client subset.

`READY_FOR_PRE_QA: YES` for r2 implementation. Root owns the newly frozen independently
anchored gate and subsequent QA cycle 4. This continues resumed rework 2/3 without
renumbering history. Actual minimal graph, semantic font/base/lock parity, stability,
repeat/re-enable, full shutdown and desktop-after acceptance remain pending independent
QA; neither source tests nor dependency minimization supplies runtime PASS.

## 9. Implementation record


**Implementation Agent status:** Source foundation implemented; resumed offline checks pass after independently QA-approved TASK-0026 metadata repair. Original failure and evidence retained below. No runtime launch or QA self-approval.

### Files changed

- `apps/llmpda.sim.kit` (new): observed base with preserved notices and only approved TOML/newline normalization.
- `apps/llmpda.sim.xr.kit` (new): exact base inheritance, five documented XR dependencies, window title only.
- `apps/application_provenance.json` (new): observed source/built and normalized/effective fingerprints, dependency/lock counts and runtime limitation.
- `tools/launch_simulator.py` (new): explicit local mode/runtime, validated paths, repository source/search folders, argv dry run and blocking shell-free launch.
- `tools/validate_applications.py` (new): frozen observed hashes, exact XR contract and core isolation checks without simulator/Kit imports.
- `tests/test_xr_application_foundation.py` (new): 17 offline tests for provenance/isolation, failure boundaries, source selection, Unicode/space paths, dry run and normal-shutdown preservation on interruption.
- `docs/XR_APPLICATION_ARCHITECTURE.md` (new): actual app/lifecycle/config-loading/camera/device/time traces, commands, manual checks and unresolved vendor defaults.
- `README.md`: application layout and architecture-document link.
- `.gitattributes`: one Orchestrator-approved `*.kit text eol=lf` entry to keep checked-out normalized bytes stable.
- This manifest section 9 and task-specific offline evidence under `docs/qa/evidence/TASK-0025/implementation/20261002T185301Z/`.

### Implementation summary

Observed raw SHA-256 is `30c0bff301d86ac888cc540a9ed7508334f089330632591666517994a5409da0`.
Normalized repository base byte SHA-256 is `b499ff67a4ae7be3a69f1c3b633f88df196d2977e111002b615c92da797784e9`;
its canonical effective hash equals the independently supplied `6c91532c1b9380d39ca90f5e632435807b99041dda6b0a4982714a7a4bf20c9a`.
All 50 dependencies, 26 observed locks and effective desktop settings are preserved.
The validator trusts frozen design constants rather than candidate provenance alone.

XR remains application-only; no simulator lifecycle/device/time/logger/USD/scientific implementation changed.
No profile/session/trial start, viewer command bridge, generic XR bundle, fake packages, package installation,
2D streaming or fallback was added. Vendor default behavior is explicitly unverified.
Real launch leaves normal Kit shutdown with the application; an interrupted launcher returns 130 and tells
the operator that Kit may remain running and should be closed normally through its UI.

### Tests added/updated

Added 17 pure offline tests in the new test file. Existing tests and QA harness are unchanged.
Mocks and local path fixtures exercise Python logic only and are never claimed as runtime/XR evidence.

### Commands executed

Prior Orchestrator branch/setup commands retained: `git fetch origin`; `git pull --ff-only origin main`
(already current); `git switch -c xr-integration`; `git push -u origin xr-integration` (success);
`git switch -c xr/task-01-app-foundation` (success).

Implementation commands, all executed from repository root; full output is preserved in the evidence directory:

- `python tools/validate_applications.py`: PASS_OFFLINE.
- `python -m unittest discover -s tests -p test_xr_application_foundation.py -v`: PASS, 17 tests.
- `python tools/validate_project.py`: PASS.
- `python tools/validate_usd_paths.py scenes/highway_v4_physics.usda`: PASS.
- `python -m unittest discover -s tests -v`: FAIL, 347 tests, two existing repository-memory authority failures.
- `python tools/build_extension.py`: PASS (development artifact only).
- `python tools/launch_simulator.py --kit-root D:/ov/kit-app-template/_build/windows-x86_64/release --dry-run`: PASS; no process started.
- Same dry run with `--mode xr`: PASS; no process started or dependency resolution attempted.
- Read-only protected-path Git diff: empty. `AGENTS.md` worktree bytes equal HEAD.

### Deviations / blockers

Starting untracked prior QA evidence is preserved and excluded from Task 1 staging.
The one `.gitattributes` addition was approved by the Orchestrator after discovering `core.autocrlf=true`.
XR packages are absent from the observed cache; actual dependency versions/defaults, profile state,
network handlers, rendering performance and runtime compatibility remain unverified. Base eco mode is
preserved despite the vendor XR tuning example. No hardware/session or runtime PASS is claimed.

Full regression fails in `test_repository_memory.AuthorityTests.test_all_catalog_records_have_current_authority`
and `CliTests.test_validate_cli_emits_canonical_json_and_success`: catalog authority expects AGENTS.md SHA-256
`5a27a2b4242a4a54361fb0cb6e0966cab118532ced9409cfa41a832c0d988818`, while unchanged HEAD/worktree hashes to
`96f66917af4dce466cde7fe539b8c0c3edf2f20ced4e774ff3e0da964679f3ab`.
`baseline_authority_diagnosis.json` records the read-only proof. No protected authority metadata or
assertions were weakened to mask the failure. Required regression failure remains release-blocking and
is returned to the Orchestrator for routing; Task 1 does not authorize a baseline-memory repair.

### Implementation handoff

`READY_FOR_PRE_QA: NO` while the required full regression fails.
All source foundation artifacts are reviewable; the Orchestrator owns the anchored gate and any failure routing.
`READY_FOR_QA: NO`; no independent runtime PASS or validated release is claimed.

### Resumption record - 2026-10-02

The Orchestrator resumed XR Task 1 after TASK-0026 independent QA PASS. The separately approved
catalog-reference repair restores the full-regression authority check; the original Task 1 failures,
diagnosis and earlier readiness record above remain preserved as historical evidence. This resumption
supersedes the earlier blocked readiness, without changing the frozen design/anchor/obligations.

The bounded launcher correction appends three `--ext-folder <absolute path>` pairs for release `exts`,
release `extscache` and repository `apps`, preserving Kit/kernel/user default search locations instead
of replacing `/app/exts/folders`. Exact argv tests reject the replacement setting and retain space/
Unicode path coverage. `devPaths` repository-source override and `--enable llm_pda.simulator` remain
unchanged. Updated only `tools/launch_simulator.py`, the new argv test assertions, architecture docs,
this section and task evidence; base/XR/provenance application values did not change.

Fresh complete evidence: `docs/qa/evidence/TASK-0025/implementation/20261002T191006Z/`.
Commands/results:

- `python tools/validate_applications.py`: PASS_OFFLINE.
- `python -m unittest discover -s tests -p test_xr_application_foundation.py -v`: PASS, 17 tests.
- `python -m unittest discover -s tests -v`: PASS, 347 tests.
- Desktop and `--mode xr` actual-path `--dry-run` commands documented above: PASS, no process started.
- Protected-domain Git diff: empty; application fingerprints recorded in `scope_proof.json`.

Project/USD/build checks were not repeated because their inputs remain unchanged; prior passing outputs
are preserved. Existing extension ZIP remains byte-identical to the accepted baseline as independently
reported in TASK-0026 QA; the fresh scope proof records its hash. Independent QA owns reuse decisions.
No runtime/profile/session/hardware trial, package install, branch change, commit or push was performed.
XR vendor resolution/defaults and runtime approval remain unverified.

**Current implementation handoff:** `READY_FOR_PRE_QA: YES`.
`READY_FOR_QA: NO` until the Orchestrator's anchored gate passes; no runtime PASS or release claim.

### Environment acceptance resumption - 2026-10-02

Researcher authorization in section 1 superseded the earlier no-install restriction solely for legitimate
Task 1 dependency setup/application QA. Implementation performed only the Orchestrator-approved
resolver-first phase on existing branch/commit `f34eecfd766dad50f2775a24645e18f7e5e0e1f0`.
No normal XR startup, profile/session/hardware connection or scientific trial was performed.

Before and after resolver setup, all current offline checks passed: application validator, 17 foundation
tests, project validation, USD validation, all 347 unit tests, and normal extension build. ZIP SHA-256
remains `584fc605a3ff8e77fe98e9bedef57fc2f8d98426f88c3eaa184377a6a4f281c4`.
Complete evidence is `docs/qa/evidence/TASK-0025/environment_resumption/implementation/20261002T193454Z/`.

The genuine existing launcher's XR argv plus documented `--ext-precache-mode`, registry enabled,
explicit normal release `registryCacheFull`, disabled user-config/persistent loading, disabled
version-lock generation, detailed solver output and unique log ran hidden with `shell=False`.
`resolver_command.json` preserves exact argv/settings. Resolver exited naturally 0 in 9 seconds;
no forced termination, update-exts, registry override guess, Kit upgrade or fake/copied dependency.
Normal Kit registry installed 12 genuine packages in its per-user store and linked them into the
intended release cache (200 -> 212 entries). Exact all-12 names, manifest/tree/native binary SHA-256s,
resolved store paths and parsed dependencies are in `downloaded_package_fingerprints.json`.
Requested versions are XR core/UI 109.0.0+698af100 and CloudXR 6.0.7+109.0.2.wx64.r.cp312;
the actual Kit 110.2 resolver selected them without compatibility override.

Before/after inventories confirm all 68 kernel config fingerprints, external source/built app bytes,
repository apps and existing package manifests unchanged; final protected-domain diff is empty.
`final_scope_proof.json` also verifies repository launcher/validator/tests/catalog unchanged.
The only tracked edits in this phase are the authorized minimal dated architecture-document update
and this section 9 resumption record; original source observations, failed evidence and frozen anchors
remain intact. Historical app provenance remains an initial observation rather than a current cache claim.

Downloaded source confirms persistence defaults true, `/xr/persistence/enabled` selects the persistence
prefix, and core APIs control `/xr/profile/<name>/enabled`. Defaults name vr/ar/tabletar. Stage startup
registers Grab/Select/Teleport/Navigation/Menu/Move and hand/controller components; core conditionally
adds zeroconf. CloudXR/OpenXR include native plugins. Vendor integration tests explicitly activate vr
with cloudxr to start service/signaling. These are actual vendor capabilities; source inspection cannot
prove inactive startup/listener absence or complete native/world-command isolation. A four-token USD
Viewer Python scan had zero matches in new non-test source and is explicitly not a native-handler proof.
`downloaded_inspection.json` records source fingerprints and these limits.

`candidate_qa_startup_plan.json` returns proposed evidence-only QA argv for root approval: existing XR
launch plus registry disabled, loadUserConfig=false, persistent=false, generateVersionLock=false,
app.fastShutdown=false, xr.persistence.enabled=false and vr/ar/tabletar profile enabled=false.
No source settings change is proposed. Independent QA must capture real graph/base/source reuse,
all actual profile states/current profile/XR enabled state, native errors and process-owned listeners,
await full normal shutdown/resource release, and verify subsequent desktop usability. QA owns startup
and verdict; no runtime approval is inferred from resolver success or controlled preferences.

**Current implementation handoff:** `READY_FOR_PRE_QA: YES` for completed environment setup/documentation.
No normal XR runtime PASS, headset support, release readiness, commit/push or Task 2 claim.

## 10. QA record

**QA Agent status:** Independent QA completed; runtime environment blocker  
**QA cycle:** 0  
**Overall verdict:** FAIL

### Automated/offline validation

Independent external anchor canonical SHA-256
`3e8f502e4fd28e91e1b186a8250d09c8c7a566fb6eee358700f8fd7479ab73da`, exact
approval tuple and all 15 frozen obligations verified; new gate result `PRE_QA_READY`.
All commands newly executed on Windows / Python 3.12; no PASS checkpoints reused:

- Application validator: exit 0, `PASS_OFFLINE`.
- Foundation unittest discovery: exit 0, 17 tests.
- `python tools/validate_project.py`: exit 0, 42 modules, 8 scenarios, 5 conditions.
- `python tools/validate_usd_paths.py scenes/highway_v4_physics.usda`: exit 0, USDA text fallback.
- `python -m unittest discover -s tests -v`: exit 0, all 347 tests.
- `python tools/build_extension.py`: exit 0, normal direct-import v0.8.0 ZIP;
  SHA-256 `584fc605a3ff8e77fe98e9bedef57fc2f8d98426f88c3eaa184377a6a4f281c4`.
- Desktop and XR real-runtime-path dry runs: exit 0; no dependency/runtime validation claimed by dry run.

### Omniverse/runtime environment

Genuine desktop minimal smoke: PASS, repository `apps/llmpda.sim.kit` 0.1.0,
Kit `110.2.0+feature.342835.698af100.gl`, existing highway physics scene.
Run ID: `20261002T191903154Z-4be4e2f56498445d823b80176e433e9a`.
All accepted wrapper/probe gates passed: repository simulator 0.8.0 provenance, stage/prims/camera
path, timeline play/advance/stop, stage reopen/reset, awaited stage close, post-quit/pre-shutdown,
observer release 2 -> 0, natural process exit 0, stable complete log, zero unexpected errors.

Captured actual extension graph contains 227 registered entries. Repository base `.kit` and
simulator are enabled from their exact repository paths; repository XR app is discovered but disabled.
Kernel/core/user and all three appended launcher search folders are preserved. Graph confirms no
registered package for any of the five vendor XR dependencies.

QA-only wrapper under task evidence preserves the accepted production probe and all existing gates.
It adds the launcher folders, documented `registryEnabled=false` download guard, read-only startup
graph capture and hidden process window; the accepted probe pins extension ID `llm_pda.simulator-0.8.0`.
No production harness or defaults were changed. Saved user preferences loaded normally; this is not
verification of exact uninstrumented normal-user defaults or XR vendor defaults.

Required XR smoke: `NOT_EXECUTED`. No package install/download, fake XR, profile/session activation,
headset connection, participant trial/recording, or source USD save was performed.

### Regression tests

Offline full regression: 347 tests passed. Existing tests/harness and protected core/governance/
USD/scenario/condition paths have empty diffs against accepted Task 0.
Candidate fingerprints before/after offline and real desktop smoke are identical; observed external
source/built app and approved anchor remain unchanged. TASK-0026 separately approved catalog repair
is retained unchanged. Earlier Task 1 failed regression/diagnosis/proposal evidence is preserved.
Tier 3 full runtime regression: `NOT_EXECUTED`; progression stopped at required XR smoke availability.
Desktop timeline/reopen smoke does not establish full trial/reset/abort/re-enable/physics acceptance.
Fabric interface-version, physics-stage-update and no-simulation-registered warnings are retained in
full logs and are not treated as full physics validation.

### Feature tests

AC-1, static AC-2, AC-4, AC-5 offline, AC-6: passed within tested scope.
AC-3 source selection passed in genuine desktop smoke; XR resolution/base reuse/profile-off startup/
shutdown remain unverified. AC-7 commit/push is the Orchestrator's subsequent authorized development
handoff and was not performed or accepted by QA. No overall runtime feature readiness is established.

### Edge/adversarial tests

The 17 offline foundation tests cover config/provenance drift, unauthorized XR settings/dependencies,
mode isolation, missing runtime/app inputs, Unicode/space paths, dry-run non-execution and interrupted
launcher shutdown ownership. Tier 4 runtime edges: `NOT_EXECUTED` after required XR smoke block.

### Evidence/logs

`docs/qa/evidence/TASK-0025/qa_cycle_0/`: `offline_summary.json`, `pre_qa_independent.json`,
`independent_scope_proof.json`, `qa_verdict.json`, `qa_report.md`, source fingerprints and full offline logs.
Real smoke full log/evidence: `desktop_smoke/20261002T191903154Z-4be4e2f56498445d823b80176e433e9a/`.
Copied Kit log is complete/stable: 918887 bytes; wrapper/probe/lifecycle/graph evidence adjacent.
`runtime_wrapper_delta.diff` preserves exact test instrumentation; original QA harness unchanged.

### Failure details

Expected: genuine XR dependencies resolve; actual graph/defaults/base reuse/profile-off startup and
shutdown execute and pass. Observed: `omni.kit.xr.core`, `omni.kit.xr.ui.window.profile`,
`omni.kit.xr.ui.window.viewport`, `omni.kit.xr.ui.stage`, and `omni.kit.xr.cloudxr` are absent from
actual registered graph and inspected local runtime package directories. XR application was not launched
because resolving missing packages/vendor defaults would exceed the approved no-install scope.
Required XR smoke, full runtime regression and runtime edge criteria are `NOT_EXECUTED` and block PASS.

### Failure classification recommendation

`ENVIRONMENT_ERROR`. Recommended route: Orchestrator delivers the explicitly authorized development
branch for source review with this blocker and unexecuted runtime checks disclosed; no QA-approved
feature/release claim. Environment resolution requires separately scoped researcher direction.

### Environment acceptance resumption QA - 2026-10-02 (cycle 1)

**QA Agent status:** Independent cycle 1 completed; stopped at desktop full-shutdown failure
**QA cycle:** 1
**Overall verdict:** FAIL
**Failure classification recommendation:** `ENVIRONMENT_ERROR`

The independently received canonical anchor digest
`3e8f502e4fd28e91e1b186a8250d09c8c7a566fb6eee358700f8fd7479ab73da`, exact tuple and
all 15 frozen obligations verified; fresh `PRE_QA_READY`. All offline checks independently rerun:
application validator, 17 foundation tests, project/USD validation, all 347 tests, normal extension
build and desktop/XR actual-path dry runs exited 0. Normal ZIP SHA-256 remains
`584fc605a3ff8e77fe98e9bedef57fc2f8d98426f88c3eaa184377a6a4f281c4`. No PASS reused.

Real desktop run `20261002T195023847Z-66df420f9606408ba3fd7af1098d4bc0` selected the repository
base app 0.1.0 and simulator 0.8.0 on Kit `110.2.0+feature.342835.698af100.gl`.
Accepted probe and 11 additional observer checks passed: source provenance, scene/prims/camera,
timeline play/stop, stage reopen/reset, camera transform parity, source USD bytes, approved false
guards and desktop XR isolation. Full shutdown (`app.fastShutdown=false`) was actually executed.
Stage close, lifecycle events, QA observers 2 -> 0 and natural main exit 0 passed.
The overall wrapper is FAIL because `no_unexpected_python_or_kit_errors=false` (4 unexpected lines).

Two installed baseline vendor shutdown exceptions are independently confirmed:

- `omni.kit.dev.utilities.bundle-0.2.1`, `extension.py:88`: a bound method is passed to
  `remove_window_visibility_changed_callback`; the actual native API requires an integer handle.
  `TypeError: remove_window_visibility_changed_callback(): incompatible function arguments`.
- `omni.kit.debug.python-1.0.2+698af100.wx64.r.cp312`, `python.py:184`:
  `debugpy.log_to("")` runs after startup `debugpy.configure` has begun logging.
  `debugpy/server/api.py:71` raises `RuntimeError: logging has already begun`.
- Each emitted an additional `omni.ext.plugin` `shutdown_extensions` failure line.

The complete stable raw log (1,015,668 bytes) and minimum tracebacks are retained. Graphics live-device
refcount 9 and vendor extension-object reference warnings are retained without claiming clean resource
release. Sampled process-owned TCP LISTENING endpoints belong to baseline debugpy on loopback ports
3000 / 51730; ESTABLISHED HTTPS/telemetry and loopback connections are separate observations.
No UDP endpoints were sampled. A transient telemetry child remained at immediate main exit; a later
creation-time/identity-checked observation found no remaining process among 34 observed owned identities.
No forced termination, unrelated process cleanup, or XR/world-command listener inference occurred.

Genuine XR packages now exist; their actual paths/manifest SHA-256s/dependencies are recorded.
Strict QA stopped at required desktop Tier 2 failure. XR startup, genuine five-enabled/base reuse,
actual disabled profiles/current-profile/XR-inactive state, native XR shutdown, foundation Tier 3,
repeat/desktop-after Tier 4 checks are `NOT_EXECUTED`. Missing XR dependencies no longer describe this
cycle's failure. No profile/session/hardware, participant/scientific trial/recording, frontend/gaze/
remote Task 2, source USD save or package installation was attempted by QA.
Controlled QA preferences/guards do not validate normal saved-user defaults. Full StudyService trial
or physics/hardware acceptance is not claimed. Candidate source, protected domains, external app and
approved anchor remain unchanged; earlier cycle 0 and implementation evidence is preserved.

Evidence: `docs/qa/evidence/TASK-0025/environment_resumption/qa_cycle_1/` with `qa_verdict.json`,
`qa_report.md`, `offline_summary.json`, `shutdown_failure_proof.json`, `minimum_failure_excerpt.log`,
`actual_installed_xr_packages.json`, exact wrapper delta, source fingerprints and real-run full logs.
Minimum external action: resolve both installed vendor shutdown incompatibilities through an
official compatible fixes for both vendor packages, or a separately researcher-approved baseline
change, then a new frozen gate and independent QA.
No safe configuration-only remedy is established by QA. Do not ignore errors, remove full shutdown,
silently drop baseline dependencies, or patch vendor code within this QA cycle. Orchestrator owns routing.

### Owner-exception resumption: independent QA cycle 2 - 2026-10-02

**Overall verdict: FAIL. Recommendation: TEST_ERROR.** Fresh anchored readiness,
application/project/USD checks, 17 foundation tests, all 347 unit tests, build,
dry runs and 12 exact-exception evaluator self-tests PASS. Desktop-before run
`20261002T202259831Z-31cc35ec9b6640aa86d016131acf97ef` passed every original required
functional check, but the new evidence-only GC registration observer assumed
every `type.__module__` was a string. `getset_descriptor.startswith` raised
AttributeError at observer line 108, after reset and again during cleanup.
The accepted probe finalized FAIL; Kit and wrapper exited 1 naturally.
Stage closed and lifecycle observers released 2->0, but timeline cleanup
finalization failed. All source/runtime fingerprints are unchanged and delayed
identity matching found zero remaining owned processes.

Raw strict wrapper FAIL retains five errors: the QA PROBE_FAILURE and exact
vendor exception/propagation pairs. Both vendor blocks match, but the task-local
evaluator correctly FAILs because of the functional/nonzero-exit/new-error
conditions. No suppression or exception expansion occurred. No XR launch,
later tier or automatic retry occurred. These remain NOT_EXECUTED.

Read `docs/qa/evidence/TASK-0025/environment_resumption/qa_cycle_2/qa_report.md`
and `qa_verdict.json` for exact gates, actual checks, logs and fingerprints.
`proposed_qa_only_descriptor_guard.diff` contains the minimal **unapplied**
string-type guard in the evidence-local observer. Production/vendor sources
and original QA tools remain untouched. Orchestrator owns circuit-breaker
routing; runtime is stopped pending its decision. This is no Task 1 acceptance,
release approval or Task 2 authorization.


### Explicit resumption: independent QA cycle 3 - 2026-10-02

**Overall verdict: FAIL. Primary recommendation: ENVIRONMENT_ERROR.**
Independent anchored readiness, fresh application/project/USD checks, 17foundation
tests, all347 tests, build/dry runs and 12exact-exception self-tests PASS.
The supplied cycle3 observer is independently verified as only the authorized
string-type guard; historical cycle2 artifacts remain unchanged.

Desktop-before `20261002T203354697Z-bcfebd80cad84ae0bf906b050adca38f` qualified PASS
under the exact owner exception, with functional/observer PASS, 3stable frames,
natural exit0, unchanged fingerprints and zero owned processes. Raw strict FAIL
with the exact vendor4lines remains separately preserved.

Genuine XR-first `20261002T203433775Z-9622e8a59ee04a48aaac1695ed45c004` enabled the
repository XR/base/source extension and all5real vendors plus OpenXR/SimulatedXR
at recorded versions. Actual ar/tabletar/vr profiles stayed disabled, current
profile empty and XR/display/viewport inactive through stage-open/reset. All
original functional checks passed before protected-setting comparison failed
(font token versus resolved path, environment name, enabled-lock list, approved
title). Those semantics require diagnosis; no silent equivalence was assumed.
One each of4vendor Python extension owners, core components4, stage tools6/GUI3
were observed, but complete stable snapshots/repeat are unexecuted.

Full XR shutdown exposed a new unapproved real vendor AttributeError:
`ObserverGuard` has no `unsubscribe`, in `omni.kit.scene_view.xr_utils-1.0.2+698af100`
`sceneview_manager.py:114` / `extension.py:29`. Natural exit1; seven raw errors;
exception evaluator FAIL. This independently blocks acceptance. Stage closed,
QA observers2->0, zero owned processes, all source/runtime fingerprints unchanged.
Repeat/re-enable, desktop-after confidence and later tiers remain NOT_EXECUTED.
No further fix, install/update or runtime was attempted.

Details/actual graphs/settings, exact error stack, full logs and manual profile-off
guard commands: `docs/qa/evidence/TASK-0025/environment_resumption/qa_cycle_3/qa_report.md`,
`qa_verdict.json`, `new_vendor_shutdown_failure.json`, `manual_profile_off_launch.md`.
Orchestrator owns automatic routing under the separate resumed allowance.
This FAIL grants no acceptance, merge, hardware capability, trial or Task2 claim.


### Owner-approved r2 minimal foundation: independent QA cycle4 - 2026-10-02

**Overall verdict: PASS**, limited to approved minimal profile-off Task1 foundation
under the two exact existing owner vendor exceptions. Independent new-r2 anchor
`eac7b49a814f460f73532f1ae6cd81380d1aafc6e62033e216c89d9eb0da14e5`,
approval tuple and all20 frozen obligations verified; fresh offline17foundation/
347regression, application/project/USD/build/dryruns PASS_CURRENT, evaluator12
positive/negative checks PASS. Old histories/evidence remain authoritative.

Desktop-before `20261002T210429753Z-a1977d053eba4482b31149547f365599`, XR-first
`20261002T210515025Z-aa0350949e7a499d8ef8851236381cdf`, XR-repeat
`20261002T210609119Z-a00018870b7045b5a5d4e2ac1a2cc8af` and desktop-after
`20261002T210713116Z-abe17563e01a41a197226322e3677e89` all task-local PASS. Each raw strict
FAIL retains only the exact approved4lines; functional/observer/stable3frame and
full lifecycle conditions PASS, natural exit0, zero owned processes and unchanged
source/runtime fingerprints. No unapproved xr_utils error occurred.

Actual minimal XR enabled209 selections = all205 unchanged desktop selections
plus XR app/core/OpenXR/CloudXR. All26 current lock IDs/paths preserved. All6
omitted UI/SceneView/SimulatedXR packages disabled. One core owner/components4
observed, profiles disabled/current empty/XRdisplay inactive, OpenXR handles0,
read-only native CloudXR and WebRTC runtime services registered. Resolved font
path/file bytes, exact base environment name, protected settings/ecoMode and
sourceUSD/camera/reset intact. Desktop-after matches before.

App-only separate restart/full-shutdown edge executed; in-process hot re-enable
NOT_EXECUTED. Native callback/handler cardinality unqueried; network observations
bounded; future lock enforcement/loaded font face/saved-user defaults/fullstreaming/
hardware/gaze/participant/remote controls/trials unvalidated. Classification A
optional tooling for this bounded foundation; reference109.0.3 NOT_PERFORMED.
Not a NVIDIA complete five-extension streaming or Task2 acceptance claim.

Full report, all actual facts/log hashes/fingerprints, exact exception audits and
manual profile-off guard commands: `docs/qa/evidence/TASK-0025/dependency_minimization/qa_cycle_4/`
(`qa_report.md`, `qa_verdict.json`, `final_source_runtime_fingerprints.json`,
`manual_profile_off_launch.md`). QA changed only evidence and this section10
append, preserving all previous bytes. Ready for researcher manual foundation
acceptance; manual acceptance PENDING. Root owns status/push/routing. No automatic
merge, validated release or Task2 is approved by this scoped QA PASS.


## 11. Orchestrator routing decision

**Route:** Accept `ENVIRONMENT_ERROR`; commit/push the authorized source foundation for review, with runtime QA incomplete. No release handoff.  
**QA-triggered repair/retry cycles used:** 3 / 3
**Retry circuit breaker:** TRIPPED

Independent cycle 0 passed all offline checks and the genuine desktop minimal
smoke. Required XR packages are absent, so XR smoke and later runtime tiers are
`NOT_EXECUTED`; the overall verdict is FAIL. Do not route automatic installation,
fake-package substitution, or further runtime tiers. The user's explicit Task 1
source/configuration fallback permits the development-branch push while this
environmental gap is disclosed. It does not waive independent QA or scientific
acceptance gates. No QA-triggered rework cycle was dispatched.

The Orchestrator reviewed the final diff, exact observed base normalization,
protected paths and unchanged extension ZIP. See
`docs/qa/evidence/TASK-0025/orchestrator_scope_review.json`. Task-specific runtime
wrapper/probe copies are evidence-only; original QA tools are unchanged. Original
implementation regression failures are retained alongside the separately approved
and independently passed TASK-0026 reference repair. No existing test was weakened.

### Environment resumption routing - 2026-10-02

Researcher authorization now permits genuine dependency setup and Task 1
application acceptance. Missing-package root cause was not established by cycle
0 (resolution was not attempted). Route that investigation to Research, then
approved environment work to Implementation and independent QA after anchored
readiness. This is rework cycle 1; no design/obligation weakening is authorized.
Keep prior QA evidence and source fingerprints. Current source baseline is pushed
commit `f34eecfd766dad50f2775a24645e18f7e5e0e1f0`. Tracked worktree was clean on
entry; 303 prior unrelated untracked files remain preserved.

Cycle 1 desktop-before full-shutdown smoke failed the unchanged unexpected-error
gate despite natural exit 0 and passing source/scene/timeline/lifecycle observations.
Installed vendor debugger 1.0.2 calls `debugpy.log_to` after logging has begun;
dev utilities 0.2.1 also removes a window-visibility callback with an incompatible
argument. Required XR startup was not executed because tier progression stopped.
Route exact vendor source/registry compatibility investigation to Research as
rework cycle 2. Do not suppress errors, switch back to fast shutdown to hide them,
patch vendor files, change baseline locks, or add Task 2 code. A new implementation
attempt requires a supported bounded remedy; otherwise report minimum external action.

### Final environment routing - 2026-10-02

Independent cycle 1 issued FAIL / `ENVIRONMENT_ERROR`. The original missing-XR
package problem is resolved through supported Kit precaching; all five genuine
packages are available. Full-shutdown desktop QA exposed two pre-existing vendor
defects before XR startup. Research verified both installed source/config files
against the exact official archives and inspected currently configured registry
metadata. No local corruption, supported setting-only remedy, or advertised
same-build fixed candidate was found. Kernel, app, core, source USD, tests and
baseline locks remain unchanged; errors are not ignored.

Stop runtime progression and automatic rework. Minimum external action is NVIDIA
compatible fixes for `omni.kit.dev.utilities.bundle` 0.2.1 and
`omni.kit.debug.python` 1.0.2 for Kit 110.2.0 / 698af100, or a separately approved
and validated baseline/package-set change. Neither SDK upgrade nor removing
baseline developer dependencies is authorized as an implicit workaround. Do not
patch vendor files, monkeypatch teardown, or revert full shutdown to obtain PASS.
Preserve all evidence and required XR checks as `NOT_EXECUTED`.

## 12. Researcher handoff

**Ready for researcher:** NO as a QA-approved feature; development source review only, as explicitly requested.

Release-candidate artifact: None.

Source handoff: `xr/task-01-app-foundation`, based on the newly created/pushed
`xr-integration` at accepted Task 0 commit `ed505ed37ea917c95188d1f9576020e803150406`.
Local `main` was fast-forward checked against origin and already current. Both
stable/integration branches remain unchanged; no merge or XR Task 2 is authorized.
Prior unrelated untracked QA evidence remains in place and is excluded from staging.
Git commit/push outcome is reported separately after execution; AC-7 is pending
that verified Git operation rather than an unexecuted claim in this manifest.

Manual review before merging:

1. Review the source diff, exact approved catalog-reference repair, provenance,
   unchanged governance and QA report. This is source review, not research-trial acceptance.
2. From the repository root, run `python tools/validate_applications.py`, the four
   project validation commands, and both documented launcher dry runs. Inspect
   the selected repository app/extension paths.
3. Launch desktop with `python tools/launch_simulator.py --kit-root
   "D:/ov/kit-app-template/_build/windows-x86_64/release" --mode desktop`. Open
   `scenes/highway_v4_physics.usda` manually and verify the saved driver camera.
   Have independent QA complete applicable StudyService trial START/RESET/ABORT,
   deterministic reset, re-enable, shutdown, and non-overwriting logging checks;
   the executed smoke covers timeline/stage operations only.
4. Provision genuine compatible Spatial/CloudXR packages under an appropriately
   approved environment task. Before any XR session, have QA inspect actual
   resolved versions, inherited settings, preferences, profile state, network
   listeners and world-command handlers. Then run the documented `--mode xr`
   command for profile-off startup/base reuse and clean shutdown verification.
   Check desktop usability afterward. Do not infer behavior from declarations.
5. Require independent overall QA PASS and researcher acceptance before treating
   this as an accepted XR capability. Keep headset/stereo/gaze/hand/timing work
   in its own later approved task; Task 1 establishes none of those capabilities.

### Environment acceptance outcome - 2026-10-02

**Ready to merge Task 1:** NO. Dependency resolution passed, but independent
full-shutdown smoke failed; XR application startup, enabled graph/base reuse,
actual profile state and clean XR shutdown are still unexecuted. Offline
application/project/USD validation, 17 foundation tests, all 347 regression tests,
deterministic build and both dry runs pass. Desktop functional smoke passes, but
its overall full-shutdown result is FAIL. No XR session or scientific trial ran.

Read `docs/qa/evidence/TASK-0025/environment_resumption/qa_cycle_1/qa_report.md` and
section 7's source/registry diagnosis for the exact two vendor defects. Resolve
both with official compatible packages or an explicitly approved baseline change;
then rerun frozen readiness and independent offline/desktop/XR startup, package
enablement, inherited-settings, profile-off and clean-shutdown validation before
manual merge review. No browser, headset, gaze, participant or remote-command
functionality is required for this Task 1 foundation gate.

Only architecture documentation, this handoff record and new task evidence changed
in the repository. All app/code/test/catalog/governance/scientific sources remain
unchanged from pushed `f34eecfd766dad50f2775a24645e18f7e5e0e1f0`.
No new commit, push, merge, branch, or Task 2 work is performed in this blocked run.
The external cache retains the 12 legitimately installed packages for subsequent QA.

## 13. Researcher decision


`PENDING`

Do not merge into `xr-integration` automatically; do not start XR Task 2.

## 14. Owner-approved baseline exception and Task 1 QA resumption - 2026-10-02

The researcher accepted independent clean-main comparison at `ed505ed` using Kit
`110.2.0+feature.342835.698af100.gl`, and explicitly approved only the two complete
normalized vendor shutdown signatures. The precise owner approval, all required
conditions, complete stack/propagation signatures, justification, baseline report
and evidence hashes are preserved in
`docs/qa/evidence/TASK-0025/environment_resumption/owner_approved_baseline_exception/owner_approval.json`.
This supersedes the earlier blocking routing only for those exact signatures;
prior FAIL verdicts and all source obligations remain preserved. No general QA
gate, vendor source, baseline lock, governance, simulator or app code may change.

Resume independent Task 1 QA cycle 2 after fresh anchored readiness. Rework cycle
3 is counted at this explicitly researcher-directed dispatch; circuit breaker
remains OPEN until its verdict. If this cycle fails, preserve evidence, set
HUMAN_REVIEW_REQUIRED and stop automatic retries.

Require fresh offline/application/foundation/full regression/build checks, desktop
before, genuine repository XR startup, exact enabled graph and base inheritance,
protected effective settings/profile comparison, source-layer and vendor
listener/handler registration inspection with honest observation limits, stable
profile-off startup, normal full shutdown, repeat/re-enable as applicable and
desktop-after confidence. Only exact baseline errors during shutdown may qualify,
and only after functional PASS, natural exit 0, zero remaining owned processes,
unchanged runtime/source and no additional unapproved error. Retain raw strict
wrapper verdict and separately record the task-local conditional exception
assessment. Any changed trace, new error, non-shutdown occurrence, functional
failure, abnormal exit, leak or unexpected mutation fails normally.

No headset session, CloudXR.js/frontend, browser stereo connection, participant
UI, gaze, remote lifecycle/selection, science change, merge or Task 2 is authorized
or required. Successful QA permits manual Task 1 foundation acceptance only.

### Cycle 2 routing and researcher handoff - 2026-10-02

Independent QA cycle 2 issued **FAIL / TEST_ERROR**. Fresh application/project/USD
validation, all17 foundation tests, all347 regression tests, deterministic build
and anchored Pre-QA passed. Desktop-before reached every original required check
but evidence-only registration inspection called `startswith` on a non-string
GC-tracked type module descriptor. Probe finalization failed and Kit exited
naturally with code1. No source/runtime mutation or remaining owned process was
found. Both vendor traces match, but the owner exception correctly does not
qualify because of the new probe error, failed functional finalization and exit1.

XR startup, dependency activation, runtime base inheritance/settings/profile
comparison, stable XR registrations, XR shutdown, repeat and desktop-after remain
NOT_EXECUTED. Genuine packages remain installed; no new XR runtime defect has
been established. This is a QA instrumentation error, not evidence of a simulator
source defect. Prior cycle1 and baseline comparison remain unchanged.

Rework3/3 ended in QA FAIL. Per DEVELOPMENT_WORKFLOW's retry circuit breaker,
set HUMAN_REVIEW_REQUIRED / TRIPPED and stop automatic specialist dispatches or
runtime retries. The exact unapplied one-line QA-only correction is
`docs/qa/evidence/TASK-0025/environment_resumption/qa_cycle_2/proposed_qa_only_descriptor_guard.diff`.
It adds `isinstance(module, str)` before prefix inspection and changes no
production/vendor code or acceptance gate. Researcher explicit direction is
required to apply that QA-only correction and resume independent Task1 acceptance.

Task1 is not ready for manual acceptance or merge. Do not merge or begin Task2.
No new commit/push was created; only task manifest and task-specific evidence
changed in this run. The pending architecture documentation from the earlier
environment run remains preserved.

## 15. Explicit researcher resumption after HUMAN_REVIEW_REQUIRED - 2026-10-02

Researcher explicitly authorizes Task1 to resume, applying only the identified
one-line QA probe instrumentation correction, then anchored Pre-QA and independent
QA. Ordinary permitted QA failures should route automatically through the
Orchestrator; do not request approval after each ordinary repair. Stop for a
researcher-controlled decision, protected architecture/science/governance change,
unperformable external/manual action, another exhausted retry breaker, or QA PASS
ready for manual acceptance. No Task2 is authorized.

Historical repair/retry record remains **3/3, TRIPPED**, unchanged. Its prior failed
cycles, numbering, reports and raw logs remain authoritative and are not erased
or reinterpreted. This explicit resumed run has a separately recorded automatic
repair/retry allowance of **3** under the existing workflow.
**Resumed repair/retry cycles used:** 2 / 3
**Resumed retry circuit breaker:** OPEN
**Resumed first dispatch:** Apply researcher-approved QA-only correction and run
new independent QA cycle3. This is cumulative specialist rework4, not a renumbering
of the earlier three. Subsequent permitted automatic rework increments only this
resumed counter; three failed resumed cycles trip it again.

Applied the exact one-line type guard in a new evidence-local cycle3 observer;
the cycle2 failing probe remains byte-identical. The reviewed diff, source hashes,
syntax and string/non-string boundary checks are recorded under
`docs/qa/evidence/TASK-0025/environment_resumption/qa_cycle_3/`.
No simulator production, app config, NVIDIA package, XR governance, scientific
behavior or general QA gate change is authorized or made. Existing exact owner
shutdown exception and all frozen source obligations remain unchanged.

### Resumed cycle3 failure routing - 2026-10-02

Independent QA cycle3 passed fresh offline gates and qualified desktop-before
under the exact owner exception, then genuine repository XR startup enabled the
required packages but failed runtime acceptance. New vendor shutdown error:
`omni.kit.scene_view.xr_utils` 1.0.2+698af100 calls `unsubscribe()` on a
`carb.eventdispatcher.ObserverGuard` at sceneview_manager.py114; its propagation
is unapproved and must fail. A separate inheritance-observation assertion also
flagged font token versus resolved path, app environment name and enabled-array
differences. Do not silently normalize away a real graph/config change.

Route bounded read-only Research diagnosis of the new vendor API compatibility
and inherited setting/list/token semantics. This is resumed rework2/3, cumulative
rework5; historical three failed cycles and cycle3 evidence remain unchanged.
No vendor/source patch, package update, new exception, global suppression or
protected behavior change is authorized. Research may determine the minimum
supported external remedy and distinguish a QA observation issue from genuine
base inheritance drift. Orchestrator will route ordinary QA-only repairs if
supported; external/manual or researcher-controlled decisions require a stop.
No repeat, desktop-after, merge or Task2 before this unapproved failure resolves.

### Final resumed routing and handoff - 2026-10-02

Stop for an external/vendor-baseline action, not another ordinary QA-only repair.
Independent cycle3 remains **FAIL / ENVIRONMENT_ERROR**. Research verified the
new xr_utils1.0.2+698af100 source/config against its sole advertised SDK archive:
its post-update observer is an ObserverGuard with reset()/collection semantics,
but shutdown calls legacy unsubscribe at sceneview_manager.py114. The exception
skips clearing that guard and draining deferred deletions. No supported setting
remedy or currently advertised fixed compatible candidate was found.
The minimum external action is an official NVIDIA correction compatible with
SDK698af100, followed by explicit researcher authorization to change the package
baseline and fresh independent QA. Do not patch vendor source, skip full shutdown,
disable the failing dependency or broaden the two-signature baseline exception.

The graph comparison establishes current parity for all205 desktop-enabled
packages and all26 locked selections; XR has217 enabled selections. Missing
curve.core from the settings array is not an actual missing enabled package.
The font token resolves to the same file, but loaded face and consumer timing
remain unverified. Environment/name default is genuine effective-setting drift.
Neither future version-lock enforcement nor complete inheritance/stability PASS
is established. Preserve this separate settings issue for approved resolution
after the vendor blocker; no protected setting or app source was changed.

Task1 is **not ready for manual acceptance or merge**. The genuine XR app reaches
ready and enables all5 packages with profiles disabled, but clean shutdown and
full stability/inheritance acceptance fail. Repeat/re-enable and desktop-after
remain NOT_EXECUTED. Desktop-before qualified PASS under the exact exception;
fresh17/347 tests, project/application/USD validation and deterministic build pass.
No source/runtime mutation or owned process remains. QA-owned object/listener
observations do not establish native callback cardinality, hardware, stereo,
gaze, timing, participant controls, remote commands or research-trial acceptance.

Historical3/3TRIPPED and all prior evidence remain preserved. Resumed2/3 remains
OPEN; external dependency action blocks downstream QA in this rework chain.
No extra cycle was consumed by documentation updates. No new commit/push, merge,
branch or Task2 work. Changed repository scope is only the task manifest,
architecture documentation and task-specific QA/research/exception evidence.

See cycle3 qa_report.md, new_vendor_shutdown_failure.json,
research_cycle_3/source_registry_graph_evidence.json and
cycle3/manual_profile_off_launch.md for exact error, provenance, graph and
guarded manual reproduction steps. Those are reproduction instructions, not
permission to merge or a QA-approved researcher acceptance procedure.

## 16. Owner-directed minimal dependency / compatibility investigation - 2026-10-02

Researcher attachment `43a4b17f-f607-4e21-8aef-a4a6223d674b/Pasted text.txt`
explicitly directs Task1-only investigation: trace the actual resolved dependency
chain to xr_utils; distinguish core/CloudXR requirements from optional profile/
viewport/stage tooling; if NVIDIA metadata and architecture support a safe minimal
server-side set, update project-owned Task1 configuration and its checks and rerun
full validation and independent QA. Do not remove a dependency merely to conceal
a failure. Keep desktop reuse and the intended future streaming path.

If the failing dependency is required, compare the documented NVIDIA reference
baseline (such as KitAppTemplate109.0.3) in an isolated clean environment where
possible, without replacing the project Kit baseline or modifying the simulator.
Classify A optional dependency, B compatibility, C genuine vendor defect, D
project integration, or unresolved only as supported by evidence. No vendor
patch, global suppression or new exception is authorized. All protected
scientific/governance domains and the two exact existing exceptions remain intact.

This continues the already dispatched resumed rework2/3 Research chain under
expanded explicit owner direction; no downstream QA verdict has occurred since
cycle3 and no prior counter, cycle or evidence is erased or renumbered. After
approved design/source changes, freeze a new owner-directed Pre-QA revision and
external anchor/digest; retain xr-task-01-r1 history. Route automatically within
the remaining allowance, stopping only at the owner's stated boundaries or PASS.
No runtime replacement, merge, validated release or Task2 is authorized.

The earlier attachment's shorthand “base reuse checks pass” does not overwrite
cycle3's observed effective environment-name difference, incomplete stability or
future version-lock limitations. Resolve and report these through the current
controlled QA path rather than silently relabeling prior evidence.

### Orchestrator-approved r2 design

Approved Research recommendation A only for bounded profile-off Task1. Exact
direct dependencies are base=0.1.0, XRcore and CloudXR; OpenXR is transitive.
Omit optional profile/viewport/stage UI and their SimulatedXR/scene-view tooling
because Task1 provides none of those interactions. Keep cache and Kit unchanged.
Full NVIDIA five-extension app guidance remains documented: no complete streaming
deployment, supported Task2 client subset or hardware claim is established.
Preserve only top-level base environment metadata against prior default drift;
XR window title remains the intentional difference. No other science, renderer,
profile or core setting override. Validator enforces the exact minimal set and
metadata equality. Keep17 test methods and strengthen negative cases for missing
core/CloudXR, UI reintroduction, optional flags and metadata drift.

Expected source scope: apps/llmpda.sim.xr.kit, tools/validate_applications.py,
tests/test_xr_application_foundation.py, docs/XR_APPLICATION_ARCHITECTURE.md;
manifest and task evidence. Base/provenance/launcher, simulator, science, policy,
general QA and package baseline remain unchanged. QA independently compares
resolved font paths, all26 locks and current desktop package IDs/paths, retaining
raw enabled-array evidence and future-lock limitation. Verify profile-off single
registrations, stability, repeat/re-enable as appropriate, full shutdown and
desktop-before/after. Existing two-signature exception remains exact. No new
errors, full-streaming claim, merge or Task2 are approved.


## 17. Final r2 Task1 acceptance handoff - 2026-10-02

Independent Omniverse QA cycle4 issued **PASS** for the owner-approved minimal,
profile-off Task1 application foundation. Orchestrator transition is
QA_RUNNING -> QA_PASSED -> READY_FOR_USER. Researcher manual acceptance is
**PENDING**. This current outcome supersedes earlier blocking routing only for
the approved r2 scope; all previous FAIL verdicts, cycle numbers, evidence and
the historical3/3 TRIPPED record remain preserved. Resumed use stays2/3, OPEN;
no extra repair or runtime cycle is consumed by this reporting handoff.

Evidence: `docs/qa/evidence/TASK-0025/dependency_minimization/qa_cycle_4/qa_report.md`,
`qa_verdict.json`, `final_source_runtime_fingerprints.json`, and
`manual_profile_off_launch.md`. Fresh independent20-obligation anchored Pre-QA,
application validation17 checks, all17 foundation tests, project/USD validation,
all347 regression tests, deterministic extension build and both production
launcher dry runs passed. Desktop-before, XR first startup, XR fresh-process
repeat and desktop-after all passed the task-local scoped assessment. Each run
exited naturally0 with zero remaining identity-verified owned processes, no
forced termination, no unexpected source/runtime mutation and no new error.

The exact actual former path was
`llmpda.sim.xr -> omni.kit.xr.ui.stage -> omni.kit.scene_view.xr_utils`.
Classification **A: optional dependency problem for bounded Task1**. Required
CloudXR metadata instead resolves `CloudXR -> OpenXR -> XR core`; profile,
viewport and stage UI/SceneView/SimulatedXR tooling is unnecessary for this
profile-off foundation. Only project-owned XR app, exact validator and foundation
tests were changed; cache packages were retained without vendor patches or
force-disable configuration. The base environment name is echoed exactly to
preserve effective metadata; only XR window title differs intentionally.

Runtime remains Kit `110.2.0+feature.342835.698af100.gl`; genuine packages:

- `omni.kit.xr.core-109.0.0+698af100.wx64.r.cp312`;
- `omni.kit.xr.system.openxr-109.0.0+698af100.wx64.r.cp312`;
- `omni.kit.xr.cloudxr-6.0.7+109.0.2.wx64.r.cp312`.

All205 desktop enabled package selections and all26 current locks match actual
XR package IDs/paths; XR209 adds only app/core/OpenXR/CloudXR. Protected effective
settings match; font token/path independently resolves to the same bytes.
Three late stable samples per run retain profiles off and XR inactive. Observed
core ownership/components, runtime-service registrations and sampled network
listeners have no duplication; unqueried native callback cardinalities are not
asserted. Simulator source0.8.0 starts once and tested QA observers release2->0.
Fresh-process restart was tested; in-process hot re-enable was NOT_EXECUTED.

Both exact approved vendor shutdown signatures occur in every run. Raw general
strict-wrapper FAIL remains preserved; task-local PASS requires every original
owner condition and complete normalized-trace identity, all independently
satisfied. No xr_utils error occurred; no new exception, vendor patch, general
QA gate weakening or governance change was made. Existing graphics/resource
warnings remain auditable; no blanket native-resource-cleanup claim is made.

The conditional109.0.3 reference test was NOT_PERFORMED because actual metadata
showed the failing utility is unnecessary in this selected Task1 scope. Full-UI
compatibility B/C remains unresolved. NVIDIA's complete Spatial guide names five
extensions; this bounded foundation does not establish full guide-conformant
streaming deployment, a supported Task2 client subset or hardware capability.
Normal saved-user defaults, future lock enforcement, loaded font-face timing,
full StudyService trial operations, hardware/stereo/streaming/gaze/participant
controls/remote lifecycle and Task2 remain untested/out of scope.

Manual acceptance: use the exact production-launcher-derived guarded argv in
cycle4 `manual_profile_off_launch.md`; keep all XR profiles off, open the saved
highway scene and inspect the driver camera without saving USD or starting a
study, close normally, repeat in a fresh process and verify desktop afterward
with the same guards. Retain full logs and verify exit0/no owned processes.
Only the two exact conditional shutdown signatures may qualify; any new error,
changed trace, nonzero exit, leak or mutation requires FAIL. Review the minimal
source diff, full QA report and preserved earlier history before accepting.

Task1 is ready for **manual foundation acceptance and subsequent owner-directed
merge into xr-integration**. No merge, release/tag or Task2 is performed or
authorized by this outcome. Commit/push remains an Orchestrator Git operation
whose actual hash/result will be verified and reported after execution, rather
than claiming an unexecuted operation here. AC-7's earlier unchecked state is
preserved as historical pre-push evidence; the final response records its result.

Post-QA updates are reporting-only: final task status/handoff, architecture
summary, and removal of trailing whitespace from three historical heading lines.
Prior substantive findings and every failed-cycle verdict remain unchanged.


## 18. Researcher manual acceptance and integration authorization - 2026-10-02

The researcher explicitly stated: "i manually accept this. I want to merge this
task branch to the XR-integration but not to main yet".

Record transition READY_FOR_USER -> USER_ACCEPTED for the cycle4 QA-passed
minimal, profile-off Task1 foundation at source commit
`f8f7eb21dc3bf9909be7f2238d7fac5fc3a1e1c4`, already pushed to
`origin/xr/task-01-app-foundation`. This closes the manual-acceptance requirement
and records the verified prior task-branch commit/push outcome (AC-7).
All prior failed cycles, exact owner shutdown exceptions and limitations remain
unchanged; no hardware, streaming or full XR UI-stack validation is inferred.

Authorize merging the accepted task branch into the existing `xr-integration`
and pushing that integration branch only. Preserve `main` unchanged; no main
merge, tag/release, Task2, branch deletion or new implementation is authorized.
This acceptance record is documentation-only; every QA-recorded implementation,
governance, USD, runtime and extension ZIP fingerprint was checked unchanged
before recording it. The actual merge/push result is verified separately and
reported by the Orchestrator after execution.
