# TASK-0031 independent QA cycle3 — FAIL

Overall verdict: **FAIL**. Classification recommendation: **TEST_ERROR**. Final allowed repair cycle3/3; recommend **HUMAN_REVIEW_REQUIRED**. No production repair, further native run, Git commit, push or merge was performed after failure.

The supplemental required native compatibility probe applied an incorrect v2 success-field expectation to the preserved v1 status response. `compatibility_client.mjs` asserted `result.status.outcome === 'status'`. Actual verified-TLS v1 response was:

```json
{"host_revision":1,"state":"EMPTY","epoch":0,"selected_id":null,"ready":false}
```

The production v1 branch in `app_exts/llmpda.xr.gateway/llmpda_xr_gateway/host.py:208` returns `dict(self.snapshot)` for status. It does not promise an `outcome` field. Native v1 enrollment, ordinary default startup and absence of an audit writer/ownership claim passed. This assertion does not demonstrate a production defect. QA should have checked this exact legacy schema before launching the helper.

Failure: `v1_production_client_tls_status`, `native_compatibility.py:32`; run `compatibility_27af4db35c8642ee94aec620595c9be2`, Kit PID32688. Client error records `undefined` versus expected `status`. Full `failure.txt`, `client` receipt, native assertions, console and Kit logs remain in that run. The process exited naturally1 for the caught QA assertion. No Kit engine `[Error]` or native assertion failure occurred.

The gap was identified during final coverage review, after the original v3 feature/security/fault/bounds/confidence sequence had passed. The added compatibility check therefore ran late; it was not part of the earlier 348 successful native assertions. QA stopped at its first failing assertion. Earlier completed evidence is preserved, not reinterpreted as overall acceptance.

## Admission and offline validation

Independent frozen Pre-QA **99/99 PRE_QA_READY**, using the Root-supplied read-only external anchor and literal canonical digest `2608d3d2daabd92a26563b3fa4a666d3a92702903b89cf1df76725f4b647304f`. Exact approval tuple and candidate-obligation equality were verified independently and remain unchanged. Candidate21 checkpoint: `implementation/repair_3/checkpoint-after-01.json`, SHA256 `ef4b0cf0f4e58599a496965d95c63d88687e27a153971fd47f2c5ccc7801a9c9`.

All four repository commands exited0: `python tools/validate_project.py`; `python tools/validate_usd_paths.py scenes/highway_v4_physics.usda`; `python -m unittest discover -s tests -v` (**453 tests**); `python tools/build_extension.py`. All **17 JS tests** passed. Production module import preflight passed. This cycle used fresh applicable execution, with no inherited overall PASS or PASS_REUSED.

## Executed native and independent evidence

Application: pinned Kit110.3, `apps/kit1103/llmpda.sim.xr.kit`, existing accepted launch/profile provenance, scene `scenes/highway_v4_physics.usda`. Node24.19.0 production clients used the diagnostic ws adapter with exact Origin, compression disabled, certificate verification and ephemeral public CA. Control-channel findings are not browser, headset, Meta interface or CloudXR media claims.

| Phase/run prefix | Result | Native checks | Natural exit |
|---|---:|---:|---:|
| smoke_b991e504 | PASS | 20 | 0 |
| feature_29098bbd | PASS | 55 | 0 |
| fault_pre_466e5e68 | PASS | 47 | 0 |
| startup_fault_9ac8cdd9 | PASS | 21 | 0 |
| fault_post_3e8ef055 | PASS | 47 | 0 |
| adversarial_3fe423b7 | PASS | 61 | 0 |
| bounds_16a5cd3f | PASS | 82 | 0 |
| final_confidence_e03ee4f1 | PASS | 15 | 0 |
| compatibility_27af4db3 | FAIL | 11 passed / 1 failed | 1 |

Feature evidence proves production LifecycleClient → verified TLS → native gateway → the same editor-owned StudyService, actual START once, deterministic RESET after three updates, ABORT, natural COMPLETE, approved unchanged early-TOR/fixed-visual/no-warning diagnostics, HMI release, logging and desktop service preservation. Fresh selection/preparation/context/permission/staleness/rejection coverage is retained. The independent correlation review matches **16 durable lifecycle outcomes across64 wire replies** to exact journal session/request/command/accepted/state/reason fields and paired intent provenance.

Security evidence includes TLS/auth/path/header/frame/depth/version/rate/queue/TTL/replay/single-session cases, two pre-TLS slots, live Kit sentinel **2 positive controls / 0 network dispatch**, and three ordinary disconnect/reconnect/disable/re-enable cycles. The final TLS receive clock precedes **2.406s** of owner delay; server monotonic-ns and UTC-unix-ns fields are explicit, and the supplied browser timestamp is ignored. Authenticated replay outcomes and trusted wrong-session provenance remain durable and redacted.

Public journal fault seams prove truthful pre-mutation rejection with zero execution and post-mutation accepted outcome without retry. Latch checks survive reconnect and replacement editor service. Current module/core/marker/owner/writer/socket/subscription operands were recorded individually. Real managed re-enable and v2 profile switching created no replacement resources. Public core dependency reload retained an orphaned busy marker. Separate public GatewayExtension diagnostics are explicitly labeled separate instances, never the managed IExt. A separate fresh process reproduced real port collision plus header-fsync failure. Failed audit shutdown remained failed/quarantined; no clean audit recovery was claimed.

Native bounds prove pending-intent cancellation on disconnect, TTL, changed revision, stage loss and shutdown; executed outcome retention after disconnect; RESET/ABORT cancellation of an admitted following START; and **34 retained attempts / 2 reserved denials / 1 unadmitted drop**, all admitted denial outcomes durable and zero overload mutation. Clean owner shutdowns were bounded below10s. The separate offline real CommandAudit probe passed16 checks:1024 attempts,8 retained tickets, failed blocked shutdown truth, scaled file boundary and exclusive no-overwrite behavior. It is labeled offline and does not claim native storage exhaustion.

Final confidence independently passed production START/RESET/START/ABORT, four durable actual outcomes, fresh ownership, deterministic reset, borrowed service survival and clean claim removal. It was not repeated after the later compatibility gap; the supplemental run only attempted legacy compatibility and explicit restoration.

## Required incomplete coverage

The corrected native v1 client-schema assertion, planned v1 disable-cleanup assertion, native v2 ordinary startup/zero-writer/zero-claim/TLS status/clean shutdown, and explicit restored-v3 live status/safe rejection/clean claim release were not completed by the supplemental helper. Existing unit results do not replace those planned native checks. These gaps block overall PASS. Owner-withdrawn extra Meta/interface QA is not required; its historical failure/evidence remains unchanged.

## Preservation, cleanup and checkpoints

All nine owned Kit processes and their children are absent, port19443 has no listener, all nine external credential directories were removed, private config/environment were restored before removal, and stages closed without saving. No forced exit or user-process termination occurred. Source21, original USD, historical649 evidence files, protected4982 files, baseline160 source records and prior refs are unchanged. See `final_cleanup_compatibility.json`, `source_checkpoint_final.json`, `historical_preservation_final.json`, `protected_preservation_final.json` and `authority_preservation_final.json`.

The original eight-PASS/348-assertion `phase_checkpoint_final.json` remains byte-exact: `f01373014d7699aca806e706ad1877fb4e8e76bf4578a0ae69d985fd0d8fc5fa`. The **new** `phase_checkpoint_final_compatibility.json` is the final FAIL checkpoint: `6f0b5000c331dadfc8ebe77b4042025532f09b062fd20348e833563c7a562e4c`. Existing harness validation passes, with7 phase PASS_CURRENT and the feature/compatibility phase FAIL; prior55 feature assertions remain preserved within it and the original checkpoint. Required incomplete cases are explicitly NOT_EXECUTED. Future eligibility must use exact fingerprints/dependencies/impact; no automatic fourth cycle is authorized.

Every native run retains helper/input hashes, candidate checks, pinned runtime before/after facts and full logs. Raw profile and per-setting hashes remain unexcluded. `research/repair_3-profile-provenance.md` explains the observed viewport-ready shader-count startup progress value but does not grant a reuse exemption or prove each run's writer. Unknown or acceptance-relevant future drift must be assessed independently. No global harness/governance rule was changed.
