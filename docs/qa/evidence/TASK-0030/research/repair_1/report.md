# TASK-0030 repair1 shutdown investigation

**RECOMMEND_DESIGN_REVIEW; original failure remains UNKNOWN.** Recommend a QA-helper-only real-render-completion barrier before closing the stage/quitting. No production repair is supported by present evidence. A single Root-approved diagnostic ran; it did not complete the original smoke because of a Research helper relocation error. No second Research launch is authorized by the one-probe instruction or performed. Independent QA must still prove all original gates.

## Evidence and diagnosis

Initial QA0 preserved all14 smoke operational checks, gateway workers0/subscriptionNone, stage closed, then post_quit0 at7.5s. A native busy TaskGroup assertion and stuck Kit followed. Tiers3/4 were not executed. Current19 source/checkpoint and USD match the frozen candidate. Accepted Task4 results are not reinterpreted.

The current launcher uses autoStart=false. The failing log says XR profiles were disabled and reports No XR system. It also shows renderer plugins continuing startup after stage closure, a Hydra engine initializing during shutdown, and a GPU-foundation parallel-startup warning. This supports an early startup/quit ordering hypothesis, not proof of the owner of the busy TaskGroup or a candidate regression. The preceding XR frame warning is insufficient to identify the cause.

Installed renderer.init1.0.1 describes background initialization and enables `/exts/omni.kit.renderer.core/parallelStartup/enabled` on Windows. Do not change it or `/app/fastShutdown`. The latter selects a different shutdown path; changing it would not demonstrate that the original path is clean.

## Supported public APIs

Installed Kit110.3 exact versions and file digests are in installed_api_observations.json:

- omni.usd1.18.0: `_impl/__init__.py` lines141-169 installs public `UsdContext.next_frame_async(viewport=None,n_frames=1)`. It observes actual StageRenderingEventType.NEW_FRAME, filters by viewport_handle when supplied and completes after the requested count. It does not merely await ordinary updates or inspect an existing texture. The scoped observer belongs to the await; bound the coroutine and release/cancel pending tasks before quitting.
- viewport.utility2.1.0: public `get_active_viewport(usd_context_name='')` returns the matching public ViewportAPI or None. Require a valid matching context/stage; a missing viewport is a failed probe prerequisite, not permission to skip rendering.
- widget.viewport110.0.0: public `wait_for_rendered_frames(additional_frames=0)` exists, but its underlying subscription can invoke the callback immediately when a texture is valid. Default completion therefore does not establish a newly rendered frame. The direct actual NEW_FRAME wait above avoids that ambiguity. Its coroutine also has no explicit cancellation finally for the captured subscription, so it is not the preferred timeout implementation here.
- xr.core109.1.0: public XRCore singleton, `request_disable_profile`, `is_xr_enabled`, `is_xr_display_enabled` are installed. Disable changes the current profile enabled setting; it is not a renderer/GPU fence. An already inactive profile needs no speculative disable call. When a future test actually owns viewing, the accepted local stop_viewing completion contract must precede stage closure; no accepted adapter changes are proposed here.

[NVIDIA UsdContext reference](https://docs.omniverse.nvidia.com/kit/docs/omni.usd/1.13.18/omni.usd/omni.usd.UsdContext.html) documents frame-completion waits. The attempted installed-version1.18.0 documentation URL was unavailable; installed readable source supplies version-specific proof. [NVIDIA Viewport API](https://docs.omniverse.nvidia.com/kit/docs/omni.kit.viewport.docs/109.0.0/viewport_api.html) documents rendered-frame waits. [NVIDIA Spatial lifecycle reference](https://docs.omniverse.nvidia.com/xr/omniverse-spatial-docs/latest/development/core-concepts.html) documents profile disable and enabled/display observations. [Kit configuration](https://docs.omniverse.nvidia.com/kit/docs/kit-manual/latest/guide/configuring.html) describes fast shutdown. None promises that a delivered frame drains every pending renderer TaskGroup.

## One diagnostic, preserved without retry

Root approved probe_plan.json before native launch, with frozen helper/input/source hashes. New run: smoke_b4630a8109f4478e9a5cc93a53181cba, owned Kit532. Same accepted app/current source and original smoke intent; only two real NEW_FRAME barriers added, no profile/settings/science mutation. Both waits requested2 frames, bounded30s each, after source-stage open and after timeline stop while stage remained open before close. Kit process ceiling240s. No forced termination occurred.

Observed after_open wait8.516s, before_close wait0.047s, viewport_handle0, XR enabled/display false before and after both. Gateway shutdown/stage closure passed. Kit exited naturally1 after the helper set failure code1. No busy TaskGroup/assertion appears in current raw logs. The XR scheduled-frame warning still appears, demonstrating that this warning alone does not entail the original assertion.

**Probe limitation / QA_TEST_ERROR:** Research copied smoke_client.mjs one directory deeper while retaining its five-parent relative production import. Node resolved docs/clients/xr_gateway/participant_client.js and failed ERR_MODULE_NOT_FOUND. Consequently the original verifiedTLS client and local prepare/start/reset checks did not complete. This was an avoidable Research helper packaging error, not a candidate fault. Natural exit1 without assertion is useful diagnostic evidence but fails the required naturalexit0/full-smoke acceptance, cannot establish a fix or a PASS. Preserve the frozen erroneous helper and raw failure exactly; no retrospective correction or rerun.

## Smallest next scope and frozen acceptance

Root may admit fresh independent QA-cycle1 helper copies, corrected relative import pointing exactly to the production participant module (from repair_1, six parents rather than five; derive from repository root for deeper QA locations). Resolve/check production module identity before native launch, then freeze exact helpers/inputs. Retain the original14 smoke assertions and all later tiers.

Add the two bounded public waits:

```python
viewport = omni.kit.viewport.utility.get_active_viewport('')
assert viewport is not None and viewport.usd_context_name == ''
await asyncio.wait_for(
    omni.usd.get_context().next_frame_async(viewport=viewport, n_frames=2),
    timeout=30,
)
```

Record each return's monotonic duration, unchanged stage identity, viewport_handle, and public XR enabled/display flags. Fail timeout/missing viewport; never replace the wait with fixed sleeps, skip cleanup, disable rendering, suppress assertions, change fastShutdown or invent a global quiescence claim. After original cleanup/stageclose/post_quit, require actual naturalexit0 within the240s process bound, no TaskGroup/native assertion, zero identity-matched owned processes/endpoints, removed ephemeral credentials and unchanged19 source/USD. If the original assertion recurs, stop and return UNKNOWN/vendor lifecycle uncertainty; do not start an unbounded series of tuning runs.

Scope is new-cycle QA helper(s)/harness and current research evidence only. Production, accepted Task1/3/4, unaccepted Task2, frozen r1/authority, conditions and governance stay unchanged. No NVIDIA contact/upload performed. Root controls routing and cycle counting; this diagnostic belongs to repair1/3 and issues no QA verdict.
