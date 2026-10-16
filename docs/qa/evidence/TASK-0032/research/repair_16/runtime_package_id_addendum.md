# Cycle16 package-ID contract clarification

**RECOMMEND_DESIGN_REVIEW: QA-helper admission correction, no renderer/vendor/production change.** Preserve `package_admission_design.md` and all prior failed receipts. No runtime/helper edit by Research.

## Established operand and contract

`qa_cycle_16/browser_run/native_package_admission.json` now retains the exact failure: enabled ID `omni.kit.scene_view.xr-1.0.4` passes; check2 expects registry ID `omni.kit.scene_view.xr-1.0.4+00c488ae.wx64.r.cp312`, while the live public `package/packageId` is `omni.kit.scene_view.xr-1.0.4+wx64.r.cp312`. Check2 stops before live path/file/peer checks; none of those later comparisons is proved by this run.

The byte-exact original archive's `config/extension.gen.toml:2–9` declares release, cp312, windows-x86_64; **package.target.kitHash is absent**. Published Kit version/build metadata includes110.3 and00c488ae at10–14. Registry metadata separately includes `package.target.kitHash=["00c488ae"]` and the full registry package ID.

Installed public distributed source `kit/extscore/omni.kit.registry.nucleus/omni/kit/registry/nucleus/registry_provider.py:735–741` explains this difference: normal registry installation adds index metadata, including kitHash, into the installed `extension.gen.toml`; kitHash is deliberately absent from the original archive. Lines766 onward read selected index keys and write changed values. The registry index-key list includes `package/target/kitHash` at79. The authorized **manual byte-exact extraction** does not perform that registry installation augmentation. No registry injection/write is proposed now.

NVIDIA's [package-ID and target documentation](https://docs.omniverse.nvidia.com/kit/docs/kit-manual/110.0.0/guide/extensions_advanced.html#extension-package-id) defines build metadata from package.target; its publishing section describes platform/config/Python/optional Kit-hash target composition. Installed `kernel/py/omni/ext/_impl/__init__.py:266–269` uses the live `package/packageId` for public packing. The captured live result is consistent with original target metadata. This is a specific verified distinction, not a permissive ID-normalization rule.

## Smallest exact helper update

New versioned recipe keeps two frozen literals:

- `registry_id`: `omni.kit.scene_view.xr-1.0.4+00c488ae.wx64.r.cp312`
- `runtime_id`: `omni.kit.scene_view.xr-1.0.4+wx64.r.cp312`

Compare the live public field to **exact runtime_id**. Keep full registry_id for exact registry metadata/archive acquisition and isolated folder provenance. Do not mutate the existing historical `package_manifest.json`, strip strings, accept aliases or derive the expected value from live output. Freeze both expected IDs from the independent pinned metadata/config receipt.

Retain strict42-file hashes, exact original extension.toml/extension.gen.toml, exact package path, archive SHA `c9e8e498e50e230a7de00ecdc724f30085ebdbaefaf18a67e59cbe956d5d8445`, registry metadata SHA `6a7c843bb5a3a3d6d29c94b320cd6fa1609569d10e72ce49dff8942aced5f05f`, and all seven peers' existing IDs/paths/config hashes unchanged. Explicitly verify original release/platform/Python fields and absent target.kitHash; published110.3/00c488ae metadata remains file-pinned. Existing `validate_live_runtime` independently enforces actual live Kit version/hash and Windows/Python ABI; runtime_id's absence of kitHash must never replace those guards. No peer relaxation or wider compatible-version range.

Scope only new versions of the admitted package helper/recipe/tests. Add focused cases `test_manual_archive_runtime_id_is_exact_target_id`, `test_registry_archive_id_and_kit_abi_pins_remain_independent`, and `test_wrong_runtime_target_or_modified_generated_config_rejected`; preserve prior seven admission cases. Named path/file/peer checks must still run after the corrected exact ID check, before the unchanged observer. Profile drift handling, bounds, failure-only supervisor cleanup and independent fresh native requirements remain as previously approved. Package admission is not warning pixel proof or auditory output proof.

Source54 checkpoint stays `db88bfcd967d2302438a14ccfe97e87563c7824ca39063a15fd05fff09d27c60`; no science, Condition, audio, tactile, browser, renderer or control contract change. Root owns this QA-only unblock and remaining warning/Task7 admission.
