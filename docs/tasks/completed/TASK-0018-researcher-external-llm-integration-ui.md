# TASK-0018 - Researcher External LLM Integration UI

**Status:** USER_ACCEPTED
**Created:** 2026-09-19
**Owner:** Orchestrator
**Baseline version:** v0.8.0 plus researcher-accepted TASK-0015, TASK-0016, and TASK-0017 branch lineage

## 1. Researcher request

Make the researcher-accepted TASK-0017 modular external-LLM backend usable by a PI or research assistant
from the existing researcher control panel, without redesigning or replacing that backend.

Add a collapsible **External LLM / AI Integration** section with researcher-facing controls for enablement,
endpoint, model/deployment name, timeout, the existing minimum-request-interval/request-rate semantics, a
**Test Connection** action, and clear readiness status. Keep API keys and credentials outside experiment
configuration, saved JSON, logs, visible diagnostics, and UI state by continuing to use TASK-0017's secret
provider boundary.

Populate grouped checkbox-based field selection dynamically from `DataSourceRegistry`, including the existing
ego, front-vehicle/perception, automation, takeover, and road/lane sources. Restore the exact namespaced
selection when an experiment configuration is loaded. Preserve the registry-driven extension point so future
registered gaze, eye-tracking, heart-rate, or other driver-monitoring sources can be displayed without
rebuilding the external-LLM pipeline core; do not add those hardware integrations in this task.

Add a compact, read-only operational monitor for enabled/readiness state, last request and response/result,
latency, correlation/sequence information where useful, and validation/rejection/error state. Add **View Last
Request** and **View Last Response / Result** views that expose only redacted, relevant audit information and
never credentials, headers, secrets, or unrelated participant/session identifiers.

Integrate with the accepted TASK-0016 reproducible configuration workflow where architecture permits. Retain
appropriate model/provider reproducibility metadata while keeping operational secrets separate and preserving
Scenario/Condition separation. Use TASK-0017 namespaced selection/configuration rather than creating a parallel
selection system. Keep labels suitable for a PI or research assistant; keep normal trial controls simple and
developer-only internals hidden or collapsed.

Preserve all current PhysX, traffic, perception, HMI, warning, response-validation, lifecycle, and ownership
boundaries. External responses continue exclusively through
`WarningDecisionManager -> WarningPlan -> HMI`; they receive no direct world or HMI authority. Do not add RAG,
vendor-specific SDK coupling, new gaze hardware, or new participant-facing/scientific semantics. First inspect
the completed TASK-0017 backend and TASK-0015/TASK-0016 control-panel/configuration implementation and propose
the smallest architecture-compatible UI and data-binding design before implementation.

## 2. Purpose / user value

Allow a PI or research assistant to configure, verify, observe, save, and restore the existing external-LLM
pipeline through the supported experimenter workflow while preserving reproducibility, security, data
minimization, and the validated warning-safety boundary.

## 3. Classification and scope

**task_class:** `CLASS_C`
**classification_rationale:** No `ACTIVE` CLASS A pattern exists. The change binds the researcher UI and
reproducible configuration workflow to an external-I/O pipeline and its security/redaction, lifecycle,
readiness, validation, and warning-decision boundaries. It affects multiple interacting subsystems and can
change which participant/runtime observations leave the simulator, so deep design review and full applicable
independent QA are required even though TASK-0017's backend architecture must remain intact.
**allow_list_pattern_id:** `N/A`
**allow_list_pattern_version:** `N/A`
**affected_domains:** researcher control panel; TASK-0016 experiment configuration load/save/binding;
TASK-0017 registry/configuration/readiness/diagnostic presentation boundaries; redacted operational views;
offline and Omniverse QA
**protected_domains:** PhysX ego; deterministic traffic; read-only perception; Scenario/Condition separation;
TASK-0017 connector/provider-neutral core and response safety gate; WarningDecisionManager/WarningPlan/HMI
ownership; secret-provider boundary; participant/session privacy; logging/data integrity; lifecycle/reset;
stable USD paths and scene
**expected_file_scope:** Restore/update `scenario_editor.py`, `researcher_control.py`,
`experiment_configuration.py`, the file-picker dependency, TASK-0015/0016 tests and user documentation; add
`researcher_external_llm.py` and focused tests; make narrow additive presentation/facade changes only in
`external_llm_provider.py`, `condition_manager.py`, `scenario_manager.py`, and `study_service.py`; update
external-pipeline/schema/UI/workflow documentation and task/QA evidence. Protected files named by the frozen
Pre-QA obligations remain unchanged.
**known_pattern_reused:** `None`

### In scope

- A collapsible External LLM / AI Integration researcher-control-panel section.
- Enable, endpoint, model/deployment, timeout, and existing request-interval/rate controls.
- A provider-neutral Test Connection action and clear readiness/error feedback using approved backend seams.
- Registry-derived, source-grouped, checkbox-based field selection with exact load/save restoration.
- Future registered source/field display without pipeline-core changes or hard-coded UI field inventories.
- Compact redacted runtime status plus last-request and last-response/result inspection.
- Reproducibility metadata and namespaced selection/configuration integrated with TASK-0016.
- Deterministic tests and independent Omniverse/runtime QA.

### Out of scope

- Redesign, replacement, or bypass of the TASK-0017 external-LLM backend.
- RAG, embeddings, knowledge bases, or a separate researcher-facing assistant.
- Gaze, eye-tracking, heart-rate, or other driver-monitoring hardware integration.
- Vendor-specific SDK coupling, credential entry/storage, or secret/header display.
- Direct external control of PhysX, ego, traffic, world state, HMI, or warning execution.
- New prompts, personalization rules, scientific conditions, dependent variables, thresholds, participant
  wording, HMI intensity, or other researcher-controlled study semantics.
- Scene/USD-path, physics, traffic, perception ownership, or HMI ownership changes.

## 4. Protected baseline behavior

- The accepted TASK-0017 backend remains provider-neutral and registry-driven.
- The connector does not import or directly depend on perception or UI classes.
- Perception stays read-only; ego remains the PhysX vehicle at `/World/WizardVehicle1/Vehicle`; traffic remains
  deterministic and kinematic.
- External output is schema/authorization/lifecycle validated before it can reach `WarningDecisionManager`,
  which alone creates a `WarningPlan` for HMI execution.
- Requested external behavior never silently falls back to fixed behavior.
- Scenario and Condition remain independent; existing JSON semantics do not change silently.
- Secrets remain behind TASK-0017's secret-provider boundary and never enter UI experiment state, saved JSON,
  logs, diagnostics, last-request/response views, or source control.
- Existing participant/session identifiers unrelated to connector audit are not disclosed in monitor views.
- Existing fixed/no-warning flows and normal trial controls remain simple and unchanged when external LLM is
  disabled or unused; disabled state causes no network request.
- START/RESET/abort/complete/shutdown/disable/re-enable remain deterministic, clear transient UI/pipeline state,
  release resources, and create no duplicate callbacks, workers, or stale responses.
- Existing participant data is never overwritten, and actual executed outcomes remain the logger's authority.
- Stable USD paths and `scenes/highway_v4_physics.usda` remain unchanged.

## 5. Researcher-controlled decisions

- Study conditions, factors, dependent variables, takeover thresholds, HMI wording/intensity/duration, prompts,
  knowledge-base scope, personalization policy, and safety-relevant behavior remain researcher-controlled.
- This request authorizes only configuration and visibility for the existing TASK-0017 semantics; it does not
  authorize new external-provider behavior or disclosure fields beyond registered TASK-0017 descriptors.
- Research must flag any unresolved Test Connection behavior or configuration-persistence choice that would
  transmit participant data, alter scientific semantics, or require a new provider contract.

## 6. Acceptance criteria

- [ ] AC-1 The existing researcher panel contains one collapsible **External LLM / AI Integration** section;
  normal trial controls remain uncluttered and developer-only internals remain hidden/collapsed.
- [ ] AC-2 Researcher-facing controls configure enablement, endpoint, model/deployment name, timeout, and the
  existing TASK-0017 minimum-request-interval/request-rate semantics with clear validation messages;
  operational enablement neither grants nor changes Condition authorization.
- [ ] AC-3 Test Connection performs a provider-neutral, lifecycle-safe no-network readiness preflight and reports
  Ready (with truthful first-TOR endpoint-contact wording), Not Configured, or sanitized Error without
  bypassing TASK-0017 validation, transmitting participant data, or leaking secrets/headers.
- [ ] AC-4 Field selectors are generated from current `DataSourceRegistry` descriptors rather than a hard-coded
  UI inventory, use checkboxes, and group sources/fields with descriptive researcher-facing labels.
- [ ] AC-5 A deterministic future-source test double registers and appears in the UI with its declared fields
  without changes to the UI's source/field inventory, request builder, registry, or connector core.
- [ ] AC-6 The UI writes exact field selections through TASK-0017's existing namespaced configuration mechanism;
  it does not create a parallel selection schema.
- [ ] AC-7 Saving and loading through the TASK-0016 reproducible experiment configuration workflow round-trips
  external enablement/configuration and exact selected fields where permitted, without changing Scenario or
  Condition ownership.
- [ ] AC-8 Appropriate model/provider and selection metadata are reproducible while credentials, authorization
  headers, secret values, and other operational secrets are absent from saved JSON/configuration and logs.
- [ ] AC-9 The compact read-only monitor accurately presents enabled state, provider readiness, last request and
  response/result status, latency, useful sequence/correlation information, and validation/rejection/error state.
- [ ] AC-10 View Last Request and View Last Response / Result show the redacted payload/result actually handled
  by TASK-0017 and exclude secrets, headers, credentials, and unrelated participant/session identifiers.
- [ ] AC-11 UI status and detail views update safely across no-request, success, validation rejection, timeout,
  connector error, throttling, reset, abort, completion, shutdown, and disable/re-enable states without stale
  cross-trial data or duplicate subscriptions/callbacks.
- [ ] AC-12 The connector retains no UI/perception imports; external results retain no direct world/HMI authority
  and still pass only through `WarningDecisionManager -> WarningPlan -> HMI`.
- [ ] AC-13 Existing fixed/no-warning behavior, accepted TASK-0015/TASK-0016 workflows, and TASK-0017 backend tests
  remain compatible; disabling the feature causes no external network activity.
- [ ] AC-14 RAG, new driver-monitoring hardware, vendor-specific SDKs, new prompts/personalization logic, and
  participant-facing/scientific behavior changes are absent.
- [ ] AC-15 All release-blocking automated checks and the frozen task-specific test suite pass, followed by an
  independent Omniverse QA PASS before the task is presented for researcher testing.
- [ ] AC-16 A separate **LLM Role / Warning Authorization** group maps descriptive message and modality controls
  directly to existing Condition `personalize_message` and `personalize_delivery` fields. Loading preserves
  exact values; neither scope is silently enabled; incomplete new external configurations clearly require
  researcher selection. Readable-field selection and influence authorization remain distinct.

### Frozen Pre-QA obligations

Before Implementation, the approved design must freeze a compact deterministic obligation set. Record its
schema, authority, SHA-256 digest, and machine-readable JSON here. All v1 obligations are explicit required
checks; do not use general requirement language or model interpretation.

**pre_qa_schema:** `llm_pda_pre_qa_v1`
**pre_qa_obligations_frozen:** YES
**pre_qa_freeze_authority:** Orchestrator approval TASK-0018-R1 (2026-09-19)
**pre_qa_task_revision:** `TASK-0018-R1`
**pre_qa_source_commit:** `d033519f08b0deddd9438f6e7543d6e1ee69188d`
**pre_qa_researcher_approval_reference:** `TASK-0018-RESEARCHER-DECISION-2026-09-19`
**pre_qa_obligation_digest:** `52fc64f63f626f7b0bc7156f47d76a1191d7df401410a6dd992690e8dbe90b29`

Approved read-only anchor path: `docs/qa/pre_qa_anchors/TASK-0018-v1.json`.
Expected canonical anchor SHA-256: supplied independently by the Orchestrator/researcher handoff, never
defaulted from this candidate manifest or from the anchor. Do not provide an anchor generation/update CLI.

```json
{"schema":"llm_pda_pre_qa_v1","task_id":"TASK-0018","obligations":[{"requirement_id":"PREQA-001","description":"Restored pure researcher control mappings exist","verification_type":"file_exists","target":"extension/llm_pda.simulator/llm_pda_simulator/researcher_control.py","required":true},{"requirement_id":"PREQA-002","description":"Versioned experiment configuration persistence exists","verification_type":"file_exists","target":"extension/llm_pda.simulator/llm_pda_simulator/experiment_configuration.py","required":true},{"requirement_id":"PREQA-003","description":"Pure registry-driven external LLM researcher binding exists","verification_type":"file_exists","target":"extension/llm_pda.simulator/llm_pda_simulator/researcher_external_llm.py","required":true},{"requirement_id":"PREQA-004","description":"External LLM researcher binding and monitor tests pass","verification_type":"test_passes","target":"discover:tests/test_researcher_external_llm.py","required":true},{"requirement_id":"PREQA-005","description":"Researcher control panel mappings and UI contracts pass","verification_type":"test_passes","target":"tests.test_researcher_control","required":true},{"requirement_id":"PREQA-006","description":"Experiment configuration v1 compatibility and v2 persistence tests pass","verification_type":"test_passes","target":"tests.test_experiment_configuration","required":true},{"requirement_id":"PREQA-007","description":"Programmatic StudyWorkflow regression passes","verification_type":"test_passes","target":"tests.test_study_workflow","required":true},{"requirement_id":"PREQA-008","description":"Data source registry and adapter regression passes","verification_type":"test_passes","target":"discover:tests/test_external_llm_sources.py","required":true},{"requirement_id":"PREQA-009","description":"External provider response monitor and lifecycle tests pass","verification_type":"test_passes","target":"discover:tests/test_external_llm_provider.py","required":true},{"requirement_id":"PREQA-010","description":"External connector bounds and secret-redaction regression passes","verification_type":"test_passes","target":"discover:tests/test_external_llm_connector.py","required":true},{"requirement_id":"PREQA-011","description":"Condition authorization and extension regression passes","verification_type":"test_passes","target":"discover:tests/test_condition_model.py","required":true},{"requirement_id":"PREQA-012","description":"WarningDecisionManager authorization and provenance regression passes","verification_type":"test_passes","target":"discover:tests/test_warning_decision.py","required":true},{"requirement_id":"PREQA-013","description":"ScenarioManager ownership and lifecycle seam regression passes","verification_type":"test_passes","target":"tests.test_scenario_manager_seams","required":true},{"requirement_id":"PREQA-014","description":"StudyService facade readiness and lifecycle regression passes","verification_type":"test_passes","target":"tests.test_study_service","required":true},{"requirement_id":"PREQA-015","description":"Experiment logger data-integrity and redaction regression passes","verification_type":"test_passes","target":"tests.test_experiment_logger","required":true},{"requirement_id":"PREQA-016","description":"External request and response contracts remain unchanged","verification_type":"path_unchanged","target":"extension/llm_pda.simulator/llm_pda_simulator/external_llm_contracts.py","required":true,"reference":"d033519f08b0deddd9438f6e7543d6e1ee69188d"},{"requirement_id":"PREQA-017","description":"External connector transport and secret boundary remain unchanged","verification_type":"path_unchanged","target":"extension/llm_pda.simulator/llm_pda_simulator/external_llm_connector.py","required":true,"reference":"d033519f08b0deddd9438f6e7543d6e1ee69188d"},{"requirement_id":"PREQA-018","description":"Data source registry request-builder core remains unchanged","verification_type":"path_unchanged","target":"extension/llm_pda.simulator/llm_pda_simulator/external_llm_sources.py","required":true,"reference":"d033519f08b0deddd9438f6e7543d6e1ee69188d"},{"requirement_id":"PREQA-019","description":"Warning decision merge and safety gate remain unchanged","verification_type":"path_unchanged","target":"extension/llm_pda.simulator/llm_pda_simulator/warning_decision.py","required":true,"reference":"d033519f08b0deddd9438f6e7543d6e1ee69188d"},{"requirement_id":"PREQA-020","description":"Read-only perception remains unchanged","verification_type":"path_unchanged","target":"extension/llm_pda.simulator/llm_pda_simulator/perception.py","required":true,"reference":"d033519f08b0deddd9438f6e7543d6e1ee69188d"},{"requirement_id":"PREQA-021","description":"PhysX ego controller remains unchanged","verification_type":"path_unchanged","target":"extension/llm_pda.simulator/llm_pda_simulator/ego_controller.py","required":true,"reference":"d033519f08b0deddd9438f6e7543d6e1ee69188d"},{"requirement_id":"PREQA-022","description":"Deterministic traffic provider remains unchanged","verification_type":"path_unchanged","target":"extension/llm_pda.simulator/llm_pda_simulator/traffic_provider.py","required":true,"reference":"d033519f08b0deddd9438f6e7543d6e1ee69188d"},{"requirement_id":"PREQA-023","description":"HMI execution backend remains unchanged","verification_type":"path_unchanged","target":"extension/llm_pda.simulator/llm_pda_simulator/hmi.py","required":true,"reference":"d033519f08b0deddd9438f6e7543d6e1ee69188d"},{"requirement_id":"PREQA-024","description":"Scenario scientific schema remains unchanged","verification_type":"path_unchanged","target":"extension/llm_pda.simulator/llm_pda_simulator/scenario_model.py","required":true,"reference":"d033519f08b0deddd9438f6e7543d6e1ee69188d"},{"requirement_id":"PREQA-025","description":"Saved USD scene remains unchanged","verification_type":"path_unchanged","target":"scenes/highway_v4_physics.usda","required":true,"reference":"d033519f08b0deddd9438f6e7543d6e1ee69188d"},{"requirement_id":"PREQA-026","description":"Stable USD interface documentation remains unchanged","verification_type":"path_unchanged","target":"docs/USD_PATHS.md","required":true,"reference":"d033519f08b0deddd9438f6e7543d6e1ee69188d"},{"requirement_id":"PREQA-027","description":"QA harness implementation remains unchanged","verification_type":"path_unchanged","target":"tools/qa/qa_harness.py","required":true,"reference":"d033519f08b0deddd9438f6e7543d6e1ee69188d"},{"requirement_id":"PREQA-028","description":"CLASS A pattern registry remains unchanged","verification_type":"path_unchanged","target":"docs/qa/class_a_patterns.json","required":true,"reference":"d033519f08b0deddd9438f6e7543d6e1ee69188d"}]}
```

## 7. Research / Solution Design

**Research Agent status:** COMPLETE

### Current implementation relevant to task

Research completed. TASK-0017 is a linear descendant of TASK-0016 but its accepted commit removed the
accepted TASK-0015/0016 `researcher_control.py`, `experiment_configuration.py`, their tests and the single
researcher panel. TASK-0018 must forward-port those accepted seams before adding the external-LLM controls.
TASK-0017 already provides the registry, namespaced selection, provider configuration, secret boundary,
readiness, redacted events, lifecycle invalidation and validated warning-decision path.

### Recommended solution

Forward-port the accepted TASK-0015/0016 panel/configuration implementation without changing the TASK-0017
backend architecture. Add one collapsed registry-driven External LLM section, a pure UI binding/view-model,
a backward-compatible experiment-configuration v2, narrow StudyService presentation/configuration methods,
and non-destructive redacted last-request/result snapshots. Keep operational enablement, readable field
selection, and existing Condition authorization scopes separate. Test Connection is a no-network
configuration/secret/worker readiness preflight with truthful wording that the endpoint is contacted only on
the first authorized TOR; no new wire protocol is introduced.

### Alternatives considered

- Keeping the regressed TASK-0017 Study Studio/legacy editor was rejected because it would perpetuate removal
  of researcher-accepted TASK-0015/0016 behavior.
- Hard-coded checkbox inventory was rejected; inventory must come from `DataSourceRegistry.descriptors()`.
- Extending configuration v1 in place was rejected; exact v1 semantics remain loadable and v2 is additive.
- Raw response display, UI access to provider internals, and an invented network health protocol were rejected.

### Affected modules/files

- Restore/update `scenario_editor.py`, `researcher_control.py`, `experiment_configuration.py`, file-picker
  dependency, TASK-0015/0016 tests and documentation.
- Add a pure `researcher_external_llm.py` binding/view-model and focused tests.
- Narrow additive accessors/facades in `external_llm_provider.py`, `condition_manager.py`,
  `scenario_manager.py`, and `study_service.py`.
- Update experiment-schema, UI, workflow, external-pipeline and extension documentation.
- Do not change connector transport, request/response contracts, registry/request builder, warning merge/safety
  gate, perception, traffic, ego, HMI, logger semantics, scene/USD, Scenario schema or Condition schema.

### Technical sources / API assumptions

- Current repository contracts/tests and accepted TASK-0015/0016/0017 manifests are authoritative. No new
  Omniverse/Kit API assumption is required beyond their accepted UI/update-subscription/file-picker behavior.

### Risks and assumptions

- Forward-port conflicts must preserve TASK-0017 behavior; an architectural conflict is a DESIGN_BLOCKER.
- Last-request retention is bounded, selected-only, defensively copied, never automatically logged and cleared
  at trial/reset/abort/complete/disable/shutdown boundaries.
- Readiness is not network connectivity; UI wording must be explicit.
- Configuration v2 must exclude secret values/references, headers, provider/connector implementation IDs,
  epochs, digests and participant/session identifiers.
- CLASS_C remains required because the CLASS A registry is empty and multiple security/lifecycle/config/UI
  boundaries interact.

### Required automated tests

- Registry-derived grouping, labels/fallback labels, future test-source discovery and exact sorted selection.
- V1 compatibility and canonical v2 load/save/Save As with rollback and no secret/reference leakage.
- Independent operational enable, field selection, and direct mapping of message/delivery authorization.
- Readiness preflight proves zero connector requests.
- Redacted monitor/detail states for no request, pending, accept, reject, timeout, error, throttle and stale.
- Reset/abort/complete/disable/shutdown clearing and defensive-copy/canary tests.
- Restored TASK-0015/0016 plus full TASK-0017 and release-blocking regression.

### Required Omniverse/runtime tests

- Restored single-panel/file-picker behavior; registry-generated selectors; v1/v2 configuration round-trip;
  missing/present-secret readiness; exact selected outbound observations through a local endpoint; accepted and
  rejected result views; zero world/HMI mutation on failure; fixed/no-warning/disabled zero-network behavior;
  and repeated reset/abort/disable/re-enable cleanup.

### Edge cases

- Empty/unknown/unavailable/future sources; incomplete new authorization; v1 and v2 load; invalid connection
  values; missing secret; active-trial reconfiguration; no/pending/late/stale/invalid/oversized responses;
  configuration rollback/collision; and shutdown with transient views open.

### Researcher decision - 2026-09-19

- `Enable External LLM` controls only operational provider/pipeline enablement.
- `Data sent to LLM` controls only registered read-only field disclosure.
- A separate `LLM Role / Warning Authorization` section maps directly to existing Condition
  `personalize_message` and `personalize_delivery` scopes using descriptive labels.
- Neither scope may be silently enabled. Loading preserves exact authorization. New configurations use existing
  validation/default semantics and clearly require researcher selection when needed.
- Read authority and influence authority remain separate.
- The researcher did not approve a new wire-level health protocol; retain the recommended no-network readiness
  Test Connection behavior.

### Research handoff

`RECOMMEND_DESIGN_REVIEW`

## 8. Orchestrator design decision

**Decision:** APPROVED AND FROZEN
**Approved design revision:** `TASK-0018-R1`
**Acceptance criteria frozen:** YES

Notes:

The Research Agent's recommendation is approved with the researcher's explicit separation of operational
enablement, readable-field disclosure, and existing Condition influence authorization. Neither authorization
scope may be enabled implicitly. The no-network readiness interpretation of Test Connection is approved because
no new wire-level probe contract was authorized. Frozen anchor:
`docs/qa/pre_qa_anchors/TASK-0018-v1.json`; independently retained canonical SHA-256:
`2ae2cfd973f19807385035884f31ef319fd3c7b5d88302e0019447fb52ae7211`.

## 9. Implementation record

**Implementation Agent status:** COMPLETE

### Files changed

- `docs/EXPERIMENT_SCHEMA.md`
- `docs/EXTERNAL_LLM_PIPELINE.md`
- `docs/UI_GUIDELINES.md`
- `docs/tasks/active/TASK-0018-researcher-external-llm-integration-ui.md`
- `extension/llm_pda.simulator/config/extension.toml`
- `extension/llm_pda.simulator/docs/README.md`
- `extension/llm_pda.simulator/llm_pda_simulator/condition_manager.py`
- `extension/llm_pda.simulator/llm_pda_simulator/experiment_configuration.py`
- `extension/llm_pda.simulator/llm_pda_simulator/external_llm_provider.py`
- `extension/llm_pda.simulator/llm_pda_simulator/researcher_control.py`
- `extension/llm_pda.simulator/llm_pda_simulator/researcher_external_llm.py`
- `extension/llm_pda.simulator/llm_pda_simulator/scenario_editor.py`
- `extension/llm_pda.simulator/llm_pda_simulator/scenario_manager.py`
- `extension/llm_pda.simulator/llm_pda_simulator/study_service.py`
- `tests/test_experiment_configuration.py`
- `tests/test_external_llm_provider.py`
- `tests/test_researcher_control.py`
- `tests/test_researcher_external_llm.py`
- `tests/test_study_service.py`
- `tests/test_study_workflow.py`

### Implementation summary

- Implemented frozen design `TASK-0018-R1` from source commit
  `d033519f08b0deddd9438f6e7543d6e1ee69188d`, forward-porting the accepted TASK-0015/TASK-0016 single-panel
  researcher workflow while preserving the TASK-0017 provider pipeline and protected paths.
- Added backward-compatible experiment configuration v2 while retaining exact v1 load/save behavior. V2 stores
  researcher-visible operational settings, registry-derived field selection, the exact namespaced external-context
  extension, and the two existing Condition authorization scopes without serializing secrets, credential references,
  headers, provider/connector identifiers, digests, or participant/session identifiers.
- Added the pure `researcher_external_llm.py` binding/view-model and one collapsed registry-derived
  **External LLM / AI Integration** panel. Operational enablement, readable fields, and direct Condition
  `personalize_message` / `personalize_delivery` authorization remain separate; loading preserves both scopes and
  new enabled configurations fail clearly until the researcher makes the required authorization selection.
- Added a no-network **Test Connection** readiness preflight with truthful first-authorized-TOR wording, plus narrow
  redacted request/result snapshots and manager/StudyService facades. Snapshots clear at lifecycle boundaries and
  stale late events cannot repopulate cleared state.

### Tests added/updated

- Added deterministic binding/configuration coverage in `tests/test_researcher_external_llm.py` and extended v1/v2
  compatibility coverage in `tests/test_experiment_configuration.py` and `tests/test_researcher_control.py`.
- Extended provider lifecycle/redaction, StudyService facade, and end-to-end single-panel workflow coverage in
  `tests/test_external_llm_provider.py`, `tests/test_study_service.py`, and `tests/test_study_workflow.py`.
- All frozen focused targets passed (109 tests); the full repository suite passed (275 tests).

### Commands executed

- Approved anchor canonical SHA-256 verification: PASS
  (`2ae2cfd973f19807385035884f31ef319fd3c7b5d88302e0019447fb52ae7211`).
- Frozen focused unittest targets from the anchor: PASS (12 modules, 109 tests, no failures).
- `git diff --check`: PASS.
- Protected-path audit against `d033519f08b0deddd9438f6e7543d6e1ee69188d`: PASS; PREQA-016 through
  PREQA-028 remained unchanged.
- `python tools/validate_project.py`: PASS (`v0.8.0`; 37 Python modules compiled; 8 scenarios; 5 conditions).
- `python tools/validate_usd_paths.py scenes/highway_v4_physics.usda`: PASS (USDA fallback validation).
- `python -m unittest discover -s tests -v`: PASS (275 tests).
- `python tools/build_extension.py`: PASS; produced `dist/llm_pda.simulator-0.8.0.zip`.

### Deviations / blockers

- No design deviations or blockers.
- An initial restored-panel focused run exposed the missing accepted file-picker dependency; restoring that dependency
  resolved the failure. A later mixed test invocation exposed a package/discovery invocation mismatch and an outdated
  TASK-0017 UI assertion; the exact frozen targets were then run independently and all passed.
- Omniverse/runtime QA was not performed by the Implementation Agent and remains the independent QA Agent's gate.

### Implementation handoff

`READY_FOR_PRE_QA: YES`

## 10. QA record

**QA Agent status:** COMPLETE
**QA cycle:** 0
**Overall verdict:** PASS

### Automated/offline validation

- `python tools/validate_project.py`: PASS (`v0.8.0`; 37 Python modules; 8 scenarios; 5 conditions).
- `python tools/validate_usd_paths.py scenes/highway_v4_physics.usda`: PASS.
- `python -m unittest discover -s tests -v`: PASS (275 tests).
- `python tools/build_extension.py`: PASS; 53-entry package SHA-256
  `9AAE54337AB63E65EA41C456EDF6B329F3B0163C9A160BF39C40D95750CC5326`.
- Independent frozen gate rerun: `PRE_QA_READY`, 28/28, exact approved digest and approval tuple,
  protected paths unchanged.
- Focused/adversarial offline checks, `git diff --check`, actual-scope audit, and secret-surface audit: PASS.

### Omniverse/runtime environment

- application/build: `llmpda.sim` 0.1.0; Kit `110.2.0+feature.342835.698af100.gl`;
  repository extension `llm_pda.simulator-0.8.0`
- scene: `scenes/highway_v4_physics.usda`
- runtime test status: PASS. Tier 2 run
  `20260920T044511801Z-19286f1a933a40da97cfe24027cdfe8a` passed 10/10 with natural exit 0,
  no unexpected errors, stage close/timeline stop, and observer release 2 -> 0.

### Regression tests

- PASS, 44/44 in `TASK0018-C0-T3-BASELINE`: full applicable accepted TASK-0015/0016/0017 workflow,
  deterministic scene/event/traffic, fixed/no-warning/disabled zero-network paths, exact WarningPlan/HMI routing,
  logging finalization/non-overwrite, and bounded cleanup.
- PASS, 16/16 in `TASK0018-C0-T3-HTTP`: deterministic loopback HTTP transport, exact selected outbound
  request, secret confined to the authorization header, non-blocking delayed response, and exactly one
  accepted plan/HMI execution.

### Feature tests

- PASS, 18/18 in `TASK0018-C0-T3-FEATURE-R1`: one researcher window and native file picker;
  registry-derived current/future source controls with fallback labels; independent operational, read, and
  influence controls; exact Condition scope preservation with no silent enablement; v1/v2 load/save restore;
  no secret/session/provider identifiers in saved configuration; missing/present-secret no-network readiness;
  redacted monitor views; and three reset/abort/complete cleanup cycles.

### Edge/adversarial tests

- PASS, 42/42 in `TASK0018-C0-T4-ADVERSARIAL-R1`: malformed, oversized, wrong-correlation,
  wrong-identity, unauthorized-scope, world-command, secret-echo, transport-error, timeout, late-result,
  reset/abort/complete, and repeated-lifecycle cases all produced zero unauthorized HMI/world mutation.
- PASS, 9/9 in `TASK0018-C0-T4-REMAINDER`: minimum-request-interval throttle, disabled prepare,
  in-flight late rejection, and three disable/re-enable cycles with zero stale workers/views/duplicates.

### Evidence/logs

- Full raw logs/evidence path on disk: `docs/qa/evidence/TASK-0018/qa_cycle_0/`
- Concise handoff: `docs/qa/evidence/TASK-0018/qa_cycle_0/qa_summary.json`; six passing runtime
  runs, 139/139 assertions. Each runtime run directory retains its raw `kit_run.log` and JSON evidence.

### Failure details

No candidate failure. Initial QA-only runs `TASK0018-C0-T3-FEATURE` and
`TASK0018-C0-T4-ADVERSARIAL` exposed probe-state/test-harness defects, were classified `TEST_ERROR`, and were
superseded by the clean passing runs above without production or implementation-test repair.

### Failure classification recommendation

`NONE`

### QA recommendation

Route to the Orchestrator as `QA_PASSED` for release-candidate/researcher handoff. Researcher acceptance in
Omniverse remains required before release validation/tagging.

## 11. Orchestrator routing decision

**Route:** QA PASS -> READY_FOR_USER

**QA-triggered repair/retry cycles used:** 0 / 3

**Retry circuit breaker:** OPEN

Reason/evidence:

Research, design review, and implementation are complete. The Orchestrator ran the frozen deterministic gate
with independently retained anchor digest
`2ae2cfd973f19807385035884f31ef319fd3c7b5d88302e0019447fb52ae7211`: `PRE_QA_READY`, 28/28 required
obligations passed, no protected-path drift. Evidence:
`docs/qa/evidence/TASK-0018/pre_qa_readiness.json`. Independent QA cycle 0 issued PASS: all four offline gates,
275 tests, real Kit smoke, and 139/139 runtime assertions across six runs. No candidate failure was found;
protected paths and candidate scope remained clean. Evidence:
`docs/qa/evidence/TASK-0018/qa_cycle_0/qa_summary.json`.

## 12. Researcher handoff

**Ready for researcher:** YES - independent QA cycle 0 PASS

Release-candidate artifact:

`dist/llm_pda.simulator-TASK-0018.zip` (byte-identical copy of the deterministic `0.8.0` build)

SHA-256: `9aae54337ab63e65ea41c456edf6b329f3b0163c9a160bf39c40d95750cc5326`.

This is a TASK-0018 release candidate for researcher acceptance, not a validated release or tag.

Manual acceptance steps:

1. Import the exact release-candidate ZIP into the intended Kit/Omniverse environment and open
   `scenes/highway_v4_physics.usda`. Confirm no legacy Script Editor controller is running.
2. Confirm the normal UI is the single researcher panel and **External LLM / AI Integration** is collapsed by
   default. Expand it and confirm Enable, connection settings, Test Connection, registry-derived Data sent to
   LLM checkboxes, separate LLM Role / Warning Authorization controls, compact monitor, and the two detail views.
3. Load an existing v1 configuration and confirm external LLM remains disabled. Create/save/load a v2
   configuration and confirm endpoint/model/timing, exact selected fields, and both authorization scopes restore
   without credentials or participant/session values in the JSON.
4. Set deployment environment variable `LLM_PDA_EXTERNAL_API_KEY` outside the UI. Confirm Test Connection reports
   a truthful readiness result and explicitly states that it made no endpoint request.
5. With a lab-approved deterministic/local endpoint, enable the provider, select only approved fields, explicitly
   choose message and/or modality authorization, and run a TOR trial. Verify Last Request contains only selected
   observations and Last Response / Result shows the handled typed result without secrets/headers/identifiers.
6. Confirm a valid response affects HMI only through the resulting WarningPlan. Exercise one malformed/error case
   and confirm it is visibly rejected with no unauthorized HMI/world action.
7. Disable the external pipeline and run fixed and no-warning Conditions; confirm zero external network activity.
   Run reset/abort/complete and disable/re-enable cycles and confirm monitor details clear with no stale response,
   duplicate callback, or duplicate worker.
8. Record `USER_ACCEPTED` or `USER_REJECTED`. Do not merge or tag a validated release until acceptance.

## 13. Researcher decision

`USER_ACCEPTED`

Notes:

TASK-0018-R1 implementation and independent QA are complete. The researcher explicitly directed
`USER_ACCEPTED` for TASK-0018 in this conversation on 2026-09-29. No new lab/Omniverse manual-test
evidence was provided with that direction, and this record does not claim a new manual test run.
No merge or validated tag is performed by this acceptance-record update.

On 2026-09-19, the researcher authorized committing and pushing the completed TASK-0018 work on
`codex/task-0018-external-llm-ui`. That earlier source-control authorization did not constitute
`USER_ACCEPTED`; the separate 2026-09-29 acceptance decision is recorded above.

The original TASK-0018 release-candidate SHA-256 was reproduced from this branch on 2026-09-29 and
preserved under the task-specific filename above so later builds cannot overwrite it.
