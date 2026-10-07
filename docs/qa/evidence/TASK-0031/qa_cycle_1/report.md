# TASK-0031 independent QA cycle 1 — FAIL

Primary recommendation: **TEST_ERROR**. Tier 4 stopped at the first failed assertion. This is not a product PASS and does not establish that the unfinished fault/resource gates work.

## Failure

Native run `fault_pre_9ecd5c6a90ac4808825e3054b683a015`, Kit PID32388, at 2026-10-07T20:08:55.695Z: `fault_client.mjs:13:206` required reconnect `select('demo')` to reject with exactly `audit_failed`; it rejected with `unavailable`. The Node assertion failed and Kit naturally exited1. The failure is in the QA-only exact rejection-token expectation. R1 permits fatal audit/security errors to close independently (design-r1.md:23); the frozen requirement is closed mutation admission and preserved truth, not this specific client token.

The bounded public `CommandAudit.for_tests` fsync injection blocked and then failed intent call2. Before release, actual service event_sequence stayed1; after the failure it remained1 and runtime was armed. Production START returned accepted=false, READY, audit=failed, reason=audit_failed, with both action flags false. No automatic retry occurred. A fresh verified-TLS reconnect returned a safe latched status, ready=true but startAllowed/resetAllowed=false. These observations passed before the incorrect predicate.

The subsequent native post-select no-mutation assertion was never reached. The select disconnect's precise internal cause is not instrumented, and select takes non-lifecycle ReadWork rather than the lifecycle admission-failure branch. Do not reinterpret the token mismatch as proof of a particular transport cause or as completed latch coverage. Classification confidence is high about the overspecified token and medium about the underlying close cause. No production repair is justified by this token alone.

Reproduction: fresh task3-compatible Kit110.3 XR app, explicit version3 local marker/config; disable the ordinary gateway owner after clean release; create the real public GatewayOwner with same editor service accessor and public post-update subscription, supplying only the admitted public audit test constructor. Run production LifecycleClient over verified TLS, select the approved demo, prepare warning locally, START with the bounded failing intent fsync, reconnect/status/select. Frozen helper/input hashes and full raw logs are under the failing run. There was no private simulator/singleton patch or scientific logger corruption.

## Objective results

| Gate | Result | Evidence |
|---|---|---|
| Frozen trust and independent Pre-QA | PASS99/99 | pre_qa_independent.json; external Root-supplied canonical anchor2608d3d2daabd92a26563b3fa4a666d3a92702903b89cf1df76725f4b647304f |
| Tier1 four repository commands | PASS, each exit0 | tier1_commands.json; validate_project.log, validate_usd_paths.log, unittest_full.log (453), build_extension.log |
| All JS tests and production import preflight | PASS17; imports resolved | javascript.log; production_import_preflight.json |
| Tier2 native smoke | PASS20, natural exit0 | tier2_summary.json; smoke_dc164414f87045f7ada53304a400f769 |
| Tier3 native feature/regression | PASS55,64 wire replies,16 lifecycle receipts correlated to16 journal outcomes, natural exit0 | tier3_summary.json; feature_94c842a105f248efa4170acba8e71e0d |
| Tier4 security and ordinary lifecycle portion | PASS61 native/35 security cases, natural exit0 | tier4_security_summary.json; adversarial_1b4b0a8fd03b4bb5b18d49a5aa1cd052 |
| Tier4 pre-mutation storage failure | PARTIAL observations; failed QA assertion | failure_analysis.json; failing run/native.json, client.json, client.log, failure.txt, kit.log |
| Remaining Tier4 and final confidence | NOT_EXECUTED; blocks PASS | Explicit list below |

Tier3 used actual public START/RESET/ABORT and authoritative replies. RESET remained deterministic after3 subsequent updates, with time0, cleared events/HMI/perception and prepared transforms. Real scheduler TOR at3s, release/HMI and natural completion used the unchanged admitted early-TOR definition and saved fixed-visual/no-warning Conditions with fresh synthetic contexts. Logs/no-overwrite, local preparation/freshness, catalog/selection/repeat/unknown/load failures and state/permission cases were checked; no forced scientific state or borrowed waiver.

Tier4 security covered actual TLS/auth/HTTP/frame/message/depth/version/rate/queue/replay/session bounds, two pre-TLS slots and idle behavior. Live Kit sentinel had2 positive local controls and0 network events. Three native reconnect/disable/re-enable/shutdown cycles maintained owned resources and no stale mutation. Actual final-recv clock provenance preceded owner delay by2,406,000,000ns; browser timestamp999999 was ignored. Replay retained not_ready then replay outcomes with no execution, and wrong-session audit used the enrolled trusted session. These successful portions do not replace the later fault/admission requirements.

## Unexecuted required coverage

- Post-select authoritative zero-extra-mutation check after fatal reconnect (helper stopped before latch_unchanged).
- Fatal audit latch across native stage replacement and public extension re-enable; genuine public failed-startup/retained-owner composition guard.
- Post-mutation outcome fsync failure: actual accepted=true/audit=failed truth, no retry or rollback, and latch persistence.
- Complete independent bounded audit admission: 32 outstanding plus 2 reserved denial slots, writer8, attempt1024 and file4MiB limits, admitted record retention and redacted unadmitted overflow.
- Complete independent durable-intent cancellation matrix for disconnect, RESET/ABORT, stage loss and shutdown, including executed-outcome retention and bounded10s failed ownership truth.
- Final native confidence gate after completion of the remaining fault/admission cases.

Fresh unit tests cover related logic, but are not substitutes for these independent applicable native/edge proofs. Full-regression harness decision was FRESH_FULL_APPLICABLE_QA, with no PASS_REUSED (checkpoint_reuse_decision.json). All old QA0/MetaUI results stay historical and unchanged; withdrawn extra interface criteria were not rerun or claimed fixed.

## Provenance, integrity and cleanup

Node v24.19.0 at `C:/Users/Dhru/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/bin/node.exe` ran the unchanged production LifecycleClient with diagnostic ws constructor (Playwright bundle1.62.1), exact HTTPS Origin and compression disabled. TLS verification used a fresh ephemeral public CA through NODE_EXTRA_CA_CERTS, with no insecure TLS or persistent truststore edit. This proves the control channel to the pinned Kit110.3 same editor-owned service; it is not browser/headset/media evidence.

Each native phase froze helper/input hashes before launch. Helpers copied from QA0 had independent provenance; no prior PASS was reused. Current source21 match checkpoint-after-02 rawSHA85ca31cb1cc63082a4c832fd114fcb358db4d82e9ec7c7d6775e6e13ec9b8465 before/after. Source scene SHA22ec6c5951943de46c3c1cacf11971486def1b31194f1ee241dc12b9d20a1266 is unchanged. Historical180, protected4982, out-of-scope baseline source and prior refs are unchanged (source_checkpoint_after.json, historical_preservation_after.json, protected_preservation_after.json).

final_cleanup.json checks PID+executable+creation time identities: all4 owned Kit runs and recorded owned children are absent, port19443 has no listener, all credential sets were removed, and stages closed without saving through public render barriers. Existing Meta frontend identity is unchanged. No final cleanup killed any process. The fault run exited naturally1 from the QA assertion; it is not a clean-exit PASS. Its cleanup completed without a native vendor assertion; its Kit log retains the expected QA AssertionError. Failed audit state is not relabelled clean merely because the process exited.

## Recommended route

Root classifies/routes; retain this cycle FAIL. Smallest next-cycle correction is QA-only: record exact wire/close/error provenance and assert bounded rejection/closed admission together with unchanged authoritative state after the request, rather than require one token or accept any error. Apply that review to both select assertions before freezing fresh helpers. Preserve all existing evidence; finish remaining required cases only after fresh Root admission. No production edit, automatic retry cycle, commit, push or merge was performed.
