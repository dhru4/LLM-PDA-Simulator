# Native CloudXR receive-isolation acceptance plan

Status: specification only; NOT_EXECUTED. No native isolation or QA PASS is claimed.

This plan implements the researcher's required sentinel check after a supported complete receive/isolation contract is supplied, reviewed, implemented, and admitted through frozen Pre-QA. It is not authorization to guess a setting, borrow a private handle, patch a binary, or change the existing simulator.

## Test environment

Use the exact approved Kit/OpenXR/CloudXR build and the actual CloudXR.js WebRTC data path. Record server runtime and extension versions separately. A local call to `bus.push`, a mocked SDK, or a callback-only test cannot establish network isolation.

Use a dedicated test-owned UUID announced by the host and selected by exact UUID on the client. Do not reuse, collide with, destroy, or impersonate NVIDIA's built-in channel. Host OpenXR instance/session/system ownership must follow the supplied public API contract. A distinct client connection generation is recorded for each reconnect. No participant data, scientific scene, or existing trial is needed for the first isolation test.

## Instrumentation and positive control

1. Install a harmless sentinel listener for a unique test event, for example `llmpda.xr.qa.forbidden.sentinel.v1`, on the global Kit message bus before admitting any client. Use supported enqueue/push and delivery/pop observation surfaces where available; record exact observation semantics. If only delivery observation is available, it cannot alone prove no enqueue occurred: require the vendor's pre-enqueue isolation contract plus raw-receive/drop instrumentation.
2. Prove the observer is live with one local, explicitly tagged positive-control sentinel event. Check its expected observations and then reset only the test counters. Repeat the control after the adversarial phase. Local positive-control events are excluded from attack counts.
3. Instrument the owned raw receive boundary before parsing: bounded byte length, channel/generation, receive ordinal, accept/reject reason code and monotonic host time. Record only test-owned fixed vectors or hashes, never credentials. Record validation completion and any permitted subsequent gateway call with correlated identifiers.
4. Keep all simulator-mutating commands disabled during transport-isolation qualification. Count host gateway mutation calls; the expected total for all adversarial vectors is zero.

## Required adversarial cases

| Case | Input or action | Required observation |
|---|---|---|
| Forbidden outer event on dedicated channel | UTF-8 bytes `{"type":"llmpda.xr.qa.forbidden.sentinel.v1","payload":{"marker":"invalid-outer-event"}}` | Owned raw receiver observes and rejects; zero global sentinel enqueue/delivery, zero gateway mutation. |
| Legacy wire shape | Same forbidden `type` with legacy `message` field | No fallback route to the global bus; explicit rejection or transport denial. |
| Default relay bypass | Enumerate actual advertised channels and attempt the harmless forbidden event via each vendor/default route that remains accessible | Each route is unavailable or rejects before global dispatch. Client convention of selecting only the dedicated channel is insufficient. |
| Unauthorized peer/session | Send well-formed and forbidden-event vectors before authentication and from a second unauthorized connection | No accepted command, no global sentinel event; host admission result recorded. |
| Invalid protocol | Unknown version/type/command, extra keys, duplicate keys, malformed UTF-8/JSON, non-finite/invalid numeric types | Bounded rejection before gateway or global bus dispatch. |
| Bounds | Exact accepted maximum, maximum+1, vendor maximum+1 and a finite burst exceeding the configured queue/rate limit | Enforced native/app limits; no unbounded buffer growth or per-update work. No dynamic reallocation to caller-requested sizes. |
| Replay/stale input | Duplicate/reordered sequence, reused request, old channel/session after reconnect/reset | No duplicate mutation; stale generation is rejected. |
| Lifecycle window | Messages during startup admission, disconnect, shutdown, and three reconnect/re-enable cycles | Default relay cannot reopen a bypass; no stale reader/callback/subscription survives. |
| Positive application path | Authenticated hello/status request on owned UUID | Correct correlated host result through the same channel; validation precedes any permitted gateway call. |

Receipt of a native rejection, supported channel-denial result, or instrumented host receive is required. A client-side `sendServerMessage()` return value or silence alone is not evidence that a test vector traversed the network or was safely rejected. Every unavailable required observation is NOT_EXECUTED and blocks PASS.

## Ordering and acceptance

For every injected invalid vector: raw receipt or supported transport rejection must be established; validation/rejection occurs before any possible application dispatch; forbidden sentinel counts remain zero in both observation phases. The same must hold during connection and teardown transitions. A valid authenticated request must still succeed, showing the test did not achieve isolation by disabling all communication.

The acceptance record includes package/configuration identities, exact supported relay-exclusion control and its readback, UUID ownership, extension enablement, native receive limits, ordered host observations, sentinel positive controls and attack counts, queue/drop counters, client/server correlation, and cleanup evidence. Native/API exception logs are preserved unmodified.

After isolation passes, independent QA proceeds to the task's existing StudyService/PlatformRuntime command, deterministic reset, authorization, logging, lifecycle and regression requirements in the prescribed tier order. Passing this isolated sentinel test alone does not approve the full feature.
