# Same cycle6 — post-enumeration compatibility decision

**BLOCKED_VENDOR_COMPATIBILITY: no verified supported installation/update remedy was found. Proposed production change scope remains empty.** This is a finite decision after the approved public diagnostic, not another native test or repair attempt.

## Actual evidence

Implementation's `stageb-result.json` records two successful public enumeration calls, each result0, count86; the supervisor records natural exit0 in0.5s without timeout. The observed aggregate has `XR_EXT_win32_appcontainer_compatible=false`, `XR_EXT_hand_tracking=true`, `XR_EXT_hand_interaction=true`, and `XR_MSFT_hand_interaction=false`. Research read these receipts; it did not execute the probe. Selected Meta manifest/runtime and all51 source hashes remained unchanged in the before/after receipts.

The existing operator-provenance console observations are mode-only `isSessionSupported('immersive-vr')=false` and Chromium's “No runtimes supported the requested configuration” text. They identify failed basic runtime admission; they do not independently reveal Chrome's actual service token or the exact native failing call. The public loader's NULL-layer result aggregates allowable implicit-layer/runtime/loader extensions. Do not describe it as a sandbox-specific or runtime-only measurement.

## Exact Chromium154 contract and limits

The already-receipted [exact154 OpenXR Windows helper](https://chromium.googlesource.com/chromium/src/+/refs/tags/154.0.8037.98/device/vr/openxr/windows/openxr_platform_helper_windows.cc) tests its current process token and requests `XR_EXT_win32_appcontainer_compatible` **when running in an AppContainer**. The source comments identify instance/system initialization failure if the runtime cannot execute there. It uses D3D11. OpenXR is enabled by default on Windows builds with ENABLE_OPENXR, as recorded in the earlier exact-tag features receipt.

Two new finite static receipts qualify the normal sandbox route: [utility sandbox delegate](https://chromium.googlesource.com/chromium/src/+/refs/tags/154.0.8037.98/content/browser/service_host/utility_sandbox_delegate_win.cc) `GetAppContainerId` returns an ID for `kXrCompositing` unless `app_container_disabled_`; [Windows sandbox policy](https://chromium.googlesource.com/chromium/src/+/refs/tags/154.0.8037.98/sandbox/policy/win/sandbox_win.cc) assigns its `cr.sb.xr` profile and XR capabilities. This is public normal/conditional behavior, **not observation of the historical service token**, a guarantee of a particular build/policy, or authorization to disable that branch. The missing extension is a concrete prerequisite gap on that normal AppContainer route and is consistent with the failed basic mode admission. It does not prove it was the sole historical cause. Hand extensions' presence does not establish negotiated WebXR hands or a working session.

## Finite official Meta remedy search

The current [Meta Windows download/release page](https://developers.meta.com/vr/downloads/package/meta-xr-simulator-windows/) lists207.0, updated September24,2026. Its documented additions cover Look and Pinch, camera hands, recording and other simulator changes; it supplies no Chrome/AppContainer installation or extension-support contract. The [release index](https://developers.meta.com/vr/release-notes/) also lists that Windows207 release; no newer simulator remedy was established from it. These pages do not establish that reinstalling207 or an unknown version adds the missing extension.

The current [native getting-started guide](https://developers.meta.com/vr/documentation/native/xrsim-getting-started/) says applications must use supported extensions, and device profiles affect advertisement. It documents standard runtime activation, already satisfied by the current selected manifest. It provides no AppContainer-compatible profile or Chrome remedy. Do not guess a device switch, activate a runtime again, or run another session to hunt profiles. Search absence here is not a claim that Meta has no private/future remedy or that all browser/runtime combinations are impossible.

## Smallest actionable next step

Root can present the bounded `meta-support-question.md` draft to the owner for vendor compatibility clarification. Required response: exact supported Meta Windows package/build/profile and installation procedure that advertises and implements the AppContainer extension for Chrome154's standard sandbox/D3D11 route, with local+hand-tracking support; or an explicit statement that this pairing is unsupported. If207 should supply it, request a documented read-only diagnostic of the current advertisement/discovery mismatch. A vendor-confirmed, independently reviewed deployment remedy could then be scoped without app/scientific changes. No update/reinstall/profile change is currently justified merely by speculation.

The minimum unresolved causal evidence is Chrome's actual XR-service AppContainer/discovery failure reason, obtainable only through a supported vendor/public read-only diagnostic allowed by the environment. No blocked internal-page workaround is proposed. The compatibility question remains actionable without that datum because a concrete prerequisite is missing from the measured ordinary loader advertisement.

Preserve normal sandbox, required hands, participant copy/EXIT/Prepare, existing media/control protocols, frozen105 authority, previous QA and accepted science. No native/session retry, production/test mutation, vendor contact/upload or new cycle by Research. Independent Meta visual/head-look/pinch, browser/media and all other frozen QA remain required after a concrete reviewed remedy; this diagnostic grants no PASS or waiver.
