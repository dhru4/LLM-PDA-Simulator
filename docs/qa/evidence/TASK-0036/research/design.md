# TASK-0036 research design r1

Disposition: **RECOMMEND_DESIGN_REVIEW**. Baseline `cdad92a`, branch
`codex/xr-task-09-simulation-only-xr`. Research edits only this evidence and manifest
section 7. No native launch, production/test edit, private-input access or network
configuration change was performed. Existing unrelated working-tree changes and
Task 8 acceptance/archive work were observed and left alone.

## Established cause and limits

`ParticipantApp.content()` gives `feedback` precedence over host trial state.
Its `client.onStatus` callback and terminal `poll()` failure assign
`COPY.disconnected` and stop polling. That string is “Connection lost. Demo may
still be running.” The mounted XRView obtains the same content as the webpage.
`XRView.frame()` independently sends tracking and renders while its current media
session reports Connected and its stream-start callback has set `streaming`.
Neither PC START nor CloudXR rendering depends on the browser control socket.
Consequently, a genuine WSS loss can produce precisely the reported label over a
still-working streamed simulation. A subsequent status notification does not clear
the latched feedback. `status_cause_probe.mjs/json` reproduces both facts against
unmodified production imports without sockets or runtime mutation.

The exact original network/session-loss trigger is **UNKNOWN**, not established by
the researcher's visual observation. Possible existing paths are socket close/error,
three-second request timeout, failed renewal, host/stage retirement, or the absolute
900-second grant lifetime. The client renews near 240 requests, before the 256-ID
bound; renewal does not extend the grant lifetime. Existing tests already cover
planned renewal without false feedback. Do not misdiagnose normal PC START as a
media/control failure, extend credentials, relax deadlines, or remove server checks.
QA should capture the existing finite control diagnostics and media event records
for any reproduced loss. No historical log identifies this particular incident.

## Smallest design

1. Keep webpage/enrollment/bootstrap/Connect and Enter XR flow, transport, private
   configuration, vendor bytes, EXE lifecycle and server lifecycle unchanged.
   On a newly validated authoritative connected control status, clear feedback
   only when it equals `COPY.disconnected`. Do not clear unknown/audit-failed or
   other unrelated feedback, forge connected status, or restart stopped polling.
2. Add a separate `ParticipantApp.xrContent()` projection containing only the
   approved connection label, empty buttons and empty footer. Wire XRView's content
   callback to it; retain `content()` for the webpage. In XR cancel any old modal or
   armed selection and reject `activate` while `view.session` or `view.starting` is
   present, including confirm and previously queued intents. The normal production
   XR input path must never dispatch selection/PREPARE/START/RESET/ABORT. Existing
   server command capabilities remain unchanged and independently tested.
3. Add an explicit status-only mode to the existing GL Panel. It draws one small
   low-contrast badge at the lower peripheral edge, with no menu background, title
   block, instruction/footer, focus styling or hit targets. Keep existing GL state
   save/restore and two-eye composition. A small area within the existing quad is
   enough; no new scene, engine, renderer, DOM overlay or native profile is needed.
   Retain existing menu rendering helpers for webpage/legacy test compatibility;
   production immersive composition uses only status mode.
4. Derive the status from the current XRView attempt/session and documented public
   SDK state/delegates, not `feedback`, host readiness, trial completion, WSS status,
   or `navigator.onLine`. Require current-generation `onStreamStarted`, active XR
   session, `streaming`, SDK Connected, and no loss/cleanup latch for Connected.
   Consult current SDK state on each presentation frame so a previously true
   stream flag cannot hide Connecting/Disconnected/Error. Never treat SDK's cached
   Connected state without a current start callback as proof of readiness.
5. Preserve the current generation guards for media delegates/frame callbacks;
   guard session-end callbacks too. Loss revokes Connected before invoking optional
   callbacks and existing cleanup. Preserve `leave()` on genuine media/context/frame
   loss, owned cancellation/disposal and explicit browser Enter XR recovery. Do not
   add automatic media/control retry, hidden re-enrollment or trial restart.

The badge describes **the XR media connection**, not overall simulator health or
scientific readiness. WSS diagnostics remain in the existing developer-only channel;
the webpage can retain its exact existing control feedback. This separation is the
fix, not a claim that a broken control socket has recovered. No new logging schema,
gaze provenance, device loss policy or scientific timing threshold is introduced.

## Connection-state table

| Current view/media facts | Control/WSS | XR label |
| --- | --- | --- |
| Owned active XR session, current start callback, streaming true, SDK Connected, no loss | healthy, renewing, lost or expired | Connected |
| Actual owned Enter XR/session setup or SDK Connecting; no terminal loss | any | Reconnecting |
| SDK Connected without current-generation stream-start evidence | any | Disconnected |
| SDK Initialized during the actual owned setup attempt | any | Reconnecting |
| No active session/attempt; SDK Error/Disconnected/Disconnecting/unknown; stop/context/frame loss; cleanup/disposal | any | Disconnected |
| Old attempt's callback/end/frame after replacement | any | No change to current attempt |

Terminal/loss conditions take precedence over setup flags. Reconnecting means an
actual media setup attempt is in progress, including initial entry because the
researcher approved only these three words. WSS renewal alone never changes a live
media badge. A media loss can exit immersive presentation through existing cleanup;
the design does not promise to keep a badge visible after the XR session ends.
No stale-frame/latency claim is made: public Connected plus delegates describes SDK
readiness, not an independently measured optical frame freshness guarantee.

## Exact implementation scope

Expected production edits:

- `clients/xr_participant/app.js`: separate XR projection/composition and active-XR
  input guard; retain pre-XR content, connection/polling and mutation semantics.
- `clients/xr_participant/media.js`: current-attempt connection projection and
  session-end/loss ownership checks as needed; preserve render/tracking/cleanup.
- `clients/xr_participant/panel.js`: small status-only draw and zero hit regions.
- `clients/xr_participant/copy.js`: additive approved `Reconnecting` and
  `Disconnected` labels; reuse existing Connected; leave legacy wording unchanged.

Expected tests/docs:

- `clients/xr_participant/tests/simulation_only.test.mjs` (new focused cases).
- Existing `app.test.mjs`, `media.test.mjs`, `input.test.mjs` only where needed to
  add coverage or replace explicitly superseded immersive-menu expectations;
  preserve their unrelated security, renewal, error and lifecycle assertions.
- `tests/test_xr_simulation_only.py` (new deterministic unittest wrapper).
- `clients/xr_participant/README.md`, `docs/XR_PARTICIPANT_INTERFACE.md`,
  `docs/XR_DEMO_EXE.md`, task manifest and TASK-0036 evidence.

No new module is needed: the HTTPS asset allowlist and build compositions therefore
need no source edits. Rebuild existing extension and demo EXE/package artifacts with
current build tools, record hashes/source receipt, and verify shipped participant
assets match candidate. Do not edit governance, gateway/auth/server, source USD,
physics/scenarios/conditions, StudyService/PlatformRuntime, warning/audio or vendor
dependencies. If another production file becomes necessary, return a scope blocker.

## Named deterministic checks for the freeze

New JS tests in `simulation_only.test.mjs`:

- `xr_content_has_one_approved_label_and_no_menu`: all host states, feedback,
  entries and pending modal produce exactly one approved label, zero buttons/footer.
- `xr_status_control_loss_does_not_hide_live_media`: live SDK/start evidence stays
  Connected through WSS loss, planned renewal, host revision and feedback changes.
- `control_recovery_clears_only_stale_disconnected_feedback`: authoritative recovery
  clears the obsolete connection-loss message; unrelated feedback and uncertainty
  remain latched, and no automatic reconnect/poll restart is introduced.
- `xr_status_requires_current_stream_and_sdk_state`: exhaustive table, including
  cached Connected without start, setup, unknown and terminal states.
- `xr_status_disconnect_reentry_ignores_stale_callbacks`: stop, explicit new entry,
  stale start/stop/end/frame events, and no stale Disconnected after new start.
- `xr_active_input_cannot_mutate_or_confirm`: scenario, prepare, start, reset, exit,
  confirm and queued armed input result in zero transport mutations while entering
  or active; valid pre-XR page/connect behavior retained.
- `xr_entry_does_not_select_prepare_or_start`: production composition with fake
  SDK/session and a recording transport, no trial commands on entry or frame ticks.
- `xr_status_badge_has_no_hit_targets`: actual Panel status draw calls contain one
  label, small background bounds, no menu/footer, no hit targets; stereo draw and
  GL restoration retained.
- `xr_loss_cleanup_and_reentry_are_owned`: media stop, context/frame error,
  pagehide/end, repeated cleanup and reentry release listeners/RAF/panel/media once.

Python class `SimulationOnlyXRTests` should expose discoverable methods
`test_focused_simulation_only_js` (run the new suite) and
`test_existing_participant_js_regressions` (run the four existing suites). Invoke
Node using `subprocess.run` argv with resolved executable, bounded timeout, cwd=root,
captured output and nonzero/error => test failure. Missing Node must fail, not skip.
No shell glob dependency: enumerate exact test paths. This makes Pre-QA's Python
discovery gate execute actual JS assertions rather than rely on source-string checks.
Run the focused wrapper first, gateway/client regressions and the normal four checks.
PC authority needs actual native runtime evidence below; do not fabricate it with a
mock browser assertion. Existing host/protocol tests remain required regression.

## Independent runtime QA strategy

After frozen PRE_QA_READY, follow QA_PROTOCOL tiers and current candidate admission.
Adapt harnesses into TASK-0036 evidence; never modify or blanket-reuse old verdicts.
Relevant prior components are Task 8
`TASK-0035/qa_restart_repair4_20261014/{same_window.py,public_flow.py}` for normal
installed EXE, public HTTPS/enrollment/v4 connection and owned shutdown, and Task 7
`TASK-0032/qa_cycle_17/browser_run/{prepare.py,native_observer.py,observation.py}`
for actual native CloudXR plus trusted browser/IWER observations. Prior native
warning/stereo evidence is usable as harness design reference, not fresh Task 9 PASS.
The Task 8 report explicitly limits its PASS to host/public-route lifecycle and does
not establish headset media; Task 7 unfinished menu/confirmation checks stay historic.

1. Fresh offline checks and built-artifact identity, then minimal native smoke:
   accepted Kit/profile/scene, existing editor service, participant extension,
   media readiness and clean start/stop. Abort QA if a required smoke fails.
2. Normal public flow to browser Enter XR with explicit authenticated IWER only on
   already-authorized development route. Show actual decoded native stream with
   one badge; use screenshots plus current-session SDK callbacks/state and native
   state observations. Verify no menu/text/footer and zero trial mutation on entry.
3. Actual PC/researcher selection, preparation and START while browser is in XR.
   Record authoritative StudyService state and ego motion, live native media and
   badge. Repeat with only the browser WSS/control connection closed by a scoped
   test harness, keeping media alive. PC controls must succeed and XR remain
   Connected. Do not disable START or alter a scientific prerequisite for this test.
4. Planned renewal and explicit control reconnect while streaming; no duplicate
   polling/commands, no badge loss. Then actual media disconnect/loss, existing
   cleanup, explicit Enter XR reentry and fresh stream; include repeated entry/end
   and stale callback tests. No credentials, trust/firewall or network change.
5. Applicable full runtime regression: warning visual/audio path, head/view change,
   reset/abort/completion, deterministic trial behavior and normal owned shutdown.
   Capture authoritative outcomes, not screenshots alone. Reuse existing public
   read-only observation seams; do not patch native production or substitute a
   fabricated world/video for the stream. Assert no source USD or protected changes.

IWER validates synthetic browser input and actual native media composition, not
physical Quest sensing, comfort, acoustic output or latency. Physical Quest final
acceptance remains researcher-owned after QA. Required native/browser checks that
cannot execute remain NOT_EXECUTED and block PASS. Three repair-cycle limit applies.

## Vendor claims verified 2026-10-14

Use the installed pinned CloudXR.js **6.1.0** API, not an upgrade or latest inference:

- [SessionState](https://docs.nvidia.com/cloudxr-sdk/apis/cloudxr-js/6.1.0/api/CloudXR/enumerations/SessionState.html):
  Connected is active/ready for rendering, Connecting is an ongoing attempt, Error
  is terminal; Disconnected permits explicit reconnect.
- [SessionDelegates](https://docs.nvidia.com/cloudxr-sdk/apis/cloudxr-js/6.1.0/api/CloudXR/interfaces/SessionDelegates.html):
  start reports readiness, stop reports normal/error termination; preserve bounded
  diagnostic scalar extraction rather than showing raw vendor errors.
- [Session](https://docs.nvidia.com/cloudxr-sdk/apis/cloudxr-js/6.1.0/api/CloudXR/interfaces/Session.html):
  tracking precedes rendering; both may surface deferred errors; disconnect cleans
  media resources. Keep the existing try/catch loss path and view isolation.

No new NVIDIA/Kit/native API is proposed. Alternatives rejected: combine WSS and
media into one all-or-nothing flag (still misleading); hardcode Connected (hides
real loss); retain hidden active hit targets (trial risk); new retry/auth/lifecycle
system (unnecessary scope); change PC START or simulator behavior (violates request).
No unresolved researcher-controlled decision remains within this design.
