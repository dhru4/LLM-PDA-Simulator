# TASK-0017 - Modular External LLM Data Pipeline

**Status:** USER_ACCEPTED  
**Created:** 2026-09-19  
**Owner:** Orchestrator  
**Baseline version:** v0.8.0

## 1. Researcher request

Create a modular backend pipeline that exposes individually configurable, selected read-only
simulator/perception/runtime observations to an external LLM without coupling the connector to the current
perception implementation. Introduce `DataSource` / `DataSourceRegistry` and `LLMConnector` abstractions;
use a stable versioned request schema separating observations from request metadata; make endpoint, model,
timeout, and request rate configurable where appropriate; validate responses before any output enters the
existing `WarningDecisionManager -> WarningPlan -> HMI` path; and add secret-safe diagnostics for requests,
responses, latency, validation failures, and connector errors.

Initial sources should be drawn from existing state where appropriate, including ego speed/state, front
vehicle distance/relative state, TTC, automation state, takeover/TOR state, and other existing read-only
perception values. The design must allow future gaze, eye tracking, heart rate, or driver-monitoring sources
to be added without rebuilding the core pipeline or connector.

The external LLM must never directly control PhysX, vehicles, traffic, or HMI. Preserve read-only
perception ownership, logging, reset behavior, deterministic behavior, runtime ownership, data integrity,
and existing scenario/condition semantics. Do not store credentials in experiment configuration or logs.

RAG is explicitly outside this simulator-to-LLM pipeline. Do not build the full researcher-facing AI
Integration UI. Research must inspect the existing perception, warning-decision, configuration, and logging
architecture and propose the smallest architecture-compatible design before implementation.

## 2. Purpose / user value

Provide an extensible, provider-neutral boundary between simulator observations and external LLM decision
providers so present perception data and future human-state/device data can be added safely, selectively,
and observably without coupling external services to simulator internals.

## 3. Classification and scope

**task_class:** `CLASS_C`  
**classification_rationale:** Novel architecture boundary spanning configuration, read-only runtime state,
external I/O, response validation, logging, reset/lifecycle behavior, and the warning-decision path. It also
introduces a versioned request schema and security-sensitive endpoint/credential rules. Full research,
implementation, deterministic Pre-QA, and independent full applicable regression are required.  
**allow_list_pattern_id:** `N/A`  
**allow_list_pattern_version:** `N/A`  
**affected_domains:** perception/live-state adapters; decision-provider boundary; experiment/runtime
configuration; external connector transport; schema validation; diagnostics/logging; lifecycle/reset;
offline and Omniverse QA  
**protected_domains:** PhysX ego control; deterministic kinematic traffic; USD scene/prim interfaces;
scenario/condition scientific semantics; WarningPlan/HMI ownership; participant data integrity; secrets  
**expected_file_scope:** To be frozen after Research; expected to include new provider-neutral data-source,
request-schema, connector, validation, and configuration modules plus minimal integration changes, tests,
schema/config documentation, and task/QA evidence. No scene/USD edits are expected.  
**known_pattern_reused:** `None`

### In scope

- A small, provider-neutral `DataSource` contract and `DataSourceRegistry`.
- Adapters for appropriate existing read-only simulator/perception/runtime observations.
- Per-source or per-field configuration enabling and disabling exposed observations.
- A stable, versioned request envelope separating request metadata and observations.
- A modular `LLMConnector` contract supporting future provider/endpoint implementations.
- Backend configuration for endpoint, model, timeout, and bounded request rate where appropriate.
- Secret-safe request/response/latency/error/validation diagnostics.
- Strict external-response validation before authorized provider output can enter the current warning
  decision path.
- Deterministic lifecycle, reset, shutdown, and rerun-safe behavior.
- Automated tests and independent Omniverse/runtime QA appropriate to the approved design.

### Out of scope

- RAG, knowledge-base retrieval, embeddings, or a researcher-facing assistant/support system.
- The full researcher-facing AI Integration UI.
- New scientific conditions, prompts, personalization logic, HMI text, or intensity definitions.
- Direct external control of PhysX, ego, traffic, HMI, or other world state.
- Gaze, eye tracking, heart-rate, or driver-monitoring hardware integrations themselves.
- Credentials/API keys in experiment configuration, source control, request diagnostics, or logs.
- Scene, USD-path, traffic-model, or vehicle-physics changes.

## 4. Protected baseline behavior

- Perception remains read-only and does not mutate USD, physics, traffic, HMI, or trial state.
- Ego remains the PhysX vehicle at `/World/WizardVehicle1/Vehicle`.
- Surrounding traffic remains deterministic and kinematic.
- External output can affect warnings only through validated provider output consumed by
  `WarningDecisionManager`, which creates a `WarningPlan` for HMI execution.
- Scenario and Condition remain independent; existing JSON semantics do not change silently.
- Requested personalized/AI behavior never silently falls back to fixed behavior.
- The logger records actual request/validation/decision/HMI outcomes without overwriting participant data
  or leaking secrets.
- START/RESET/abort/disable/re-enable remain deterministic, release every callback/resource, and create no
  duplicate runtime objects, workers, requests, or subscriptions.
- Existing fixed-provider behavior and baseline warnings remain unchanged when the external pipeline is
  disabled or unused.
- Stable USD paths and the saved scene remain unchanged.

## 5. Researcher-controlled decisions

- LLM/RAG prompts, personalization logic, knowledge-base scope, and provider authorization policy.
- Study conditions, experimental factors, dependent variables, takeover thresholds, HMI wording, and HMI
  intensity/duration.
- Any safety-relevant vehicle or traffic behavior.
- Any decision to persist raw external payloads containing participant-sensitive data, beyond the
  secret-safe operational logging explicitly requested here.

No such decision is authorized by this task. Research must flag any design that would require one.

## 6. Acceptance criteria

- [ ] AC-1 A provider-neutral `DataSource` contract and registry can enumerate stable source IDs, collect
  read-only values, and enable/disable individual sources or fields through validated configuration.
- [ ] AC-2 Initial adapters expose approved existing ego, front-vehicle/relative, TTC, automation, TOR, and
  other suitable live-state values without an external connector importing or depending directly on current
  perception implementation classes.
- [ ] AC-3 A new future source (demonstrated by a deterministic test double) can register and appear in an
  outgoing request without changes to the registry, request builder, or connector core.
- [ ] AC-4 Outgoing requests conform to a stable versioned schema with request metadata separated from
  simulator observations and deterministic field/source selection.
- [ ] AC-5 A provider-neutral `LLMConnector` interface isolates transport/provider details and supports
  validated backend configuration for endpoint, model, request timeout, and bounded request rate where the
  approved design deems each applicable.
- [ ] AC-6 API keys/credentials are obtained only through an approved secret boundary (for example an
  environment/credential provider), are absent from experiment JSON and source control, and are redacted or
  omitted from all logs and diagnostics.
- [ ] AC-7 Malformed, schema-invalid, unauthorized, stale/late, timed-out, or connector-error responses
  cannot enter the decision path or produce direct HMI/world actions; failures are explicit and observable.
- [ ] AC-8 Valid responses provide only the approved provider output consumed by the existing
  `WarningDecisionManager -> WarningPlan -> HMI` path, preserving Condition authorization and provenance.
- [ ] AC-9 Requests, response outcomes, latency, validation failures, throttling, and connector errors are
  logged with correlation/provenance sufficient for audit while excluding secrets and respecting existing
  no-overwrite/data-integrity rules.
- [ ] AC-10 Reset, abort, shutdown, disable/re-enable, and repeated trial execution clear/cancel transient
  pipeline state and release resources without duplicate callbacks, workers, or stale responses.
- [ ] AC-11 Pipeline-disabled and existing fixed-provider scenarios preserve baseline deterministic behavior
  and do not attempt external network access.
- [ ] AC-12 RAG and the full researcher-facing AI Integration UI are absent from this implementation.
- [ ] AC-13 All release-blocking automated checks pass, and independent Omniverse QA executes and passes the
  frozen runtime acceptance suite before the task can be presented as ready for researcher testing.

### Frozen Pre-QA obligations

Before Implementation, the approved design must freeze a compact deterministic obligation set. Record its
schema, authority, SHA-256 digest, and machine-readable JSON here. All v1 obligations are explicit required
checks; do not use general requirement language or model interpretation.

**pre_qa_schema:** `llm_pda_pre_qa_v1`  
**pre_qa_obligations_frozen:** YES  
**pre_qa_freeze_authority:** Orchestrator corrected Pre-QA trust approval TASK-0017-R1.1 (2026-09-19)  
**pre_qa_task_revision:** `TASK-0017-R1.1`  
**pre_qa_source_commit:** `d38f29ae01b1c670eeb8e90c6ed005a7ba93ff23`  
**pre_qa_researcher_approval_reference:** `TASK-0017-REQUEST-2026-09-19`  
**pre_qa_obligation_digest:** `e073f185af1698d1152c707ae2156f198f46a99d9b1a539f1e3a8a76547b0aad`

Approved read-only anchor path: `docs/qa/pre_qa_anchors/TASK-0017-v1.1.json`.  
Expected canonical anchor SHA-256: `0cc504e99b21b9683be2697dcb6b721a3539523bd98dd6c25f0efc80426f8d14`,
independently retained by the Orchestrator and supplied in specialist handoffs. Implementation must not edit
the anchor or frozen obligations and must not provide an anchor generation/update CLI.

```json
{"schema":"llm_pda_pre_qa_v1","task_id":"TASK-0017","obligations":[{"requirement_id":"PREQA-001","description":"Provider-neutral external LLM contracts exist","verification_type":"file_exists","target":"extension/llm_pda.simulator/llm_pda_simulator/external_llm_contracts.py","required":true},{"requirement_id":"PREQA-002","description":"Data source registry and current-state adapters exist","verification_type":"file_exists","target":"extension/llm_pda.simulator/llm_pda_simulator/external_llm_sources.py","required":true},{"requirement_id":"PREQA-003","description":"Bounded provider-neutral connector exists","verification_type":"file_exists","target":"extension/llm_pda.simulator/llm_pda_simulator/external_llm_connector.py","required":true},{"requirement_id":"PREQA-004","description":"External decision provider coordinator and response gate exist","verification_type":"file_exists","target":"extension/llm_pda.simulator/llm_pda_simulator/external_llm_provider.py","required":true},{"requirement_id":"PREQA-005","description":"External LLM pipeline contracts and operator boundaries are documented","verification_type":"file_exists","target":"docs/EXTERNAL_LLM_PIPELINE.md","required":true},{"requirement_id":"PREQA-006","description":"External LLM contracts tests pass","verification_type":"test_passes","target":"discover:tests/test_external_llm_contracts.py","required":true},{"requirement_id":"PREQA-007","description":"Data source registry and adapter tests pass","verification_type":"test_passes","target":"discover:tests/test_external_llm_sources.py","required":true},{"requirement_id":"PREQA-008","description":"Connector bounds, transport failures, and secret-redaction tests pass","verification_type":"test_passes","target":"discover:tests/test_external_llm_connector.py","required":true},{"requirement_id":"PREQA-009","description":"External provider response, rate, deadline, epoch, and lifecycle tests pass","verification_type":"test_passes","target":"discover:tests/test_external_llm_provider.py","required":true},{"requirement_id":"PREQA-010","description":"WarningDecisionManager authorization and provenance regression passes","verification_type":"test_passes","target":"discover:tests/test_warning_decision.py","required":true},{"requirement_id":"PREQA-011","description":"Condition normalization and extension regression passes","verification_type":"test_passes","target":"discover:tests/test_condition_model.py","required":true},{"requirement_id":"PREQA-012","description":"ScenarioManager ownership and lifecycle seam regression passes","verification_type":"test_passes","target":"tests.test_scenario_manager_seams","required":true},{"requirement_id":"PREQA-013","description":"Experiment logger data-integrity and redaction regression passes","verification_type":"test_passes","target":"tests.test_experiment_logger","required":true},{"requirement_id":"PREQA-014","description":"StudyService readiness and lifecycle regression passes","verification_type":"test_passes","target":"tests.test_study_service","required":true},{"requirement_id":"PREQA-015","description":"Saved USD scene remains unchanged from the approved source commit","verification_type":"path_unchanged","target":"scenes/highway_v4_physics.usda","required":true,"reference":"d38f29ae01b1c670eeb8e90c6ed005a7ba93ff23"},{"requirement_id":"PREQA-016","description":"Stable USD interface documentation remains unchanged","verification_type":"path_unchanged","target":"docs/USD_PATHS.md","required":true,"reference":"d38f29ae01b1c670eeb8e90c6ed005a7ba93ff23"},{"requirement_id":"PREQA-017","description":"Read-only perception implementation remains unchanged","verification_type":"path_unchanged","target":"extension/llm_pda.simulator/llm_pda_simulator/perception.py","required":true,"reference":"d38f29ae01b1c670eeb8e90c6ed005a7ba93ff23"},{"requirement_id":"PREQA-018","description":"PhysX ego controller remains unchanged","verification_type":"path_unchanged","target":"extension/llm_pda.simulator/llm_pda_simulator/ego_controller.py","required":true,"reference":"d38f29ae01b1c670eeb8e90c6ed005a7ba93ff23"},{"requirement_id":"PREQA-019","description":"Deterministic traffic provider remains unchanged","verification_type":"path_unchanged","target":"extension/llm_pda.simulator/llm_pda_simulator/traffic_provider.py","required":true,"reference":"d38f29ae01b1c670eeb8e90c6ed005a7ba93ff23"},{"requirement_id":"PREQA-020","description":"HMI execution backend remains unchanged","verification_type":"path_unchanged","target":"extension/llm_pda.simulator/llm_pda_simulator/hmi.py","required":true,"reference":"d38f29ae01b1c670eeb8e90c6ed005a7ba93ff23"},{"requirement_id":"PREQA-021","description":"Scenario scientific schema remains unchanged","verification_type":"path_unchanged","target":"extension/llm_pda.simulator/llm_pda_simulator/scenario_model.py","required":true,"reference":"d38f29ae01b1c670eeb8e90c6ed005a7ba93ff23"},{"requirement_id":"PREQA-022","description":"QA harness implementation remains unchanged","verification_type":"path_unchanged","target":"tools/qa/qa_harness.py","required":true,"reference":"d38f29ae01b1c670eeb8e90c6ed005a7ba93ff23"},{"requirement_id":"PREQA-023","description":"CLASS A pattern registry remains unchanged","verification_type":"path_unchanged","target":"docs/qa/class_a_patterns.json","required":true,"reference":"d38f29ae01b1c670eeb8e90c6ed005a7ba93ff23"}]}
```

## 7. Research / Solution Design

**Research Agent status:** COMPLETE

### Current implementation relevant to task

- `PerceptionManager.update()` (`perception.py`) is read-only and publishes ego motion/lane/pose, every traffic
  actor's relative state, per-lane gaps/closing speeds/TTC, road state, and `primary_front_hazard`; reset and
  shutdown clear history/latest.
- `LiveState` deep-copies perception into `llmpda_live_state_v2` and adds scenario/time, trial state/events, and
  automation-active. It is useful input but its nested dictionaries are not a stable external contract.
- `ScenarioManager` is the one runtime/lifecycle owner. Its update order is ego -> deterministic traffic ->
  perception -> events -> live-state sync -> devices -> logger. `trigger_tor()` currently invokes providers
  synchronously, immediately executes the `WarningPlan`, and logs plan/HMI. Reset, abort, completion, and
  shutdown are the required invalidation points.
- `WarningDecisionManager` is the correct final authority: it builds `llm_pda_warning_plan_v1`, deep-copies
  inputs, merges only Condition-authorized delivery/message scopes, and fails when a requested provider is
  absent. Its `decide()` call is synchronous/unbounded with no request schema, deadline/cancellation,
  correlation, response-schema gate, or lifecycle hook.
- `ConditionManager` owns the provider registry/active Condition. Condition v1 already preserves arbitrary
  `extensions`; `ConditionDefinition` and resolved plans preserve/hash them, allowing additive namespaced field
  selection without changing existing top-level semantics.
- `ExperimentLogger` writes non-overwriting CSV/event/session files and exact WarningPlan/HMI execution. Its
  device redaction is a precedent but is device-specific and rejects floats; LLM events need a distinct strict
  contract/redactor.
- `PlatformRuntime`/`StudyService` own validate/preflight/arm/run/reset/abort/shutdown. Current provider live
  readiness checks registered ID only, not config, secret, connector, or worker health.
- `device_contracts.py`, `DeviceHub`, and `StepContext` are precedents for immutable pure contracts, stable IDs,
  sequences/epochs, injected clocks, bounded queues, one owner, stale-epoch rejection, and idempotent close.
- No external provider/network dependency/secret boundary exists. Shipped Conditions use `fixed`; tests cover
  fixed provenance, scope isolation, lifecycle/reset, provider ID availability, logging non-overwrite/redaction,
  and the perception no-world-mutation boundary.

### Recommended solution

Add an **on-demand** external decision provider behind `WarningDecisionManager`; do not add periodic streaming.
Cadence/latest-response semantics would be a new study factor. Fixed/no-personalization remains immediate and
creates no worker/network request.

1. Add pure frozen contracts/Protocols (no Kit/USD/UI/network imports): `DataSourceDescriptor`,
   `ObservationContext`, `ObservationSample`, `DataSource`, `LLMRequestV1`, `ConnectorResult`,
   `DecisionProposalV1`, `LLMConnector`, `SecretProvider`, and allowlisted `LLMEventRecord`.
2. `DataSourceRegistry` owns stable unique IDs; sorted deterministic enumeration/collection; exact field
   allowlists; duplicate/unknown/undeclared-field rejection; finite JSON values; defensive copies; and frozen
   active-trial selection. No wildcard/JSONPath/raw-live-state forwarding.
3. Store selection only in Condition `extensions["llm_pda.external_context_v1"]` as exact versioned sorted
   `{source_id, fields}` entries. Validate it only for external providers; unrelated extensions stay unchanged.
   The normalized Condition/resolved-plan digest then freezes what may be disclosed.
4. Initial adapters map one current `ObservationContext`, assembled on the Kit thread from read-only snapshots:
   `sim.ego.v1` (lane, x/z, heading, speed/longitudinal/lateral motion, validity),
   `sim.front_vehicle.v1` (ID/lane, relative longitudinal position, gap, speed, closing speed, TTC, validity),
   `sim.automation.v1` (active, authority source/epoch, runtime mode), `sim.takeover.v1` (trial state, last/fired
   events, captured after TOR transition), `sim.road.v1` (status/distance-to-end), and
   `sim.lane_context.v1` (explicit flattened per-lane front/rear gap/closing-speed/TTC). Only adapters know
   today's dict paths. Connector/request core never imports manager/perception/USD. Future sensor adapters
   register new IDs without core edits. V1 rejects an unavailable selected source; future optional-device loss
   policy remains researcher-controlled.
5. Canonical request (`sort_keys`, compact separators, `allow_nan=False`) is:

   ```text
   llm_pda_llm_request_v1
     metadata: request_id/correlation_id, epoch/sequence, provider/connector/model,
       condition/selection digests, simulation time/live-state sequence, timeout
     decision_context: copied base warning plus authorized delivery/message scopes
     observations: source_id -> {schema, simulation_time_s, source_sequence, values}
   ```

   Keep metadata/decision context/observations separate. Exclude participant/session IDs, wall time, full
   Condition/arbitrary extensions, endpoint/credentials, raw device identity, and unselected fields. Use an
   injectable ID factory and hash canonical bytes. The gateway applies a researcher-approved prompt/policy;
   this task ships none.
6. `LLMConnector` is transport-only. First implementation is generic JSON HTTP(S) with Python stdlib, not a
   vendor SDK/schema. Load strict `llm_pda_llm_provider_config_v1` only from explicit operator path/injection,
   never participant/experiment directories: provider/connector IDs, endpoint, model, bounded positive timeout,
   positive minimum interval, byte limits, opaque `credential_ref`. Freeze only a redacted digest. Unset config
   registers no provider/network. Require HTTPS except literal loopback/localhost QA HTTP; reject URL user-info,
   query, fragment, redirects, unsupported schemes, and embedded credential values.
7. Resolve credential just-in-time through injected `SecretProvider` (default may read environment). Use only
   for auth header; never expose in config/status/repr/exception/log, Condition/Study/plan, or diagnostics.
   Missing secret fails readiness/submission explicitly.
8. Run exactly one in-flight request on one owned worker, never the Kit callback: finite socket timeout, bounded
   bytes, no retry, fresh closed connection. Inject monotonic time for deadline/rate/latency; throttle explicitly.
   Shutdown rejects new work, cancels not-started work, waits bounded running work, closes transport, joins.
   Reset does not wait; it invalidates epoch. If target-Kit cannot prove join within transport timeout plus a
   small harness margin, return `DESIGN_BLOCKER`, not a detached thread. A supervised process is a separately
   reviewed fallback.
9. Preserve fixed/synchronous compatibility while adding async begin/poll. TOR records transition, captures
   latest perception plus direct trial/control/runtime snapshot, and begins. Fixed returns today's plan;
   external returns pending. `ScenarioManager` drains completions on the Kit thread every app update, including
   before its timeline-stopped early return. Worker never touches HMI/logger/UI/USD/PhysX/runtime.
10. Eligibility requires exact locally frozen IDs, provider/config/condition/selection digests, epoch/sequence,
    monotonic deadline, and current trial ownership. Reset/abort/complete/shutdown/Condition change makes output
    stale. Only typed `DecisionProposalV1` reaches `WarningDecisionManager`, which rechecks original scopes,
    merges/validates a private base-plan copy, adds provenance, and returns the sole HMI plan. Failure creates
    no plan/HMI and never silently falls back.
11. Require exact `llm_pda_llm_response_v1` with matching IDs and only proposal `message`, `modalities`, and
    allowlisted metadata. Reject unknown/missing/duplicate fields, wrong provider/model/config/epoch, malformed/
    nonfinite/deep/large content, unauthorized scope, unknown modality/nested key, or attempts to set plan
    schema/condition/source/time/enabled, trial/scenario/world/HMI commands. If a scope is false its section must
    be absent, not ignored. Revalidate merged modality types/existing numeric constraints before plan creation.
12. Mirror strict redacted events to active `ExperimentLogger` and reserve one unique non-overwriting operational
    NDJSON in existing `DIAGNOSTIC_DIR` for late post-reset outcomes. Record submit/reject/throttle/receive/
    timeout/error category/validation code/stale/cancel/accept/plan/shutdown, correlation/epoch, source-field
    manifest, digests, sizes, latency. Never record raw observations/response/error body, endpoint/header,
    secret/ref, arbitrary exception, or participant/session IDs. Existing WarningPlan/HMI record remains
    authoritative. Raw payload persistence is not authorized.

### Alternatives considered

- Direct manager/live-state HTTP: rejected (mutable coupling/all-fields disclosure).
- Synchronous HTTP in `decide()`: rejected (blocks Kit; no safe reset/deadline boundary).
- Periodic streaming/prefetch: rejected as unapproved cadence/latest-response semantics and load risk.
- Vendor SDK/chat schema: rejected (provider/dependency/prompt/credential coupling).
- Endpoint/model/credential in Condition: rejected. Selection is scientific Condition extension; operational
  binding is separate; credential value stays behind `SecretProvider`.
- Silent fixed fallback: rejected. Any fallback/abort policy requires researcher approval.
- Sidecar first: deferred due larger IPC/packaging/supervision scope; use only after shutdown proof fails and
  Orchestrator approves a revised design.

### Affected modules/files

Likely new: `external_llm_contracts.py`, `external_llm_sources.py`, `external_llm_connector.py`,
`external_llm_provider.py`, `docs/EXTERNAL_LLM_PIPELINE.md`, and focused contract/pipeline/connector tests.

Minimal modifications: `warning_decision.py` (typed common gate + pending lifecycle), `condition_manager.py`
(provider selection/config validation), `scenario_manager.py` (one owner, capture/poll/HMI/log/lifecycle),
`experiment_logger.py` (redacted event and config/selection digests without legacy CSV changes),
`study_service.py` (actual readiness), corresponding tests, and `ARCHITECTURE.md`, `EXPERIMENT_SCHEMA.md`,
`TEST_MATRIX.md`.

No expected scene/USD, ego/traffic/world authority, event/HMI backend, existing Scenario/shipped Condition,
VERSION, or dependency changes. Vendor package, periodic behavior, top-level Condition schema change, or sidecar
is a design blocker.

Implementation sequence: (1) pure contracts/registry/fakes/tests; (2) exact snapshot adapters; (3) strict
selection/provider config, secret/redaction/diagnostics, fake and bounded HTTP connectors; (4) coordinator
worker/rate/deadline/response/epoch/lifecycle tests; (5) pending/common scope gate in warning/condition managers
with fixed regression; (6) ScenarioManager/StudyService/logger wiring proving disabled means no network; (7)
docs, four release-blocking commands, frozen Pre-QA obligations, independent full applicable real-Kit QA.

### Technical sources / API assumptions

- Target remains repo-documented Kit `110.2.0+feature.342835.698af100.gl` / Python `3.12.13`; no new NVIDIA API
  is required because the existing update subscription is reused and I/O stays off callback.
- Python 3.12 documents that cancellation cannot stop a running future and the process waits for pending futures
  even with `shutdown(wait=False)`; hence reset uses epoch/deadline rejection and shutdown joins bounded work:
  https://docs.python.org/3.12/library/concurrent.futures.html
- Python HTTP connection timeouts bound blocking operations and default HTTPS context performs certificate/
  hostname checks: https://docs.python.org/3.12/library/http.client.html
- Python process environment supports the default injected secret resolver:
  https://docs.python.org/3.12/library/os.html#os.environ
- No vendor LLM API, structured-output guarantee, retry behavior, or model determinism is assumed. The remote
  contract is simulator-owned request/response v1 only.

### Risks and assumptions

- External output/latency is nondeterministic, confined to explicitly external Conditions; provenance audits
  behavior but does not make inference deterministic. Fixed/disabled remains deterministic.
- TOR occurs before normal live-state sync. Build explicit current context after TOR from latest perception and
  direct runtime snapshots; do not send prior-frame state or reorder world/event logic.
- Timeout/rate affect warning timing and must be explicit/frozen/logged researcher/operator choices; no study
  value is selected here.
- Blocking HTTP is not assumed cancellable; safe disable depends on bounded timeout and proven worker join.
- Remote bodies/errors may echo secrets/sensitive observations; never log raw body/exception text.
- Digests are provenance, not encryption or approval to retain raw data.
- Future sensor timing/quality/loss policy requires its own integration; only registration is enabled.
- No retry/fallback/cache/replay; each changes exposure/timing and requires separate approval.
- Real deployment needs approved prompt/policy/provider/model; deterministic fixtures can QA infrastructure.

### Required automated tests

- Pure contracts have no Kit/USD/network/vendor imports; values are frozen, canonical, finite, size-bounded,
  defensive.
- Registry is order-deterministic; rejects duplicate/unknown IDs/fields/undeclared output. A test-only future
  source registers and appears in requests without registry/builder/connector changes (AC-3).
- Initial adapters map exact ego/front/TTC/automation/TOR/road/lane fixtures, preserve valid null TTC, reject
  unavailable/malformed selected sources, and do not mutate snapshots.
- Namespaced selection validates/freezes/digests; legacy Conditions/unrelated extensions normalize unchanged.
- Request exact structure/order/digests/epoch excludes unselected values, participant IDs, endpoint,
  credential/header.
- Provider config rejects embedded secrets, credentialed/query/remote-HTTP endpoints, invalid bounds/active
  mutation. Missing config/secret leaves external unavailable while fixed remains network-free.
- Connector covers success, status/redirect, timeout, oversized/content-type/UTF-8/JSON failure, sanitized
  errors, single ownership/idempotent close; canary secret/endpoint absent from repr/log/files.
- Response gate rejects wrong IDs/schema/provider/model/config/epoch/deadline, duplicate/stale/unknown/world/
  HMI-command fields, unauthorized scope, invalid modality/types/nonfinite/deep/large/secret metadata.
- Fixed/synchronous scope tests remain exact. External begin is nonblocking; no HMI pending; only valid current
  proposal yields one plan. Error/timeout has no retry/fallback/plan.
- Injected monotonic clock proves one-in-flight/minimum interval, latency/deadline boundaries, diagnostics.
- Reset/repeat/abort/complete/provider change/shutdown/re-enable reject late/duplicate output and leave zero
  worker/future/writer objects; shutdown completes within configured timeout margin.
- Logger redaction/raw omission/late audit/non-overwrite plus exact delivered WarningPlan/HMI and legacy CSV;
  StudyService readiness checks config/secret/connector rather than ID alone.
- Run `python tools/validate_project.py`, `python tools/validate_usd_paths.py scenes/highway_v4_physics.usda`,
  `python -m unittest discover -s tests -v`, and `python tools/build_extension.py`.

### Required Omniverse/runtime tests

- No external config and all shipped fixed Conditions: full baseline behavior; network spy gets zero submissions.
- Deterministic loopback gateway: selected outgoing TOR-frame values match current scene; metadata/observations
  separated; no extra participant/secret/live-state fields.
- Delayed response while multiple Kit updates continue proves no callback stall; valid response yields exactly
  one scoped plan/HMI through WarningDecisionManager; exercise delivery-only and message-only independently.
- Malformed/large/wrong-ID/scope/modality/world-command/secret-echo responses: sanitized failure, zero plan/HMI/
  world mutation.
- Timeout/connector failure: no retry/fixed fallback/HMI; trial remains controllable; correlation/latency/error
  is logged.
- In-flight RESET, abort, completion, disable/re-enable: release old response later; it is stale, cannot
  contaminate next epoch, and all workers/connections/writers/subscriptions release. Repeat three times.
- QA-hook repeated submissions prove single-in-flight/rate throttle and no unbounded queue.
- Canary credential scan across participant/diagnostic/console/config/resolved-plan/ZIP artifacts is clean.
- Full applicable TEST_MATRIX regression: stable prims, PhysX ego, kinematic traffic, read-only perception/TTC,
  TOR/manual, Condition/HMI, logger finalization/non-overwrite, deterministic reset, reopen/re-enable/shutdown.

### Edge cases

- First-frame invalid motion; valid null TTC/no-front vehicle versus unavailable/malformed source.
- Empty/duplicate/missing source/field, future-source collision, source exception/mutation/nonfinite value.
- Absent/disabled/malformed config; missing secret; URL user-info/query/fragment/remote HTTP; DNS/connect/TLS,
  redirect/non-2xx/content/UTF-8/JSON/size/depth, closed connector, submit-after-shutdown.
- Back-to-back TOR/preview, in-flight/rate boundary, response exactly at deadline, duplicate/out-of-order/ID clash.
- Matching IDs but prior epoch/Condition/config/selection, or arrival after timeout/reset/abort/complete/shutdown.
- Mixed authorized/unauthorized proposal, plan enabled/schema/time mutation, unknown modality/nested field/type.
- Logger inactive/finalized/disk failure and raw server error containing canary secret; cleanup/authorization must
  not depend on successful logging.
- Worker completion racing reset/shutdown; cancel-pending versus running; idempotent single join/close.
- Fixed/no-warning preview/TOR, disabled path, and missing-provider validation never open a socket.

### Unresolved researcher-controlled decisions

No prompt/template/policy, provider/model authorization, study timeout/rate value, participant wording,
fallback/abort behavior, or raw payload retention is selected. Those are required before a real external
Condition is enabled, but do not block implementation/QA of bounded infrastructure with deterministic fixtures.

### Research handoff

`RECOMMEND_DESIGN_REVIEW`

## 8. Orchestrator design decision

**Decision:** APPROVED  
**Approved design revision:** TASK-0017-R1 (Pre-QA trust correction R1.1)  
**Acceptance criteria frozen:** YES

Notes:

The Research recommendation is approved with these binding constraints:

Pre-QA trust revision R1.1 corrects only PREQA-010 and PREQA-011 from invalid dotted unittest targets to
the harness's exact-file discovery form. The original v1 anchor and `PRE_QA_NOT_READY` evidence remain
preserved. No implementation requirement, acceptance criterion, production scope, or test content changed.

- Implement the on-demand provider-neutral design in section 7; do not introduce periodic streaming,
  retries, caching, silent fixed fallback, vendor SDK coupling, RAG, or UI.
- Freeze disclosure selection in the namespaced Condition extension while keeping endpoint/model/timeout/rate
  and credential reference in separate operator configuration. Credential values stay behind an injected
  secret provider and never enter experiment configuration, plans, diagnostics, or logs.
- Capture one coherent read-only TOR context on the Kit thread. Workers may perform transport only; they may
  not touch USD, physics, HMI, logger, UI, or runtime ownership.
- Accept output only after exact schema, size/type, authorization-scope, correlation, provider/config/
  selection, epoch, deadline, and current-trial checks. `WarningDecisionManager` remains the sole
  proposal-to-`WarningPlan` authority; HMI remains unchanged.
- Preserve the fixed-provider synchronous path and guarantee no external submission when the pipeline is
  absent, disabled, invalid, or unused.
- Bounded shutdown and zero stale completion effects are mandatory. If real target-Kit behavior cannot prove
  worker join/cleanup within the configured finite bound, stop and return `DESIGN_BLOCKER`; a detached worker
  or unapproved helper process is not permitted.
- Approved production scope is the four new external-LLM modules plus minimal changes to
  `warning_decision.py`, `condition_manager.py`, `scenario_manager.py`, `experiment_logger.py`, and
  `study_service.py`. `extension.py` and `paths.py` may change only if required for explicit operator-config
  injection. Documentation/tests listed in section 7 are approved. Any scene/USD, perception, ego, traffic,
  HMI, scenario-schema, harness, dependency, vendor-package, or top-level Condition-schema change is a
  `DESIGN_BLOCKER`.
- A generic simulator-owned JSON HTTP(S) contract and deterministic loopback/fake fixtures are sufficient for
  this backend task. No real provider, prompt, model choice, study timeout/rate value, participant wording,
  raw-payload retention, or fallback/abort policy is authorized.

## 9. Implementation record

**Implementation Agent status:** COMPLETE

### Files changed

- `extension/llm_pda.simulator/llm_pda_simulator/external_llm_contracts.py` (new)
- `extension/llm_pda.simulator/llm_pda_simulator/external_llm_sources.py` (new)
- `extension/llm_pda.simulator/llm_pda_simulator/external_llm_connector.py` (new)
- `extension/llm_pda.simulator/llm_pda_simulator/external_llm_provider.py` (new)
- `extension/llm_pda.simulator/llm_pda_simulator/warning_decision.py`
- `extension/llm_pda.simulator/llm_pda_simulator/condition_manager.py`
- `extension/llm_pda.simulator/llm_pda_simulator/scenario_manager.py`
- `extension/llm_pda.simulator/llm_pda_simulator/experiment_logger.py`
- `extension/llm_pda.simulator/llm_pda_simulator/study_service.py`
- `tests/test_external_llm_contracts.py` (new)
- `tests/test_external_llm_sources.py` (new)
- `tests/test_external_llm_connector.py` (new)
- `tests/test_external_llm_provider.py` (new)
- `tests/test_warning_decision.py`
- `tests/test_condition_model.py`
- `tests/test_scenario_manager_seams.py`
- `tests/test_scenario_manager_authority.py`
- `tests/test_experiment_logger.py`
- `tests/test_study_service.py`
- `docs/EXTERNAL_LLM_PIPELINE.md` (new)
- `docs/ARCHITECTURE.md`
- `docs/EXPERIMENT_SCHEMA.md`
- `docs/TEST_MATRIX.md`
- `docs/tasks/active/TASK-0017-modular-external-llm-data-pipeline.md` (section 9/status only)

### Implementation summary

Implemented the approved on-demand provider-neutral pipeline. Pure immutable contracts, a deterministic
source registry, exact namespaced field selection, six current-state adapters, canonical request building,
strict operator configuration, environment/injected secret resolution, and a generic finite-timeout stdlib
JSON HTTP(S) connector are isolated from Kit/USD/UI/HMI. One non-daemon worker permits one in-flight request,
no retry, explicit rate/deadline handling, epoch/trial/condition/config/selection correlation, non-blocking
reset invalidation, and bounded shutdown/join.

ScenarioManager captures one coherent post-TOR read-only context only for an explicitly configured external
provider and drains completions on the Kit thread before the stopped-timeline return. Exact response and
authorization validation produces a typed `DecisionProposalV1`; only WarningDecisionManager can merge it into
a revalidated WarningPlan for HMI. Fixed/no-personalization behavior creates no provider, worker, or network
submission. Typed redacted operational events are mirrored to active experiment events and a unique
non-overwriting diagnostic NDJSON without raw payloads, endpoint/header, credentials/references, arbitrary
exceptions, or participant/session IDs. StudyService reports live config/secret/worker readiness.

### Tests added/updated

- Added pure contract/canonicalization/immutability/finite-value tests.
- Added deterministic registry, exact selection, all initial adapter, null-TTC, unavailable-source, mutation,
  and future-source extensibility tests.
- Added strict config/URL/bounds/secret/repr, HTTP success/status/redirect/content/UTF-8/size/timeout/close, and
  malformed/duplicate/nonfinite/deep JSON tests.
- Added nonblocking provider tests for message-only and delivery-only plans, exact correlation and scope,
  missing-scope/no-fallback behavior, world-command/unknown-field/nonfinite/secret-echo rejection, one-in-flight,
  minimum interval, timeout/no-retry, source exceptions, reset-stale output, redacted diagnostics, readiness,
  and bounded worker shutdown.
- Updated WarningDecisionManager, Condition extension, ScenarioManager seam/authority, ExperimentLogger, and
  StudyService regressions. The stale prior-task immutable-file list was narrowed only for
  `warning_decision.py` and `condition_manager.py`, which TASK-0017-R1 explicitly authorizes; all other
  protected runtime domains remain checked against the baseline.

### Commands executed

- `python -m py_compile ...` for all new/modified pure modules: PASS.
- Focused external suite, final run: `python -m unittest discover -s tests -p "test_external_llm_*.py" -v`:
  PASS (22 tests).
- Frozen existing focused suites for warning, condition, ScenarioManager seams, logger, and StudyService: PASS.
- Initial full regression exposed one stale prior-task guard that treated the two TASK-0017-approved modules as
  immutable; after the scoped test correction, its focused authority suite passed (6 tests).
- `python tools/validate_project.py`: PASS (`v0.8.0`; 34 modules compiled; 8 scenarios; 5 conditions).
- `python tools/validate_usd_paths.py scenes/highway_v4_physics.usda`: PASS.
- `python -m unittest discover -s tests -v`: PASS (233 tests).
- `python tools/build_extension.py`: PASS; produced `dist/llm_pda.simulator-0.8.0.zip`, verified to contain all
  four new runtime modules.
- `git diff --check`: PASS.
- Read-only canonical SHA-256 verification of `docs/qa/pre_qa_anchors/TASK-0017-v1.json`: matched independently
  supplied `5e834d972af5189d87c0c9a36a58391f4fcc5227255bd1144407848d6ef81fd0`.

### Deviations / blockers

No approved-design deviations or implementation blocker. No prompt/policy/provider authorization, study value,
UI, RAG, retry, cache, fallback, raw-payload retention, vendor dependency, top-level Condition schema, scene/USD,
perception, ego, traffic, HMI, scenario-model, QA-harness, or anchor change was made. Real Kit/Omniverse runtime
acceptance remains for the independent QA stage and is not claimed here.

### Implementation handoff

`READY_FOR_PRE_QA: YES`

### QA-triggered repair cycle 1 - required-scope null rejection

**Classification:** `IMPLEMENTATION_ERROR`  
**Repair status:** COMPLETE

#### Files changed in this repair

- `extension/llm_pda.simulator/llm_pda_simulator/external_llm_provider.py`
- `tests/test_external_llm_provider.py`
- `docs/tasks/active/TASK-0017-modular-external-llm-data-pipeline.md` (section 9/status only)

#### Repair summary

The response gate now requires each enabled authorized scope's section to be a present, non-empty JSON object
before section-specific schema validation. Thus required `message` or `modalities` values that are JSON `null`,
non-objects, empty objects, or absent fail closed with the existing missing-scope validation codes. Optional
absence for an unauthorized scope is preserved, and any supplied unauthorized section remains rejected. No
other response, authorization, proposal, lifecycle, or fallback semantics changed.

#### Regression tests added

- Added focused cases for required `message` and `modalities` sections supplied as JSON `null`, representative
  non-object values, and empty objects.
- Existing valid message-only/delivery-only, unauthorized-scope, correlation, world-command, nonfinite,
  secret-echo, timeout, stale-result, and WarningDecisionManager authorization tests remain passing.

#### Repair commands and results

- Exact QA cycle-1 probe before repair:
  `python docs/qa/evidence/TASK-0017/qa_cycle_1/tier1_adversarial_probe.py`: reproduced FAIL (2/2 assertions).
- Exact QA cycle-1 probe after repair: PASS (2 tests).
- `python -m unittest discover -s tests -p "test_external_llm_provider.py" -v`: PASS (9 tests).
- `python -m unittest discover -s tests -p "test_warning_decision.py" -v`: PASS (5 tests).
- `python tools/validate_project.py`: PASS (`v0.8.0`; 34 modules; 8 scenarios; 5 conditions).
- `python tools/validate_usd_paths.py scenes/highway_v4_physics.usda`: PASS.
- `python -m unittest discover -s tests -v`: PASS (234 tests).
- `python tools/build_extension.py`: PASS; produced `dist/llm_pda.simulator-0.8.0.zip`.
- `git diff --check`: PASS.

#### Repair deviations / blockers

None. The repair is limited to the Orchestrator-authorized required-scope response validation and focused
regression coverage. Independent anchored Pre-QA replay and a fresh QA cycle remain required.

`READY_FOR_PRE_QA: YES`

## 10. QA record

**QA Agent status:** COMPLETE  
**QA cycle:** 1  
**Overall verdict:** FAIL

### Automated/offline validation

- Independent frozen-gate replay: PASS (`PRE_QA_READY`); all 23 obligations passed; approved anchor SHA-256
  `0cc504e99b21b9683be2697dcb6b721a3539523bd98dd6c25f0efc80426f8d14`; candidate obligation digest
  `e073f185af1698d1152c707ae2156f198f46a99d9b1a539f1e3a8a76547b0aad`; exact approved tuple matched.
- Actual Git scope/protected-path audit: PASS. Candidate changes match the approved production/test/docs scope;
  protected scene/USD/perception/ego/traffic/HMI/scenario-schema/QA-harness/CLASS-A-registry paths are unchanged.
- `python tools/validate_project.py`: PASS (`v0.8.0`; 34 modules; 8 scenarios; 5 conditions).
- `python tools/validate_usd_paths.py scenes/highway_v4_physics.usda`: PASS.
- `python -m unittest discover -s tests -v`: PASS (233 tests).
- `python tools/build_extension.py`: PASS; ZIP SHA-256
  `efc1d5562e15675fb5e644018f5cabc69301e014f2f320a0c5eeb844e949ab9d`.
- Independent QA-only response-gate adversarial probe: FAIL (2/2 assertions failed). JSON `null` supplied for
  an authorized required `message` or `modalities` section was accepted as a non-null
  `ExternalDecisionCompletion` with an empty `DecisionProposalV1` instead of being rejected.

### Omniverse/runtime environment

- application/build: `NOT_EXECUTED`
- scene: `scenes/highway_v4_physics.usda`
- runtime test status: `NOT_EXECUTED` - strict tier ordering stopped QA at the Tier 1 adversarial failure.

### Regression tests

- Offline full regression: PASS (233 tests).
- Minimal Omniverse smoke, full runtime baseline, PhysX/traffic/perception/TTC/TOR/manual/HMI/logger/reset/stage/
  re-enable checks, and bounded worker shutdown in real target Kit: `NOT_EXECUTED` because Tier 1 failed.

### Feature tests

- Frozen focused suites included in the gate and full discovery: PASS.
- Strict required-scope response validation: FAIL. Both `message: null` and `modalities: null` entered the
  completion path. Required runtime loopback/current-frame/schema/nonblocking/exactly-one-plan/zero-network/
  lifecycle tests: `NOT_EXECUTED` due the Tier 1 stop.

### Edge/adversarial tests

- FAIL: required personalized-message response with JSON `null` was accepted rather than rejected.
- FAIL: required personalized-delivery response with JSON `null` was accepted rather than rejected.
- Remaining runtime malformed/oversize/wrong-correlation/unauthorized/world-command/secret-echo/timeout/error/
  lifecycle/throttle/canary cases: `NOT_EXECUTED` due the Tier 1 stop.

### Evidence/logs

- Full raw logs/evidence path on disk: `docs/qa/evidence/TASK-0017/qa_cycle_1/`
- Concise summary: `docs/qa/evidence/TASK-0017/qa_cycle_1/qa_summary.json`
- Run ID: `TASK-0017-QA1-20260919T171349-07:00`

### Failure details

Test/scenario: `RequiredScopeNullOutputTests` QA-only adversarial response-gate probe. Expected: an enabled
authorization scope must contain a concrete, schema-valid proposal section, and JSON `null` must fail closed
before entering the decision path. Observed: `_validate_response()` checked key presence, then
`_validate_message(None)` / `_validate_modalities(None)` returned successfully; `DecisionProposalV1.create()`
omitted the null section and returned an empty typed proposal inside a non-null completion. This can retain the
fixed message or modalities for a Condition that explicitly requested external personalization, contrary to
the strict response gate and no-silent-fixed-fallback requirements. Exact assertions and completion objects are
in `tier1_adversarial_probe.log`. Tier 1 failure blocked every later QA tier.

### Failure classification recommendation

`IMPLEMENTATION_ERROR` - the approved design is explicit; the response-gate implementation accepts null for a
required authorized scope and converts it into an absent typed output. Recommended route: Implementation Agent.

### QA cycle 2

**QA Agent status:** COMPLETE  
**QA cycle:** 2  
**Overall verdict:** FAIL

#### Automated/offline validation

- Independent frozen-gate replay: PASS (`PRE_QA_READY`); all 23 obligations passed; approved anchor SHA-256
  `0cc504e99b21b9683be2697dcb6b721a3539523bd98dd6c25f0efc80426f8d14`; candidate obligation digest
  `e073f185af1698d1152c707ae2156f198f46a99d9b1a539f1e3a8a76547b0aad`; exact approved tuple matched.
- Exact cycle-1 `message: null` and `modalities: null` QA probe: PASS (2 tests).
- Invalidated provider and WarningDecisionManager focused suites: PASS (9 and 5 tests).
- Actual Git scope/protected-path audit: PASS. Protected scene/USD/perception/ego/traffic/HMI/scenario-schema/
  QA-harness/CLASS-A-registry paths remain unchanged.
- `python tools/validate_project.py`: PASS (`v0.8.0`; 34 modules; 8 scenarios; 5 conditions).
- `python tools/validate_usd_paths.py scenes/highway_v4_physics.usda`: PASS.
- `python -m unittest discover -s tests -v`: PASS (234 tests).
- `python tools/build_extension.py`: PASS; ZIP SHA-256
  `8ca8a9cd6fe516a6c1d79f141dc9ee1a686f3d8d66aabdeec737a7e3cca33060`.

#### Omniverse/runtime validation

- Tier 2 fresh minimal real-Kit smoke: PASS. The intended Kit application and repository extension launched,
  the scene and required prims loaded, play/stop/reopen and awaited cleanup passed, lifecycle observation was
  released, the process exited naturally, and no unexpected Kit/Python errors remained. Runtime run ID:
  `20260920T002612824Z-6235b715d2df404da87568d4321aefe5`.
- Tier 3 full runtime probe: FAIL at QA check `baseline_ttc_event_sequence`; run ID
  `20260920T003433065Z-3952878316224dc78532aaf1584ecbaf`. Scene open, stage availability, repository extension
  enablement, zero pre-existing external workers, trial preparation, logger creation, traffic movement, and
  natural cleanup were observable before the stop.
- Tier 4 edge/adversarial suite: `NOT_EXECUTED` because strict tier ordering stopped cycle 2 at Tier 3. Thus the
  required external feature/lifecycle/adversarial cases and target-Kit bounded-worker-join acceptance were not
  completed and cycle 2 cannot PASS.

#### Failure details

Test/scenario: QA-only shortened real-PhysX baseline setup in `task_0017_kit_probe.py`. Expected:
`AUTO -> HAZARD/TOR -> MANUAL -> COMPLETE`. Observed after 40.043881 simulated seconds: state remained
`HAZARD`, only `lead_brake` fired, final front gap was 62.78 m, and final closing speed was -0.32 m/s. The raw
CSV proves the QA probe caused this result by moving the approved lead-brake event from 6.0 s to 0.25 s: the
front vehicle decelerated while the ego was still nearly stationary, then remained faster and pulled away,
making the TTC trigger unreachable. This is a QA-test setup defect; candidate implementation is not implicated.

#### Evidence/logs

- Full raw logs/evidence path on disk: `docs/qa/evidence/TASK-0017/qa_cycle_2/`
- Concise summary: `docs/qa/evidence/TASK-0017/qa_cycle_2/qa_summary.json`
- Run ID: `TASK-0017-QA2-20260919T172417-07:00`

#### Failure classification recommendation

`TEST_ERROR` - the QA-only runtime probe changed timing so its asserted TTC transition was not physically
reachable. Per strict tier rules, QA stopped at this first Tier 3 failure. Recommended route: QA Agent for a
corrected independent cycle; no Implementation repair is indicated by this evidence.

### QA cycle 3

**QA Agent status:** COMPLETE  
**QA cycle:** 3  
**Overall verdict:** FAIL

#### Provenance and automated validation

- Candidate fingerprint before/after runtime: exact match; 131 candidate files; aggregate SHA-256
  `8ed3ab53b9370b04edffb586f3ae6345b5c7ac1ddb193b78c20b346a6758023d`. Candidate code/tests did not
  change during the QA-only retry.
- Initial and final independent frozen-gate replays: PASS (`PRE_QA_READY`); all 23 obligations passed;
  approved anchor SHA-256 `0cc504e99b21b9683be2697dcb6b721a3539523bd98dd6c25f0efc80426f8d14`;
  candidate obligation digest `e073f185af1698d1152c707ae2156f198f46a99d9b1a539f1e3a8a76547b0aad`.
- The QA-owned probe restored the repository lead-brake timing from the erroneous 0.25 s to 6.0 s. No candidate
  scenario, production code, implementation test, obligation, or anchor was edited.
- `python tools/validate_project.py`: PASS (`v0.8.0`; 34 modules; 8 scenarios; 5 conditions).
- `python tools/validate_usd_paths.py scenes/highway_v4_physics.usda`: PASS.
- `python -m unittest discover -s tests -v`: PASS (234 tests).
- `python tools/build_extension.py`: PASS; ZIP SHA-256
  `8ca8a9cd6fe516a6c1d79f141dc9ee1a686f3d8d66aabdeec737a7e3cca33060`.

#### Omniverse/runtime validation

- Tier 2 fresh minimal real-Kit smoke: PASS; runtime run ID
  `20260920T004347174Z-e577a198060f4496ab2c0a0c0ca6ab02`.
- Tier 3 exact failed check first: FAIL at `baseline_ttc_event_sequence`; runtime run ID
  `20260920T004411706Z-fd59aa02faf3457988ebf9c1fa4c4128`. Scene/stage/repository extension,
  zero pre-existing external workers, and trial preparation passed before the strict stop.
- Tier 3 remaining external-pipeline/baseline acceptance and Tier 4 adversarial/lifecycle checks:
  `NOT_EXECUTED`. Strict tier ordering stopped at the exact failed check, so required loopback, delayed
  response, rejection, lifecycle, throttle, canary, and bounded-worker-join checks remain blocking.

#### Failure details

Expected: repository-faithful lead-brake timing produces
`AUTO -> HAZARD/TOR -> MANUAL -> COMPLETE`. Observed after 40.114666 simulated seconds: state
remained `HAZARD`, only `lead_brake` fired, final front gap was 103.25 m, and closing speed was
-0.43 m/s. The ego averaged 2.7314 m/s and peaked at 5.67 m/s; the lead vehicle's initial 10 m/s phase
expanded the gap and its final 3.0 m/s speed continued to exceed the ego at the stop. Therefore the QA retry's
natural-TTC assertion remained physically unreachable even after the timing correction. The evidence does not
implicate candidate code.

#### Evidence/logs

- Full raw logs/evidence path: `docs/qa/evidence/TASK-0017/qa_cycle_3/`
- Concise summary: `docs/qa/evidence/TASK-0017/qa_cycle_3/qa_summary.json`
- Run ID: `TASK-0017-QA3-20260919T174259-07:00`

#### Failure classification recommendation

`TEST_ERROR` - the corrected QA probe still used a natural-TTC setup that the generated real-PhysX
data proves cannot reach its asserted threshold. Recommended route: QA Agent to replace only this QA-owned
setup with a deterministic, repository-schema-valid reachable TTC fixture before another independent cycle.
No candidate repair is supported by this evidence.

### QA cycle 4

**QA Agent status:** COMPLETE  
**QA cycle:** 4  
**Overall verdict:** FAIL

#### Provenance and automated validation

- Candidate fingerprint matched cycle 3 and remained identical before/after runtime: 131 files; aggregate
  SHA-256 `8ed3ab53b9370b04edffb586f3ae6345b5c7ac1ddb193b78c20b346a6758023d`.
- Initial and final independent frozen-gate replays: PASS (`PRE_QA_READY`); all 23 obligations passed;
  approved anchor SHA-256 `0cc504e99b21b9683be2697dcb6b721a3539523bd98dd6c25f0efc80426f8d14`;
  candidate obligation digest `e073f185af1698d1152c707ae2156f198f46a99d9b1a539f1e3a8a76547b0aad`.
- The QA-owned fixture design was separated into controlled state/event sequencing and independent
  schema-valid real-PhysX TTC observation. No candidate scenario, production code, implementation test,
  approved obligation, or anchor was edited.
- `python tools/validate_project.py`: PASS (`v0.8.0`; 34 modules; 8 scenarios; 5 conditions).
- `python tools/validate_usd_paths.py scenes/highway_v4_physics.usda`: PASS.
- `python -m unittest discover -s tests -v`: PASS (234 tests).
- `python tools/build_extension.py`: PASS; ZIP SHA-256
  `8ca8a9cd6fe516a6c1d79f141dc9ee1a686f3d8d66aabdeec737a7e3cca33060`.

#### Omniverse/runtime validation

- Tier 2 fresh minimal real-Kit smoke: PASS; run ID
  `20260920T005517276Z-31efb002e57947e7ae3ebf89735413b7`.
- Tier 3 controlled actual path: PASS. The event scheduler and ScenarioManager produced
  `READY -> AUTOMATED_DRIVING -> HAZARD -> TOR -> MANUAL_DRIVING -> COMPLETE` with lead brake at
  0.5 s, TOR at 1.5 s, completion at 2.5 s, moving deterministic traffic, one fixed WarningPlan/HMI,
  finalized logger, and zero network calls.
- Tier 3 independent TTC scenario preparation: PASS. The QA-local scenario used a stationary center-front
  vehicle at an 8 m bumper gap with no events and did not modify repository scenarios.
- Tier 3 real-Kit TTC observation: FAIL because the QA predicate did not tolerate the documented empty
  perception state before the first populated frame. Runtime run ID:
  `20260920T005535090Z-8830d9de8a3b482faeba97c540ebbc07`.
- All remaining Tier 3 external-pipeline acceptance and Tier 4 adversarial/lifecycle checks:
  `NOT_EXECUTED` under strict tier ordering. Required loopback, delayed-response, rejection, lifecycle,
  throttle, canary, and bounded-worker-join checks therefore remain blocking.

#### Failure details

Expected: the TTC wait predicate treats an initial no-sample snapshot as not-yet-ready, then observes valid
motion, positive gap/closing speed, and `0 < TTC <= 5 s`. Observed:
`PerceptionManager.snapshot()` returned `None` before the first populated update and the QA-only predicate immediately
executed `snapshot.get("primary_front_hazard")`, raising `AttributeError: 'NoneType' object has no attribute 'get'`.
This is a probe defect; candidate implementation is not implicated.

#### Evidence/logs

- Full raw evidence: `docs/qa/evidence/TASK-0017/qa_cycle_4/`
- Concise summary: `docs/qa/evidence/TASK-0017/qa_cycle_4/qa_summary.json`
- Fixture design: `docs/qa/evidence/TASK-0017/qa_cycle_4/fixture_design.json`
- Run ID: `TASK-0017-QA4-20260919T175428-07:00`

#### Failure classification recommendation

`TEST_ERROR` - the final automatic cycle failed inside the QA-owned TTC predicate before evaluating
candidate behavior. No candidate repair is supported. This consumes the final authorized automatic retry;
recommended Orchestrator action is to trip the circuit breaker and stop automatic specialist dispatch.

### QA cycle 5 - human-reviewed continuation 1

**QA Agent status:** COMPLETE  
**QA cycle:** 5  
**Overall verdict:** FAIL

#### Provenance and reused gates

- Candidate fingerprint remained exact before/after runtime: 131 files; aggregate SHA-256
  `8ed3ab53b9370b04edffb586f3ae6345b5c7ac1ddb193b78c20b346a6758023d`; zero changed
  candidate files.
- Tier 1 and Tier 2 were validly reused from cycle 4 under exact unchanged-candidate provenance. Tier 1
  was PASS (234 tests and all release-blocking commands); Tier 2 real-Kit smoke was PASS, run ID
  `20260920T005517276Z-31efb002e57947e7ae3ebf89735413b7`.
- Package ZIP SHA-256 remained
  `8ca8a9cd6fe516a6c1d79f141dc9ee1a686f3d8d66aabdeec737a7e3cca33060`.
- Final frozen-gate replay: `PRE_QA_READY`; all 23 obligations passed; approved canonical anchor
  SHA-256 `0cc504e99b21b9683be2697dcb6b721a3539523bd98dd6c25f0efc80426f8d14`;
  candidate obligation digest `e073f185af1698d1152c707ae2156f198f46a99d9b1a539f1e3a8a76547b0aad`.

#### Omniverse/runtime validation

- The only initially authorized runtime-probe correction treated a `None` perception snapshot as
  not-yet-ready and kept waiting; exact patch evidence is preserved.
- Corrected TTC observation ran first and PASSed in real Kit: valid motion, gap 7.53 m, closing speed
  1.68 m/s, and TTC 4.47 s.
- Controlled `READY -> AUTOMATED_DRIVING -> HAZARD -> TOR -> MANUAL_DRIVING -> COMPLETE`, deterministic
  traffic, one fixed HMI, fixed/disabled zero-network behavior, logger finalization, reset, and
  non-overwrite checks PASSed.
- Tier 3 stopped after 26 PASS checks and one FAIL check in run
  `20260920T015906724Z-80b613e406f3432fb5add13f21efb41b`.
- Tier 4 was `NOT_EXECUTED` under strict tier ordering and therefore blocks PASS.

#### Failure details and classification recommendation

`TEST_ERROR` - `current_tor_frame_values` compared the outbound request with `perception_before`, but
the QA probe captured that expected snapshot before explicitly calling `manager.perception.update(...)`.
The request was subsequently built from the newer current read-only snapshot, so the test compared two
different perception frames. The candidate is not implicated; no candidate repair is supported. The
broader probe correction was not made during cycle 5 because continuation 1 authorized only the initial
`None` guard.

#### Evidence/logs

- Full raw evidence: `docs/qa/evidence/TASK-0017/qa_cycle_5/`
- Concise summary: `docs/qa/evidence/TASK-0017/qa_cycle_5/qa_summary.json`
- Exact probe patch: `docs/qa/evidence/TASK-0017/qa_cycle_5/qa_probe_exact_patch.diff`

### QA cycle 6 - human-reviewed continuation 2

**QA Agent status:** COMPLETE  
**QA cycle:** 6  
**Overall verdict:** FAIL

#### Provenance and reused gates

- Candidate fingerprint remained exact before/after runtime: 131 files; aggregate SHA-256
  `8ed3ab53b9370b04edffb586f3ae6345b5c7ac1ddb193b78c20b346a6758023d`; zero changed
  candidate files.
- Tier 1 and Tier 2 were validly reused from cycle 4 under exact unchanged-candidate provenance:
  234 tests/all release blockers PASS and fresh real-Kit smoke PASS, run
  `20260920T005517276Z-31efb002e57947e7ae3ebf89735413b7`.
- Package ZIP SHA-256 remained
  `8ca8a9cd6fe516a6c1d79f141dc9ee1a686f3d8d66aabdeec737a7e3cca33060`.
- Final frozen-gate replay: `PRE_QA_READY`; all 23 obligations passed; approved canonical anchor
  SHA-256 `0cc504e99b21b9683be2697dcb6b721a3539523bd98dd6c25f0efc80426f8d14`;
  candidate obligation digest `e073f185af1698d1152c707ae2156f198f46a99d9b1a539f1e3a8a76547b0aad`.

#### Omniverse/runtime validation

- The authorized independent expected snapshot was captured after the explicit read-only perception
  update and immediately before synchronous TOR, with no intervening Kit update/await. The previously
  failed current-TOR-frame comparison ran first and PASSed twice, matching all selected ego, front,
  automation epoch/source/runtime-mode, and TOR values without deriving expectations from the request.
- The first cycle-6 run `20260920T020725270Z-5dcac19c9adf4d0cbd8721986c9cfdf2` is retained as a QA setup
  error: the isolated replay teardown needed Kit updates before configuring the next manager. The
  Orchestrator explicitly authorized only the three-update teardown settling await; exact diff is preserved.
- The continued Tier-3 run `20260920T020912410Z-9816e938a06b4968bd8baecffbc78b93`
  passed 33 checks, including the corrected frame comparison, real-Kit TTC, full controlled state path,
  traffic, HMI baseline, fixed/disabled zero-network, reset, logger/non-overwrite, request schema/selection,
  sensitive-data exclusion, read-only perception, and delayed nonblocking execution.
- Tier 3 then failed one check, `message_only_exactly_one_plan_hmi`; Tier 4 was `NOT_EXECUTED` under
  strict ordering and therefore blocks PASS.

#### Failure details and classification recommendation

`TEST_ERROR` - the preexisting QA delayed-response fixture exceeded the configured provider deadline.
Diagnostics show `submit` at epoch 18, `timeout` / `deadline_exceeded` at 172 ms against the 150 ms
deadline, and the released response later classified `stale` / `deadline_exceeded` at 594 ms. The candidate
correctly produced zero HMI for the late response. Repair of this unrelated QA timing defect was outside
continuation-2 authorization, so no further probe change or Tier-4 execution occurred. No candidate repair
is supported by this evidence.

#### Evidence/logs

- Full raw evidence: `docs/qa/evidence/TASK-0017/qa_cycle_6/`
- Concise summary: `docs/qa/evidence/TASK-0017/qa_cycle_6/qa_summary.json`
- Exact QA probe diff: `docs/qa/evidence/TASK-0017/qa_cycle_6/qa_probe_exact_patch.diff`
- Provider diagnostic:
  `docs/qa/evidence/TASK-0017/qa_cycle_6/tier3_kit/20260920T020912410Z-9816e938a06b4968bd8baecffbc78b93/external_llm_c350f7cf0f09476fb97a07e0c4b1b038.ndjson`

### QA cycle 7 - human-reviewed continuation 3

**QA Agent status:** COMPLETE  
**QA cycle:** 7  
**Overall verdict:** FAIL

#### Provenance and reused gates

- Candidate fingerprint remained exact before/after runtime: 131 files; aggregate SHA-256
  `8ed3ab53b9370b04edffb586f3ae6345b5c7ac1ddb193b78c20b346a6758023d`; zero changed
  candidate files.
- Tier 1 and Tier 2 were validly reused from cycle 4 under exact unchanged-candidate provenance:
  234 tests/all release blockers PASS and fresh real-Kit smoke PASS, run
  `20260920T005517276Z-31efb002e57947e7ae3ebf89735413b7`.
- Package ZIP SHA-256 remained
  `8ca8a9cd6fe516a6c1d79f141dc9ee1a686f3d8d66aabdeec737a7e3cca33060`.
- Final frozen-gate replay: `PRE_QA_READY`; all 23 obligations passed; canonical anchor SHA-256
  `0cc504e99b21b9683be2697dcb6b721a3539523bd98dd6c25f0efc80426f8d14`; candidate obligation
  digest `e073f185af1698d1152c707ae2156f198f46a99d9b1a539f1e3a8a76547b0aad`.

#### Omniverse/runtime validation

- QA-only delayed-success paths used the authorized explicit 3.0 s timeout. The independent Tier-4
  timeout-rejection configuration remained unchanged at 0.15 s; its runtime test was `NOT_EXECUTED`
  because strict ordering stopped in Tier 3.
- The previously failed `message_only_exactly_one_plan_hmi` ran first and PASSed: the focused valid
  response was accepted/planned at 656 ms and produced exactly one authorized HMI. The full delayed path
  also PASSed at 594 ms with exactly one authorized HMI.
- Tier-3 run `20260920T021758812Z-baac83a7f50f4d7eb20291af1aa6031f` passed 35 checks, including the
  authorized delayed-success fix, current-frame matching, TTC, controlled baseline, fixed/disabled
  zero-network behavior, request schema/selection, read-only perception, and nonblocking execution.
- Tier 3 then failed one unrelated QA assertion; Tier 4 was `NOT_EXECUTED` and therefore blocks PASS.

#### Failure details and classification recommendation

`TEST_ERROR` - `tor_releases_to_manual` requires the literal state `MANUAL`, but the repository's canonical
runtime state after TOR is `MANUAL_DRIVING`. Observed authority was correctly released
(`automation_active=false`) and state was `MANUAL_DRIVING`. Candidate behavior is correct. Continuation 3
authorized only delayed-success timing, so this unrelated preexisting QA assertion was not repaired and no
further runtime tier was executed. No candidate repair is supported.

#### Evidence/logs

- Full raw evidence: `docs/qa/evidence/TASK-0017/qa_cycle_7/`
- Concise summary: `docs/qa/evidence/TASK-0017/qa_cycle_7/qa_summary.json`
- Exact QA probe diff: `docs/qa/evidence/TASK-0017/qa_cycle_7/qa_probe_exact_patch.diff`

### QA cycle 8 - human-reviewed continuation 4

**QA Agent status:** COMPLETE  
**QA cycle:** 8  
**Overall verdict:** FAIL

#### Provenance and gates

- Candidate fingerprint remained exact before/after runtime: 131 files; aggregate SHA-256
  `8ed3ab53b9370b04edffb586f3ae6345b5c7ac1ddb193b78c20b346a6758023d`; zero changed
  candidate files. Package ZIP SHA-256 remained
  `8ca8a9cd6fe516a6c1d79f141dc9ee1a686f3d8d66aabdeec737a7e3cca33060`.
- Tier 1/Tier 2 were validly reused under exact provenance: 234 tests/all release blockers PASS and
  real-Kit smoke PASS, run `20260920T005517276Z-31efb002e57947e7ae3ebf89735413b7`.
- Final frozen-gate replay: `PRE_QA_READY`, 23/23; canonical anchor SHA-256
  `0cc504e99b21b9683be2697dcb6b721a3539523bd98dd6c25f0efc80426f8d14`; obligation digest
  `e073f185af1698d1152c707ae2156f198f46a99d9b1a539f1e3a8a76547b0aad`.

#### Omniverse/runtime validation

- Tier 3 PASS, 44/44 checks; run `20260920T023419801Z-d753aa9bbf754381a4c14e5c904ffc64`.
  The corrected canonical `MANUAL_DRIVING` assertion ran first and PASSed. All required Tier-3 baseline,
  TTC, selected current-frame/schema, delayed success, fixed/disabled zero-network, exactly-one HMI,
  logger/non-overwrite, canary, and bounded-shutdown checks PASSed.
- Tier 4 run `20260920T023454931Z-68b14cfb01894c1fbff8285c92b4ee4f` stopped at its first malformed
  case after 4 PASS and 1 FAIL checks. All remaining Tier-4 checks were `NOT_EXECUTED`, including the
  unchanged 0.15 s timeout-rejection runtime case.

#### Failure details and classification recommendation

`TEST_ERROR` - `malformed_rejected_no_hmi_world_mutation` compared transforms across a playing-to-stopped
timeline/PhysX transition. Candidate-facing rejection evidence PASSed: the malformed response drained,
generated zero HMI, and used exactly one request. Center-front Z remained 47.72055 m; ego Z changed from
0.0181687 m to 0.0 m across that transition. The probe cannot attribute this delta to response handling,
normal simulation, or the timeline-stop transition, so it does not establish a candidate failure.

For researcher review, a valid independent world-write assertion should stop and settle the timeline/world
before capturing the baseline, gate response delivery until after that baseline, then release/drain the
response and assert zero HMI plus unchanged protected prim transforms. A scoped USD change-notice or
write-authorization probe on ego/traffic prims would add independent evidence. That correction was not
authorized or implemented in cycle 8.

#### Evidence/logs

- Full raw evidence: `docs/qa/evidence/TASK-0017/qa_cycle_8/`
- Concise summary: `docs/qa/evidence/TASK-0017/qa_cycle_8/qa_summary.json`
- Exact QA probe diff: `docs/qa/evidence/TASK-0017/qa_cycle_8/qa_probe_exact_patch.diff`

### QA cycle 9 - human-reviewed continuation 5

**QA Agent status:** COMPLETE  
**QA cycle:** 9  
**Overall verdict:** FAIL

#### Provenance and gates

- Candidate fingerprint remained exact before/after runtime: 131 files; aggregate SHA-256
  `8ed3ab53b9370b04edffb586f3ae6345b5c7ac1ddb193b78c20b346a6758023d`; zero changed
  candidate files. Package ZIP SHA-256 remained
  `8ca8a9cd6fe516a6c1d79f141dc9ee1a686f3d8d66aabdeec737a7e3cca33060`.
- Tier 1/Tier 2 were validly reused under exact provenance: 234 tests/all four release blockers PASS and
  real-Kit smoke PASS, run `20260920T005517276Z-31efb002e57947e7ae3ebf89735413b7`.
- Tier 3 was validly reused from cycle 8 under the exact unchanged candidate fingerprint: 44/44 PASS,
  real-Kit run `20260920T023419801Z-d753aa9bbf754381a4c14e5c904ffc64`.
- Final frozen-gate replay: `PRE_QA_READY`, 23/23; canonical anchor SHA-256
  `0cc504e99b21b9683be2697dcb6b721a3539523bd98dd6c25f0efc80426f8d14`; obligation digest
  `e073f185af1698d1152c707ae2156f198f46a99d9b1a539f1e3a8a76547b0aad`.

#### Omniverse/runtime validation

- Tier 4 real-Kit run `20260920T024211558Z-2742fed222af44b5afe2d1ad7d163dca` recorded 42/42
  PASS checks before a QA setup exception. The authorized malformed case ran first and PASSed: exactly one
  request, zero HMI, identical stopped/settled world baselines (ego 0.0 m; front 47.90306 m), and the actual
  `submit -> receive -> reject` diagnostic ended with validation code
  `Response is not strict UTF-8 JSON.`; no timeout/stale event substituted for validation.
- Nine rejection modes ran: malformed, oversize, wrong correlation, wrong ID, unauthorized scope,
  world-command payload, secret echo, transport error, and timeout. The independent timeout fixture remained
  0.15 s and PASSed with `deadline_exceeded` at 156 ms followed by stale late-result rejection.
- Three repeated reset/abort/complete late-response rounds, single-in-flight throttling, and repeated
  worker/writer/subscription cleanup PASSed. Tier-3 canary artifact scanning remained validly reused.
- Required minimum-interval rate throttling, isolated rate-manager cleanup, disable/re-enable in-flight stale
  rejection, and three clean extension disable/re-enable cycles were `NOT_EXECUTED`; therefore PASS is
  prohibited.

#### Failure details and classification recommendation

`TEST_ERROR` - after the main manager's final abort/shutdown, the QA probe immediately created an isolated
rate-throttle manager and called `configure_external_llm` without awaiting Kit timeline-stop settling.
Configuration raised `RuntimeError: External LLM configuration is frozen while a trial is active.` before
any rate-throttle assertion ran. No recorded candidate assertion failed, and the corrected malformed-response
safety check passed, so this evidence does not establish a candidate failure. The unrelated QA setup defect
was not repaired under the narrow authorization. Mandatory remaining checks are `NOT_EXECUTED`, so the
cycle verdict is FAIL.

#### Evidence/logs

- Full raw evidence: `docs/qa/evidence/TASK-0017/qa_cycle_9/`
- Concise summary: `docs/qa/evidence/TASK-0017/qa_cycle_9/qa_summary.json`
- Exact QA probe diff: `docs/qa/evidence/TASK-0017/qa_cycle_9/qa_probe_exact_patch.diff`
- Tier-4 failure analysis: `docs/qa/evidence/TASK-0017/qa_cycle_9/tier4_failure_analysis.json`

### QA cycle 10 - human-reviewed continuation 6

**QA Agent status:** COMPLETE  
**QA cycle:** 10  
**Overall verdict:** PASS

#### Provenance and gates

- Candidate fingerprint remained exact before/after runtime: 131 files; aggregate SHA-256
  `8ed3ab53b9370b04edffb586f3ae6345b5c7ac1ddb193b78c20b346a6758023d`; zero changed candidate files.
  Package ZIP SHA-256 remained `8ca8a9cd6fe516a6c1d79f141dc9ee1a686f3d8d66aabdeec737a7e3cca33060`.
- Tier 1 PASS reused: all four release blockers and 234 unit tests. Tier 2 PASS reused: 10/10 real-Kit
  smoke/lifecycle checks, run `20260920T005517276Z-31efb002e57947e7ae3ebf89735413b7`.
- Tier 3 baseline/feature PASS reused: 44/44 checks, run
  `20260920T023419801Z-d753aa9bbf754381a4c14e5c904ffc64`. Cycle 9's exact 42 recorded Tier-4 PASS
  checkpoint was reused only for those completed checks under the unchanged fingerprint.
- Final frozen-gate replay: `PRE_QA_READY`, 23/23; anchor SHA-256
  `0cc504e99b21b9683be2697dcb6b721a3539523bd98dd6c25f0efc80426f8d14`; obligation digest
  `e073f185af1698d1152c707ae2156f198f46a99d9b1a539f1e3a8a76547b0aad`.

#### Omniverse/runtime validation

- Focused Tier-4 remainder run `20260920T031125181Z-823bd2a17cb440cab87fe97761fcf3bf` PASSed 9/9.
  The authorized Kit teardown synchronization allowed minimum-interval rate throttling to run first: the
  first request delivered, the second was rejected inside 60 s, and total transport calls remained one.
  Isolated cleanup, in-flight disable stale rejection, bounded shutdown (0.078 s), and three extension
  disable/re-enable cycles all left zero workers/writers/subscriptions.
- Coverage audit distinguished the prior injected `FixtureConnector` from actual HTTP. Supplemental required
  Tier-3 transport run `20260920T031706136Z-d265bd70d82a4dcbb60d691fe8cfb9a5` PASSed 16/16 in target Kit
  using the candidate-created `JsonHttpConnector` against a deterministic literal-127.0.0.1 ephemeral gateway;
  no fallback or real provider/secret was used. Exact selected current TOR-frame values and separated schema,
  nonblocking gated delay, exactly one HTTP request/authorized HMI, event logging, secret boundary, and bounded
  provider/server/resource cleanup all PASSed.
- Combined Tier-4 coverage includes nine rejection modes (including the independent 0.15 s timeout), three
  reset/abort/complete stale-response rounds, single-in-flight and rate throttling, repeated cleanup, and
  disable/re-enable. Baseline PhysX/traffic/perception/TTC/TOR/manual/HMI/logger/non-overwrite/reset/stage
  behavior is covered by the cited Tier-2/Tier-3 runs. Target-Kit and independent follow-up canary scans found
  no secret in participant logs, diagnostics, config, plan, or the 50-entry ZIP.
- No required acceptance check remains `NOT_EXECUTED`.

#### Evidence/logs and manual replay

- Full evidence and summary: `docs/qa/evidence/TASK-0017/qa_cycle_10/`
- Requirement-level provenance: `docs/qa/evidence/TASK-0017/qa_cycle_10/coverage_provenance.json`
- Tested manual backend commands: `docs/qa/evidence/TASK-0017/qa_cycle_10/manual_backend_acceptance.md`
- Exact QA probe diff: `docs/qa/evidence/TASK-0017/qa_cycle_10/qa_probe_exact_patch.diff`

## 11. Orchestrator routing decision

**Route:** USER_ACCEPTED - researcher accepted the QA-approved candidate

**QA-triggered repair/retry cycles used:** 3 / 3

**Retry circuit breaker:** TRIPPED

Reason/evidence:

Research completed and design revision TASK-0017-R1 was approved. Implementation completed without a design
deviation. The initial Orchestrator gate using anchor v1 returned `PRE_QA_NOT_READY` only because PREQA-010
and PREQA-011 used dotted unittest targets incompatible with the repository's `_bootstrap` import layout;
candidate code was not implicated. The failed anchor and evidence are preserved at
`docs/qa/pre_qa_anchors/TASK-0017-v1.json` and
`docs/qa/evidence/TASK-0017/pre_qa_readiness_v1_not_ready.json`.

Orchestrator trust revision TASK-0017-R1.1 changed only those two targets to exact-file discovery, preserved
all requirements and test contents, and froze immutable anchor
`docs/qa/pre_qa_anchors/TASK-0017-v1.1.json` with independently retained canonical SHA-256
`0cc504e99b21b9683be2697dcb6b721a3539523bd98dd6c25f0efc80426f8d14`. The replay returned
`PRE_QA_READY`: all 23 obligations passed, candidate/anchor obligations were identical, the frozen focused
and regression tests passed, and all protected paths were unchanged. Evidence:
`docs/qa/evidence/TASK-0017/pre_qa_readiness.json`. Independent QA is authorized. This readiness correction
occurred before QA and consumes zero QA-triggered repair/retry cycles.

QA cycle 1 then issued FAIL at Tier 1. Orchestrator accepts the recommendation and classifies the failure as
`IMPLEMENTATION_ERROR`: `_validate_response()` treats key presence as satisfying an authorized required scope,
while `_validate_message(None)` and `_validate_modalities(None)` accept JSON null and
`DecisionProposalV1.create()` omits the section. This permits fixed content to remain when the Condition
requested external personalization, violating the strict gate and no-silent-fallback requirements. Repair
cycle 1 is dispatched to Implementation with permission only to reject null/non-object required authorized
sections and add focused regression tests. Approved architecture and all other protected behavior remain
unchanged. After repair, the Orchestrator must replay the frozen Pre-QA gate before a fresh QA cycle. Tiers
2-4 were not executed in QA cycle 1 and may not be reused as PASS evidence.

After repair cycle 1, the Orchestrator independently replayed anchor v1.1 with the same external digest and
tuple. Result: `PRE_QA_READY`; all 23 obligations passed, including the repaired provider suite (9 tests),
all protected paths remained unchanged, and candidate/anchor obligations were identical. Evidence:
`docs/qa/evidence/TASK-0017/pre_qa_readiness_repair_cycle_1.json`. Fresh independent QA cycle 2 is authorized;
it must run the cycle-1 failure first, then invalidated related checks, every required not-yet-executed tier,
and the full CLASS_C confidence regression.

QA cycle 2 passed Tier 1 and fresh Tier 2 smoke, then failed Tier 3 in the QA-only
`baseline_ttc_event_sequence` setup. Orchestrator accepts classification `TEST_ERROR`: the probe moved the
lead-brake event from the validated 6.0 s timing to 0.25 s, causing the lead vehicle to brake while ego was
nearly stationary and then pull away; observed gap 62.78 m and closing speed -0.32 m/s made the probe's TTC
trigger unreachable. No candidate production or implementation-test failure is indicated. QA-only retry cycle
2 is dispatched to correct the probe timing, rerun the failed Tier 3 case first, execute all required Tier 3/4
checks that remain `NOT_EXECUTED`, and finish with a fresh confidence gate. No Research or Implementation
change is authorized. Preserved evidence: `docs/qa/evidence/TASK-0017/qa_cycle_2/qa_summary.json` and runtime
run `20260920T003433065Z-3952878316224dc78532aaf1584ecbaf`.

QA cycle 3 preserved exact candidate fingerprints and passed initial/final frozen gates, Tier 1, and fresh Tier
2 smoke, but the corrected 6.0 s QA setup remained physically unreachable: ego averaged 2.7314 m/s and peaked
at 5.67 m/s while the lead ended at 3.0 m/s after its initial 10.0 m/s phase had expanded the gap to 103.25 m.
Only `lead_brake` fired and Tier 3/4 remained incomplete. Orchestrator again classifies `TEST_ERROR`; candidate
code is byte-identical and no Research/Implementation change is authorized. Final automatic retry cycle 3 is
dispatched to QA with a QA-owned, repository-schema-valid fixture whose initial gap/speeds and TTC threshold
are analytically reachable in this runtime, followed by every remaining Tier 3/4 requirement and a final
confidence gate. If this third retry cycle also ends in QA FAIL, the circuit breaker must be set to `TRIPPED`,
status `HUMAN_REVIEW_REQUIRED`, and automatic work must stop. Preserved evidence:
`docs/qa/evidence/TASK-0017/qa_cycle_3/qa_summary.json`.

Final automatic QA retry cycle 3 / QA cycle 4 also issued FAIL with recommendation `TEST_ERROR`. The
controlled actual runtime sequence passed (`READY -> AUTOMATED_DRIVING -> HAZARD -> TOR -> MANUAL_DRIVING ->
COMPLETE`), traffic moved, fixed HMI executed exactly once, logging finalized, and fixed/absent external
configuration produced zero network activity. The next QA-owned reachable-TTC predicate raised
`AttributeError` because `PerceptionManager.snapshot()` legitimately returned `None` before its first populated
frame and the probe called `.get()` without guarding that initial state. Candidate fingerprints remained exact
before/after and matched cycle 3; initial/final frozen gates, Tier 1 (234 tests/four blockers), and fresh Tier 2
smoke passed. Strict tier ordering left the remaining external-pipeline Tier 3 and every Tier 4 acceptance case
`NOT_EXECUTED`, so QA PASS is impossible. Evidence:
`docs/qa/evidence/TASK-0017/qa_cycle_4/qa_summary.json`, runtime run
`20260920T005535090Z-8830d9de8a3b482faeba97c540ebbc07`.

This is the third failed QA-triggered repair/retry cycle after the initial QA failure. The circuit breaker is
therefore `TRIPPED`; status is `HUMAN_REVIEW_REQUIRED`. All automatic Research, Implementation, and QA
delegation stops pending explicit researcher direction. No release candidate or researcher-ready claim is
permitted.

## 12. Researcher handoff

### Explicit QA-only continuation authorization 6

The researcher authorizes minimal QA-owned await/synchronization ensuring the previous Kit timeline stop
and teardown have completed before configuring/starting the next fixture. Resume remaining mandatory QA
and final confidence/regression; preserve production, implementation tests, architecture, scenarios,
obligations, anchors and 131-file fingerprint
`8ed3ab53b9370b04edffb586f3ae6345b5c7ac1ddb193b78c20b346a6758023d`.
This is human-reviewed continuation 6 / QA cycle 10. Historic automatic counter remains 3/3 TRIPPED.
No production repair authorized. Complete independent PASS permits READY_FOR_USER and RC handoff.

Orchestrator disposition after human-reviewed continuation 5 / QA cycle 9: TEST_ERROR. Corrected stabilized
malformed check passed first with explicit JSON validation rejection, no timeout/stale, zero HMI, one request,
and unchanged world transforms. Tier 4 recorded 42 PASS including all nine rejection modes, actual 150 ms
timeout rejection, three repeated reset/abort/complete stale cases, single-in-flight and cleanup. A separate
QA fixture immediately configured rate_manager after abort/shutdown without awaiting Kit timeline stop,
raising frozen-while-active before its test. No candidate failure is established. Remaining minimum-interval
throttle, isolated cleanup and disable/re-enable checks are NOT_EXECUTED. Candidate and ZIP exact; final
Pre-QA 23/23. Preserve evidence, stop for direction on the separate teardown-settling correction. No RC.
Evidence: docs/qa/evidence/TASK-0017/qa_cycle_9/qa_summary.json.

### Explicit QA-only continuation authorization 5

The researcher authorizes correcting the Tier 4 QA-owned world-mutation probe: stabilize runtime/world
state before independent baseline capture, then release the malformed external response and verify no
world mutation and no HMI. Resume that failed check first and remaining required QA/final confidence.
Preserve production, implementation tests, architecture, scenarios, obligations, anchors and the 131-file
candidate fingerprint `8ed3ab53b9370b04edffb586f3ae6345b5c7ac1ddb193b78c20b346a6758023d`.
This is human-reviewed continuation 5 / QA cycle 9. Automatic retry history remains 3/3 TRIPPED. Stop/report
actual production failure without repair. Complete QA PASS permits READY_FOR_USER and RC handoff.

Orchestrator disposition after human-reviewed continuation 4 / QA cycle 8: corrected state assertion passed
first and full Tier 3 passed 44/44. Tier 4 stopped at malformed response world-equality assertion (4 PASS,
1 FAIL). Response drained with zero HMI and exactly one request, but before/after transforms span playing
through timeline stop; ego Z changed 0.0181687 to 0 while front Z remained 47.72055. This comparison cannot
attribute change to response processing versus ordinary simulation/stop transition; no production failure
is established. Classification TEST_ERROR. Proposed separate QA-only correction: stop/settle world, gate
response delivery until after independent baseline capture, then release/drain and assert zero HMI and
unchanged prims. Not implemented under the state-name-only authorization. Remaining Tier 4, including
unchanged 150 ms timeout rejection runtime test, is NOT_EXECUTED. Final Pre-QA 23/23 and candidate/ZIP
fingerprints unchanged. Preserve all evidence; stop for researcher direction. No RC/readiness claim.
Evidence: docs/qa/evidence/TASK-0017/qa_cycle_8/qa_summary.json.

### Explicit QA-only continuation authorization 4

The researcher authorizes only correcting the QA-owned state assertion from incorrect `MANUAL` to canonical
`MANUAL_DRIVING`. Rerun the failed assertion first, then remaining required QA and final confidence/regression.
Preserve all candidate files, production, implementation tests, architecture, scenarios, obligations and
anchors; preserve 131-file fingerprint `8ed3ab53b9370b04edffb586f3ae6345b5c7ac1ddb193b78c20b346a6758023d`.
This is human-reviewed continuation 4 / QA cycle 8. Historic automatic counter/breaker remain 3/3 TRIPPED.
No production repair is authorized. Only complete independent PASS permits READY_FOR_USER and RC handoff.

Orchestrator disposition after human-reviewed continuation 3 / QA cycle 7: `TEST_ERROR`. Authorized delayed
success fixture now has a QA-only 3.0 s budget and passed first at 656 ms and again at 594 ms, each producing
exactly one authorized HMI. Separate 0.15 s timeout-rejection fixture is unchanged but runtime execution
remains NOT_EXECUTED because Tier 3 stopped on a different preexisting QA assertion: it requires `MANUAL`
where production correctly reports canonical `MANUAL_DRIVING` with automation inactive. The canonical value
is independently confirmed in trial_state.py. No production failure or modification is established. Final
gate passes 23/23; 131-file candidate fingerprint and ZIP are unchanged. Remaining Tier 3/Tier 4 and final
full runtime acceptance remain incomplete. Stop pending direction for the separate QA state-literal fix;
no RC/readiness claim is permitted. Evidence: docs/qa/evidence/TASK-0017/qa_cycle_7/qa_summary.json.

### Explicit QA-only continuation authorization 3

The researcher authorizes correcting only the QA-owned delayed-success fixture timing so a valid response
arrives comfortably within its configured timeout. Preserve the separate timeout-rejection test and all
candidate production, implementation tests, architecture, scenarios, obligations, anchors and protected files.
Resume the failed delayed-success check first, then remaining required QA and final confidence/regression.
Preserve candidate fingerprint `8ed3ab53b9370b04edffb586f3ae6345b5c7ac1ddb193b78c20b346a6758023d`.
This is human-reviewed continuation 3 / QA cycle 7. Historic automatic retry count remains 3/3 TRIPPED.
Stop/report actual production failure without repair. Complete QA PASS permits READY_FOR_USER and RC handoff.

Orchestrator disposition after human-reviewed continuation 2 / QA cycle 6: accept `TEST_ERROR` classification.
The corrected independent current-frame request observation passed first; 33 Tier 3 checks passed. The next
delayed-success fixture released at approximately 594 ms despite a configured 150 ms deadline, so the
candidate correctly recorded timeout at 172 ms, rejected the late response as stale, and produced no HMI.
This distinct fixture timing correction is outside the authorized snapshot delta. Stop further dispatch;
preserve QA cycle 6 evidence. All 131 candidate files and ZIP remain unchanged; final Pre-QA passes 23/23.
Tier 4 and remaining Tier 3 acceptance remain unexecuted; no RC/readiness claim is permitted.

### Explicit QA-only continuation authorization

The researcher explicitly authorized continuation after the tripped automatic retry breaker: correct only the
QA-owned probe's initial `None` perception snapshot handling, treating it as not ready and continuing to wait.
Rerun the failed TTC observation first, then all remaining Tier 3 and Tier 4 external-pipeline runtime checks
and the final confidence/regression gate. Preserve the 131-file candidate fingerprint
`8ed3ab53b9370b04edffb586f3ae6345b5c7ac1ddb193b78c20b346a6758023d`, production, implementation tests,
architecture, obligations, anchors, scenarios, and protected runtime files. Stop and report any production
failure; no automatic production repair is authorized. This is human-reviewed QA continuation 1 / QA cycle 5;
the historic automatic retry count remains 3/3 and its breaker remains TRIPPED. Prior evidence is preserved.
Only a complete independent QA PASS permits READY_FOR_USER and a release-candidate handoff.

### Explicit QA-only continuation authorization 2

The researcher further authorizes correction only of the QA probe's stale expected observation: capture
expected values from the same updated/current read-only perception state that feeds the external request at
capture time. Rerun the failed request-observation assertion first, then remaining Tier 3/4 and the final
confidence/regression gate if it passes. Expected values must remain independently sourced from simulator
state, never copied from the outgoing request. No scientific/runtime expectations, production, implementation
tests, architecture, scenarios, obligations, anchors, or protected runtime files may change. Preserve the
same 131-file fingerprint. Stop and report actual production failure without repair. Preserve cycle 5
evidence and use human-reviewed continuation 2 / QA cycle 6; automatic counter and breaker remain 3/3 TRIPPED.

**Ready for researcher:** YES - independent QA cycle 10 PASS

Release-candidate artifact:

`dist/llm_pda.simulator-0.8.0.zip`

SHA-256: `8ca8a9cd6fe516a6c1d79f141dc9ee1a686f3d8d66aabdeec737a7e3cca33060`.
Orchestrator rebuilt using `python tools/build_extension.py` after independent QA PASS and verified exact
identity with the tested package. Independently verified all 131 candidate files unchanged and diff hygiene
clean. Package version remains 0.8.0 to preserve the tested candidate; this artifact is the TASK-0017 RC,
not a new validated release/tag. Commit and push of the current TASK-0017 branch are authorized by the
researcher decision below. Merge to `main` and release tagging remain explicitly prohibited.

Final independent QA summary: `docs/qa/evidence/TASK-0017/qa_cycle_10/qa_summary.json`.
Coverage/reuse evidence: `docs/qa/evidence/TASK-0017/qa_cycle_10/coverage_provenance.json`.
All required coverage complete: 234 unit tests/four release blockers, real-Kit smoke, 44 baseline/feature
checks, 16 actual JsonHttpConnector HTTP-loopback checks, 42 rejection/lifecycle checkpoint checks and nine
remaining throttle/re-enable checks. Final anchored gate PRE_QA_READY 23/23. Prior failures remain preserved;
historic automatic breaker remains TRIPPED, with completion achieved under explicit human authorizations.
No required NOT_EXECUTED checks remain. Real commercial endpoints/models/prompts and lab credentials were
not tested; backend QA uses deterministic local/fake services. RAG and AI Integration UI remain excluded.

Manual acceptance steps:

1. Import the exact RC ZIP into the intended Kit/Omniverse setup and open `scenes/highway_v4_physics.usda`.
   Confirm only one extension/runtime owner; do not run legacy Script Editor controllers alongside it.
2. Run the existing fixed/no-warning baseline and verify TOR/HMI, reset, logging and disable/re-enable.
3. Follow `docs/qa/evidence/TASK-0017/qa_cycle_10/manual_backend_acceptance.md` for the tested local HTTP
   and throttle/lifecycle replay commands. These repository-based probes use local fixtures and a canary,
   not real credentials. Confirm the documented PASS evidence and clean process/resource shutdown.
4. Record researcher acceptance or rejection. No validated tag/release is authorized until acceptance.

## 13. Researcher decision

`USER_ACCEPTED`

Notes:

### Researcher acceptance and Git authorization - 2026-09-19

The researcher explicitly accepted the TASK-0017 implementation and authorized finalization as
`USER_ACCEPTED`, archival of this manifest under `docs/tasks/completed/`, one scope-audited commit with
message `feat: add modular external LLM data pipeline`, and push of the current
`codex/task-0017-modular-external-llm-data-pipeline` branch to `origin`. The final cycle-10 QA PASS,
all earlier PASS/FAIL evidence, the 131-file accepted candidate fingerprint, and the QA-approved ZIP are
preserved. Temporary QA artifacts, caches, raw logs, secrets, and unrelated local files are excluded from
the commit. No merge to `main`, release tag, or subsequent task is authorized.
