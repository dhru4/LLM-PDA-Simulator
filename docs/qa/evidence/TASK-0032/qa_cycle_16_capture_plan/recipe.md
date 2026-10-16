# QA-only capture correction — pending Root review

No runtime, browser input or trial is executed by these files. Source54, native helper r3, package pins, warning duration/condition, and all quality gates remain unchanged.

Before a new run, freeze the actual unique runtime/output paths and revalidate current raw profile/safe settings. Reuse exact eligible offline/functional checkpoints only after dependency review. Native admission remains fresh where the profile/runtime changed.

Use the existing managed Cua Chrome tab. Prepare `node:fs/promises` and the Node standard `node:perf_hooks` monotonic `performance.now` clock before the lease; these handle artifact persistence/timestamps only. All browser actions/captures remain the documented managed Tab APIs. No page evaluation, state injection, CDP, alternate backend or native paired capture.

After manual enrollment: Connect once, Enter XR once, verify both decoded views and healthy hidden native warning view, arm the frozen observer once for30 seconds, require usable quality and clean release. Use ordinary simulated head-look/pinch selection, PREPARE and the explicit START confirmation. Before confirming, prepare the function from capture.js inline in Cua and pass a literal CURRENT output directory to every call. Never reassign a captured outer output variable.

In one Cua call, release the focused confirmation pinch, record its completion UTC, and immediately invoke captureWarningPaced(tab, fs, CURRENT_LITERAL, () => nodePerformance.now(), startAction). There is no model/tool boundary or AX snapshot between confirmation and the first capture. The function uses documented `tab.playwright.waitForTimeout(milliseconds)` solely for the explicitly required measurement cadence, then `tab.screenshot({fullPage:false})`. It schedules21 frames at0–10 seconds in500ms steps, retains actual monotonic start/end and UTC brackets for each, and stops at12 seconds,4MiB each,64MiB total. With two pretrial/quality pictures plus one clear/reset picture, the total cap is24. Existing files cannot be overwritten (`wx`).

The burst byte cap is52MiB, reserving12MiB for the two pretrial images and one clear/reset image, each separately limited to4MiB. Thus the complete24-image acquisition remains at most64MiB.

After the burst, inspect saved images that overlap the observed native source/view-visible interval and require actual bright warning text in BOTH decoded views. Host capture brackets and native visibility booleans do not establish optical onset/latency or absence. Missed/late/occluded coverage is UNKNOWN and must not be converted to product failure. One confirmed START only; allow natural completion, then the single authorized RESET/clear check and owned teardown.

Before runtime, a pure fake-clock/fake-Tab test may confirm21 calls span0–10 seconds at the observed50ms screenshot cost, no stale output binding, no overwrite, and limits. Such a fixture is code validation only, not browser QA or warning acceptance.
