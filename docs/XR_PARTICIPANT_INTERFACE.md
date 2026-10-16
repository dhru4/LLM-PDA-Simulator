# XR Integration Task7 participant interface

Task7 is an explicit deployment on accepted Kit 110.3, native CloudXR 6.0.8 and
CloudXR.js 6.1.0. It borrows the existing editor-owned StudyService through the
public `ensure_existing_study_service` accessor. The gateway uses one owned
post-update callback. It does not create a second manager, runtime, logger or
scientific lifecycle. Normal desktop startup and v1/v2/v3 remain unchanged.

The operator supplies approved scenario/Condition/context bundles. Each Task7
bundle must explicitly specify `runtime_mode: "VALIDATION"`,
`warning_execution_mode: "PREPARED"`, and the existing warning acknowledgment.
No demo mode, default identity, first selection, trial-number increment or hidden
preparation is inferred. The original scientific logger stays required for running
coherence. LIVE_EXTERNAL is unavailable through this interface.

## Private deployment inputs

Keep all certificates, keys, grants, proofs and JSON configuration outside the
repository. Protect them with the operator's filesystem access controls. The tools
do not print their values, change trust stores, enable insecure origins, alter
machine XR runtimes or change firewall rules. Both browser HTTPS and control WSS
must use a CA trusted by the actual browser with an exact SAN/hostname. Node extra-CA
verification is not browser trust evidence.

Create an external control JSON with exactly these keys:

| Key | Required value |
|---|---|
| protocol_version | Integer 4 |
| address, port, authority | Explicit local bind address, valid port, exact host:port authority |
| origins | Finite exact HTTPS participant origin list |
| certificate, private_key | Absolute external PEM paths |
| client_id | Existing strict gateway identifier |
| permissions | Approved subset of status, catalog, select, PREPARE, START, RESET, ABORT |
| grant | Cryptographically generated 32-byte URL-safe token (43 characters) |
| grant_expires_at | Absolute UTC Unix expiry, at most 900 seconds from generation |
| catalog | Approved existing bundle objects, including complete context; no paths from the browser |
| lan_approved | Explicit boolean; false restricts binding to loopback |

Each catalog item uses the unchanged keys `id`, `label`, optional `description`,
`scenario`, `condition`, `runtime_mode`, `warning_execution_mode`, `context`, and
`warning_acknowledged`. Scenario and Condition are the approved JSON objects, not
browser URLs or filenames. Context uses the existing experiment schema exactly.
Labels/descriptions must satisfy the accepted bounded plain-text catalog contract.

Create an external interface JSON with exactly:

| Key | Required value |
|---|---|
| address, port, authority | HTTPS bind and exact host:port |
| origin | Exact https://authority, present in control origins |
| certificate, private_key | Absolute external PEM paths |
| control_config | Absolute path of the external v4 control JSON |
| enrollment_proof | Independent cryptographically generated 43-character URL-safe token |
| development_enabled | Explicit boolean; enables only the authenticated dev route |
| media | perEyeWidth, perEyeHeight, deviceFrameRate, maxStreamingBitrateKbps |
| lan_approved | Explicit boolean |

Media dimensions are multiples of 64 in 256–4096; frame rate is 30–120; bitrate is
1000–150000 Kbps. These are configuration bounds, not promised performance. A
representative media object is `{"perEyeWidth":1024,"perEyeHeight":1024,
"deviceFrameRate":60,"maxStreamingBitrateKbps":50000}`.

Set `XR_GATEWAY_WEBSOCKETS_PATH` to the installed pinned websockets 12.0 public
package directory when the Python environment does not already provide it. On the
approved Windows host this is
`C:/Users/Dhru/AppData/Local/ov/data/exts/v2/omni.kit.pip_archive-02f133f0ec657f1a/pip_prebundle`.
The launcher validates the accepted migration receipt/profile through the existing
Kit launcher. Use the explicit external paths:

```text
python tools/fetch_xr_participant_dependencies.py --verify
python tools/launch_xr_interface.py --kit-root <accepted-kit-root> --private-config <external-interface-json> --dry-run
python tools/launch_xr_interface.py --kit-root <accepted-kit-root> --private-config <external-interface-json>
```

The Task7 child receives only `LLMPDA_XR_INTERFACE_CONFIG` for this composition;
legacy gateway/version variables and Meta runtime overrides are excluded from the
child environment. The accepted Task5 launcher is unchanged. Open the approved
saved highway stage normally; no researcher panel action or initial bundle is
needed to create the service. Absent, closed or replaced stages fail closed.

Open `/participant/enroll` on the trusted origin and enter the one-use proof. It is
sent only in a bounded POST body. The host issues a Secure, HttpOnly, SameSite=Strict
cookie scoped to `/participant/`. An exact-origin POST bootstrap returns the WSS
grant only to that enrolled browser; it remains in memory. No proof/grant is placed
in a URL, storage or logs. Expiry is absolute and reloading never renews it.

## Participant behavior and provenance

Task 9 changes the participant flow to **Connect → Enter XR**. Selection, preparation
and START use the PC/researcher panel. The immersive view contains only the streamed
Omniverse simulation and one small lower-edge media badge; no menu or trial actions
are rendered or accepted while entering/inside XR. Enter XR performs no selection,
PREPARE, START, RESET or ABORT. The existing pre-XR webpage/enrollment/Connect flow,
authentication and server command capability/admission rules remain unchanged.

The badge uses **Connected**, **Reconnecting**, **Disconnected**. Connected requires
an owned active XR session, that attempt's stream-start callback, streaming true and
the SDK's current Connected state. Connecting/initial setup is Reconnecting. Missing
current stream evidence, terminal SDK states, media/context/frame loss and cleanup
are Disconnected. Retired delegates, session-end events and frames cannot change a
replacement view. Genuine media loss retains existing cleanup; recovery is explicit
Enter XR, with no automatic retry or trial restart. These labels describe SDK media
readiness, not scientific readiness or independently measured frame freshness.

Control/WSS loss and renewal remain separate from media: live media stays Connected
when control fails. Existing control feedback stays on the webpage; valid connected
control status clears only the obsolete connection-loss message. It neither restarts
stopped polling nor clears unknown/audit-failed outcomes. Diagnostics remain bounded
and developer-only. The existing approved copy is retained, with the two specifically
approved new words Reconnecting and Disconnected; Connected was already approved.

Headset input changes the view only. Hand-tracking remains required at session entry;
no controller or insecure fallback is introduced. Real, simulated and lost input
remain locally distinct and never enter commands or scientific logs. Eyes remain
unavailable. The legacy interaction helpers and server protocol are retained for
regression compatibility, but immersive status composition creates zero hit targets.
Browser/OS forced exit releases local resources and cannot guarantee ABORT; the
researcher controls the trial through the authoritative PC interface.

V4 PREPARE calls the existing `prepare_warning(exact_selected_context)` once per
successful selection. START still requires the original current completed artifact
and identity checks. The schema2 operational command audit records receive clocks,
intent and actual outcome; schema1 remains default and rejects PREPARE. Failed audit
ownership stays quarantined using the accepted core ownership marker; reconnect or
module reload cannot create a replacement writer.

## Fixed resource and media boundary

The HTTPS host admits at most four sockets before TLS, with five-second handshake/
request deadlines, 4096-byte headers, 32 fields, a 1024-byte request line and a
256-byte body. Only fixed static GETs and enrollment/bootstrap POSTs exist; there
are no command POST routes, chunking, pipelining or HTTP keepalive. Static assets are
capped at 8 MiB, bootstrap at 4096 bytes, enrollment at two/s with burst four. CSP
has no unsafe-inline/eval, and responses have no-store, nosniff, no-referrer and
origin-scoped XR permissions. Do not broaden policy if a vendor deployment fails.

CloudXR's public `signalingResourcePath='participant/media'` produces only
`/participant/media/sign_in`, proxied to fixed `ws://127.0.0.1:49100/sign_in`. At most
768 bytes of nonsecret negotiation query metadata may pass; no cookie/proof passes
upstream. There is one authenticated media connection, 64 KiB message bounds, no
compression/fragmentation, four queued messages/256 KiB per direction, 64 messages/s
with burst128, five-second upstream/write deadlines, 30-second idle and 900-second
maximum lifetime. Oversized declared lengths reject before payload arrival. Shutdown
closes paired sockets and joins owned workers within ten seconds or reports failure.

WebRTC video follows native CloudXR media. These signaling bounds do not bound
proprietary video buffers or establish vendor generic-message predispatch isolation.
The client never sends generic application messages or subscribes to their channels.
Only public view APIs set the transient CloudXR runtime/profile and driver's view;
there is no USD/physics/timeline write. Owned settings are restored only if unchanged.
Native inactivity plus a bounded same-context viewport render barrier precede clean
view release; a disable request alone is insufficient proof.

## Validation limits

### Task 10 projection recovery

The webpage adds **Exit XR** and **Reconnect**. Exit XR releases the browser's
owned XR/media resources and returns to the page; it never sends a trial command.
After session/media loss, Reconnect repeats the existing authenticated control
connection, and Enter XR remains a separate explicit action. Control-only reconnect
also remains available while media is active. One control poller survives media
exit/loss; uncertainty and audit outcomes retain their existing client semantics.

Entry is blocked while an earlier request or session end is retiring. A context
loss during `makeXRCompatible` is allowed to restore through that API; a failed or
still-lost context cannot allocate the SDK session. Live context loss, natural XR
end, frame errors, SDK stop and terminal SDK state observed on a frame retire the
view. Visibility changes alone do not end it. Connected remains SDK readiness,
not a decoded-frame freshness measurement; no frame-age watchdog is introduced.

The exact session end event can establish the ordinary already-ended
`InvalidStateError` race. Other end errors or local resource-disposal failures
retain a failed retirement barrier and do not permit a replacement in that page
lifetime. An unresolved entry/end promise continues to block reentry. Pagehide
invalidates pending setup and disposes its owner; BFCache restore requires an
explicit authenticated Connect and never resumes XR or a trial automatically.

Task 10 focused offline checks are `tests/test_xr_projection_reliability.py`, the
close-recovery, launcher, packaging and web-host suites, project validation and
pinned dependency verification. Unrelated simulator/physics checks are preserved
without rerunning under the task-specific researcher instruction. These checks do
not establish physical Quest behavior or independent runtime QA approval.

Task10 independent browser/native QA passed on 2026-10-16 after one status-display
repair. Exit XR preserves control-loss and uncertain-outcome feedback, including
when media retirement fails. Real native media loss/reconnect passed twice, with
an additional recovery after repair. Exit/reentry preserved a running PC trial;
recovery sent no trial commands. Evidence and the exact reuse/coverage limits are
in `docs/qa/evidence/TASK-0037/qa_cycle_1_resume/report.md`. Chrome/IWER substituted
for unavailable Quest2 hardware; physical headset acceptance remains pending.

For broader interface releases, run all four repository checks and the six focused Python suites plus all old/new
JavaScript tests. Implementation checks do not grant runtime approval. Fresh QA must
prove actual browser certificate trust, SDK fresh load under CSP, actual decoded
native stereo media, real production UI hand/head events, exact audit/lifecycle
behavior, native cleanup and natural exit. IWER is synthetic input, not physical
hand/eye sensing or optical stereo. Physical headset comfort, wireless quality and
latency remain manual follow-up claims, never inferred from emulator success.
