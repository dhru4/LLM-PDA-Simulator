# Early native TOR/HMI diagnostic — Research r1

Owner additional5, manifest74: diagnostic-only early TOR is expressly authorized. No production change is proposed. Reuse current Task3 native stereo/head/driver-follow/reconnect/12-case/readiness evidence with its exact fingerprints; run only the unmet TOR/HMI path and ordinary cleanup. This fixture establishes native TOR/HMI execution, not protected saved-study TTC eligibility or a new study condition.

## Exact fixture and admission

Deep-copy the immutable raw `scenarios/ego_automation_test.json`. Its SHA256 is `bc06977f2f2dcff1609f5a0fb318484f0161fa0aad4e07b80bce97de404f1af8`. Change only `scenario_name` to `TASK0028_QA_DIAGNOSTIC_EARLY_TOR_3S` and add exactly this `events` array; preserve every other value. Save/hash the complete derived JSON under new QA evidence before launch, never into scenarios/.

```json
[
  {"id":"diagnostic_early_tor","enabled":true,"trigger":{"type":"time","value":3.0},"action":{"type":"tor","release_automation":true}},
  {"id":"diagnostic_end","enabled":true,"trigger":{"type":"after_event","event_id":"diagnostic_early_tor","value":8.0},"action":{"type":"end_trial","stop_timeline":true}}
]
```

The end is 8 simulation seconds after TOR, nominal trial time11s. This is observation margin after the unchanged4s visual warning, not a duration/intensity/threshold modification. Use byte-identical saved Conditions, in one current native desktop Kit110.3 process:

| Condition | SHA256 | Expected requested channels |
| --- | --- | --- |
| fixed_visual_only.json | `6bc38a3f67e337cd6a0f1cf726d154170497a4d1b01e42f969e8227833a7cb94` | visual |
| fixed_audio_only.json | `e4437f83d306eb88d5828070f41462e19e340cd42303caf45ede60717321bce1` | auditory |
| fixed_visual_audio.json | `963a8da7eeca03552bc43e226a00e6a50dec8bc58143f269531266168174c428` | visual + auditory |
| no_warning_control.json | `69077a68268736516ee488bef570c0d6d09c2993aa528c605d33215be1272089` | no presentation; TOR still releases automation |

Reuse the already reviewed exclusive sole-owner public StudyService binder and normal factory/post-factory source baseline. Public sequence per short trial: `prepare_trial(raw_fixture, raw_condition, runtime_mode=PARTICIPANT, warning_execution_mode="PREPARED")` → `prepare_warning(unique_context)` → inspect actual preparation/provenance → two ordinary paused updates after expensive boundary reads → `run(unique_context)`. Reset/finalize through public service methods between trials. No direct TOR/HMI/scheduler call, private manager mutation, parallel owner, forced perception, synthetic dt, keyboard input, logger-root patch or saved-file edit. Unique absent QA experiment session/subtree and trial IDs; never overwrite participant data.

## Source-supported timing and actual assertions

Protected project source, under `extension/llm_pda.simulator/llm_pda_simulator/`: StudyService public compatibility lifecycle `study_service.py:366–398`; normal PlatformRuntime preparation/start `platform_runtime.py:327–355`; supported event validation `scenario_manager.py:333–375`; EventScheduler time/after-event evaluation `event_scheduler.py:17–34` and TOR/end dispatch `:52–104`; native real-dt update `scenario_manager.py:1374–1404`. TOR executes the frozen prepared revision and native HMI once, with authority release in finally (`:1144–1189`); complete clears active outputs and stops normally (`:1234–1248`). Scheduled event time3.0 is not proof of exact wall-clock onset. Retain scheduled time, actual sample/trial time and UTC/monotonic time separately.

Compact ordinary-update observations must establish AUTO before TOR, one actual event/TOR, release to manual and post-TOR state, one frozen-plan execution with unchanged Condition/artifact identity, actual HMI modalities/backend results, and end/reset clearing. A missing early AUTO sample or skipped visual window is an observation gap, never inferred PASS. Retain exact logger execution/event provenance, not only intended plan. Audio backend success establishes native playback invocation, not human-heard sound.

## Supported native UI pixels

`hmi.py:13–51` creates `ui.Window("LLM-PDA Participant Warning")`, sets the exact saved text and shows it for4 simulation seconds. This is native UI, so viewport/HMD LDR scene capture does not prove warning pixels. `hmi.py:196–290` records actual execution/backend status; `message_text_rendered` is the backend result, not independent screenshot proof.

Installed public package root: `D:/ov/kit-app-template-llmpda-1103/_build/windows-x86_64/release/extscache/`. `omni.kit.renderer.capture-2.0.1+00c488ae.wx64.r.cp312` is already acquired/pinned in PhaseA3 receipt. Require its actual enabled identity before use; do not install, enable an unknown version, or call its internal startup/shutdown. Its public `omni/kit/renderer_capture/_renderer_capture.pyi:80–91` declares `capture_next_frame_swapchain(filepath: str, app_window: IAppWindow=None, metadata=None) -> None`; `:225–233` declares `wait_async_capture(app_window=None) -> None`. Acquire through the exported `omni.kit.renderer.capture.acquire_renderer_capture_interface()`; export is in `omni/kit/renderer/capture/__init__.py:4–9`. The vendor test `omni/kit/renderer/capture/tests/test_renderer_capture.py:114–134` requests a PNG, awaits ordinary `next_update_async`, then waits for asynchronous completion. No private buffer/capsule access is needed.

Use public `omni.appwindow.get_default_app_window()` (installed `omni.appwindow-1.2.2+00c488ae.wx64.r.cp312/omni/appwindow/_appwindow.pyi:503`) for the existing main application, never create/attach a new window. Supplement pixels by read-only `ui.Workspace.get_window("LLM-PDA Participant Warning")` and its `visible`/`title` properties (`omni.ui-3.3.1+00c488ae.wx64.r.cp312/omni/ui/_ui.pyi:12262`, `:12129–12141`). [Official Workspace documentation](https://docs.omniverse.nvidia.com/kit/docs/omni.ui/latest/omni.ui/omni.ui.Workspace.html) confirms this public window lookup. No show/dock/visibility/text setter or private HMI/backend object inspection.

Request unique BEFORE PNG while prepared/hidden, DURING PNG immediately after actual visual backend success and actual visible window, and AFTER PNG once naturally hidden; visual-only and visual+audio trials. Record request sample/visibility/times and first file completion. Advance ordinary updates and poll exact owned output files without heavy per-frame source serialization. The public completion wait has no documented timeout: never use it as an unbounded per-frame wait or before a rendered next update. Prefer finite file-completion polling and the existing external deadline; if completing through the vendor-tested wait, retain its actual time and independent deadline. Review genuine resulting pixels for exact `TAKE OVER NOW` and disappearance. Main swapchain capture is supported, but presence/occlusion of this warning in that actual image is a runtime observation, not guaranteed from API selection. Missing pixels/unsupported capture remains a visibility gap, not backend-success substitution. Do not change the4s warning to make capture easier.

## Bounded QA handoff

Root freezes complete fixture, four Conditions and exact collector/helper hashes. Suggested ceilings: four trials, each nominal11sim seconds, max20sim/120wall seconds per trial and existing overall300wall ceiling, no new scenario controls; ordinary existing cleanup owns its separate bounded30s process deadline. Reuse the unchanged trusted168 gate/current source proofs; only affected fixture/admission/compile/self-check readiness is new. Source disk closure, authored ISO100, camera/ego/source identities and prepared/paused boundaries stay protected, with only previously attributed normal controller/PhysX movement and process-session renderer opinions separately recorded. Independent finally releases service/logger/QA subscriptions, closes stage, preserves owner Meta and old profiles, and verifies natural exit/all launch-owned processes absent. Real failures retain FAIL and stop; QA probe faults retain evidence and may be corrected within this same authorized cycle. No new acceptance, exception, production repair or further cycle is authorized by this research design.
