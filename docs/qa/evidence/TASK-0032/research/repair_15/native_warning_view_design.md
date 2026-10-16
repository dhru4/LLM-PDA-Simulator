# Cycle15 concrete native warning-view design

RECOMMEND_DESIGN_REVIEW. Owner authorizes implementing the missing warning presentation and now accepts bright text near the HUD rather than the desktop box. This supersedes the renderer-package uncertainty in warning_adapter_design_checkpoint.md: exact compatible official packages have now been statically acquired, not installed or executed. Historical capture/QA failures remain unchanged. Samecycle15; no automatic16.

## Verified supported renderer

Shipped Kit registry source adds `/v2` to its registry root. Successful exact SDK root is `https://ovextensionsprod.blob.core.windows.net/exts/kit/prod/sdk/110.3/00c488ae/v2`. Initial requests used full-version or omitted-v2 paths and returned404; those are acquisition-path errors, not evidence of missing packages. Correct metadata supplies:

- `omni.kit.scene_view.xr-1.0.4+00c488ae.wx64.r.cp312`: Windows release/cp312/kitHash00c488ae. Archive565783bytes SHA256`c9e8e498e50e230a7de00ecdc724f30085ebdbaefaf18a67e59cbe956d5d8445`; registry metadata SHA256`6a7c843bb5a3a3d6d29c94b320cd6fa1609569d10e72ce49dff8942aced5f05f`.
- `xr_utils-1.0.2+00c488ae` also matches this build; inspected only, **not needed** for the proposed direct renderer. Avoid its extra manager/global callbacks/deferred container lifetime. Acquisition/archive hashes and per-source hashes are in the task-local package receipt.

The xr package depends on existing hydra.usdrt_delegate, viewport.registry/utility, omni.ui, omni.ui.scene, omni.usd and usdrt.scenegraph. Do not upgrade them. Its extension config describes rendering scene UI with USD primitives, not desktop screenshot capture. Public `_scene_view_xr.pyi:110–119` supplies `XRSceneView(model=None,custom_base_path='',**kwargs)`, run_update/update_transforms/system_path. NVIDIA's exact package `tests/shared.py:43–49` constructs the view in a named viewport frame and registers it with viewport_api.add_scene_view;`:60–71` clears its scene, destroys it, clears the frame, removes it and drops references. `tests/test_xr_scene_view.py:53–63` demonstrates sc.Widget→ui.Label text;`:109–123` demonstrates bright label color. `test_primpath_transform_basis.py:55–60` demonstrates public XRPrimPathTransformBasis for a scene prim. Use these exact public patterns, not guessed window texture APIs or raw/private C++ handles.

## Minimal architecture and exact scope

Native Task7-only, no WSS/JS/schema change. One direct XRSceneView with an input-free transparent text widget follows the **executed** native visual warning. Keep empty core gui/layers and all existing media settings unchanged: this renderer registers a scene view with the viewport, not a blanket enablement of core desktop GUI components. No controllers/menu/HMI decision logic is added.

Five existing paths proposed for explicit Root additive approval:

1. `extension/llm_pda.simulator/llm_pda_simulator/hmi.py`: additive public `HMIManager.visual_presentation()` returns a fresh exact `{visible:bool,text:str}` from the actual VisualTextModality Window/Label, with unavailableNone after teardown. It does not consult last_warning/history or WarningPlan intention, create a timer, or alter present/update/clear/reset/logging behavior.
2. `extension/llm_pda.simulator/llm_pda_simulator/study_service.py`: additive `visual_presentation()` read-only forwarding through the existing manager's HMI; closed/no-manager unavailableNone. XR code never accesses manager internals or returns service/Window objects externally.
3. `app_exts/llmpda.xr.participant/llmpda_xr_participant/extension.py`: compose one owned WarningView only after media admits the exact stage, public borrowed service and valid viewport. Update it on the **existing** post-update after existing simulator/control work; no additional subscription/thread. Bind the same already-authorized service, never create another. Capture stable owner references in teardown, release warning view before completed media cleanup/settings restoration; preserve shutdown failure/quarantine semantics. Optional copied local warning-view status may expose only owned/visible/failed booleans for QA, not pixels/paths/text/identities.
4. `app_exts/llmpda.xr.participant/config/extension.toml`: exact renderer1.0.4 dependency. Resolver must select exact00c488ae Windows release/cp312 package and already-pinned dependencies; verify receipt before runtime. Default desktop and legacy app paths do not depend on this Task7 extension.
5. `tests/test_xr_interface_composition.py`: focused composition/lifetime assertions and unchanged media settings/protocol proof.

Two new paths:

6. `app_exts/llmpda.xr.participant/llmpda_xr_participant/warning_view.py`: direct supported renderer owner, no general GUI framework.
7. `tests/test_xr_warning_view.py`: focused deterministic contracts below.

These core files are outside the prior51 source pin; Root must create additive scope/authority/preservation receipts before Implementation. **media.py, all client/protocol files and scientific behavior stay unchanged** under this recommendation. Dependency resolver changes beyond the exact new renderer are a blocker, not permission for broad upgrades.

## Source, placement and update ownership

Read executed Window.visible and Label.text through the new local public seam. Reflect text exactly, no truncation/rewording/escaping into markup; ui.Label is plain display. Bound to512Unicode characters/2048UTF8 bytes for this local view; unsupported/malformed/oversize snapshot fails closed for XR view and is reported finitely, never changes native execution or substitutes text. Check actual configured diagnostic fits before START.

Validate the same admitted stage/service identity each update. Bind `XRPrimPathTransformBasis` to the operator's already-validated `ego.camera` role (DriverCamera) from existing scene interface. Camera basis follows cockpit/vehicle for presentation only; no vehicle/camera/HMD transform writes. A transparent sc.Widget containing only a centered bright-yellow ui.Label sits initially1.0m in front of that camera and0.15m above its origin,0.70m wide/0.14m high. Convert these view-only dimensions to the admitted stage meters_per_unit; use a fixed800×160 widget and uniform scale, no scientific HMI intensity change. This is a concrete starting HUD placement approved for review, **not proved visible from every head pose**. No body-box, new participant prose or buttons.

Construct once in a unique owned viewport frame with a fixed trusted warning namespace (no browser-selected path). Reject pre-existing foreign frame/renderer namespace ownership; do not delete unknown objects. Use `XRSceneView(custom_base_path=trustedOwnedPath)` and public camera Transform basis; build sc.Widget and ui.Label exactly as the vendor example, retain references, update text only when changed and visibility from source each owner update. The renderer's viewport registration handles normal updates; do not additionally call run_update for an already-attached view (vendor manager calls it for non-viewport views only). No wall-clock expiry/polling or automatic lifecycle command.

Use only transient runtime renderer/session/Fabric UI state. Public stage session edit context may surround view construction; never save it. Verify source/root-layer bytes unchanged and that owned generated hierarchy disappears on cleanup. A constructor that authors protected root-layer content or cannot release its hierarchy is a runtime blocker; do not paper over it by modifying sourceUSD. XRSceneView's native implementation is vendor code: package targets/examples establish a supported integration candidate, not runtime proof of its every cleanup/render effect.

Unavailable source, service/stage/viewport replacement, media failure/stop or invalid admitted identity hides/releases the view; no retry/reopen of a failed owner. RESET/ABORT/normal warning expiry inherit native HMI clear/visible changes, with no second expiry clock. Create no separate warning lifetime state machine. During shutdown/re-enable clear scene, destroy view, clear only owned frame, remove scene view and drop references using the vendor example; make operations idempotent, preserve captured ownership during asynchronous media stop. Exception paths must still attempt all owned release operations and retain finite failure truth.

## Exact focused tests and fresh QA

- `test_visual_presentation_reads_executed_window_not_last_warning`
- `test_visual_presentation_clear_reset_and_teardown_are_fresh_copies`
- `test_warning_view_mirrors_exact_text_visibility_without_clock_or_trial_command`
- `test_warning_view_uses_camera_basis_units_and_bright_text_only`
- `test_warning_view_rejects_oversize_source_and_foreign_namespace`
- `test_warning_view_stage_service_viewport_loss_hides_and_releases_once`
- `test_warning_view_reenable_has_no_duplicate_frame_renderer_or_subscription`
- `test_warning_view_shutdown_attempts_all_release_steps_on_failure`
- Composition: `test_warning_view_uses_existing_owner_service_and_post_update`
- Composition: `test_warning_view_preserves_media_settings_empty_gui_and_all_wire_contracts`

Test deterministic presentation mirroring/lifetime, not simulated proof that vendor renders pixels. Focused native QA resolves and pins exact renderer and unchanged dependencies, verifies public ownership/cleanup and sourceUSD immutability, then unchanged selected3sTOR/4s warning and actual bright text in **both decoded CloudXR views**, clear after native expiry and orderly teardown. Existing disabled-state/auth/TLS/media/lifecycle protections remain. Native executed flags alone do not pass pixel visibility; no new physical timing/latency claim. Prior passed checks reused only by independent dependency assessment; repeat affected tests and indispensable admission/cleanup, not fullTask7 suite. Capture-blocker proposal retains actual target/timing qualification; do not inspect deleted proof image. A supported browser screenshot sequence may demonstrate decoded warning even if native desktop capture remains unqualified, but cannot pretend it supplied missing native pixel evidence.

## Alternative and limit

Passive executed `{visible,text}` over existing authenticated WSS is architecturally possible without a new decider/timer, but exact v4 status schemas prohibit adding fields. It would need explicit pinnedv5 plus many server/client/launcher/security changes and introduces status-poll/transport visibility lag. Native supported package is now available, so that broader alternative is unnecessary; no protocol expansion recommended. This is a source-supported design, not fullTask7 PASS or proof that the old absent-warning screenshot's cause is exclusively this bridge. First independent new error remains report/proposal/stop; no automatic16.
