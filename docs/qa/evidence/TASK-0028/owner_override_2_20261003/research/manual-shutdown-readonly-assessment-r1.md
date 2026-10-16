# Prior manual shutdown: bounded read-only assessment

Same owner additional cycle2, no production edits/native launch. Scale design is separate. No supported project shutdown patch is established by this preserved run.

## Facts preserved

Prior run owner_override_1_20261003/qa/manual_normal_owner_1/runs/20261004T014035473131Z-107b3b801d124002b16fc19a31a0375f. Signed final_cycle_handoff/qa_report.md and shutdown_failure_excerpt.json record the actual same Kit32224 and four owned children, eight endpoint rows and Popen.poll=None at quit-marker+31.625s. The deadline FAIL remains, regardless of eventual late absence; eventual exit code is NOT_CAPTURED.

Native evidence cleanup records: native inactive01:45:59.091801Z; candidate public idle/no ownership; actual nineteen settings restored; candidate named callbacks3 to0 and singletonNone; source closure intact; stage close01:47:14.955513Z. Production _finish_stop restores only after native inactive and clears its task/ownership; its observers are already released by the time global app quit is requested. This does not prove every vendor worker is idle, but no retained project teardown ownership is exposed by this run.

Quit marker01:47:27.316962Z; POST_QUIT observer timestamp01:47:39.698503Z; PRE_SHUTDOWN observer timestamp01:47:53.242161Z. kit_run.log6453 records POST_QUIT completion at01:47:53Z, then XR shutdown6454 onward. Native plugin shutdown logs proceed through01:48:05Z; renderer.init reports fast shutdown requested but GPU foundation waiting for parallel startup. No causal GPU/vendor attribution follows from that message alone.

## Probe boundary and limits

manual_normal_owner_1/meta_visible_probe.py262 performs marker assignment, synchronous save(), then APP.post_quit(exit_code). The marker therefore precedes the actual native call by unmeasured save time. save() serializes the full STATE; final native_evidence.json size3,398,310 bytes. The POST_QUIT and PRE_SHUTDOWN callbacks67-72 each also synchronously save that full state before returning. The callbacks' timestamps and subsequent completion-log times bracket substantial intervals, but these logs do not isolate serialization/IO, native dispatch, or OS scheduling costs. Do not report a measured12s save duration or declare it the sole cause.

run_meta_visible.py131-133 waits until the marker has exceeded30s before leaving its loop; shared profile hashing and inventory precede its first detailed endpoint sample149-170. Actual first sample31.625s is meaningful survivor evidence, but this structure does not provide continuous near-deadline observation or the exact actual-quit-call origin.

## Supported next step in the authorized cycle

Use the QA-prepared evidence-only bracketing of actual APP.post_quit with tiny primitive markers, lightweight primitive lifecycle receipts and a parallel independent deadline observer. Persist full state outside synchronous lifecycle callbacks; record operation timings without moving/expanding the approved shutdown deadline or excusing survivors. Preserve original raw31.625s FAIL and all existing source/native/callback/process/owner frontend gates.

No production forced exit, vendor teardown patch, extra delay, disabled worker, global setting or owner frontend restart is justified. If the corrected observer still sees real native-owned survivors beyond the unchanged deadline, report exact native operation/timing/identities and unresolved vendor/project boundary; do not hide it by forced cleanup or spend another unauthorized cycle. This is a probe-resource correction within existing scope, not acceptance or a shutdown fix claim.
