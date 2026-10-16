# TASK-0037 implementation handoff

READY_FOR_PRE_QA: YES. Independent QA has not run; no native app or physical
headset was launched by Implementation. No staging, commit, push or release tag.

## Exact source/document scope

- `clients/xr_participant/app.js`, `media.js`, `index.html`, `copy.js`.
- `tools/xr_demo_launcher.py`, `tools/xr_demo_runtime.py`.
- `clients/xr_participant/tests/app.test.mjs`, `media.test.mjs`,
  `security.test.mjs`, `simulation_only.test.mjs`, new `projection_reliability.test.mjs`.
- New `tests/test_xr_projection_reliability.py`, `tests/test_xr_demo_close_recovery.py`.
- `docs/XR_PARTICIPANT_INTERFACE.md`, `docs/XR_DEMO_EXE.md`.
- Task manifest state and section9; new evidence only under this implementation directory.
- Generated candidate `dist/xr-demo/LLM-PDA-XR-Demo.exe` and `build-receipt.json`.

Initial dirty `.gitignore`, earlier untracked work, all native/scientific source,
vendor pins, protocol/auth, installed EXE, simulator ZIP, Task9 evidence and root
anchor/admission files were not edited. Root owns preservation admission.

## Behavior

XR entry retains a retirement barrier through pending request/compatibility/reference
work and exact session end. Repeated leave shares one retirement promise; stale
delegates/frames/continuations cannot acquire replacement resources. Compatibility
context loss can restore through makeXRCompatible before SDK creation; live context
loss, frame failure, natural end, SDK stop and terminal state observed on a frame
retire the view. No visibility timer or frame-age heuristic was added.

Exact session-end proof is retained separately until retirement. Under root's
WebXR-spec clarification, queued natural end plus InvalidStateError can establish
successful session retirement only with that exact event and clean local cleanup.
Generic session-end errors, local cleanup errors or unresolved promises remain
fail-closed. A later event does not erase real SDK/panel disposal failure.

Exit XR is media-only. Reconnect uses existing authentication; Enter XR is explicit
and still requests immersive entry before its first await. Current-owner nav,
pagehide tokens, BFCache explicit reconnection and stale-finally guards prevent
old work from painting replacements. Active-media control reconnect stays available.
Media loss retains the one control poller and uncertainty; no trial action is sent.

Launcher cleanup records retry eligibility only for the pre-deletion child-timeout/
HTTPS-failure phase. Explicit Stop/X starts one same-controller background retry
after the earlier worker exits. It requires the exact child handle to report exit,
checks original lease/run identity and physical paths under the acquisition mutex,
and leaves live/unknown/foreign/partial-deletion states blocked. No force termination,
adoption, deadline change, native repair, automatic restart or data overwrite.

## Narrow existing-test updates

- Pending cancellation tests now resolve the outstanding API work and await its
  retirement before reentry. All once-only disposal and stale-owner assertions remain.
- Delayed-loss test explicitly rejects overlapping reentry, waits for retirement,
  then verifies old callbacks/frames cannot publish into the replacement. Natural
  end now asserts terminal loss plus cleanup notifications instead of silence.
- End listener accounting verifies one ordinary context listener plus one separate
  exact-end proof remover; after retirement both are absent. End proof must survive
  the pending session.end phase, unlike ordinary rendering listeners.
- SDK badge state matrix uses fresh owners per state; terminal states now assert
  Disconnected plus resource retirement instead of expecting a still-live panel.
  The frame-exception diagnostic case keeps SDK Connected so it reaches the actual
  frame exception instead of the new earlier SDK-terminal branch.
- DOM fixtures include the two authorized controls. Copy remains exact, with only
  Exit XR/Reconnect added. Diagnostic wiring assertion follows the injected Client
  constructor whose production default remains InterfaceClient. No input suite edits.

## Executed checks

All commands ran from repository root. `run_checks.py` uses the established Task8
private TEMP/TMP fixture directory for affected Windows ACL/socket tests. Logs are
first-write records; focused1/2 failures remain preserved rather than overwritten.

| Check | Latest evidence | Result |
|---|---|---|
| New projection and all existing participant JS | focused3-test_xr_projection_reliability.log | 2 Python entries, 11 new +62 existing JS cases pass |
| New exact-controller close recovery | focused1-test_xr_demo_close_recovery.log | 12 pass |
| Unchanged launcher suite | focused1-test_xr_demo_launcher.log | 96 pass |
| Packaging and current rebuilt source receipt | focused2-test_xr_demo_packaging.log | 10 pass |
| Unchanged HTTPS/web-host suite | focused1-test_xr_interface_web_host.log | 11 pass |
| `python tools/validate_project.py` | focused1-validate-project.log | pass |
| `python tools/fetch_xr_participant_dependencies.py --verify` | focused1-dependencies.log | pass |
| `build/xr-demo-build-env/Scripts/python.exe tools/build_xr_demo_exe.py` | build-exe.log | exit0; pinned PyInstaller build |
| `git diff --check` | final command | pass |

Focused1 packaging correctly failed because the retained Task9 candidate receipt
did not match edited launcher sources. Focused2 packaging passed after rebuilding.
Focused2 JS exposed the old combined-listener count; it was changed to assert both
separate owned listeners and their exact removal, then focused3 passed. No assertion
was dropped to conceal a resource leak. Preliminary fixture iterations are not QA cycles.

Unrelated simulator/physics tests, USD validation and extension ZIP build were not
rerun under the explicit task-bound researcher instruction. Prior evidence is preserved,
not claimed freshly executed. No physical Quest, native timeout or native close result
is claimed. Required independent native/browser/EXE QA remains outstanding.

## Candidate

EXE SHA256: `4b37acdc60d3e2a3a294290ca3df86ebc8bd2b6944535f14cf8a7fb8366f485e`.
Build receipt SHA256: `249e54c856c53ce95fae62f066ed52ece720f38a06d92b223ee72769c6cde82d`.
Exact inventory, installed EXE and unchanged simulator ZIP hashes are recorded in
`candidate-artifacts.json`; original build receipt copied to `candidate-build.json`.
Task9 dist backup remains root-owned. No installed EXE replacement.

Blockers/deviations: none. Root's exact-end-event clarification stays within the
approved per-attempt natural-end retirement design. Generic failed retirement is
explicitly retained, not advertised as recoverable. The Orchestrator must run the
unchanged frozen gate against its independently supplied anchor/digest, then delegate QA.
