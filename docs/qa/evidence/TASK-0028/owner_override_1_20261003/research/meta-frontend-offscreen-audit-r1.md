# Meta207 frontend/offscreen contract audit

Research-only, same override1/1; no runtime execution, installation, preference change or external contact. Native initial-view correction is approved independently. This audit does not claim Meta frontend acceptance.

## Exact configuration and observed runtime

Historical research `research/design-r1.md:8` abbreviated the installed config as offscreenTrue. Exact current provenance is `D:/MetaXR/config/sim_core_configuration.json`: `use_offscreen_mode` is boolTrue, `frontend_addr` is `[::1]:33794`, `use_batch_mode` boolFalse. SHA256 `3addd293c67e6f728da67d4a109208c0926d01d08e40ae54a8fc3e873caf1542`; last-write2026-09-21T12:21:44Z. This is a stored installed value, not a supported getter of every effective runtime option. Do not confuse it with Unity's unrelated offscreen rendering option.

Positive controlled run `qa/initial_view_diagnostic_1/runs/20261003T231745989821Z-bd0f08120b214302b6b656abfcda1ac9/kit_console.log` supplies stronger actual-use evidence:

- 257–260: default configuration path selected and this exact file loaded; persistent_data.json also loaded.
- 263: graphics interop through Vulkan compositor. 550–555: D3D12-on-Vulkan path selects RTX3070. This is Meta's internal graphics path, not a change of Kit's D3D12 binding.
- 546–550: runtime RPC server starts56124; frontend connection requested successfully and synchronization begins with peer `[::1]:56127`.
- 559–566: Meta creates session65537, loads ui.json, requests frontend connection again, propagates session state. 588: the offscreen debug-window implementation's `setSession()` completes. This corroborates that implementation was exercised; it does not declare its UI semantics or expose the effective bool value.
- 1032–1037: disconnect/cancel message occurs with destruction/server shutdown. It does not establish an earlier active-session frontend failure.

Public CLI discovery actually reports sole runtime `[::1]:56124`/runtime_id7353741105424947386; info reports runtime_connectedTrue/version207.0.0.18.123. Runtime RPC endpoint, sync peer and configured frontend address serve different roles; they are not interchangeable PID/session identities. No endpoint belongs to the owner window merely because it is localhost.

Known log-named files were read without mutation and output limited to offscreen/frontend/viewport top-level fields:

- `%APPDATA%/MetaXR/MetaXrSimulator/persistent_data.json`: SHA3b9c69c72147fd8c5491d2c37fc5e240738851ac81e40ebfbf855ddf59d6f4d8, last-write2026-10-03T23:18:16.747804Z; no matching top-level fields.
- `%APPDATA%/MetaXR/MetaXrSimulator/ui.json`: SHA4908fed3681341cb3d551825a9a3c76f81d4f357e794688636831d4465bbf380, last-write2026-10-03T05:58:36.227822Z; no matching top-level fields.

This bounded inspection does not prove absence of nested preferences, precedence/cache semantics or a public config override. No hidden RPC/parser/binary probe or broad persistent-data dump was performed.

## Public documented observation contract

[Meta standalone overview](https://developers.meta.com/vr/documentation/native/xrsim-intro/)196–260 documents the connected application's headset viewport, navigation Graphics panel containing graphics/compositor/layer information, Inputs Device info `Viewport`, and About runtime/session/file/extension information. [Getting started](https://developers.meta.com/vr/documentation/native/xrsim-getting-started/)159–166 says the application should appear after OpenXR instance creation and identifies About for runtime/file/graphics details. Neither inspected page defines `use_offscreen_mode` or supplies a supported switch for it. A ready window or post-shutdown About with no client cannot prove the active runtime's displayed content.

[Meta VR CLI environment documentation](https://developers.meta.com/vr/essentials/metavr-environment/)157–182 distinguishes frontend connection `--port` default33794 from `--runtime-addr`, and documents runtime info/status/list plus layer inspection prerequisites. Installed CLI help corroborates these controls. Its public command inventory does not provide an offscreen/viewport-mode setter. Preserve the existing owner frontend; do not launch/quit/replace it or activate a system runtime to solve an unproved attachment mismatch.

[Windows207 release notes](https://developers.meta.com/vr/downloads/package/meta-xr-simulator-windows/207.0/?view=full_width)73–74 advertise native H.264 composited recording and CLI/headless use. Actual controlled run's `meta_record.stderr` instead states `Error: this XR Simulator runtime does not support native MP4 recording`; CLI exit1 and absent MP4 are authoritative for this run. The runtime also advertises XR_METAX1_simulator_compositor_output_capture in its extension list, which does not establish that this CLI recording operation is available. Do not substitute private calls or label an unsupported recording PASS.

## Next candidate QA: observation only

Root can use observed UI controls while the revised candidate is actually output-ready: About runtime/API/library/config/session identities, actual Graphics panel/API/layer/image facts, and the Inputs Device info `Viewport` current value if exposed. Correlate UTC/session/actual native stereo image evidence and exact owner frontend identity with the public runtime endpoint. Do not guess selector IDs or change `Viewport`/preferences/layer toggles. About unavailable/no client during an active positive session is an attachment boundary; unavailable layer fields remain UNKNOWN, not zero submitted layers. Root's successful About observation after shutdown establishes UI accessibility only. Retain source/settings/process guards and bounded stop; no UI wait may delay cleanup.

## Local-only Meta question if frontend remains ready

For Windows MetaXRSimulator207.0.0.18.123 and metavr1.8.0.17.10, an OpenXR1.1.53 D3D12 Kit110.3/XRCore109.1 session produces actual distinct-eye1680x1760 scene images and native displayTrue, yet the existing Meta frontend stays at its ready screen. The installed config contains use_offscreen_mode=True/frontend_addr[::1]:33794; logs show config load, offscreen setSession and successful frontend/session synchronization requests. What is the **supported public frontend attachment/composited-display contract**, how is the current effective offscreen/Viewport choice read, and does this mode suppress or route the preview? Which documented process-scoped mechanism is supported if a different preview mode is needed without changing installed preferences or replacing the existing owner frontend? What exact public runtime/CLI capability explains unsupported native MP4 despite the207 release announcement and advertised output-capture extension?

Provide correlated active About/Graphics/CLI/session evidence if the owner later authorizes contact; no message/upload is authorized here. No supported preference/configuration correction is currently established. The existing native lifecycle fix proceeds; visible Meta delivery remains a separate required QA outcome.
