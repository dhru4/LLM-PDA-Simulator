# TASK-0028 repair2 — passive ISO writer diagnostic

Research-only proposal; **RECOMMEND_DESIGN_REVIEW** for one bounded unchanged-r2 evidence collection, not a production correction or acceptance run. Repair2/3 already counted; no new cycle. No Research launch, setting call/write, source edit, vendor patch or installation occurred. Original six-file scope/frozen105/authority and prior evidence remain unchanged.

## Established facts and source boundary

Repair1 acceptance `first_failure_excerpt.json` and signed `qa_report.md` establish that paused loaded root DriverCamera `exposure:iso=100` loses its authored default during system/OpenXR activation and stays valueless after disable. Root/edit target and authored transforms remain unchanged; disk is unchanged. R2 native three prevention flags were False and19 transient receipts passed. Exact writer remains unresolved; Meta session-ready/API identification is not stereo proof.

Installed NVIDIA schema1.0.2 at `C:/Users/Dhru/AppData/Local/ov/data/exts/v2/omni.usd.schema.render_settings.rtx-99759ae76963f0ac/` supplies these concrete leads:

- `usd/schema/render_settings/rtx/__init__.py:95–99` maps exposure:iso to `/rtx/post/tonemap/filmIso`. apply_rtx_schemas does not contain a Clear call: it skips authored attributes and sets values only when non-None. This is mapping evidence, not the observed writer.
- `config/extension.toml:54–70` declares carbSettings.ignoreSyncFalse, clearSamplesTrue, restoreFromMetadataFalse and hydra use/save USD attributesTrue. These controls are documented in the exact [schema1.0.2 settings](https://docs.omniverse.nvidia.com/kit/docs/omni.usd.schema.render_settings.rtx/1.0.2/SETTINGS.html). clearSamples describes time samples, so it cannot be assumed to preserve an authored default. ignoreSync describes deprecated global synchronization, without identifying the observed Clear writer.
- The installed Python helper at lines29–32 labels saveUsdAttributes debug-only/not officially supported, while published1.0.2 docs list it. [Kit110.3 release notes](https://docs.omniverse.nvidia.com/dev-guide/latest/release-notes/110_3.html) specifically add supported session routing. The current host is110.2. This mixed/versioned evidence does not authorize a110.2 source-prevention toggle, upgrade or baseline change. No toggle is proposed in this diagnostic.
- Installed full XR viewport UI `_copy_camera_properties_to_xr_camera`, source `omni.kit.xr.ui.window.viewport-109.0.0+698af100/.../xr_viewport_controller_component.py:489–550`, copies exposure to a separate XR camera under session-layer EditContext; it is not the enabled minimal adapter and contains no source Clear. Do not enable that UI or redesign cameras based on correlation.
- Public Python/header searches found no exact active ISO Clear writer. Native renderer synchronization remains possible, not proven. A Python stack may identify a Python caller; absence of that caller cannot name a native implementation.

## Exact passive APIs and ownership

- Register `Tf.Notice.Register(Usd.Notice.ObjectsChanged, callback, exact_loaded_stage)`. Public callback `(notice, sender_stage)` exposes GetResyncedPaths/GetChangedInfoOnlyPaths/GetChangedFields(Sdf.Path). Installed `omni.usd-1.16.0+698af100.wx64.r.cp312/omni/usd/_impl/watcher.py:124,133–136,145–146` uses this contract and `listener.Revoke()`. [OpenUSD ObjectsChanged](https://openusd.org/24.08/api/class_usd_notice_1_1_objects_changed.html) documents structural versus field change limitations. Use public notices only; no Tf global probe, private parser or patched Clear/Set function.
- Exact Carbonite API is **subscribe_to_node_change_events**, not subscribe_to_node_change. `kit/kernel/py/carb/settings/_settings.pyi:269–295`: `(path:str, callback(Item, ChangeEventType)) -> SubscriptionId`; release `unsubscribe_to_change_events(id)`. Installed `kit/kernel/py/omni/kit/app/_impl/__init__.py:108` corroborates registration. [public ISettings reference](https://docs.omniverse.nvidia.com/kit/docs/kit-manual/latest/carb.settings/carb.settings.ISettings.html) documents both lifetime operations. Subscribe to exactly `/rtx/post/tonemap/filmIso`; no tree-wide subscription.
- `traceback.extract_stack(limit=24)` records public Python frame filename/line/function, without locals, code instrumentation or native stack guessing. A traceback is observer provenance, not automatic proof of the writer.

## One run, fixed capture bounds

Root/QA must approve before launch. Use unchanged reviewed r2 candidate, same genuine launcher/default render/Eco/native runtime flags, existing Meta frontend, same paused source. No extra flags, config toggles, Meta input/recording or native image capture. Initial fresh preserved source must still contain authored ISO100.

After source loaded and before invoking production start once, on QA main update register one stage notice and one exact filmIso subscription. Check public API availability first; failure is diagnostic NOT_EXECUTED/TEST_ERROR, no fallback. Preserve existing QA observers separately. Snapshot the following **seven fixed raw settings**, with actual values/types, before production start, first ISO change/main-update observation, and after inactive cleanup:

1. `/rtx/post/tonemap/filmIso`
2. `/exts/omni.usd.schema.render_settings.rtx/carbSettings/ignoreSync`
3. `/exts/omni.usd.schema.render_settings.rtx/carbSettings/clearSamples`
4. `/exts/omni.usd.schema.render_settings.rtx/carbSettings/restoreFromMetadata`
5. `/app/hydra/renderSettings/saveUsdAttributes`
6. `/app/hydra/renderSettings/useUsdAttributes`
7. `/app/hydra/renderSettings/useFabricAttributes`

No raw renderer setting writes or getters that cast missing values. Native safety receipts/location evidence remain the existing19-control method, not alternate setters.

Filter the USD notice to exact `/World/WizardVehicle1/Vehicle/DriverCamera.exposure:iso` or a resynced ancestor covering it. Inspect at most64 paths per notice; mark truncated lists honestly. Store at most16 relevant notice records and16 filmIso events, with overflow count. Record notice path/changed fields (max16fields), UTC/monotonic time, callback thread identity and Python stack at delivery; bounded records only. No serialization, stage mutation, quit or await inside a notice/settings callback. Capture root/editor/spec values on the main update: original root identifier, actual edit target, Sdf root `GetAttributeAtPath` spec presence/default (`HasInfo('default')` and GetInfo only when present), composed public attribute value and source canonical serialization. Distinguish no authored default, absent spec and blocked/default values explicitly. Threaded callbacks append detached bounded records only; drain on main update.

Observe first actual ISO-default loss, then request ordinary candidate stop on the next main update. If no loss occurs, stop after at most50s from activation request. Do not wait for output/render proof. Changes may be sent after a native change block; notice timing is delivery time, not guaranteed mutation time. A native caller may leave only the awaiting observer/Python event dispatcher in the stack. Do not claim an exact native writer from that absence.

## Failure-preserving cleanup and decision

Preserve source FAIL/diff and original failure classification. Unlike the prior short-circuited collector, independently attempt every cleanup observation in finally and aggregate errors: ordinary disable, actual native inactive before restore, actual19 settings versus prior values/absence, candidate callbacks3→0/singleton released, source after disable (including ISO residue), stage close, public normal quit, natural exit code/owned child identity/endpoints, owner frontend/registry/protected hashes. No ISO/root repair, save, edit-target switch, layer locking, ignored assertion or killed-process PASS. Revoke the notice and unsubscribe exact settings ID in finally, including registration/activation failure; record diagnostic observers2→0 plus existing QA observer counts. If stop fails retain failure and original root/process safety procedure; no alternate cleanup mutation.

Useful outcomes: (a) exact exposed Python writer/call chain gives a source-supported narrow control proposal; (b) filmIso change + public schema mapping/native notice stack narrows the synchronization boundary but does not prove private writer or prevention; (c) no helpful stack still leaves a precise vendor/protected-decision boundary. Production prevention needs separate Research design/root approval/Implementation/fresh frozen105/independent QA within this repair2. No speculative ignoreSync/saveUsdAttributes/clearSamples patch, layer routing/locking or baseline upgrade is approved here.
