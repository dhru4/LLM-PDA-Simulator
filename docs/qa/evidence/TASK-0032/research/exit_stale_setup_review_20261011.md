# Focused stale-ABORT setup review

**RECOMMEND_DESIGN_REVIEW: QA-only stable-state prerequisite correction; no demonstrated production repair.** Preserve the routed19 history. Root's QA/tooling exception leaves the regular production repair count18 if this remains solely a fixture correction. Research performed source/evidence reads only, no tests, runtime, browser actions or production edits.

## What happened and what is still unknown

The immutable91-file run records exactly one rejected ABORT, sequence77, received at23:47:01.4778454UTC, reason `stale`, resulting state RUNNING. The16-action START→running EXIT batch took3.286135s and returned no tooling exception. EXIT Confirm release began23:47:01.175UTC. No accepted ABORT, disposal, secondConnect/Enter or secondSTART occurred. The UI correctly retained the existing stop-unconfirmed wording.

Existing native observations bracket the command receive: at23:47:01.342229UTC trial time2.800203, AUTOMATED_DRIVING; at23:47:01.593436UTC time3.050624, MANUAL_DRIVING with `diagnostic_early_tor` fired. Both runtime states were RUNNING and event_sequence2. This is positive evidence that this setup overlaps the unchanged3-second TOR transition, not evidence of a failed CloudXR connection. Runtime/logger/timeline remained active later at6.355855s.

The exact client payload host_revision, queued revision and execution revision were not retained. Therefore the precise rejected comparison and whether the transition fell before admission or during durable intent remain UNKNOWN. The retrospective timing coincidence does not prove every stale rejection comes from TOR.

## Exact source contract

- `app.js:49–53` pins the confirmation revision and refreshes before proceeding. `app.js:60–72` refreshes again, sends at most one ABORT when running, requires accepted=true/audit=durable, reconnects and independently verifies stopped status before disposing. Rejection correctly prevents disposal; no retry exists.
- `client.js:30–50` refreshes, checks the expected revision, sends the current host_revision, and distinguishes known rejection from uncertain outcome. An actual ABORT journal attempt means the client-side expected-revision check passed before send.
- `participant.py:84–89,127–132` includes authoritative TrialState in its immutable observation, even though the safe participant projection continues to say running for both active trial states.
- `host.py:136–150,168–184` includes that observation in revision detection. A changed TrialState therefore revises freshness without requiring event_sequence to change. This explains why event_sequence2 before and after TOR does not rule out revision change.
- `dispatcher.py:122–128` reobserves before lifecycle processing. `lifecycle.py:185–198` checks queued and payload revision against current host revision; durable intent does not exempt the attempt from this check. `host.py:290–307` independently enforces revision and coherent ABORT state admission.

A reachable ordinary TOR→revision→in-flight ABORT rejection is supported by source. This guard preserves the accepted contract. Reducing its scope, ignoring TrialState, rebasing a queued attempt, automatically retrying ABORT or claiming execution after a stale receipt would weaken it. No source patch is recommended from this evidence. Likewise removing redundant refreshes cannot guarantee revision remains current through network/owner queue/journal execution, and is not a demonstrated fix.

## Smallest QA-only correction

Copy/freeze a new version of the existing focused browser recipe; keep all original files/seals byte-exact. Split the compressed START→EXIT sequence after one accepted initial START. Before opening EXIT, use **only the existing native observer's native_current.json** to qualify the actual post-TOR stable interval. Read-only evidence-file access is the same QA persistence mechanism already admitted; it is not a simulator command. Keep the unchanged source, fixture, no_warning Condition,11-second trial end, initial selection/PREPARE, existing visible pose/pinch actions and exact trial/command ceilings.

Qualification requires actual runtime running, TrialState MANUAL_DRIVING, logger_active=true, the expected diagnostic_early_tor in events_fired, finite nonnegative time_s, and the fresh existing owned-run identity/admission. Do not infer this state from browser Running, a fixed sleep or elapsed wall time. The existing sample does not contain timeline; retain the existing public timeline assertion in the ordinary native boundary/outcome checks rather than inventing a new sample field.

Freeze a bounded read wait inside the same existing permitted QA orchestration call, avoiding model/tool roundtrips in the trial interval: at most6seconds,24 reads,250ms pacing, exact known native_current.json path, at most64KiB/read, no raw arbitrary files/logs. Validate existing sample fields and refuse malformed/negative clock age. Require snapshot age≤1second and conservative remaining nominal trial margin≥5.75seconds after subtracting its host-UTC age from11−time_s. Host UTC is a software freshness check only, not decoded-frame or physical timing evidence; clock anomalies fail closed. The existing writer flushes about every2seconds (`observation.py:269–298`); freshness/margin may consequently be unavailable. If qualification cannot be established, stop this setup before sending EXIT/ABORT; do not widen the trial or publication contract, relax the gate, retry START, or claim PASS.

Then run the existing visible EXIT targeting/Confirm sequence once, bounded3.25seconds, leaving the existing2-second command admission/expiry budget and0.5second reserve within the nominal end. This is a declared acquisition budget, not a latency guarantee or scientific threshold. Require visible expected pose deltas, stable current EXIT/Confirm focus and dwell before the single pinch. An elapsed acquisition deadline stops the batch without an additional blind pinch. The actual accepted receipt and fresh stopped state decide success; predicted timing never substitutes for them.

An ABORT stale/rejected/uncertain result stops and preserves the boundary: no automatic retry, new confirmation search or second lifecycle attempt. A future transition/local change can still reject legitimately. Only accepted=true/audit=durable ABORT plus existing stopped/logger/timeline assertions permits disposal/reentry and unlocks the original GEN2_CONFIRM_FOCUS check. Preserve the working neutral-pose initialization and real-generation2 modal hit/pinch/one accepted START criteria. No DOM Confirm fallback.

## Exact helper scope and required checks

QA prepares a **new evidence-only recipe and fixture gate module/test** under a new Root-approved focused QA directory, derived from the current browser16-action recipe/phase guard. Existing native_observer.py, residual_observation.py, production54 files, source USD, original Gate32/105+13 anchors and all prior helper/evidence bytes remain unchanged. No Implementation production assignment is justified. Root freezes exact new helper paths/hashes before runtime admission. QA may name the new module `stable_exit_gate.py`, its focused fixtures `test_stable_exit_gate.py`, and the new browser recipe `browser_recipe.md`; do not modify the original sealed directory.

Named focused helper cases:

- `post_tor_gate_accepts_fresh_manual_running_once`: existing finite sample, expected event, sufficient margin, exact one-use progression; no simulator calls.
- `post_tor_gate_rejects_missing_event_stale_terminal_or_insufficient_margin`: AUTOMATED_DRIVING, missing event, inactive logger, wrong identity, invalid numerics/clock age, late sample/deadline fail closed.
- `post_tor_gate_never_retries_abort_or_unlocks_second_on_rejection`: stale/rejected/uncertain/non-durable receipts cannot advance; only existing authoritative accepted durable/stopped proof unlocks generation2.

Reuse exact unaffected offline/source/native/renderer/warning/audio/Meta/security/lifecycle passes according to Root/QA provenance; do not rerun the whole suite. Root verifies unchanged54-source checkpoint, admitted existing observer/helper dependencies, current profile/installed package, external anchors and scoped Pre-QA validity, then independently admits only this necessary setup plus the failed generation2 Confirm check. Preserve each failed attempt and finite credentials/manual enrollment/owned cleanup. CloudXR connection-only restart follows the existing separate owned-cleanup/fresh-admission rule; any new unrelated error stops/report/proposal.

This is a supported fixture exclusion of an intentionally exercised state-transition race. It does **not** reclassify the historical UNKNOWN as product PASS, prove the missing stale operand, or claim fresh runtime success. No additional owner scientific/wording/security decision is needed for this narrow approved QA-only setup correction.
