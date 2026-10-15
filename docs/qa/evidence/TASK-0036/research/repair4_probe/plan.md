# One-run diagnostic proposal, source review required

Purpose: resolve why the exact participant ownership record stayed present after
clean media shutdown in cycle4. This is one bounded scratch diagnostic within the
researcher-authorized fourth repair chain; not independent QA, not a PASS claim.
No launch is authorized by this file. Root must review concrete source and offline
qualification before the one permitted native launch.

## Exact files to prepare

- `native_probe.py`: launch the unchanged bootstrap exactly once; wait for existing
  readiness; use original public StudyService fixture actions; capture compact
  state and read-only participant/warning ownership facts; no cleanup wrapper or
  callback replacement.
- `evidence_writer.py`: one bounded primitive-only queue/worker, exclusive evidence
  outputs and finite join. No Kit/native access in worker.
- `observation.py`: primitive ownership snapshot and public no-prefetch USD/Fabric
  census, limited to128 prims/depth8, no values or cleanup calls.
- `test_probe_contract.py`: deferred completion, permanent-failure deadlines,
  blocked-writer update progress, overflow/error/no-drop, stop takeover, owner
  observation purity, and exact allowed action sequence.
- `supervisor.py`: reuse the existing reviewed normal-token controller/GUI start
  and stop mechanics, current identity checks, automatic dead-owner recovery and
  finite watchdog. Do not alter profile/private config/authentication. Launch the
  diagnostic exec file using the same supported harness seam as cycle4, with a
  new unique evidence output. Copy only necessary supervision helpers rather than
  importing a previous script with launch side effects.
- `source-receipt.json`: exact file hashes, candidate/protected fingerprints,
  previous failed-run dead-owner/archive observation (redacted), runtime identity,
  reviewed limits and externally supplied r1 digest.

## Finite action sequence

1. Offline qualify all helpers. Check exact candidate, accepted dependency and
   earlyTOR bytes, original scene, no owned native process/reserved listener.
   Existing retained run/lease must be recovered by the unchanged controller's
   dead-owner archive path; no direct deletion or bypass.
2. One normal launcher start. Allow its existing readiness deadlines; preserve
   600-second GUI, 900-second grant and native shutdown limits. Do not enable
   browser/IWER/enrollment. No media disable/restore in this diagnostic: the target
   is warning ownership teardown after actual warning presentation.
3. Once ready, use existing public `prepare_trial` with unchanged earlyTOR fixture
   hash `4995f0847781c07cb4df471c636c973df63aba05ba09ada45dc8aa5ae3fd93a2`, unchanged
   fixed_visual_audio condition and unique VALIDATION identity; then explicit
   `prepare_warning` and `run` once. No scenario/Condition/threshold edit, second
   trial, reset, automatic retry or scientific definition change.
4. Observe compact per-update warning/audio/terminal facts for at most90 seconds.
   On first COMPLETE, retain first row, yield and inspect fresh updates for at
   most3 seconds/120updates. Require COMPLETE, timeline stopped, logger inactive,
   warning cleared; keep all actual operands. All serialization/archive/hash I/O
   happens off-thread with bounded detached primitives.
5. Capture exact ownership reference identity before stop, then request normal
   launcher Stop once. Observe read-only primitive fields from the captured record
   across shutdown, including `completed`, `quarantined`, `gateway_clean`, task
   done/cancel/result, warning release/claim/resource-reference booleans, namespace
   and system_path USD/Fabric existence and bounded structural census. Do not add
   strong references to renderer/widget/frame, invoke cleanup or clear claims.
   At most128 change/first/final records; writer queue max64 jobs,8KiB telemetry
   each. Record overflow/error as failure; never silently discard needed evidence.
6. Preserve original normal-stop/timeout outcome. Stop observation after normal
   child exit or original cleanup timeout; no forced kill, direct stage close,
   extra stop attempt, quarantine clearing, or widening shutdown deadlines. If
   timeout leaves a process, return exact ownership/stop-marker facts to root for
   normal user closure as previously done. Preserve retained run and lease.
7. Verify scene/candidate/private-input preservation and archive evidence without
   replacing originals. Output DIAGNOSTIC_COMPLETE or DIAGNOSTIC_INCONCLUSIVE with
   actual findings, never QA PASS. Root routes supported repair or final QA.

## Decision criteria

- Completed false with task done => completion-callback branch needs investigation.
- Gateway_clean false/record quarantined before media finish => original failure
  branch, not clean media retirement; preserve exact booleans/timestamps.
- Warning close release_clean false => a public release operation failed; no safe
  blanket retry or owner retirement follows.
- Warning release_clean true, completion callback ran, namespace/system child
  remains => concrete WarningView release/namespace issue. Distinguish live drawable
  child from empty structural root. Neither is silently treated as absent.
- All warning/media/gateway release facts true but current record retained =>
  composition identity/retirement issue, not journal/server presence.
- Original owner fully retires and unchanged normal Stop exits => corrected
  observer resolves this reproduction; original exact cause remains bounded by
  its missing facts and final independent QA must still test repeated recovery.

Any supported production change needs root-approved exact scope, focused tests and
additive r2 readiness anchor before Implementation. No speculative source edit is
recommended from existing cycle4 evidence alone.

## Prepared source and launch contract

The source files are now prepared, with10 offline helper tests. The supervisor
requires a root-created external JSON receipt containing `approved: true`,
`kind: "one_diagnostic_not_qa"`, the externally known `expected_r1_digest`, and
`files` mapping the six reviewed files (including this plan) to their SHA256s.
`source-receipt.json` records candidate file hashes for review; it is not approval.
The exact proposed command from repository root is:

```text
python docs/qa/evidence/TASK-0036/research/repair4_probe/supervisor.py --approved-receipt <root-reviewed-external-json>
```

Use normal-host execution with TEMP/TMP set to the existing Task8 `test-temp`
directory supplied by root. The supervisor creates `repair4_probe/run` exclusively,
so it cannot be silently rerun. It never creates a GUI window; the original
DemoController owns the native child and stop. The native command is the original
controller command with only `--exec` redirected to the reviewed `native_probe.py`
and the diagnostic Kit log/output environment added, matching the prior harness
composition. Native launch has not been performed by Research.
