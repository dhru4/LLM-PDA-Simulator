# Cycle6 staged public diagnostic plan — approval required before acquisition/run

**Owner's screenshot reports mode support false.** Research copied/hash-receipted it as operator-observed, not a tool-executed query. Chrome's exact154 source maps the earlier console text to NO_RUNTIME_FOUND; GetRuntimeForOptions returns null for either an absent mode runtime or unsupported required features. The mode-only false query narrows basic immersive runtime discovery/admission. No app/hand relaxation is justified.

## A. Minimum official package verification and extraction

Propose Root-approved Implementation acquisition/inspection only first, under a unique task-local `docs/qa/evidence/TASK-0032/research/repair_06/execution/portable_probe/` directory. No NuGet installation, PATH/registry/runtime/security/environment change, DLL load, compiler or executable yet. Fetch the official [Khronos SDK release1.1.63](https://github.com/KhronosGroup/OpenXR-SDK/releases/tag/release-1.1.63) asset:

- URL: https://github.com/KhronosGroup/OpenXR-SDK/releases/download/release-1.1.63/OpenXR.Loader.1.1.63.nupkg
- Expected bytes1,916,162; GitHub release API's published SHA256 `4e5a50a8807ef66f25180ff224e7d8150b594aa8ee4b07590f9ade55a8e98703`.
- The independently received expected digest must be a Root approval input, never sourced by the candidate download. Current metadata receipt is khronos-package-options.json; no binary was acquired by Research.
- Official exact-tag NuGet staging/targets establish `include/openxr/`, `native/x64/release/bin/openxr_loader.dll`, `native/x64/release/lib/openxr_loader.lib`. Package manifest identifies Khronos Group and Apache-2.0 OR MIT. Source receipts: khronos-package-layout-proof.json.

Download with a fixed HTTPS URL, deadline30s, maximum2MiB and no credentials. Verify bytes/hash **before** opening/extracting. Inspect ZIP metadata; reject traversal/absolute/drive/duplicate/symlink entries, >512entries, >32MiB declared total, or any requested individual file >4MiB. Extract only the exact core header/platform-defines, x64 release DLL/importlib and package/license metadata actually needed; no scripts or package targets executed. Confirm version1.1.63, PE AMD64 machine0x8664 for DLL and unchanged selected Meta manifest/runtime hashes. Produce package/DLL/header/importlib hashes and exact archive names. Missing/mismatched assets stop the staged plan; no silently substituted package. Root reviews this receipt before stageB.

## B. Exact public typed binding, bounded no-instance invocation

Prefer a tiny C++ diagnostic compiled against those provided official headers/importlib using an **already-installed supported x64 compiler**. A bounded PATH and two standard Visual Studio-root metadata check did not establish cl.exe; no wider compiler hunt or installation is proposed. Root may supply an already-known compiler. The entire diagnostic uses only the public `xrEnumerateInstanceExtensionProperties`; no private loader/runtime negotiation exports or xrGetInstanceProcAddr/instance/system/session calls.

If no existing compiler is available, Root can instead approve a faithful stdlib ctypes Windows-x64 binding. This is explicitly defined by public headers and [Python's public WinDLL contract](https://docs.python.org/3/library/ctypes.html), not inferred private ABI. Exact Khronos release1.1.63 header proof is saved; core header SHA256 `17e8e334a7ad0c6933b31143330d4771010e393df5d5d9d08566eb15bb171a15`. Extracted header bytes must match the approved exact-tag receipt before use. Public signature:

```c
XrResult XRAPI_CALL xrEnumerateInstanceExtensionProperties(
    const char* layerName, uint32_t propertyCapacityInput,
    uint32_t* propertyCountOutput, XrExtensionProperties* properties);
/* XrExtensionProperties: XrStructureType type; void* next;
   char extensionName[128]; uint32_t extensionVersion; */
```

Public platform header specifies Windows stdcall; WinDLL is the corresponding documented binding. Use signed32-bit XrResult/XrStructureType, uint32 counts/version, native void pointer, char[128], default Microsoft x64 structure alignment. Validate interpreter64bit, int/uint32size4, pointer8, property offsets0/8/16/144 and size152/alignment8 before any DLL load. Never set custom packing. [Microsoft x64 layout](https://learn.microsoft.com/en-us/cpp/build/x64-software-conventions?view=msvc-170) and exact header declarations ground this layout. Missing declared public export or architecture/layout discrepancy aborts; no export guessing or direct SIMULATOR.dll calls.

Load only the verified absolute official loader DLL in the short-lived diagnostic process using documented secure DLL search (loader directory plus System32). Do not import it into Kit, Chrome or the simulator extension. Do not change cwd/global DLL search/PATH or install the loader. The loader may load the already-selected vendor runtime/implicit layers as part of ordinary public enumeration; that is the intended authorized native scope, **without any instance or session**. Root must approve this scope explicitly before invocation.

Exactly2API calls: `(NULL,0,&count,NULL)`, then one array call if success and count1..512. Initialize every property with public XR_TYPE_EXTENSION_PROPERTIES=2 and next=NULL. Allocate at most512properties (77,824bytes). Do not retry a changed count, size-insufficient/error, crash or timeout. Validate returned count≤capacity, NUL termination inside128bytes, ASCII extension identifiers≤127chars and versionuint32; emit only result codes, bounded sorted extension names/versions and four booleans: XR_EXT_win32_appcontainer_compatible, XR_EXT_hand_tracking, XR_EXT_hand_interaction, XR_MSFT_hand_interaction. No pose, identity, participant files, options, credentials or environment dump.

Use the existing trusted Python executable only if the fallback is separately approved; record its architecture/version/hash. Run one owned short-lived process, deadline30s, output≤256KiB. Record executable/parent/PID/start identity. On timeout stop only that exact owned process/owned children; never kill the existing Meta/Chrome/Kit process or force cleanup by changing runtime settings. Exit naturally on success; OS process exit releases loaded libraries. No native Kit launch, renderer, GUI app or acceptance action. No repeated probe after failure without Root review.

Before/after record only current HKLM64 ActiveRuntime string, selected manifest and its resolved SIMULATOR.dll hash/PE architecture, source51 checkpoint, Root-approved package/loader/header hashes, and presence of XR_RUNTIME_JSON / API-layer environment overrides in this process. If a runtime override is present or identity changes, stop rather than alter it. No environment, API-layer, ACL, registry, security or runtime override changes. Existing metadata confirms Chrome executable/chrome.dll and Meta SIMULATOR.dll AMD64; Meta DLL's ordinary ACL read is inconclusive for Chrome AppContainer effective access and does not authorize ACL edits.

## Interpretation and repair decision

[Khronos enumeration semantics](https://registry.khronos.org/OpenXR/specs/1.0/loader.html) aggregate allowable implicit API-layer, runtime and loader extensions for layerNameNULL. Identify the selected runtime through the current manifest/hash, but do not mislabel the list as runtime-only or as Chrome's actual sandbox advertisement. No xrGetInstanceProperties is allowed.

- Missing AppContainer compatibility in a successfully obtained aggregate list is a concrete compatibility gap for Chrome's documented conditional requirement. Propose vendor-supported Meta installation/update with that contract, not sandbox disable, registry/ACL guessing or feature fallback. Exact Chrome service/AppContainer eligibility still needs its stated qualification.
- Present compatibility does not prove Chrome can load/discover the runtime; loader failure, profile/system discovery or sandbox access remains. Provide the exact receipt to the vendor for a documented remedy; no speculative app fix.
- Runtime-unavailable/load-error results narrow the standard desktop loader path and preserve numeric failure/identity, but do not authorize manual DLL negotiation or global installation.
- Hand-extension presence/absence informs later hand eligibility; basic mode false remains the current failure. A non-sandbox probe cannot itself satisfy Meta/browser session, visual/head-look/pinch or scientific/control acceptance.

**Scope: new task-local diagnostic artifacts only; production source51 stays frozen.** Root may approve stageA now, review package/layout receipt, then explicitly choose/approve stageB binding/run. No research binary acquisition/build/execution has occurred. This is the same cycle6, not a new QA cycle or verdict; independent full QA follows only a concrete separately approved repair and the frozen105 gate.
