# Repair3 Pre-QA rework: exact native registry junction admission

RECOMMEND_DESIGN_REVIEW. Same cycle3/3; PRE_QA_NOT_READY, no new native acceptance run/finalQAFAIL/cycle. Research read-only implementation/API investigation; no code, profile, vendor/cache or native edits. Root must approve/freeze the exact correction before Implementation. Metadata QA owner approval and all ancestor authority/history stay unchanged.

## Concrete lifecycle defect and supported link

`tools/launch_kit1103.py:104/118` rejects every descendant reparse path. The genuine desktop smoke created the official uiapp directory junction inside the task-owned portable profile; repeated build_command/dry-run then fails before launch. The two readiness ERRORs are XR3-1103-TEST-PASS-3 and XR3-R3-TEST-PASS-1. Deleting the profile, suppressing autoload or dropping the guard would conceal this project-owned lifecycle incompatibility.

Pinned public registry `kit/extscore/omni.kit.registry.nucleus/omni/kit/registry/nucleus/cache.py:134–156` installs packages by `omni.ext.create_link(ext_path, exts_cache_path)` when configured for links. Public config extension.toml:46 sets cacheCreateLinksTrue; [public create_link API](https://docs.omniverse.nvidia.com/kit/docs/kit-manual/latest/omni.ext/omni.ext.create_link.html) documents this mechanism. Actual smoke log1578–1607 recorded uiapp+00c488ae installation/link into the NEW portable desktop cache,2461 actual startup. This is a supported registry action, not a scientific source/edit-target operation.

Permit ONLY these two relative directory entries beneath the unchanged pinned PORTABLE_ROOT:

- `data/Kit/llmpda.sim/0.1/exts/3/omni.kit.uiapp-0.0.0+00c488ae`
- `data/Kit/llmpda.sim.xr/0.1/exts/3/omni.kit.uiapp-0.0.0+00c488ae`

Both must resolve to exact physical `C:/Users/Dhru/AppData/Local/ov/data/exts/v2/omni.kit.uiapp-9c47f1d908b37db2`. The desktop entry is observed; the XR counterpart is the same documented app-cache installation location for its distinct app name, not a claim that an XR installation already occurred. Each may be absent. A present plain copied directory at either path must satisfy the same payload policy; this does not authorize a user-supplied unverified copy. Unknown package/link or another version/target fails closed. No generic cache-directory reparse exception, even for another214 package, is proposed.

Official cached metadata `C:/Users/Dhru/AppData/Local/ov/data/exts/v2/index/0cf3dc4c/packages/omni.kit.uiapp.json` SHA176a34f49d475c6dcc01e0ce06dd5101199277d71c65593bd7f06b69d915ae33 declares+00c488ae with matching target and archive `https://d4i3qtqj3r0z5.cloudfront.net/omni.kit.uiapp-9c47f1d908b37db2.zip`. Exact normal manifest has core order-500/reloadableFalse and dependency bundle renderer.core/mainwindow/uiaudio, with no native/Python module. Supplemental runtime identity stays separate from214 precache graph; no new version/solver/install is needed.

## Complete currently installed payload pin

Read-only inventory found exactly three regular files, physical package/config/PACKAGE-LICENSES directories without reparse attributes:

| Relative file | Bytes | SHA256 |
|---|---:|---|
| config/extension.toml |396|e8444ee912e55db313e8cdfa80b541bc13cbf28c26ada6a72e095b1c212b4131|
| config/extension.gen.toml |378|49d0c63ec1f2e30a4a39f2a2fde3f4263c56e1ae8610f3f4248c826acbeaff2f|
| PACKAGE-LICENSES/omni.kit.uiapp-LICENSE.md |418|413b0035da9b36b6a6bd28bd9c4e9c999a94b9dde31d149631ebd45f0c25513b|

Generated file may have ONLY the already owner-approved alternate raw SHA1698ffa59ce3e89cef447b29d43fe6ecc1fdcd62e1f57c80e5fa8cfbf6f65618, with identical378byte length. These two variants differ only in order of the two Kit hash entries; do not introduce semantic wildcard acceptance, additional admitted hashes, arbitrary generated-file changes or license exclusions. Non-generated files are current installed-byte evidence, not missing historical payload proof or publisher archive-signature proof; previous baseline hashes where absent remain NOT_CAPTURED. Pin this current supplemental package before changes and retain raw logs/metadata/source provenance.

## Exact validation algorithm

Keep current absolute pinned-root/ancestor/no-reparse/resolve equality and exact ownership marker checks. Do not move the marker or change its bytes/resolution receipt. Verify marker and all root/ancestor checks BEFORE inspecting descendants. No alternate profile root or reparse exception for root, parent, marker, data/Kit/app/0.1/exts/3 containers.

Replace blind rglob rejection with explicit no-follow directory traversal: inspect each entry via lstat before deciding to descend. Non-approved reparse entries fail immediately; never descend through a junction merely because is_symlinkFalse or is_dirTrue. Approved entries require the Windows directory-junction/mount-point reparse type, rejecting symbolic links/unknown tags/broken target. Use documented [Python3.12 stat/file-attribute results](https://docs.python.org/3.12/library/stat.html) and st_reparse_tag; missing/unsupported type information fails closed rather than guessing. An exact ordinary copied directory at the approved entry can pass only after the identical package validation. Non-link regular profile data/log/cache files retain ordinary ownership checks; no script executes from validation.

Resolve an admitted junction and require exact expected physical target, not any path under globalcache. Check physical target and its ancestors through the literal v2 cache root for reparse redirection; require its canonical identity equal the pinned literal target. Separately traverse the three-file package without following links, rejecting nested/file reparses, additional/missing files or directories other than config/PACKAGE-LICENSES, invalid manifest/dependency/target, wrong hashes/sizes or altered license. Do not traverse the rest of global cache or consult private vendor registries. Recheck junction identity/target after payload read and at actual launch admission to detect ordinary changes; report failure on mismatch. This is bounded admission/TOCTOU detection, not an OS-level exclusive filesystem lock or guarantee against a hostile concurrent writer.

Use an independently reviewed supplemental package object inside existing application_provenance.json, protected by launcher pin and Root frozen expected digest. A caller must not pass an arbitrary allowlist/dictionary or derive trusted payload hashes from current files. validate_profile/prepare_profile use only the verified pinned policy; dry-run remains read-only with no directory/marker creation, settings writes, native load, resolver or process. Actual launch uses the same validation before Popen. Existing childHubdisabled, portable argv, Meta runtime selection, nineteen XR settings and source/anchor safeguards stay unchanged.

Return/record detached link admission facts for the dry-run/launch receipt: allowed relative entry, physical target, link type, exact manifest/generated/license hashes and absent versus present mode. No user content or unrelated cache inventory. Runtime QA should correlate actual enabled uiapp public ID/path/metadata and any native new profile installs. Unexpected links/new packages must stop for Root review, not autoadd to policy.

## Exact file/test scope and route

Four existing migration files only: `tools/launch_kit1103.py` (bounded validator/pinned receipt hash), `apps/kit1103/application_provenance.json` (supplemental uiapp package policy,214 graph unchanged), `tests/test_kit1103_migration.py` (meaningful links tests/expected approved receipt pin), `docs/XR_META_SIMULATOR.md` (only exact link lifecycle/provenance). No app lock/version, Task3 adapter, scientific source, Task2, old profile, vendor package, settings, metadata QA authority/predicate or ownership marker change. Root records/reviews the exact delta and freezes successor/additive authority, preserving105/127/133/136 history and independently supplied digests. Do not trust a candidate-refreshed authority.

Retain all existing tests, particularly ordinary root/nested reparse rejection, marker/no-adoption and dry-run no creation. Add exact tests:

1. `test_profile_accepts_only_pinned_uiapp_registry_junctions`: absent/desktop/XR/both exact entries, repeat validate/prepare/build desktop/XR/dry-run, same marker/argv/child environment; both approved generated byte variants; real currently observed Windows junction plus fixture no-follow evidence; never require a native installation in unit tests.
2. `test_profile_registry_junction_tampering_fails_closed`: unknown/wrong version/path, alternate target/reparse parent/root/marker/nested target link/symlink or tagunknown/broken link, added/missing/altered manifest/generated/license/files, payload mismatch and traversal sentinels showing no descent into unapproved target. Failed admission never creates/deletes profile or Popen/loads modules.

Return to Implementation under PRE_QA_NOT_READY for this ordinary project lifecycle correction inside currentcycle3; no additional repair count. Root reruns frozen readiness and all required checks after reviewed edits. Only PRE_QA_READY allows independent acceptance resumption with new evidence/run, historical TEST_ERROR/raw mismatch retained. Full scientific/source/stereo/cleanup criteria remain unproven and unchanged; no claim that allowing the link establishes compatibility or makes earlier native errorsPASS.
