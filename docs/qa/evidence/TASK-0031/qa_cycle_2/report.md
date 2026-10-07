# TASK-0031 independent QA cycle2 — FAIL

**Recommendation: UNKNOWN; route to targeted Research.** Stop occurred at the first required Tier4 failure. Source21 and frozen authority remain unchanged. No further runtime probe ran after failure.

## Failure and evidence

Run `fault_pre_bf129f8043c44b4db8d4a71dbcbbacaa`, Kit PID20916, at 2026-10-07T20:31:38.340374+00:00: `native_fault.py:95` failed `native_reenable_cannot_replace_failed_ownership`. Expected the normal public extension re-enable to refuse replacement while failed audit ownership remains retained. The compound assertion tested retained object identity, closed state, unchanged service sequence and zero audit writers; it recorded false without individual operand values.

The preceding public constructor test passed: a genuine QA-held port collision plus admitted test-journal header-fsync failure caused production GatewayOwner to retain failed ownership itself. No `_active` assignment or production factory monkeypatch was used. On re-enable, raw `kit.log:7411–7423` shows actual GatewayExtension.on_startup reaching `extension.py:140` (public post-update stream acquisition), after its initial `_active` guard. The guard therefore did not stop this startup path. Exact module identity/owner/writer cause remains unrecorded; do not claim a precise defect mechanism from the compound failure. A module/global lifetime mismatch is a hypothesis for Research.

Reproduce using the frozen `native_fault.py`, `fault_client.mjs` and `run_native_fault.py` under this cycle, with the same pinned native app, fresh private v3 config/TLS, public GatewayOwner audit_factory and CommandAudit.for_tests seam. Full source/input hashes, launch/config recipe, before/after dependency facts, native checks, client event metadata, journal bytes and raw Kit/console logs are retained in the run. Kit naturally exited1 from the QA assertion; this is not a clean-exit PASS.

## Completed coverage

| Phase | Current result | Evidence |
|---|---|---|
| Independent frozen anchor gate | PASS99/99 | pre_qa_independent.json; independently supplied canonical digest2608d3d2daabd92a26563b3fa4a666d3a92702903b89cf1df76725f4b647304f |
| Tier1 four repository commands | PASS, each exit0;453 Python tests | tier1_commands.json and complete command logs |
| Production imports/all JS | PASS17 | production_import_preflight.json; javascript.log |
| Tier2 native smoke | PASS20, natural0 | smoke_12f768ae494943e1a0779b7511b45e06/independent_review.json |
| Tier3 native feature/regression | PASS55, natural0 | feature_88c0af4c5b1d48419fdc9a16cb35906c/independent_review.json |
| Corrected prior fault-client assertion | PASS4 actual post-latch requests, client exit0 | failing run/client.json; native.json |
| Tier4 complete pre-fault/failed-owner phase | FAIL at re-enable guard | failure_analysis.json |
| Remaining Tier4/final confidence | Required, incomplete | List below |

The corrected test reconnected and fetched safe latched status before **each** select/START, verified each request was transmitted, and recorded real socket close1006/empty reason. Before stage replacement, each request left native sequence1, armed, selected demo. After public reset/close/reopen and borrowing the new editor-owned service, each left sequence0, empty, no selection. Thus the previous too-specific token failure is resolved as a test correction, with actual post-request no-mutation proof rather than arbitrary-error acceptance.

The intent-fsync barrier proved sequence1 stayed1 before durability. Its injected failure yielded authoritative START accepted=false/READY/audit=failed/reason=audit_failed, with no retry and closed remote action flags. Desktop reset, no-stage latch and replacement-service latch passed. The failed audit shutdown truthfully reported busy, writer dead, failed state and one retained failed ticket; it was not labelled clean. The subsequent genuine failed-startup guard registered successfully before re-enable failed.

Fresh Tier3 preserves actual START/RESET/ABORT, receipt/journal correlations, deterministic reset after subsequent updates, natural completion/TOR/HMI and non-overwriting logging using only unchanged admitted diagnostic definitions and fresh synthetic context. Same editor-owned StudyService remains authoritative. No forced scientific state, second service or prior waiver was used.

## Required failed/unexecuted coverage

- Native failed-ownership re-enable guard must pass after investigation; the current compound assertion failed.
- Post-mutation durability failure: truthful accepted=true outcome, no retry/rollback and latch persistence.
- Independent complete writer/ticket/file/attempt bounds and native overload/reserved denial/cancellation matrix; raw historical security bounds alone do not complete this gate.
- Current-cycle full security/sentinel/three lifecycle regression rerun required by unresolved historical dependency-byte provenance; historical QA1 PASS is preserved but not reused.
- Final native confidence gate after the required corrected and remaining coverage.

Original related unit tests passed freshly; they do not replace these native/independent requirements. Historical QA1 61 native checks/35 security cases, sentinel2positive/0network and three cycles remain preserved; this cycle does not relabel them fresh or reused.

## Checkpoints and preservation

Owner-requested task-aware checkpoint: `phase_checkpoint_final.json`, SHA256019f4d21e6472e2a70ce528c6d7073f1063006d4624ce67b7fb1317541f682df. It is validated through the existing harness and contains all8 stable check IDs, origin task/cycle/commit, exact candidate/helper/input/evidence mappings, native assertion observations and dependency facts. Three phases are PASS_CURRENT, historical security is INVALIDATED for current reuse, fault_pre is FAIL, and the remaining3 are NOT_EXECUTED. `phase_checkpoint_initial.json` preserves the earlier source-cycle PASS portions. `checkpoint_resume_plan.json` retains harness ordering and explicitly places final confidence last. No overall PASS follows from partial checkpoints.

Root's task-scoped dependency map was independently hash-verified; global harness/config/governance were not edited. Missing historical Node/ws/profile byte facts prevented safe old feature/security reuse. One fresh feature run closed that phase's execution-provenance gap. Current runtime dependencies have before/after hashes. Kit rewrote XR user.config.json during successful feature and fault shutdowns; preserve both hashes, and invalidate on unexplained profile changes. No profile field exclusion is assumed safe and no settings were changed by QA. Future reuse instructions: `../orchestrator/CHECKPOINT_REUSE.md`; always verify actual fingerprint/dependencies, required impact and evidence before machine PASS_REUSED. Do not replay unchanged eligible phases automatically.

All21 candidate files still match checkpoint-after-02 SHA85ca31cb1cc63082a4c832fd114fcb358db4d82e9ec7c7d6775e6e13ec9b8465. All439 earlier QA0/QA1/Meta files,4982 protected artifacts, out-of-scope baseline source and prior refs remain unchanged. Scene SHA22ec6c5951943de46c3c1cacf11971486def1b31194f1ee241dc12b9d20a1266 is unchanged. See source_checkpoint_after.json, historical_preservation_after.json and protected_preservation_after.json.

`final_cleanup.json` confirms identity-checked owned Kit25180/8512/20916 and recorded children absent, listener19443 absent, all credentials removed and QA stages closed without saving through public frame barriers. Existing Meta frontend identity is unchanged. No final cleanup killed any process. Fault natural1 and the QA assertion remain visible; smoke/feature natural0. No browser/headset/CloudXR media claim: Node24.19.0 production LifecycleClient used a diagnostic ws adapter, exact Origin/no compression, verified TLS via ephemeral public CA, to native Kit110.3. Withdrawn extra Meta/interface requirements remain historical and were not rerun.

Only QA helpers/evidence and manifest section10 changed. No production repair, commit, push or merge. Root owns final classification and next admission.
