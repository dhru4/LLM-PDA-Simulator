# Cycle11 settings contract investigation — proposed isolated probe

Disposition: RECOMMEND_DESIGN_REVIEW for the single diagnostic below. NOT_EXECUTED; no production repair is yet selected. This is the same authorized cycle11, not QA or a further acceptance attempt.

QA10 proves `settings_write/settings_readback` after strict scene admission, and separately `cleanup_failed=true`. It does not identify the failed plan ordinal/type or the cleanup branch. The first seven scalar writes are not excluded by that evidence. QA8 signaling failure remains open; zero host attempts in QA10 provide no signaling conclusion.

## Supported contract and precise candidate

Installed public `DictionaryBindingsPython.h` lines68–96 uses a tuple for nonempty scalar arrays, and a dictionary when array length is zero. Its generic sequence writer lines175–199 creates a dictionary, deletes children and writes one child per sequence entry. For an empty list the loop has no iterations. Consequently the production raw Python equality check against `[]` has a concrete static incompatibility candidate at trusted plan ordinal8 (`gui/layers`, the only planned container). This is not proof that ordinal8 was the first historical failure.

Public `ISettings.set_string_array` exists (installed `_settings.pyi`:261). It does not make generic `get()` equality against a list reliable. Installed `IDictionary1.h`:648–678 states that an empty dictionary is not accessible as an array and reports length0. Python provides `get_item_type`, `get_array_length`, `get_item_child_count`, `is_accessible_as_array_of`; it does not expose a unique `is_array` predicate. DICTIONARY + length0 is insufficient to distinguish an empty array from an empty object. Do not accept arbitrary `{}`/None as `[]`, globally normalize containers, or replace strict scalar type checks with casting getters.

Public JSON serializer is optional: `carb.dictionary.get_json_serializer()` and `create_string_buffer_from_dictionary(item, ser_options=0)` (`_dictionary.pyi`:217,392). The proposed probe records only the JSON shape to determine whether it distinguishes typed empty arrays. No representation/restore repair should be selected before this observation. Borrowed `Item` existence must use `is None`; empty Items have false truthiness.

[NVIDIA setting getter example](https://docs.omniverse.nvidia.com/dev-guide/latest/programmer_ref/settings/get-setting-value.html) identifies array return values as tuples. [Public ISettings reference](https://docs.omniverse.nvidia.com/kit/docs/kit-manual/latest/carb.settings/carb.settings.ISettings.html) documents typed writers. The installed stub's generic getter list wording conflicts with the installed converter/example; the exact installed source receipts in `observations.json` take precedence for this version-specific investigation.

## Exact one-process recipe for Root approval

Freeze `settings-contract-probe.py`, this plan, observations, existing51-source checkpoint and launcher recipe before execution. Research has only prepared the script; Implementation may launch only after Root approval.

Use existing `D:/ov/kit-app-template-llmpda-1103/_build/windows-x86_64/release/kit/kit.exe` and existing accepted `D:/ov/LLM-PDA-Simulator/apps/kit1103/llmpda.sim.xr.kit`. That Kit process runs its embedded Python; the bundled Codex Python may supervise it but cannot substitute for Carb bindings.

Exact argument vector:

```text
kit.exe
D:/ov/LLM-PDA-Simulator/apps/kit1103/llmpda.sim.xr.kit
--ext-folder D:/ov/kit-app-template-llmpda-1103/_build/windows-x86_64/release/exts
--ext-folder D:/ov/kit-app-template-llmpda-1103/_build/windows-x86_64/release/extscache
--ext-folder D:/ov/LLM-PDA-Simulator/apps/kit1103
--portable-root D:/ov/LLM-PDA-Simulator/logs/xr-task7-repair11-settings-probe/portable
--/log/file=D:/ov/LLM-PDA-Simulator/docs/qa/evidence/TASK-0032/research/repair_11/probe/kit.log
--exec D:/ov/LLM-PDA-Simulator/docs/qa/evidence/TASK-0032/research/repair_11/settings-contract-probe.py
```

Fresh task-owned portable root isolates app-generated user data; do not reuse/prepare the accepted Task3 profile. No participant/simulator extension enable arguments or app_exts path, no XR settings override, no scene open/save/close, no native XR instance/session request, no network/browser/service or credentials. Existing app startup may create its ordinary empty stage; the probe does not request any scene operation. Verify public XRCore inactive and vr/ar profile enabled flags not true before writes; abort if either custom simulator/participant extension is active. Remove inherited Task7 control/interface config environment entries in the child only, without logging values; do not override Meta/OpenXR runtime or other global environment.

The fixed checked-absent non-XR/non-persistent prefix is `/exts/llmpda.xr.participant/repair11SettingsContractProbe`. Both generic get and public get_settings_dictionary must return None before mutation. If preexisting, abort and leave it untouched. Clone the17 current planned values into17 independent children, then5 additional controls: generic empty object, generic empty array, generic nonempty string array, typed empty string array, typed nonempty string array. There are exactly22 rows; no real XR setting path is written or supplied by network input.

Each row contains only fixed case name, requested/observed type enums, bounded lengths, Python equality, item-type enum, array/child counts, accessible-as-string-array boolean and JSON shape enum. Scalar items are not submitted to the dictionary serializer. Serializer text is at most4096 UTF8 bytes and is discarded after parsing; no values, setting contents, exception message/stack or serialized buffers enter evidence. Work deadline10s;22 rows; receipt at most32768 bytes. Existing result.json prevents a second run from overwriting the first receipt.

Release borrowed Items, then destroy only that prefix if this run checked it absent and acquired it. Prove both generic and dictionary reads return None afterward. A fresh same-public-context2-frame render event is awaited before post_quit, with30s deadline and stage identity check; this does not mutate the stage or prove all vendor tasks drained. Failure produces nonzero exit and preserved evidence, not a retry.

Supervisor total process deadline240s, exactly one launch, hidden background process. Record executable, argument vector, PID + creation time + executable identity, direct owned child identities and natural exit. On deadline/failure clean only positively identified owned identities; PID reuse is excluded. Preserve stdout/stderr/raw Kit log, result, launch/cleanup receipts and all51 source/runtime-selection hashes before/after. No cleanup of unrelated processes. Seal every resulting artifact. Any independent startup/render/probe error goes to Root with a proposed plan and stops; no automatic second probe.

## Native failure observability proposal (not implemented)

The isolated probe can establish the binding contract without XR, but cannot retroactively identify QA10's operand or cleanup error. If Root requires the next native attempt to capture these directly, add a separate copied local public failure-details accessor; keep existing six-field status and five-field diagnostics exact.

Latch first failed setting ordinal1..17, requested/observed exact Python-type enums, lengths capped65, item-type enum and equality boolean/null before any cleanup. Never return path/value or exception text. Record cleanup independently with a finite phase (`inactive_wait`, `anchor_detach`, `setting_restore`, `render_barrier`, `inactive_recheck`, null), restore ordinal1..17/null and sanitized error-name enum (`TimeoutError`, `CancelledError`, `ValueError`, `RuntimeError`, `Other`, null). First primary failure is never overwritten. Setting details must describe observed failed operations, not infer them from final restored status. Instrumentation must not alter admission, comparisons, ownership or cleanup.

Potential production scope only after separate Root approval: `media.py`, existing `extension.py` accessor, and `tests/test_xr_interface_composition.py`. Focused cases: first-setting failure survives cleanup; cleanup phase independent; finite types/ordinals/redaction; copied accessor/unavailable; scalar mismatches still fail; foreign mutations still preserved. A truthful contract-specific typed empty-array comparator/restorer remains contingent on probe output. No timeout change is proposed: QA's approximately8.67s scene-render observation vs production5s cleanup deadline is a clue, not a recorded cleanup-timeout cause. A fresh failing branch must be recorded before changing that limit.

After an approved repair, frozen105 gate and independent full remaining QA remain required: fresh native readiness, actual authenticated signaling/upstream101, decoded both-eye cockpit/highway, IWER participant flow and separate installed Meta native checks. This probe proves none of those gates.
