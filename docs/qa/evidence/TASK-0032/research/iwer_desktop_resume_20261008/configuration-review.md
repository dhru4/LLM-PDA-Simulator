# Owner-directed desktop IWER resume — existing configuration

**RECOMMEND_DESIGN_REVIEW: existing development configuration satisfies the new route statically; proposed source changes: none.** Desktop Chrome → pinned IWER2.2.1 → pinned CloudXR.js6.1 → existing native CloudXR media is the newly authorized participant QA path. Installed Meta OpenXR Simulator is a separate native tier. The former browser-to-Meta requirement is superseded for current work; historical failures and the measured conditional AppContainer gap stay preserved.

## Exact deployment and initialization

Use the current trusted loopback deployment, HTTPS authority `localhost:19444`, existing v4 control `wss://localhost:19443/xr-control`, exact origin `https://localhost:19444`. In operator-private external **interface** JSON set existing `development_enabled` to the boolean `true`; retain all other approved bounds, media fields, trusted certificate/SAN, control permissions and explicit approved VALIDATION bundles. Root refreshes finite enrollment/grant inputs through its existing trusted deployment workflow. No credential value is a URL/query, browser automation input, report or persistent client storage.

Operator enrollment uses the existing page/POST `/participant/enroll` and scoped cookie. After its normal redirect, navigate to **`https://localhost:19444/participant/?dev=iwer` before Connect**. Server `_route` admits this exact query only with development enabled and an authenticated cookie; the IWER asset also requires both. No extra query parameter, automatic production fallback or new endpoint is proposed.

Current `app.js` Connect ordering is explicit:

1. Authenticated POST `/participant/bootstrap` returns a bounded validated object including `development_enabled`; construct the existing InterfaceClient.
2. Require `location.search==='?dev=iwer' && configuration.development_enabled`; await the existing pinned local IWER script's onload.
3. Create public `IWER.XRDevice(IWER.metaQuest3)`, set primary input to hand, stereo true and public position, then call `installRuntime()`.
4. **Only then construct XRView**, whose defaults capture global navigator and XRWebGLLayer after emulation is installed; connect/control/catalog complete.
5. A subsequent user Enter XR invokes unchanged `requestSession('immersive-vr',{requiredFeatures:['local','hand-tracking']})`, then GL/reference/layer/panel/SDK media setup. CloudXR tracking/render remains gated on actual Connected plus current stream receipt.

Thus the existing route installs before session request and relevant constructor capture. It is explicit dev opt-in, rather than an availability-triggered production fallback. A native browser mode-support false does not block this authorized emulation route. Use a fresh document for route entry; reconnect retains one closure-owned device rather than installing on each request. An actual load/session/render incompatibility must be captured by fresh QA, not preemptively repaired from hypothesis.

## Public documentation and pins

[NVIDIA release/6 requirements](https://docs.nvidia.com/cloudxr-sdk/release/6/requirement/cloudxrjs_req.html) explicitly lists desktop IWER for development/testing and says its examples load it automatically. The [release/6 overview](https://docs.nvidia.com/cloudxr-sdk/release/6/usr_guide/cloudxr_js/index.html) identifies6.1 general availability and6.x runtime compatibility. These support a candidate path, not an assertion of current decoded success. Do not substitute the latest6.2 API or new sample dependency for pinned code. Existing `dependencies.json` pins SDK6.1.0 and IWER2.2.1 archive/member hashes; prior exact IWER public declarations are preserved in `research/iwer-public-api-r1.json`.

## Input, media and acceptance map

Existing Interaction marks eyes unavailable, simulated_head/simulated_hand or lost. The approved UI shows the existing “Using simulated input.” source string; no real Meta hand/eye/hardware claim or scientific gaze logging. Existing collapsed developer controls/arrow keys change the public synthetic head quaternion; P press and release across XR frames use public `hands.right.updatePinchValue`. Stable current head focus plus valid hand selectstart/selectend drives the actual production interaction. It does not directly invoke commands. QA should expand the developer area and use ordinary supported UI/keyboard, not inject private/global JS or directly click HTML catalog buttons as a substitute for immersive pinch selection.

Fresh desktop participant acceptance must establish authenticated Connect/catalog, immersive stereo entry, stable head-look + simulated pinch selection, explicit PREPARE, START confirmation, authoritative running/completion, RESET confirmation, EXIT confirmation with durable ABORT when running, loss/cancellation/reconnect/uncertain outcome and no automatic restart. Keep all frozen security/lifecycle/native/confidence obligations and fresh proof of actual control outcomes/audit.

**Media gate:** require actual decoded cockpit/highway imagery from the existing native application in **both XR views**, visible with the local panel. Connected/onStreamStarted, XR frames, local panel rendering or a nonblack canvas alone are insufficient. Preserve real screenshot/video observation and available supported stream/decode receipts correlated with the native stage/session. If decode evidence cannot be obtained or imagery fails, record the exact capability/media failure and stop/report; do not invent a fourth-style retry or broaden source scope without Root routing.

**Meta native tier:** independently validate installed Meta OpenXR native connection/display and owned lifecycle/stop/cleanup on its separate approved native route; it no longer owns this browser session. Do not run native Meta and CloudXR owners concurrently against one stage. Native-only evidence cannot prove desktop IWER media/input; IWER evidence cannot prove Meta native behavior. Any PASS_REUSED must be independently admitted by QA using exact source/checkpoint/runtime/profile/helper/config dependency and unchanged-artifact proof under the frozen map; this report grants no reuse, excluded dependency, acceptance waiver or QA verdict. Run remaining gates fresh wherever reuse is not established.

Normal production/headset route remains `/participant/` without this dev query and no IWER install; no vendor, simulator/science, copy, protocol or source edit is necessary from the inspected ordering. Research performs no browser/native acceptance or tests. Same cumulative6; owner permits an additional counted repair only if actual supported execution exposes an implementation defect. Frozen105 authority, source51, all seals and prior research remain preserved.
