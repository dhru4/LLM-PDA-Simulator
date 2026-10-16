# TASK-0032 QA repair cycle2 — FAIL

First failing tier: **Tier3**. Classification recommendation: **ENVIRONMENT_ERROR**.
The repaired v4 receive-clock/PREPARE path passes actual Kit smoke and the executed
native feature baseline. Required browser acceptance cannot execute because an
operator-approved browser-trusted HTTPS/WSS hostname and matching certificate/key
deployment have not been supplied. Root confirmed the owner question remains
pending after native smoke. No certificate bypass, trust import, replacement
transport or physical-headset requirement was introduced.

Expected: the production browser enrollment/bootstrap/UI must drive authenticated
v4 controls through synthetic IWER head-look and hand primary pinch, with actual
decoded native CloudXR cockpit/highway imagery in both XR views. Observed: no
approved trusted deployment is available to start that test. Browser operations,
IWER input and decoded stereo are **NOT_EXECUTED**, not failed media observations.
The planning certificate filter did not establish trust; its zero scoped matches
do not prove no domain certificate exists elsewhere. See
`browser_prerequisite_failure.json` for exact prerequisite evidence and limitations.

| Phase | Result and provenance |
|---|---|
| Independent anchor/gate | READY105; exact external canonical digest, approval tuple and obligation equality |
| Ingress protocol regression | Fresh5 PASS, real loopback TLS offline test; not Kit evidence |
| Project/USD/unittest/build | Fresh, all exit0;484 Python tests |
| JavaScript |33 PASS_REUSED from QA1; repository harness exact source/test/helper/runtime fingerprint and impact verification |
| Native minimal smoke | Fresh20 native +10 production-client assertions PASS; natural Kit exit0 |
| Executed native feature baseline | Fresh40 native +25 production-client assertions PASS; natural Kit exit0 |
| Full feature acceptance | Incomplete: browser prerequisite fails Tier3; no overall native/full-regression PASS claimed |
| Browser/IWER/decoded native stereo | NOT_EXECUTED, blocking |
| Remaining native compatibility/service-stage replacement, edge/security/replay/audit-fault/quarantine/bounds/loss/reconnect/repeated cleanup | NOT_EXECUTED, remain required |
| Final runtime confidence gate | NOT_EXECUTED, remain required |

Smoke run `smoke_602b874a77534421a91f04c83bc515f4`, Kit PID21816, and feature run
`feature_613dbf8b7e5949568135c2506faf3f96`, PID12008, used pinned Kit110.3.0,
the existing XR app and unchanged `scenes/highway_v4_physics.usda`. Ordinary
participant composition started EMPTY without panel actions or preseed, using
the same editor-owned StudyService. Node24 ran the production InterfaceClient
with verified ephemeral CA TLS, exact Origin and no compression. This is native
control evidence only, not browser, headset, IWER or media-decoding proof.

Smoke observed v4 hello/status/catalog/select, explicit PREPARE, START and RESET.
The bounded read-only readiness wait reached authoritative ready/startAllowed
103ms after polling began; it did not infer readiness from receipt durability.
Actual RESET left the service armed and timeline time0 after three updates.
The default production render barrier completed using real matching-context frames.

The feature run used the exact admitted early-TOR fixture with unchanged fixed
visual and no-warning conditions and fresh synthetic contexts. Both trials fired
the real scheduler TOR at3s, released automation, reached natural completion and
saved scientific logs. Visual HMI matched the frozen plan and appeared/cleared;
the no-warning trial stayed visually silent. Live perception was observed.
RESET after three updates restored prepared transforms, time0, empty events/HMI
and null perception. Remote ABORT and public desktop StudyService.reset passed.
Saved log hashes remained unchanged, including after later resets/abort.

The actual schema2 journals contain3 smoke and9 feature intent/outcome pairs.
Feature wire receipts correlate by exact request/session and command/result/reason;
smoke receipts correlate in order by command/result/reason. Receive clocks are
numeric, monotonic across intent admission and UTC-bounded by their actual native
runs. No duplicate native PREPARE reproduction was needed. Full adversarial replay
and clock-delay coverage remains incomplete despite the passing offline regression.

Both owned runtimes disabled the participant composition, reached XR inactivity,
released WSS workers/subscription/audit writer/public claim, completed public render
barriers and closed the stage without saving. Both exited naturally0; exact-owned
helper identities were already exited at final cleanup, with no helper termination.
No owned processes or listeners on19443/19444/49100 remained. External credential
directories were removed. Owner processes were untouched. Full Kit/console logs
remain on disk; review found no Error, AssertionError or Python traceback. Existing
shutdown warnings remain preserved rather than suppressed.

All51 source files match checkpoint
`9524bd3f504e7639873b17b0b51926ca8e00a6a69a516e30480e3071ad6f89a0`.
QA0 sealed22 and QA1 sealed63 files,6777 protected tracked files,1052 preexisting
untracked files,1381 accepted Task6 raw evidence files and accepted refs remain
byte-exact. No production/authority/scientific input edits or Git mutations occurred.

`phase_checkpoint_final.json` and its evidence-only dependency map preserve six
PASS_CURRENT phases (four repository commands, smoke and the bounded feature
baseline), one PASS_REUSED JS phase, the browser-prerequisite FAIL and all required
incomplete phases. Fresh protocol5 is also preserved separately in its raw receipt.
Before-launch helper/config/input/source/runtime hashes and after-run facts are
retained. Whole-profile changes in both runs affect the recorded
viewport.ready/shader_count setting; no Task31 exception or exclusion is inherited.
Future native reuse requires independent comparison and must fail closed on missing
dependency facts: the ws adapter path/version was observed, but its byte digest was
only captured after these runs, not independently before launch. This limitation
does not relabel executed native tests or manufacture a reuse permission.

Recommend Root resolve the trusted deployment prerequisite and route the remaining
required QA with fresh admission and independent checkpoint eligibility. Strict
Tier4 and final-confidence work did not run after this Tier3 blocker. Physical
headset sensing, optical stereo, wireless quality, comfort and timing remain
unclaimed manual lab limitations.
