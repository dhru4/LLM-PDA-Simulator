# Cycle8 — finite public media-loss diagnostics

**RECOMMEND_DESIGN_REVIEW for diagnostics only; actual loss cause remains UNKNOWN.** No causal production repair is established. Proposed scope is exactly five existing Task7 files: `clients/xr_participant/media.js`, `app.js`, `tests/media.test.mjs`, `tests/app.test.mjs`, `tests/security.test.mjs`. The sole existing development-only sink needs a finite string serialization adjustment because managed console capture previously exposed object fields only through manual expansion. No business/UI change or additional sink. Root approves exact scope before Implementation.

## Retained facts versus source alternatives

Cycle7 `browser_run/browser/media_failure.json` records one authenticated IWER Enter XR attempt, approved view-loss feedback, no decoded cockpit/highway, zero trial/selection commands, and empty finite diagnostic/public-log capture. `native_current.json` records EMPTY/IDLE,time0,event0 and XR/display off. Corrected actual CSP includes data:; the former AVIF failure was absent from retained console, which alone does not prove completed SDK startup. No additional browser/native action by Research.

Current source can produce that feedback through three distinct paths:

| Trigger | Current observation gap |
| --- | --- |
| SDK `onStreamStopped` | Optional callback argument discarded; calls lost() with no diagnostic |
| Canvas `webglcontextlost` | Event prevented; calls lost() with no diagnostic |
| Frame catch | Error name retained, but publication waits for leave() settlement |

Thus an empty diagnostic does not select a cause. A frame-cleanup promise not settling before capture could also hide the delayed record. Neither such delay nor a particular stream/GPU error was observed. Ordinary session end cleans up without the onLost feedback path; do not label every end a stream failure. No CSP rollback, grant/gating change, native version swap, codec guess or invented successful render is supported.

## Supported versioned API

[CloudXR.js6.1 SessionDelegates](https://docs.nvidia.com/cloudxr-sdk/apis/cloudxr-js/6.1.0/api/CloudXR/interfaces/SessionDelegates.html) supports onStreamStarted when Connected and optional onStreamStopped(StreamingError). [StreamingError](https://docs.nvidia.com/cloudxr-sdk/apis/cloudxr-js/6.1.0/api/CloudXR/interfaces/StreamingError.html) exposes optional numeric code/reasonCode and extends Error. Use those public fields without copying message, stack, cause or object. The [public state](https://docs.nvidia.com/cloudxr-sdk/apis/cloudxr-js/6.1.0/api/CloudXR/enumerations/SessionState.html) is one of Initialized, Connecting, Connected, Disconnecting, Disconnected, Error. [Session](https://docs.nvidia.com/cloudxr-sdk/apis/cloudxr-js/6.1.0/api/CloudXR/interfaces/Session.html) documents initiation through connect() and deferred exceptions in tracking/render. No public onConnection/onStateChanged delegate is established in this version; do not invent one or add message/metrics callbacks. onStreamStarted plus a sanitized state snapshot is supported connection information, not decoded-image proof.

Pinned SDK hash remains `c8849de91ffa06abddc282f64d2b406f6e27b135ac567d473b6397d3634b1a7a`. Current delegates and read-only SDK callsite receipts ground this investigation; vendor bytes stay untouched. Numeric codes must remain uninterpreted until an actual receipt and authoritative mapping exist.

Bounded pinned SDK inspection confirms it sets Connected before invoking the public start delegate; startup failures reset to Error and provide an Error (sometimes code), while its stop delegate resets to Disconnected before supplying an optional Error/code/reasonCode. A server-triggered detail may produce only an Error message; the approved redaction deliberately loses that raw detail, so numeric fields may remain null. Snapshotting Disconnected does not establish a normal stop. Existing SDK resourcePath use and `/sign_in` suffix match current `participant/media` → exact `/participant/media/sign_in` route and fixed upstream `/sign_in`; current exact-origin/cookie/Host, compression-offer handling and no subprotocol are consistent with that public WebSocket route. No static path/header mismatch is established. This check does not prove an actual network handshake succeeded; no proxy/header change is recommended.

## Exact minimal diagnostic plan

Keep existing entry-error record fields, primary exception preservation, cleanup/leave scheduling, Connected/current-stream gating and participant feedback unchanged. Add a separate bounded sanitized event path to the same existing `onDiagnostic` sink, without a new logging transport or UI. `developmentDiagnostics(configuration.development_enabled)` remains the sole console gate; normal/headset mode has no console emission.

Per existing entry attempt, emit at most **three new records**: first stream-start receipt if received, first loss receipt synchronously before cleanup starts, and one loss-cleanup settlement receipt. Use bounded attempt booleans/one retained sanitized first-loss snapshot, never an event array, per-frame/state-poll log or raw callback retention. Existing entry/frame failure records remain separately bounded as before. No automatic reconnect/start/retry.

New record schema (fixed fields, serialized≤512bytes):

- `event`: stream_started, view_loss, loss_cleanup.
- `trigger`: sdk_stream_stopped, webgl_context_lost, frame, or null for stream_started.
- `error_present`: boolean; absence of a SDK error is an observation, not proof of remote intent.
- `error_name`: existing allowlisted exception name/OTHER, or null when no error supplied.
- `code`, `reason_code`: numeric public fields only; Number.isSafeInteger and range−2147483648..4294967295, otherwise null. This is a finite diagnostic range validation, not a vendor semantic code allowlist; no authoritative semantic enum was established. Preserve zero; no coercion/string parsing, code interpretation or guessed unsigned conversion.
- `sdk_state`: one of the six public strings or UNKNOWN; snapshot before disconnect changes it.
- `stream_started`, `session_created`: booleans observed within this attempt.
- `cleanup`: not_applicable for stream-start, pending for first loss, complete/failed only after actual leave settlement.
- `cleanup_error_name`: null or allowlisted name/OTHER; no failure message or stack.

Sanitize field access individually inside guards: throwing getters, primitives, symbols, NaN/infinity, fractional/huge/string codes and unknown state become null/UNKNOWN; never enumerate, stringify, forward, retain or log the source error/event. The sink itself may throw; catch it without affecting feedback/cleanup. No options, endpoint, headers, credential, timestamp, participant/context, frame/pose/hand data, SDK object or WebGL event/statusMessage enters the record. Data size is bounded by fixed fields and finite enum strings; reject/drop an oversized newly built record rather than serialize arbitrary data.

Wire only supported existing triggers: accept the public optional error in onStreamStopped and synchronously extract safe scalar facts; pass a fixed webgl_context_lost trigger without retaining its DOM event; pass frame's allowlisted primary error snapshot under frame. Add first-stream receipt to existing onStreamStarted without changing streaming=true ownership. All callbacks require the existing current generation/attempt and owned session admission; stale delegates or deliberate leave/dispose/re-enable must not emit a spurious loss, resurrect resources or alter a newer entry's evidence. Snapshot public state before leave; generation increments during cleanup already prevent recursive disconnect callback admission. Deduplicate first loss **before** invoking callbacks/cleanup, preserving the earliest trigger through simultaneous/reentrant stops.

First loss must be available immediately even if session.end remains pending; do not add a timeout, claim settlement, suppress errors or create a new lifecycle merely for diagnostics. When leave resolves/rejects, emit one completion using the same captured first-loss facts, only while that attempt has not been superseded. Existing entry/frame records and onLost exception handling retain their original semantics. A late completion after a new entry must not overwrite or emit as its loss. Ordinary cleanup ordering/subscription/frame/GL ownership remains unchanged.

**Inspectable public-console contract:** existing app.js sink emits exactly one console.info string with existing fixed developer prefix `XRView failure ` followed by JSON of the already sanitized finite record, total UTF-8 line≤512bytes. No object argument requiring manual expansion. Preserve the exact legacy five-field entry/frame shape; new records use the separate fixed event schema above. The sink accepts only those two exact key sets and scalar enum/bool/bounded-number/null types; unknown keys, nested values, invalid types, throwing getters or oversize serialization are dropped safely. enabled must be exactly true. This is not a generic object logger. Sink failure must never alter primary errors, feedback or cleanup; no retained queue or persistent browser storage. Existing public console capture should yield the complete fixed line, including loss facts even when cleanup never settles.

## Focused regression proposal

Add meaningful cases within existing media.test.mjs:

1. `media_loss_diagnostics_distinguish_sdk_webgl_and_frame_before_cleanup`: public-shaped callback errors, context event and actual frame exception each identify the correct trigger/state; deferred session.end proves first receipt is synchronous and settlement truthful.
2. `media_loss_numeric_codes_redact_payloads_and_throwing_getters`: code0, signed/unsigned32 values, absent/invalid fields and throwing getters; exact schema/size/frozen scalar output; no message/stack/options/secret survives; throwing sink cannot change cleanup.
3. `media_loss_diagnostics_deduplicate_reentrant_stale_and_manual_cleanup`: simultaneous stop, disconnect callback recursion, delayed cleanup across re-entry, stale callbacks and ordinary leave/pagehide; no duplicate loss/end/disconnect/listeners or new-session overwrite; preserve all existing assertions.
4. `media_stream_start_receipt_is_once_per_generation_and_not_media_success`: duplicate/stale starts are bounded, current gating remains necessary, no tracking/render while Connecting; first loss retains whether a start was received.

Extend existing media redaction/frame-loss tests only to account for the additive records while preserving their full prior cleanup/privacy/primary-error obligations. In existing app.test.mjs, strengthen the actual mount/default sink test (including its current object-output assertion at line98) to parse the single public string and compare the exact unchanged legacy fields; add `development_diagnostic_string_is_inspectable_bounded_silent_and_not_generic` for the new record, enabled false/undefined, extra keys/nested secret/getter/oversize/throwing console and ≤512bytes. In security.test.mjs preserve the existing frozen `grant_cookie_bootstrap_never_uses_url_storage_or_logs` intent: update only the exact sole-sink source expectation and output parse, retain checks for one gated console site, forbidden storage/cookie/messages elsewhere, primary-error identity, all false/truthy-other enabled values silent, exact legacy field content and secret absence. Test new loss records through the actual production developmentDiagnostics gate too. Do not weaken old default-silence/privacy tests or replace them with an injected success. No accepted test weakened, copy change or frozen105 revision. Implementation seals exact five changed files, unchanged remaining46/vendor/CSP repair and runs required checks. Root uses unchanged externally supplied canonical anchor for Pre-QA; independent QA owns reuse.

## Fresh QA and capability limit

After approved implementation/gate and sealed old QA cleanup, independently perform one ordinary trusted authenticated IWER flow. Collect only the existing public info/warn/error and finite sanitized records; no hidden JS, broad SDK logs/metrics, option dumps or security change. If loss occurs, preserve first trigger, public state, presence/name/numeric codes, stream-start fact and actual cleanup settlement without guessing a cause. Continue required decoded native cockpit/highway in both views, head/pinch selection/control/audit and remaining native/security/confidence checks only if media genuinely succeeds.

This design improves discrimination; it does not repair an unproven streaming cause or guarantee PASS. A numeric stop code may require vendor clarification, and a WebGL/frame error name may still be insufficient; preserve those exact limitations. Same final cumulative8/latest1of1 chain. If the fresh tier fails, stop HUMAN_REVIEW_REQUIRED with retained evidence and a concrete next proposal; no automatic ninth cycle. Scientific state, TLS/auth, approved copy/headset behavior, working CSP exception, SDK/runtime pins and all prior sealed evidence stay exact.
