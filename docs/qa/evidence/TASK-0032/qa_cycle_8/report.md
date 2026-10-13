# TASK-0032 cumulative QA8 — FAIL

**UNKNOWN**, first failed Tier3. One authenticated IWER entry displayed local panels over black, then XR view lost. Required decoded native cockpit/highway imagery did not appear. The new diagnostic proves an SDK stream-stop callback before stream start. Code mapping narrows this to generic signaling connection failure; its underlying cause remains unknown. No retry, selection command or production repair.

## Actual failure evidence

Owner manually enrolled in task tab882453092; redirect observed22:15:39.612UTC. Exact /participant/?dev=iwer navigation preceded one Connect. Catalog/Choose a demo observed22:16:00.036UTC. One Enter XR at22:16:08.279UTC produced local stereo panels and approved simulated-input wording, but no native scene. At22:16:16.549UTC the documented public console returned one264-byte string:

event=view_loss; trigger=sdk_stream_stopped; error_present=true; error_name=Error;
code=3237093890; reason_code=null; sdk_state=Initialized; stream_started=false;
session_created=true; cleanup=pending; cleanup_error_name=null.

At22:16:16.553UTC the268-byte loss_cleanup string retained those first-loss facts and reported cleanup=complete, cleanup_error_name=null. Both are tool-observed fixed JSON strings, not owner transcription or hidden-object inspection. No stream_started record was emitted. Initialized is the captured SDK snapshot; do not substitute Disconnected or infer normal stop. The source code's generation/attempt guards and first-loss latch are tested independently; this single actual trace does not cover all triggers.

Read-only interpretation, separate from raw observation: pinned SDK SHA c8849de91ffa06abddc282f64d2b406f6e27b135ac567d473b6397d3634b1a7a maps0xC0F22202 to StreamerSignInFailure. NVIDIA's [CloudXR.js troubleshooting](https://docs.nvidia.com/cloudxr-sdk/latest/usr_guide/cloudxr_js/troubleshooting.html#signaling-connection-fails-error-0xc0f22202) identifies this as generic signaling connection failure. It does not distinguish browser/TLS/proxy/authentication/path/upstream causes. No endpoint status, handshake headers/body, raw callback message/stack or extra network attempt was captured. No vendor-version, codec or scientific fault inferred.

Actual verified-TLS response retains the approved narrow data: CSP and other security headers. Native samples stay EMPTY/IDLE,time0,event0,XR/displayoff; operational journal header only, no HMI/logger activity. No selection/Prepare/START/RESET/ABORT executed. Ordinary pagehide disposal followed the recorded successful loss cleanup. Explicit owned stop22:17:00.955UTC left727.3674600124359grant seconds, excluding absolute grant expiry.

## Tests and preservation

Independent frozen gate READY105, exact external anchor canonical5ba451b66c3a12edc94310dfafd8e1762fdef9147c81763c88b83a66d52c783a and source51 checkpoint98047595f3dba994e713fd576547c74d9717c2982fff49791d59025821b1d48d verified. Exact five diagnostic source/test changes and unchanged other46 including CSP/server/vendor proven. Every old offline fingerprint includes changed app/media/test bytes; harness INVALIDATED all five, with no retrospective dependency-map narrowing. Fresh JS44/Python485 and all four repository commands passed. No old result represented as current; zero PASS_REUSED in this cycle.

Fresh native readiness/cleanup15 assertions PASS_CURRENT, browser Connect PASS_CURRENT and narrow actual finite-diagnostic capture PASS_CURRENT. Runtime/profile/input/helper/config facts recorded before/after without exclusions. Source51, protected6777/preexisting1052/acceptedTask6raw1381, refs/index, all924 prior QA files plus portable-probe12 and current offline33 seal remain byte-exact. Earlier failures and accepted evidence unchanged.

## Cleanup and required gaps

Kit35768 and HTTPSparent16920 naturally exited0, HTTPS shutdown returned. All15 native assertions passed: current viewport/frame barrier and sole editor service, XR inactive, released workers/writer/subscription/claim, stopped timeline and unsaved stage close. Scene22ec6c5951943de46c3c1cacf11971486def1b31194f1ee241dc12b9d20a1266 unchanged. No Kit Error/assertion/traceback. Identity checks show no owned processes/listeners19443/19444/49100; no kills. Exact matching ephemeral control/interface/proof removed; approved D proof absent. Persistent CA/cert/key/trust and owner processes/browser tab unchanged.

Strict first-failure stop leaves actual decoded both-view media, simulated head/pinch catalog/PREPARE/START/completion/RESET/EXIT-ABORT/loss/reconnect, separate native Meta viewing, remaining native regression/compatibility/audit faults, Tier4 security/edge and final confidence NOT_EXECUTED. They block PASS. Browser score2/5: enrollment/Connect/local panels work, required native media fails. No physical-headset or real-hand/eye claim.

Recommended handoff: HUMAN_REVIEW_REQUIRED after exhausted latest owner cycle. Proposed next investigation, only if separately authorized, should discriminate the signaling chain using bounded sanitized status/counters and existing public contracts while retaining exact TLS/auth/route policy; no speculative repair or ninth attempt. QA performed only the allowed static code/official-document mapping after failure. Root owns any new authorization and routing. No Git, production changes or further runtime actions.

Evidence: browser_run/browser/media_failure.json/jpg; media_observation.json/jpg; entry_initial/connected receipts; native samples/checks/journal and full logs; served_security_headers.json; code_mapping_source.json; public_code_interpretation.json; cleanup/runtime/helper receipts; final checkpoint/verdict and seal.
