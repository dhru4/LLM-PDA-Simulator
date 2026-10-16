# TASK-0036 independent QA cycle 4 / final authorized retry 3

**Verdict: FAIL. Classification: UNKNOWN. Retry 3 of 3 exhausted;
HUMAN_REVIEW_REQUIRED / TRIPPED.**

No browser fixture or new enrollment was started. QA stopped during the native
qualification fixture. No production repair, further native launch, forced kill,
private-run deletion or trust/profile change was performed by QA.

## Admission and scope

The independently authenticated gate passed all29 frozen obligations. Expected
anchor SHA256 was supplied separately as
89798223fb80845d7fce86ed7eda0afb5b2fea6bf6499c264887a821d3830a89.
Accepted baseline preservation was authenticated against supplied byte digest
c06a0d29ae5ef4d605fb63469bedc4fec564244083f999420dd6ac60199be246.
Candidate source/artifacts/served inputs, protected non-document inputs and pinned
Kit/renderer/vendor/websockets dependencies were verified. Reviewed .gitattributes
bytes still match cycle3. Prior cycle2 offline/focused tests and both smoke checks
are explicitly PASS_REUSED with provenance in `reuse-admission.json`.

Root reviewed the finite QA-only correction before native launch. The immutable
earlyTOR file independently matched
4995f0847781c07cb4df471c636c973df63aba05ba09ada45dc8aa5ae3fd93a2.
No scenario or condition parameters were modified. `plan.md` records the intended
remaining acceptance, including the researcher's Connect retry requirement.

## Exact failure and chronology

Native run227f7fba4fb47dd54d093f28818d7487 / Kit PID32200:

1. Native readiness and public media disable/restore succeeded. Restore used
   `request_enable_profile('vr')`, actual `is_xr_enabled`, at least20updates,
   valid owned viewport/stage/handle and healthy media owner. Independent exact
   PID49100 listener witness passed (`preflight/listener-002.json`).
2. Public select/prepare/START loaded the unchanged earlyTOR fixture and existing
   fixed_visual_audio condition. TOR occurred at3s. The338 captured snapshots
   include115 actual HMI and native WarningView visible samples and255 records
   with auditory_tone backend success. Warning text was TAKE OVER NOW; executed
   visual/audio backend results were true, audio_last_error null. This is native
   execution evidence, not browser-decoded audio or physical audibility evidence.
3. At17:15:00.137Z, the first sampled public trial state COMPLETE occurred at
   simulation11.023852s. Logger was inactive with saved CSV/events; warning was
   cleared. Platform state still reported running and timeline reported true.
4. The QA observer synchronously serialized/wrote338 full snapshots (2,231,234
   bytes) before evaluating the completion assertion. At17:15:04.703Z the unchanged
   launcher independently initiated normal stop for status_invalid/time/stale,
   status age5.058176s. At17:15:09.617Z the observer recorded assertion
   `completion_stops_and_finalizes` at native_feature.py110. The failed operand
   was timeline=true, not logger finalization.
5. Normal cleanup failed: bootstrap drain_timeout, then controller cleanup timeout
   at17:16:04.718Z. All reserved listeners were gone, but the exact native process,
   private run and lease remained retained.

The immediate same-sample timeline assertion may be a QA timing error. Existing
ScenarioManager.complete_trial marks COMPLETE then requests timeline.stop and
finalizes the log through its existing scheduler path; the fixture did not await
subsequent updates before asserting. The synchronous large QA evidence write is
also a possible status-freshness confound. These facts do not establish a frontend
defect, nor prove the native timeline would remain active after a bounded settling
period. No retry was performed to resolve that uncertainty. Root classifies the
overall failure UNKNOWN, with possible TEST_ERROR for the immediate timeline
assertion; the observed stale-status and failed shutdown remain failures.

## Preserved evidence and cleanup handoff

- `preflight/completion-006.json`: complete338-sample native record.
- `preflight/native-failure.json`, `native-result.json`, `supervisor.json`:
  assertion, exact state chronology and unsuccessful cleanup.
- `preflight/action-001-result.json` through `action-005-result.json` and
  `listener-002.json`: completed pre-failure actions/readiness.
- Full `preflight/kit.log`, `console.log`, scientific CSV/events and hashes.
- `preflight/retained-cleanup-handoff.json`: exact process cmdline/creation,
  lease identity, stop marker, status and complete bootstrap drain diagnostics.
- `verdict.json`: independent candidate/log reconciliation and precise operands.

The native stop marker matches PID32200 and the owned run. Bootstrap acknowledged
shutdown but exhausted drain: gateway closed, native inactive, participant
disabled, media closed/profilefalse/settings0, ownership free, no worker/listener
or subscription; journal_present and server_present remained true. Kit remained
alive at handoff. No clean-shutdown PASS is claimed. Root requested normal user
closure and will preserve the quarantined private run according to its protocol.
Later external closure cannot convert this QA cycle to PASS.

Subsequent cleanup observation supplied by root: the researcher closed the QA
Omniverse window normally. At17:18:59Z root independently verified PID32200 absent
and all19443/19444/49100 listeners absent. The retained private run and lease were
preserved; no forced termination or deletion. This external normal-close result
is separate from the original failed automated shutdown. Root also reports all
13,541 protected files unchanged in its final preservation audit.

Both scientific original files and their archived copies retain exact hashes.
All candidate source/artifact hashes remain unchanged. Prior cycle evidence is
preserved, including cycle3's actual browser subset and failed reentry.

## Required NOT_EXECUTED / incomplete checks

- Second native recovery qualification and successful normal shutdown.
- Planned natural240-request control renewal with live stream and zero trial
  mutation/duplicate pollers.
- Current actual normal Connect pending/repeated retries after loss.
- Restored native media followed by Connect + EnterXR, repeated successful
  recovery, stale error/generation cleanup and no automatic START.
- Actual browser warning composition and remaining affected runtime regression.
- Full task QA acceptance; physical Quest final researcher acceptance.

Earlier valid offline/smoke checkpoints and narrow cycle3 browser observations
remain evidence, not substitutes for these missing requirements. No further QA
attempt is authorized under the exhausted three-retry limit.
