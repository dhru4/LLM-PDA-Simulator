# TASK-0028: staged110.3 migration design r1

RECOMMEND_DESIGN_REVIEW for acquisition-only phaseA. PhaseB production correction remains conditional on the acquired SDK's exact public routing contract. This resumes repair2/3, not a new dispatch/counter. Preserve every previous signed failure and original105 read-only anchor.

## Mechanism and compatibility

Use the separate pinned official App Template checkout described in phase-a-acquisition-plan.md. Existing110.2 runtime/modified template and original app source/locks remain unchanged and available for rollback. Public main uses a feature SDK; its README explicitly describes feature builds as testing/prototyping and points stable production development to NGC. Treat this as the same development branch family as the existing feature baseline, not a validated production release. No release/tag/merge/manual-acceptance claim follows acquisition.

Official `.skills/kit-upgrade` describes same-major110.x updates: align the target's actual toolchain, refresh kernel links, rebuild and regenerate locks; skip unrelated major-version API rewrites/dependency purges. Target declared tooling differs from current: repo_man2.9.3 unchanged; repo_build1.34.3->1.30.0, repo_kit_tools1.21.2->1.21.4, repo_test2.50.3->2.49.2, repo_package6.5.2->6.4.1, repo_kit_template2.4.1 unchanged, repo_usd5.0.36->5.0.33; core/sample templates110.2.0+feature.11994.96415c1d.gl->110.3.0+feature.12133.1380fa20.gl. Preserve target official pins, including numerically lower tooling; do not manually substitute old binaries.

Read-only host inventory: Windows11Home10.0.26200/x64; RTX3070 driver32.0.15.9186 (NVIDIA591.86), plus IntelUHD770. Current official Kit minimum lists Windows11/16GB/RTX3070; Ampere RTX rendering is supported with feature limitations. This is not a Meta+Spatial certified-stack claim. Compare the acquired110.3 driver-requirements.json and actual renderer-selected GPU/backend; no driver-verification bypass or GPU/global driver change. Python/ABI/CUDA/Carbonite/OpenUSD exact target build versions are pending SDK receipt, not assumed from110.x nomenclature. Project-owned adapter/helper is Python-only; do not compile or reuse arbitrary110.2 native extensions under110.3.

Official110.3 release notes identify OpenUSD25.11 package updates and multiple PhysX/FSD/renderer changes. Same application/scientific source is not proof of identical native dynamics; fully revalidate behavior and expose all binary version differences.

Keep Meta executable207.0.0.18.123/runtime207.0.0/OpenXRAPI1.1.53, runtime manifest/DLL and official metavr1.8.0.17.10 fixed, owner frontend PID3308 preserved. Do not silently update Meta, OpenXR loader/runtime, CLI, Task2 packages or existing cache links. Resolve110.3 Kit/XR dependencies through official matching registries, recording every version/hash/ABI delta. If a compatible resolved native XR package changes, review explicitly before runtime.

## Conditional exact project scope for phaseB approval

Add migration app inputs under `apps/kit1103/llmpda.sim.kit` and `apps/kit1103/llmpda.sim.xr.kit`, plus `apps/kit1103/application_provenance.json`. Copy the existing app definitions and retain all declared semantic settings/dependencies; permit only explicitly reviewed package identity/version and regenerated lock blocks, and the independently verified OMPE-79040 routing value in the XR copy. Suggested app version0.1.1 with XR exact desktop dependency=0.1.1 ensures the new source resolves only its matching app. Review this exact identity change with root before editing. Never delete/disable the old lock to force compatibility, alter the existing `apps/llmpda.sim*.kit`, or resolve original Task2 against the new runtime silently.

Official template new-checkout `source/apps` receives copies of these migration inputs, official app registration/build configuration, and precache app list only. Keep source fingerprints and generated lock receipts in provenance. New template local modifications are reproducible approved build configuration, not vendor code patch. Only after phaseB approval may `repo.bat build --rebuild -r` then `repo.bat build -u` run in the new checkout to regenerate these NEW copies' locks (official upgrade guide); these can execute Kit dependency precache, so are outside acquisition-only phaseA. Validate actual command help/entry points before invoking. Copy the generated new locks back to migration inputs with hashes; compare full dependency sets and explicitly review new/unresolved/removed packages, especially PhysX, USD, renderer, XRCore/OpenXR/CloudXR. No existing-source lock regeneration.

Add `tools/launch_kit1103.py` for explicitly selected new desktop/XR app inputs and receipt validation; add `tests/test_kit1103_migration.py`. Proposed constructor reuses protected `launch_simulator.build_command`; change only its app-file argument and apps extension-folder argument to the migration app directory, preserving runtime ext/extscache and scientist extension devPaths/enable. Assert the precise allowed two path substitutions and no old-app duplicate resolution. Original launcher/default command remains byte-identical and still tested. Task3 launcher gets an explicit migration opt-in and delegates to this constructor; legacy/default command remains original-prefix compatible. Reject mismatched/unreviewed Kit110.3 receipt, old kernel, missing source/lock/helper/Meta hashes, or ambiguous app identity; no fallback to110.2.

Within current six-file adapter scope, modify only Task3 `extension.py`, `tools/launch_meta_xr_simulator.py`, `tests/test_meta_xr_simulator.py`, and `docs/XR_META_SIMULATOR.md` as needed for migration/routing ownership. Config/init need no speculative version change. Once exact public routing semantics are established, choose documented XR-process startup configuration before stage/native initialization. Keep original19 transient XR settings, source-preventionFalse guards and native path resolution. If adapter additionally owns a runtime routing override, snapshot actual typed value/absence, set/read back exactly, keep it through native disable, compare-before-restore and destroy absent original; never alter persistence/default trees. A startup process setting needs no parent/global restore and must never leak to a normal desktop process. Do not manually switch USD edit targets, lock layers, restore ISO, intercept native writers, or modify schema flags based on110.2 debug-only helpers.

`/app/hydra/renderSettings/saveUsdAttributes` bool/value/session timing remain pending shipped public declaration. If SDK cannot establish the advertised supported contract, stop the routing edit and report exact missing source/API/package; no guessed False. Session-layer opinions must be observationally demonstrated while loaded research source snapshots/edit target remain unchanged. Current composed ISO100 and unchanged disk did not excuse authored ISO loss; AC6 remains strict.

## Proposed supplemental frozen obligations (root owns final authority)

Preserve original105 anchor bytes/canonical31c304d94d52246ef13abed05c86aa142b6760e3ce6b8ed70b8515ee383b0cc7 and execute its original-path/protection/default tests. Freeze independent additional migration authority after phaseA receipt/phaseB approval; no replacement candidate-controlled digest.

Add meaningful tests in `Kit1103MigrationTests`:

- `test_receipt_pins_target_commit_kernel_and_dependency_set`: exact reviewed actual build/hash and complete dependency delta, no aliases as sufficient identity.
- `test_migration_app_only_allowed_identity_and_lock_delta`: parsed semantic settings/dependency preservation, XR exact matching desktop version, original app bytes unchanged.
- `test_migration_command_only_two_approved_path_substitutions`: effective new-app resolution, original prefix preservation elsewhere, no old app duplicate folder.
- `test_wrong_runtime_or_incomplete_receipt_fails_closed`:110.2/missing/changed receipts rejected, no launch/fallback.
- `test_meta_and_old_baseline_preservation`: Meta/Task2/protected baseline fingerprints and child-only runtime environment unchanged.
- `test_routing_contract_startup_and_exact_readback`: exact documented type/value/timing and required negative wrong-type/mismatch behavior, only once publicly verified.
- `test_routing_ownership_disable_before_restore`: if runtime ownership is required, restoration/absence/external edit and failed-start cleanup order; no scientific edit target change.

Retain existing9 Task3 tests and all original callback/native setting/source assertions. Run project validator, USD validator, complete unittest discovery, deterministic extension build and dry-runs for original desktop/XR/new desktop/Meta migration, confirming no unintended package installs/runtime calls in dry-run. Freeze app locks/provenance/runtime source boundary to prevent acquisition aliases moving between tests and QA.

## QA invalidation and sequence

All110.2 runtime compatibility/render/physics observations are historical only; source invariants and diagnostic failures remain valid preserved evidence. New locks/native binaries invalidate previous runtime acceptance for desktop/scientific and XR, not original protections. Independent QA must first establish new full desktop baseline: selected native Kit/Python/dependencies/GPU/backend, normal visible startup without XR activation/Meta reliance, actual source/edit-target/ISO fidelity, representative Scenario/Condition/START/RESET/ABORT/re-enable, deterministic kinematic traffic and real PhysX ego trajectory/reset, warning-decision/HMI/TOR/automation boundaries and logger records without participant overwrite, lifecycle/no duplicate callbacks and natural shutdown. Use existing approved baseline tests/QA protocol; do not invent tolerances or silently relax behavior if native physics differs. A scientific/desktop regression requires owner review and stops XR acceptance.

Only independent baselinePASS permits native Meta acceptance on the exact same new receipt: actual visible both-eye color with per-eye Kit captures and Meta compositor/layer provenance; valid view-only head rotation/translation; ego isolation and carried driver camera; loaded authoredISO/source preservation during+after; original19 and any additional routing ownership cleanup; tracking/session loss, stage close/reopen, reload/re-enable, natural exit and clean normal desktop-after. Meta CLI record/layer queries and owner-assisted documented controls remain approved evidence mechanisms; metadata/session-ready alone never proves stereo. Source residue remainsFAIL even if composed/disk values match. No exceptions or force-cleanup-asPASS.

Rollback: select the original110.2 runtime and original app sources explicitly; no overwritten links/files to recover. Never call rollback a fix for the existing110.2 source defect or a validated upgraded release.

## Primary source register

- Pinned official README (feature/production distinction and license terms): https://raw.githubusercontent.com/NVIDIA-Omniverse/kit-app-template/0a1c5e8d9b87decf77c59e5d3c8b79d2b56ec1de/README.md
- Pinned upgrade skill and procedures: https://raw.githubusercontent.com/NVIDIA-Omniverse/kit-app-template/0a1c5e8d9b87decf77c59e5d3c8b79d2b56ec1de/.skills/kit-upgrade/SKILL.md ; same directory `procedures/toolchain.md`, `procedures/validate.md`, `procedures/apply-fixes.md` and `references/toolchain.json`.
- Exact public tool/dependency declarations: pinned `tools/deps/repo-deps.packman.xml`, `tools/deps/kit-sdk.packman.xml`, `repo.toml`, `tools/packman/config.packman.xml`.
- OMPE-79040 and changed native behaviors: https://docs.omniverse.nvidia.com/dev-guide/latest/release-notes/110_3.html
- Current OS/GPU/driver matrix (not a specific new-build guarantee): https://docs.omniverse.nvidia.com/dev-guide/latest/common/technical-requirements.html
- Major110 migration guide for boundary context, not a mandate for same-major API rewrites: https://docs.omniverse.nvidia.com/kit/docs/kit-manual/latest/guide/migration_110.html

Research outcome: acquisition ready for separate root approval; no known kernel login blocker. Production routing and resolved target package compatibility remain pending phaseA static inspection. This design does not establish an ISO fix, stereo support, or runtimePASS.
