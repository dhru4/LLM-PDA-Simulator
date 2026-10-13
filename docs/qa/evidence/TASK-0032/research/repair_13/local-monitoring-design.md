# Cycle13 QA helper overhead correction

RECOMMEND_DESIGN_REVIEW. Helper-only TEST_ERROR repair; production control/media behavior remains unchanged. No Kit application, XR runtime, browser or acceptance operation was launched by Research.

QA12 retained control/catalog and actual decoded cockpit/highway in both IWER XR views are useful subset observations, not full Task7 PASS. Its helper recorded5078.37ms instrumentation in30000.04ms (16.927876%), above the unchanged5% limit; maximum handler2.5515ms was below50ms. Each target count2775 and profiler restored=true. The global sys.setprofile callback clocks/filters/finally-clocks unrelated Python activity as well as targets. No precise attribution among those costs is claimed. Selection/PREPARE/lifecycle/input/Meta and remaining gates are still required.

## Verified installed capability

Research executed ONLY the installed standalone `kit/python/python.exe -I -B research/repair_13/installed-monitoring-capability.py`. Interpreter3.12.13 exposes public sys.monitoring. The synthetic target received exactly one PY_START and PY_RETURN with local mask5; an unrelated function produced no callback. Global event mask remained0. The fresh process's six tool slots were initially unused; the acquired slot was explicitly disabled/unregistered/released and all initial tool-owner states matched afterward. Check duration0.03ms. This proves this binary's basic API/signatures and local ownership operations, not tool availability inside a running Kit app or runtime overhead. Script/result and exact executable/DLL hashes are recorded separately.

The [Python3.12 public monitoring contract](https://docs.python.org/3.12/library/sys.monitoring.html) supports code-local PY_START/PY_RETURN. Local settings do not hide global events. Tool IDs0..5 require explicit acquisition; freeing alone does not disable events or remove callbacks. PY_UNWIND is not a local event: do not enable it globally to fix exceptional timing. No restart_events, DISABLE, frames, arguments, return-value inspection, global profiler, foreign-tool manipulation or vendor changes are needed.

## Exact helper scope

Create versioned copies under `implementation/repair_13/browser_helper_v3/`, preserving v2 and QA12 evidence:

- `observation.py`: replace ProfileWindow's broad profiler with owned local monitoring; keep its output/buffer/worker/quality contract.
- `native_observer.py`: change only target mapping from filename/qualname pairs to the four actual function code objects; retain native admission, marker, sampling, workload, deadline and finally/finish cleanup.
- `test_observation.py`: focused local-monitoring ownership, bounds, errors and overhead tests.
- `recipe.json`, `freeze.json`, provenance/report/diff/checkpoint receipts: freeze exact helper and test dependencies before QA. Existing prepare/finalize launch plumbing may be copied with only versioned helper paths, no launch/app/settings changes.

No production/test file among the51 candidate sources changes. Frozen105 obligations/external anchor, copy, enrollment/TLS/CSP, typed GUI ownership, CloudXR factory, native shutdown and browser diagnostics stay exact. Root approves helper scope before Implementation; independent QA remains separate.

## Timing and ownership algorithm

Use exact code identity for `GatewayOwner.update`, `Dispatcher.update`, `Host.observe`, `LifecyclePipeline.update`; all must be ordinary synchronous Python functions, four distinct code objects and fixed labels. Reject coroutine/generator flags or duplicate identities. Do not substitute code by path/qualname or wrap/replace production methods.

On the existing arm marker, require public API/constants, snapshot existing public tool/global/local event state for the six slots and four targets, and acquire an unused clean slot, preferring3 then4. No stealing occupied IDs. If neither available or acquisition races, report finite helper ownership failure; never fall back to sys.setprofile. Require the acquired slot's global mask0 and all four local masks0. Register exactly two saved callback objects. register_callback must return None; if it exposes prior residue, restore that prior callback immediately, unwind only this helper's successful registrations, and fail. Do not erase residual foreign events/callbacks or free a dirty claim. Keep a bounded setup ledger for partial cleanup.

Activate only PY_START|PY_RETURN locally on the four codes, global mask remains0 throughout. Callbacks use code identity and instruction offset only; the required return-value argument is accepted and ignored without inspection/retention. Validate owner thread, exact code identity, depth<=8 and matching LIFO return. Track gaps/durations using perf_counter monotonic; callback cost and maximum callback cost are measured for every invoked owned callback, including rejected-thread/error paths. No callback clocks/filtering are invoked for unrelated code by this tool. Callback exceptions are contained, mark quality failure and never affect the production return/exception.

Do not enable global exception monitoring. An exception escaping a target can omit PY_RETURN; a subsequent mismatch or nonempty timing stack at stop invalidates quality (never synthesize a normal duration). Overflow, foreign-thread invocation, target reload/replacement, ownership loss or monitoring setup/cleanup error also invalidates quality. Check captured code identities at helper safe points without changing them. On the existing next owner tick after the30s deadline, stop outside the measured target call, so ordinary window closure does not fabricate unmatched returns. No automatic rearm/retry.

In every exit path: verify same acquired tool name/ownership; disable each locally enabled target and verify zero masks; unregister each owned callback and verify the returned object is that saved callback; verify own global mask still0; free the tool only after clean local/callback state, verify get_tool is None, and verify foreign snapshots unchanged. If unregister reveals a foreign replacement, restore it and mark cleanup failed; do not overwrite/free foreign ownership. Finally is required for cancellation, workload failure and partial arm, not just successful stop. No global set_events or restart_events call. Callback references and four code references are released after clean teardown; retained output contains fixed labels and numbers only.

## Bounds and truthful quality

Retain existing30s timing window,780s browser observer deadline, ring512, depth8, counters/histograms<=65535, numeric saturation/finite validation, sample/pending bounds4096/512, archive/file bounds, one joined off-thread writer and existing<=5% instrumentation/<=50ms maximum handler quality limits. Keep current owner sample/tick/snapshot costs in the numerator; never drop them to improve the fraction. Sum measured callback work plus measured owner observation work, not monitored simulator function durations. Include setup/teardown work within the window when applicable. Record cleanup timing separately if after the window; do not misrepresent exclusion as zero cost.

Callback stopwatch measurements omit VM event delivery overhead; this metric is not total runtime perturbation. An optional bounded paired baseline/monitored benchmark may provide descriptive evidence only. Output explicitly separates measured callback/owner cost from empirical workload slowdown and uncertainty. Measurement resolution/clock calls and baseline variation are reported, not relabeled synchronization or physical latency. The5%/50ms existing receipt predicate stays unchanged; there is no additional benchmark acceptance gate, threshold tuning or known-error suppression.

## Focused helper tests

1. `test_local_monitoring_exact_codes_exclude_unrelated_activity`: actual Kit Python monitoring, four nested synthetic synchronous targets, substantial unrelated work, exact target counts and global mask0.
2. `test_local_monitoring_respects_foreign_tools_and_dirty_slots`: occupied/dirty slots, acquisition race and returned prior callback; no foreign global/local/callback clearing or tool stealing.
3. `test_local_monitoring_cleans_partial_setup_stop_and_cancel`: failure at each registration/local activation, finally, normal expiry and owned cleanup, no callbacks after stop.
4. `test_local_monitoring_exception_unmatched_and_wrong_thread_fail_closed`: target escaping exception, nonempty stack, overflow, wrong thread/reload, no invented duration or global PY_UNWIND.
5. `test_local_monitoring_preserves_quality_budgets_redaction_and_worker_join`: exact existing5%/50ms behavior and saturation/ring/primitive limits, ignored return object with hostile attributes, no frame/argument/message retention, serialized worker error/cancel/join unchanged.
6. `test_local_monitoring_overhead_accounting_in_exact_interpreter`: actual installed API with bounded synthetic workload verifies finite callback/owner cost accounting and untouched5%/50ms predicate; no new workload slowdown acceptance threshold.

Use actual sys.monitoring integration for behavior; injected fake API/error branches supplement it for failures difficult to force safely. Test tools may acquire their own unused IDs but must restore them; never seize debugger/coverage tools.

## Verification before timing reuse

If useful, Implementation may prepare/freeze a descriptive offline benchmark in the exact installed Python: alternate baseline and monitored phases for identical bounded target/unrelated-call workloads (three pairs, total<=20s, no app/runtime imports). Use enough calls/time to avoid near-zero denominators, report each pair and all counts, include monitor setup/cleanup duration, callback cost and workload wall time. No trimming/selecting favorable pairs or silent retry. Report noise/uncertainty plainly; these synthetic workloads do not establish active-rendering representativeness and supply no new PASS/FAIL gate. The six focused functional/contract tests and actual installed API proof remain required.

After Root review and the unchanged gate, independent QA runs the existing ordinary browser/native flow once. Require the actual30s window spanning manual Connect and active decoded stereo streaming to satisfy unchanged5%/50ms quality and clean tool release. Keep finite native admission/control/browser receipts, and verify all foreign monitoring/profile state preserved. Continuous active-stream workload is the representative runtime requirement; offline success alone cannot satisfy it. Determine reuse of unchanged prior subsets independently by exact source/runtime/helper dependency provenance. Continue remaining IWER input/selection/PREPARE/START/completion/RESET/EXIT/ABORT/reconnect, separate actual installed Meta native, security/regression/confidence only under existing authorized routing. Any new error means evidence/proposal/stop; no automatic14.
