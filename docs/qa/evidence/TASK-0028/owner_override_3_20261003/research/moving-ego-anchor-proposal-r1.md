# Moving ego Xform anchor with DriverCamera initial view — r1

Ready for Root design/authority review; no code edit or launch. Same owner additional3. This is a supported narrow candidate hypothesis, not established AC5 recovery. The negative54-call navigation result and unactivated navigation production design remain preserved. Owner's eye-movement steering means existing native head/eye view composition with the moving driver seat, not gaze tracking or a new task.

## Public mechanism and exact semantic distinction

Current109.1 public `xrcore_class_wrapper.py:471-483` declares `schedule_teleport_to_view(stage_anchor, view_pose)`: anchor is a USD prim, while view_pose establishes the initial camera view. Thus these arguments need not name the same prim. No later head-to-driver/source transform setter is necessary or proposed.

Compatible NVIDIA viewport109.0 source `xr_viewport_controller_component.py:335-374` supplies an enclosing-model anchor with a camera-derived initial view. Its custom Xform branch398-403 uses stage-anchor assignment, and `omni.kit.xr.ui.stage109.0/test_custom_anchors_vr.py:39-78,96-105,126-153` demonstrates rendered follow when an Xform anchor moves, including USDRT off/on variants. Exact paths/version limits are in `anchor-routing-after-negative-navigation-r1.md` SHA256 `cb64175406b8633ef4b5d65c1e7c26ab2a9c113a111a6cc2983a01d901ea5dd2`.

Current minimal adapter instead uses a Camera prim as anchor and initial view; actual dynamic Camera-follow failed. The sources support a moving-Xform alternative, but they do not prove Camera anchors are unsupported or that the proposed alternative fixes this stack. It is a one-variable integration comparison; no native/vendor defect is asserted.

The original driver viewpoint remains `ego.camera`. `scenes/highway_v4_interface.json:7-8` already declares both `ego` and `ego.camera`, and DriverCamera is a fixed-local child of the moving ego Xform. For Gf row vectors, local driver offset L obeys D(t)=L*E(t). Setting native anchor E with initial view D(0) lets native XR retain initial seat offset and compose physical head changes through the moving parent. This is the intended composition hypothesis. No manual recomposition/pose setter or repeated teleport is proposed. Actual native transforms and images must verify it; public method signatures alone cannot establish rendered follow.

## Minimal actual candidate, not probe monkeypatch

Preferred execution path is an explicitly Root-approved scoped candidate implementation followed by frozen readiness and independent failed-XR-carry validation. A QA monkeypatch/interception of `_anchor`, a second probe teleport after candidate initialization, or candidate-private flag changes would change ownership/count semantics and are not approved alternatives.

Four existing files only:

1. `app_exts/llmpda.xr.meta_simulator/llmpda_xr_meta_simulator/extension.py`
2. `tests/test_meta_xr_simulator.py`
3. `docs/XR_META_SIMULATOR.md`
4. `tests/test_kit1103_migration.py` exact current live-adapter pin successor, preserving all historical source snapshots/pins.

Keep the pinned Task2 pure helper unchanged. Continue its exact validated `ego.camera` resolution and current core world DriverCamera matrix. Within the existing source-admission path, additionally resolve exactly one existing manifest `ego` role with actor_kind ego; require active/defined USD Xform at its declared path, exact DriverCamera direct-parent relationship, same approved loaded stage/root/units, and finite rigid current ego world transform using the existing pure matrix validator. No guessed path, new prim/reparenting, root/source edit or fallback anchor. Wrong/duplicate/missing/non-Xform ego or mismatched Camera hierarchy rejects activation using existing cleanup. Validate within the existing `_validate_stage` path, not a second per-frame runtime/schema/manifest loop.

Store the separately validated native anchor path as connection-owned adapter state. At `_anchor`, preserve the existing initial-attempt/owned-anchor-before-call receipt, but call exactly once:

`core.schedule_teleport_to_view(validated_ego_anchor_path, validated_driver_camera_world_matrix)`.

Calibration's driver role/path and initial-view counters remain unchanged. Keep `driver_path` meaning ego.camera in public status; add a detached `anchor_path` receipt for selected ego anchor if needed, without claiming native binding or render success. Clear it with existing source/connection cleanup. No zero-navigation subscription or settings addition, viewport rebinding, custom-mode switch, head→vehicle authoring, eye mapping setter, anchor reset, repeated teleport or per-frame recenter. Existing source/runtime/output/loss/explicit-restart and nineteen-setting ownership/restore behavior stays intact.

## Frozen assertion reconciliation

The old exact native anchor-path predicate targeted DriverCamera. This proposal requires explicit Root successor design/authority replacing ONLY that expected native anchor with the exact validated manifest ego Xform. The unchanged user AC remains native eye view at live ego.camera with additive physical head motion and ego isolation. Do not merely allow either path or broaden an anchor allowlist, and do not count a mismatching old predicate as PASS. Preserve original frozen authority/history and require actual native path equals ego plus DriverCamera initial view/local offset and live-world composition proof. Root supplies new trusted digest and exact approved live adapter SHA; no candidate-derived authority.

## Focused deterministic tests

Retain all current tests; update their native teleport target expectations to the single approved ego anchor while retaining initial DriverCamera matrix, exactly-one-per-connection counters, head isolation and all settings/source/cleanup checks.

Fixed additional names:

- `test_moving_ego_anchor_retains_driver_camera_initial_view`: verify the separate declared ego anchor and actual DriverCamera world matrix are used in the one initial teleport; repeated world/head/update changes do not issue another teleport or call any world/pose/source setter; public driver/anchor receipts keep distinct meanings.
- `test_moving_ego_anchor_rejects_invalid_role_or_hierarchy`: duplicate/missing ego, wrong actor kind, inactive/undefined/non-Xform body, camera outside/nonchild, invalid world matrix and replaced source all fail closed; no enable/teleport before valid admission, and partial failure preserves existing cleanup ownership.

Existing initialization-before-output, explicit loss/reconnect, partial native failure, scale/restoration, nineteen-token resolution and teardown tests remain mandatory. No tolerance/new science is invented by these doubles. Tests cannot prove native follow.

## Independent validation at failed boundary

After Root approval, Implementation and frozen readiness, QA uses actual candidate ownership ONLY—no QA native navigation or teleport setter. Reuse prior valid same-source reference and PASS evidence; begin failed XR-on carry with exact existing controls/bounds/source-attribution. Capture paused full source/ISO/local Camera/edit-target/scale/head-offset safety, actual native anchor==ego, initial view/capture at validated DriverCamera, one total initial teleport. Execute unchanged partial drive and observe actual PhysX plus core/USD ego/DriverCamera world, physical head, physical-to-virtual and virtual/captured eyes. Genuine AFTER cockpit/mirror placement and composed eye follow are decisive; changed metadata alone is insufficient.

Head/vehicle separation and local DriverCamera offset remain protected. Native inactive/detach/19restore/callback/process deadline are independently recorded even on carry failure. The earlier actual `_stop_done` teardown AttributeError remains a separate project lifecycle defect with the narrow correction below; the anchor change alone cannot repair it and it is not a probing fault. If carry recovers, continue only affected lifecycle/reconnect and previously unexecuted Task3 checks; no prior QA replay/manual input without owner approval/new cycle. If it fails, preserve failure and ask NVIDIA for the supported109.1 dynamic-anchor composition contract rather than guessing another native transform operation.

## Same-adapter late stop callback correction

Root separately identified the actual late `_stop_done` callback AttributeError at existing extension.py330: the queued done callback accesses `self._stop_task` after its tracked task state has been removed. This is a project-owned lifecycle defect, not a QA probing fault. Include one minimal correction in the same adapter/test scope: compare the incoming Task with `getattr(self, '_stop_task', None)` instead of accessing the missing field directly. If the task is no longer tracked (cleared/removed after completed cleanup), return without reading other removed state. Do not catch arbitrary exceptions or fabricate cleanup success.

If the incoming task is STILL the owned `_stop_task`, retain the entire current cancelled/unfinished-teardown failure path, ownership retention, stopping-state and shutdown observer release semantics. No cancellation/timeout/native-inactive/settings/anchor/callback/process guard is removed. This narrow no-op cannot establish unresolved cleanup PASS; independent receipts remain authoritative.

Additional fixed test name: `test_late_stop_done_ignores_untracked_task_preserves_owned_failure`. Exercise cleared task, removed task attribute and a different/stale task without changing remaining ownership; verify tracked cancelled/unfinished tasks still record failure and preserve existing unresolved ownership/restart block. Reuse existing native teardown tests for actual completed cleanup/order/restoration. Preserve the original AttributeError evidence and evaluate the corrected candidate independently.
