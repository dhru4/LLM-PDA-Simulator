# TASK-0032 repair cycle 2 implementation

READY_FOR_PRE_QA: YES. Implementation does not issue a QA verdict.

Only the two approved paths changed:
- `app_exts/llmpda.xr.gateway/llmpda_xr_gateway/wss.py`
- `tests/test_xr_interface_protocol.py`

The two existing audited ingress version checks now cover versions 3 and 4. The
worker samples server monotonic/UTC nanoseconds immediately after the final socket
receive, before parsing, session validation and queue admission, then constructs the
existing ReceiveClock. V3 semantics and v1/v2 behavior remain unchanged. There is no
schema, simulator, media, copy, preparation-service or lifecycle behavior change.

The existing frozen test_v4_prepare_exact_payload_and_subprotocol_pin now drives
actual production WssServer over verified loopback TLS with the public pinned
websockets12 client, actual Dispatcher/Sessions, schema2 CommandAudit, and an existing
public-service fixture using repository RuntimeState. It enrolls, selects, then sends
PREPARE with an unrelated browser timestamp. Holding intent fsync proves the service
has not executed prematurely. Releasing it produces exactly one approved-context
preparation and a correlated accepted/durable receipt. Both intent/outcome receive
clock pairs are identical decimal values within server monotonic/UTC bounds. A real
replayed frame closes admission, durably records replay denial, and makes no second
service call. Browser compression offers still negotiate no extension. Existing strict
payload, legacy profile, malformed/bounds/replay and no-compression coverage is retained.

## Validation and source seal

| Command group | Exit | Seconds | Log |
|---|---:|---:|---|
| protocol | 0 | 1.5 | `protocol-final.log` |
| javascript | 0 | 0.188 | `javascript-final.log` |
| project | 0 | 0.14 | `project-final.log` |
| usd | 0 | 0.063 | `usd-final.log` |
| unittest | 0 | 81.703 | `unittest-final.log` |
| build | 0 | 0.359 | `build-final.log` |

Focused protocol5/5, all JavaScript33/33 (17 accepted plus16 Task7), and full Python484/484
pass. All four required repository commands exit0. All final checks ran freshly after
the source freeze; no prior result is relabeled fresh. `protocol-01.log` preserves the
initial test failure: it incorrectly expected a replay receipt from a connection that
correctly closes on hostile replay. Only the new test expectation was corrected to
require closure plus durable rejection; `protocol-02.log` and the final run pass.

Before/after51-file checkpoint SHA256: `9524bd3f504e7639873b17b0b51926ca8e00a6a69a516e30480e3071ad6f89a0`. All51 hashes remain identical through
the final run. The49 unaffected files exactly match repair1 checkpoint
`aaecc707effdce49c17b5eac2b327e4865fcc28e78e3a57c75ac3c141b59c1b2`, including the repaired
public viewport/context barrier and its composition test. `scoped-impact.json` gives
the exact two-file before/after hashes; `repair.diff` is reconstructed from hash-verified
prior source bodies. Original implementation evidence and both prior QA cycles remain
untouched. No test names were added or removed: the frozen105 obligations remain
unchanged, including the original31 Python and16 JavaScript Task7 cases.

Root's repair_02_routing_approval.json and QA1 report/ingress_failure_analysis were read.
The source-supported diagnosis is consistent with the header-only native audit; this
repair does not claim an observed raw ingress trace or close code from that QA run.
The read-only trust-complete external anchor canonical digest remains
`5ba451b66c3a12edc94310dfafd8e1762fdef9147c81763c88b83a66d52c783a`.
No gate/native/browser QA, Git action, trust/install change, vendor patch, or unrelated
repair ran. These are offline implementation checks. No implementation blocker remains;
Root's fresh gate and independent native QA remain required.
