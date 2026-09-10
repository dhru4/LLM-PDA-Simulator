# TASK-0001 - Establish Omniverse runtime QA environment

**Status:** USER_ACCEPTED
**Created:** 2026-09-09
**Owner:** Orchestrator
**Baseline version:** v0.8.0

## 1. Researcher request

Before any simulator design or feature changes, establish and prove the runtime QA environment for the
Omniverse QA Agent on this machine. Identify the exact Kit launcher, verify Codex can launch it, load
`scenes/highway_v4_physics.usda`, enable the simulator extension, operate start/stop/reset, observe
stage/runtime state and logs, and detect Python/Kit errors. Determine any additional permissions or paths.
Do not modify production simulator behavior to make the validation pass. If automation infrastructure is
missing, report the gap and route its design and implementation through the normal workflow. Do not issue
QA PASS unless Omniverse actually launches and all required runtime checks execute.

## 2. Purpose / user value

Prove that independent runtime QA is operational and evidence-producing before simulator changes rely on
that release gate.

## 3. Scope

### In scope

- Discover the exact installed Omniverse/Kit application executable and canonical launch command.
- Discover the extension path/name and the supported scene-load and runtime-control mechanisms.
- Validate Codex process-launch permissions and any required local filesystem paths.
- Independently launch the real local Kit application and load the baseline scene.
- Enable the extension and exercise start, stop, and reset without altering study behavior.
- Read stage/runtime state, collect logs, and demonstrate detection of Python/Kit errors.
- Record reproducible commands, environment details, permissions, and evidence locations.
- Identify missing QA automation infrastructure without implementing unapproved production changes.

### Out of scope

- Simulator feature or behavior changes.
- Scientific, scenario, condition, HMI, traffic, perception, ego, or logging-semantics changes.
- Changes made solely to force a passing result.
- Release-candidate packaging or validated release tagging.

## 4. Protected baseline behavior

- All v0.8.0 simulator behavior and scientific semantics remain unchanged.
- Scenario and Condition schemas and meanings remain unchanged.
- Perception remains read-only; traffic remains deterministic/kinematic; ego remains PhysX.
- Existing stage/USD content and stable prim paths remain unchanged.
- Participant data and existing logs are never overwritten.
- Extension lifecycle, reset behavior, callback ownership, and runtime ownership are not weakened.

## 5. Researcher-controlled decisions

None identified. Any proposed simulator-facing automation hook or architecture change must be returned to
the researcher through the normal design workflow before implementation.

## 6. Acceptance criteria

- [ ] AC-1 The exact executable and complete command used to launch this Kit application are recorded and
      verified on this machine.
- [ ] AC-2 Codex successfully launches the real Omniverse Kit application and records process/application
      identity evidence.
- [ ] AC-3 The QA Agent independently loads `scenes/highway_v4_physics.usda` and verifies the opened stage
      identifier plus required stable prims.
- [ ] AC-4 The QA Agent enables `llm_pda.simulator` and records positive extension-state evidence.
- [ ] AC-5 The QA Agent starts and stops simulation and records objective timeline/runtime-state evidence.
- [ ] AC-6 The QA Agent resets/reloads the baseline scene and records objective post-reset stage/runtime
      state without modifying production behavior.
- [ ] AC-7 The QA Agent can query stage/runtime state and capture simulator/Kit logs.
- [ ] AC-8 The QA Agent demonstrates a non-production error-detection check using existing logs or a safe,
      reversible QA-only mechanism, without injecting changes into production simulator code or data.
- [ ] AC-9 Required permissions, environment variables, executable paths, extension paths, log paths, and
      evidence paths are documented.
- [ ] AC-10 All runtime checks actually execute in Omniverse; any required `NOT_EXECUTED` check forces FAIL.
- [ ] AC-11 Repository production/configuration/test files remain unchanged unless missing automation is
      separately designed, approved, implemented, and sent through a new QA cycle.

## 7. Research / Solution Design

**Research Agent status:** COMPLETE (transcribed by Orchestrator after the agent-side sandbox helper
prevented the agent from writing its assigned section)

### Current implementation relevant to task

- Local application: `llmpda.sim` version `0.1.0` on Kit
  `110.2.0+feature.342835.698af100.gl`.
- Exact normal launcher recorded by Kit itself in
  `C:\Users\Dhru\.nvidia-omniverse\logs\Kit\llmpda.sim\0.1\kit_20260905_200212.log`:
  `"D:\ov\kit-app-template\_build\windows-x86_64\release\kit\kit.exe"
  "D:\ov\kit-app-template\_build\windows-x86_64\release\apps\llmpda.sim.kit"`.
- The executable and `.kit` experience both exist on this machine. The experience config includes local
  `exts` and `extscache` search folders; the build also contains `kit\extsPhysics`.
- Baseline scene exists at
  `D:\ov\LLM-PDA-Simulator\scenes\highway_v4_physics.usda`.
- Source extension ID/path: `llm_pda.simulator` at
  `D:\ov\LLM-PDA-Simulator\extension\llm_pda.simulator`. Kit must receive
  `--ext-folder D:\ov\LLM-PDA-Simulator\extension` to test this repository copy rather than a previously
  imported ZIP under the user Kit data directory.
- Kit logs are written beneath
  `C:\Users\Dhru\.nvidia-omniverse\logs\Kit\llmpda.sim\0.1`.
- Simulator trial data/log output is rooted beneath `C:\Users\Dhru\LLM_PDA_Simulator_Data`.
- No Kit process was running during research discovery.

### Recommended solution

Add a QA-only runtime probe and launcher under `tools/qa/`; do not change files under
`extension/`, `config/`, `scenes/`, or experiment data paths.

1. The launcher creates a unique evidence directory for the run, snapshots the pre-run Kit log set,
   invokes the exact `kit.exe` + `llmpda.sim.kit` pair, adds the repository extension parent with
   `--ext-folder`, and executes the Kit-side probe with `--exec`.
2. The Kit-side probe waits for application readiness, records app/Kit identity, opens the baseline scene
   with `omni.usd.get_context().open_stage_async`, and records the root-layer identifier and required stable
   prim presence.
3. It enables `llm_pda.simulator` through Kit's extension manager, verifies enabled state, and records the
   resolved extension path/version so QA can prove the repository extension was selected.
4. It starts the timeline, waits for updates, records playing state and time advancement, stops it, and
   records stopped state.
5. With the timeline stopped, it reopens/reloads the same stage as the non-invasive scene reset, then
   re-verifies the root-layer identifier, required prims, stopped timeline, and clean stage state.
6. It emits uniquely delimited QA log markers and one explicitly expected QA-only error marker. The outer
   launcher identifies the new Kit log, verifies marker/error observability, scans the run interval for
   unexpected Python tracebacks and Kit `[Error]`/`[Fatal]` entries, and distinguishes the expected marker.
7. The probe writes structured JSON evidence on success or exception and requests a clean Kit shutdown.
   The launcher imposes a timeout and records process exit state without killing unrelated/stale Kit
   processes.
8. Any unavailable API, missing observation, unexpected error, timeout, or unexecuted required check is a
   failed probe. The QA Agent independently reviews raw and structured evidence and issues the verdict.

The QA command is the normal launcher extended only with QA arguments:

```powershell
& 'D:\ov\kit-app-template\_build\windows-x86_64\release\kit\kit.exe' `
  'D:\ov\kit-app-template\_build\windows-x86_64\release\apps\llmpda.sim.kit' `
  --ext-folder 'D:\ov\LLM-PDA-Simulator\extension' `
  --exec 'D:\ov\LLM-PDA-Simulator\tools\qa\kit_runtime_probe.py <evidence-arguments>'
```

### Alternatives considered

- Manual GUI operation: insufficient because it does not reliably produce machine-readable, repeatable
  state/error evidence.
- Modify the simulator extension to expose QA hooks: rejected because the required public Kit APIs already
  exist and production behavior must remain untouched.
- Use a previously imported extension ZIP: rejected because it would not prove the repository copy can be
  enabled and could select a stale version.
- Treat historical logs as runtime QA: rejected; they identify the launcher only and are not evidence that
  this QA cycle executed.

### Affected modules/files

- `tools/qa/kit_runtime_probe.py` (new QA-only Kit-side probe)
- `tools/qa/run_runtime_probe.ps1` (new QA-only launcher/evidence collector)
- `docs/tasks/active/TASK-0001-runtime-qa-environment.md`
- Task-specific generated evidence under `docs/qa/evidence/TASK-0001/` (QA stage)
- No production extension, scene, configuration, or experiment-data file.

### Technical sources / API assumptions

- Machine-local Kit log `kit_20260905_200212.log` lines 17 and 21-23 establish the executable, app
  experience, app version, and Kit version.
- Machine-local path checks confirmed the executable, experience, physics/local/cache extension folders,
  scene, and source extension exist.
- NVIDIA Omniverse Kit, `Scripting`: command-line scripts are supported through `kit.exe --exec`:
  https://docs.omniverse.nvidia.com/kit/docs/kit-manual/latest/guide/python_scripting.html
- NVIDIA Omniverse Kit, `UsdContext`: `open_stage_async`, stage access, frame/update waits, and
  `reopen_stage_async` are public APIs:
  https://docs.omniverse.nvidia.com/kit/docs/omni.usd/latest/omni.usd/omni.usd.UsdContext.html
- NVIDIA Omniverse Kit, `ExtensionManager`: Kit exposes extension discovery and enable/disable management:
  https://docs.omniverse.nvidia.com/kit/docs/kit-manual/latest/omni.ext/omni.ext.ExtensionManager.html
- NVIDIA Omniverse Kit, `Configuration`: the `.kit` experience argument and `--/` settings syntax are
  supported command-line configuration mechanisms:
  https://docs.omniverse.nvidia.com/kit/docs/kit-manual/latest/guide/configuring.html

### Risks and assumptions

- The Research Agent initially returned `BLOCKED_TECHNICAL_UNCERTAINTY` because its sandbox helper prevented
  completion of launcher discovery and manifest writing. The Orchestrator resolved the launcher uncertainty
  using Kit's own log and read-only path checks; the original agent failure remains recorded here.
- Sandboxed shell creation currently fails with `helper_unknown_error`; elevated process execution is
  therefore expected to be required for the actual Kit launch, but QA must request it only when needed.
- `--exec` timing and the exact installed signatures of timeline/extension APIs must be handled defensively;
  unsupported behavior is a probe failure, not grounds to change production code.
- GUI/RTX initialization can be slow. The launcher needs a bounded but realistic timeout and ongoing log
  evidence rather than an arbitrary short delay.
- Existing Kit logs contain historical warnings/errors; the launcher must scope analysis to the uniquely
  identified new log/run markers.
- A stale imported `llm_pda.simulator` can shadow the repository copy unless path/version evidence is
  checked.
- The scene may have external asset or renderer warnings that require QA classification rather than silent
  filtering.

### Required automated tests

- Syntax/static validation for the new QA-only scripts without importing Omniverse in system Python.
- Unit-test any outer-launcher evidence parsing that can be tested without Kit, if logic is non-trivial.
- Verify production extension/config/scene files are unchanged.
- Implementation Agent runs the four repository release-blocking offline commands before QA handoff.

### Required Omniverse/runtime tests

- Launch the real `llmpda.sim` Kit application from Codex with a newly created process.
- Verify application and Kit build identity from current-run evidence.
- Load the exact baseline scene and verify its root identifier and required prims.
- Enable and verify the repository copy of `llm_pda.simulator`.
- Play and stop the timeline with objective state/time observations.
- Reload/reset the scene and re-verify stage and timeline state.
- Capture the newly created Kit log and structured probe evidence.
- Detect the expected QA-only error marker and fail on unexpected Python/Kit errors.
- Shut down cleanly and verify no launched process remains.

### Edge cases

- Paths containing spaces and Windows quoting.
- Stale Kit processes or prior user sessions.
- Extension not auto-enabled or not discoverable.
- Scene load failure, missing asset references, or delayed asynchronous loading.
- Log errors that predate this QA run versus errors caused during this run.
- Imported extension shadowing the repository extension.
- Probe exception before the structured result is complete.
- Kit hang/timeout and clean containment of only the process launched by the probe.
- Clean shutdown after success or failure.

### Research handoff

`RECOMMEND_DESIGN_REVIEW` (launcher uncertainty resolved by Orchestrator with machine-local evidence)

## 8. Orchestrator design decision

**Decision:** APPROVED
**Approved design revision:** 1
**Acceptance criteria frozen:** YES

Notes:

The design satisfies the request without changing simulator behavior. Implementation authority is limited
to the QA-only files listed above plus deterministic tests for their non-Kit logic. The Implementation
Agent must return `DESIGN_BLOCKER` rather than modify production extension, app experience, scene, or
scientific configuration files. Independent QA must actually launch Kit and may not use historical logs as
substitute runtime evidence.

## 9. Implementation record

**Implementation Agent status:** COMPLETE

### Files changed

- Added `tools/qa/kit_runtime_probe.py`.
- Added `tools/qa/run_runtime_probe.ps1`.
- Updated this manifest's section 9 only.

### Implementation summary

Implemented the approved QA-only runtime infrastructure without changing the simulator extension,
application configuration, scene, tests, or participant-data paths. The Kit-side probe records structured
application identity, exact stage/root and stable-prim state, repository extension resolution, timeline
play/time advancement and stop state, stage reopen/reset state, an expected QA-only error marker, and clean
shutdown status. The outer PowerShell runner records the complete launch command and process identity,
creates an isolated evidence directory, snapshots pre-run Kit logs/processes, enforces a bounded timeout,
copies the current-run Kit log, scopes error analysis between matching run markers, verifies every required
check executed and passed, and never terminates an unrelated Kit process.

### Tests added/updated

- No repository test files changed; the new scripts were validated with syntax/static checks that do not
  import Omniverse or launch Kit.

### Commands executed

- Python `ast.parse` of `tools/qa/kit_runtime_probe.py`: PASS.
- PowerShell parser validation of `tools/qa/run_runtime_probe.ps1`: PASS.
- Isolated behavior check of the wrapper's native Windows argument quoting for paths with spaces, trailing
  slashes, and embedded quotes: PASS.

### Deviations / blockers

No deviations or design blockers. The four full repository validation commands and all Omniverse/runtime
checks were intentionally not run in this implementation handoff; independent QA must execute them and
must launch the real Kit application before issuing any verdict.

Compatibility/migration notes: none. Default executable and experience paths match the approved
machine-local launcher; both can be overridden through wrapper parameters. Repository-relative scene,
extension, probe, and default evidence paths are derived from the wrapper location.

Known limitation: the scripts are not runtime-validated until the QA Agent launches Kit. Process launch
may require narrowly elevated permission because the sandbox helper is broken; the wrapper itself requests
no privilege elevation and writes only to the task evidence directory unless QA supplies another path.

### Implementation handoff

`READY_FOR_QA: YES`

## 21. Orchestrator Implementation Review - Repair Cycle 2

**Decision:** ACCEPTED FOR INDEPENDENT QA

The rework remains confined to approved QA-only tooling, QA-only tests, and this manifest. It preserves
the natural-zero-exit, error-detection, provenance, lifecycle, and wrapper-finalization gates. Offline
regressions cover bounded streaming scans, the size limit, natural and forced terminal construction, and
a real prelaunch-exception finalization path. No production or prior-evidence file changed. QA cycle 3
must begin at tier 1; whether Kit now exits naturally and without renderer/handle errors remains a runtime
question and is not pre-approved.

## 22. QA Cycle 3 - Repair Cycle 2

**QA Agent status:** COMPLETE
**Overall verdict:** FAIL
**First failing tier:** Tier 2 - Minimal Omniverse smoke

### Tier results

- Tier 1 PASS: both validators, 21 unit tests, extension build, Python AST, PowerShell parser, and wrapper
  self-test 11/11 all exited successfully.
- Tier 2 launched the real Kit application as PID 21856 for run
  `20260910T014427630Z-b72bbfa6344943efa15e09eb18d22ab4`. The Kit-side probe and lifecycle evidence
  passed, Kit exited naturally with code 0, no forced termination occurred, and no Kit process remained.
- Tier 2 FAIL: bounded log acquisition raised:
  `Exception calling "OpenText" with "1" argument(s): "The process cannot access the file
  'C:\Users\Dhru\.nvidia-omniverse\logs\Kit\llmpda.sim\0.1\kit_20260909_184427.log' because it is
  being used by another process."`
- Final wrapper evidence correctly recorded `status=FAIL`, `finalized=true`,
  `log_scan_completed=false`, `log_scan_line_count=0`, a populated `wrapper_exception`, and the
  `outermost_finalized` checkpoint at `2026-09-10T01:44:42.7115168Z`.
- Tiers 3 and 4 were `NOT_EXECUTED` under the stop-at-first-failing-tier rule.

Evidence directory:
`docs/qa/evidence/TASK-0001/20260910T014427630Z-b72bbfa6344943efa15e09eb18d22ab4/`.
Full raw logs remain on disk and were not included in the handoff. Prior QA evidence remains authoritative
and unchanged.

**Failure classification recommendation:** `IMPLEMENTATION_ERROR`
**Recommended route:** Implementation Agent to make bounded log acquisition compatible with Kit's real
file-sharing lifecycle without weakening size, marker, error-detection, or finalization gates.

## 23. Orchestrator Routing - QA Cycle 3

**Final classification:** `IMPLEMENTATION_ERROR`
**Route:** IMPLEMENTATION AGENT
**Design review repeated:** NO; approved Design Revision 2 remains valid.

Allowed rework is limited to QA-only log acquisition/scanning and its deterministic tests. It must retain
the 128 MiB bound, capped diagnostic samples, complete error count, exact current-run marker selection,
natural-exit requirement, and fail-closed final evidence. It must not change production simulator, app,
scene, configuration, scientific behavior, participant data, or prior QA evidence.

### QA-triggered repair/retry accounting update

- Circuit breaker: `OPEN`, with no automatic cycles remaining after this dispatch.
- Automatic repair/retry cycles dispatched: `3 / 3`.
- Repair cycle 2 downstream result: QA cycle 3 `FAIL` at Tier 2; evidence preserved in section 22.
- Repair cycle 3 begins with this Implementation dispatch for the classified `IMPLEMENTATION_ERROR`.
  Its downstream QA result is pending.
- If repair cycle 3's downstream QA issues FAIL, immediately set `HUMAN_REVIEW_REQUIRED`, mark the
  breaker `TRIPPED`, preserve evidence, and stop all automatic specialist delegations.

## 24. Implementation Repair Cycle 3 - QA Cycle 3 Failure

**Implementation Agent status:** COMPLETE

### Files changed

- Modified `tools/qa/run_runtime_probe.ps1`.
- Updated `tests/test_qa_runtime_probe.py`.
- Appended this section only; all prior QA evidence remains unchanged.

### Implementation summary

- Replaced restrictive `File.OpenText` acquisition with an explicit read-only `FileStream` using
  `FileShare.ReadWrite | FileShare.Delete`, compatible with Kit retaining a writer handle during recent
  log finalization.
- Added a bounded five-second acquisition deadline with 50 ms retries and structured attempt, elapsed,
  deadline, and error evidence. Deadline exhaustion returns a fail-closed scan result so the outermost
  wrapper finalizer still writes terminal evidence.
- Retained the 128 MiB limit before acquisition and while streaming, the 16-candidate bound, exact
  current-run marker selection, capped diagnostic samples, complete unexpected-error count, natural-zero
  exit requirement, and all prior PASS gates.
- Replaced `Copy-Item` for the selected raw log with a byte-for-byte bounded copy using the same shared
  read acquisition, preventing a second restrictive open from reproducing the writer-lock failure.
  Successful copied-log capture is now an explicit PASS gate.

### Deterministic tests and offline validation

- Wrapper `-OfflineSelfTest`: PASS (15 checks), including scan and byte-for-byte copy while a compatible
  writer remains open, exclusive-lock acquisition deadline exhaustion, and finalized terminal FAIL for
  the acquisition-deadline path.
- PowerShell parser validation: PASS.
- `python -m unittest tests.test_qa_runtime_probe -v`: PASS (7 tests).
- `python tools/validate_project.py`: PASS.
- `python tools/validate_usd_paths.py scenes/highway_v4_physics.usda`: PASS.
- `python -m unittest discover -s tests -v`: PASS (21 tests).
- `python tools/build_extension.py`: PASS; produced `dist/llm_pda.simulator-0.8.0.zip`.

### Blockers / deviations

No design blocker or scope deviation. The launch architecture, probe behavior, acceptance gates,
production simulator/app/scene/configuration/data, and prior evidence were not changed. Omniverse was not
launched during implementation.

### Implementation handoff

`READY_FOR_QA: YES`

## 10. QA record

**QA Agent status:** COMPLETE
**QA cycle:** 1
**Overall verdict:** FAIL

### Automated/offline validation

- `python tools/validate_project.py` - PASS (exit 0): `OK: v0.8.0; 16 Python modules compiled; 8 scenarios; 5 conditions.`
- `python tools/validate_usd_paths.py scenes/highway_v4_physics.usda` - PASS (exit 0): USDA text fallback found all required interface declarations.
- `python -m unittest discover -s tests -v` - PASS (exit 0): 14 tests passed.
- `python tools/build_extension.py` - PASS (exit 0): produced `dist/llm_pda.simulator-0.8.0.zip`.

### Omniverse/runtime environment

- application/build: `llmpda.sim` 0.1.0 on Kit `110.2.0+feature.342835.698af100.gl`
- executable: `D:\ov\kit-app-template\_build\windows-x86_64\release\kit\kit.exe`
- experience: `D:\ov\kit-app-template\_build\windows-x86_64\release\apps\llmpda.sim.kit`
- exact current-run command (recorded by Kit):

  ```text
  "D:\ov\kit-app-template\_build\windows-x86_64\release\kit\kit.exe" D:\ov\kit-app-template\_build\windows-x86_64\release\apps\llmpda.sim.kit --ext-folder D:\ov\LLM-PDA-Simulator\extension --/llmPdaQa/runId=20260909T201825254Z-36a123c134a94d24baf56c56a266a013 --/llmPdaQa/evidencePath=D:\ov\LLM-PDA-Simulator\docs\qa\evidence\TASK-0001\20260909T201825254Z-36a123c134a94d24baf56c56a266a013\kit_probe_evidence.json --/llmPdaQa/scenePath=D:\ov\LLM-PDA-Simulator\scenes\highway_v4_physics.usda --/llmPdaQa/extensionRoot=D:\ov\LLM-PDA-Simulator\extension\llm_pda.simulator --exec D:\ov\LLM-PDA-Simulator\tools\qa\kit_runtime_probe.py
  ```

- process: Codex launched Kit PID 27740 at 2026-09-09 13:18:25 America/Los_Angeles; PID 27740 is no longer running.
- scene: `D:\ov\LLM-PDA-Simulator\scenes\highway_v4_physics.usda`
- runtime test status: `FAIL`
- current-run Kit evidence:
  - PASS `application_identity`
  - PASS `scene_open`
  - PASS `stage_identifier`; root layer was the requested scene
  - PASS `required_prims`; all nine required stable prims were valid
  - PASS `extension_enabled`; enabled ID was `llm_pda.simulator-0.8.0`
  - FAIL `repository_extension_selected`; expected `D:\ov\LLM-PDA-Simulator\extension\llm_pda.simulator`, observed `C:\Users\Dhru\AppData\Local\ov\data\Kit\llmpda.sim\0.1\exts\3\llm_pda.simulator-0.8.0`
  - NOT_EXECUTED `simulation_play`
  - NOT_EXECUTED `simulation_stop`
  - NOT_EXECUTED `scene_reopen_reset`
  - NOT_EXECUTED `post_reset_state`
  - NOT_EXECUTED expected QA-only error-marker emission/detection and wrapper unexpected-error scan
- shutdown facts: the probe set `shutdown_requested=true` and emitted `RUN_END ... status=FAIL` at 2026-09-09T20:18:48Z. The Kit log then recorded that shutdown was cancelled while closing the stage. The process is now absent, but clean shutdown and process exit code are not independently established because `wrapper_evidence.json` was not produced.

### Regression tests

- Runtime-environment smoke checks only; no simulator feature was under test. Offline baseline checks passed, but runtime regression is incomplete because play/stop/reset did not execute.

### Feature tests

- Not applicable; this task validates QA infrastructure.

### Edge/adversarial tests

- Stale/imported extension shadowing: FAIL. Kit log lines 111-114 recorded duplicate ID `llm_pda.simulator-0.8.0` and retained the user-data path despite the repository `--ext-folder` argument.
- Early probe failure containment: PARTIAL. Structured FAIL evidence and a run-end marker were written, and PID 27740 later exited; wrapper-level process/timeout/error-scan evidence is absent.

### Evidence/logs

- Run ID/evidence directory: `docs/qa/evidence/TASK-0001/20260909T201825254Z-36a123c134a94d24baf56c56a266a013/`
- Structured Kit probe evidence: `docs/qa/evidence/TASK-0001/20260909T201825254Z-36a123c134a94d24baf56c56a266a013/kit_probe_evidence.json`
- Current-run Kit log: `docs/qa/evidence/TASK-0001/20260909T201825254Z-36a123c134a94d24baf56c56a266a013/kit_run.log`
- Wrapper evidence: NOT PRODUCED; `wrapper_evidence.json` is absent.
- Relevant current-run timestamps: app ready `2026-09-09T20:18:47Z`; probe start `2026-09-09T20:18:47Z`; extension-source failure and run end `2026-09-09T20:18:48Z`.

### Failure details

- Test/scenario: repository extension selection during the TASK-0001 runtime probe.
- Expected: enabling `llm_pda.simulator` after adding `D:\ov\LLM-PDA-Simulator\extension` selects the repository extension root.
- Observed: Kit enabled the duplicate `llm_pda.simulator-0.8.0` from the per-user Kit data directory. The structured probe raised `ProbeFailure` at `repository_extension_selected` and stopped before simulation play, stop, reset, and error-marker checks.
- Reproduction: run the exact command above on the recorded machine state with the stale per-user extension copy present.
- Blocking effect: blocks the repository-extension acceptance requirement and all later required runtime checks. Required `NOT_EXECUTED` checks prohibit PASS.
- Suspected component: approved QA launcher/design assumption that `--ext-folder` alone gives the repository copy precedence over an already registered duplicate extension ID.

### Failure classification recommendation

`DESIGN_ERROR` - current evidence disproves the approved assumption that `--ext-folder` alone selects the repository copy when a duplicate user-data extension ID exists. The Orchestrator owns final classification and routing.

## 11. Orchestrator routing decision

**Route:** RESEARCH / SOLUTION AGENT

Reason/evidence:

- Final classification: `DESIGN_ERROR`.
- Failed assertion: `repository_extension_selected` expected the repository path but Kit resolved the
  duplicate `llm_pda.simulator-0.8.0` from the per-user Kit data directory.
- The Implementation Agent faithfully used the approved `--ext-folder` mechanism; current-run evidence
  disproves the design assumption that this argument alone establishes precedence.
- Research rework may change only the QA launch/isolation design and proposed QA-only harness behavior. It
  must not delete or overwrite the installed user extension, modify production simulator code, change the
  app experience, scene, experimental configuration, or participant data.
- Research must identify a supported, non-destructive way to force or prove selection of the repository
  extension and must also address the observed shutdown cancellation so wrapper evidence can complete.
- Design review must be repeated. Any subsequent harness change returns through Implementation and a wholly
  new QA cycle; cycle 1 evidence and FAIL remain authoritative and preserved.

### QA-triggered repair/retry accounting

- Circuit breaker: `OPEN`.
- Automatic repair/retry cycles dispatched: `1 / 3`.
- Repair cycle 1: initiated by the Orchestrator's post-QA-cycle-1 dispatch to the Research / Solution Agent
  for the classified `DESIGN_ERROR`. This single dispatch starts the Research -> Implementation -> QA
  rework chain; downstream QA result is pending.
- The initial QA cycle 1 FAIL is preserved above and does not count as a repair/retry cycle.

## 12. Researcher handoff

**Ready for researcher:** YES

Release-candidate artifact:

Not applicable; this task validates QA infrastructure.

Manual acceptance steps:

1. Completed: the researcher accepted TASK-0001 after the final independent QA PASS.

## 13. Researcher decision

`USER_ACCEPTED`

Notes:

The researcher accepted the completed runtime-QA environment. No release tag was requested or created.

## 14. Research Rework - Repair Cycle 1 / Design Revision 2

**Research Agent status:** COMPLETE
**Prior QA evidence inspected:** structured cycle-1 evidence only; the full raw Kit log was not read or
transmitted, and QA cycle 1 evidence remains unchanged.

### Recommended solution

1. Replace the broad repository `--ext-folder` argument with a transient, one-element
   `/app/exts/devPaths` command-line setting that points directly to
   `D:\ov\LLM-PDA-Simulator\extension\llm_pda.simulator`, and enable the exact extension ID
   `llm_pda.simulator-0.8.0` on the Kit command line. Remove the probe's bare-name
   `set_extension_enabled_immediate` call. Kit dev paths are prioritized over ordinary extension paths
   and ignore version checks, which addresses the identical name/version duplicate without altering the
   installed copy.
2. Before runtime-control checks, fail closed unless all extension provenance signals canonicalize beneath
   the expected repository extension root: configured `/app/exts/devPaths`, enabled extension ID,
   `ExtensionManager.get_extension_path(enabled_id)`,
   `ExtensionManager.get_extension_path_by_module("llm_pda_simulator")`, and the loaded
   `llm_pda_simulator.__file__`. Persist those observations in structured evidence.
3. Register QA-owned `POST_QUIT` and `PRE_SHUTDOWN` observers before probe work and persist their
   lifecycle observations atomically in a run-specific sidecar. During probe cleanup, stop the timeline,
   await and record `UsdContext.close_stage_async()`, finalize the probe result and `RUN_END`, then call
   `post_uncancellable_quit(exit_code)`. Release observer ownership during pre-shutdown. This is limited
   to the QA-launched process after explicit stage closure.
4. Create `wrapper_evidence.json` before Kit launch with `finalized=false`. Atomically checkpoint the
   launch/PID, wait result, exit observation, log selection/parsing, and wrapper exception. In the
   outermost wrapper `finally`, record `finalized=true`, `HasExited`, `ExitCode`, timeout and
   forced-termination flags, timestamps, lifecycle observations, and any exception. The QA invocation must
   wait for the wrapper process to complete, not infer completion only from Kit PID absence.
5. Wrapper PASS requires probe PASS, repository provenance PASS, successful stage close, observed
   uncancellable `POST_QUIT` and `PRE_SHUTDOWN`, natural Kit exit code 0, no forced termination,
   expected log/error-marker observability, and finalized wrapper evidence. Any missing observation,
   cancellation, kill, timeout, nonfinal wrapper record, or unexpected Python/Kit error is FAIL.

### Rationale

This revision replaces the disproved ordinary search-folder precedence assumption with Kit's documented
development-source override and adds independent source/module provenance. Durable wrapper and lifecycle
checkpoints make both graceful shutdown and interrupted automation objectively distinguishable without
changing simulator runtime behavior.

### Alternatives and fallback

- Ordinary `--ext-path` is narrower than `--ext-folder` but is weaker than the documented dev-path
  priority and is not the primary recommendation.
- If this installed Kit build does not honor `devPaths` as documented, use a run-local
  `--portable-root` beneath the new evidence directory, then repeat dependency/cold-cache and provenance
  validation. Do not alter or remove the installed user extension.
- A detached QA-only watchdog is unnecessary unless evidence must survive termination of the wrapper
  process itself. The approved design instead writes `finalized=false` durably before launch so an
  interrupted wrapper is an objective FAIL.

### Affected files

- `tools/qa/kit_runtime_probe.py`
- `tools/qa/run_runtime_probe.ps1`
- deterministic tests for QA-only parsing/argument/lifecycle logic if practical
- this manifest and new run-specific evidence under `docs/qa/evidence/TASK-0001/`
- no production extension, app experience, scene, experiment configuration, scientific logic, or
  participant-data path

### Technical sources and installed-version checks

- NVIDIA Kit Extensions in-depth, dev paths:
  https://docs.omniverse.nvidia.com/kit/docs/kit-manual/latest/guide/extensions_advanced.html#extensions-source-linking-dev-paths
- NVIDIA Kit Configuration, command-line array settings:
  https://docs.omniverse.nvidia.com/kit/docs/kit-manual/latest/guide/configuring.html#changing-an-array-value-with-command-line
- NVIDIA Kit `ExtensionManager`:
  https://docs.omniverse.nvidia.com/kit/docs/kit-manual/latest/omni.ext/omni.ext.ExtensionManager.html
- NVIDIA `UsdContext.close_stage_async`:
  https://docs.omniverse.nvidia.com/kit/docs/omni.usd/latest/omni.usd/omni.usd.UsdContext.html
- NVIDIA Kit shutdown events and uncancellable quit:
  https://docs.omniverse.nvidia.com/kit/docs/carbonite/latest/docs/Kernel/Events.html
- Orchestrator inspection confirmed the installed Kit 110.2 bindings expose
  `post_uncancellable_quit`, `GLOBAL_EVENT_POST_QUIT`, `GLOBAL_EVENT_PRE_SHUTDOWN`, and
  `get_extension_path_by_module`; the repository extension declares Python module
  `llm_pda_simulator`.

### Risks

- Uncancellable quit bypasses shutdown vetoes; restrict it to the QA-owned process and call it only after
  explicit stage closure and evidence finalization.
- Canonical path checks must account for case, separators, junctions, and symlinks.
- No process-local `finally` can survive OS termination or power loss; the durable nonfinal checkpoint
  makes this observable rather than silently losing evidence.
- Command-line serialization must preserve the one-element `devPaths` array exactly.

### Required tests

- Offline syntax/parser checks and deterministic tests for native argument serialization, path
  canonicalization, initial/final wrapper checkpoints, and evidence parsing.
- Reproduce the installed duplicate and prove all repository path/module provenance signals.
- Exercise both probe PASS and assertion-FAIL cleanup; both must close the stage and finalize wrapper
  evidence.
- Exercise timeout, forced-kill, and wrapper-internal exception paths; all must produce objective FAIL
  evidence without touching unrelated Kit processes.
- Verify lifecycle markers, exit code, and natural-versus-forced termination classification.
- Verify a second run uses a new evidence directory and QA cycle 1 evidence remains unchanged.
- Run all required repository offline checks, then the tiered Omniverse smoke, full applicable runtime
  acceptance, and relevant edge cases.

### Research handoff

`RECOMMEND_DESIGN_REVIEW`

## 15. Orchestrator Design Review - Revision 2

**Decision:** APPROVED
**Approved design revision:** 2
**Acceptance criteria frozen:** YES; unchanged from section 6.

The design is limited to QA automation and evidence behavior, addresses both routed design failures with
documented and installed Kit APIs, preserves the installed extension and all cycle-1 evidence, and does not
change simulator/scientific behavior. Implementation must return `DESIGN_BLOCKER` rather than broaden
scope or use the portable-root fallback without a new Orchestrator routing decision. After implementation,
independent QA must begin at tier 1 and execute a new QA cycle. Repair-cycle accounting remains one cycle
for the complete Research -> Implementation -> QA chain.

## 16. Implementation Rework - Repair Cycle 1 / Design Revision 2

**Implementation Agent status:** COMPLETE

### Files changed

- Modified `tools/qa/kit_runtime_probe.py`.
- Modified `tools/qa/run_runtime_probe.ps1`.
- Added `tests/test_qa_runtime_probe.py` for QA-only offline logic.
- Appended this section to the task manifest; all QA cycle 1 evidence remains unchanged.

### Implementation summary

- Replaced the ordinary `--ext-folder` launch argument with an exact one-element transient
  `/app/exts/devPaths` array and command-line `--enable llm_pda.simulator-0.8.0`.
- Removed probe-side bare-name extension enabling. The probe now fails closed unless the configured dev
  path, exact enabled extension ID, resolved extension path, module-resolved path, and loaded
  `llm_pda_simulator.__file__` all canonicalize to the approved repository extension root or beneath it.
- Added atomic QA lifecycle evidence with `POST_QUIT` and `PRE_SHUTDOWN` observations. Cleanup explicitly
  stops the timeline, awaits `close_stage_async`, finalizes probe evidence and `RUN_END`, and only then
  requests `post_uncancellable_quit` for the QA-owned process. Observer ownership is released during
  pre-shutdown.
- The wrapper now creates `wrapper_evidence.json` with `finalized=false` before process launch, atomically
  checkpoints each major phase, distinguishes natural exit from timeout/forced termination, parses probe,
  lifecycle, and run-scoped log evidence, and sets `finalized=true` in the outermost finalization path.
- Wrapper PASS gates require probe/provenance PASS, successful stage close, both lifecycle events, released
  observer ownership, natural exit code 0, no timeout/forced termination, expected markers, no unexpected
  Python/Kit errors, and finalized wrapper evidence.

### Tests added and commands executed

- Python AST parse of `tools/qa/kit_runtime_probe.py`: PASS.
- PowerShell parser validation of `tools/qa/run_runtime_probe.ps1`: PASS.
- Wrapper `-OfflineSelfTest` for native argument serialization, exact one-element dev-path JSON, atomic
  initial/final checkpoints, probe parsing, and lifecycle parsing: PASS.
- `python -m unittest tests.test_qa_runtime_probe -v`: PASS (5 tests).
- `python tools/validate_project.py`: PASS.
- `python tools/validate_usd_paths.py scenes/highway_v4_physics.usda`: PASS.
- `python -m unittest discover -s tests -v`: PASS (19 tests).
- `python tools/build_extension.py`: PASS; produced `dist/llm_pda.simulator-0.8.0.zip`.

### Deviations / blockers

No deviations or design blockers. The portable-root fallback was not used. Omniverse was not launched;
all runtime and failure-path acceptance remains owned by the independent QA Agent in the next QA cycle.

### Implementation rework handoff

`READY_FOR_QA: YES`

## 17. Orchestrator Implementation Review - Repair Cycle 1

**Decision:** ACCEPTED FOR INDEPENDENT QA

The changed-file scope matches approved Design Revision 2: two QA-only tools, one QA-only offline test,
and this manifest. No production simulator, scene, app-experience, scientific, experiment-configuration,
participant-data, or prior QA-evidence file changed. Required offline validation reported PASS, cycle-1
structured evidence is unchanged, and no design deviation was introduced. TASK-0001 now enters a wholly
new tiered QA cycle; no prior runtime result is inherited as PASS.

## 18. QA Cycle 2 - Repair Cycle 1 / Design Revision 2

**QA Agent status:** COMPLETE
**QA cycle:** 2
**Overall verdict:** FAIL
**First failing tier:** Tier 2 - Minimal Omniverse smoke

### Tier 1 - Offline/static/unit integrity

- `python tools/validate_project.py` - PASS (exit 0):
  `OK: v0.8.0; 16 Python modules compiled; 8 scenarios; 5 conditions.`
- `python tools/validate_usd_paths.py scenes/highway_v4_physics.usda` - PASS (exit 0): required USDA
  interface declarations found.
- `python -m unittest discover -s tests -v` - PASS (exit 0): 19 tests passed.
- `python tools/build_extension.py` - PASS (exit 0): produced
  `dist/llm_pda.simulator-0.8.0.zip`.
- Python AST parse of `tools/qa/kit_runtime_probe.py` - PASS.
- PowerShell parser validation of `tools/qa/run_runtime_probe.ps1` - PASS.
- Wrapper `-OfflineSelfTest` - PASS (exit 0): 7/7 argument, dev-path, evidence-parser,
  lifecycle-parser, and atomic-checkpoint checks passed.

### Tier 2 - Minimal real Omniverse smoke

- Run ID: `20260910T010019973Z-5388de86503a4a99b3d2b95a8b03a31a`.
- Application/build: `llmpda.sim` 0.1.0 on Kit `110.2.0+feature.342835.698af100.gl`.
- Executable: `D:\ov\kit-app-template\_build\windows-x86_64\release\kit\kit.exe`.
- Experience: `D:\ov\kit-app-template\_build\windows-x86_64\release\apps\llmpda.sim.kit`.
- Launched Kit PID 13080; the wrapper recorded no preexisting Kit PID. The complete command and argument
  vector, including the one-element `/app/exts/devPaths` value and exact extension ID, are preserved in
  `wrapper_evidence.json`.
- Kit-side probe PASS: real application launch; exact scene/root; all nine stable prims; exact repository
  extension, resolved-path, module-path, and module-file provenance despite the installed duplicate;
  timeline play advancement from 0.0 to 0.5 seconds; stopped state at 0.0; scene reopen/reset to the same
  root with all prims and a stopped timeline.
- Kit-side cleanup/lifecycle PASS: timeline stop and awaited stage close; `POST_QUIT` and `PRE_SHUTDOWN`;
  observer release; finalized probe; and `RUN_END ... status=PASS` at `2026-09-10T01:00:41Z`.
- Expected QA-only error marker emission: PASS in the current-run Kit log.
- **FAIL natural shutdown:** expected natural exit code 0 with no timeout/forced termination. Kit did not
  exit after lifecycle events. At the 300-second bound the wrapper recorded `timed_out=true`,
  `forced_termination=true`, termination `FORCED`, and exit code `-1` at `2026-09-10T01:05:20Z`.
- **FAIL finalized wrapper evidence:** expected terminal evidence on every path. Observed
  `status=RUNNING`, `finalized=false`, `finished_utc=null`, and `pass_gates=null`. After Kit containment,
  wrapper post-exit processing remained active with sustained CPU and about 7.8 GB private memory rather
  than reaching its outermost finalizer. QA interrupted only that QA-owned wrapper at approximately
  `2026-09-10T01:13:36Z`; PIDs 13080 and 16508 were then both absent.
- **FAIL unexpected-error cleanliness:** immediately after lifecycle markers, the current-run log recorded
  a `HandleDatabase::release` precondition assertion and renderer/shader errors including
  `INVALIDHANDLE_ERROR(3)`, `shaderdb: failed to process UJITSO bytecode request`, and
  `loadShaderFromUjitsoRequest() failed, result: 3` at `2026-09-10T01:00:42Z`.

The structured Kit PASS does not override failed wrapper shutdown, finalization, and error-scan gates.
The smoke fails. Per the strict-tier protocol, Tier 3 full runtime acceptance and Tier 4 edge/adversarial
testing were **NOT_EXECUTED**.

### Evidence

- Directory: `docs/qa/evidence/TASK-0001/20260910T010019973Z-5388de86503a4a99b3d2b95a8b03a31a/`.
- Structured probe: `kit_probe_evidence.json`.
- Lifecycle sidecar: `kit_lifecycle_evidence.json`.
- Nonfinal wrapper checkpoint: `wrapper_evidence.json`.
- Full current-run raw log: `kit_run.log` (preserved on disk; not pasted into the handoff).
- QA cycle 1 evidence remains unchanged. QA cycle 2 changed no production extension, scene, experience,
  experiment configuration, scientific behavior, or participant-data file.

### Failure classification recommendation

`IMPLEMENTATION_ERROR` - the approved design requires the wrapper to finalize objective FAIL evidence on
timeout/forced termination. The post-exit path instead failed to reach the outermost finalizer and showed
unbounded resource use after containing its Kit PID. The Kit natural-exit/renderer failure also remains
unresolved, but the demonstrated wrapper-finalization defect is the primary actionable failure.

### Recommended route

Route to the Implementation Agent to correct the approved wrapper finalization/error-scan behavior without
changing production simulator behavior or prior evidence, then begin a wholly new QA cycle at Tier 1. If
natural Kit exit and renderer errors persist once the wrapper finishes reliably, classify and route that
independent failure from the new structured evidence.

## 19. Orchestrator Routing - QA Cycle 2

**Final classification:** `IMPLEMENTATION_ERROR`
**Route:** IMPLEMENTATION AGENT
**Design review repeated:** NO; approved Design Revision 2 remains valid.

Minimum routing evidence:

- Failing tier/scenario: Tier 2 minimal Omniverse smoke, run
  `20260910T010019973Z-5388de86503a4a99b3d2b95a8b03a31a`.
- Exact wrapper failure: after `process_wait_complete`, Kit PID 13080 had timed out and been contained,
  but post-exit log processing never reached `kit_log_parsed` or the outermost finalizer. The last
  durable fields were `status=RUNNING`, `finalized=false`, `finished_utc=null`,
  `termination_kind=FORCED`, `process_exit_code=-1`, and `pass_gates=null`. QA observed sustained
  wrapper CPU and 7,808,466,944 bytes private memory before interrupting only QA-owned wrapper PID 16508.
- Shutdown evidence: probe, stage close, `POST_QUIT`, and `PRE_SHUTDOWN` all passed, but Kit did not
  exit naturally within 300 seconds.
- Relevant current-run error snippet: after `carb.ujitsodefault.plugin` shutdown, Kit reported
  `HandleDatabase::release: Precondition failure: mapped is already destroyed`, followed by
  `INVALIDHANDLE_ERROR(3)`, `shaderdb: failed to process UJITSO bytecode request`, and
  `loadShaderFromUjitsoRequest() failed, result: 3`.
- Tiers 3 and 4 were not executed. Full raw logs remain only in the cycle-2 evidence directory.

Allowed rework is limited to the approved QA-only probe/wrapper and deterministic QA-only tests. First
make wrapper scanning/finalization bounded on all exit paths and review QA observer cleanup for an
implementation-level shutdown defect. Do not change production simulator/app/scene/configuration/data or
weaken the natural-exit, error-detection, or evidence gates. If natural exit requires a new launch
architecture or an undocumented Kit assumption, return `DESIGN_BLOCKER`.

### QA-triggered repair/retry accounting update

- Circuit breaker: `OPEN`.
- Automatic repair/retry cycles dispatched: `2 / 3`.
- Repair cycle 1 downstream result: QA cycle 2 `FAIL` at Tier 2; evidence preserved in section 18.
- Repair cycle 2 begins with this Implementation dispatch for the classified `IMPLEMENTATION_ERROR`.
  Its downstream QA result is pending.

## 20. Implementation Repair Cycle 2 - QA Cycle 2 Failure

**Implementation Agent status:** COMPLETE

### Files changed

- Modified `tools/qa/run_runtime_probe.ps1`.
- Modified `tools/qa/kit_runtime_probe.py`.
- Updated `tests/test_qa_runtime_probe.py`.
- Appended this section only; QA cycles 1 and 2 evidence remain unchanged.

### Implementation summary

- Replaced whole-file `Get-Content` arrays, regex pipelines, and range-array copies with a line-by-line
  `.NET StreamReader` scanner. Scanning retains at most 100 bounded error samples, fails closed above a
  128 MiB candidate-log limit or 16 candidate logs, and records scanned bytes/lines plus the complete
  unexpected-error count.
- Added a 30-second bound to the post-kill wait. A failed forced containment now records
  `FORCE_FAILED` and continues to outermost evidence finalization rather than waiting indefinitely.
- Centralized terminal PASS/FAIL construction in `Set-WrapperTerminalState`; both natural and forced paths
  set `finished_utc`, `finalized=true`, all unchanged evidence gates, and terminal status before the final
  atomic write. Bounded-scan completion is an additional fail-closed gate; natural-zero-exit and
  unexpected-error gates were not weakened.
- Corrected lifecycle observer accounting: PRE_SHUTDOWN now clears the two QA-owned observer handles
  before recording release and persists before/after handle counts. Wrapper lifecycle PASS requires the
  measured post-release count to be zero.

### Failure reproduction and deterministic tests

- The preserved cycle-2 log is 915,579 bytes and 6,090 lines. The old scanner completed against that
  snapshot in 150 ms with approximately 29 MiB private-memory growth, so the reported 7.8 GiB sustained
  wrapper growth was not reproducible from the preserved file size/content alone.
- Expanded wrapper `-OfflineSelfTest`: PASS (11 checks), including a 25,006-line streaming fixture,
  fail-closed size-limit behavior, and natural/forced terminal-finalization fixtures.
- `python -m unittest tests.test_qa_runtime_probe -v`: PASS (7 tests), including an end-to-end
  prelaunch-exception path that produced finalized atomic FAIL evidence without launching Kit.
- Python AST parse and PowerShell parser validation: PASS.
- `python tools/validate_project.py`: PASS.
- `python tools/validate_usd_paths.py scenes/highway_v4_physics.usda`: PASS.
- `python -m unittest discover -s tests -v`: PASS (21 tests).
- `python tools/build_extension.py`: PASS; produced `dist/llm_pda.simulator-0.8.0.zip`.

### Blockers / deviations

No design blocker or scope deviation was found for the routed wrapper defect. The structured lifecycle
evidence showed both observers fired and the prior code intended to release them, but it recorded release
before clearing the handle list; this ordering is corrected and independently evidenced. Natural Kit exit
and the renderer errors cannot be validated offline and remain strict QA gates. No launch architecture or
Kit API was changed, the portable-root fallback was not used, and Omniverse was not launched.

### Implementation handoff

`READY_FOR_QA: YES`

## 25. Orchestrator Implementation Review - Repair Cycle 3

**Decision:** ACCEPTED FOR BREAKER-DECIDING INDEPENDENT QA

The final automatic repair is confined to QA-only wrapper acquisition/copy logic, QA-only tests, and the
manifest. It adds writer-compatible read sharing, bounded retry/deadline evidence, bounded copying, and
snapshot-stability gates while retaining every existing provenance, lifecycle, natural-exit, marker,
unexpected-error, size, and finalization requirement. Offline validation reports 21 tests and wrapper
self-test 15/15 passing. No production or prior-evidence file changed. QA cycle 4 must start at tier 1.
Because this is repair cycle 3 of 3, any downstream QA FAIL requires the Orchestrator to trip the circuit
breaker immediately and stop automatic specialist work.

## 26. QA Cycle 4 Interruption Checkpoint

**Classification:** `QA_INTERRUPTED`
**Cause:** explicit user interruption during Tier 4; not a QA implementation, design, API, or environment
failure.
**Task status:** remains `QA_RUNNING` while only the unfinished Tier 4 work is resumed.

Persisted evidence confirms:

- Tier 1 PASS: required offline validation completed.
- Tier 2 PASS: real Omniverse smoke run
  `20260910T020716926Z-c8b0c6f8df884c4f96d0e611923cfe21` finalized `PASS` with natural Kit exit 0,
  all ten probe checks, exact repository extension provenance, successful stage close and lifecycle
  release, bounded/stable log scan and copy, expected error-marker detection, and zero unexpected errors.
- Tier 3 PASS: separate real Omniverse runtime-acceptance run
  `20260910T020820205Z-3a2d261043ad4e5b89da18d44212829f` independently finalized `PASS` with the
  same complete runtime gates.
- Tier 4 partial PASS: invalid-path edge run
  `20260910T021030909Z-2e91369b5a6b4268a858de543aff099a` correctly finalized a fail-closed wrapper
  record without launching Kit: `status=FAIL`, `finalized=true`, `termination_kind=NOT_STARTED`, and
  `outermost_finalized` present.
- The two successful runtime runs use distinct evidence directories, both resist the installed duplicate
  extension through verified repository provenance, and record no preexisting Kit PID.
- No Kit process remains. All earlier QA evidence remains unchanged and authoritative.

### Continuation and circuit-breaker accounting

- Reuse completed Tier 1-3 evidence; no expensive Omniverse tier is repeated because the structured
  evidence is complete, unchanged, and technically sufficient.
- Resume only remaining Tier 4 independent QA checks with a 20-minute total bound and a 3-minute bound per
  individual edge test. A timed-out edge is an objective QA failure and stops the cycle.
- Automatic repair/retry cycles dispatched remain `3 / 3`; this interruption consumes no repair cycle.
- Circuit breaker remains `OPEN` pending the resumed QA cycle 4 verdict. Any genuine QA FAIL trips it
  immediately and sets `HUMAN_REVIEW_REQUIRED`; no automatic repair may follow.
- Another external interruption preserves this checkpoint and stops without changing retry accounting.

## 27. QA Cycle 4 Resumption - Final Record

**QA Agent status:** COMPLETE
**Overall verdict:** PASS

### Tier results

- Tier 1 PASS (reused unchanged evidence): both validators, all 21 unit tests, extension build, Python
  AST, PowerShell parser, and wrapper offline self-test 15/15 completed successfully.
- Tier 2 PASS: fresh real Kit smoke run
  `20260910T020716926Z-c8b0c6f8df884c4f96d0e611923cfe21` finalized PASS with all ten probe and
  wrapper gates, repository provenance, stage close/lifecycle release, bounded stable log capture,
  expected-error detection, zero unexpected errors, and natural exit 0.
- Tier 3 PASS: separate real Kit acceptance/regression run
  `20260910T020820205Z-3a2d261043ad4e5b89da18d44212829f` independently finalized PASS with the
  complete TASK-0001 runtime path and the same strict lifecycle, logging, provenance, and exit gates.
- Tier 4 PASS: both real runs resolved the exact enabled ID, extension path, module path, and module file
  beneath the repository root while the installed duplicate remained present. Their IDs, directories,
  and copied logs are distinct; the first directory predates and was not changed by the second run.
  Invalid-path run `20260910T021030909Z-2e91369b5a6b4268a858de543aff099a` finalized the expected
  fail-closed record without launching Kit: `status=FAIL`, `finalized=true`,
  `termination_kind=NOT_STARTED`, and final checkpoint `outermost_finalized`.
- Unrelated-process safety PASS: deterministic source audit found one termination call, scoped to the
  wrapper-created `System.Diagnostics.Process` object, no `Stop-Process`, `taskkill`, or piped broad-kill
  mechanism, and no active Kit process. Neither real run attempted forced termination.
- Evidence/scope PASS: QA cycles 1-3 directories remain present and their latest file timestamps predate
  cycle 4. Worktree scope contains only the approved QA tools/tests, this manifest, and TASK-0001 evidence;
  no production simulator, scene, configuration, scientific behavior, or participant-data file changed.

AC-1 through AC-11 PASS. Required executable, experience, full launch command, extension path, scene,
log path, and evidence paths are recorded in each finalized wrapper record. The host sandbox helper still
requires narrowly elevated process execution; no additional runtime permission or environment variable
was required.

### Evidence

- Smoke: `docs/qa/evidence/TASK-0001/20260910T020716926Z-c8b0c6f8df884c4f96d0e611923cfe21/`
- Full acceptance/regression: `docs/qa/evidence/TASK-0001/20260910T020820205Z-3a2d261043ad4e5b89da18d44212829f/`
- Invalid-path edge: `docs/qa/evidence/TASK-0001/20260910T021030909Z-2e91369b5a6b4268a858de543aff099a/`

Complete raw Kit logs remain on disk and were not pasted or transmitted. The interruption consumed no
repair cycle; accounting remains `3 / 3`.

## 28. Orchestrator QA Finalization

- **Final task status:** `QA_PASSED`
- **Independent QA verdict:** PASS
- **Repair-cycle accounting:** `3 / 3` dispatched; the user interruption did
  not increment the counter.
- **Circuit breaker:** Not tripped. The resumed downstream QA work passed, so no
  further Research, Implementation, or QA repair cycle was dispatched.
- **Evidence continuity:** All QA cycles 1-4 remain preserved. Tier 1-3 evidence
  was reused without rerunning completed Omniverse tiers; only the unfinished
  Tier 4 edge/adversarial work was resumed.
- **Tier 4 bounds:** Completed within the 20-minute total limit; no individual
  edge test exceeded the 3-minute limit.
- **Runtime proof:** Separate real Omniverse Kit smoke and acceptance runs
  launched successfully, loaded `scenes/highway_v4_physics.usda`, enabled the
  repository extension, exercised start/stop/reset and runtime-state
  observation, captured logs, detected errors, and exited naturally.
- **Production scope:** No production simulator behavior, scenes, scientific
  logic, experiment configuration, or participant-data handling changed.
- **Manual review:** TASK-0001 is ready for researcher review of the persisted
  QA evidence. No validated release tag is implied by this QA-environment task.

## 29. Researcher Acceptance and Completion

- **Researcher decision:** `USER_ACCEPTED`
- **Completion disposition:** `COMPLETE`
- **Acceptance basis:** The researcher explicitly accepted TASK-0001 after the
  independent QA cycle 4 PASS recorded in sections 27-28.
- **Final retry accounting:** `3 / 3` repair cycles dispatched; the circuit
  breaker was not tripped because the final downstream QA cycle passed.
- **Versioned evidence policy:** Concise structured JSON probe, lifecycle, and
  wrapper records are retained in Git. Raw Kit/Omniverse logs remain local and
  ignored by `*.log`.
- **Release action:** No tag or release was requested or created.
