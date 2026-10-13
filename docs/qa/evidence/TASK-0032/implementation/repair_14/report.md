# Cycle14 polling presentation correction

The two-file correction gives each pending polling refresh one owned presentation token, established before the real client can synchronously notify a provisional renewal disconnect. Authoritative disconnected flags continue to gate participant controls. Successful connected settlement preserves the existing timer and feedback; rejected or still-disconnected settlement shows the approved lost copy and stops polling. Explicit reconnect, stop and dispose invalidate the token. Retired timer callbacks cannot initiate another read. This adds no timer, request, retry, automatic command or simulator state.

Changed only:

- `clients/xr_participant/app.js`
- `clients/xr_participant/tests/app.test.mjs`

The four approved named cases use the actual ParticipantApp, InterfaceClient and WssTransport, replacing only the socket and timer boundaries. They cover successful forced sequence240 renewal; single timer/consumer and disconnected action gating; correlated hello/status rejection, connection/request timeout, socket error/close and disconnected settlement; PREPARE pending, accepted durable READY, rejected durable, audit-failed and unknown outcomes; modal revision cancellation, disposal, explicit stop/reconnect and late callbacks. No client connect/refresh/mutate implementation is replaced in these cases. Existing tests remain intact.

`reproduction-before.log` retains the initial four failing cases against unchanged app bytes. `reproduction-complete-before.log` additionally completes successful renewed hello/status before failing on the persistent lost copy, proving the source defect rather than inferring it from live timing. The baseline app was restored temporarily for that reproduction and the exact corrected bytes restored before final validation.

`focused-01.log` retains a development fixture error: the rejected lifecycle receipt used `LOADED`, which is not in the existing lifecycle wire enum. The real transport correctly rejected it and the client reported unknown. The fixture was corrected to existing `IDLE`; protocol/client/transport code and validation were unchanged. `focused-02.log` then passed all15 app tests. Final validation includes added request-timeout/status-rejection branches. Exact commands, exits and durations are in `results.json`; before/after source hashes and sealed-history checks are in the checkpoint/comparison receipts.

The observed QA13 Prepare-feedback trigger remains UNKNOWN. The deterministic source-path correction does not retroactively establish the captured live sequence. No browser/native application, credential generation, runtime/proxy/helper/scientific change or Git operation was performed. Independent QA and the unchanged frozen105 gate remain separate; no runtime acceptance claim is made.

Final validation: focused15, full JavaScript53, Python507, project validation, USD-path validation and extension build all passed, six command exits0. Python suite subprocess59.047s. Validation-start and after checkpoints are identical; exactly two candidate paths differ from baseline and other49 match. QA13 continuation108 and partial88, QA12 artifacts113, previous helper freeze13 and control diagnostic91 all match their retained seals before/after validation. Source is frozen. READY_FOR_PRE_QA: YES; no blocker or design deviation.
