# TASK-0030 independent QA repair cycle 1

**FAIL — TEST_ERROR / required coverage incomplete.** Fresh Tier1 and exact failed native smoke pass. Tier3 stops at the initial no-service status request because the QA client incorrectly requires a successful Promise instead of accepting and checking the structured safe unavailable error view. No production regression is established by this failure. No further native tests were executed after it; Tier4 remains NOT_EXECUTED.

## Fresh admission and Tier1

Independent frozen gate72 PASS using external read-only task30-xr5-preqa-anchor.json and Root-supplied canonical SHA256 `2f468625d90d428190e043a040d6a6ef36cbc293c56066ab0e7beaab0ddf1eb1`. Original checkpoint file SHA256 `01907d44a1de5a854fb066536caa5ea2b1f97d7e22cb341bec018319864c3268` verified, all19 production paths unchanged before/after. No previous PASS was reused.

All four required commands and legacy/new JS suites freshly pass:433Python tests,11JS tests, every exit0. Exact commands/raw output: tier1.json and adjacent logs. Gate/checkpoints: pre_qa_independent.json, source_checkpoint_before.json, source_checkpoint_after.json. Current branch remains codex/xr-task-05-status-scenario-selection from accepted3d071404066b6849c418d2b956b7f9f753851a9f.

## Exact previous smoke failure retest

Run `smoke_bf67c1119fcb4fed86ab16c9469936c0`, owned Kit33348. All original14 operational assertions plus two bounded real NEW_FRAME barriers PASS; natural process exit0, no Error/native assertion/Traceback. Original source scene, ego, same editor-owned StudyService, nativev2 production ParticipantClient verifiedTLS hello/safe status, localprepare/start/reset, workers/subscription teardown, borrowed-service survival and unsaved stage closure all executed. Helper/input hashes frozen; production_import_preflight.json proves exact import resolves to the real repository participant_client.js before launch, avoiding Research's relocated-import error.

Approved public UsdContext.next_frame_async(viewport,n_frames=2), each timeout30s, returned after8.421s after-open and0.047s before-close. Same stage/context, viewport_handle0; public XR enabled/display flags false before/after. No renderer/profile/parallelStartup/fastShutdown setting changed, no fixed delay or suppressed assertion. This is actual successful smoke evidence; it does not prove complete vendor TaskGroup quiescence or establish the original failure's cause. Research's naturalexit1 partial diagnostic was not counted as QA.

## Tier3 failed QA expectation

Run `feature_5ad5691ac9da4cdfa86ca1c85b07ae47`, owned Kit16124. Fresh pinned Kit/native gateway, no initial editor-owned service as intended, actual production ParticipantClient/verifiedTLS. Hello succeeds with version2 and configured command list. The following status request returns the correlated v2 structured error at2026-10-07T05:43:16.102Z:

```json
{"code":"unauthorized","host_revision":0,"status":{"connected":true,"scenarioLoaded":false,"ready":false,"running":false,"completed":false,"aborted":false,"startAllowed":false,"resetAllowed":false,"selected_id":null,"reason":"unavailable"}}
```

The independent wire inspection passed exact safe fields/types and absence of private context/source/error/grant canaries. Production ParticipantClient properly rejects the request Promise with Error('unauthorized') while processing the safe error view. The QA status helper awaited only success; its outer catch recorded FAIL before local service binding or any selection. Native helper then asserts `production_participant_feature_complete`, observed Node exit1. Full wire/error/native traceback is preserved in client.json/native.json/client.log/console.log/kit.log.

The frozen no-service criterion requires fail-closed safe flags and safe response families. It does not require status success when no existing service is bound. Host's initial permission policy is empty until binding, so the current code's error is consistent with fail-closed policy and carries the required unavailable view. QA's success-only assumption was unjustified. Recommend TEST_ERROR, not a candidate repair. Any future Root-authorized helper should explicitly verify the expected structured denial and exact safe view for this boundary, preserve all other required criteria, and then bind the existing owner and reconnect. This report does not waive remaining testing or claim overall PASS.

## Coverage and cleanup

| Gate | Current result |
|---|---|
| Independent authority/source and fresh four commands/JS | PASS72/19/433Python/11JS |
| Exact failed smoke with original operations and natural clean exit | PASS |
| Initial v2 no-service hello/error privacy observation | Observed safe; enclosing QA test failed on wrong success-only expectation |
| Remaining participant flags/catalog/selection/repeat/loadfailure/readiness/context/permission/source/terminal/actions | NOT_EXECUTED after Tier3 failure |
| Full native TOR/HMI/complete/reset/abort baseline | NOT_EXECUTED; smoke localstart/reset only |
| Tier4 security/bounds/replay/sentinel/threecycles/stagerecovery/confidence | NOT_EXECUTED |
| Browser/headset/media | NOT_EXECUTED, out of admitted Node control-channel scope |

Both owned native processes exited naturally (smoke0, feature1); no forced termination, native TaskGroup assertion or surviving owned runtime process. Feature's Python assertion records the QA client's failed test, not a native shutdown assertion. Both stages closed without saving, gateway resources released and external ephemeral credential directories removed. final_cleanup.json records zero remaining pinned-runtime/diagnostic-Node processes and zero port19443 listeners. Preexisting processes untouched. All19 source files unchanged; source USD SHA256 remains `22ec6c5951943de46c3c1cacf11971486def1b31194f1ee241dc12b9d20a1266`.

Node24.19.0 production participant/client modules used the diagnostic playwright-core1.62.1 ws constructor, exact HTTPS Origin, no compression, NODE_EXTRA_CA_CERTS ephemeral public CA with verification enabled. No truststore change, browser/headset/media claim, source repair, commit/push/merge or old evidence edit. All current helpers/raw logs remain preserved. Root owns classification/routing and repair count1/3.
