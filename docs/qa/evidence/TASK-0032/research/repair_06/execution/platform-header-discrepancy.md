# Stage1 platform header discrepancy — static resolution

The verified official package's platform header differs from the recorded exact-tag source solely by **114 CRLF versus LF line endings**. Research independently read the extracted file, counted every CR and LF, and converted CRLF to LF **in memory only**. The resulting whole-file byte count and SHA256 exactly match the preserved public-source receipt. Neither header nor any production artifact was modified.

| Provenance | Bytes | SHA256 |
| --- | ---: | --- |
| Verified package, raw CRLF | 4026 | `7dc30ad27f1082a71f84f5f5adf10762558fc9fe57fdc7628d796d22be3b0dbe` |
| In-memory LF conversion | 3912 | `a458ba5777415f2de518fdcdcc87fcf8651ba0468c9f69a101378672aad80946` |
| Previously receipted official exact-tag source | 3912 | `a458ba5777415f2de518fdcdcc87fcf8651ba0468c9f69a101378672aad80946` |

There are no lone CR or LF bytes in the package header. This is whole-content equality after that one specified normalization, rather than a selected-excerpt comparison or an assumed formatting difference. Raw provenance hashes remain distinct and must be retained in Stage2 inputs; do not silently replace the package hash with the source hash.

The [public release1.1.63 header](https://raw.githubusercontent.com/KhronosGroup/OpenXR-SDK/release-1.1.63/include/openxr/openxr_platform_defines.h) still defines Windows `XRAPI_CALL` as `__stdcall`, `XRAPI_PTR` as `XRAPI_CALL`, and `_WIN64` pointer size as8. CRLF introduces no declaration or calling-convention difference. The core `openxr.h` has already matched the exact-tag source's raw hash; this platform discrepancy does not change the grounded `XrExtensionProperties` or enumeration declaration. Runtime structure validation before DLL loading remains mandatory under the finite plan.

New static receipt: `platform-header-discrepancy.json`, SHA256 `3fb629c4035b0da8c44e00da78f0149a08155f33877d477f0be16b6b8a9a4524`. Original `khronos-public-header-proof.json` is unchanged. A bounded exact-source refetch encountered the socket sandbox restriction; no retry, escalation or workaround was needed because the normalized whole-file hash matches the preserved independently fetched public source.

Recommend Root review of the explicit two raw hashes and this normalization proof before separately approving the public ctypes fallback. Research has not loaded a DLL, compiled, enumerated, launched an XR session, changed settings, or repaired source. This resolves the static provenance discrepancy; it does not establish Meta extensions or Chrome compatibility. Same cumulative cycle6 and frozen105 obligations remain in force.
