# TASK-0036 QA6 — CONNECTION-FOCUSED PASS

Independent QA passes the researcher-authorized r3 scope: actual XR/control loss and explicit reconnect, preserved PC authority, no implicit trial commands, and no observed stale/duplicate connection effects. This is not whole-runtime or physical Quest acceptance. QA5 and all prior failures remain unchanged. The previously observed Omniverse shutdown issue is excluded by explicit researcher direction; it was not repaired or requalified here.

## Admission and offline evidence

Independently authenticated external r3 anchor canonical SHA b58a6b709828508e9730d9fcef02a5e38075d5e4079b07d7c663ae20f0e9b121 and root runner byteSHA12ee5c2ef98ba0c540802664a48a3f5b8c920a832441f1b8f00b399f5cd3c8fb. All29 obligations returned PRE_QA_READY. Fresh project validation, USD validation,658 Python tests and extension build passed; Python wrappers ran all relevant participant JS regressions, including stale-generation, uncertainty and poll renewal. Gateway17 JS tests and final12 QA harness contracts passed. Candidate source/artifact/static-file hashes matched before and after runtime.

Runtime used unchanged source-composed DemoWindow/DemoController/bootstrap with reviewed popen observer injection, existing profile and normal600s timer. Launcher/controller/bootstrap bytes matched accepted baseline. The rebuilt EXE hash was verified but that exact binary was not launched in QA6; no fresh packaged-EXE smoke is claimed. The approved scope allowed this unchanged-launcher composition without an unrelated packaging/shutdown exercise.

## Actual connection acceptance

| Case | Observed evidence | Result |
|---|---|---|
| Normal enrollment/initial Connect/EnterXR | Researcher entered proof normally in trusted Chrome3 tab882454399; authenticated v4 hello18:25:27.119Z. Actual native stereo stream_started18:25:39.006Z, SDK Connected, small Connected indicator. No secret import or auth bypass. | PASS |
| Control-only loss twice | Real dispatcher invalidations, actual socket closure and outer lost status, immersive media remained Connected. Normal Connect returned Choose a demo and new authoritative session each time. | PASS |
| Repeated/pending Connect | Live disabled Connect/Connecting state observed; repeated normal Space activations serialized into healthy successive sessions. These live activations do not prove a click was ignored while disabled. Separate qualified deterministic overlap test proves one attempt while pending, rejection/success release busy, one poller/read, no mutation and preserved uncertainty. | PASS |
| Real media loss/recovery1 | Native profile disabled; SDK loss18:26:42.865Z and cleanup complete18:26:42.866Z. Public request_enable_profile('vr'), actual enabled/render/healthy same owner after20updates, exact Kit24520 port49100 witness. Normal Connect+EnterXR produced fresh stream18:27:13.791Z. | PASS |
| Real media loss/recovery2 | Second loss18:27:24.071Z and cleanup complete18:27:24.074Z; independent second native restore/readiness/listener witness. Normal Connect+EnterXR produced fresh stream18:27:51.583Z. No further unexpected loss through explicit finish. | PASS |
| No auto START/stale status | EMPTY/event_sequence0/paused throughout initial entry and every recovery until explicit PC select. Successful Connect cleared loss feedback. Deterministic stale-callback and pending-entry ownership tests cover callbacks not directly injectable through approved browser APIs. | PASS |
| PC authority and motion | Explicit PC select/prepare/START only. Native ego/traffic and streamed scene moved with live media during lost control and recovered control. Running event_sequence stayed2 throughout; no duplicate trial command. | PASS |
| Recovered ownership/input | Eight stable control windows had exactly1 accepted-minus-closed socket,0 rejects and0.968–1.061 requests/sec. After two media recoveries one synthetic pinch produced exactly selectstart1/selectend1/focusnull and no trial event change. | PASS |
| Bounded fixture cleanup actions | Public PC RESET paused/finalized and ABORT remained paused; normal browser Connect then restored Choose a demo without START.15 total finite native actions, no unexpected action/failure event. | PASS |

The native public readiness witnesses are not substituted for browser recovery: three distinct actual browser stream_started events and rendered stereo images were observed. Exact browser transport events/limitations are in browser-observations.json; native generations, counts, positions and event sequences are retained at5Hz in feature/samples.jsonl. connection-native-analysis.json preserves the independent comparisons. UI screenshots remain in host browser tool outputs, not exported image files. Browser quality score for this tested connection flow:5/5; this rating does not extend to excluded native behavior.

Natural live240-request renewal was not run. The approved impact assessment treats unchanged InterfaceClient renewal as covered by fresh deterministic poll_renewal_success_preserves_feedback_polling_and_disabled_state and companion failure/uncertainty tests. Live acceptance prioritized explicit recovery twice within the bounded fixture. This omission is explicit, not a claimed runtime PASS.

## Supplemental QA fixture preparation error

The first pending-connect.test.mjs invocation failed parsing at line10 before any product assertion. Original source, log and digest receipt remain preserved and are not PASS. Root classified this as TEST_ERROR in supplemental fixture preparation, authorized a separate brace-only corrected copy with assertions unchanged, and prohibited another native launch. pending-connect-qualified.test.mjs passed syntax check and its first actual test execution. Its controlled unresolved connect exercises overlapping success, rejection and recovery against the real ParticipantApp. No production change or extra native cycle occurred.

## Cleanup and preservation

Normal operator_stop after finish completed in this run at18:30:21Z: Kit24520 exit0, GUI normal close, exact run4ab1bb481f6d646db2737abc0de014c7 and lease absent, all19443/19444/49100 listeners absent. Independent final process check agrees. The QA browser tab was then closed. No force kill, retained-lease deletion, private credential read/import, source edit or trust change occurred. This is this run's cleanup observation, not validation of the excluded warning/shutdown defect.

Off-thread writer closed1749/1749 jobs without error;1730 compact native samples preserved. Unique trial CSV/event originals and archived copies match SHA256 receipts. Candidate files/artifacts and profile bytes remained unchanged. Public unauthenticated /participant/ probe correctly returned403; no protected route asset hash was inferred from that response or bypass attempted. Actual authenticated browser followed the original HTTPS static delivery; candidate/static source identities are independently pinned by the gate and file audit.

Primary evidence: pre-qa-independent.json; candidate-identity.json; offline-results.json and offline logs; harness-contracts.log; source-receipt.json; browser-observations.json; connection-native-analysis.json; pending-connect-qualified-receipt.json; final-identity-cleanup.json; feature/supervisor.json, events.jsonl, samples.jsonl, restore-004-listener.json, restore-006-listener.json, archives.jsonl, writer-result.json and complete Kit/console logs.

Physical Quest input/display/network behavior remains separate manual researcher acceptance. Root owns packaging/handoff and release routing; no merge/tag or broad shutdown acceptance is granted by this scoped verdict.
