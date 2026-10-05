# TASK-0028 repair2: official dependency resolution plan r1

RECOMMEND_DESIGN_REVIEW. Acquisition-only phaseA succeeded; this is a separately reviewed phaseA2 resolution/configuration step, not production routing approval or runtime QA. Same repair2/3. Do not edit the frozen phaseA plan or prior evidence. Research has not run any command below.

## New actual SDK boundary

`D:/packman-repo/chk/kit-kernel/110.3.0+feature.windows-x86_64.release/kernel/config/kit-core.json:125,154` declares110.3.0+feature.371399.00c488ae.gl. Python resource3.12.13. Public all-deps declares Carbonite210.3.2+release.14366.2926fc80.gl, CUDA12.8.0-5, OpenUSD0.25.11.kit.5-gl.21175/py312 and renderer110.3.0+feature.371399.00c488ae.gl.windows-x86_64-rendering-usd_25.11_3.12-00c488aec8. The kernel does not ship the complete renderer/USD/XR extension graph. Scoped read-only searches of public configs/Python/include/docs found no `saveUsdAttributes` contract. Absence from kernel is not proof the advertised extension feature is unavailable.

## Exact allowed new-checkout inputs

Only `D:/ov/kit-app-template-llmpda-1103` (pinned upstream0a1c5e8d9b87decf77c59e5d3c8b79d2b56ec1de) may change. Existing project app files, six Task3 production files, all Task2 paths and old110.2 checkout/runtime remain byte-identical.

Create new `source/apps/llmpda.sim.kit` as a byte copy of preserved project `apps/llmpda.sim.kit`, with the sole pre-resolution semantic edit `[package].version="0.1.1"`. Create new `source/apps/llmpda.sim.xr.kit` as a copy of preserved `apps/llmpda.sim.xr.kit`, with `[package].version="0.1.1"` and dependency `llmpda.sim.version="=0.1.1"` only. Preserve titles, descriptions, every declared dependency/order, settings, scientific behavior and initial existing lock text. The official `-u` command subsequently replaces generated lock sections on these copies only. No routing setting is added yet. No scene, Task3 extension, scientist extension or Task2 extension is copied/enabled.

Append only these public registrations to new-checkout premake5.lua:

```lua
define_app("llmpda.sim.kit")
define_app("llmpda.sim.xr.kit")
```

Acquired public SDK `dev/premake5-public.lua:402–422` declares `define_app` default subfolderapps; kit-template setup links new `source/apps` into the new build. Registration generates launch/test scripts only; do not invoke them.

In the existing new-checkout `[repo_precache_exts]` section, change only apps and generated_app_path and add the documented isolated resolver safeguards:

```toml
apps = [
    "${root}/source/apps/llmpda.sim.kit",
    "${root}/source/apps/llmpda.sim.xr.kit",
]
generated_app_path = ""
kit_extra_args."++" = ["--/exts/omni.kit.registry.nucleus/cachePrune/enabled=false"]
kit_env_vars.OMNICLIENT_HUB_MODE = "disabled"
```

Keep official imported toolchain/registry settings; no manual vendor pin rewrite, driver/backend/Eco/async/render/depth flag, raw registry credential, scene-open argument, native XR activation or Task3 enable. `generated_app_path=""` is the official public mechanism for disabling the extra generated test-dependency app, not disabling the application locks. Both explicit app locks remain generated. `cachePrune.enabled` is a shipped public registry setting (`extscore/omni.kit.registry.nucleus/config/extension.toml:54–61`): this process-local resolver flag prevents pruning historical shared caches. Hub mode is child-only as already documented/approved for Task3; do not modify parent/system environment. Preserve inherited portable-root and generateVersionLockSkipLocalExts arguments through the supported array append; confirm actual target1.21.4 imports before running.

## Sequential official commands after root freezes this configuration

From new checkout, first acquire its exact declared repo tool packages, with no Kit execution:

```powershell
./tools/packman/packman.cmd pull ./tools/deps/repo-deps.packman.xml -p windows-x86_64 -t platform_target=windows-x86_64 -t platform_target_abi=windows-x86_64 -t config=release
```

Check exit code, exact tool package versions/hashes, and read the acquired1.21.4 imports/precacher configuration. Stop if it contradicts the public contracts below. Capture `./repo.bat precache_exts --help` and resolved tool identity. This bootstraps declared repo/Python tooling but should not launch an application. Verify the effective precacher uses the exact new kernel, new source app folders and new extscache path; no original apps folder or Task3 extension folder is supplied. Inspect planned effective arguments, preserve receipt, then:

```powershell
./repo.bat precache_exts -c release -u
```

No `repo.bat build`, rebuild/clean/stubgen/launch is required at this stage. The acquired SDK's official `dev/tools/repoman/precache_exts.py:439–453` explicitly describes downloading extensions without running the app. Actual implementation315–390 selects only configured apps, removes/replaces generated lock text on those copies when `-u`, uses `--ext-precache-mode`, portable mode, persistence/loadUserConfig0 and exact new registryCacheFull. It executes Kit as a dependency resolver, not as a simulator run. This native resolver execution requires root's phaseA2 approval and must not be relabeled a desktop/XR acceptance run.

Existing `-u` implementation may recursively clear configured cache_path; before running, resolve and verify it is exactly `D:/ov/kit-app-template-llmpda-1103/_build/windows-x86_64/release/extscache` and not a link to shared/old cache. Do not delete any old/shared path. Official helper owns deletion inside verified new cache only. Failure restores each backed-up app lock and returns nonzero; preserve actual errors/exit codes.

Use target kernel's public production registries, whose config resolves to110.3 shared plus SDK110.3.0/00c488ae. Do not manually replace native dependencies. Solver may select stable packages whose public IDs predate110.3 if compatible; record and review actual complete graph/ABI, rather than reject/accept based only on a package's leading major number.

## Resolution receipt and next research gate

Record new external checkout diff; before/after copied-app hashes and parsed semantic comparison; actual resolver argv/env overrides/newcache path; all official URL/origin/packageID/version/hash/ABI data and generated lock diff; child process birth/executable/exit/endpoints; no source scene/stage/Meta or Task3 activation; no source/protected/prior evidence/old runtime/Meta hash changes; owner frontend preservation. If any license/access prompt blocks acquisition, preserve exact package/endpoint/action and request the specific external action, not a generic reinstall. Do not silently bypass first-run license terms.

Read resolved public render/USD settings schema/native public header/config/changelog/docs for exact OMPE-79040 type/value/session behavior, writer component and camera ISO applicability. The global kernel `saveUsdAttributes` absence does not justify copying the110.2 debug-only helper description. Send the exact new package/source declaration to Research/root before any production-routing edit or scientific scene launch.

Desktop and XR generated locks must now be fully inventoried including PhysX/cooking/foundation/gpu/stageupdate/schema/usdphysics/vehicle, USD/Fabric/Hydra/renderer/schema, XRCore/OpenXR/CloudXR, Python/native platform and external runtime. Compare old110.2 graph and record scientific impact review. The owner-approved full baseline-first plan remains mandatory; this resolution does not establish behavior equivalence or render success.

## Primary contracts

- https://docs.omniverse.nvidia.com/kit/docs/kit-manual/latest/guide/creating_kit_apps.html (`repo precache_exts -u`, generated locks and disabling generated helper app)
- https://docs.omniverse.nvidia.com/kit/docs/kit-app-template/latest/docs/packaging_app.html (define_app and repo_precache_exts.apps registration)
- New acquired public SDK `dev/repo_tools.toml:153–225` and `dev/tools/repoman/precache_exts.py:315–390,439–474`.
- New acquired public SDK `dev/premake5-public.lua:402–422`.
- Target repo_deps pin and official kit-template1.21.4 imports (confirm after tool pull); prior installed public1.21.2 source validates pattern, not target actual identity.
- New kernel registry configuration `kernel/config/kit-core.json:136–148`; registry config public `cachePrune` declarations cited above.

No public unsupported setter, vendor patch, stage-edit-target switch, ISO rewrite or private ABI is proposed. PhaseB correction remains pending the resulting public contract; root must freeze production/migration supplement before those edits.
