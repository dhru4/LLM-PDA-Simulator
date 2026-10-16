# TASK-0032 cycle6 StageB public enumeration receipt

STAGEB_COMPLETE; STOPPED_FOR_ROOT_ROUTING. One authorized diagnostic run only.
No Task7 source/test/configuration repair or independent QA verdict.

## Observed result

The official loader's public xrEnumerateInstanceExtensionProperties was called exactly
twice with layerName=NULL. Count call returned0/count86; array call returned0/count86,
capacity86. All names passed bounded ASCII/NUL/uniqueness validation. Full sorted
names/versions are retained in stageb-result.json; no extension API was invoked.

| Aggregate extension presence | Observed |
|---|---|
| XR_EXT_win32_appcontainer_compatible | false |
| XR_EXT_hand_tracking | true |
| XR_EXT_hand_interaction | true |
| XR_MSFT_hand_interaction | false |

These are the desktop standard loader/runtime/allowable implicit-layer aggregate
advertisements. They are not a runtime-only list or Chrome AppContainer enumeration.
Absence of AppContainer compatibility is a concrete gap relative to Chrome's documented
conditional requirement; it does not independently prove Chrome's exact service loading
path or establish the complete cause of the earlier browser failure. Hand-extension
presence does not establish a usable WebXR session, actual hand data, visual selection,
CloudXR media, or Task7 acceptance. No bypass or application feature relaxation follows.
Root must route the evidence to a supported runtime/vendor remedy or further explicitly
approved investigation; this run authorizes no automatic retry or deployment change.

## Run identity and bounds

Trusted Python3.12.14,64-bit executable SHA256
372c2eae555b344520bf147be0096e009069aeca4e7f78d6aecea6d53158056a.
Parent supervisor PID32388; owned childPID35368. Launch2026-10-08T19:27:06.274766+00:00.
Natural childexit0 in0.500seconds; no timeout, kill or retry. Raw child identity contains
parent/start UTC/monotonic/executable facts. Retained child output9895bytes, below256KiB;
uncontrolled native stdout/stderr discarded. Deadline30seconds and once-only marker
were enforced by the retained supervisor. Only the exact Popen child handle was eligible
for timeout termination; no existing Meta, Chrome or Kit process was targeted.

Probe SHA256 `8c11a9c2c2ff5f93b597cf43fc48813b6dbf8adc49b7fbd43999b3211a393064`.
Supervisor SHA256 `2d9f1a815a0a7cc7ed327ee6433dc55a65ad0321660e761101a7ee0eefb71f85`.
Both executed source hashes remain exact. These task-local scripts do not change Task7.

Parent and child independently verified approved raw package, core header, CRLF platform
header, AMD64 loader/import library and current selected runtime identities before load.
Public ctypes WinDLL/stdcall binding used default x64 layout: int32/uint32=4,pointer=8,
XrExtensionProperties offsets0/8/16/144,size152,alignment8. No custom packing. Array86
properties occupied13072bytes (limit512/77824bytes). All properties initialized type2,
nextNULL. Count/error changes would stop without retry.

Only the approved absolute loader path was loaded, with flags0x900 (DLL load directory
plus System32). No cwd, PATH or global DLL-search modification. No runtime/layer override
was present. No private export, xrGetInstanceProcAddr, xrCreateInstance, system, session,
pose, graphics or app-control call. The official loader could ordinarily load the already
selected runtime/implicit layers solely for this approved global enumeration. Natural
process exit ended this owned loading scope; no new native/GUI application was launched.

## Preservation and handoff

Before/after source51 checkpoint remains
2e11b4133570e9c1d9fdfe665ef60e44bb5c0b43d626f3a993544ebe70df5ab1.
HKLM64 ActiveRuntime stays D:/MetaXR/meta_openxr_simulator.json;
manifestSHAcb2e72efae6cdbf8d4dff4c47d38f990d2bfb88da0d6e8c28af4bc8b50cfc52d and
SIMULATOR.dll SHAee29a72c0f8ae78d0d6576b0c2409bb8ebe39832ebb7e1ad1313758c88e46891
remain unchanged; runtime PE remains AMD64/PE32+. Package/headers/library/loader hashes
also rechecked unchanged after execution; the original CRLF header bytes remain intact.
No environment, registry, ACL, security, runtime-setting, browser/trust or Git change.
Prior stage/QA/source evidence preserved. No unaffected application test/native QA rerun.
Counter remains the same owner-authorized cycle6; frozen105/anchor remain untouched.

Read stageb-preflight.json, stageb-child-identity.json, stageb-owned-process.json,
stageb-result.json, stageb-supervisor-result.json, stageb-after.json and
stageb-final-integrity.json for exact machine receipts. Stop here for Root routing;
no further repair or QA launch is implied by successful enumeration.
