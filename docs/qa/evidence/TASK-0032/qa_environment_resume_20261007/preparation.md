# Task32 environment resume — read-only QA preparation

This is planning, not a QA cycle, test result, admission or new verdict. The owner
resumed deployment setup without consuming repair3. Root owns trust/hostname setup
and must supply fresh formal admission before QA launches anything. No native or
browser process, enrollment, test, trust/network/environment change occurred here.
Only this new evidence directory was written; earlier evidence remains immutable.

## Independently verified reuse position

`reuse_audit.json` verifies the51 current source files against repair02 checkpoint
`9524bd3f504e7639873b17b0b51926ca8e00a6a69a516e30480e3071ad6f89a0`, the externally
supplied anchor canonical digest, original cycle2 phase checkpoint
`4dbb18bfca269feac020195edb09e37bb963f4ca4203a01e3860c7f327f52ae3`, and all prior
QA0/1/2 sealed22/63/131 files. No mismatches were found.

The repository harness finds exact current source/helper/authority fingerprints for
project validation, USD validation, Python484, build and JavaScript33. Current binary
bytes match their recorded Python/Node dependency facts. These five phases are
REUSE_ELIGIBLE_PENDING_ADMISSION, not newly run PASS or an automatic final waiver.
After setup, recheck their actual dependencies; mkcert trust/hostname changes alone
do not imply changes to the isolated repository validators or standalone JS logic.

Retain actual smoke20/native-client10 and feature40/native-client25 observations,
their raw logs, natural exit0 and clean teardown. Native reuse is HOLD, for concrete
reasons rather than a generic demand for full repetition:

- The whole XR profile and shader_count setting differ from the recorded before
  states. The current profile matches the last feature after state, but there is
  no Task32-approved exclusion or compatibility decision. Task31's exception
  cannot be inherited. Exact before/after/current differences are in the audit.
- The diagnostic Node ws adapter bundle path/version was observed, but its raw
  byte digest was captured only after both runs. A current match cannot backfill
  missing historical before-run provenance.
- A trusted xr-demo.test endpoint, real HTTPS host, browser enrollment and native
  CloudXR connection are new execution dependencies. Old Node-only evidence cannot
  establish them, even if individual scientific baseline results become reusable.

No passed phase is rerun now. Root should resolve the native eligibility gaps via
the applicable policy and current evidence before dispatch; otherwise the affected
native checks need fresh execution with complete before/after fingerprints. Keep
any scoped compatibility decision explicit and task-specific. Never overwrite old
INVALIDATE/HOLD decisions or claim byte equality where the bytes differ.

## Deployment handoff required from Root

Provide the exact loopback hostname, resolved address, HTTPS/WSS ports/origin and
external certificate/key paths; public certificate/SAN/validity/issuer fingerprints;
trust setup receipt and owner authorization; bounded listener/process ownership;
and fresh PRE_QA_READY with the independently supplied unchanged anchor digest.
The certificate files and private configs stay outside the repository. Do not send
private keys, grant or enrollment-proof contents in handoff/evidence.

Suggested exact values, subject to Root's actual available ports: address127.0.0.1,
HTTPS authority xr-demo.test:19444 and origin https://xr-demo.test:19444, separate
WSS authority xr-demo.test:19443, certificate SAN xr-demo.test, lan_approved false.
Both private configs must use the exact actual origin; implicit port mismatches are
invalid. Native CloudXR remains its fixed local49100 upstream. QA does not alter
firewall, vendor/runtime settings, DNS or trust stores.

Control config: protocol4, approved command permissions, short-lived43-character
grant, expiry<=900s, exact approved scenario/Condition bundles and fresh synthetic
contexts. Interface config: exact HTTPS authority/origin, control-config path,
independent43-character one-use proof, development_enabled true, admitted media
dimensions/rate/bitrate. Freeze redacted config hashes/recipes and approved fixture
hashes before each run. Generate fresh context/output targets and never overwrite
participant logs. Keep grant lifetime sufficient for the bounded planned attempt;
do not extend it behind an active browser session.

## Supported production launch and browser route

Use existing tools only: verify pinned dependencies, validate the external config,
then launch `tools/launch_xr_interface.py --kit-root <pinned-root> --private-config
<external-interface-config>`. This starts the production bounded ParticipantServer
and owned Kit composition. A new QA wrapper may use the same public launcher and
ParticipantServer APIs to add bounded scene observation/cleanup, never a parallel
StudyService or replacement transport. Existing QA native runner needs the real
HTTPS owner added; its previous config-only/Node test was not browser deployment.

Open the approved origin's `/participant/enroll` through host-managed Chrome. Verify
normal trust with no security-interstitial bypass. Enter the one-use proof through
the ordinary password input and submit Connect. The source clears the input and
uses bounded POST; it redirects to `/participant/`. Then navigate the authenticated
page to `/participant/?dev=iwer` because enrollment does not retain the dev query.
Click Connect, then Enter XR. The dev route loads IWER only when its private config
explicitly enables development. Permission and CSP failures are failures to record,
not reasons to relax security or use a hidden fallback.

The browser-use skill says: "Do not import credentials, cookies, browser profiles,
or secrets from outside the active host capability." Browser QA also forbids
credential imports. Under these skills, the supported secret handoff is for the
owner to type/paste the locally delivered proof directly into the enrollment
password UI (or a documented host-managed secure secret-input facility, if supplied).
No such facility was advertised in the prior host inventory. QA must not print the
proof, embed it in a tool call, URL or repository file, export cookies, or dump
bootstrap bodies. Root should arrange that secure enrollment step; this is not
permission to bypass enrollment or invent a secret facility.

Skills: `C:/Users/Dhru/.codex/plugins/cache/openai-curated-remote/browser-use/0.13.10/skills/browser-use/SKILL.md`
and its sibling `qa/SKILL.md`. These were reread for planning. No browser capability
was invoked in this preparation. Rewrite CUA documentation before future resumed
browser use; use only documented host capabilities, not CDP/evaluate mutation.

After Enter XR, expand Developer diagnostics. Existing visible buttons adjust Look
left/right/up/down by5 degrees, Pinch press/release, Lose/Restore hand and simulated
visibility. Arrow keys and P are also supported. Use a stable current target for
>=250ms and press/release across actual XR frames. Pinch-release buttons avoid
assuming a tool's combined key press spans separate XR frames. These controls modify
the closure-private synthetic device; ordinary WebXR events activate production
interaction code. Clicking the ordinary DOM demo/Prepare buttons would not prove
the required head-look/hand-pinch path. No hidden app activation, JS device mutation,
synthetic network command, screenshot-only fake selector or CDP injection is allowed.

Capture both actual decoded viewports showing the native cockpit/highway and
changing view, with production panel/HMI ordering. A stream callback, black canvas,
signaling success or native Meta window is insufficient. Physical headset sensing,
optical stereo, wireless quality and comfort remain unclaimed. Record current host
browser version and supported observability. Exact WebSocket offer/compression and
cookie/privacy checks need supported browser-visible or server-side evidence;
if the host lacks that observability, report the gap instead of inferring headers
from source or using unauthorized hidden interfaces.

## Exact remaining coverage groups

1. Fresh deployment prerequisite: actual browser trust, SAN/origin, authenticated
   enrollment/bootstrap cookie scope and expiry, CSP/vendor fresh load, no secrets
   in URL/storage/logs, real WSS offer/no negotiated compression and owned proxy.
2. Original native full-regression remainder: actual v4 safe projections and denied,
   stale/repeated/replayed/failed preparation paths; service/stage replacement;
   accepted v1/v2/v3 shapes/defaults. The old baseline PASS covers only its named
   cases, not all Task32 acceptance. Reuse or rerun the affected prior baseline only
   after the concrete dependency gaps above are resolved.
3. Real browser/IWER input and decoded CloudXR stereo: head-look/current hand pose,
   stable focus, press/release activation once; selection/Prepare/no autoSTART,
   START/RESET confirmations and cancel/stale behavior, actual native authoritative
   results/TOR/HMI/completion; overlay order; running EXIT's durable ABORT and
   nonrunning readback; nonrunning EXIT cleanup.
4. Tier4 only after earlier tiers pass: malformed/oversized/compressed/unauthorized
   TLS/WSS/HTTP/proxy requests; bounds, replay/session/TTL/permissions and receive
   clocks; true operational pre/post-write failures and quarantine through shutdown,
   re-enable/module eviction using approved public seams; loss/stale input, held
   pinch, cancellation, media/hand/visibility loss/reconnect; three resource cycles;
   live Kit forbidden-event sentinel plus positive control; no extra mutations.
5. Final repaired-runtime confidence and exact process/listener/credentials/stage/
   source/evidence cleanup. Natural exit and public same-context rendered-frame
   barrier remain mandatory; no fixed-sleep substitution or forced-exit PASS.

Preserve phase-level machine checkpoints and exact dependency/impact maps as each
new phase completes. New wrappers/helpers only in a new admitted resume directory,
with Python/Node/ws/browser/Kit/CloudXR/viewport binaries, current public profile
facts, helper/config/input recipe fingerprints before and after. Keep scientific
and operational fault provenance distinct. Stop at the first required failure;
do not consume repair3 merely for environment setup or rewrite the prior FAIL.
