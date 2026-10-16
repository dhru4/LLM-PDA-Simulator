# Cycle11 concrete correction after complete native settings probe

RECOMMEND_DESIGN_REVIEW. Research has not edited production/tests or launched another native/browser process. Scope proposed exactly3 existing files: `app_exts/llmpda.xr.participant/llmpda_xr_participant/media.py`, adjacent `extension.py`, and `tests/test_xr_interface_composition.py`. Preserve other48 sources, frozen105 authority, participant copy, science, stages, factory, CSP/TLS/auth and both existing public status schemas.

## Evidence and cause limits

Read directly `implementation/repair_11/probe_v4/native/result.json`: all22 rows complete; error phase/name null; owned-prefix cleanup absent and fresh render true. All16 scalar clone rows match exact requested types/equality. At ordinal8 generic `[]` produces missing Item / `get()==None`; generic empty object does likewise. Typed `set_string_array([])` produces existing DICTIONARY, `get()=={}`,0 children/array length, accessibility false. Both nonempty string-array writers produce a list with2 children, accessible string array and equality true. Serializer returns object shapes, so it is not an empty-array discriminator and should not enter the production comparator.

Production generic-write + raw equality against `[]` is incompatible with this established installed binding contract. This is a demonstrated production contract defect; the exact first failing operand in historical QA10 remains unknown. Correct the defect without claiming it explains every QA10 or QA8 error. Owner reported a Save/Don't Save/Cancel close dialog and chose Don't Save: probe shutdown was owner-assisted, not unattended-shutdown acceptance. The22 binding rows remain usable observations.

Public typed writer ensures the addressed setting exists as DICTIONARY, clears prior children and adds the supplied string children (`ISettings1.h`:790–809; [NVIDIA public source](https://docs.omniverse.nvidia.com/kit/docs/carbonite/209.0.14/api/program_listing_file_carb_settings_detail_ISettings1.h.html)). The empty readback shape in this exact runtime is confirmed by the completed probe.

Installed XRCore token `XRTokens.h`:597 defines `profile/gui/layers`. Config line134 gives AR `[]`, line155 gives VR `[controllers,tooltips]`; public vendor VR test helper line65 uses `[]` for a profile without GUI and line73 uses those two names for UI. This establishes the string-layer collection/empty-clear intent. The exact C++ consumer implementation is not supplied in the searched Python/header scope; no claim is made that all rendered native GUI absence has been tested. Public Python XRUsdLayerManager documents GUI disable invalidates its layers; do not call that manager/private attributes or dispatch events as a workaround. Fresh native verification must observe the requested profile and lack of unwanted native GUI.

## Smallest production design

Keep the resolved trusted setting paths and all scalar comparisons/writes unchanged. During plan construction identify the single gui/layers path from the existing trusted key/token; never suffix-match arbitrary paths or normalize any other setting. Acquire/inject the public `carb.dictionary` interface for that path only. `extension.py` can supply it as an explicit keyword dependency; focused tests supply a faithful Item/dictionary adapter. No private vendor access.

For gui/layers only, a private snapshot consists of semantic tag plus exact copied string entries: `missing`, `empty_dictionary`, or `string_array`. Read it using `get`, `get_settings_dictionary` (test `is None`, release borrowed reference), public item type, child count, array length and string-array accessibility. Require:

- `missing`: both readback and Item are None; any inconsistent combination fails.
- `empty_dictionary`: Item type DICTIONARY,0 children,0 array length, and exact empty Python dict readback. This is the proved installed result of explicit typed zero-length write, not a claim that empty Items carry a uniquely distinguishable array type.
- `string_array`: DICTIONARY, positive child count==array length, accessible-as-STRING-array true, readback exact list/tuple of that count and each entry exact str. Only this one collection may accept either documented tuple or installed list representation; preserve entries exactly. Private bounds64 entries and256 UTF8 bytes per entry,16KiB aggregate; unexpected/malformed/scalar/mixed/nested/oversize settings fail closed before writing that path. No values leave native memory.

Snapshot prior gui/layers before its mutation. Use `settings.set_string_array(resolved_gui_path,[])`; never the generic empty writer. Mark ownership before the write so partial-write exceptions still receive cleanup. Read back an **existing** `empty_dictionary` fingerprint; missing/None, nonempty, scalar or malformed values fail, even though all might be loosely described as empty. The owned fingerprint is captured from the verified typed-write result. Coherence checks compare that same contract-specific fingerprint, while all other settings retain existing strict checks.

On cleanup, restore gui/layers only if its current fingerprint equals the verified owned fingerprint. Missing, malformed or nonempty foreign state is preserved, never overwritten. Restore prior `missing` with public destroy_item and verify both reads absent; restore prior empty dictionary with explicit typed empty writer and matching empty fingerprint; restore nonempty prior entries with typed string-array writer and exact matching semantic fingerprint. Do not use generic empty `{}` or `[]` for restoration. A foreign rewrite to the identical effective empty fingerprint is indistinguishable from no semantic change, as identical-value writes already are for scalar ownership; do not claim writer identity detection. No broad None/{} normalization, cast-based scalar checks, global setter wrapper, serializer inference, profile retries or fallback.

If snapshot inspection fails after a foreign mutation, preserve it and retain truthful cleanup failure/ownership evidence; do not destroy an unknown tree. Keep ownership admission/guard retention until the existing stop result succeeds. Cancellation and restore exceptions remain failures.

## Separate bounded failure details

Existing six-field `status()` and five-field `diagnostics()` remain exact. Add separate native-only copied `failure_details()` and public `get_media_failure_details()` (None when unavailable), with exact fixed fields:

`setting_ordinal`, `setting_operation`, `requested_type`, `observed_type`, `item_type`, `child_count`, `array_length`, `cleanup_phase`, `cleanup_restore_ordinal`, `cleanup_error_name`.

Ordinals int1..17/null (bool rejected); operation `snapshot/write/readback/coherence/restore`/null; types `none/bool/int/float/str/list/tuple/dict/other`/null; item type `MISSING/BOOL/INT/FLOAT/STRING/DICTIONARY/COUNT/OTHER`/null; counts int0..65/null; cleanup phase `disable_request/inactive_wait/anchor_detach/setting_restore/render_barrier/inactive_recheck`/null; error name `TimeoutError/CancelledError/ValueError/RuntimeError/Other`/null. Unknown exception classes map to Other without text. First primary setting failure is latched before stop and never replaced by cleanup; record the cleanup failure phase separately. Do not export paths, strings, values, raw settings, exception messages/stacks or world/session state. Preserve public accessor validation/fresh-copy behavior. Instrumentation cannot determine admission or suppress errors.

Keep cleanup5s render deadline unchanged: approximately8.67s scene-open render timing is not proof of cleanup timeout. The next actual failed cleanup must identify its phase/name. No extra uncounted native probe or QA attempt is included in this approval request.

## Focused test delta and fresh QA

Existing composition test adapter must faithfully model generic empty writes missing, typed empty writes existing empty DICTIONARY, and nonempty array readback. Proposed exact cases in that same module:

- `test_gui_layers_typed_empty_readback_preserves_scalar_checks`
- `test_gui_layers_missing_readback_is_not_owned_empty`
- `test_gui_layers_restores_missing_empty_and_nonempty_snapshots`
- `test_gui_layers_preserves_foreign_missing_nonempty_and_malformed_values`
- `test_gui_layers_rejects_mixed_scalar_and_oversize_snapshot`
- `test_gui_layers_failed_write_and_restore_keep_truthful_ownership`
- `test_media_failure_details_latches_primary_and_separates_cleanup`
- `test_media_failure_details_accessor_is_bounded_copied_and_unavailable`

Include cancellation/timeout at each applicable cleanup phase, unchanged5s real barrier requirement, same-value empty fingerprint caveat, no duplicate stop callback, and unchanged scalar mismatch rejection in those tests. Existing frozen cases and all105 obligations remain unweakened.

After Root approval and Implementation, rerun deterministic gate and independent required QA. Native must freshly record gui/layers Item/readback shape,17 setting admission, exact cloudxr-webrtc/profile health, cleanup/restore and any finite failure details. Then actual authenticated frontend signaling/upstream101 and decoded cockpit/highway in both views, participant flow and separate installed Meta native validation remain required. QA8 signaling is not closed by settings repair. Any new independent error follows the owner's report-plan-stop instruction; no automatic cycle12.
