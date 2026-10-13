# Task32 owner-authorized environment resume — FAIL

First failing tier: **Tier3**. Classification recommendation: **UNKNOWN**.
This continues cycle2/3; environment setup/waiting did not consume repair3.

The trusted deployment is now operational. After the owner manually enrolled,
host-managed Chrome redirected to `/participant/`. QA opened the authenticated
`/participant/?dev=iwer` route and clicked Connect exactly once. The UI displayed
Connecting, then **Simulator unavailable** despite displaying both actual catalog
labels and enabling Enter XR. A subsequent read-only observation displayed
**Connection lost. Demo may still be running.** No Enter XR, selection, PREPARE,
START, RESET or EXIT action was executed; no Connect retry occurred.

Expected: ordinary authenticated Connect completes without an unavailable error,
allowing the required XR/media flow. Observed failure stopped this run before those
features or later tiers. The native service remained EMPTY/IDLE, time0 and event
sequence0. No study trial ran. The later connection-loss state was observed before
the owned stop marker, not created solely by cleanup.

`live_02/browser_failure_analysis.json` proves the control configuration still
matched its launch fingerprint. The grant had **119.237 seconds remaining at the
stop marker**, after both failure observations. Absolute grant expiry therefore
does not explain the initial error. The exact browser failure wall clock, caught
exception/stack and WSS close reason were not captured. Browser error/warn logs
were empty. A read-only timing query was unavailable in the host's restricted DOM
scope; its diagnostic TypeError was not a production exception.

Read-only source/API inspection identifies a strong candidate: app.js7–8 stores
native setInterval/clearInterval on ParticipantApp; line31 invokes the stored timer
with that object as receiver, and line32 swallows the exception. The HTML timer
contract uses the method's global receiver; Web IDL regular operations reject a
receiver that does not implement the target interface. This is a source-supported
binding mismatch, not an observed Chrome Illegal invocation stack. Exact runtime
cause remains unconfirmed. Root owns classification and any repair routing.
See `live_02/timer_contract_review.json` and the primary
[HTML timer specification](https://html.spec.whatwg.org/multipage/timers-and-user-prompts.html#dom-setinterval)
and [Web IDL operation rules](https://webidl.spec.whatwg.org/#es-operations).

![Observed failed connection UI](live_02/browser_connection_failure.jpg)

## Completed evidence and retained checkpoints

- Independent frozen gate READY105, exact supplied external canonical digest and
  unchanged51-source repair02 checkpoint.
- Five explicit PASS_REUSED phases: project validation, USD validation, Python484,
  build and standalone JavaScript33. Exact repository-harness fingerprints and
  current Python/Node bytes were independently verified. No broad offline rerun.
- Fresh narrow new-deployment smoke:15 native assertions, default urllib HTTPS200
  with ordinary certificate/hostname verification, actual matching-context rendered
  frames, same editor-owned EMPTY/v4 service, owned natural exit0. Kit32972 and
  HTTPS parent23512. This was required by the changed deployment/profile facts;
  it did not repeat the old Node scientific trials.
- Browser deployment run: normal trusted Chrome enrollment page, owner-confirmed
  manual enrollment and actual redirect, authenticated dev route, one Connect and
  observed catalog/error. Kit23140 and HTTPS parent16316. Before/after dependency
  facts now include raw ws adapter and Chrome binary hashes. Native observer used
  public read-only service access during browser work.
- Earlier native smoke20+client10 and feature40+client25 remain immutable positive
  observations in QA2. They are not silently relabeled PASS_REUSED: historical
  profile drift and ws-before-fingerprint gaps remain recorded without exclusions.

`phase_checkpoint_trusted_smoke.json` preserves the15-assertion deployment smoke
and five reused offline phases. The new final resume checkpoint preserves these
independently of the browser FAIL and every incomplete gate. The earlier QA2 FAIL
and all its PASS portions are unchanged.

## Required coverage still incomplete

Browser head-look/hand-pinch activation, real decoded native CloudXR stereo,
overlay/HMI presentation, selection/Prepare/lifecycle confirmations/EXIT, loss and
reconnect are NOT_EXECUTED. Browser authentication/cookie/privacy/compression/resource
acceptance is only partially observed and is not a complete PASS. Remaining native
full regression/compatibility/service-stage replacement, Tier4 security/replay/audit
fault/quarantine/bounds/repeated cleanup and final confidence remain NOT_EXECUTED.

The owner's new **installed Meta OpenXR Simulator visual UI/selection** requirement
is recorded separately as NOT_EXECUTED. It is not fulfilled by IWER, by Node
selection beside a media display, or by inventing a physical Quest requirement.
Root must establish the supported public path before that added check can execute.

## Cleanup and preservation

Both runs stopped through the public owned lifecycle and exited naturally0. XR was
inactive, matching rendered-frame barriers completed, gateway writer/workers/
subscription/claim were released and the original stage closed without saving.
HTTPS shutdown returned normally. Exact-owned process checks found no remaining
Kit/helpers and no listeners on19443/19444/49100; no process was forcibly terminated.
The owned browser tab was closed after its failure screenshot was saved. Owner
processes were untouched. Raw Kit/console logs are retained; no Error, AssertionError
or Python traceback was found in the smoke or native cleanup.

Only launch-hash-matching control.json/interface.json and their matching one-use
proof were removed from the external private directory. Root's temporary workspace
proof copy is absent. Persistent mkcert/CA/leaf certificate/private key/trust remain
as the owner requested. No secret contents, auth bodies, grants or proof values
entered QA receipts. No DNS/hosts claim or security warning bypass was made.

All51 source files, prior QA0/1/2 sealed22/63/131 artifacts,6777 protected tracked,
1052 preexisting untracked,1381 accepted Task6 raw files and accepted refs remain
unchanged. No production/test/scientific edits or Git mutations occurred. Physical
sensing, optical stereo, wireless quality and comfort remain unclaimed manual limits.

Recommend Root route the source-supported timer receiver finding with the exact
uncertainty preserved. No further runtime, retry, hidden browser mutation or source
repair was performed after the required Connect failure.
