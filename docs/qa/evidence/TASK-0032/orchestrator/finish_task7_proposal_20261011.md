# Proposal to finish XR Integration Task7 / TASK-0032

**PLAN ONLY — waiting for owner approval. No implementation, new Research dispatch, QA launch, commit, push or merge is authorized by this document.**

Continue the existing `xr/task-07-participant-interface` branch. Preserve source checkpoint `2f2fc7f7c511a63feda1d0512849da39d1e387496ef23be646806c74de7b2d89`, all accepted Task1/3/4/5/6 evidence/history, Task7 failures and passed evidence, and unrelated/unaccepted Task2 files. Regular production repair count remains18; routed19 was classified as QA-only setup work under the owner's exception. No reset or new cycle has been allocated.

## Feature that is not working

**After a running demo is stopped through EXIT/ABORT and the participant reconnects, the START confirmation cannot acquire look-target focus at the tested simulated head-look pose.** The current-generation controls begin at0/0, the demo reaches PREPARED/Ready, and the START confirmation opens. The prescribed yaw5/pitch-5 produces `focus:null`, not Confirm focus. The bounded driver returns `focus_dwell_not_observed` and correctly sends no pinch.

This blocks the participant's tested post-reconnect look-and-pinch confirmation flow and a second START. It does not prove that pinch handling or the lifecycle START command is defective: neither was executed in that second generation. It also does not establish that every possible look pose fails. The exact cause—production targeting/projection, generation anchoring, or QA pose/frame acquisition—remains UNKNOWN. Do not claim a Meta hardware tracking failure from this simulated desktop input result.

## What succeeded and must be preserved

| Behavior | Evidence status |
|---|---|
| Fresh manual enrollment, trusted HTTPS and authenticated WSS | Current scoped PASS |
| Initial catalog selection, PREPARE and one START | Current scoped PASS |
| Post-TOR single running EXIT/Confirm and accepted ABORT | Current scoped PASS; simulator stopped and input/view disposed |
| Ordinary reconnect after ABORT, with no automatic START | Current scoped PASS |
| Actual cockpit/highway imagery in both decoded XR views before and after reconnect | Current scoped PASS |
| Fresh second-generation pose/counters0/0 and actual PREPARED/Ready | Current scoped PASS |
| Strict owned cleanup, natural native/parent exits, removed temporary credentials | Current scoped PASS |
| Previously proven Meta simulator warning/text and objective audio production; warning placement/clear; desktop/protocol/audit/isolation/security; completion/loss and related lifecycle checks | Preserve eligible original scoped evidence; no replay or expanded hardware/audibility claims |

The successful stable post-TOR QA setup is already frozen. It uses the existing native observation and preserves all original trial, timing, command, identity and cleanup bounds. Preserve the earlier stale-ABORT failure as historical evidence; do not rewrite it as PASS or relax its freshness guard.

## Proposed focused work after approval

1. **Resolve only the current-generation Confirm targeting cause.** Existing Research first reviews the sealed second-generation receipt, frame/pose/focus observations, and directly relevant project input, panel anchoring/hit-test, and QA acquisition code. Compare the actual runtime assumptions with the existing geometry regressions. Do not investigate unrelated NVIDIA/OpenXR architecture, warning/audio, renderer cleanup or other completed features. Do not infer a cause merely from the627ms driver duration or a fixed5/-5 pose.

   If the saved evidence lacks the decisive geometry, propose only a bounded developer-only capture at this exact failing state: current frame, public WebXR viewer/input ray, and project-owned panel transform/Confirm rectangle/hit result. Use supported public/project APIs; no hidden control calls, private/vendor APIs, arbitrary page execution or research-gaze transport. No broad diagnostics or blind pose search. Freeze any required capture contract before execution.

2. **Apply the smallest demonstrated correction in one batch.** If the fixed QA pose or acquisition convention is wrong, correct only that fixture using the actual Confirm geometry. A fixed yaw/pitch is a QA prescription, not a new participant requirement. If production targeting or anchoring is demonstrably wrong, Implementation changes only the directly affected input/panel seam and adds a focused actual-geometry/generation regression. Root reviews the exact design and file scope before production edits. Preserve the working neutral-pose initialization, renderer fix, approved wording/EXIT behavior, large controls, scientific state and all security/lifecycle guards. Do not introduce DOM Confirm fallback, controller dependence or automatic command retry.

3. **Run the required affected gates, then one scoped runtime attempt.** Run focused local checks during the batch. After an obligation-relevant production change, Root runs the frozen deterministic Pre-QA gate using the existing externally held105+13 anchors and explicit expected digests. QA independently verifies impact and reuse eligibility. Reuse passed tests whose exact inputs/provenance remain valid; run only the failed check and directly invalidated related checks. A QA-only correction must not be counted as a new production repair cycle. Do not weaken guards or relabel an unexecuted check as PASS.

   Omniverse/package/service and trusted TLS must be ready before a new finite proof and genuine manual enrollment. In one owned session, use the existing unchanged short demo to establish accepted START -> stable post-TOR EXIT/ABORT -> confirmed stopped/disposed state. Then ordinary reconnect/Enter XR, actual new stream/BOTH decoded views, current input ownership and actual Ready. Acquire Confirm with one documented geometrically valid look target, observe continuous focus for the existing dwell, and send exactly one simulated pinch. No third XR generation, pose search, blind retry, DOM Confirm or unrelated trial.

4. **Finish only the remaining acceptance obligations.** Require one additional accepted/durable START and corroborating authoritative state/audit, with exactly two STARTs and one ABORT across the necessary setup/test. Verify current-generation input and no duplicate/stale command execution through the directly affected proof. Perform final frozen security/confidence reconciliation over the fresh affected result plus eligible prior evidence. Preserve native Meta and desktop IWER/CloudXR provenance separately. No new physical-headset, real-eye/hand or audio-audibility acceptance gate is introduced.

5. **Close Task7 only after full independent PASS.** Root verifies source/scope, protected baseline/history, sealed evidence and release gates; reports changed files and actual versus reused tests. Commit/push only Task7 changes on the existing branch, preserving unrelated Task2 files, then stop for manual acceptance. Do not merge to `xr-integration` or tag a validated release before acceptance.

## Remaining required results

- Post-ABORT second-generation Confirm look targeting and one pinch acceptance.
- Exactly one additional START, authoritative resulting state/durable audit, and affected current-generation/no-duplicate proof.
- Final full confidence/security reconciliation after the required focused runtime succeeds.
- PASS-only Task7 commit/push and later owner manual acceptance; no merge now.

There is no new warning/audio/Meta/desktop/renderer investigation or broad test replay in this proposal. If a production change makes a prior obligation invalid, report the exact dependency and run its required affected check rather than assume reuse. New independent errors stop for a concise issue/proposed-plan report. A CloudXR connection-only blocker uses the existing owned-cleanup/seal/fresh-admission/manual-enrollment restart policy without investigation, lease extension or production-cycle increment.

## Saved checkpoint and authority

- Latest QA report: `qa_cycle_18_post_abort_stable_exit_v1_resume1/report.md`, SHA `0f840b7ce3ffb1997fd28d4d9488be37782010c06016644f981dcaf241229faf`.
- Latest105-file seal: `e0fed2f165467af122174655e993c9d3078c249596b26534aa2dc2947040348d`.
- Root final review: `orchestrator/qa18_stable_exit_resume1_final_review.json`, SHA `0725e82667ba6f1fbd65a12e60f856b479c40ac9c0bef7a2e22131fb4af5a2ff`; all4662 sealed entries verified.
- Current source54/static98/helper25, valid12-row reused offline checkpoint, Gate32 and explicit original105+warning13 anchors are preserved. Runtime and temporary credentials are closed; no new source or Git actions occurred.
- Source USD/physics/scientific behavior and accepted WSS-control/CloudXR-media architecture remain protected.
- Workflow requires explicit owner direction after the exhausted automatic repair allowance. Approval should be bounded to this one focused cause-review -> minimal correction -> affected Pre-QA/independent QA chain; count it once if it becomes a production repair, retain the QA-only exception, and do not reset prior history.

**Current result: HUMAN_REVIEW_REQUIRED. Await owner approval before further work.**
