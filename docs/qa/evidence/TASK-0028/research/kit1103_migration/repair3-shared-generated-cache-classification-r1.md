# Narrow repair3 shared generated-cache classification

Read-only UNKNOWN classification, same final repair3/3. No new launch, code repair, settings/metadata rewrite, scope waiver or acceptance verdict. Evidence is current QA smoke20261003T205252614481Z-df960a199ff04880b6c0e0fbf2e13516.

## Actual identity and change

`shared_generated_identity.json` resolves the old-profile logical `.../Kit/llmpda.sim/0.1/exts/3/omni.kit.uiapp-0.0.0+00c488ae/config/extension.gen.toml` through a directory reparse/junction to **`C:/Users/Dhru/AppData/Local/ov/data/exts/v2/omni.kit.uiapp-9c47f1d908b37db2/config/extension.gen.toml`**. It is not the old user's configuration file, a kernel builtin or one of214 precached packages. Windows is_symlinkFalse does not negate the recorded canonical junction target. Exact diff changes only the positions of kitHash values698af100 and00c488ae; both remain present. Before raw hash1698ffa59ce3e89cef447b29d43fe6ecc1fdcd62e1f57c80e5fa8cfbf6f65618 is preserved in QA snapshot. Both desktop and XR user.config.json bytes match their prior snapshots.

## Installed public generator contract

Pinned110.3 public `kit/extscore/omni.kit.registry.nucleus/omni/kit/registry/nucleus/registry_provider.py:735–779` explains generated metadata is written on each installation so a content-addressed package can be reused by multiple kernel versions. The target-list branch at765–767 computes `list(set(new + existing))`;773–779 compares lists and rewrites the generated TOML if their sequence differs. This implementation does not preserve list order. Read-only source SHA0781ef1152baa45fcbebb97266e981b97e1f5991a8cf9ef7ea151dab1b19e318.

Its public vendor test `tests/test_registry_e2e.py:650–689`, test_reuse_same_package_for_different_targets, publishes/installs two Kit hashes and asserts one cached package generated file includes both hashes. It does not assert order. Registry content hashing `registry_provider.py:285–287` explicitly excludes extension.gen.toml. The [official extension target contract](https://docs.omniverse.nvidia.com/kit/docs/kit-manual/107.2.0/guide/extensions_advanced.html#package-target) treats kitHash as allowed environment matching values. For this exact observed pair, admitted membership is unchanged; it is not evidence of a changed executable or dropped old compatibility target. Do not generalize this to arbitrary metadata/content changes, raw hash equality or native scientific equivalence.

## Actual uiapp runtime provenance

Current kit_run.log1578–1607 records official kit/prod/sdk pull of `omni.kit.uiapp-0.0.0+00c488ae` into the NEW portable profile, linking to the canonical shared content-cache package above. Log2461–2463 records its actual startup triggered by unchanged llm_pda.simulator0.8.0. Previous repair2 log records the same+00c488ae runtime startup through the old shared-profile installation; provenance changed profile path, not the recorded uiapp ID.

Existing cached SDK index metadata for both `omni.kit.uiapp-0.0.0+698af100` and+00c488ae points to identical archive `https://d4i3qtqj3r0z5.cloudfront.net/omni.kit.uiapp-9c47f1d908b37db2.zip`, with individual matching kitHash targets. Public extension.toml declares an empty dependency bundle requiring renderer.core/mainwindow/uiaudio; no Python or native module is declared there. The published build label is metadata, not a claim that an old kernel executable loaded. No new archive acquisition occurred in Research.

The214-package receipt is a precache graph for the migration app pair, not a complete actual enabled graph for the subsequently enabled project scientist extension. It omits this actual runtime dependency; runtime provenance must record this supplemental uiapp identity, canonical path, manifest/generated hashes and target membership. Do not claim complete graph equality by merely iterating214 IDs. This observation does not authorize another resolver/package/config rewrite or an unreviewed dependency/version substitution.

## Scope recommendation

Frozen repair3 design expressly acknowledges global content-cache reuse but also says preserve old runtime/profile bytes; Root captured23 literal shared-profile paths, including this generated file, before the run. The raw mismatch is real. Although the canonical file is generated shared-cache metadata rather than user settings, current broad raw-path protection does not explicitly exclude it. Research cannot retroactively declare the exact byte assertionPASS, label it solely a probe fault or weaken the approved scope.

Recommend **BLOCKED_NEEDS_RESEARCHER_DECISION for this narrow preservation ambiguity**, if Root cannot establish an existing explicit authority distinction. The smallest decision is whether this single canonical public-generated target metadata permutation, retaining both supported hash values and all other content, is within the already disclosed shared-cache lifecycle scope while preserving user/source/runtime payloads. Preserve raw before/after/diff and prior failed assertion regardless. Do not add a blanket generated-file exception or restore vendor metadata. No scientific/profile-setting regression is established by this observation; broader full baseline, source and native cleanup evidence remain pending, and QA independently determines the final verdict under the clarified authority.
