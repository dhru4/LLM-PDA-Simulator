# TASK-0029 repair 2 implementation

**READY_FOR_PRE_QA: YES.** This implements the section23 approved public callback-phase repair. Independent native QA remains required.

The gateway extension now takes its single owned pop subscription from `get_post_update_event_stream()`. Its existing bounded dispatcher consequently runs after the manager's ordinary update callback, avoiding a subsequent same-frame manager tick while a RESET timeline stop is deferred. No dispatcher, host, protocol, simulator lifecycle, timeline ownership or scientific semantics were changed. No manual timeline commit or callback priority was introduced.

The new lifecycle regression invokes the actual `GatewayExtension.on_startup` and `on_shutdown` with the real `GatewayOwner`, injecting a test server and Kit stream only. The ordinary-update accessor fails the test. It verifies the post-update subscription name, the same borrowed service, one live subscription/server, duplicate-owner refusal, exactly one unsubscribe, no business mutation and three enable/disable cycles. Existing frozen cases remain intact.

Only two source/test files changed relative to the repair1 checkpoint:

| File | SHA-256 |
| --- | --- |
| `app_exts/llmpda.xr.gateway/llmpda_xr_gateway/extension.py` | `9d8bf02885579db44d4f7ca8ee4d7937bfe653d7e0c329e007e0fde791039124` |
| `tests/test_xr_gateway_lifecycle.py` | `b9ed7fb936f0d4c8973e8674026abc34aff14cd400450b7284d0fc73fa7fb9e8` |

`source-checkpoint.json` records all23 candidate hashes. `changed-files.json` records the two-file delta. `source-checkpoint-after.json` confirms all23 remained unchanged through final validation.

| Check | Result / log |
| --- | --- |
| Six focused gateway suites | 23 tests PASS,3.640s; `focused.log` |
| Production JavaScript suite | 5 tests PASS; `js.log` |
| `python tools/validate_project.py` | Exit0; `validate_project.log` |
| `python tools/validate_usd_paths.py scenes/highway_v4_physics.usda` | Exit0, USDA text fallback; `validate_usd_paths.log` |
| `python -m unittest discover -s tests -v` | Exit0,413 tests PASS,40.329s; `unittest_full.log` |
| `python tools/build_extension.py` | Exit0; `build_extension.log` |

No implementation repair check failed. No native QA, commit, push or merge was performed. Prior QA/research/implementation evidence and frozen64 authority remain unchanged. No known blocker or design deviation. Root owns the next anchored Pre-QA run and independent QA cycle2; this work does not increment the already-counted repair2/3 again.
