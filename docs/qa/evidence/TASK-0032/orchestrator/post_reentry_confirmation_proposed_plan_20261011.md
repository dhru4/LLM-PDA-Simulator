# Proposed scoped repair — post-reentry confirmation targeting

Status: proposed only; not executed. Owner review required before a further repair or runtime.

The current run is `qa_cycle_18_deleted_program_reentry_v1_resume1`, same routed cycle17. Repaired ABORTED re-entry succeeded: an ordinary second Connect/Enter XR produced a new Connected/stream_started result and actual decoded cockpit/highway imagery in both views. The first trial recorded exactly one accepted ABORT and stopped before disposal. No automatic START occurred.

The next observed boundary was participant confirmation input. After ordinary selection/PREPARE, trial2 reached Ready and displayed `Start this demo?`. The saved observation at `2026-10-11T22:43:51.639Z` reports frame2707, simulated yaw5/pitch−5, focus:null, selectstart0/selectend0. Subsequent observations remained untargeted; one simulated pinch press/release registered selectstart/end1/1 without activation. The second trial did not start. QA stopped further input and requested normal cleanup.

This establishes a failed acquisition observation, not its cause. It does not yet distinguish a stale QA pose assumption from a production input/session-ownership defect. The renderer reconnect fix succeeded at this tested media boundary; no historical hidden WebGL cause is retroactively asserted. Input here is explicitly IWER simulated head-look/hand-pinch, not real Meta hand/eye tracking.

Proposed next work, only after owner approval:

1. Review the already-saved new-session pose/focus/input observations and the existing participant view/input ownership code. Determine whether the approved public pose control addresses the current session, and whether targeting uses that session's current viewer pose and panel transform. Do not run a new simulation just to investigate, broaden architecture, or inspect unrelated working systems.
2. If this is a QA acquisition assumption, correct only that scoped visible-input fixture and retain the failure as TEST_ERROR. If a concrete production generation/transform/subscription defect is established, implement only its minimum supported correction with a focused two-session targeting/pinch regression. Preserve command semantics, renderer repair, participant wording, protocol/authentication, service lifecycle, scientific behavior and source USD.
3. Run only affected local checks plus the frozen Pre-QA gate and independent impact/reuse review. Then use one bounded, approved runtime session to establish post-ABORT confirmation targeting, natural completion, COMPLETE re-entry and final stopped view-loss/input disposal. Reuse every still-eligible unrelated pass. Do not automatically retry START, extend a lease, or introduce hidden control/service calls.
4. Independently reconcile the frozen final security/confidence obligations and owned cleanup. Full Task7 PASS remains blocked until those required facts pass. A new error stops with preserved evidence and a new proposal.

Not yet executed: second trial/natural completion in this run, third decoded generation after COMPLETE, final stopped profile-loss handling, and final full confidence reconciliation. Previously passed Meta visual/audio, warning placement, desktop/protocol, audit-failure, event-isolation, ownership and scoped lifecycle evidence stays unchanged and subject to its existing eligibility and stated limits.

No new repair-cycle dispatch, production edit, new runtime, commit, push or merge is authorized by this proposal.
