# TASK-0024 cycle 6 independent QA stop and fixture audit

## Official result

FAIL at Tier 4 `backend_after_start`, run `20260930T221002321946Z-a0e9dcef35f645d0a1270dac7ab33a37`. The strict wrapper recorded probe FAIL, exit 1, no native assertion, and no residual Kit PID. No Kit run followed this failure. The probe used at failure is preserved as `probe_at_first_tier4_failure.py` (SHA-256 `916e7b63282758ade8d03f3e060d6e2e3a6d3c9000e83d347f4e2d3d36cd28a3`). Complete wrapper, probe, Kit logs, and participant events remain in the run directory.

**Classification recommendation: TEST_ERROR.** Approved manifest Section 7 explicitly preserves the historical `HMI.presented` meaning; it requires `execution_outcome` and `backend_status` to report actual delivery. The QA probe instead required `hmi_execution.presented is False` for an ordinary visual-backend failure. The participant event showed `presented=true`, `message_text_rendered=false`, `backend_status.visual_text=false`, `execution_outcome=incomplete`, and `failure_reason=backend_incomplete`. All three sealed/HMI digests matched `e12e8ce188369b5b78458a7475c4d11be81b90a3ab4c91e6d54ab947321b5962`. It recorded one warning plan and a `tor_release` authority transition from automation to keyboard-manual. These are the approved delivery/audit semantics; the failed assertion does not demonstrate an implementation defect.

## Consolidated QA-only expectation corrections for any authorized retry

1. In `post_start_backend_failure_truthfully_logged`, assert `execution_outcome=incomplete`, `failure_reason=backend_incomplete`, `backend_status.visual_text=false`, `message_text_rendered=false`, and exact seal/HMI/event digest linkage. Do not require `presented=false` for ordinary visual/tone/tactile backends.
2. Capture takeover authority immediately after TOR or inspect the saved `tor_release` event. The current assertion queries `manager.ego_authority.automation_active` **after** `reset_trial()`, which reactivates the initial automation state and is unrelated to TOR handoff. Apply the same timing correction to the `asset_after_start` check even though that run happened to pass.
3. Set the controlled update response to **replace** in `update_late`, `update_cutoff`, `update_timeout`, and pending reset/abort/complete modes, then assert the last frozen revision survives. A keep response cannot expose an accidental late replacement.
4. For `update_cutoff`, prevent automatic `_drain_warning_update` between the controlled response becoming ready and TOR entry, while preserving the exact production TOR and subsequent drain. Its current `asyncio.sleep()` yields to Kit updates, so it cannot reliably prove a same-frame boundary. Record response-ready, TOR-entry, drain, revision, and event ordering.
5. For `update_late`, retain the already added monotonic observation that the synthetic response arrived after TOR, and assert the participant event has `pending_at_tor` plus cancellation without a replace/keep acceptance. Keep `update_pending` separate with no observed response before TOR.
6. For pending reset/abort/complete, inspect the saved participant event file after completion and ensure no warning plan or accepted replacement appears. The current fixture has this assertion but it was not executed; validate finalization timing before treating an absent file as product failure.

## Executed evidence and remaining work

Independent anchor replay: PRE_QA_READY 21/21 using the caller-supplied canonical SHA. Batch prelaunch resource/fixture preflight PASS. Tier 1: all four root commands PASS with full logs. Tier 2 smoke PASS. Thirteen fresh Tier 3 Kit runs and the independent participant-event audit PASS. Tier 4 `edge_stale`, `repeat_tor`, and `asset_after_start` PASS under strict wrappers. Every later Tier 4 mode, final Tier 4 event-file consistency audit, and final confidence gate is NOT_EXECUTED by the protocol stop rule. All provider responses and stimuli were controlled QA fixtures; no live provider or participant-approved study content was exercised.

No production code or approved anchor was edited by QA. No commit, push, merge, release tag, or researcher-testing handoff is authorized by this FAIL.
