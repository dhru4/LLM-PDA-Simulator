# TASK-0028 repair2: Kit110.3 acquisition-only design r1

Status: RECOMMEND_DESIGN_REVIEW. Same counted repair2/3; third unused. Research has performed no package download, checkout creation, build, Kit launch, production edit, registry change, or Meta change. Section24 authorizes the migration, not an inferred cure.

## Verified target and availability

Official repository: https://github.com/NVIDIA-Omniverse/kit-app-template.git
Pinned public main commit: `0a1c5e8d9b87decf77c59e5d3c8b79d2b56ec1de`. Inspected public tags contain no110.3 tag; use this commit rather than an invented release tag.

Its `tools/deps/kit-sdk.packman.xml` declares `kit-kernel` version `110.3.0+feature.${platform_target_abi}.${config}`. Its official Packman configuration uses HTTPS `d4i3qtqj3r0z5.cloudfront.net/${name}@${version}`. Installed public Packman8.3.0 `packman/transport/httptransport.py:250–278` probes `.7z`, `.zip`, then the bare name. Read-only HEAD of the actual ZIP returned200, Content-Length80539423, Last-ModifiedThu27Aug2026 16:27:39GMT, ETag`7f30bac0f8e21aa1333ec5812bbf9d62`:

https://d4i3qtqj3r0z5.cloudfront.net/kit-kernel%40110.3.0%2Bfeature.windows-x86_64.release.zip

The bare-name/.7z403 responses are not an acquisition blocker. ETag is HTTP identity, not a published SHA256 authenticity claim. Preserve actual Packman/archive integrity metadata and compute SHA256 after acquisition; the alias can move, so freeze the resolved build and bytes before any launch.

Existing `D:/ov/kit-app-template` is HEAD483e364a4176f102f2d3c3aaf9f301a103d61d69, with modified repo.toml/premake5.lua and untracked source/. Its Kit symlink points to `D:/packman-repo/chk/kit-kernel/110.2.0+feature.windows-x86_64.release`. Preserve all existing checkout/runtime content and links.

## Exact acquisition-only sequence for Implementation after root approval

Target new directory: `D:/ov/kit-app-template-llmpda-1103`. First verify that it does not already contain an unrelated checkout. No recursive deletion or in-place old checkout upgrade.

Run these sequentially, checking each exit code:

```powershell
git clone --no-checkout https://github.com/NVIDIA-Omniverse/kit-app-template.git D:/ov/kit-app-template-llmpda-1103
git -C D:/ov/kit-app-template-llmpda-1103 checkout --detach 0a1c5e8d9b87decf77c59e5d3c8b79d2b56ec1de
```

From that new checkout only:

```powershell
./tools/packman/packman.cmd pull ./tools/deps/kit-sdk.packman.xml -p windows-x86_64 -t platform_target=windows-x86_64 -t platform_target_abi=windows-x86_64 -t config=release
```

Syntax is declared by installed official Packman `packman/help/pull.html`: repeatable `-t TOKEN=VALUE`, `-p PLATFORM`, project XML positional argument. This pulls the selected kernel and creates the declared new-checkout link; it does not execute kit.exe, launch an application, precache extensions, or regenerate simulator locks. Official bootstrap may acquire its declared Packman/Python tooling. Record their actual versions/hashes. Do not use `repo.bat build` in this acquisition-only phase: official build/post-build can invoke Kit for extension precaching. No first-run application/EULA invocation is permitted yet.

Use the official HTTPS mechanism without ad-hoc credential fields. Preserve shipped LICENSE/EULA and obtain any genuinely required interactive license/login decision if tooling stops for it; do not add an accept-EULA bypass or assume developer distribution grants all deployment rights. Kernel HEAD required no login; transitive registries/license handling are not yet empirically verified.

## Required static receipt before phaseB source approval

Record new checkout commit/diff, official XML/config hashes, new link's resolved absolute target, archive URL/bytes/integrity metadata/SHA256, actual native Kit build identity, Python binary/version declaration, Carbonite/OpenUSD/CUDA/renderer/PhysX package declarations, driver-requirements.json, and all installed extension package IDs/versions/platform/Python ABI when available. Preserve old checkout/runtime/app/Task2/Meta/protected source hashes and baseline process identities before/after. Do not claim SDK alias alone establishes binary version.

Inspect shipped public source/config/headers/docs for `/app/hydra/renderSettings/saveUsdAttributes`: exact type, supported value selecting session layer, true/default behavior, read-only scene handling, camera ISO applicability, routing timing, session ownership/cleanup semantics, and whether the source edit target stays unchanged. Locate the implementing extension/native component and its version. If available only through transitive extension resolution, return the exact public package dependency and official acquisition method for root approval; no guessed False or private parser probe.

Official110.3 release note OMPE-79040 confirms session routing exists but gives no setting-value semantics. Thus production routing remains pending inspection; no renderer flag is approved by this plan.

Primary sources:

- https://raw.githubusercontent.com/NVIDIA-Omniverse/kit-app-template/0a1c5e8d9b87decf77c59e5d3c8b79d2b56ec1de/tools/deps/kit-sdk.packman.xml
- https://raw.githubusercontent.com/NVIDIA-Omniverse/kit-app-template/0a1c5e8d9b87decf77c59e5d3c8b79d2b56ec1de/tools/packman/config.packman.xml
- https://raw.githubusercontent.com/NVIDIA-Omniverse/kit-app-template/0a1c5e8d9b87decf77c59e5d3c8b79d2b56ec1de/.skills/kit-upgrade/SKILL.md
- https://docs.omniverse.nvidia.com/dev-guide/latest/release-notes/110_3.html
- https://docs.omniverse.nvidia.com/dev-guide/latest/common/technical-requirements.html

No known manual kernel-acquisition blocker. Exact routing/dependency compatibility is a staged verification item, not a proven correction. Return static receipt to root/Research before phaseB implementation/freeze or runtime QA.
