# Additional authorized repair chain: bounded diagnosis/design

**Disposition: RECOMMEND_DESIGN_REVIEW (diagnostic-only scratch run before any supported repair and final QA).**
Date: 2026-10-15. Total retry 4; downstream QA cycle 5. This is the single
researcher-authorized extra chain, not another retry allowance. No production
edit, native launch, private cleanup, profile change or scientific mutation by
Research. Earlier findings and FAIL evidence remain unchanged.

## Findings supported by the current code and evidence

1. **The immediate timeline assertion is invalid.** `ScenarioManager.complete_trial`
   marks the trial COMPLETE, clears outputs, requests `timeline.stop()` and schedules
   logger finalization. Kit timeline state is immutable within a frame; requests
   commit in a subsequent frame. Cycle-4 `native_feature.py` breaks on the first
   COMPLETE row and checks that SAME row's timeline flag after writing evidence,
   without another `next_update_async()`. Waiting in synchronous Python does not
   refresh that snapshot. A COMPLETE row with finalized logger and timeline=true
   therefore does not establish failure to stop. It also does not prove a later
   stop succeeded: that required observation was never made.
2. **The observer has a supported starvation path.** `save()` performs JSON
   serialization and filesystem I/O synchronously on the Kit coroutine thread.
   The completion action writes 338 complete snapshots (2,231,234 bytes) before
   yielding. First COMPLETE was 17:15:00.137Z, external stale-status stop
   17:15:04.703Z (age 5.058176 s), assertion 17:15:09.617Z. This directly identifies
   a blocking interval spanning the watchdog failure; it does not identify how
   much time was encoding versus disk/host scheduling. The watchdog is correct to
   reject stale status. Do not extend its deadline or force timeline commit.
3. **Retained journal/server references are not the drain defect.**
   `OwnedStop.drained` intentionally uses those references to verify closed gateway,
   no subscription/listener/acceptor/workers, no failed/live journal writer and zero
   pending tickets. Cycle-4 facts satisfy that resource predicate. Clearing the
   references would produce `gateway_resources_missing`, not correct shutdown.
4. **The unresolved predicate is participant ownership retirement.**
   `OwnedStop.drained` additionally requires `media is None and diagnostic is None`.
   The run instead retained a clean closed media snapshot. Those getters read
   participant module `_active`; `_shutdown.finished` clears it only after a true
   media-stop result, successful `WarningView.finish_close`, gateway clean, and no
   quarantine. Thus the closed media observation cannot prove warning/composition
   cleanup. The evidence lacks record completion/quarantine and warning release
   facts, so it cannot distinguish callback failure, earlier quarantine or warning
   namespace retention. This branch remains UNKNOWN.
5. **Warning retention is a specific, unproven candidate.** `WarningView.close`
   calls public scene.clear/destroy/frame.clear/remove, then `finish_close(False)`.
   `finish_close` requires the entire USD/Fabric namespace to be absent before
   dropping its view/widget/frame references and claim. The later media completion
   callback calls it once with final=True after the existing render barrier. A
   retained native object or harmless base container can prevent retirement.
   Narrow relevant historical evidence, Task32
   `qa_cycle_17/reconcile_after_census.py`, records a separate renderer control
   whose references were dropped: system_path absent/weakref expired but an empty
   untyped base remained. That report explicitly did NOT establish the original
   WarningView query or global renderer safety. It is a hypothesis guide, never
   permission to waive namespace cleanup or patch a presumed leak.
6. **QA cleanup can race owner shutdown.** The observer finally block calls
   `service.abort()` based only on timeline.is_playing. After the stale watchdog
   requests stop, that can overlap participant shutdown and alter a trial already
   COMPLETE. Cycle4 does not prove that this caused warning retention. Remove this
   avoidable second cleanup authority from the fixture during owned shutdown.

Primary API source checked 2026-10-15:
[NVIDIA omni.timeline Frame integrity and thread safety](https://docs.omniverse.nvidia.com/kit/docs/omni.timeline/1.0.14/FRAME_INTEGRITY.html).
It documents deferred changes and subsequent-frame visibility; it does not support
the fixture's immediate assertion. Confirm the installed timeline version in the
next admitted runtime inventory; keep pinned Kit 110.3 unchanged. The installed
XRSceneView 1.0.4 header exposes a destructor and inherits SceneView, but does not
prove the lifetime of its namespace after `destroy()`; no stronger API claim made.

## Approved-scope proposal, before any production edits

First prepare the finite diagnostic-only probe listed in
[`repair4_probe/plan.md`](repair4_probe/plan.md), for root source/plan review before
its single permitted launch. It is not acceptance QA and cannot issue PASS. Only
after the UNKNOWN branch is resolved should a supported production correction be
approved, implemented and admitted to the final independent QA cycle5. Root has
independently rerun the unchanged 29-obligation r1 gate successfully for diagnostic
admission; that does not authorize unreviewed probe execution.

For final QA, copy the cycle4 harness to a new cycle5 evidence directory and repair QA only
unless the diagnostic establishes a separately approved production defect.
Do not change old evidence files. Precise new files proposed:

- `docs/qa/evidence/TASK-0036/qa_cycle_5/native_feature.py` (correct coroutine,
  bounded state observations and fixture actions).
- `.../evidence_writer.py` and `.../test_native_feature_contract.py` (bounded
  writer/helper and offline harness qualification).
- `.../preflight.py`, `.../feature_gui.py` and existing required supervisor/recipe
  copies only for new output paths, candidate identity, reviewed sequencing and
  explicit stop ownership; no production timeouts or profile changes.

No production file is justified for repair yet. In particular preserve
`tools/xr_demo_kit_bootstrap.py`, gateway extension/session/audit, participant
extension/media/warning_view and all scientific code. The extra authorization
allows a supported repair after diagnosis; it does not make an unsupported patch
safe. Orchestrator reviews the diagnostic recipe before QA launches anything.

### Correct completion observation

Retain the existing 90-second completion bound. On first COMPLETE, capture a small
immutable first-complete record, then yield through actual Kit updates before
evaluating a fresh final record. Allow at most 3 seconds and 120 updates, whichever
comes first, for COMPLETE + timeline stopped + logger inactive + warning cleared.
These are finite QA settling bounds, not a change to scientific timing. Record
first/final wall and simulation timestamps, number of intervening updates and all
actual operands. Fail if a stopped/finalized terminal state is never observed or
trial state unexpectedly regresses. Preserve native warning-visible/audio backend
evidence accumulated during the trial. No `timeline.commit`, direct stop, fabricated
flag, automatic restart or post-hoc rewrite of the first row.

### Nonblocking evidence and stop ownership

- On Kit thread read current public state and copy only bounded scalar/list/dict
  facts. Record compact per-update trial state/time, timeline, logger activity,
  warning visibility and audio-backend booleans, plus positions if required.
  Retain full snapshots only for a finite set of action boundaries; do not call
  full trial/preparation serialization every frame.
- One off-thread writer owns JSON encoding, disk I/O, archive copy and hashes. It
  receives only detached primitive payloads or immutable path strings, never a
  service, stage, USD object, UI object, native binding or live dict/list.
- Bound queue at 64 jobs and each telemetry payload at 8 KiB; keep separately
  bounded archive jobs. Queue-full, malformed/nonfinite data, writer error or join
  failure fails the fixture explicitly. No silently dropped required evidence,
  unbounded `to_thread` task fan-out or blocking queue.put on the Kit thread.
- Never synchronously flush/archive large artifacts in a failure/finally path.
  Await writer completion without blocking Kit updates; propagate failures and
  join the single worker before fixture success. Qualify with a deliberately
  blocked writer while synthetic update/heartbeat tasks continue.
- At each awaited action boundary observe the exact owned stop marker and existing
  owner closed/stopping facts. Once normal launcher stop begins, revoke queued QA
  actions and enter observation-only mode. Do not `service.abort` while trial is
  COMPLETE, the participant owner is stopping/closed, or the authenticated launcher
  stop marker exists. For an independent fixture failure during a genuinely active
  trial, root should use the normal owned Stop path; do not add a competing finally
  abort. Never claim fixture success because external cleanup eventually occurred.

### Bounded read-only shutdown diagnosis

Within the single root-approved diagnostic-only scratch run, observe shutdown in addition to
the existing unchanged drain checks. Capture primitive facts from the exact
participant ownership record already created by this run before disable. Retain
no new strong references to view/widget/frame. Do not wrap or replace cleanup
methods, patch callbacks, invoke `finish_close`, force GC, remove prims or clear
claims. At most one compact sample per update during the unchanged stop budget,
recording changes plus first/final rows (maximum 128 retained rows):

- record identity/current-active match, stop_started, completed, gateway_clean,
  quarantined and finite failure-code classification;
- stop task present/done/cancelled and true/false/exception-class result only after
  done (reading a result must not consume or alter cleanup authority);
- warning present/closed/failed/release_clean/cleanup_complete/claimed/registered,
  plus frame/view/widget/label presence booleans and exact-claim identity boolean;
- public USD/Fabric existence for the original owned namespace/system_path and a
  bounded structural census (type, descendants/drawable attributes), with explicit
  unknown/error rather than treating failed reads as absence;
- current media/diagnostic facts and unchanged gateway/journal/worker witnesses.

Use a copied namespace string and public USD/Fabric reads; no retained vendor object
reference as an observation aid. If the runtime access to the exact record cannot
be safely qualified, fail the diagnostic instead of mutating production to expose
it. Public media getters alone are insufficient to locate the retained branch.

If shutdown passes with the corrected fixture, production repair is unnecessary;
preserve the old failure as a harness-confounded UNKNOWN and proceed with final
cycle5 qualification. If it fails, stop native work and return exact ownership/
warning branch to root for a minimal supported repair design before Implementation.
No second diagnostic launch or second repair+QA cycle is implied. Any expansion
requires root approval within the one authorized chain; final cycle5 FAIL ends the
allowance. Diagnostic success never becomes feature/acceptance PASS.

## Meaningful offline checks

New QA `NativeFeatureContractTests`:

- `test_complete_waits_for_fresh_update_before_timeline_assertion`: COMPLETE with
  timeline true in the first row, next update false; assert both observations kept.
- `test_completion_never_stops_or_logger_stays_active_fails_bounded`: permanent
  playing, active logger, visible warning and regressed terminal state each fail.
- `test_slow_writer_does_not_starve_updates_or_heartbeat`: writer deliberately
  blocked; deterministic scheduler continues state/heartbeat progression.
- `test_writer_queue_bound_error_and_join_fail_closed`: overflow, encoding failure,
  write error and stuck join never return PASS or drop required data silently.
- `test_writer_receives_only_detached_bounded_primitives`: reject native objects,
  nonfinite/oversized data; mutation of source payload cannot alter queued facts.
- `test_stop_takeover_cancels_actions_without_abort_or_new_trial`: exact stop/owner
  stopping invalidates queued actions and prohibits competing lifecycle commands.
- `test_shutdown_observer_preserves_owner_and_warning_references`: observations
  have no cleanup calls, weak/primitive captures do not extend vendor lifetime;
  distinguish completed clean, pending, cancelled, quarantined and failed states.
- `test_closed_media_is_not_equivalent_to_retired_participant`: show retained
  clean media dictionaries fail original OwnedStop while actual retired owner,
  absent getters AND all existing drain facts pass; failures stay fail-closed.

Run existing launcher shutdown tests, warning-view tests and interface composition
tests unchanged, especially `test_bootstrap_stop_ambiguous_media_getter_requires_independent_drain`,
`test_shutdown_failure_cancel_exception_retains_stable_owner`, and warning release
failure/namespace tests. Their fakes do not establish native namespace removal.

## Readiness anchor and production contingency

QA-only harness changes do not alter frozen r1 production obligations; reauthenticate
and rerun that gate with the independently supplied expected digest, plus root
reviewed/hashes-pinned harness contract tests and current runtime recipe. Root may
freeze additive r2 harness obligations for machine-verifiable admission, retaining
all 29 original requirements and history.

If diagnosis supports production repair, **r2 is mandatory before Implementation**:
the current protected app_exts/tools path_unchanged obligations cannot silently be
ignored. Freeze new tuple/expected digest, explicitly carve out only the approved
file delta, preserve byte protection for every other path, and add deterministic
failure/regression tests plus native evidence requirements. For a proven WarningView
ownership defect the likely minimal scope would be participant `warning_view.py`
and/or `extension.py` with `tests/test_xr_warning_view.py` and
`tests/test_xr_interface_composition.py`; this is a contingency, not an approved
patch. Bootstrap, gateway journal and scientific code have no supported defect in
this evidence. Do not relax namespace/claim verification, clear quarantine, or
rewrite drain to accept a retained closed owner. An empty-root exception or new
public vendor cleanup approach would require explicit design approval and proof
that no owned drawable/resource remains, not an inferred timeout fix.

## Remaining runtime acceptance

After prequalification and clean normal stop, execute only the admitted remaining
cycle5 fixtures: actual Connect after loss, repeated/pending Connect, repeated native
media loss/restore with exact listener witness then Connect + Enter XR, stale
callback/resource rejection, zero automatic START, natural control renewal,
warning composition and full applicable regression. Keep existing 600-second GUI,
900-second grant, native drain and status freshness bounds. Recover the quarantined
dead run only through the unchanged supported dead-owner path; never delete its
lease/run manually. Synthetic IWER/actual media and physical Quest acceptance remain
distinct. Any required unexecuted check blocks PASS; success stops for manual
acceptance, not merge/tag.

## Diagnostic result and supported correction proposal

The single root-approved diagnostic launched Kit PID32168 through the unchanged
controller. Research has stopped runtime activity; root owns final process/lease
cleanup. No second probe or production edits are proposed by Research execution.
Evidence: `repair4_probe/run/events.jsonl` and `shutdown.jsonl`. This is diagnostic
evidence, **not independent QA or a PASS**.

The fresh runtime observation resolves the two branches:

- First COMPLETE at1792085802.161014 had simulation time11.022667, timeline=true,
  logger inactive and warning cleared. One fresh update later at1792085802.1929364
  timeline=false with the same simulation time and terminal facts:31.922ms elapsed.
  Native warning visibility and audio backend success were observed. Keep the
  bounded fresh-update QA correction; no simulator/timeline production change.
- Normal Stop reached media task done/resultTrue, clean gateway and closed media.
  Before the completion callback, warning.closed=True, release_clean=True,
  cleanup_complete=False, failed=False; after it, record.completed=True,
  quarantined=True, warning.failed=True, claim still owned. Both USD and Fabric
  reported a complete census with one untyped base, no children, and absent original
  system_path. Therefore `WarningView.finish_close` rejects the remaining base via
  `_exists`, producing quarantine despite successful public media/draw release.
  This is no longer an unexplained retained-journal/server or missing-callback issue.

**Important evidence limit:** `attributes=0` in this probe means none of the five
tested drawable attribute names were present. It does not mean all attributes,
relationships, metadata or authored layer specs were inspected. Production must
perform the stricter predicates below; this diagnostic is not permission to delete
arbitrary apparently empty prims.

### Minimal production scope, for Orchestrator approval

Recommend an owned-empty-root cleanup in
`app_exts/llmpda.xr.participant/llmpda_xr_participant/warning_view.py`, plus focused
`tests/test_xr_warning_view.py` and `tests/test_xr_interface_composition.py` coverage.
No bootstrap, media-owner, gateway, journal, lifecycle/science or saved-scene edit
is needed. Retain current `_shutdown` completion and `OwnedStop.drained` predicates.

1. At successful WarningView construction retain immutable own namespace and exact
   validated system_path strings, original stage identity, session-layer identity
   and original namespace-absence provenance. The existing unique UUID claim must
   still name this instance. Do not infer ownership from prefix alone. Use public
   no-prefetch Fabric queries (`GetPrimAtPath(path, False)`, `GetChildren(False)`)
   for inspection; the current binding's default-prefetch read must not recreate
   Fabric state while checking cleanup.
2. Perform the existing four public release operations exactly once. Failure still
   latches failure/quarantine and retains diagnostic state; do not retry or erase
   that failure. On successful release drop the owner's frame/view/widget/label
   strong references so object lifetime cannot be prolonged by waiting for namespace
   absence. Keep only stage/session-layer/public observation API and claim facts
   needed to verify final cleanup. Do not force GC or reach into vendor internals.
   Set registration duty discharged only after successful public removal.
3. Keep the existing media inactive/render-completion barrier. Only the subsequent
   final=True verification may remove a residual root; no removal from early
   `finish_close(final=False)` before that barrier. If the entire owned namespace is
   already absent, complete normal release. Otherwise require all of:
   - same original stage and session layer, original absent-before-construction
     provenance, exact self claim, closed and release_clean, no prior failure;
   - original system_path is strictly under namespace and absent in BOTH USD and
     no-prefetch Fabric (root==system_path must fail this residual-root path);
   - each present namespace base is untyped and has no children, attributes or
     relationships, using complete public enumeration, not just five draw fields;
   - USD prim stack contains only the captured session-layer specification; no
     root/sublayer/reference/payload/variant or foreign contributing spec. Its
     authored fields contain no semantic opinions beyond the inert untyped root
     declaration; unknown metadata/schema fields reject cleanup rather than being
     silently discarded. Inspect all authored properties and all children, including
     inactive children, not the filtered drawable subset.
4. Under explicit `Usd.EditContext(stage, captured_session_layer)`, remove ONLY the
   verified exact owned namespace root with public `UsdStage.RemovePrim`. Remove
   the corresponding exact empty root from Fabric using public USDRT
   `Stage.RemovePrim` only if it still exists, with a repeated non-prefetch safety
   check before that operation. This is transient owned UI cleanup, never source
   USD editing/saving or arbitrary subtree removal. Prevalidate both backends before
   any removal. If either operation fails, stage identity changes or properties/
   children/foreign specs appear, retain failure/quarantine; partial removal does
   not justify successful retirement.
5. Re-read both backends without prefetch and require actual total namespace
   absence. Only then clear the exact claim, remaining references and mark
   cleanup_complete. Let existing composition finish/owner retirement and bootstrap
   drain proceed normally. This preserves the original absence requirement rather
   than accepting an empty-but-present owner/namespace as clean.

This proposed narrow deletion is justified only after the full new runtime guards
prove ownership and inertness. The diagnostic's five-field census cannot preapprove
those guards. If installed public APIs cannot establish them, Implementation must
return a blocker; do not downgrade to accepting the retained root, force-clear a
claim, delete a larger subtree or enlarge a timer. Root approves this exact transient
cleanup scope before code edits and updates r2 protection accordingly.

### Vendor semantics supporting the proposal

- [OpenUSD UsdStage.RemovePrim](https://openusd.org/dev/api/class_usd_stage.html):
  removes the path/subtree only in the current edit target; it does not guarantee
  composed disappearance. Hence session-only edit target, foreign-spec rejection
  and after-removal readback are mandatory.
- [USDRT 7.6.1 UsdStage](https://docs.omniverse.nvidia.com/kit/docs/usdrt.scenegraph/7.6.1/api/classusdrt_1_1_usd_stage.html):
  RemovePrim removes only from Fabric; GetPrimAtPath defaults to USD prefetch.
  Therefore both backends must be verified and all cleanup queries disable prefetch.
- [USDRT Prim public API](https://docs.omniverse.nvidia.com/kit/docs/usdrt.scenegraph/latest/api/classusdrt_1_1_usd_prim.html):
  GetAttributes/GetRelationships inspect Fabric properties; use complete enumeration
  to reject any remaining properties. Confirm these public methods against the
  installed pinned package before implementation claims. No SDK upgrade proposed.

### Required focused implementation tests

In `test_xr_warning_view.py`:

- `test_owned_empty_session_and_fabric_roots_removed_after_final_barrier`:
  model the actual diagnostic sequence: successful public releases remove system
  child but leave inert bases, finalFalse does not delete, finalTrue deletes exact
  bases and only then releases claim; root-layer content unchanged.
- `test_owned_release_drops_vendor_refs_before_final_namespace_verification`:
  weakref to fake vendor objects expires after successful public releases while
  observation/claim data survives until final verification; no GC in production.
- `test_cleanup_queries_never_prefetch_usd_into_fabric`: instrument false arguments,
  fail test if any default-prefetch read occurs.
- `test_residual_cleanup_rejects_any_property_child_or_system_resource`: attributes
  outside the five draw fields, relationship, typed base, inactive child, surviving
  system_path and unknown metadata each block deletion and claim release.
- `test_residual_cleanup_rejects_foreign_layer_stage_or_claim`: same prefix alone,
  changed stage/session layer, absent ownership proof, foreign root-layer spec,
  swapped claim and root==system_path fail closed with zero removal.
- `test_partial_or_false_removal_keeps_quarantine_and_original_absence_requirement`:
  USD/Fabric false-return/exception and reappearing root leave cleanup incomplete.
- `test_duplicate_close_and_finish_do_not_repeat_removal_or_touch_foreign_namespace`:
  repeated teardown and three new UUID owners remove only their own transient data.

In `test_xr_interface_composition.py`:

- `test_empty_warning_root_retires_original_owner_after_clean_media_completion`:
  actual WarningView plus composition fixture shows completed true, no quarantine,
  absent media/diagnostic getters only after full final verification.
- `test_warning_root_cleanup_failure_keeps_original_owner_quarantined`: dirty root,
  failed delete, wrong stage and failed media result retain the owner; no gateway/
  bootstrap bypass. Preserve existing cancellation/failed release/instance-clear tests.

QA independently runs these, existing launcher drain regressions, all29 original
obligations plus additive r2, four normal repository commands and rebuilt-artifact
checks. Native acceptance must verify full root/session/Fabric absence, owner
retirement, normal process exit with no retained run/lease, and original source
scene unchanged. Then test normal/repeated/pending Connect, media loss/restore +
Enter XR, natural renewal, warning composition and all remaining Task9 criteria.
No additional Research runtime action is requested; acceptance execution belongs
to the independent QA Agent.
