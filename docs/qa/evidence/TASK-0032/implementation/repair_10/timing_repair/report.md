# Cumulative10 Pre-QA timing rework

READY_FOR_PRE_QA. Same cumulative10/readiness rework; no QA cycle or count increment.
Root's unchanged120s gate deadline rejected the prior123.562s host suite. The prior
successful implementation run and both gate failure receipts remain immutable.

Only tests/test_xr_interface_web_host.py changed. The shared HTTP fixture now opens
TCP explicitly to its bound127.0.0.1 listener, then wraps that socket using the same
CA-validating SSLContext and server_hostname=conn.host (localhost). HTTPSConnection
still names localhost; SNI/hostname verification, exact Host/Origin, HTTP requests,
all11 test cases and every existing assertion remain. No timeout was shortened or
mocked, and the real production5s upstream timeout test remains intact. Production,
immutable harness, frozen105 authority and anchor are untouched.

The measured original seven-request case took15.063s. Resolver order was ::1 then
127.0.0.1 while the listener bound IPv4; each localhost TCP connection took2.000–2.031s.
After selecting the listener's actual address, the same test took1.166s, with TCP
connects0–0.031s. This isolates address-family fallback delay in the fixture. It is
not a change or claim about actual participant network/runtime behavior. Safe timing
receipts and both raw probe logs are retained beside this report.

Final fresh checks on frozen source:

- Web-host: 11 PASS, 9.063s, exit0 (previous123.562s).
- Composition: 10 PASS, exit0.
- JavaScript: 44 PASS, zero skipped, exit0.
- Project validator: PASS, exit0.
- USD path validator: PASS, exit0.
- Full Python unittest: 495 PASS, exit0.
- Extension build: PASS, exit0.

Actual commands/durations/exits/log hashes are in results.json. Pinned installed
websockets12 and authorized owned TLS fixtures used the existing runtime. No native/
browser/Git/gate execution or additional scope change. No blocker.

51-file checkpoint-before/after SHA256:
`9c6217cdc002b29187a74ba6180ca7e013843540a14319af2b39bf28c1d86f3c`.
Changed test SHA256:`e04c51de972ecd368e4bc9199916f35df8f7b575ce433c4dac2b189125c18e9e` (23248bytes).
Other50 source files match original repair10 checkpoint
a1bd51bfffd0a6103d140dca99fc4c38073aa98a2b310f97e435bd1c1fceb685.
All original repair10 sealed artifacts and all70 QA9 seal entries verified unchanged
before and after. Original repair10 evidence seal:`adcbfe07926f1dd21bfb7f9d1eb70b20c3593dc57036274e788c0d274d73db94`.
Exact scoped.diff, original file/checkpoint and preservation receipts retained.
Section9 append only; Root runs the next unchanged gate. Original cumulative10
native/media/signaling/Meta QA obligations and historical cause limitations remain.
