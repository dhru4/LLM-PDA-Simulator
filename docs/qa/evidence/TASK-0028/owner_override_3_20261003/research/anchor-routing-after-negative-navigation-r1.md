# Anchor routing after negative zero-navigation effect

Same owner additional3. Read-only source assessment; no production edit, runtime action or new cycle. Conditional navigation production design remains NOT ACTIVATED.

## Actual negative result

QA diagnostic3 `20261004T045557639395Z-cfb746352e384e5fbffe29e18813807d` delivered54 direct-current pre-sync events and completed54 five-zero navigation calls. Paused source/head/initial-count protections passed; no call loss/error. Actual virtual eye stayed `[33,182,-64]` as real PhysX advanced, and genuine AFTER images retained cockpit/mirror/dashboard drift. Therefore this exact supported pre-sync zero-navigation intervention did not repair AC5. No phase flip, repeated teleport or production navigation subscription is justified by it. Preserve signed cleanup independently, including reported `_stop_done` AttributeError after public disable; no attribution to QA without evidence.

## Driver coordinate semantics

`scenes/highway_v4_interface.json:7-8` maps ego `/World/WizardVehicle1/Vehicle` and ego.camera its child DriverCamera. Local camera transform is fixed relative to the vehicle; world transform inherits the live parent translation/rotation. r7/current actual core and USD world readers already establish that world driver pose moves. The no-input physical head remained fixed: owner head rotation is not needed to reproduce this carry failure.

Protected Task2 pure helper `driver_view.py:compose_view` explicitly composes current driver world D with initial-head-relative physical pose; it is reference math, not an active renderer. `Calibration.observe:74-81` sends the current D once for initial teleport. Current Task3 `_validate_stage` keeps reading live driver world, but no later camera setter is called. This is intentional initial-view plus native anchor ownership, not a static-driver scientific model. A cached native anchor transform could explain the mismatch, but its update algorithm is not exposed and that cause is unproved.

## Exact public routing comparison

Current109.1 wrapper `xrcore_class_wrapper.py:460-483`:

- `schedule_set_stage_anchor` resets adjoining transforms; per-frame use is unsuitable without a different reviewed design.
- `schedule_teleport_to_view(stage_anchor, view_pose)` specifies an arbitrary USD anchor prim and INITIAL camera view. It does not explicitly guarantee dynamic Camera-anchor refresh or require custom profile settings.

Public current tokens `include/omni/kit/xr/tokens/XRTokens.h:577-578` declare `profile/persistent/anchorMode` and `profile/stage/customAnchor`. Official [core concepts](https://docs.omniverse.nvidia.com/xr/omniverse-spatial-docs/latest/development/core-concepts.html) documents custom-anchor selection, programmatic anchor assignment and physical→anchor→stage composition. Neither public declaration proves selecting custom mode changes the already-bound Camera's dynamic update behavior. Current diagnostic's fixed collection did not capture effective native anchorMode/customAnchor values, so they remain unknown, not assumed defaults.

Compatible cached109.0 reference:

`C:/Users/Dhru/AppData/Local/ov/data/exts/v2/omni.kit.xr.ui.window.viewport-1514cf2fd9292c7c/omni/kit/xr/ui/window/viewport/xr_components/xr_viewport_controller_component.py`

-254-276 reads profile mode/path and calls `_reset_anchor` only on actual changes.
-293-321 resolves selected anchor/camera and reads its world initial view.
-389-395, Camera with height adjustment disabled, calls the SAME public teleport(anchor path, camera world view) as the candidate.
-335-374, camera floor-ray branch, uses a different enclosing-model anchor with a camera-derived initial view.
-398-403, non-Camera Xform branch, calls one public set-stage-anchor.
-670-685 forces the viewport to session XR camera;560-602 uses public viewport camera_path but also writes session boundCamera metadata. This is reference viewport isolation; no public source establishes it as a required dynamic-anchor registration for native eye rendering. Adding it blindly is not a supported corrective cause and would require separately owned viewport/session state.

Moving-anchor test:

`C:/Users/Dhru/AppData/Local/ov/data/exts/v2/omni.kit.xr.ui.stage-3b362bb69b64cd48/omni/kit/xr/ui/stage/tests/test_custom_anchors_vr.py:39-78,96-105,126-153`

It selects custom mode/path, moves Xform anchors and compares genuine output without repeated teleport. Both USDRT-off/on variants exist. The package is109.0.0 and depends on viewport/stage UI; this is not an executed minimal109.1 Camera-anchor test and its image thresholds are not our acceptance tolerances. No scientific/runtime USDRT change is justified.

`anchor/async` is a public token (current XRTokens.h436) without a documented value/update contract found in inspected sources. Token existence is insufficient to toggle it. `enableNavigationControls=False` is owned intentionally; no exposed native implementation establishes it as an early-return cause for the54 zero calls. Do not enable controls merely to investigate carry.

## Remaining bounded supported hypothesis / decision

No evidenced production correction is established by this assessment. The narrow remaining source-backed distinction is **Camera anchor versus moving Xform anchor**, not extra head rotation or changing initial driver view. Public teleport allows the view_pose to remain the validated DriverCamera world pose while stage_anchor is the existing mapped ego Xform; the reference floor-model branch demonstrates separation of those two arguments, and moving Xform tests demonstrate intended anchor-motion behavior.

If Root chooses to investigate this distinction within the authorized cycle, it must explicitly approve a one-variable anchor-target variant and freeze its exact scope: same existing ego/DriverCamera/source/scientific semantics and single initial teleport; only initial anchor target becomes existing mapped ego Xform, initial view stays validated ego.camera world. This would change the current exact DriverCamera-anchor guard, so it cannot be silently substituted or counted as passing the old guard. No parent reparenting, new USD prim, source write, continuous world transform/recenter, manual input, extra profile flag or zero-navigation callback. An unchanged candidate must not be allowed to teleport first and a probe teleport second. Initialization ownership/variant admission must be separately reviewed before execution. This is a testable hypothesis, not proven cure or automatic Implementation approval.

Otherwise the smallest actionable NVIDIA question is: on Kit110.3/coreOpenXR109.1/Meta207D3D12, what supported public mechanism makes a dynamic USD Camera used as stage_anchor refresh with live parent motion while preserving the once-initialized headset offset? Does the contract require custom profile mode, moving-Xform anchor, or XR-managed viewport camera binding; and which public effective readback establishes that requirement? Provide the actual54-call negative, moving core/USD/PhysX versus fixed virtual/captured eyes and genuine images. Ask separately about the actual teardown callback AttributeError. No message/upload is authorized by this local brief.
