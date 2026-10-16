# XR Integration Task 4 — manual acceptance candidate

Independent Omniverse QA cycle3 PASS. Task29 is READY_FOR_USER, not manually accepted or merged. Branch: `codex/xr-task-04-protocol-gateway`, based on accepted `xr-integration` d46d3e4. Task2 remains unaccepted. Prior failures, raw logs and accepted evidence are preserved.

## Architecture and scope

CloudXR retains XR media. Control/status uses client -> authenticated TLS/WSS -> strict bounded v1 protocol/session validation -> transport-agnostic bounded dispatcher -> one Kit post-update callback -> narrow host facade -> the existing editor-owned StudyService/PlatformRuntime. No network-selected Kit event, arbitrary code/method/path/USD operation, parallel simulator lifecycle, vendor/private API or scientific change. Protocol/session/host layers can remain when a future supported opaque-data transport replaces WSS.

Supports hello/connect, status, paged local scenario/demo catalog, selection, START, RESET, ABORT and correlated result/error. Permissions are explicit. START requires existing local warning preparation. TLS only, short-lived grant, fresh sessions/nonces, sequence/request replay rejection, bounded wire/payload/queues/rates/work and deterministic teardown are enforced. The supported post-update phase prevents the extra same-frame simulator step found in initial native reset QA.

## Validation

Frozen Pre-QA64/64, all four required commands,413 Python tests and5 JS tests pass. Native Kit110.3 with production JS in Node24 verified TLS exercised all commands, errors/readiness, exact reset, real scheduled TOR/visual HMI/no-warning/completion/logging,26 security cases, zero forbidden WSS events at a live Kit sentinel with two positive controls, three reconnect/re-enable cycles, stage recovery and final confidence. All three native processes exited naturally0; owned resources and ephemeral credentials are cleared. See `../../qa_cycle_3/report.md` and verdict.json.

The exact existing early-TOR diagnostic was run unchanged as a test input, with fresh Task4 WSS evidence; no study TTC threshold or accepted Task3 evidence changed. The saved driving scenario was assessed on actual conditional eligibility. Node/WSS QA does not establish browser/headset/media qualification. WSS does not disable NVIDIA's stock CloudXR event relay.

## Manual acceptance

1. Review `docs/XR_PROTOCOL_GATEWAY.md` and the independent cycle3 report. Use this branch's source; the normal core extension build remains `dist/llm_pda.simulator-0.8.0.zip`, but the gateway is the separate additive `app_exts/llmpda.xr.gateway` component.
2. Follow the guide to create fresh credentials in a new external private directory, configure exact HTTPS Origin/Host, explicit permissions and locally approved catalog/context, and launch with `tools/launch_xr_gateway.py` against the pinned Kit110.3 runtime. Keep credentials out of source, URLs and logs; use a trusted certificate without bypassing verification.
3. Open the existing editor service through normal local setup. Connect the production `clients/xr_gateway/wss_transport.js` client, inspect status/catalog, select an approved entry, perform the normal local warning preparation, and verify START, RESET and ABORT results. Check that a stale session cannot control the next trial and that reconnect/disable-enable leaves one owner.
4. Shut down/dispose the client and gateway and clean the external credential directory using the helper. Explicitly accept or reject XR Task4. Acceptance is still required before integration; no merge or validated tag is authorized by this handoff.

## Exact implementation/test/documentation files

- `app_exts/llmpda.xr.gateway/config/extension.toml`
- `app_exts/llmpda.xr.gateway/llmpda_xr_gateway/__init__.py`
- `app_exts/llmpda.xr.gateway/llmpda_xr_gateway/dispatcher.py`
- `app_exts/llmpda.xr.gateway/llmpda_xr_gateway/extension.py`
- `app_exts/llmpda.xr.gateway/llmpda_xr_gateway/host.py`
- `app_exts/llmpda.xr.gateway/llmpda_xr_gateway/protocol.py`
- `app_exts/llmpda.xr.gateway/llmpda_xr_gateway/session.py`
- `app_exts/llmpda.xr.gateway/llmpda_xr_gateway/wss.py`
- `clients/xr_gateway/package.json`
- `clients/xr_gateway/protocol.js`
- `clients/xr_gateway/tests/gateway.test.mjs`
- `clients/xr_gateway/wss_transport.js`
- `docs/XR_PROTOCOL_GATEWAY.md`
- `extension/llm_pda.simulator/llm_pda_simulator/extension.py`
- `extension/llm_pda.simulator/llm_pda_simulator/scenario_editor.py`
- `tests/test_xr_gateway_dispatcher.py`
- `tests/test_xr_gateway_host.py`
- `tests/test_xr_gateway_lifecycle.py`
- `tests/test_xr_gateway_protocol.py`
- `tests/test_xr_gateway_session.py`
- `tests/test_xr_gateway_wss.py`
- `tools/create_xr_gateway_credentials.ps1`
- `tools/launch_xr_gateway.py`

Task-specific manifest, research, preservation records and QA artifacts are additional changed files under `docs/tasks/active/TASK-0029-xr-task-04-protocol-gateway.md` and `docs/qa/evidence/TASK-0029/`. Ignored raw logs and synthetic CSV/event outputs remain preserved on disk under the normal repository exclusion policy. Unrelated Task2 files and .gitignore are excluded from staging.
