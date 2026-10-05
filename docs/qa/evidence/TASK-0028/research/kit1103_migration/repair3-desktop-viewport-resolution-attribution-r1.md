# Repair3 desktop viewport resolution attribution

Research-only delta, same repair3/3. No launch, production/test/vendor edit, settings write, or source restoration. Prior smoke failure remains preserved. Recommendation: `RECOMMEND_DESIGN_REVIEW` for the narrow QA observation below, under the owner's new direction that exact resolution is nonblocking while actual Meta output is investigated. This is not scientific or stereo acceptance.

## Actual evidence and scope

Run `qa_repair_3/acceptance/desktop_smoke/20261003T215224528093Z-bf696fde70cc46f5a1c1773e9c929842` failed `loaded_root_matches_disk_canonical`. `source_failure_opened_disk.diff` contains exactly one value delta: the root render-product `resolution` changes `(1378,720)` to `(949,577)`. The existing source relationship identifies `/Render/OmniverseKit/HydraTextures/omni_kit_widget_viewport_ViewportTexture_0`; saved `kit_run.log:5876–5877` independently identifies this exact product as RTX View0. Native evidence identity records desktop `saveUsdAttributes: true`, Kit110.3.0+feature.371399.00c488ae.gl. No captured public viewport dimensions exist in that failing probe; do not invent them from the root attribute. ISO authored100, ego/camera, on-disk source/closure, and stage-close were preserved according to the supplied narrow QA handoff. Physics did not run.

The earlier `qa_repair_2/kit1103_preparation/baseline_first_plan.md` desktop Tier2 explicitly required loaded-root/disk serialization equality. Task manifest AC6 also protects loaded source serialization; this historical assertion must not silently be described as having passed. The approved migration design deliberately retains desktop True/default authoring and restricts process-wide False/session routing to the XR app. The owner has now explicitly said resolution need not be perfect and wants actual output. Root should record this exact desktop diagnostic scope correction and retain the raw failed assertion. It supplies no exception for ISO, camera, ego, other render attributes, other products, disk writes, scientific behavior, or the XR loaded-source gate. Full scientific baseline validation remains outstanding.

## Primary installed source

Both installed package versions are `omni.kit.widget.viewport-110.0.0`, with different Kit targets:

- Old prefix: `D:/ov/kit-app-template/_build/windows-x86_64/release/extscache/omni.kit.widget.viewport-110.0.0+698af100`.
- New prefix: `D:/ov/kit-app-template-llmpda-1103/_build/windows-x86_64/release/extscache/omni.kit.widget.viewport-110.0.0+00c488ae`.

Relative public implementation `omni/kit/widget/viewport/api.py` is byte-identical, SHA256 `23fc9317020f42e17137ffaafeb9c74f410fbbcc4e4bfcbdacced997b3b493dd`. Lines281–311 declare public `resolution`, `resolution_scale`, `full_resolution`, `render_product_path`; lines529–531, when `fill_frame` is enabled and canvas dimensions are nonzero, assign `self.resolution = canvas_size`. `impl/texture.py` is also byte-identical, SHA256 `a530dcbe5fec892fb052a20b15be5cd4b1cb55fe710cdf2aff85ac2effa4035f`: lines112–131 normalize full resolution, scale it, and set the backing Hydra texture width/height. This establishes the unchanged public UI-sizing mechanism, not whole native renderer/physics equivalence.

New shipped `omni/kit/widget/viewport/tests/test_widget.py:579–605` tests UI-driven texture sizing: after enabling `fill_frame`, resolution equals the window frame's computed width/height. This is version-specific vendor evidence that fixed disk pixel dimensions are not a universal viewport invariant. Source does not expose the exact native writer stack that authored this run's USD resolution; correlation must remain explicit.

Public primary documentation corroborates automatic texture resolution sizing and getters:

- [Viewport API](https://docs.omniverse.nvidia.com/kit/docs/omni.kit.viewport.docs/109.0.0/viewport_api.html): fill_frame follows parent UI size, resolution returns rendered texture dimensions.
- [ViewportAPI public properties](https://docs.omniverse.nvidia.com/kit/docs/omni.kit.widget.viewport/latest/omni.kit.widget.viewport/omni.kit.widget.viewport.ViewportAPI.html): render_product_path identifies the viewport's UsdRender.Product; full_resolution excludes scaling.

## Narrow QA-owned read-only observation

Installed new public utility module `D:/ov/kit-app-template-llmpda-1103/_build/windows-x86_64/release/extscache/omni.kit.viewport.utility-2.1.0+00c488ae/omni/kit/viewport/utility/__init__.py:157–175` exposes `get_active_viewport_window(window_name=None, usd_context_name='')` and `get_active_viewport(usd_context_name='')`. In the existing paused desktop stage, record the public viewport's `render_product_path`, `resolution`, `full_resolution`, `resolution_scale`, `fill_frame`, and public USD context/stage identity. Read the corresponding stage `UsdRender.Product` resolution, and the exact root Sdf resolution spec. No setters, resize requests, session/edit-target changes, or saving.

Admit a desktop diagnostic sizing delta only if the live viewport's product path is exactly `/Render/OmniverseKit/HydraTextures/omni_kit_widget_viewport_ViewportTexture_0`, same stage/context, two finite positive integer resolution components equal the composed/root product value, and a structural comparison finds **only that property's default value** different from the frozen disk representation. Keep old/new dimensions in evidence; preserve property presence/type/metadata, product relationship and every other authored opinion. Missing viewport, mismatched path/dimensions/context, additional differences, or new disk writes remain explicit failure/unresolved evidence. Do not mask `/Render` generally or normalize the source file.

During/after desktop smoke compare against the actual opened paused snapshot as well as retaining the exact disk delta record; continue exact source disk/closure, authored ISO100, ego/camera/edit-target, callback/native/process cleanup checks. XR process startup remains exactFalse/session routing and its existing loaded source serialization comparisons remain exact. Visible Meta stereo, head isolation/driver-follow and all scientific regression are still unexecuted acceptance obligations.
