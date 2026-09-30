# Test Matrix

## Automated / CI

| Area | Required regression |
|---|---|
| Syntax | All extension Python compiles without importing Omniverse |
| Versioning | `VERSION` equals `extension.toml` package version |
| Scenarios | JSON parses; old schema normalization does not silently enable events |
| Conditions | JSON parses and validates under fixed provider |
| WarningPlan | Fixed provenance and provider-scope isolation |
| External LLM contracts | Canonical bounded request, strict response, correlation/epoch/deadline/scope gate |
| External sources | Deterministic selection/adapters; future-source registration without core changes |
| External transport | HTTPS/loopback policy, timeout/size/content failures, no retry, secret redaction |
| External lifecycle | One in-flight worker; reset/abort/complete/shutdown stale rejection and bounded join |
| Warning preparation | Pretrial fixed/external convergence, canonical immutable artifact, input staleness, TOR-only execution |
| Prepared execution | START seal before vehicle motion, provider-free TOR, outage tolerance, exact HMI input/revision digest and backend completeness |
| Selected traffic update | Explicit request only, selected-only durable disclosure before submit, typed keep/replace, approved resolution, same-frame TOR cutoff and late rejection |
| Live external mode | Explicit authorized mode only, asynchronous TOR path isolated from prepared execution |
| Pretrial disclosure | Non-overwriting participant event reservation and durable selected-only commit before research submission |
| External logging | Typed redacted events, no raw payload/endpoint/credential, non-overwriting diagnostics |
| TTC/event timing | TOR and after-event timing deterministic |
| State machine | READY -> AUTO -> HAZARD -> TOR -> MANUAL -> COMPLETE |
| USD interface | Required prim names/paths present in saved USDA |
| Packaging | ZIP root contains `config/extension.toml` and Python module |

## Incremental QA evidence

Task-aware QA decisions use `tools/qa/qa_harness.py`, `docs/qa/qa_harness_config.json`, and the exact
versioned registry in `docs/qa/class_a_patterns.json`. QA must independently verify eligibility, actual Git
scope, fingerprints, dependencies, required checks, checkpoint provenance, and deterministic audit
selection. Unknown impact or invalid/stale evidence broadens testing; it never becomes PASS.

The config keeps CLASS A mandatory expanded-audit triggers distinct from general full-regression triggers.
Full applicable regression is required for release candidates, scene structural or physics changes,
architecture-boundary changes, Kit/Omniverse-version changes, dependency-map or accepted-baseline changes,
major schema changes, multiple interacting subsystems, unexpectedly broad repairs, indeterminate impact,
CLASS A audit uncertainty, and researcher requests. Unknown trigger/impact facts also require full
regression.

Before initial QA and after obligation-relevant repairs, the frozen deterministic Pre-QA gate must emit
`PRE_QA_READY`. It reports failed required IDs and evidence on `PRE_QA_NOT_READY`; that result returns to
Implementation before QA and does not consume a QA repair cycle. Frozen obligations must match the verified
read-only approval anchor whose expected canonical digest QA receives independently from the Orchestrator;
Pre-QA never replaces independent QA.

Checkpoint states are `PASS_CURRENT`, `PASS_REUSED`, `FAIL`, `INVALIDATED`, `SKIPPED`, and `NOT_EXECUTED`.
`PASS_REUSED` requires machine-generated source task/cycle/commit, current candidate, fingerprint and
dependency facts, and reason. Required `NOT_EXECUTED` checks remain blocking.

## Omniverse QA gate

Automated/offline tests do not replace runtime acceptance. For each release candidate, the Omniverse QA
Agent must independently execute the applicable baseline, feature, and edge-case checks defined in the
task manifest and `docs/qa/QA_PROTOCOL.md`.

At minimum for an affected full release verify:

1. extension imports/enables with no duplicate window/callback;
2. saved scene opens and connects;
3. START TRIAL resets and runs deterministically;
4. ego automation holds intended lane/speed/approved behavior;
5. traffic/events/TTC work;
6. TOR releases automation as designed;
7. selected Condition produces the correct HMI (or none);
8. RESET TRIAL is deterministic;
9. logger safely finalizes complete/reset/abort runs;
10. disabling/re-enabling the extension leaves no active old callbacks;
11. every task-specific acceptance criterion is tested;
12. relevant edge/adversarial scenarios are tested.

For an affected external-provider candidate also verify that fixed/no-warning Conditions submit zero network
requests; in explicit LIVE_EXTERNAL mode outgoing TOR-frame observations contain exactly selected fields;
prepared TOR submits none; Kit updates continue during a
delayed request; delivery-only and message-only responses each produce exactly one authorized WarningPlan;
malformed/large/wrong-ID/late/scope/world-command/secret-echo responses produce no HMI or world mutation; and
three reset/abort/disable cycles release all workers, connections, writers, and stale completions.

A required runtime test marked `NOT_EXECUTED` blocks QA PASS.

## Researcher acceptance

After QA PASS, the researcher performs final manual acceptance of the release candidate in the intended
lab/Omniverse setup. Researcher acceptance is required before validated release tagging.
