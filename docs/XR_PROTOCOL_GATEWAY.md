# XR WSS control gateway

This optional frontend controls the existing editor-owned `StudyService` through
strict v1 messages. CloudXR continues to carry media. The WSS gateway neither
uses the generic Kit event bus nor disables NVIDIA's stock CloudXR relay; this
is not a complete CloudXR deployment-security claim. Task 2 remains unaccepted.

The implementation is subject to TASK-0029 independent native QA and researcher
acceptance. Offline test success alone does not establish runtime readiness.

## Local setup

The additive extension is `app_exts/llmpda.xr.gateway`. It depends on the installed
`omni.kit.pip_archive` and rejects any `websockets` version other than 12.0. It uses
the public Sans-I/O API and Python's standard TLS implementation. No package
installation or NVIDIA patch is needed.

In PowerShell 7, run `tools/create_xr_gateway_credentials.ps1 -PrivateDirectory
<new-absolute-external-directory>`. The tool creates an ephemeral CA and SAN
server certificate valid for four hours, a leaf private key, and `gateway.json`.
The directory permits only the current user and SYSTEM. The CA private key is
never written. The generated grant expires fifteen minutes after generation;
reloading the extension does not renew it. The helper prints only public
fingerprints and the private config location. A preexisting directory is rejected.
Alternatively use operator-provided server certificates and keys.

The operator edits the private `gateway.json` locally. Its exact keys are:
`address`, `port`, `authority`, `origins`, `certificate`, `private_key`, `client_id`,
`permissions`, `grant`, `grant_expires_at`, `catalog`, `lan_approved`. Default bind
is `127.0.0.1`; a different interface requires `lan_approved: true`. Set the exact
HTTPS origins and Host authority used by the client. Certificates and config must
remain outside this repository. Never put the grant in a command argument, URL,
cookie, browser storage, source, log, or telemetry. Deliver it through an
operator-controlled local channel into client memory. Rotate by creating a fresh
private directory/config and grant after the old gateway has shut down.

Permissions are an explicit array chosen from `status`, `catalog`, `select`,
`START`, `RESET`, `ABORT`; the generated list is empty. RESET/ABORT are never
inferred from START. Catalog is an array of at most 64 local approved bundles:

```text
id, label, scenario, condition, runtime_mode, warning_execution_mode,
context, warning_acknowledged
```

`scenario` and `condition` are complete, researcher-approved JSON object
snapshots. `context` is the existing local experiment context, including any
required synthetic/participant identity and trial fields; it never crosses the
wire. `runtime_mode` is an exact existing mode (AUTHORING, PARTICIPANT, VALIDATION,
REPLAY); `warning_execution_mode` is PREPARED or LIVE_EXTERNAL. The local boolean
`warning_acknowledged` records the operator's existing warning acknowledgment
policy and must be true for remote START. The gateway creates no provider,
personalization, device, warning, study, or logging configuration. Configure
these through the existing approved local workflow first.

Launch additively using `tools/launch_xr_gateway.py --kit-root <pinned-kit-root>
--private-config <external-gateway.json>` and the accepted launcher's optional
runtime/scene/provenance/view flags. The private config *path* is handed to Kit
through `LLMPDA_XR_GATEWAY_CONFIG`; its contents never enter the command line.
The accepted application and provenance files are unchanged. `--dry-run` is
read-only. Enabling the extension without the environment variable is inert.

The normal editor creates its service lazily. The gateway remains unavailable
until local normal UI/setup creates that service. Module-level
`llm_pda_simulator.extension.get_existing_study_service()` is a read-only borrowed
reference, published weakly by the normal extension owner; it never creates a
service. Every update verifies that owner and the current stage. Local catalog
and context are bound automatically to that same service. Shutdown never calls
its shutdown method.

Browsers must already trust the certificate's CA for its exact SAN hostname, or
the operator must explicitly manage that trust. The helper does not modify trust
stores. There is no insecure TLS or plaintext fallback. For diagnostic native QA,
the production JavaScript module may run in Node with a WebSocket constructor
adapter supplying an exact Origin and `NODE_EXTRA_CA_CERTS` pointing to the
ephemeral public CA. Record that as Node/WSS validation, not browser/headset QA.

Cleanup: shut down the gateway, dispose the client, and run the credential helper
with `-PrivateDirectory <same-directory> -Cleanup`. Cleanup verifies its exact
path/current-user marker and rejects reparse points before deleting that owned
directory. No participant data belongs in it.

## Wire and ownership

Endpoint is exactly `wss://<authority>/xr-control`, subprotocol
`llmpda.xr.control.v1`. The first frame must be a TLS-protected `hello` containing
the ephemeral 43-character base64url grant and a new 32-lowercase-hex nonce.
No catalog or status is returned before authentication. One session is admitted;
a second enrollment is rejected without displacing it. Enrollment nonce storage
is capped at 32, requiring grant rotation when full. Sessions and grants last at
most fifteen minutes; a socket idles out after thirty seconds.

Every envelope has `version: 1`, `type`, `client_id`, `session_id`, `request_id`,
`sequence`, and `payload`. Only initial hello has null session and sequence 1.
An optional diagnostic timestamp is exactly `{clock_domain:
'browser_monotonic_ms', value: <finite nonnegative number>}`. It supplies no
clock mapping or latency guarantee. IDs, exact payloads and responses are defined
in the Python/JavaScript protocol modules. Duplicate keys, BOM, trailing values,
nonfinite numbers, bool-as-integer, unknown fields/types, prototype keys, paths,
code and gaze inputs reject before host invocation. Limits are 2048 UTF-8 wire
bytes, 1024 serialized payload bytes and nesting depth 3.

The browser exports `WssTransport` from `clients/xr_gateway/wss_transport.js`.
Call `connect()` then `request(type, payload)`. Hello returns permitted tokens
and host revision. Status returns authoritative state/epoch/selection/readiness.
Catalog takes `{cursor: 0..63}` and returns at most two ID/label entries and a
next cursor. Selection takes `{selection_id, host_revision}`. START/RESET/ABORT
take `{host_revision}`. Use the latest observed revision. Host result/error
retains the request ID and has its own increasing sequence. Reconnect creates a
new session/nonce and never retries a mutation. Disposal clears the grant.

Selection calls existing `prepare_trial`; START calls strict `start(context)`.
Warning-bearing preparation still requires the local researcher to prepare the
current warning. Source/context/mode/artifact/generation/readiness/permissions
and runtime observations are rechecked on the Kit thread immediately before
dispatch. Local lifecycle, stage, context, source or permission changes retire
the session and pending work. Local warning artifact changes advance revision,
making older commands stale. RESET/ABORT return their correlated actual state
before closing. Exceptions produce only bounded allowlisted error codes.

One acceptor owns two pre-TLS connection slots and at most two workers. Admission
is 16/s burst 4; listener backlog 4. Socket buffers request 8192 bytes (actual OS
values are observable in `socket_buffers`); reads cap at 2048. TLS/HTTP/hello
deadlines are each 3 seconds, incomplete frame 2 seconds, write/close 1 second.
HTTP headers cap at 8192 bytes, 4096 per line and 32 headers. Exact Host/Origin/
path/subprotocol are required; extension offers, binary and fragmented messages
are rejected. The library owns framing, ping and close semantics. Raw byte rate
is 16384/s burst 8192; frame rate 32/s burst 8; application rate 16/s burst 8.
Queues cap at 32 each; updates process at most one mutation and four reads, with
2-second work TTL. Request IDs cap at 256 without eviction. Shutdown bounds
resource joins to five seconds and refuses replacement after teardown failure.

## Implementation verification

Run the six `tests/test_xr_gateway_*.py` suites and
`node --test clients/xr_gateway/tests/gateway.test.mjs`, then the four unchanged
repository validation/build commands. The WSS suite uses a temporary private
certificate directory and verified local TLS; it requires PowerShell 7 and the
pinned installed websockets prebundle (override its path with
`XR_GATEWAY_WEBSOCKETS_PATH`). It neither launches Kit nor represents native QA.
Independent QA must prove the actual production JS-to-WSS-to-editor-service
route, all operations/rejections, reconnect/re-enable/shutdown cycles and the
required baseline runtime regressions before a release-candidate claim.
