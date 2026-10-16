# TASK-0029 Research / Solution Design r1

Research disposition: **BLOCKED_TECHNICAL_UNCERTAINTY**. No production implementation, test modification, runtime launch, vendor edit, or Task 2/3 evidence rewrite was performed.

Inspected baseline: `d46d3e423fb54dc0b7797fe568b2e9f3a7eabcdb`, branch `codex/xr-task-04-protocol-gateway`. Task 3 acceptance/integration is Orchestrator-owned. Task 2 remains unaccepted, untracked discovery input; its client and streaming extension must not become a Task 4 dependency or be staged.

## 1. Decisive transport finding

The installed CloudXR transport supports native receive/send machinery and the published client API supports application messages. That is insufficient to establish the requested secure boundary.

The native OpenXR bridge reads a client-selected outer `type` and dispatches that name onto the global Kit message bus **before** a custom gateway callback can validate its envelope. The official Spatial reference documents this translation and says the handler cannot distinguish the originating client. A malicious client can select a different event name instead of the gateway namespace. A gateway HMAC or a single paired client protects its own command handler, but does not constrain the native bridge's other event dispatches. Native XR component handlers themselves accept named enable/disable events. A listener audit cannot turn client-controlled global dispatch into a protocol allowlist; new listeners or extension enablement can change the exposure. Do not implement this as the requested security boundary.

No documented pre-dispatch event-name allowlist, source-tagged raw receive callback, or custom opaque channel create/receive API was found in the installed OpenXR public Python declarations, wrapper exports, XRCore Python declarations, extension settings, or public token declarations. Native binary strings independently confirm the global outgoing relay and receive parser; string presence is corroboration, not a new callable API or proof of execution. No native DLL was loaded by Research.

This is an API/architecture blocker separate from native QA availability. Task 2's retained black/no-native-display results are unchanged and do not prove either success or impossibility of a data-channel round trip.

## 2. Verified versions and APIs

| Component | Discovery fact | Limit of claim |
|---|---|---|
| Accepted Kit 110.3 | `110.3.0+feature.371399.00c488ae.gl`, Windows/cp312; pinned XR core/OpenXR `109.1.0+00c488ae` | Preserve Task 3 apps, launchers, graph and provenance pins byte-for-byte. |
| Installed CloudXR extension | `6.0.8+109.0.2.wx64.r.cp312`; shipped changelog names runtime `6.0.8+356019602.c6eadece` | Extension version is not an inferred upstream SDK version or tested compatibility result. |
| Existing Kit 110.2 tree | XR core/OpenXR `109.0.0+698af100`, CloudXR extension `6.0.7` observed | No Task 4 native/runtime qualification; never silently fall back. |
| Existing unaccepted Task 2 client | Pins `@nvidia/cloudxr` `6.1.0`; local `Session.d.ts` exposes `availableMessageChannels` | Read-only evidence, not an accepted or importable Task 4 dependency. |
| Client API | `MessageChannel.sendServerMessage(Uint8Array): boolean`; `receiveMessage(): Promise<Uint8Array|null>`; `uuid`, `status`, `disconnect()` | Sending success is not host command acceptance. Own one reader per channel/generation. |
| Server receive | Kit bus subscription by fixed event type; transport JSON `{type, payload}` is flattened into event payload | Receives already native-parsed values; outer duplicate-key checks and raw pre-parse byte validation are unavailable here. |
| Server send | `omni.kit.cloudxr.send_message` event with `message` field | Supported event documented by NVIDIA and corroborated in installed DLL; actual delivery remains native QA. |

NVIDIA states CloudXR.js 6.1 is compatible with CloudXR Runtime 6.x; this is vendor family compatibility, not proof that the exact Kit 110.3/110.2 graphs, installed extension runtime, browser and data route work together. Native qualification must record exact actual package/runtime/client identities.

The primary opaque-data API documents a **1000-byte message limitation**. Plan a 900-byte total wire limit in both directions and no fragmentation. The exact installed 6.0.8 receive enforcement/backlog cap is unverified. Current upstream release notes describe receive-limit fixes in Runtime 6.2.1; do not infer their presence/absence in a differently numbered Kit extension build. Owned queue bounds do not bound the native bridge's preceding parsing/queueing work.

## 3. Alternatives checked

- `omni.kit.livestream.messaging`: not in either inspected pinned XR graph. Its documented registration API registers **outgoing** event types; inbound JSON still selects a bus event name. It is a different generic streaming integration and does not provide a verified CloudXR pre-dispatch filter. Adding it neither authenticates the peer nor isolates this native bridge.
- Raw `XR_NV_opaque_data_channel`: the official SDK defines create/state/send/receive/shutdown/destroy functions and UUID channels, with explicit receive buffer capacity. However, no installed public Kit Python API was found to obtain/own these handles, create an isolated custom channel, or disable/exclude the default global-bus relay. Direct DLL calls, guessed private handles, plugin patches, a replacement OpenXR runtime, and a parallel server are outside the approved scope. This is a potential vendor-supported unblock, not a ready implementation.
- Catch-all bus interception/consume: rejected. Network and local bus origin are indistinguishable at this point; suppressing global events risks breaking native/local XR behavior and still does not bound preceding parsing or prove ordering against native listeners.
- Single client, client-side validation, HMAC around the application payload: useful supplemental controls after transport isolation, but none prevent another outer `type` from bypassing that payload handler.

## 4. Protocol ready for implementation after transport isolation

Use a pure protocol module, transport adapter, bounded dispatcher and narrow local host facade. One verified transport route must hand raw bounded bytes to the validator without dispatching client-selected event names. Do not create an independent trial state machine.

Suggested protocol `llmpda_xr_control_v1` has exact keys: `version` (integer 1), `type` (allowlisted token), `client_id`, `session_id`, `request_id`, `sequence`, `payload`; optional `timestamp` is an exact object with `clock_domain="browser_monotonic_ms"` and finite nonnegative numeric `value`. Timestamp is diagnostic only, never capture/onset/synchronization evidence. Reject duplicate JSON keys, malformed UTF-8, BOM, trailing content, unknown keys, nonfinite numbers, boolean-as-integer, oversized/deep structures and prototype-pollution keys. No arbitrary strings, nested objects or arrays except specifically defined response shapes.

IDs: client/selection IDs 1–48 ASCII characters beginning with a letter and continuing with letters/digits/underscore/dot/dash; request IDs 32 lowercase hex; host session IDs 32 lowercase hex. Sequence is an integer `1..2^53-1`, strictly increasing per direction/session; gaps may be accepted, duplicates/reordering never execute. Every request has correlation; responses carry the same request ID and the host's own monotonically increasing sequence. Exhaustion closes/rekeys the session. Keep at most 64 seen request IDs and close/rehello when that bounded window fills, rather than evicting IDs and admitting replay. All accepted requests, including denied commands, consume sequence/ID once.

| Message | Direction | Exact proposed payload |
|---|---|---|
| `hello` | Client request | Fresh connection nonce; no caller-authoritative session. Host returns `result` with new session, capabilities, current host revision. |
| `status` | Client request | Empty; host result contains only bounded state/mode/readiness codes and host revision. |
| `catalog` | Client request | Integer page cursor; host result has at most two approved selection IDs plus cursor/revision. No paths, configuration or participant text. |
| `selection` | Client request | `selection_id`, `host_revision`; resolves only a host-owned approved entry. |
| `START`, `RESET`, `ABORT` | Client request | `host_revision`; no scenario/condition/experiment context supplied by browser. |
| `result`, `error` | Host response | Correlated command/type and authoritative status or fixed error code; no raw exceptions, paths, secrets or network input. |

Proposed limits: 900 wire bytes total, 256 serialized payload bytes, depth at most 3, 64 catalog entries total, 32 inbound/32 outbound messages, one mutation plus at most four read requests per Kit update, 16 messages/second with burst 8 per admitted session, 2-second host receive-to-dispatch TTL. These are software containment limits, not timing or latency guarantees. Exact serializers must prove every response fits the byte cap; paginate rather than fragment or truncate. No message-type fallback, method lookup, eval, Python, path, USD, gaze or arbitrary configuration capability.

## 5. Authorization, ownership and lifecycle

Local host configuration supplies one pairing grant, exact permitted client/channel identity, command permissions, and catalog. Browser `client_id`/`session_id` are correlation labels, not credentials. Use an ephemeral 256-bit secret delivered locally out of band and HMAC-SHA256 over exact raw wire bytes if transport credentials do not themselves provide a verifiable peer binding. No secret in a committed config, URL, log, catalog or response. A verified single channel/session and transport confidentiality are required; reject additional peers/unsupported insecure modes. This model remains conditional on a supported isolated route; HMAC does not fix the stock bridge bypass.

Expose `bind_host(existing_study_service, approved_catalog, local_permissions, local_context_provider)` only to local code on the Kit thread, with type and sole-owner checks. Do not discover private editor fields from network intent, create `StudyService.for_stage()` again, call ScenarioManager, or own another logger. The existing service is privately held by ScenarioEditor and there is no public shared-service registry; explicit local binding is necessary. An approved local composition seam must provide that existing service without changing pinned Task 3 files. If it cannot, report the integration blocker instead of spawning a parallel manager.

Resolve selection through frozen local definition entries and existing `StudyService.load/validate/preflight/select_runtime_mode/resolve/arm` where applicable; compatibility selection may use existing preparation APIs with complete host snapshots only. Runtime mode, Condition, seed, identities, prepared warning policy and recording context remain researcher/local host-owned. `START` calls `StudyService.start` or its existing compatible `run` seam as locally configured; never prepares a missing warning automatically or bypasses readiness. `RESET` uses `reset/reset_trial`, `ABORT` uses the strict `abort` seam. Results project current `RuntimeStatus`/actual receipts; do not claim success merely on enqueue or transport send.

Keep immutable validated work with transport generation, session, host epoch/revision and receive time. Recheck authorization, TTL, current service/stage identity, host revision and lifecycle immediately before dispatch. Observed reset/reprepare/abort/stage/service changes invalidate queued work and rotate session; no messages from the prior connection survive reconnect. Host revision reflects authoritative observations, not a new trial lifecycle. A disconnect alone has no invented reset/abort semantics; existing configured device-loss policy remains authoritative. Full queues reject new commands without mutation and expose bounded counts; response failure invalidates the session rather than replaying a command.

Own subscriptions once per enabled extension, not per hello/reconnect. Shutdown first closes admission/increments generation, invalidates session/queues, stops reader/worker with bounded join, releases subscriptions and references, and only then permits re-enable. Transport code never mutates USD/physics/UI/StudyService off the Kit thread. Gateway shutdown never shuts down the existing shared service.

## 6. Conditional file scope and sequence

No implementation is approved by this report. After the blocking API facts are resolved and Orchestrator freezes approval, suggested **new** files are:

- `app_exts/llmpda.xr.gateway/config/extension.toml`
- `app_exts/llmpda.xr.gateway/llmpda_xr_gateway/{__init__,protocol,session,dispatcher,host,transport,extension}.py`
- `clients/xr_gateway/{protocol,cloudxr_channel}.js` and `clients/xr_gateway/tests/gateway.test.mjs` (accept an externally supplied compatible Session; do not import the unaccepted Task 2 client or add participant UI)
- `tools/launch_xr_gateway.py` (compose only task-approved additive args around the unchanged pinned launcher/app; never regenerate Task 3 provenance)
- `tests/test_xr_gateway_protocol.py`, `tests/test_xr_gateway_dispatcher.py`, `tests/test_xr_gateway_lifecycle.py`, `tests/test_xr_gateway_host.py`
- `docs/XR_PROTOCOL_GATEWAY.md` and new Task 4 QA evidence.

Sequence: obtain supported isolated native RX/admission API and enforceable native limits -> approve exact composition/shared-host seam -> freeze task obligations -> implement pure contracts/auth/session -> host facade and dispatch -> installed transport and additive client -> focused/offline validation -> Pre-QA -> independent native tiers -> commit/push only after PASS, manual acceptance before merge.

## 7. Required tests

Automated tests must include `test_exact_envelope_and_payload_shapes`, `test_utf8_duplicate_keys_unknown_fields_nonfinite_and_bool_int_rejected`, `test_wire_900_byte_boundary_and_catalog_pagination`, `test_versions_types_commands_and_path_code_gaze_injection_rejected`, `test_pairing_permissions_and_client_spoof_rejected`, `test_request_correlation_monotonic_sequences_and_replay`, `test_reset_abort_external_reset_stage_and_reconnect_invalidate_pending`, `test_queue_rate_ttl_and_update_work_bounds`, `test_host_rechecks_revision_preparation_and_mode`, `test_authoritative_results_and_redacted_failures`, `test_existing_service_only_no_parallel_manager_or_logger`, `test_shutdown_reenable_and_partial_startup_release`, and JS reader ownership/cancel/late-result tests. Every denied case asserts zero host mutation. Preserve the four required validation/build commands and existing tests unchanged.

Native QA must first prove supported filter/raw-channel admission **before** gateway parsing: forbidden outer native events must never reach a sentinel listener or mutate XR/world state; bounded oversized/malformed/flood input must not accumulate native work unboundedly. Then perform real client->host->client hello/status/catalog and commands through the actual selected SDK/native transport, recording channel/package/runtime identities. Test unauthorized second peer, wrong credentials, correlation/replay, two queued commands around RESET, local desktop reset, reconnect three times, three shutdown/re-enable cycles, send/receive loss, response failure and full queues. Prove single existing StudyService, deterministic selection/start/reset/abort, prepared-warning rejection, mode/authority gates, source USD isolation, non-overwriting logging, and applicable full baseline runtime regression. Kit-bus injection alone is an offline/native callback check, not the network round trip. No stereo/headset-performance claim is needed for protocol-only results, but real transport execution is mandatory. Required NOT_EXECUTED blocks PASS.

## 8. Smallest unblock

Obtain a vendor-supported Kit/OpenXR mechanism that (a) delivers only an approved custom UUID/event to bounded raw receive code or filters outer names before global dispatch, (b) excludes the default global relay for unauthorized messages, and (c) documents/verifies native receive payload and backlog limits. Confirm a supported local existing-service composition seam. NVIDIA documentation/support or a separately approved runtime package/API qualification can provide the missing mechanism. Do not patch the vendor DLL or change accepted runtime pins to experiment.

If that capability is unavailable, a concrete alternative for researcher review is a dedicated authenticated, encrypted, byte/rate/backlog-bounded application-data endpoint that receives only this protocol and hands immutable validated work to the same narrow existing-service facade. It must expose no generic Kit bus, file/prim/method selection, gaze or new trial authority. This changes the requested existing transport scope and needs explicit approval; no endpoint is implemented here. Alternatively, the researcher may revise the security requirement after being shown the global-bus exposure. A narrower authenticated trusted-client demonstration would be a changed requirement and cannot be silently substituted. No researcher-controlled scientific change is otherwise needed. This research blocker consumes no QA repair cycle; initial independent QA has not occurred. Research has not contacted NVIDIA.

## 9. Authoritative references

1. [NVIDIA Spatial Scene Integration and Messaging](https://docs.omniverse.nvidia.com/xr/omniverse-spatial-docs/latest/server/04-scene-integration.html): CloudXR outer type/payload translation and supported custom Kit callback path.
2. [NVIDIA Spatial Event System](https://docs.omniverse.nvidia.com/xr/omniverse-spatial-docs/109.0.3/development/event-system.html): native/client event translation and lack of originating-client distinction at the handler.
3. [CloudXR.js 6.1 Session API](https://docs.nvidia.com/cloudxr-sdk/apis/cloudxr-js/6.1.0/api/CloudXR/interfaces/Session.html) and [MessageChannel API](https://docs.nvidia.com/cloudxr-sdk/apis/cloudxr-js/6.1.0/api/CloudXR/interfaces/MessageChannel.html): exact published client signatures/lifecycle.
4. [NVIDIA Client/Server Overview](https://docs.omniverse.nvidia.com/avp/latest/client-server-overview.html): supported outgoing event `omni.kit.cloudxr.send_message`.
5. [CloudXR Runtime opaque data channel](https://docs.nvidia.com/cloudxr-sdk/latest/usr_guide/cloudxr_runtime/opaque_data_channel.html) and [Message Channel guide](https://docs.nvidia.com/cloudxr-sdk/latest/usr_guide/cloudxr_framework/message_channel.html): raw server API, UUID/capacity/lifecycle and documented 1000-byte limit.
6. [NVIDIA CloudXR release notes](https://docs.nvidia.com/cloudxr-sdk/release/6/release_notes/release_notes.html): 6.1 client/6.x runtime family compatibility and separately versioned runtime receive-limit fixes.
7. [Kit livestream.messaging Overview](https://docs.omniverse.nvidia.com/kit/docs/omni.kit.livestream.messaging/latest/Overview.html): outgoing registration versus client-selected inbound bus dispatch.

Local API/hash evidence: `installed-api-observations-r1.json`. Sources inspected read-only on 2026-10-06/07; web latest documentation is not an exact installed-runtime attestation.
