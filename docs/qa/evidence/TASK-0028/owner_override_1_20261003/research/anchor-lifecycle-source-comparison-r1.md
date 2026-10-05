# Anchor lifecycle source comparison — pending actual diagnostic

Research-only source finding inside approved override1/1. No launch, settings/view operations, production edit or new dependency. Approved diagnostic r1 remains immutable. This note does not approve guard removal or a fix; actual persistent transform/layer data controls the next decision.

## Meaning of empty path versus invalid transform

Current core109.1.0+00c488ae public wrapper `omni/kit/xr/core/scripts/xr_class_wrappers/xrcore_class_wrapper.py` exposes `get_stage_anchor_prim_path` (around404), returning a path if any is set. `get_physical_to_virtual_world_transform` (414–439) returns None if inactive/invalid; otherwise it includes anchor, anchor-to-space-origin and scaling. An empty anchor path is therefore not equivalent to invalid transform. Official [core concepts](https://docs.omniverse.nvidia.com/xr/omniverse-spatial-docs/latest/development/core-concepts.html), anchoring section, permits default scene-origin anchoring and detach returning to default. No custom prim is required for generic output. First-frame invalid state alone is not causal evidence.

Core109.1 `docs/CHANGELOG.md:6–13` says tracker additions leave headset/controller-only scene composition unchanged. This is versioned vendor intent, not output acceptance on Meta207. Public profile lifecycle documentation says request_enable_profile initializes system/stereo pipeline before xr.enable and xr_display.enable; no mandatory application camera teleport precedes that diagram. Installed `docs/README.md:75–95` agrees enabling configures pipeline, while486 separates runningXR from actual-image display state. Thus no public contract currently proves all displayFalse is an anchor failure.

## Concrete reference ordering difference

Already cached **109.0.0** reference (old target, not a newly installed109.1 UI component):

`C:/Users/Dhru/AppData/Local/ov/data/exts/v2/omni.kit.xr.ui.window.viewport-1514cf2fd9292c7c/omni/kit/xr/ui/window/viewport/xr_components/xr_viewport_controller_component.py`

SHA256 `0ba5d62cdd13267a7cd26e0cd0246dddd4a570962dc4d4535bc08ab4fa5fcf1e`.

- Lines86–98 register system/profile/xr.enable and **viewport.enable**, stage and anchor-settings events; no display-enable event gates anchor initialization.
- `_xr_enabled`144–150 updates navigation; `_xr_viewport_enabled`196–209 ensures runtime camera/anchor, selects XR camera and resets pending anchor. `_xr_system_changed`223–230 resets when viewport enabled, otherwise remembers pending reset.
- `_reset_anchor`278–403 computes reference anchor. When selected camera is valid and adjust-user-height is False,394–395 calls the **public** `schedule_teleport_to_view(new_anchor, view_pose)` once for that reset. Otherwise403 calls **public** `schedule_set_stage_anchor(new_anchor)`; scene-origin mode leaves new_anchor empty. This sequence does not wait for is_xr_display_enabled True.
- `_ensure_xr_camera_and_anchor`430–434 explicitly says native C++ normally creates those objects. Do not copy its fallback USD authoring into the project. `_on_update` includes viewport camera/navigation handling which the driver-only adapter must not inherit or use to move ego.

Current Task3 adapter calls public schedule_teleport_to_view only after session/head identity **and actual displayTrue**. That is a specific ordering difference from the reference. It is a plausible initialization dependency if valid head/session still leaves physical-to-virtual transform persistently None. It is not yet a proved display cause. Official [Create Spatial App](https://docs.omniverse.nvidia.com/xr/omniverse-spatial-docs/latest/server/01-create-kit-xr-app.html):101–109 lists three UI packages alongside core/cloudxr, but adding them all would introduce tools/UI/lifecycle and the known prior xr_utils teardown defect. No full-UI addition or unsupported version substitution is recommended solely from that dependency list. The existing scoped public method could supply the missing initial view without copying vendor private code if correlated evidence justifies it.

## Conditional design boundary, not an approved delta

If QA finds valid stable session+head with persistent invalid transform and no actual projection submission, Root may review a **single controlled initialization** using current public `schedule_teleport_to_view(driver_path, validated_driver_world_matrix)` after system readiness, before output readiness. Public current109.1 wrapper469–483 defines this as setting stage anchor and initial view so user camera matches view pose; no manual source edits or head-to-ego transforms are needed. Driver path/world matrix must come from unchanged approved ego.camera helper/manifest; use that exact existing driver anchor, not an anonymous camera or scene-origin recenter. schedule_set_stage_anchor is a separate supported reset API and should not be combined with teleport without necessity, because teleport already sets anchor.

Such a controlled test must preserve once-per-native-connection eligibility, current head-valid/session identity and source guards, count/own the scheduled anchor, retain outputTrue as **successful calibration/output acceptance** requirement, and detach through existing owned public cleanup after disable. Never teleport every frame or feed headset translation/rotation into ego/physics. The existing public anchor carries driver-world movement; head pose changes view only. Initialization attempt and successful calibration must be distinct observations: display remainsFalse means no acceptance even if the transform becomes finite. Any attempted default/anchor recovery cannot waive source/ISO/edit-target/disk/scientific/cleanup gates.

Root must approve exact candidate/test/authority scope before any such controlled operation or production implementation. If transform is already finite or Meta shows submitted projection layers, this hypothesis alone does not justify changing initialization order. Await the approved unchanged-candidate diagnostic; do not route an extra trace-only launch or speculative patch from this note.

Meta's current native overview documents the Graphics panel in the navigation rail and its submitted-layer inspection; it supplies no stable accessibility ID/selector. Root uses actual connected UI label/state. No guessed xrsim-nav-graphics action or profile toggle is authorized by this source note.
