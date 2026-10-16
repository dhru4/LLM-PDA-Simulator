# TASK-0035 explicitly authorized extra cycle4 — status acquisition failure

**RECOMMEND_DESIGN_REVIEW.** One additional researcher-authorized cycle after cumulative repair3 FAIL; same task/branch. No reset of historical counts. Research made no production/native/UI/private/process/network/Git changes. Current source hashes match repair3 receipt (runtime76e81a7f…, bootstrapf6438635…). All probes use unchanged original functions plus disposable synthetic research files. Previous reports/evidence remain immutable.

## Cause established at the failure-path level

Native resume_1 GUI recorded connected1792032759.034 then unsolicited stopping1792032759.803, reason=status_invalid, generation1, followed by normal child exit0/cleanup/errornative. The observer's distinct surrounding reads were fresh, valid, connected and paused EMPTY, with no bootstrap failure. This proves the parent decided to stop on its own invalid status read; it does **not** record whether that native read failed with2 or32 or another validation cause. Preserve that exact incident-level uncertainty.

The controlled original-function proof identifies a concrete mechanism reaching the **same** read_status->None->status_invalid shutdown branch:

- `concurrent_snapshot_probe.py/json`: original publish/read_live_json/open_live_snapshot/read_status; four successful publications,59 reads, then CreateFileW-open PermissionError/WinError32 at runtime line121, no parsed dictionary or validator failure. No publisher error.
- `measure_open_collision_r2.py/json`: tagged10.031s stress,1606 successful publications/28493 successful reads,1132 read-open FileNotFoundError2 and1016 read-open PermissionError32. Every recorded exception originates at the CreateFileW failure check, not reading/parsing. Writer errors0.1197 recovered acquisition bursts; longest1.7755ms, p99.8500ms. The earlier untagged measurement remains limited/TEST_ERROR for side attribution; r2 supplies the qualified attribution.
- `qualified_acquisition_prototype.py/json`: unchanged original publisher and remaining reader/validation functions, research-process wrapper accommodating only that exact open failure point.1309 publications/12994 reads in7.031s,842 observed collisions(575 code2,267 code32), no invalid results, no writer errors/exhaustion. Maximum2 attempts and16ms acquisition including Windows sleep scheduling. No cached status reused.

ReplaceFileW permits replacement with existing delete-shared readers, yet new readers can encounter a brief missing-name/sharing interval during publication. Thus the previous paired-handle test was necessary but insufficient: it qualified an already-open reader, not a new acquisition concurrent with replacement. The demonstrated mechanism can reject healthy published state despite adjacent observer reads succeeding. Do not label this a stale-age, protocol, authentication, media, GPU, Quest or Task7 failure.

## Minimum repair

Change **only Windows file-handle acquisition** for live snapshots. Factor the CreateFileW call/INVALID_HANDLE_VALUE check from stream conversion. On native errors **ERROR_FILE_NOT_FOUND2 or ERROR_SHARING_VIOLATION32 only**, allow another acquisition within one total **25ms monotonic budget**, maximum**8 attempts**, bounded waits up to**2ms**. Check deadline before every extra attempt, after successful acquisition following a collision, and before any wait. An exhausted/late successful acquisition is closed and rejected, never accepted because the handle finally appeared. No unbounded loop, new worker, general file retry or lifecycle state. Normal first-attempt success is unchanged.

The measured publication gap is below1.8ms, but actual Windows2ms waits reached16ms;25ms provides a qualified local scheduling margin while remaining far below the existing250ms controller polling interval and5s health limit. The strict deadline bounds permitted further work; OS calls/thread scheduling themselves cannot provide a hard real-time wall bound. This runs on the launcher/observer worker, never Tk or Kit update thread. Ordinary Stop can incur at most the remaining25ms acquisition allowance plus existing OS scheduling; do not introduce a canceled-start error during ordinary running Stop. Existing cancellation policy/first stop intent remains intact. Test deadline/cancellation interaction explicitly; no new UI or callback behavior.

**Do not retry** access denied5, invalid paths, conversion/os.fdopen/handle-inherit failure, ReadFile/stream read errors (even if their numeric code is2/32), UTF8/JSON errors, oversize, duplicate keys, wrong schema/run/PID/types/state, negative/future/stale/nonfinite timestamps, valid failed status or other conditions. Do not return last healthy/cached status. After acquisition, read a fresh complete bounded snapshot and apply every original identity/schema/type/age/failure rule. Freshness remains exactly0..5s measured after reading; a snapshot becoming stale during acquisition is rejected. Persistent missing/blocked file remains invalid on budget/attempt exhaustion; existing native failure/cleanup policy follows.

Keep bootstrap publisher/ReplaceFileW primitives and original media/authentication/credential expiry unchanged. This is a bounded accommodation of two measured OS acquisition states inside one read operation, not a restart/reconnect/retry system.

## Causal diagnostics in existing optional receipt

Have the exact read that returns invalid retain finite rejection metadata before cleanup: fixed stage/reason enum, native open code2/32/other bounded code, attempt count1..8, exhaustion/deadline boolean, and finite acquisition elapsed milliseconds. Distinguish open, post-open read, UTF8/JSON/size, schema/identity/types/state and time rejection. Timestamp diagnostics may use fixed future/fresh/stale/nonfinite categories and bounded finite age; never emit NaN/Infinity or raw JSON/exception/path/object. Record **that operation**, not the observer's next read.

Attach only these allowlisted scalar facts to the existing generation-correlated stopping event/optional GUI receipt when reason=status_invalid (and relevant existing startup failure if applicable). Preserve the first decided terminal reason before cleanup; later operator Stop or successful cleanup cannot replace it. Valid failed status remains status_failed. No new output file, logger, UI, default diagnostic policy, proof/grant/cookie/config/exception payload. read_status's public value/None behavior and prior caller policy remain compatible.

## Exact four-file scope and frozen tests

Only `tools/xr_demo_runtime.py`, `tools/xr_demo_launcher.py` (diagnostic allowlist only), `tests/test_xr_demo_launcher.py`, `docs/XR_DEMO_EXE.md`. No bootstrap/UI/timer/lease/hotspot/LAN/server/protocol/media/Task7/source-science changes. Rebuild through unchanged existing packaging, freeze refreshed source/module/EXE receipts and root's independent anchored obligations before QA.

Freeze these exact named tests in existing launcher suite:

1. `test_status_open_reacquires_only_windows_missing_and_sharing_errors`
2. `test_status_open_access_denied_and_other_codes_fail_fast`
3. `test_status_open_attempt_limit_and_monotonic_deadline_fail_closed`
4. `test_status_open_late_success_closes_handle_and_is_rejected`
5. `test_status_post_open_read_and_parser_errors_are_not_retried`
6. `test_status_after_acquisition_keeps_five_second_freshness_and_identity`
7. `test_status_acquisition_closes_handles_on_conversion_and_validation_failure`
8. `test_bounded_status_acquisition_preserves_ordinary_stop_reason`
9. `test_original_snapshot_publisher_concurrent_acquisition_has_no_false_invalid`
10. `test_exact_status_rejection_reaches_finite_existing_receipt_before_cleanup`

Use deterministic injected native-open result sequences and monotonic/wait controls for each bound/error stage, plus actual Windows paired original publisher+candidate reader stress over disposable files. No permissive whole-reader mock. Explicitly exercise stale/future/failed/wrong PID/run/boolean/schema/JSON/duplicate/oversize outcomes, code5 fail-fast, read-error32 not retried, deadline oversleep, max attempts, retained old-or-new complete snapshots and no healthy-cache fallback. Tests must preserve finite redaction/first-decision/generation semantics. Existing645/full128/focused/checks/gates remain required or superseded by actual expanded counts.

Independent QA first qualifies candidate open/publish concurrency and finite observer contracts, then actual installed same GUI three fresh run/authenticated public-control connect/hold/Stop cycles60/240/120s under current credential limits, normal final close, actual dynamic hotspot SAN/HTTPS/WSS, paused EMPTY/no trial, sentinel/old evidence/owned cleanup. Capture actual per-read diagnosis at first failure. No fresh-process substitute for cycles2/3, Quest/browser/manual trial, health-threshold change or broad retry. If the single explicitly authorized extra cycle fails, stop and preserve exact causal record; no further automatic repair authorization is inferred. Commit/push/acceptance gates remain root-controlled; no merge/tag.

The Windows source contract is documented by [CreateFileW](https://learn.microsoft.com/en-us/windows/win32/api/fileapi/nf-fileapi-createfilew) and [ReplaceFileW](https://learn.microsoft.com/en-us/windows/win32/api/winbase/nf-winbase-replacefilew); the original-function controlled proofs qualify the actual transient states and proposed budget on this host. They do not establish which of2/32 occurred in the retained native incident. No vendor API/version or core architecture change is proposed.

## Clock qualification addendum before design freeze

`clock_resolution.json` records this pinned Python3.12 host: time uses GetSystemTimeAsFileTime (adjustable,15.625ms declared resolution), monotonic uses GetTickCount64 (monotonic,15.625ms), while **perf_counter uses QueryPerformanceCounter (monotonic,0.0001ms declared resolution)**. Therefore use `time.perf_counter` for this new25ms acquisition deadline/elapsed measurement and injected deadline tests. Do not use coarse GetTickCount64 or change the existing wall-clock0..5s status policy. Prior prototype timing remains preserved and is not claimed as an exact high-resolution bound.

`qualified_acquisition_perf_probe.py/json` repeats the same source-faithful wrapper qualification with only the high-resolution clock selection changed, preserving all previous scripts/receipts. Results:7.02349s,1294 successful publications/12649 successful status reads,872 acquisition collisions(596 code2,276 code32), invalid0/writer-errors0/exhausted0, maximum2 attempts and **3.6041ms** observed acquisition.25ms/max8/2ms budget remains appropriate as a finite allowance; OS scheduling/native calls still preclude hard real-time wall guarantees. The clock test obligation under `test_status_open_attempt_limit_and_monotonic_deadline_fail_closed` must use an injected high-resolution monotonic clock and include a scheduling-overshoot case that makes no further attempt.
