# TASK-0031 independent QA cycle0 — FAIL

**FAIL at Tier3: required actual Meta scenario selection is unavailable.** Recommendation: **DESIGN_ERROR**, because the API-only design supplies no participant selection interaction for the owner’s newly required actual Meta flow. This is not evidence of an underlying START/RESET/ABORT code defect. Initial QA consumes zero repair cycles; Root owns classification/routing.

## Failure and actual Meta evidence

Run `meta_cdddffd80b664bb9bdd06fe1f83f1a8f`, owned Kit PID33436, 2026-10-07T19:42:21Z. Expected: use the installed Meta OpenXR Simulator interface to select an approved LLM-PDA scenario and observe the authoritative result. Failed assertion: `review.selection_executed is True and review.meta_ui_has_scenario_selection is True`. Both observed values were false.

The actual native connection succeeded: public XR enabled, viewport enabled and display enabled were true; OpenXR session65537; head pose validity flags196623. Root independently captured the existing Meta frontend through Computer Use; QA independently viewed the captured PNG. The real cockpit, highway and vehicles were visible in the left-eye viewport. Only Meta device/controller/tracking/runtime/environment controls were exposed, with no LLM-PDA scenario catalog/select control. The existing user Meta process was preserved. No global toggle/settings/pose changes, fake selector, or Node/desktop/API selection substituted for Meta input.

Reproduction: use the accepted pinned Kit110.3 XR application with original scene and explicit v3 gateway, call the accepted adapter’s public `start_viewing()`, await actual XR/session/head/display, then inspect the existing Meta frontend. See `native_meta.py`, run `launch.json`, `meta_view_ready.json`, `native.json`, `failure.txt`, and `../orchestrator/meta_ui/during_connection.png` / `inspection_complete.json`. `meta_selection_source_gap.json` records exact source hashes: LifecycleClient is an API-only module, the accepted Meta adapter owns viewing with `gui/layers=[]`, and the unaccepted Task2 browser client explicitly has no scenario selector or trial controls. No accepted source was edited.

## Executed validation

- Independent frozen Pre-QA **99/99 PASS**, original externally supplied anchor canonical SHA256 `2608d3d2daabd92a26563b3fa4a666d3a92702903b89cf1df76725f4b647304f`; tuple and obligation equality verified independently. Exact21 candidate files match checkpoint SHA256 `85ca31cb1cc63082a4c832fd114fcb358db4d82e9ec7c7d6775e6e13ec9b8465` before/after.
- Tier1 **PASS**: fresh validate_project, validate_usd_paths(original scene), full unittest discovery **453 tests**, build_extension, and all legacy/new JS **17 tests**. Every command exited0. Exact commands/full logs: `tier1_commands.json` and associated `.log` files. Loader default v1/v2 rejection of3, explicit v3/marker startup and launcher restoration were included in fresh tests; actual native startup separately proved explicit3. No prior PASS reused.
- Tier2 **PASS**: `smoke_6451cb86dee2445da73302fc25aaff98`, Kit27708,20 checks, natural exit0. Same editor-owned service, real PhysX ego, verified-TLS production LifecycleClient hello/status and durable rejected unprepared START (`IDLE`, `not_ready`), matching native intent/outcome; original local prepare/start/reset, two public render barriers, writer/subscription/worker cleanup.
- Tier3 original native control/scientific feature portion **PASS**: `feature_c2ba57a52e8d49b38af3785801bd0475`, Kit6316,55 checks, natural exit0.64 exact safe wire replies;16 lifecycle receipts correlate exactly with16 durable journal outcomes, typed request/session/sequence/receive-clock schema and matching intent/outcome provenance. Actual prepared START; deterministic RESET after3 updates (time0/empty events/HMI/perception/prepared transforms); ABORT/finalized logs; natural COMPLETE while runtime remains RUNNING mapped COMPLETED. Fresh unchanged approved early-TOR fixture with saved fixed-visual/no-warning conditions, real scheduler TOR3s/end+8s, automation release, actual frozen HMI plan, warning clearing and log no-overwrite. Catalog/selection/repeat/unknown/load rejection, freshness/context/local-source/permission/live-mode cases remained safe. See native/client JSON, command journals, baseline samples, captures and copied trial logs.
- Added Tier3 actual Meta connection **PASS**; actual Meta-originated scenario selection **FAIL**. No Tier4 executed after the first required failing tier.

The production JS client ran in Node24.19.0 at the recorded pinned `node/bin/node.exe`, with the diagnostic ws adapter, exact HTTPS Origin, compression disabled, ephemeral public CA via NODE_EXTRA_CA_CERTS, and certificate verification enabled. These are native WSS control round-trips, not browser/headset/CloudXR-media evidence. Separate actual installed Meta OpenXR Simulator view delivery is now evidenced; physical Quest, WebXR browser interaction and CloudXR media remain NOT_EXECUTED.

## Required unexecuted coverage

- Actual Meta-originated approved scenario selection and resulting authoritative receipt (attempt blocked: no participant scenario selector exists).
- Tier4 full current v3 TLS/HTTP/auth/frame/version/rate/queue/TTL/replay security regression and live forbidden-event sentinel with positive controls.
- Tier4 three reconnect/disable-enable/shutdown resource cycles with one audit writer and no stale mutation; stage replacement/no-stage cancellation drain.
- Tier4 independent pre/post-mutation audit I/O fault injection, truthful accepted/audit-failed outcome, fatal latch across reconnect/stage/re-enable and bounded failed ownership.
- Tier4 bounded attempt/file/ticket/queue exhaustion and reserved denials; admitted provenance retained through cancellation/close/overload.
- Tier4 actual final TLS receive clock versus deliberately delayed owner handoff; wrong-session/replayed/authenticated denial provenance and no automatic mutation resend.
- Tier4 final native confidence gate.

Offline implementation tests exercised portions of these cases, but do not replace required independent/native Tier4 evidence. No overall acceptance criterion is weakened and no required NOT_EXECUTED case is labeled PASS.

## Cleanup and preservation

`final_cleanup.json` proves all three owned Kit process identities absent, port19443 has no listener, all ephemeral credential directories removed, and the existing user Meta process identity preserved. Smoke and control-feature runs exited naturally0. The Meta run exited naturally1 solely for the explicit QA selection assertion; public `stop_viewing()` completed, XR/display disabled, gateway writer/workers/subscription released, stage closed without saving, and no forced termination, native error or vendor assertion occurred. No production repair, source/vendor/settings workaround, commit, push or merge was performed.

All21 source hashes and original USD SHA256 `22ec6c5951943de46c3c1cacf11971486def1b31194f1ee241dc12b9d20a1266` remain unchanged. Read-only preservation audit passes4,982 protected artifacts, out-of-scope source and prior refs (`preservation_readonly.json`). All earlier Task2/3/4/5 and current Research/Implementation/Root evidence remain intact. Full raw native, Python and JS logs remain on disk in this cycle.
