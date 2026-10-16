# XR Integration Task6 — QA-approved candidate

Independent QA4 PASS; manual acceptance pending. QA4 changed only new QA helper/evidence and task administration, preserving all21 production source bytes. The old v1 assertion incorrectly expected an outcome wrapper. The corrected check requires v1's exact direct snapshot and retains v2's exact wrapped participant status.

## Architecture

CloudXR retains media streaming. Authenticated verified-TLS WSS carries bounded version3 control envelopes through the transport-agnostic narrow gateway to the same editor-owned StudyService/PlatformRuntime. START/RESET/ABORT have structured outcomes, replay/session/lifecycle protection and bounded durable operational audit through existing logging factories. Protocol/transport contains no simulator business logic. No new simulator lifecycle, direct USD/physics control, generic Kit dispatch or participant identity was added. Existing v1/v2 profiles remain unchanged and audit-free.

## Exact changed source files

- `app_exts/llmpda.xr.gateway/llmpda_xr_gateway/host.py`
- `app_exts/llmpda.xr.gateway/llmpda_xr_gateway/protocol.py`
- `app_exts/llmpda.xr.gateway/llmpda_xr_gateway/session.py`
- `app_exts/llmpda.xr.gateway/llmpda_xr_gateway/dispatcher.py`
- `app_exts/llmpda.xr.gateway/llmpda_xr_gateway/wss.py`
- `app_exts/llmpda.xr.gateway/llmpda_xr_gateway/extension.py`
- `app_exts/llmpda.xr.gateway/llmpda_xr_gateway/lifecycle.py`
- `extension/llm_pda.simulator/llm_pda_simulator/study_service.py`
- `extension/llm_pda.simulator/llm_pda_simulator/experiment_logger.py`
- `extension/llm_pda.simulator/llm_pda_simulator/xr_command_audit.py`
- `clients/xr_gateway/protocol.js`
- `clients/xr_gateway/wss_transport.js`
- `clients/xr_gateway/lifecycle_client.js`
- `clients/xr_gateway/tests/lifecycle.test.mjs`
- `tools/create_xr_gateway_credentials.ps1`
- `tools/launch_xr_lifecycle.py`
- `docs/XR_LIFECYCLE_CONTROLS.md`
- `tests/test_xr_lifecycle_receipts.py`
- `tests/test_xr_command_audit.py`
- `tests/test_xr_lifecycle_dispatcher.py`
- `tests/test_xr_lifecycle_session_cleanup.py`

The approved .gitattributes append preserves candidate bytes. Task6 manifest and Task6 evidence are separate administrative files. Pre-existing Task2 and unrelated dirty files are excluded.

## Validation

Fresh QA4: original frozen gate99/99, project/USD validators,453 Python tests,17 JavaScript tests, extension build,21 native compatibility/readiness/cleanup assertions. Verified-TLS production Node clients connected to pinned Kit110.3 and the actual editor service. V1 direct status, v2 safe wrapped status and explicit restored-v3 status/safe rejection all passed. Kit exited naturally0; subscriptions/workers/claim/port/credentials cleaned up.

Preserved PASS_REUSED: seven QA3 native functional phases348 assertions plus16 real-journal checks, including actual START/RESET/ABORT, deterministic reset, replay/reconnect, scientific regression, audit faults, security sentinel and bounded shutdown. Raw profile hashes differ only in the documented viewport compile-count output and are recorded honestly under the one-cycle guarded compatibility decision. No browser/headset/media/interface acceptance claim.

## Manual acceptance

Use docs/XR_LIFECYCLE_CONTROLS.md for the external authenticated v3 configuration and lifecycle launcher. Run the existing desktop simulator, connect the production LifecycleClient, prepare an approved scenario through existing service/desktop controls, and check START/RESET/ABORT receipts against authoritative desktop status. Confirm replay rejection, one durable command outcome, clean reconnect/shutdown and ordinary desktop behavior afterward. Do not put private keys/grants into Git or URLs. Inspect DIAGNOSTIC_DIR/xr_control and local native/client receipts; journal paths never appear on wire.

The task is ready for manual acceptance, not merged or tagged. New adjacent LATEST_QA_CHECKPOINT.json retains the exact evidence needed for future impact-based reuse.
