# TASK-0031 implementation handoff

**READY_FOR_PRE_QA.** The R1 implementation and approved explicit-v3 configuration clarification are complete within the exact 21 source paths. Root independently runs the frozen 99-obligation Pre-QA gate; native QA has not been run by Implementation. No commit, push or merge. Baseline remains de8f3f4d84645aa5ed1cfa5752a4c542fef28793 on codex/xr-task-06-lifecycle-controls.

## Behavior and ownership

V3 pins envelope/subprotocol/session and returns correlated exact lifecycle receipts. The existing StudyService remains sole lifecycle authority; all simulator observations/calls remain on the Kit owner/post-update context. V1/v2 schemas/defaults/client behavior and accepted tests remain unchanged. The existing StudyService and ExperimentLogger modifications are additive static factories only; scientific file schemas and runtime/scenario/physics/HMI/Condition behavior are untouched.

The existing logging architecture now supplies a typed operational journal: exclusive random file, bounded writer/tickets/records/attempts/file, flush+fsync acknowledgement, no participant context requirement, no credentials/raw exceptions on wire or journal. Server clocks are sampled at TLS receive completion before parsing/queueing; no synchronization/latency/physical-onset claim. Immutable trusted connection provenance survives permission/replay/wrong-session/rate/TTL/revision/overflow/disconnect/stage-loss cancellations. Intent durability is followed by fresh owner admission, one existing service call, and outcome durability before a durable receipt. A service-success/outcome-disk-failure receipt retains accepted=true and actual state, says audit=failed, closes after its final receipt when deliverable, and latches remote mutation admission closed. It never retries or rolls back. A last admitted journal reservation may complete even when new admission capacity is exhausted.

The owned shutdown stops WSS within its existing five-second bound and drains cancellations/frozen executed outcomes and closes the writer within an additional five seconds without lifecycle calls or further Kit updates. Broken/stuck storage retains failure ownership and incomplete records; no false zero-resource or power-loss immunity claim. Desktop/v1/v2 do not open the audit writer.

## Approved compatibility clarification

The shared load_config(path) default still admits only v1/v2. Strict expected_version=3 requires exact config3. Absent LLMPDA_XR_CONTROL_VERSION retains the accepted one-positional startup loader seam; exact marker3 invokes the explicit keyword pin, and other markers reject. The new lifecycle launcher scopes marker3 around gateway delegation and restores the parent's exact prior value/absence in finally, including exception/dry-run. Auth/TLS/private config checks remain mandatory. New frozen tests cover default/pin/marker/startup/audit-factory/environment restoration without modifying any accepted test.

## Validation

Final run02: 20 focused Python cases PASS (0.574s); all 17 JavaScript cases PASS (the unchanged old 11 plus six lifecycle); full unittest discovery 453 PASS (44.231s). Project validation, USD-path validation and extension build all exit0. Exact commands, runtimes and complete exits are in results-02.json; complete raw logs use *-final-02.log. All before/after source hashes match and no source edits overlapped final validation. All accepted legacy tests ran in the final full suite.

The run01 failure is retained: full453 had exactly one failure because the candidate had widened the old default loader to v3, conflicting with a protected accepted test. Root approved the narrow explicit opt-in clarification; run02 passes the same unchanged test. This occurred before initial QA and consumed no QA repair cycle. No earlier failed log/checkpoint/manifest finding was rewritten.

Prerequisites: Python C:/Users/Dhru/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe; Node24 from the installed runtime; existing TLS regression uses installed public websockets12 through XR_GATEWAY_WEBSOCKETS_PATH when needed. The verified local package is C:/Users/Dhru/AppData/Local/ov/data/exts/v2/omni.kit.pip_archive-02f133f0ec657f1a/pip_prebundle. No vendor dependency was changed. New fault tests use only the explicit local CommandAudit.for_tests directory/open/fsync/name/limit injection seam.

No remaining design blocker. Root-owned .gitattributes and preexisting unrelated .gitignore are excluded from the implementation delta. Accepted evidence/tests and unrelated Task2 files were not edited. The external anchor and frozen authority were not modified; run_checks.py validates the independently supplied literal handoff SHA but does not run/generate the Pre-QA gate or derive authority from candidate data.

## Exact source bytes

Final checkpoint file SHA-256: `85ca31cb1cc63082a4c832fd114fcb358db4d82e9ec7c7d6775e6e13ec9b8465`.

| Path | SHA-256 | Bytes |
| --- | --- | ---: |
| app_exts/llmpda.xr.gateway/llmpda_xr_gateway/host.py | ac63031b3317b874d618126d93f2dfe43f79c6246f87420cc9fd2cfe845d6ca9 | 17160 |
| app_exts/llmpda.xr.gateway/llmpda_xr_gateway/protocol.py | 77fa3ba1d4cebd60e8ed53523e5f2f4a376990abde0258bc72c78e6e75e8e178 | 12194 |
| app_exts/llmpda.xr.gateway/llmpda_xr_gateway/session.py | eac778c9bc17a5d124f45423228c872fedafcf36ea0f34bfc9d5feba64f9cfd4 | 4910 |
| app_exts/llmpda.xr.gateway/llmpda_xr_gateway/dispatcher.py | 06d572248428ab7336ee4d3ed8e5daf99ccfac039ed07a8c39a3d83d448204ef | 8903 |
| app_exts/llmpda.xr.gateway/llmpda_xr_gateway/wss.py | d9cadda06e33a2f4655460ee65c2534d317c9480416ae975d3b816f6799fde97 | 13630 |
| app_exts/llmpda.xr.gateway/llmpda_xr_gateway/extension.py | 16d5ec4d9c204eba416e18b0cca3be9f1fd645bc7ded8e7cf62e5f7bf128b558 | 7049 |
| app_exts/llmpda.xr.gateway/llmpda_xr_gateway/lifecycle.py | d0db439cbff20f023656578eec359f4c5dd236bacbb9a3bf466c71da6e07efcf | 13011 |
| extension/llm_pda.simulator/llm_pda_simulator/study_service.py | 61b6d95a5ab1984a4b04b9a65c0d53eaca8a900e2c09971061c715f0a150a74d | 20857 |
| extension/llm_pda.simulator/llm_pda_simulator/experiment_logger.py | d371fa28fdb8424242e9f6c8e2628da2af8dba21718fc5cf2ef410d0fadceafe | 37253 |
| extension/llm_pda.simulator/llm_pda_simulator/xr_command_audit.py | 0d4bc1a899cf82e2dd5da94cd2776dbd5956cc19ed0a65331013b1ded868271f | 8957 |
| clients/xr_gateway/protocol.js | fa8b7d1af3ad3698e6dd759e4b14807b21dacf8ce6d912440d6d5da53e815c77 | 9457 |
| clients/xr_gateway/wss_transport.js | 5ea8a1a7b800712b902460d4645272ae38091a2f287300376b7b5ef7e1ac2bef | 5912 |
| clients/xr_gateway/lifecycle_client.js | a3850f13c14f207461847532c7b3198cee720fcaafe8e81cab93553d8e02f2a8 | 1385 |
| clients/xr_gateway/tests/lifecycle.test.mjs | 536bf9d79ec5eb5b632a22c1edaefd0d2bbe0e643892cb675c5cfa47ed50c9ab | 5368 |
| tools/create_xr_gateway_credentials.ps1 | 9bd00124450db657fe81f7976f8dc568494a1e15d2511303f84727c8c4a85fde | 6421 |
| tools/launch_xr_lifecycle.py | 211b572ab894045b2ad5274cef4967d3821b16f1debcd80ee5cfa56708fbd5ab | 1316 |
| docs/XR_LIFECYCLE_CONTROLS.md | c8f5ca56f8bf761cb761055a13eb3f2135062d017559e1971f1ea4c3a7e3b90e | 6591 |
| tests/test_xr_lifecycle_receipts.py | 60380e9d3ca98499ffbad1031886e8beae1a2d605fda17ce611469f2737095bd | 8405 |
| tests/test_xr_command_audit.py | f425b6cd94fa0c828b1443dce4ccf4a60b7fdc79a93393780a86e90922ffcb77 | 7724 |
| tests/test_xr_lifecycle_dispatcher.py | e7e9acb424689c632e475346b937221a8f25574860e5112ce8aa778ffdd6e3ea | 5573 |
| tests/test_xr_lifecycle_session_cleanup.py | ccf062fb9c836f74dd81c98cf9f3f113774482587d58c34c614f8efcfe688951 | 9008 |
