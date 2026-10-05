# TASK-0028 repair2: phaseB supported110.3 candidate design r1

RECOMMEND_DESIGN_REVIEW. Same repair2/3, third unused. Root must freeze the additive migration authority before Implementation edits. All original105 obligations/anchor, previous failure reports, Task2 paths, scientific source and governance remain unchanged. This proposes a source-prevention candidate, not an empirically proven ISO cure or stereoPASS.

## Exact supported setting contract

Public110.3 release note OMPE-79040 documents render-setting session-layer routing through `/app/hydra/renderSettings/saveUsdAttributes`. Resolved official `omni.kit.viewport.utility-2.1.0+00c488ae` public module `omni/kit/viewport/utility/__init__.py:300–310` selects vendor-scoped `Usd.EditContext(stage, stage.GetSessionLayer())` when the setting is falsey; truthy selects normal authoring for render attributes. Its shipped tests `tests/test_suite.py:421–497` verify True places orderedVars outside session while off/None places them in session. Exact boolFalse is the explicit, deterministic process configuration; do not depend on absence/None.

Independent resolved public implementations agree: `omni.kit.viewport.actions-110.1.0+00c488ae/.../actions/actions.py:77–90` and `omni.kit.viewport.menubar.render-110.1.1+00c488ae/.../renderer_menu_container.py:84–98` choose session for False and normal active authoring for True. Project must use the supported setting, not copy or call those implementation-private helpers.

Schema `omni.usd.schema.render_settings.rtx-1.0.3+00c488ae/config/extension.toml:64–69` declares saveUsdAttributes=True by default. Its public Python `apply_rtx_schemas` helper still has the historical debug-only comment and simply skips schema application for false. That helper alone does NOT establish session routing. The support basis is110.3 release contract plus actual public viewport routing implementation/vendor tests. Do not relabel the old debug helper officially supported or claim that it identifies the native ISO writer. ISO-specific native removal remains opaque; runtime source snapshots must prove the fix.

Routing is internal to vendor-scoped operations: no project `SetEditTarget`, `Usd.EditContext`, layer lock or manual source mutation. Native render-setting USD opinions may live in the session layer while the scientific edit target remains unchanged. We cannot statically assert every native ISO operation honors the switch; QA must inspect exact authoreddefault/source closure before/during/after, preserving the original FAIL if not.

## Pinned target and actual graph

Kernel110.3.0+feature.371399.00c488ae.gl, Windowsx64release, Python3.12.13/cp312, official AppTemplate0a1c5e8d9b87decf77c59e5d3c8b79d2b56ec1de. Acquired archive SHA25668f57d041a913069b87e7aefe2e8c47f3bf67fac66ec280940f3a67fc5855127. All4,959 members matched installed kernel (Implementation receipt).

Actual resolved packages include USD1.18.0+00c488ae/UsdCore1.10.10/UsdConfig1.0.8, schema1.0.3, viewport.utility2.1.0, XRCore/OpenXR109.1.0+00c488ae.wx64.r.cp312, CloudXR6.0.8+109.0.2.wx64.r.cp312. Generated new app locks select PhysX/cooking/foundation/gpu/stageupdate/schema/usdphysics110.3.2 instead of110.1.1, plus convexdecomposition110.3.2, newton schema1.4.0, warp1.16.0 and other documented deltas. Full actual package inventory/provenance must come from completed phaseA2 receipt; do not hand-select a partial graph or call version labels alone compatibility proof.

Meta executable/runtime/CLI/manifest/DLL stay pinned; no activation/registry/global driver/runtime change. No new CloudXR/WebXR streaming work. Original110.2 runtime/app locks stay available and never point silently to110.3.

## Exact project files

Add five files:

1. `apps/kit1103/llmpda.sim.kit`: completed new external desktop copy, package0.1.1, full official regenerated lock; all non-generated semantics equal original except packageversion.
2. `apps/kit1103/llmpda.sim.xr.kit`: completed external XR copy, package0.1.1, exact desktopdependency=0.1.1, full regenerated lock; additionally startup `[settings.app.hydra.renderSettings] saveUsdAttributes=false` only. Desktop copy retains existing True/default behavior.
3. `apps/kit1103/application_provenance.json`: immutable build/graph receipt with exact old/source/new app bytes/semantic deltas, template/kernel/archive/source-dependency hashes, package origin/version/platform/ABI, Meta/helper pins and external new-root identity. Complete phaseA2 inventory is an input, not a mutable runtime default.
4. `tools/launch_kit1103.py`: explicit new desktop/XR constructor/CLI receipt validation, normal launch wait and dry-run.
5. `tests/test_kit1103_migration.py`: supplemental migration tests below.

Modify only four current Task3 files:

- `tools/launch_meta_xr_simulator.py`: optional `--migration-receipt` selecting the new constructor. No option retains original legacy/default command constructor byte-compatible behavior; migration opt-in must reject110.2/mismatch with no fallback. Preserve child-only XR_RUNTIME_JSON and Hubdisabled.
- Task3 `extension.py`: early public Kit/schema/package/routing validation before XR singleton acquisition/callbacks/view; repeat exactFalse/identity guard before activation. Preserve existing19 setting plan, prevention guards, source snapshots, once-only calibration and cleanup.
- `tests/test_meta_xr_simulator.py`: retain existing9 named tests and meaningful ownership/rollback checks; minimally update runtime doubles for new authoritative startup contract, adding negative wrong-version/type/schema cases through supplemental tests. No weakening assertion/removal merely to retain105PASS.
- `docs/XR_META_SIMULATOR.md`: explicit new-runtime opt-in, provenance/rollback and honest pending runtime QA.

Do not change config/init, `tools/launch_simulator.py`, existing app pair/provenance, scientist extension source/scenarios/conditions/USD, Task2 files or QA/governance/exception files. New external checkout app copies/config already reviewed in phaseA2; keep it reproducible with matching final XRFalse input/hash.

## Launcher and adapter contract

New constructor calls existing `launch_simulator.build_command(kit_root, mode, repo_root=ROOT)` then substitutes ONLY original app argument and original apps ext-folder argument with `apps/kit1103` paths. Runtime exts/extscache and scientist devPaths/enable stay identical. No original apps folder remains to resolve a conflicting llmpda.sim0.1.0, no simulator-core duplicate, no Task2 extension enable. Pin receipt hashes and reject changed/new incomplete apps/kernel/package graph; no folder-name/versionalias fallback. CLI dry-run starts no process/resolver/install and emits exact argv/owned env only.

Meta adapter startup checks public `app.get_kit_version()/get_kit_version_hash()` (new kernel `_app.pyi:105–109`), exact reviewed build371399/00c488ae and platform/ABI receipt; do not accept110.3 merely from a leading substring. Record actual getter format during independent baseline QA; any platform-suffix normalization must be fixed explicitly in the trusted authority and reject other builds. Use public ExtensionManager `get_enabled_extension_id`, `get_extension_dict`, `get_extension_path` (`omni/ext/_extensions.pyi:175–187`) to verify actual schema1.0.3+00c488ae and relevant resolved XR/viewport package identity against receipt. Missing/mismatched identity or unsupported getter fails closed before native acquisition. No vendor private registry/cache access.

Require raw/public Carb `/app/hydra/renderSettings/saveUsdAttributes` is exactly boolFalse at startup and before viewing, plus existing startup persistenceFalse and native stage preventionFalse. Wrong type0/string/None/True fails. Startup setting lives throughout this explicitly selected XR process—including after XR disable—to prevent late native authoring. No per-view override/compare-restore toTrue is added, and original nineteen mutable XR settings retain exact ownership cleanup. Parent environment and normal desktop process do not receive the routing override; fresh migration desktop-after must show True/default. Thus no twentieth runtime-setting ownership obligation is manufactured. Natural process exit ends the XR config lifetime.

If another actor changes the process setting toTrue or wrongtype while viewing, ordinary stop/failure must preserve evidence; do not write it back or restore scientific source. No asynchronous camera copy, guard removal, per-frame teleport/recenter, native writer monkeypatch, renderer ignoreSync control or private ABI.

## Exact supplemental tests to freeze

Class `tests.test_kit1103_migration.Kit1103MigrationTests`:

1. `test_receipt_pins_target_commit_kernel_and_dependency_set`
2. `test_migration_app_only_allowed_identity_and_lock_delta`
3. `test_migration_command_only_two_approved_path_substitutions`
4. `test_wrong_runtime_or_incomplete_receipt_fails_closed`
5. `test_meta_and_old_baseline_preservation`
6. `test_routing_contract_startup_and_exact_readback`
7. `test_routing_process_scope_disable_and_desktop_after`
8. `test_adapter_rejects_wrong_runtime_schema_or_routing_before_native_acquisition`

Cases include exact peer/app version binding, full static inventory/hashes, wrongbuild/platform/ABI/package/source/helper/Meta rejection, dry-run noactivation, boolFalse versus falsey substitutes, no core acquisition/subscriptions on failed guard, unchanged nineteen restoration/callback/once-calibration gates, no parent/global/desktop flag leak, no private/source authoring APIs. Supplement source/routing/package protection checks separately from original105; independently supplied expected digest, no candidate-controlled authority. All original tests/gates still execute; no snapshot replacement.

## Build/provenance finish and validation order

Official phaseA2 `repo.bat precache_exts -c release -u` resolved the new app pair successfully with ext-precache-mode/no scene/no Task3 activation. Do not blindly re-run-u after recording approved graph; it updates aliases and can invalidate freeze. Copy exact completed locks into additive app files, make only reviewed XRFalse edit, synchronize final approved copies back to external new source/apps, and record hashes. Public define_app registrations already reviewed; a normal new-checkout release build `repo.bat build -r` is sufficient for final staging/script generation, with matching exact pins/locks and explicit reviewed app list. Confirm target tool help before build and verify generated dependencies/hashes stay identical; any new solver delta returns to root before QA. No old checkout clean/delete. Same-major guide provides rebuild/-u for update, which phaseA2 has already performed on new copies; another clean/re-resolve is not inherently required.

Run all four release-blocking commands, app validation, existing/new units, deterministic repeated package build and original/migration/Meta dry-runs. Root freezes exact additive paths/hashes/semantic delta/receipt and baseline QA admission/applicability before independent native QA.

Full110.3 desktop/scientific runtime regression FIRST per QA baseline_first_plan.md: genuine source extension/scenarios/conditions/provider fixtures, PhysX ego and deterministic traffic, TOR/HMI/automation/logging/reset/re-enable/cleanup without scientific edits or invented tolerances. All binary deltas and existing shutdown-exception applicability revalidated; protected regression stops for owner review. Only baselinePASS permits Meta source-prevention/color/head/driver/full-edge acceptance. AC6 requires authoredISO100 and source serialization/disk/editTarget/ego preservation during+after; session opinions are recorded, not source-residue waiver. Real per-eye native color/Meta compositor provenance, owner head controls and real PhysX carry remain required. No success from release note, resolver exit0, service metadata or unit tests.

Rollback selects preserved110.2 desktop app/runtime explicitly. Original Task3 source-defect FAIL is not cured by rollback; new adapter intentionally refuses an unsupported110.2 viewing request. Manual researcher acceptance/release rules stay unchanged.

Primary support: https://docs.omniverse.nvidia.com/dev-guide/latest/release-notes/110_3.html ; actual resolved public viewport utility/actions/menubar code/tests and config paths above; SDK public version/extension manager declarations above; official app building/locking guide https://docs.omniverse.nvidia.com/kit/docs/kit-manual/latest/guide/creating_kit_apps.html . Exact source hashes and full receipt must be independently frozen before edits.
