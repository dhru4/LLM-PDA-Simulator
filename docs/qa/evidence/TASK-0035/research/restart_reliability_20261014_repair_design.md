# TASK-0035 restart reliability — qualified repair1 design

**RECOMMEND_DESIGN_REVIEW.** Exact candidate scope: `tools/xr_demo_launcher.py`, `tools/xr_demo_runtime.py`, `tools/xr_demo_kit_bootstrap.py`, `tests/test_xr_demo_launcher.py`, `docs/XR_DEMO_EXE.md`. No new module, build dependency, UI, file output, transport/retry/lifecycle, network or policy change. Previous reports, source baseline/installed EXE and all QA evidence remain immutable. Root freezes scope/obligations before dispatching actual repair1/3. Research performed no production/native/UI/process/private/Git action.

## Qualified Windows file contract

The original publisher failure is demonstrated, but a reader-only fix is **disproved**. `native_share_contract_probe.py/json` reproduces Path.replace and direct MoveFileExW(REPLACE_EXISTING) failing WinError5 even with an exact CreateFileW GENERIC_READ/share7 held destination reader. The same held reader permits **ReplaceFileW** to succeed. `native_share_pair_probe.py/json` completes qualification: ordinary Python reader+ReplaceFileW fails sharing violation32; share7 reader+ReplaceFileW succeeds; held reader retains complete old JSON, a new reader gets complete new JSON; initial absent-destination rename succeeds. QA independently reproduced the original/share7 failure; its observer preflight TEST_ERROR remains preserved. These are disposable research files, not simulator files.

Use the paired contract only for live atomic launcher snapshots: runtime native-status reader and QA observer use read-only CreateFileW GENERIC_READ, share READ|WRITE|DELETE (7), OPEN_EXISTING, noninheritable handle; bounded bytes/strict JSON and always-close ownership. Preserve exact run/PID/schema/types/finite0..5s freshness checks. Do not change global config/lease readers or their ACL/physical-path validation.

For an existing snapshot destination, publish fully written/closed same-directory temporary data through ReplaceFileW(destination,temporary,None,**0**,None,None). No ACL/merge-ignore flags. For initial publication when destination is genuinely absent, use a no-overwrite rename; an unexpected existing destination is failure. **No fallback to Path.replace, delete/recreate, truncate-in-place status, broad retry or swallowed I/O error after replacement failure.** ReplaceFileW failures can leave different file states; retain finite failure and fail closed rather than guessing recovery. Non-Windows behavior retains the existing replacement contract.

Apply this writer primitive to bootstrap status and the existing GUI diagnostic receipt, both sampled live. Keep bootstrap standalone: a tiny deliberate duplicate OS primitive in bootstrap and runtime is safer than importing runtime/hotspot/Tk into pinned Kit's --exec environment. GUI imports runtime's helper through its existing graph. No new shared module/build scope. QA reads **all live atomic snapshots** with share7 and closes promptly; normal Path.read_text is for finalized/offline receipts only. Real held-handle integration tests must qualify each actual candidate producer, not just the copied research primitive.

## Failure diagnostics first

`report_failure` must persist its existing bounded bootstrap-diagnostic payload **before and independently of** attempting failed-status publication. Preserve the first fixed failure phase/sticky failure and existing finite samples. A status write exception must not prevent that diagnostic from existing. Never store raw exception text, native objects, paths/settings or credentials. If diagnostic persistence itself fails, do not claim success or convert failure to healthy continuation. No new file or diagnostic UI is needed.

## Same-window GUI generation and eligibility

Preserve automatic first Start and ordinary Stop. Allocate one monotonically increasing internal generation only when a new controller/worker is actually created. Capture that generation in notify callbacks/queue entries and scheduled QA callbacks. Ignore old-generation events for current display/control eligibility; they cannot enable/disable current controls or overwrite current status. Existing history may retain already-recorded old events with finite generation correlation.

Treat a received stopped/error event as a pending terminal outcome. Do **not** enable Start/Choose while its worker is still alive; existing poll checks finalize eligibility only after the exact worker is no longer alive and its owned lease is None. Cleanup failure retains controller/lease and blocks restart. Keep polling finite/nonblocking; no join on the Tk thread, extra event loop or new retry worker. This corrects the demonstrated stopped-event-before-worker-return window without inventing a second lifecycle.

Cancel/remove the owned QA timer on Stop, close, terminal completion and before scheduling another run. Its callback captures its original controller/generation and no-ops if no longer current, including an already-queued callback racing cancellation. Never call unqualified `self.stop` from an old timer on a new controller. timer=None continues to schedule no QA timer. This conditional defect is proven but cannot be labeled as the owner's timer-free shutdown cause.

## Finite termination reason in existing optional receipt

The demonstrated diagnostic gap warrants recording why cleanup began: current code deletes the ephemeral run, and cancel/child-exit0 otherwise both yield stopping/stopped. Add a bounded `reason` to the existing stopping event and generation correlation to the existing optional GUI diagnostic receipt. No new file/default logger/UI. Fixed values: `operator_stop`, `operator_close`, `qa_timer`, `child_exit_zero`, `child_exit_nonzero`, `credential_expired`, `status_invalid`, `status_failed`, `startup_error`, `runtime_error`. Distinguish read_status None from a valid failed status without changing either policy. Preserve original error labels/return values and credential expiry.

Keep GUI cancellation provenance separate from the controller's local terminal decision: a later Stop must not overwrite an already-observed native/child/expiry failure. First decided branch is recorded before cleanup; stopping remains emitted once. A cancel arriving during startup still follows existing canceled-start behavior while recording its finite intent. GUI's record allowlist admits only fixed reasons and bounded integer generation; no proof/grant/cookie/config/raw exception. Existing --diagnostic-output receipt suffices for qualified QA/manual diagnostics. A normal double-click with no diagnostic argument still has no persistent receipt; do not silently introduce a new diagnostic output policy.

## Frozen named tests

Add exactly these named focused obligations to existing launcher suite (subcases may cover negatives):

- `test_windows_paired_status_reader_and_original_publisher_replace_held_snapshot`
- `test_windows_ordinary_reader_blocks_replacefile_without_fallback`
- `test_snapshot_first_publish_is_no_overwrite_and_replacement_failure_is_terminal`
- `test_status_reader_closes_handle_and_preserves_strict_validation`
- `test_gui_receipt_writer_supports_live_shared_reader`
- `test_failure_diagnostic_is_persisted_before_failed_status_publish`
- `test_gui_three_same_window_cycles_create_fresh_controller`
- `test_gui_terminal_event_keeps_start_disabled_until_exact_worker_exits`
- `test_gui_stale_generation_events_do_not_change_current_controls`
- `test_old_qa_timer_cannot_stop_new_generation`
- `test_stop_close_terminal_events_cancel_owned_qa_timer`
- `test_no_qa_timer_schedules_no_stop_callback`
- `test_failed_cleanup_retains_current_owner_and_blocks_restart`
- `test_stopping_reason_distinguishes_cancel_child_expiry_and_health`
- `test_stopping_reason_is_decided_before_cleanup_and_redacts_payloads`

Windows tests execute actual candidate native reader/writer functions against disposable files with held handles, assert old-or-new complete JSON, initial absent path and denied replace negative, and close every handle. Exercise both duplicated writer primitives plus actual GUI.record. Verify no fallback call on replacement failure and original5s/type/identity bounds remain. GUI tests run actual methods with faithful root.after/after_cancel, queued old callback and worker.is_alive transitions, not permissive mock success. Continue all original lease/render/auth/cleanup/preservation tests.

## Fresh acceptance and limits

Implementation runs focused/full normal checks and rebuilds pinned EXE; root independently freezes/runs renewed anchored Pre-QA and exact source/EXE receipt admission. QA qualifies paired observer against the **candidate** producer before native testing. Fresh installed GUI: automatic first startup, same-window Start/public enroll/hello/status/catalog/connect/hold/Stop three cycles, holds60s/240s/120s below each fresh current credential expiry, periodic status only, current hotspot HTTPS/WSS/SAN, EMPTY/paused/no trial, then final close. Capture finite termination reason/generation, status age, bootstrap phase, stop marker and child identity/listener ownership before cleanup; sentinel/old runs/archives/source remain unchanged. Stop at first failing tier.

No fresh process may substitute for cycles2/3. No Quest/browser/manual trial, core media/timeout/TLS/auth/health/expiry changes. The paired-I/O and GUI defects are proven and may be corrected; the owner's latest actual-Quest shutdown remains UNKNOWN until evidence connects it or later acceptance verifies its path. Control-only QA does not establish physical streaming stability. Conditional exact-scope commit/push remains behind independent QA PASS; no merge/tag, then manual acceptance.

Primary API support: [CreateFileW](https://learn.microsoft.com/en-us/windows/win32/api/fileapi/nf-fileapi-createfilew) documents sharing/handle scope; [ReplaceFileW](https://learn.microsoft.com/en-us/windows/win32/api/winbase/nf-winbase-replacefilew) specifies its replacement signature, preservation behavior and error states. The exact Windows probes establish the usable pair on this host rather than inferring it from MoveFileEx sharing documentation. No dependency version change.
