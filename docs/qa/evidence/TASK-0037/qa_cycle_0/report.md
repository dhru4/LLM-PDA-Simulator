# TASK-0037 QA cycle0

Overall verdict: **FAIL**. Primary classification: **IMPLEMENTATION_ERROR**.
Initial QA failure; no implementation repair was performed by QA. Root owns retry
accounting and subsequent source edits. No release/readiness approval.

## Failed assertion

`Exit XR preserves explicit control-disconnection uncertainty until a successful
authoritative reconnect.` Expected the existing connection-lost warning. Observed
`Choose a demo` after clicking Exit XR while control was disconnected and the PC
trial was running. Enter XR remained disabled and Reconnect remained visible; no
trial mutation occurred. The defect is misleading status, not an automatic abort.

Production candidate `clients/xr_participant/app.js` Exit handler unconditionally
clears `owner.feedback` before painting. `ParticipantApp.content()` then derives its
title from stale non-running status. Frozen failed source and tests are under
`failed-candidate/`, with all7 admitted production hashes audited equal before
repair was released. Failed app SHA59eaf4edf2f3b1a86389a425472ac10997734b1a61bce663a6d7777fe16e17e1.

## Reproduction and evidence

1. Normal human enrollment, Connect and Enter XR in approved Chrome3/IWER; actual
   CloudXR stereo. This run additionally verified clean Exit/reentry and two real
   native-media loss/restore/reconnect cycles.
2. Explicit PC fixture select_motion/prepare/start uses public StudyService,
   VALIDATION/no_warning_control. Existing control invalidation reported socket
   closure05:08:36.681Z; browser heading was `Connection lost. Demo may still be running.`
3. START result1792127337.2393405: state running, event_sequence2, timeline true.
   Click public Exit XR. Browser now says `Choose a demo`.
4. Native sample1792127357.7900805: running/HAZARD, sim20.638348s, event_sequence2,
   control_connected false, timeline true, egoZ2486.9707. Before safe cleanup at
   1792127394.7039204 it was still running at57.555595s, egoZ7458.9775.

Evidence: `browser-observations.json`, `feature/events.jsonl`, `feature/samples.jsonl`,
`feature/kit.log`, browser AX/screenshots in tool transcript. The observer's
`connection_fixture_finished.failed=false` means its finite native writer finished;
it is **not** this browser acceptance verdict. QA explicitly stopped on the UI defect.

## Passed checks before failure

- Independently authenticated supplied anchor/runner/baseline/EXE digests; frozen
  gate15/15 PRE_QA_READY. All8 focused commands exit0, receipts/raw logs retained.
- Projection2 Python entries/73JS; close12; launcher96; packaging10; webhost11;
  project/dependency/diff checks. Additional13 finite observer contracts PASS.
- Exact rebuilt EXE SHA4b37acdc60d3e2a3a294290ca3df86ebc8bd2b6944535f14cf8a7fb8366f485e
  launched pinned Kit110.3/highway_v4_physics, services ready. Human confirms Kit
  normal-close then EXE X, explicitly **no Stop click**. Independent child_exit_zero,
  EXE exit0, listener/lease disappearance and clean native log corroborate idle
  child-first window-close smoke. Closure occurred before600s timer. `exe-smoke/`.
- Four actual stereo streams: initial05:06:24.435, Exit/reentry05:06:51.052,
  recovery1 05:07:32.407, recovery2 05:08:09.127 UTC. Both native media losses
  retired cleanly; accurate loss wording; native20-update readiness and exactPID
  listener proof before each recovery. No trial event/state changes during these.
- Control-only loss05:08:18.427 then Connect recovery05:08:28.672 preserved active
  stereo with no extra stream-start event. Initial-to-PC-select event_sequence0;
  current control session singular; deterministic one-poller/stale-callback cases
  supplement native request observations, not invented browser internals.
- Explicit PC motion continued through Exit, proving lifecycle independence up
  to the failed status assertion. Running-trial reentry was not attempted afterward.

## Cleanup, limitations, remaining checks

Only safe cleanup followed failure: explicit public abort result1792127396.5711012
ABORTED/timeline false/logger false/event_sequence3; finish1792127411.6176245.
Writer closed2113/2113 records with no error; scientific output archived by the
bounded exclusive writer. Root requests human normal native/GUI close; terminal
process/lease outcome is recorded separately when observed.

Observed final native teardown: the existing600s `qa_timer` initiated Stop at
1792127533.25493, followed by stopped1792127535.1329556. Kit26028 exited0; all
reserved listeners and the current isolated lease were absent. This is timer-based
normal Stop cleanup, **not** the unexecuted active-projection child-first case.
GUI remains open pending human X at report time. `post-feature-preservation.json`
confirms original profile, old Task9 lease/run and source scene byte-preserved.

Remaining NOT_EXECUTED after first failure: running-trial reentry, active-projection
child-first closure, actual Stop/X overlap and final confidence checks. Retained
timeout recovery has deterministic real-controller coverage; no native timeout
was manufactured. Physical Quest2 unavailable; no physical hardware PASS claimed.

The original Task9 retained lease references a reused live PID. It remains intact.
Root authorized an isolated private run_root/profile differing only that field.
Exact EXE smoke verified original profile/old lease/run/candidate bytes preserved.
UI helper capture hung, then returned the Codex foreground for a selected Kit
window. QA sent no native input. Human operation plus independent evidence supports
the exact idle close scope. Browser capability operated successfully after a
transient CDP timeout. Unrelated simulator/physics tests and extension build were
not rerun under the explicit researcher scope.

Recommended route: Implementation preserves control uncertainty in the media-only
Exit path and adds an exact regression, then root frozen Pre-QA and independent
targeted QA. Do not claim prior runtime PASS for repaired presentation paths.
