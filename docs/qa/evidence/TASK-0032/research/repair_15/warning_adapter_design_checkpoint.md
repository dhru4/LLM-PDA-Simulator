# Owner-authorized native XR warning adapter: bounded design checkpoint

Owner explicitly requests implementation of the identified missing warning path and focused checking, within cumulative15. No source/runtime change is performed by Research. The code trace establishes the missing explicit repository bridge; historical vendor pixel inclusion is unproved. Capture mismatch is separately retained, not a reason to invent a renderer interface.

## Recommended architecture

Native-only Task7 opt-in read-only presentation adapter. Reflect the **existing executed visual HMI** text and visibility into one owned XR GUI component; keep original native Window, WarningPlan execution, simulation-time hiding/clear/reset, Condition, logging, intensity and approved text unchanged. The adapter never reads a future prepared plan to decide presentation, constructs no warning timer, issues no trial command and sends no warning via browser/protocol. Desktop without Task7 remains independent of XR.

The installed public `XRGuiLayerComponentBase` provides registered component filtering, `XRComponentRegistry` public registration/unregistration, and `XRUsdLayer` transient session-layer creation/edit/invalidate. These are supported ownership primitives, **not Window texture binding**. Current official NVIDIA `UiContainer` / `WidgetComponent` / `XRSceneView` is the concrete public 3D widget route. `UiContainer` accepts a widget class and does not promise to wrap the existing Window. Therefore an explicit view widget must reflect the executed source, not claim pixel-identical native-window reuse.

## Exact unresolved implementation prerequisite

`omni.kit.scene_view.xr` and `omni.kit.scene_view.xr_utils` were absent from inspected release extcache/exts/extsbuild roots; core109.1.0, omni.ui3.3.1 and omni.ui.scene2.0.4 are installed. Current official documented candidates are xr1.0.4 and xr_utils1.0.2. Neither exact Kit110.3 dependency compatibility nor their installed component/window binding/cleanup implementation has been established. Do not add guessed imports or declare those versions usable solely from latest docs. Request bounded acquisition/static inspection of exact NVIDIA registry packages/dependency metadata and hashes, using official extension tooling only under Root approval, before production scope is frozen. No new native probe is requested at this prerequisite stage.

## Proposed smallest scope after that prerequisite

- `extension/llm_pda.simulator/llm_pda_simulator/hmi.py`: additive read-only executed visual snapshot (`visible`, `text`) or an exact publicly supported existing-widget binding if package inspection establishes one. No timer/state/science changes. Snapshot reflects actual Window/Label, not last-warning intention; no raw Window/private manager escape to network.
- `extension/llm_pda.simulator/llm_pda_simulator/study_service.py`: narrow local public forwarding read API; closed/no-manager returns unavailable. No lifecycle modification.
- New `app_exts/llmpda.xr.participant/llmpda_xr_participant/warning_view.py`: one registered, input-free native XR GUI view consuming that snapshot on the existing owner post-update. No extra subscription/worker.
- Existing participant `extension.py`, `media.py`, `config/extension.toml`: dependency declaration/composition and exact single-owned-layer allowlist instead of empty list; exclude desktop menus, controllers and all other UI. Exact layer ID/filter and constructor/cancellation/destroy calls must follow the acquired public package contract. Do not guess them now.
- Focused `tests/test_xr_interface_composition.py` plus a new `tests/test_xr_warning_view.py`; no client/protocol/transport or science/test threshold edits.

Intended lifetime: instantiate once per admitted native media owner, retain while hiding/showing, update only existing executed text/visible state, hide on unavailable service/reset/clear/scene replacement, stop/drop/invalidate only owned view/layer and unregister same claimant before media settings restoration. No recreating containers per warning; official docs warn repeated container construction accumulates SceneView state. Foreign settings/layer changes retain existing failclosed ownership checks. Exact dependency inspection must establish terminal release and no stale stage/callback behavior before blessing this sequence. No independent lifecycle or warning-expiry clock.

Focused deterministic obligations: `test_executed_visual_snapshot_follows_window_clear_without_plan_replay`, `test_warning_view_mirrors_executed_text_and_visibility_without_timer`, `test_warning_view_reset_stage_loss_and_shutdown_hide_and_release_once`, `test_warning_view_reenable_has_no_duplicate_layer_or_callback`, `test_warning_layer_allowlist_excludes_desktop_controls_and_restores_owned_settings`, `test_warning_view_missing_dependency_fails_closed_without_desktop_mutation`. Exact assertions use the inspected public API; mock-only success cannot establish streamed visibility.

Focused native/browser QA must use unchanged3sTOR/4s warning, public view ownership/readback and actual warning pixels in both decoded views, including clear/cleanup. Preserve matched source/dependency provenance; independently reuse prior passes, no whole suite. Capture qualification must identify actual target and adequate coverage; do not treat wrong pixels, flags or sparse screenshots as delivery proof. Separate Meta requirements/unexecuted Task7 gates remain documented, not waived.

## Primary references

- [NVIDIA UiContainer1.0.2 API](https://docs.omniverse.nvidia.com/kit/docs/omni.kit.scene_view.xr_utils/1.0.2/omni.kit.scene_view.xr_utils/omni.kit.scene_view.xr_utils.UiContainer.html): widget-class construction, visibility toggling and repeated-construction lifecycle limitation.
- [NVIDIA XR utils overview](https://docs.omniverse.nvidia.com/kit/docs/omni.kit.scene_view.xr_utils/1.0.2/Overview.html): 3D widget/XR-layer distinction; no ordinary Window auto-binding claim.
- [NVIDIA XR scene-view documentation](https://docs.omniverse.nvidia.com/kit/docs/omni.kit.scene_view.xr/latest/Overview.html): current documented version1.0.4; overview alone does not establish compatibility/implementation.

BLOCKED_TECHNICAL_UNCERTAINTY on exact supported native widget renderer/dependency ownership contract; RECOMMEND_DESIGN_REVIEW for the finite acquisition prerequisite and architecture above. No speculative code or runtime repair. Root approves exact final source scope after the prerequisite; no automatic16.
