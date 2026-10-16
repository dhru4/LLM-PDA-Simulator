# Read-only same-window restart defect review

Baseline e3a8cf46954c83e4850311e64327fd55605ca451; installed candidate992b2df5.
No production/test/doc/Git/private/runtime/network/UI mutation. Only this new
inspection evidence directory was written. Actual implementation repair count0/3.

Executed unchanged DemoWindow.start/stop/poll on finite root/widget/worker/owner
doubles, and unchanged DemoController.run_demo terminal branches on finite process/
status/clock/cancel doubles. Actual fresh DemoController instances also prove
independent cancel Events. This is offline source-contract evidence, not native QA
or a reproduction of Quest streaming. Source raw hashes and results accompany
offline_restart_probe.py/json. Host Python command exited0.

## Proven source behavior

1. **A terminal UI/worker race exists, but does not explain delayed shutdown.**
   cleanup emits stopped at runtime:836 before run_demo has returned. GUI poll
   enables Start at launcher:125-127 without confirming worker exit. Original Start
   then silently returns at87-88 if that same worker is still alive. Probe holds
   the worker in this legal interval and demonstrates Start enabled but ignored.
   After worker exit, next Start creates fresh ownership successfully. This is an
   ignored immediate restart click/UI state problem, not proof of the reported
   second run working then unexpectedly shutting down.

2. **Queued old terminal records can alter the new display, but cannot cancel it.**
   callbacks enqueue untagged state/facts at launcher:92; poll acts on every item.
   An old queued error after a previous failed run can enable Start/disable Stop,
   clear the current expiry display and overwrite status after a new Start. The
   finite probe explicitly queues such an old error and observes the display
   effect while the new owner remains live with stop count0. A stopped event can
   precede a final error in runtime:836/871; no actual manual occurrence of this
   queue timing was observed. None of these poll branches calls controller.stop.

3. **No untimed cross-generation stop authority was found.** Every valid Start
   creates a new controller/Event (launcher:92, runtime:614), resets displayed
   expiry and stores a new worker. A live worker or retained lease blocks overlap.
   Stop addresses only the current controller. Actual fresh Event isolation and
   three fake same-window starts pass. With qa_stop_after=None, no stop callback
   is scheduled; only polling is scheduled. The already-proven timer-enabled stale
   callback defect remains conditional and cannot be claimed as the untimed cause.

4. **Current terminal diagnostics cannot identify every trigger.** Original
   run_demo produces identical checking/stopping/stopped sequences for operator
   cancellation and child exit0; both return success. Nonzero child exit instead
   emits child_exit; expiry emits expired first; missing and failed health both
   emit native after cleanup. Probes execute each original branch independently.
   read_status further collapses stale/future/wrong schema/PID/run/type/read error
   to None. Thus a no-error GUI shutdown is compatible with cancel or native exit0,
   while a native error requires fresh status/phase evidence to classify. This
   supports the authorized external watcher; it does not justify changing the
   five-second freshness check, expiry, media or cleanup semantics.

5. **Fresh grant/server/ownership source was inspected, no concrete reuse found.**
   Per-run prepare creates a new random run/grant/proof and wall deadline at705;
   serve constructs a fresh original ParticipantServer. GUI displayed expiry is
   informational; runtime compares this controller's control grant deadline, not
   the prior GUI value. Cached imported definitions are not an old server instance.
   Existing tests exercise old-instance lease exclusion and cleanup; they did not
   previously exercise actual repeated Start/Stop in one Tk window.

## Disposition

The reported untimed delayed second-run shutdown remains UNKNOWN. The two concrete
GUI state defects above have no demonstrated stack-shutdown effect. Await the
approved unchanged same-window live diagnostic with exact native/status/expiry/
stop trigger observation. No production fix, new feature or QA PASS proposed by
Implementation. Research owns design and root approval. Task7 Confirm/look-focus
and prior UNKNOWN failures remain preserved.
