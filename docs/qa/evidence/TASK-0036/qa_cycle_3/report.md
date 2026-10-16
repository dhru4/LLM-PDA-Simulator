# TASK-0036 independent QA cycle 3 / authorized retry 2

**Verdict: FAIL. Classification: TEST_ERROR (root routing).**

The first failed required check was explicit XR reentry after the QA loss stimulus
disabled the native XR profile. The fixture had no restore action, and native
`xr_enabled=false` / `xr_display=false` remained authoritative at reentry.
The browser created a new session but received SDK `sdk_stream_stopped`, code
3237093890, `stream_started=false`; cleanup completed. This does not establish a
frontend defect. Testing stopped at that failure. Retry 2 of 3 is unsuccessful;
only the Orchestrator may route another dispatch.

## Admission and retained checkpoints

- Independent frozen gate: all 29 obligations PRE_QA_READY, using the separately
  supplied anchor digest 89798223fb80845d7fce86ed7eda0afb5b2fea6bf6499c264887a821d3830a89.
- Candidate, built EXE/ZIP and served inputs exactly match cycle2. Protected
  non-document inputs match the authenticated accepted Task8 preservation file.
- Pinned Kit receipt, runtime profile, renderer42-file inventory, participant
  dependencies and websockets provenance revalidated. Prior smoke receipt hashes
  match cycle2 admission. Deterministic empty repair impact permits reuse.
- Cycle2 four normal checks, focused wrappers/gateway checks, exact EXE timer
  lifecycle and native service smoke are **PASS_REUSED**, not newly executed.
  Complete provenance: `reuse-admission.json`; independent gate and identities:
  `pre-qa-independent.json`, `candidate-identity.json`.
- Initial reuse inventory included the authorized `.gitattributes` change and
  rejected it against Task8. This was an audit adapter scope error. Exact approved
  13-line Task9 addition was inspected and preserved in `gitattributes-reviewed.diff`
  and its current digest; original diagnostic retained. No candidate repair.

## Current actual runtime evidence

Run `77ce9f96800983eba2437dc6f0da8fa1`, native Kit PID15056. The approved
source-composed unchanged DemoWindow/DemoController used existing profile and
600-second bound, with only the QA observer injected through the existing Popen
seam. Launcher/controller/bootstrap match accepted bytes. This is distinct from
the reused exact EXE smoke.

Normal human browser enrollment succeeded. A user-reported earlier Permission
denied remains an unknown-cause observation; QA did not read the proof or submit
it. Successful normal navigation, v4 hello and catalog2 establish authentication.
No credential, cookie or profile was imported into the browser.

Chrome tab882454389 on the approved `?dev=iwer` route produced a real native
stereo highway stream, SDK Connected/start callback, and one small Connected
badge in each eye. No immersive menu, buttons or footer appeared. The outer
non-immersive page remains separate and retained its existing controls.
At entry the service stayed EMPTY, event_sequence0, timeline paused, no logger;
the actual XR display was active. No automatic trial selection/prepare/START.

Public PC selection, preparation and START worked while media was active, with
native ego movement and finalized logs. Initial control loss occurred after the
selection transition; a later explicit dispatcher invalidation and a new full
PC select/prepare/START sequence were also exercised. During control loss the
outer page reported connection loss, but the actual immersive stream continued
and its badge remained Connected. Trial3 reached19.662695s and ego Z3025.0984
stage units while XR display=true and control_connected=false.

RESET restored ego [0,60,0], simulation time0 and armed state. ABORT finalized
trials and returned ego to the same initial transform. Explicit normal browser
Connect restored v4 control/catalog while retaining the native stream. Synthetic
head yaw10 visibly changed the streamed view. Pinch start/end counters1/1 with
focusnull produced no participant trial command. These validate synthetic IWER
input, not physical Quest sensing or acoustic perception.

Genuine native profile disable caused stream loss code15868704/reason1 at
16:59:08.384Z, followed by cleanup complete at16:59:08.390Z. Native trial state
and event_sequence9 were unchanged. Explicit reentry after control reconnect
failed at17:00:10.292Z because the deliberately disabled profile had not been
restored. Browser cleanup completed at17:00:10.306Z. No second reentry attempt.

Evidence: `browser-observations.json` (safe exact SDK events and visual observations),
browser screenshots in the QA tool transcript, `feature/action-001-result.json`
through `action-021-result.json`, `feature/samples.jsonl`, full native console/Kit
logs, and archived scientific CSV/events with original hashes. `verdict.json`
summarizes authoritative transitions and motion.

## Unexecuted requirements and cleanup

Successful repeated reentry, planned control renewal, warning visual/audio
execution, natural completion and remaining affected runtime regression are
**NOT_EXECUTED**. The existing m8 TTC warning did not trigger during the bounded
motion trial; that trial was explicitly aborted, so no warning PASS is claimed.
Stale callback coverage remains only the reused deterministic JS tests, not an
additional successful runtime-generation claim. Physical UI Stop remains
NOT_EXECUTED; normal existing programmatic stop was observed.

Normal `operator_stop` completed: native exit0, GUI normal close, exact Kit absent,
owned run and lease absent, all three reserved listeners absent. Six scientific
CSV/event files were archived and original hashes preserved. Candidate hashes
remain exact. No source/config/trust/ACL/scientific changes or arbitrary kill.

## Proposed fixture correction for root review (not executed)

Before any final retry, prepare a finite QA-only public native restore action for
each media loss stimulus. Validate existing profile identity, normal public enable
request and actual media readiness before asserting positive browser reentry;
do not patch native implementation or bypass ownership. Test normal Connect after
control loss, repeated/pending clicks, restored-media Connect + Enter XR, stale
feedback/generations, no duplicate polling/commands and no automatic START.
Root identifies the existing public restore call as
`XRCore.request_enable_profile('vr')`; await actual `core.is_xr_enabled()`, bounded
native update/render/listener readiness and healthy unchanged media owner. A
retained `profile_owned=true` is insufficient evidence of restored media. Perform
this reversible native recovery preflight before the user-timed browser fixture.

Use the already approved immutable early-TOR fixture supplied by root:
`docs/qa/evidence/TASK-0028/owner_override_5_20261004/qa/early_tor_1/early_tor_fixture.json`,
SHA2564995f0847781c07cb4df471c636c973df63aba05ba09ada45dc8aa5ae3fd93a2,
with unchanged fixed_visual_audio condition. Authenticate and preflight its public
service usage before launching; capture actual warning/audio/completion. Plan
renewal timing and separate bounded fixtures before launch, preserving each
600-second GUI and900-second credential bound and fresh normal enrollment.
No further runtime launched after this FAIL.
