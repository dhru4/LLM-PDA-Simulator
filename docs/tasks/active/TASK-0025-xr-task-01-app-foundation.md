# TASK-0025 - XR workstream Task 1: application foundation

**Status:** QA_FAILED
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

**pre_qa_schema:** `llm_pda_pre_qa_v1`
**pre_qa_obligations_frozen:** YES
**pre_qa_freeze_authority:** Orchestrator
**pre_qa_task_revision:** `xr-task-01-r1`
**pre_qa_source_commit:** `ed505ed37ea917c95188d1f9576020e803150406`
**pre_qa_researcher_approval_reference:** `2026-10-02-researcher-pasted-xr-task-01-request`
**pre_qa_obligation_digest:** `9f085d751327852bbe3a7b6335044f4ab5875c0b10909473cd31b76f95d71e1c`

Approved read-only anchor: `C:/Users/Dhru/.codex/visualizations/2026/10/02/01a0fdd8-fcf1-7f50-a466-f6613c798d40/xr-task-01-preqa-anchor.json`.
Canonical anchor SHA-256 was frozen before implementation and supplied separately
by the Orchestrator: `3e8f502e4fd28e91e1b186a8250d09c8c7a566fb6eee358700f8fd7479ab73da`.
This metadata is an audit reference, never a caller default/trust source.

```json
{"schema":"llm_pda_pre_qa_v1","task_id":"TASK-0025","obligations":[{"requirement_id":"XR1-FILE-1","verification_type":"file_exists","target":"apps/llmpda.sim.kit","required":true},{"requirement_id":"XR1-FILE-2","verification_type":"file_exists","target":"apps/llmpda.sim.xr.kit","required":true},{"requirement_id":"XR1-FILE-3","verification_type":"file_exists","target":"apps/application_provenance.json","required":true},{"requirement_id":"XR1-FILE-4","verification_type":"file_exists","target":"tools/launch_simulator.py","required":true},{"requirement_id":"XR1-FILE-5","verification_type":"file_exists","target":"tools/validate_applications.py","required":true},{"requirement_id":"XR1-FILE-6","verification_type":"file_exists","target":"tests/test_xr_application_foundation.py","required":true},{"requirement_id":"XR1-FILE-7","verification_type":"file_exists","target":"docs/XR_APPLICATION_ARCHITECTURE.md","required":true},{"requirement_id":"XR1-CONFIG-AND-LAUNCH-TESTS","verification_type":"test_passes","target":"discover:tests/test_xr_application_foundation.py","required":true},{"requirement_id":"XR1-PROTECTED-1","verification_type":"path_unchanged","target":"extension","reference":"ed505ed37ea917c95188d1f9576020e803150406","required":true},{"requirement_id":"XR1-PROTECTED-2","verification_type":"path_unchanged","target":"scenes","reference":"ed505ed37ea917c95188d1f9576020e803150406","required":true},{"requirement_id":"XR1-PROTECTED-3","verification_type":"path_unchanged","target":"scenarios","reference":"ed505ed37ea917c95188d1f9576020e803150406","required":true},{"requirement_id":"XR1-PROTECTED-4","verification_type":"path_unchanged","target":"conditions","reference":"ed505ed37ea917c95188d1f9576020e803150406","required":true},{"requirement_id":"XR1-PROTECTED-5","verification_type":"path_unchanged","target":"docs/XR_WEBXR_GOVERNANCE.md","reference":"ed505ed37ea917c95188d1f9576020e803150406","required":true},{"requirement_id":"XR1-PROTECTED-6","verification_type":"path_unchanged","target":"AGENTS.md","reference":"ed505ed37ea917c95188d1f9576020e803150406","required":true},{"requirement_id":"XR1-PROTECTED-7","verification_type":"path_unchanged","target":"tools/qa","reference":"ed505ed37ea917c95188d1f9576020e803150406","required":true}]}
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

## 11. Orchestrator routing decision

**Route:** Accept `ENVIRONMENT_ERROR`; commit/push the authorized source foundation for review, with runtime QA incomplete. No release handoff.  
**QA-triggered repair/retry cycles used:** 0 / 3  
**Retry circuit breaker:** OPEN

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

## 13. Researcher decision

`PENDING`

Do not merge into `xr-integration` automatically; do not start XR Task 2.
