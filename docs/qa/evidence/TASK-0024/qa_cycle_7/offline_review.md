# TASK-0024 cycle 7 QA fixture review — Kit paused

This is the QA-owned prelaunch package for the researcher-directed cycle 7. No Kit run or Tier verdict has occurred in this cycle. Cycles 0–6 and their FAIL evidence remain intact. The production candidate and approved anchor were not edited by QA.

## Batch corrections from cycle 6 and Research review

| Issue | QA-only correction and oracle |
| --- | --- |
| Ordinary visual backend failure was incorrectly required to set historical `presented=false` | Require `execution_outcome=incomplete`, `failure_reason=backend_incomplete`, `backend_status.visual_text=false`, `message_text_rendered=false`, and equal sealed/HMI/event digests. Approved `presented` meaning is preserved. |
| Authority was checked after reset | Capture automation/source/control state immediately after TOR; verify the saved `tor_release` transition before reset. |
| Positive WAV could contaminate later runs after a crash | Strict runner copies the current candidate plus exact scene interface and QA synthetic WAV into a unique per-run extension package; asset mutation and restoration occur only inside that run. The negative outside-package/tamper case remains separate. |
| Late and pending cases had overlapping evidence | A monotonic response timestamp distinguishes `update_late` from `update_pending`; participant event assertions require `pending_at_tor` and require/forbid `pending_cancelled_after_tor` by mode. No `keep`/`replace` adoption is permitted. |
| Independent review found a contradictory post-drain pending assertion | The probe now asserts the sealed revision and `pending_at_tor` **immediately at TOR**, then separately asserts late/cutoff cancellation after draining. Pending workers are explicitly released through `Connector.close()` before manager shutdown; no timeout is used as cleanup. |
| Independent review found `research_edge` has two durable event files | The probe requires one finalized trial file and one distinct, empty provisional reservation from the intentionally failed second disclosure. The final auditor selects the finalized file by `final_state` and `started_utc`, verifies the provisional file and its shared trial identity separately, and leaves both untouched. |
| Cutoff fixture could drain before TOR while awaiting | The QA probe temporarily holds only the routine drain callback, waits for an actual queued worker result, enters the unchanged production `trigger_tor`, restores the callback, then drains for cancellation audit. This produces a deterministic before-entry response / after-entry processing boundary. |
| Adversarial updates used keep responses | Delayed, cutoff, timeout, duplicate, and lifecycle cases now use an approved replacement response, making unintended adoption observable. Typed `update_keep` remains the only keep fixture; `update_invalid` remains the invalid-ID fixture. |
| Research found a pretrial timing risk in the timeout fixture | The provider config now keeps the standard 3.0 s timeout for preparation. Only after PREPARED/START and a queued update does the QA probe briefly advance the provider's injected monotonic clock beyond that update's captured deadline, poll once, and restore the clock. This tests the update timeout path without changing the frozen provider policy or making pretrial preparation race a 0.5 s deadline. |
| Remaining acceptance cases were absent | Added unavailable selected traffic, missing personalization authorization, two sequential replacement revisions with parent and disclosure linkage, two extension disable/re-enable ownership cycles, off-frame completion event-file assertion, and a full participant-event/strict-wrapper confidence gate. |

## Review artifacts

- `task_0024_remaining_probe.py`: all 35 explicitly declared modes; no production imports executed during offline review.
- `run_kit_probe_remaining.py`: strict natural-zero-exit, no-native-error, no-residual-process wrapper and per-run audio package copy.
- `expectation_matrix.json`: 13 Tier 3 and 22 Tier 4 branch-specific expected probe checks, participant final state, warning/revision/execution outcome, disclosure/request counts, and required/forbidden update outcomes.
- `final_confidence.py`: `--static-only` audits fixture AST, exact mode coverage, current candidate/package identity, scene and synthetic WAV hashes, approved anchor against the caller-supplied SHA, and strict-wrapper gates; default mode later checks every run and participant event file.
- `static_preflight.json`: **PASS**, all static checks, zero candidate-package or fixture differences; Kit, experience, scene, anchor, probe, runner, and matrix SHA-256 recorded.
- `pre_qa_replay.json`: independently replayed **PRE_QA_READY 21/21** with the caller-supplied canonical anchor SHA-256 `102c9e2fa672fc804f9149246eb7aa4324c845e7cf0f67a3311cb327470b805d`.
- `*.py.diff` and `review_diffs.json`: exact QA-only deltas from cycle 6.

Cycle 6 participant event files were inspected offline to cross-check baseline expectations: fixed/no-warning, external research, selected-traffic keep/replacement, approved synthetic audio, prepared outage, fixed tone variants, live, UI, scheduled completion, stale start, repeated TOR, and WAV loss agree with the matrix. New Tier 4 branches remain unexecuted and therefore unverified until Orchestrator authorizes the Kit phase. Synthetic provider/WAV fixtures are QA controls, not live provider or participant-approved study material.
