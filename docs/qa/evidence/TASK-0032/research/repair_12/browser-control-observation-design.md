# Cycle12 browser control boundary follow-up

Disposition: RECOMMEND_DESIGN_REVIEW. Historical QA11 control failure remains UNKNOWN. This proposes observability, not a demonstrated transport or scheduling repair. No additional execution occurred during this follow-up.

## Established comparison

The retained `implementation/repair_12/control_observation_01/client-result.json` reports actual production v4 hello/status/catalog results in 35/102/102 ms, catalog count1. Hello/status safely project connected=true, ready=false, scenarioLoaded=false, reason=invalid_state. EMPTY/IDLE legitimately explains readiness, not an inability to retrieve the catalog. The acquisition summary records natural exit0, native/control/shutdown/cleanup success and runtime_acceptance=false. Close1005 was recorded after intentional client disposal; it is not evidence of an unsolicited connection failure.

The production ParticipantApp calls connect(), then load(0), whose InterfaceClient.catalog() calls refresh() then request('catalog'). The Node observer calls connect(), refresh({renew:false}), request('catalog'). On this fresh connection sequence1 is below240, so refresh's default renew=true produces the same three initial wire requests. No first-connect renewal discrepancy is established. Node did not execute the actual ParticipantApp.connect wrapper, browser bootstrap, cookie, static host, or IWER installation.

Other differences remain possible discriminators, not established causes: Node used read-only status/catalog permissions, generated fresh credentials and a short run, verified-TLS ws with explicit permitted Origin and compression disabled. Browser used normal bootstrap/enrollment, full approved command permissions, standard browser WebSocket handshake and IWER before Connect, with a longer manual interval and different foreground/background/window focus/render conditions. A browser compression offer is not evidence of negotiated compression or failure. Do not change these contracts based on this comparison.

QA11 native_observer.py lines90–96 synchronously obtains a trial snapshot, writes the complete growing samples list and current row on the owner thread, and invokes archive_logs while logger inactive. archive_logs can rehash prior scientific files before recognizing an existing archive. Costs were not measured. There is no explicit2.8s sleep. QA11 sample gaps around Connect (~2.7–2.9s) cannot establish gateway update gaps or isolate renderer/helper/host observation cost. The successful observation's128 profile rows cover only initial16–844ms (target maximum gap32ms, duration16ms; instrumentation94ms). They cannot characterize the entire run or later manual Connect. Foreground/background throttling remains an unproven alternative; no launch setting or scheduler change is recommended.

## Minimum source scope: four existing files

1. `clients/xr_gateway/wss_transport.js`: optional `onControlDiagnostic` callback, default absent, active only for protocolVersion4. Use already-owned socket handlers and existing timeout paths; no extra listener, timer, socket or retry. Preserve original exceptions, resolution, disconnect/generation semantics and all deadlines.
2. `clients/xr_participant/app.js`: create the existing guarded developmentDiagnostics sink before InterfaceClient construction; pass it as the optional callback only when configuration.development_enabled===true. Extend this one sink with an exact finite control record shape and fixed `XRControl outcome ` prefix. Existing XRView records and prefix remain exact. No participant copy/UI change or required configuration option.
3. `clients/xr_participant/tests/app.test.mjs`: actual ParticipantApp -> actual InterfaceClient -> actual WssTransport integration with deterministic synthetic validated server frames and a fake standard WebSocket boundary; do not replace connect/catalog with mock methods in these new cases.
4. `clients/xr_participant/tests/security.test.mjs`: enforce default silence, opt-in pin, schema/budgets/redaction and the one existing serialized console sink. Preserve all old assertions; narrowly permit the new finite record/prefix.

`client.js` needs no edit: its existing super({...options,protocolVersion:4}) forwards the optional callback. Protocol/wire/server/core/service/media/copy and the other47 candidate files stay unchanged. Do not introduce diagnostic configuration requirements or alter v1/v2/v3 defaults.

## Exact diagnostic contract

Each record has exactly these eleven keys: kind, phase, event, code, close_code, version, elapsed_ms, connected, status_reason, ready, catalog_count.

| Key | Allowed values |
|---|---|
| kind | `control` |
| phase | `socket`, `hello`, `status`, `catalog` |
| event | `open`, `result`, `server_rejected`, `request_timeout`, `connect_timeout`, `validation_failed`, `socket_error`, `socket_close`, `local_rejected` |
| code | null, OTHER, invalid, unauthorized, unavailable, expired, replay, busy, limit, stale, not_ready, rejected, internal, unknown_selection, invalid_state, load_failed, cancelled, audit_unavailable, audit_failed |
| close_code | null, OTHER, or integer1000/1001/1002/1003/1005/1006/1007/1008/1009/1010/1011/1012/1013/1014/1015 |
| version | integer4 |
| elapsed_ms | null or integer0..15000, measured locally relative to the relevant operation; no synchronization or physical latency claim |
| connected | boolean from current client session admission |
| status_reason | null or existing validated reason: none/unavailable/no_selection/invalid_state/not_prepared/stale/not_ready/unauthorized |
| ready | null or boolean from validated safe status |
| catalog_count | null or integer0..2 from validated catalog result |

Only observe connection setup, the first hello/status/catalog attempt per connection generation, and subsequent socket error/close. Polling results, pagination and mutations are silent. Maximum12 emitted records per connection generation and24 across the complete InterfaceClient lifetime, each <=512 UTF8 bytes including prefix: <=12288 bytes total. Reconnect does not reset the lifetime budget. Keep no diagnostic history inside production; finite counters/first-read flags only. Count budget before callback invocation, including when the sink throws. Disposal locally initiated and stale callbacks must not fabricate peer close evidence; reconnect/dispose cannot create duplicate records. Reserve terminal reporting within the per-generation budget; failing error then close may yield two distinct bounded records if actually received, not a synthesized second event.

Project fields only after existing envelope/correlation/permission/result checks; do not weaken validation to emit a record. For rejected/invalid messages emit fixed phase/code without raw fields. When validation cannot identify an authorized pending read, phase=socket. Separate connect deadline, request deadline, validated server `expired`, socket error and actual public CloseEvent.code before cleanup; retain the existing behavior of each path. Unknown close codes map OTHER. A pre-hello close is distinguishable from a correlated unauthorized response, but code1008 or1006 alone does not prove authorization rejection or TLS cause. Generic public WebSocket errors deliberately lack detailed underlying network information.

No request/session/client/selected IDs, nonce, grant, cookie, permissions, URLs, paths, origin, payload, label, exception message/stack, close reason, target or event objects leave the projection. No string coercion, source getters or toJSON invocation. The sink validates exact descriptors/types/enums and JSON.stringify serializes only its fresh fixed primitive copy. Callback/console failures are swallowed and have no command/lifecycle authority. V1–3 ignore the callback. Absent/non-true development_enabled remains silent. Old XRView diagnostics retain their existing bounds and schemas; this budget applies to control diagnostics only.

## Exact focused additions

- `control_connect_integration_hello_status_catalog_success`: actual ParticipantApp.connect reaches one catalog result and unchanged polling initialization; three wire requests only.
- `control_connect_integration_distinguishes_server_expired_and_request_timeout`: status and catalog server errors versus deterministic client deadlines, same approved feedback/result/rejection behavior.
- `control_connect_integration_distinguishes_prehello_close_and_validation_failure`: public close code and invalid/replayed response, no false unauthorized/cause claim.
- `control_diagnostics_preserve_generation_disposal_and_legacy_defaults`: stale events, disposal, reconnect, no duplicate callbacks/timers/sockets, v1–3 silent even with callback, sink throwing harmless.
- `control_diagnostics_are_exact_bounded_development_only_and_redacted`: exact eleven keys/enums, 12/24/512-byte limits, getter/extra-key/secret/close-reason rejection; default silence and preserved XRView schemas/prefixes.

Existing protocol/security/lifecycle tests and frozen105 obligations remain unchanged in meaning. This instrumentation supplies missing evidence; a passing offline test does not resolve historical QA11 or grant runtime acceptance.

## Separate helper-only evidence adjustments

Implementation/QA should freeze the helper change independently from the four production/test paths. Keep the native17-setting/WebRTC/listener admission and shutdown correction. During manual Connect collect bounded numeric owner cadence/duration continuously rather than exhausting a128-row startup cap. Reuse the previously approved public Python sys.setprofile mechanism with saved/restored previous profiler, fixed target code identities, bounded ring512 plus finite counters/min/max/histogram, and original overall780s browser-helper deadline. No source/payload/locals inspection. Preserve enough rolling receipt around Connect; supervisor's observation UTC is correlation only, not clock synchronization. Measure and record instrument cost; fail the helper evidence quality check if its approved overhead budget is exceeded. This does not alter production scheduling or deadlines.

Keep sample collection on the owner thread to fixed copied primitives in a bounded ring; defer JSON serialization/file writes and hashes to an owned asynchronous worker using public asyncio.to_thread. Do not rewrite the entire growing archive on every update. Skip historical archive scanning while no new completed log artifact exists; archive each artifact once outside the timed owner section with exact integrity checks. Flush final bounded evidence and await owned worker completion before teardown; no unbounded queue or overlapping flush jobs. This reduces observer perturbation but does not prove it was the cause. Record foreground/background/native-window focus observations using available public UI observations; do not change focus/render/browser policy to force a result.

## Next acquisition and stop rule

Root must approve exact four-file source change and frozen helper before execution. Then capture one ordinary manual-enrolled browser Connect through the real HTTPS/bootstrap/IWER/full-permission production path, native admitted first and a fresh sufficient lease. Managed browser captures the inspectable fixed-prefix console strings and approved UI only; do not inspect raw WebSocket authentication frames, inject JS, or read private client closures. No additional control request is added by instrumentation. No EnterXR or lifecycle mutation is needed merely to acquire this known control boundary. If its initial Connect succeeds, Root may continue the already-authorized remaining Task7 flow under the current QA routing; do not call historical failure repaired solely because it did not recur. If it fails, retain exact source and finite boundary, propose the evidence-backed repair and stop as required; no automatic13 or secret retry. IWER browser decoded stereo/control, separate installed Meta native, all native/security/confidence/105 gates remain required and unwaived.

## Public API support

[WHATWG WebSockets Standard](https://websockets.spec.whatwg.org/#dom-closeevent-code), current published update15 March2026: public handler/CloseEvent.code and deliberately restricted error detail; browser handshake can offer permessage-deflate without granting compression negotiation. [Kit public IApp](https://docs.omniverse.nvidia.com/kit/docs/kit-manual/latest/omni.kit.app/omni.kit.app.IApp.html) supplies update streams/next_update_async. [Python3.12 sys.setprofile](https://docs.python.org/3.12/library/sys.html#sys.setprofile) is supported profiling, not simulator lifecycle authority. The authoritative implementation evidence is hashed in browser-control-observations.json; no private SDK or browser inspection is proposed.
