# TASK-0032 cycle6 Stage1 acquisition/inspection handoff

STAGE1_COMPLETE; STOPPED_FOR_ROOT_STAGE_B_REVIEW. No build, loader/probe/native execution
or new QA verdict. Counter unchanged. No Task7 source/test/config changes.

Official package URL: https://github.com/KhronosGroup/OpenXR-SDK/releases/download/release-1.1.63/OpenXR.Loader.1.1.63.nupkg
Exact downloaded size1,916,162 and independently supplied SHA256
4e5a50a8807ef66f25180ff224e7d8150b594aa8ee4b07590f9ade55a8e98703 both match.
Verified standard HTTPS redirected only to release-assets.githubusercontent.com.
The download used one owned subprocess with30s deadline, no credentials and size cap.
Package path: D:/ov/LLM-PDA-Simulator/logs/xr-task7-runtime-diagnostic/OpenXR.Loader.1.1.63.nupkg
This new directory is covered by the existing unchanged /logs/ ignore rule.

Archive metadata checked before selective extraction:21 entries,7,022,208 declared
expanded bytes, below512 entries/32MiB total. Paths, duplicate names, archive modes,
encryption and compression checked; only five exact allowlisted files extracted,
maximum4MiB per requested file, no overwrite, symlink/reparse destination escape or
package-script/installer/restore execution. Metadata reports Khronos Group,1.1.63,
Apache-2.0 OR MIT. No other package file was extracted or executed.

All extracted paths below are relative to:
D:/ov/LLM-PDA-Simulator/logs/xr-task7-runtime-diagnostic/extracted/

| Archive path | Bytes | Actual raw SHA256 |
|---|---:|---|
| include/openxr/openxr.h | 694129 | `17e8e334a7ad0c6933b31143330d4771010e393df5d5d9d08566eb15bb171a15` |
| include/openxr/openxr_platform_defines.h | 4026 | `7dc30ad27f1082a71f84f5f5adf10762558fc9fe57fdc7628d796d22be3b0dbe` |
| native/x64/release/bin/openxr_loader.dll | 2671104 | `66946ea6e9cc2649e299ec412521c5eafe56c635d05055097fe4db81e11932df` |
| native/x64/release/lib/openxr_loader.lib | 14798 | `18f49fd920c12020f0dfd293f1bff93cb0a9709752a67aa8bedd90bf951f0ffc` |
| OpenXR.Loader.nuspec | 719 | `1b352d1b5ce70a70299c8a85ffaf957a2945aba50bf923912f1d4b24e5432812` |

Static DLL PE header is AMD64 machine0x8664 /PE32+, DLL characteristic set. Import
library is a COFF archive with62 members; short import objects use machine0x8664,
and the public xrEnumerateInstanceExtensionProperties symbol is present. These are
byte inspections only; no DLL was loaded. Official core header identifies1.1.63 and
its public global enumeration declaration, matching the exact-tag raw hash.

The first inspection stopped on the platform-defines header raw-hash mismatch and
retains acquisition-run.log/exit1. The package itself remains exactly approved.
Packaged platform header is4026bytes/raw7dc30ad27f1082a71f84f5f5adf10762558fc9fe57fdc7628d796d22be3b0dbe;
Research's exact-tag receipt is3912bytes/rawa458ba5777415f2de518fdcdcc87fcf8651ba0468c9f69a101378672aad80946.
There are114CRLF and zero bareLF in the package file. In-memory LF-only comparison
is3912bytes and hashes exactly to the Research receipt. This classifies a line-ending
packaging difference; no file was normalized or rewritten and no normalized hash was
substituted for actual approval. The continued static-only inspection exited0.
Root/Research must retain both raw identities when authorizing any subsequent stage.

## Build/run prerequisites for separate approval

Bounded PATH inventory for cl/clang-cl/clang/g++/gcc/cmake/msbuild/link returned no
application. Two standard Visual Studio-root direct listings and the exact public
Installer/vswhere.exe path did not establish an installed compiler or vswhere.
No broader filesystem search, compiler install or compiler execution occurred. This
means a supported installed C++ compiler was not established, not that none exists
anywhere. Compiler build is not ready without an explicitly known existing compiler.

Research's separately reviewed StageB stdlib ctypes WinDLL option is the available
proposed prerequisite path if Root approves it: use the exact official public headers,
64-bit Python and verified AMD64 loader, independently validate the specified public
layout before loading, then the bounded public no-instance enumeration only. No binding,
layout instantiation, DLL load or probe execution has been performed in Stage1.
Root must approve that stage, its exact raw loader/header identities and bounded process
scope first. Successful desktop enumeration would still not prove Chrome AppContainer
loading, session/hand/media support or Task7 acceptance.

Before/after source51 checkpoint remains
2e11b4133570e9c1d9fdfe665ef60e44bb5c0b43d626f3a993544ebe70df5ab1.
HKLM64 ActiveRuntime, selected manifest and resolved SIMULATOR.dll hashes are identical
before/after. Prior source/implementation/QA evidence was not edited. No environment,
registry, ACL, security, runtime, browser, instance/session, trust or Git action occurred.
No unaffected offline suite/native QA rerun. Exact receipts: download.json/log,
archive-inventory.json, package-inspection.json, platform-header-discrepancy.json,
compiler-inventory.json, runtime-before/after.json, source-before/after.json and
comparison.json. Evidence scripts are task-local acquisition/static inspection only.
