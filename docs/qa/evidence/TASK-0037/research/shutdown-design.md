# Task 10 EXE close research

Disposition: **RECOMMEND_DESIGN_REVIEW** for the narrow launcher recovery below.
Native warning-resource repair is **not** recommended on the present evidence.
This is Research, not a QA verdict. No native process was launched and no production
or test file was edited. Branch inspected: `codex/xr-task-10-projection-reliability`,
accepted baseline `71136991f7b30c70162c1819bf1faf988a3ecc78`.

## Requirement and evidence boundary

The researcher added intermittent inability to close the EXE, then clarified that
they might have closed Omniverse before pressing Stop in the EXE. This is a tentative
sequence, not a confirmed reproduction. Existing Task9 connection acceptance and
its excluded shutdown failures remain unchanged. Task10 must test actual native
child-first closure; synthetic probes establish control flow only.

Read AGENTS, PROJECT_RULES, Research role, PRODUCT_VISION, ARCHITECTURE, USD_PATHS,
EXPERIMENT_SCHEMA, DEVELOPMENT_WORKFLOW, TEST_MATRIX, RELEASE_PROCESS,
XR_WEBXR_GOVERNANCE, QA_PROTOCOL, active Task0037, relevant completed Task0036
sections, repair4 design/implementation, QA5 report and shutdown samples, and the
preserved excluded candidate. Relevant source inspected: launcher/runtime/bootstrap,
participant composition/warning view, existing launcher tests and HTTPS shutdown.

## Causal findings

1. **Ordinary Omniverse-first exit is already handled.**
   `DemoController.run_demo` checks its exact `Popen` child before status freshness
   each quarter-second. Exit0 and nonzero each enter the same cleanup finally path;
   nonzero additionally reports the child-exit error. With cleanup completed and
   `lease is None`, `DemoWindow.close` destroys the GUI. Stop need not precede a
   successfully observed child exit. A simple ordering change is not, alone,
   established as the bug.
2. **A failed cleanup has no GUI recovery path.** `cleanup` waits for the owned
   child for the configured deadline, attempts HTTPS shutdown, and retains run and
   lease when either fails before file deletion. `run_demo` then emits error and
   its worker exits. Later `DemoWindow.stop` only sets an Event on that finished
   controller; `close`/`poll` explicitly clear closing whenever its lease remains.
   Neither reconciles a subsequently exited native child or calls cleanup again.
   Thus a later successful native close cannot free this window. This is a
   deterministic GUI lifecycle defect, not proof that the GUI thread is hung.
3. **A timing route is plausible, not yet reproduced natively.** Omniverse can be
   closing while still alive. If its status becomes stale before process exit,
   `run_demo` starts cleanup; if the child exits after that bounded wait, the
   retained-owner case above results. `status_invalid` and `child_exit_*` must be
   preserved as distinct observed outcomes. Do not raise status/drain deadlines.
4. **Prior native failure is separate and real.** Task36 diagnostic and QA5 observed
   warning public release plus successful media stop, then retained USD/Fabric base,
   retained claim, composition quarantine and bootstrap drain_timeout. Kit remained
   alive although reserved listeners were absent. Native window closure later
   removed the process; root intentionally preserved failure evidence/run/lease.
   This supports a native shutdown chain but does not prove the current user's
   trigger. Current warning_view is the restored pre-repair implementation.
5. **Do not restore repair4.** The excluded repair dropped vendor references and
   attempted guarded inert-root removal, but QA5 still failed. Its samples show
   only five drawable-attribute probes, not complete metadata/properties or exact
   guard failure. Empty-looking base is not ownership/inertness proof. Current
   code also retains view references while waiting for namespace absence and uses
   default-prefetch Fabric existence reads. These are investigation leads, not
   authority to delete namespace data or weaken quarantine.
6. **General cleanup retry is unsafe.** After the predeletion phase, cleanup can
   delete its own files/run and subsequently fail a lease comparison/unlink. A
   blind retry can fail on the missing run, or must not bypass a mutated/foreign
   lease. Recovery eligibility must be explicit and limited to a failure before
   any file deletion. A non-null lease alone never establishes eligibility.

The production-import probe is `shutdown-readonly-probe.py`. It uses the existing
test GUI doubles, real DemoWindow methods and real run_demo control flow. No real
thread, cleanup, native app, profile or participant file is touched. Final command:
`python -B docs/qa/evidence/TASK-0037/research/shutdown-readonly-probe.py` exited0.
Initial import-only attempt failed because repo root was missing from sys.path;
the final probe supplies it. Observed results:

| Case | Result |
|---|---|
| run_demo, already exited owned child0 | cleanup called once, reason child_exit_zero, stopped |
| run_demo, already exited owned child3 | cleanup called once, reason child_exit_nonzero, stopped then error |
| GUI, finished worker, lease absent | Close destroys window |
| GUI, finished worker, retained lease, exact child exited0, three Close attempts | cleanup called zero times, lease and controller retained, GUI survives, closing reset false |

Source SHA-256 at probe time:

- `tools/xr_demo_launcher.py`: `8c84e49c8fd825f1a9a3d250a441ac98a0090c4a6ad27b04ab26bd2434fae1b2`
- `tools/xr_demo_runtime.py`: `667312717b76b2dc353c74ef7b6feeab40d62edea0ba2ba40cf383d79c8bedb0`
- `tests/test_xr_demo_launcher.py`: `96fe73ac454b62210fe5093062c54792535d24af2eaab31f430d54e71398a243`

## Recommended smallest supported correction

Modify only `tools/xr_demo_launcher.py`, `tools/xr_demo_runtime.py`, and new focused
`tests/test_xr_demo_close_recovery.py`. Existing launcher/packaging tests stay intact.
Keep the existing controller, owned Popen handle, run identity, generation, shutdown
deadlines, server, lease checks and file allowlist. No child adoption, kill,
termination, automatic restart, profile/TLS change, native method call or scientific
action belongs in recovery.

1. Runtime records a private recoverable-cleanup state only when resource draining
   fails **before any file/run/lease deletion begins**. Record whether child wait
   timed out and/or owned HTTPS shutdown failed. Reset eligibility on each attempt
   and before file deletion. An arbitrary exception, unknown state, lease mismatch,
   file-deletion failure or partially removed run is nonrecoverable by this path.
2. Add a narrow controller reconciliation entry point: require that exact
   controller's first worker has finished (GUI serialization), a retained owned
   lease/run with original lease value, explicit eligibility, and the exact stored
   child handle reporting exit. Unknown/live child state fails closed. If no child
   was ever acquired, preserve existing startup cleanup behavior; do not infer a
   new recovery policy. Before retrying any deletion, revalidate exact lease value
   under the existing acquisition mutex and existing physical-path guards.
3. For explicit Stop or window-close after a recoverable failure and observed
   child exit, run at most one same-controller cleanup/reconciliation attempt on
   the existing background-worker pattern. Keep UI polling responsive; no joins,
   filesystem reads or shutdown waits on the Tk thread. Capture exact controller
   and generation in the worker; reject stale completion. Do not create a fresh
   controller or re-run prepare/start/readiness. Concurrent/repeated clicks cannot
   create a second cleanup worker. Existing Stop becomes available for the eligible
   retained state; window-close also invokes the same path.
4. Preserve initial error history. While recovery runs, existing stopping/error/
   stopped states and disabled Start/Choose/reveal controls apply. A close request
   destroys the window only after this exact worker exits and lease is actually
   absent. If cleanup fails, retain owner/lease/error and do not destroy the UI.
   Do not detach or close the UI while native ownership remains live/unknown.
5. The live-child case remains an explicit retained error. The user can close
   Omniverse normally and press Stop/Close again. Do not turn each 100ms poll into
   an unbounded cleanup retry loop. A future explicit attempt may retry only the
   same still-eligible predeletion resource phase; later-stage failures stay blocked.

Implementation may choose field/method names, but must preserve these eligibility,
serialization and ownership conditions. If real child-first QA instead identifies
another cause, return a design blocker rather than expanding native scope.

## Exact focused tests proposed for freeze

`tests/test_xr_demo_close_recovery.py`, class `CloseRecoveryTests`:

- `test_child_first_zero_and_nonzero_exit_use_existing_cleanup`
- `test_close_after_clean_child_exit_destroys_only_after_worker_exit`
- `test_retained_timeout_then_owned_child_exit_reconciles_same_controller`
- `test_stop_after_retained_timeout_reconciles_without_starting_demo`
- `test_repeated_stop_and_close_create_one_recovery_worker`
- `test_live_or_unknown_child_retains_owner_and_never_deletes_or_closes`
- `test_partial_file_cleanup_or_changed_lease_is_not_retry_eligible`
- `test_retry_revalidates_lease_before_deleting_owned_files`
- `test_failed_reconciliation_retains_original_error_owner_and_lease`
- `test_stale_recovery_completion_cannot_close_new_generation`
- `test_recovery_preserves_unknown_files_prior_runs_and_participant_data`
- `test_reconciliation_keeps_tk_poll_responsive_without_native_restart`

Use real controller cleanup against isolated temporary owned fixtures for the
timeout->child-exit recovery and foreign-lease cases; GUI doubles alone are
insufficient. Check no terminate/kill/popen calls, no trial methods, preserved
unknown sentinel files, unchanged older run/lease archive and source data, exact
event ordering, repeated failure behavior, and safe cleanup races. Relevant current
tests include `test_timeout_retains_run_and_lease_and_stops_https`,
`test_cleanup_never_deletes_unknown_run_file`, GUI restart/generation tests, and
`test_failed_cleanup_retains_current_owner_and_blocks_restart`. The latter's
unclassified retained-lease fixture must continue blocking; do not weaken it.

Required affected suites: new close-recovery suite, `test_xr_demo_launcher.py`,
`test_xr_demo_packaging.py`. Run/build scope beyond these is owned by root's explicit
researcher-focused-validation decision; preserve all repository checks and do not
call reused results freshly executed. Native warning/composition suites are needed
only if that production scope is later approved, not for this two-file GUI recovery.

## Runtime acceptance and finite diagnostic plan

Independent QA after root-frozen PRE_QA_READY must first run the exact rebuilt EXE
using existing authenticated profile/source identity. Record actual exit code,
reason, worker exit, GUI close, exact process/listeners, lease/run disposition and
protected hashes. Do not expose enrollment proof or private profile contents.

1. Child-first normal close while idle, then Stop and EXE X: demonstrate existing
   normal child-exit cleanup and no stuck GUI, new trial, or restart.
2. Child-first close with active projection, including after explicit projection
   Exit/Reconnect: demonstrate media loss doesn't prevent native/executable exit.
   Stop and X close the same owned launch without requiring a replacement launch.
3. Overlap Stop/X with normal child closure; repeated clicks retain one worker and
   one owner. Native timestamps distinguish close request from actual process exit.
4. For the retained failure recovery, exact-controller deterministic fixture
   coverage is mandatory. If a native bounded wait naturally times out, preserve
   diagnostic evidence first, normally close that exact child, then test recovery.
   Do not manufacture failure by force-kill, freeze the simulator, lower timeouts,
   mutate leases, delete a run, or substitute cleanup. If no native timeout occurs,
   disclose recovery branch as deterministic coverage plus actual normal-exit QA,
   not a native timeout reproduction.
5. Verify current-run metadata cleanup removes only allowed ephemeral files.
   Scientific logs and unknown files remain byte-preserved; all prior Task9 evidence
   and excluded shutdown code/artifacts remain unchanged. Keep the prior accepted
   dist EXE/build receipt bytes separately before rebuilding. Record the new dist
   candidate identity; do not replace the installed accepted EXE as part of research.

If the native close request itself stalls, stop this acceptance sequence and return
exact process/owner/run evidence to root. Proposed *one* further diagnostic, only
after root source/plan approval: reproduce child-first close in the unchanged native
stack with <=120 seconds startup observation and the existing configured shutdown
deadline, record max128 change-only scalar samples using the prior bounded writer,
and inspect exact current owner/claim/stage/session plus complete USD/Fabric
namespace properties and authored spec keys using no-prefetch reads. Capture every
predicate from the excluded repair's ownership and inert-root checks as independent
facts without invoking its cleanup methods or changing current production. No
strong view reference, forced GC, prim deletion, callback wrapping, barrier/timer
change, second launch or claim clearing. No native probe is approved or executed
by this report. If cleanup stalls, normal human window closure belongs to root;
retain failure and lease evidence. This diagnostic is unnecessary if native
child-first closure and narrow launcher recovery satisfy the actual requirement.

## Sources and remaining limitations

- Current repository sources are primary evidence for GUI/controller behavior.
- Preserved Task36 `research/repair4_probe/run/shutdown.jsonl`, `qa_cycle_5/report.md`,
  `qa_cycle_5/native_qualification/shutdown.jsonl`, and root
  `orchestrator/qa5_normal_close_observed.json` establish the separate old failure.
- Installed NVIDIA XRSceneView1.0.4 `tests/shared.py` drops its scene-view reference
  before waiting for updates; `tests/test_xr_scene_view.py` checks weak-reference
  retirement. These do not guarantee custom namespace disappearance. Installed
  package: `C:/Users/Dhru/AppData/Local/ov/data/exts/v2/omni.kit.scene_view.xr-a88d860822d8de39/`.
- [NVIDIA USDRT UsdStage](https://docs.omniverse.nvidia.com/kit/docs/usdrt.scenegraph/7.6.1/api/classusdrt_1_1_usd_stage.html)
  documents default USD prefetch and Fabric-only removal. This supports no-prefetch
  diagnosis, not deletion authority. Existing repair inspected installed7.6.3;
  requalify installed bindings before any future native implementation.
- [OpenUSD UsdStage](https://openusd.org/dev/api/class_usd_stage.html) describes
  edit-target-local removal; it is not a promise of composed absence. No such
  mutation is included in the recommended launcher fix.

The original physical symptom remains unconfirmed. No Quest/native QA was run by
Research, no GUI thread hang was observed, and no shutdown PASS is claimed. The
recommended recovery preserves explicit ownership failure rather than hiding it.
