# TASK0034 QA cycle1 checkpoint

Overall verdict: **FAIL**. Primary classification: **TEST_ERROR**.

Expected: after public enrollment/cookie/bootstrap, send a correctly validated
client v4 hello and observe authoritative authenticated status, without trial
commands. Observed: native Wi-Fi readiness, specific binds, matching trusted IP SAN
and six HTTPS200 responses passed, then the QA harness called the gateway's
server-response-only protocol.encode helper for client hello. That helper calls
decode(server=True), so ProtocolError invalid occurs locally before sending hello.
Public enrollment and bootstrap already succeeded; no raw control grant was read.

Unchanged JS public client envelope uses JSON serialization then validation with
server=false. qa_protocol_check.py independently reproduces the mistaken helper
assumption and verifies the corrected client envelope. No candidate failure or
production edit is inferred. Native_result.json retains failed exact attempt;
native_gui.json has normal stopping/stopped events. Full native logs and source
remain unchanged. No secret literals found in Task34 evidence against actual fresh
proof/public bootstrap grant/cookie; CA/key/templates/scene unchanged.

Root explicitly classifies TEST_ERROR and authorizes test-only correction and a
fresh scoped acceptance re-execution under resume_1, distinct from excluded
reopening behavior tests. Before that attempt, verify exact original owned PIDs,
listeners/run/lease absent from normal cleanup. Reuse valid fresh offline checks;
no implementation repair counted (0/3). No restart/stale-lease/second-instance or
scene-loading stop investigation.
