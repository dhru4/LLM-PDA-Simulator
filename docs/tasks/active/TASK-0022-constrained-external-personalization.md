# TASK-0022 - Constrained External Personalization Selection

**Status:** READY_FOR_IMPLEMENTATION
**Created:** 2026-09-29
**Owner:** Orchestrator
**Baseline version:** v0.8.0 validated baseline plus unmerged TASK-0021 stimulus-library branch at `0c38ee022e98fbec932745acd917ef5ce0bdbeeb`
**Branch:** `codex/task-0022-constrained-personalization`
**Dependency:** TASK-0021 library/resolver; this branch starts from its pushed tip, not `main`.

## 1. Researcher request

Provide an additive, stricter research personalization contract using the approved stimulus library. Preserve existing typed requests, explicit source selection, size bounds, asynchronous transport, correlation, condition digests, stale-response rejection, validation, and legacy development behavior. A research request may disclose only selected personalization-context fields, stable scenario/preparation context, the requested personalization kind, relevant approved stimulus choices/catalog identity, and bounded provider/model configuration metadata. A research response should select stable message and delivery stimulus IDs rather than provide executable text, HMI intensity, frequency, or modality parameters. Resolve returned IDs locally through the frozen approved library before HMI. Allowlist and bound research provenance: generation ID, policy and knowledge-base version/digest, prompt/instruction version/digest, model/deployment identity, library version/digest, provider response ID, and finish reason where available. Retain enough audit to answer what was disclosed, which policy/model/RAG version decided, which approved stimuli and library were used, and whether validation preceded HMI. Do not retain credentials, headers, secrets, hidden reasoning, or unnecessary full request/response bodies; keep participant/session identity out of the external request. Do not add final experimental Condition logic or free-form generation/approval workflow.

## 2. Purpose / user value

Make the external system a bounded selector for prepared research personalization while keeping participant-facing execution under simulator-controlled approved stimuli. Preserve exact decision/disclosure provenance without leaking private data or changing existing development behavior.

## 3. Classification and scope

**task_class:** `CLASS_C`
**classification_rationale:** Additive but novel external decision and participant-facing resolution boundary with privacy, scientific provenance, stale-response, and lifecycle implications; full design and runtime regression required.
**allow_list_pattern_id:** `N/A`
**allow_list_pattern_version:** `N/A`
**affected_domains:** external request/response contracts, source disclosure, provider validation/transport integration, warning resolution, audit logging, tests and docs.
**protected_domains:** existing external v1 behavior and Condition/Scenario semantics, task-21 library validation/HMI execution, PhysX/traffic/perception, credentials and participant data, reset/shutdown.
**expected_file_scope:** `external_llm_contracts.py`, `external_llm_provider.py` and related validation/connector/seam modules as research determines; local stimulus resolver integration upstream of HMI; targeted tests and `docs/EXTERNAL_LLM_PIPELINE.md`/schema docs. No scene, physics, traffic, or HMI modality redesign expected.
**known_pattern_reused:** `None`

### In scope

- New opt-in, versioned constrained research request/response path compatible with existing provider infrastructure.
- Explicit disclosed-field and catalog identity/choice handling, bounded allowlisted research provenance, local approved-stimulus resolution, and auditable rejection/acceptance.
- Deterministic automated tests and independent Omniverse regression/feature/edge QA.

### Out of scope

- Final study conditions, factor labels, experimental mapping, personalization policy, RAG prompts or knowledge base content.
- Free-form generation and later approval/freezing workflow.
- Participant/session identity disclosure, credential/header/body retention, hidden reasoning, or arbitrary provenance metadata.
- Replacing or silently changing the legacy v1 development path.

## 4. Protected baseline behavior

- Current external v1 request/response and Conditions continue to function with their existing meaning; no silent fallback to fixed warning.
- Explicit source selection, bounded bytes, one worker/in-flight request, correlation/condition/selection digest checks, stale/late rejection, sanitized errors, redacted audit and monitor behavior remain intact.
- Fixed/disabled Conditions stay network-free; HMI receives only an already resolved WarningPlan and does not select stimuli.
- TASK-0021 library approval, digest, WAV verification, tone/speech options, and fail-closed resolution retain their meanings.
- Reset, abort, Condition change, disable, re-enable, and shutdown invalidate stale decisions and release runtime resources; participant data is never overwritten.

## 5. Researcher-controlled decisions

- Actual participant message wording, delivery values/intensities, and library entry approval.
- Study Conditions, personalization mapping/policy, selected disclosed fields for a specific study, prompt/instruction content, RAG knowledge-base scope/content, and participant/session identity disclosure.
- Any safety-relevant vehicle behavior or relaxation of validation/fallback rules.

## 6. Acceptance criteria

- [ ] AC-1. The constrained path uses a distinct versioned typed request/response contract and opt-in preparation boundary; existing v1 development behavior and Conditions remain semantically unchanged.
- [ ] AC-2. The request contains only explicitly selected, validated context fields plus stable preparation, personalization-kind, approved catalog/choice identity, and bounded reproducibility metadata; no participant/session ID, credential, header, hidden reasoning, or unselected field is sent.
- [ ] AC-3. The response accepts only validated approved message/delivery stimulus IDs and allowlisted bounded provenance. Arbitrary message text, HMI parameters, unknown fields, stale/mismatched catalog or correlation, and oversized/malformed data fail closed.
- [ ] AC-4. Accepted IDs resolve against the prepared immutable stimulus-library snapshot into a WarningPlan before HMI. The plan and actual outcome retain selected IDs, library version/digest, independent selection sources, and sanitized research provenance.
- [ ] AC-5. Existing asynchronous transport, finite bounds, stale-response/condition-digest gate, lifecycle invalidation, and no-silent-fallback behavior are preserved for both paths.
- [ ] AC-6. A typed local trial event records the exact bounded selected-only values queued for disclosure, with source schema/time/sequence and canonical digest, before submission; sanitized operational audit records the field manifest/digests, provider/model/policy/RAG/prompt provenance, validation decision, selected IDs, and actual plan/HMI outcome without raw bodies or secrets.
- [ ] AC-7. Required offline checks and independent Omniverse feature, regression, edge, and lifecycle QA pass before researcher handoff.

### Frozen Pre-QA obligations

Before Implementation, the approved design must freeze a compact deterministic obligation set. Record its
schema, authority, SHA-256 digest, and machine-readable JSON here. All v1 obligations are explicit required
checks; do not use general requirement language or model interpretation.

**pre_qa_schema:** `llm_pda_pre_qa_v1`
**pre_qa_obligations_frozen:** YES
**pre_qa_freeze_authority:** Orchestrator approval TASK-0022-R1
**pre_qa_task_revision:** `TASK-0022-R1`
**pre_qa_source_commit:** `0c38ee022e98fbec932745acd917ef5ce0bdbeeb`
**pre_qa_researcher_approval_reference:** `TASK-0022-USER-REQUEST-2026-09-29`
**pre_qa_obligation_digest:** `1d71db8a1824ca105baa8f30e531a77cc327996fb8a2818555b1d3336e996935`

Approved read-only anchor path: `docs/qa/pre_qa_anchors/TASK-0022-v1.json`
Expected canonical anchor SHA-256: supplied independently by the Orchestrator/researcher handoff, never
defaulted from this candidate manifest or from the anchor. Do not provide an anchor generation/update CLI.

```json
{
  "schema": "llm_pda_pre_qa_v1",
  "task_id": "TASK-0022",
  "obligations": [
    {
      "requirement_id": "PREQA-001",
      "description": "Pure constrained research binding and contract module exists",
      "verification_type": "file_exists",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/research_selection.py",
      "required": true
    },
    {
      "requirement_id": "PREQA-002",
      "description": "Constrained research contract and resolution tests pass",
      "verification_type": "test_passes",
      "target": "discover:tests/test_research_selection_contracts.py",
      "required": true
    },
    {
      "requirement_id": "PREQA-003",
      "description": "Test excludes raw warning and identity from research request",
      "verification_type": "test_exists",
      "target": "tests/test_research_selection_contracts.py#test_research_request_excludes_raw_warning_and_identity",
      "required": true
    },
    {
      "requirement_id": "PREQA-004",
      "description": "Test rejects unapproved IDs and raw HMI response fields",
      "verification_type": "test_exists",
      "target": "tests/test_research_selection_contracts.py#test_research_response_rejects_unapproved_or_raw_hmi_fields",
      "required": true
    },
    {
      "requirement_id": "PREQA-005",
      "description": "Test one-scope mode requires approved counterpart",
      "verification_type": "test_exists",
      "target": "tests/test_research_selection_contracts.py#test_research_one_scope_requires_approved_counterpart",
      "required": true
    },
    {
      "requirement_id": "PREQA-006",
      "description": "Test selected-only disclosure is recorded before submission",
      "verification_type": "test_exists",
      "target": "tests/test_research_selection_contracts.py#test_research_disclosure_logs_exact_selected_values_before_submit",
      "required": true
    },
    {
      "requirement_id": "PREQA-007",
      "description": "Test stale research response cannot present a warning",
      "verification_type": "test_exists",
      "target": "tests/test_research_selection_contracts.py#test_research_stale_response_cannot_present",
      "required": true
    },
    {
      "requirement_id": "PREQA-008",
      "description": "Existing typed external contract tests pass",
      "verification_type": "test_passes",
      "target": "discover:tests/test_external_llm_contracts.py",
      "required": true
    },
    {
      "requirement_id": "PREQA-009",
      "description": "Existing selected source and preparation tests pass",
      "verification_type": "test_passes",
      "target": "discover:tests/test_external_llm_sources.py",
      "required": true
    },
    {
      "requirement_id": "PREQA-010",
      "description": "Existing external provider protocol and lifecycle tests pass",
      "verification_type": "test_passes",
      "target": "discover:tests/test_external_llm_provider.py",
      "required": true
    },
    {
      "requirement_id": "PREQA-011",
      "description": "Existing bounded connector tests pass",
      "verification_type": "test_passes",
      "target": "discover:tests/test_external_llm_connector.py",
      "required": true
    },
    {
      "requirement_id": "PREQA-012",
      "description": "Existing warning decision tests pass",
      "verification_type": "test_passes",
      "target": "discover:tests/test_warning_decision.py",
      "required": true
    },
    {
      "requirement_id": "PREQA-013",
      "description": "Existing approved stimulus library tests pass",
      "verification_type": "test_passes",
      "target": "discover:tests/test_warning_stimuli.py",
      "required": true
    },
    {
      "requirement_id": "PREQA-014",
      "description": "Existing ScenarioManager seam tests pass",
      "verification_type": "test_passes",
      "target": "discover:tests/test_scenario_manager_seams.py",
      "required": true
    },
    {
      "requirement_id": "PREQA-015",
      "description": "Existing non-overwriting experiment logger tests pass",
      "verification_type": "test_passes",
      "target": "discover:tests/test_experiment_logger.py",
      "required": true
    },
    {
      "requirement_id": "PREQA-016",
      "description": "Existing StudyService tests pass",
      "verification_type": "test_passes",
      "target": "discover:tests/test_study_service.py",
      "required": true
    },
    {
      "requirement_id": "PREQA-017",
      "description": "Existing personalization preparation tests pass",
      "verification_type": "test_passes",
      "target": "discover:tests/test_personalization_context.py",
      "required": true
    },
    {
      "requirement_id": "PREQA-018",
      "description": "Condition scientific semantics are unchanged",
      "verification_type": "path_unchanged",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/condition_model.py",
      "required": true,
      "reference": "0c38ee022e98fbec932745acd917ef5ce0bdbeeb"
    },
    {
      "requirement_id": "PREQA-019",
      "description": "Scenario scientific schema is unchanged",
      "verification_type": "path_unchanged",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/scenario_model.py",
      "required": true,
      "reference": "0c38ee022e98fbec932745acd917ef5ce0bdbeeb"
    },
    {
      "requirement_id": "PREQA-020",
      "description": "Approved stimulus validation and resolver remain unchanged",
      "verification_type": "path_unchanged",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/warning_stimuli.py",
      "required": true,
      "reference": "0c38ee022e98fbec932745acd917ef5ce0bdbeeb"
    },
    {
      "requirement_id": "PREQA-021",
      "description": "HMI execution semantics remain unchanged",
      "verification_type": "path_unchanged",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/hmi.py",
      "required": true,
      "reference": "0c38ee022e98fbec932745acd917ef5ce0bdbeeb"
    },
    {
      "requirement_id": "PREQA-022",
      "description": "Read-only perception remains unchanged",
      "verification_type": "path_unchanged",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/perception.py",
      "required": true,
      "reference": "0c38ee022e98fbec932745acd917ef5ce0bdbeeb"
    },
    {
      "requirement_id": "PREQA-023",
      "description": "PhysX ego behavior remains unchanged",
      "verification_type": "path_unchanged",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/ego_controller.py",
      "required": true,
      "reference": "0c38ee022e98fbec932745acd917ef5ce0bdbeeb"
    },
    {
      "requirement_id": "PREQA-024",
      "description": "Deterministic traffic remains unchanged",
      "verification_type": "path_unchanged",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/traffic_provider.py",
      "required": true,
      "reference": "0c38ee022e98fbec932745acd917ef5ce0bdbeeb"
    },
    {
      "requirement_id": "PREQA-025",
      "description": "Saved USD scene remains unchanged",
      "verification_type": "path_unchanged",
      "target": "scenes/highway_v4_physics.usda",
      "required": true,
      "reference": "0c38ee022e98fbec932745acd917ef5ce0bdbeeb"
    },
    {
      "requirement_id": "PREQA-026",
      "description": "Pre-QA trust harness remains unchanged",
      "verification_type": "path_unchanged",
      "target": "tools/qa/qa_harness.py",
      "required": true,
      "reference": "0c38ee022e98fbec932745acd917ef5ce0bdbeeb"
    }
  ]
}
```

## 7. Research / Solution Design

**Research Agent status:** COMPLETE

### Current implementation relevant to task

`external_llm_sources.py` already validates exact Condition-owned `llm_pda.external_context_v1` source/field selections and exposes frozen `prep.personalization.v1` and `prep.scenario.v1` adapters. `personalization_context.py` gives these preparations canonical digests and keeps category identity separate from participant/session identity. `ExternalLLMProvider.begin()` currently builds `llm_pda_llm_request_v1` with raw `base_warning`; its one worker transports bytes only. `poll()` checks deadline, epoch/trial token, current Condition digest and exact v1 response echoes before yielding a typed `DecisionProposalV1`. `WarningDecisionManager.complete_external()` merges raw v1 message/modalities, and `ScenarioManager._drain_external_decision()` sends the plan to HMI/logger. `LLMEventRecord` and `ExperimentLogger` retain typed, redacted lifecycle evidence, but a post-accept plan-resolution exception currently reaches the ScenarioManager catch with only a print. `tools/build_extension.py` packages installed stimuli. TASK-0021 provides immutable `WarningStimulusSnapshot`, `load_warning_stimulus_library(library_id)`, and pure `resolve_stimuli_to_plan(snapshot, base_plan, message_id, delivery_id, independent_sources, expected_digest)`; its bundled `template` has no approved entries.

### Recommended solution

1. Add an explicit, versioned `llm_pda_research_selection_binding_v1` loaded through a StudyService/ScenarioManager operator API **after trial preparation and before START**. It names an installed frozen TASK-0021 library ID/version/digest, a safe opaque `personalization_kind` token, an explicit approved catalog ID, sorted unique eligible message and delivery IDs, and approved baseline IDs for sides not authorized by the current Condition. It may declare bounded expected policy, knowledge-base, prompt and instruction version/digest pairs, plus model/deployment identity; it contains no policy text, prompt, KB content, participant/session identity, credential, or endpoint. Validate every ID is approved and every eligible message/delivery pair has required hashed audio assets; validate baseline IDs are in the eligible sets. Bind to the existing selected Condition/provider/scopes and `llm_pda.external_context_v1` disclosure selection without changing Condition v1 semantics. The existing `personalize_message`/`personalize_delivery` booleans remain the authorization gate; at least one must be true. The kind token is audit context only, not a hard-coded study factor or source of scope authority.
2. Preflight this research binding before START: the external provider is registered and ready, the Condition is warning-enabled and names it, the selected installed library/version/digest still match, the selected source fields are explicitly allowlisted, the required frozen scenario preparation exists, and any selected personalization fields have a frozen profile. Recommend `prep.personalization.v1` and `prep.scenario.v1` as the minimal disclosure default, with an explicit scenario-preparation digest field. Do **not** hard-prohibit `sim.*`: a researcher may explicitly select existing registered live fields through the same Condition-owned source/field contract, subject to normal registry validation and byte bounds. No source or field is auto-added; unavailable selected fields reject before submission. Capture immutable snapshots of the binding, approved catalog, source selection, Condition digest, and pretrial preparations. RESET of the same prepared trial retains these values while advancing the provider epoch; a fresh preparation clears them. Reject binding/config/library changes while active and invalidate pending decisions on reset, abort, completion, Condition change, provider disable, and shutdown.
3. Add a distinct typed canonical `llm_pda_llm_research_request_v1`. Reuse the current request byte limit, sorted-key UTF-8 serialization, `ObservationContext`, `DataSourceRegistry`, and connector. Metadata retains the existing request/correlation/epoch/trial-token/Condition/config/selection digests, sequence/time, provider/model identity and timeout, and adds binding/catalog/library digests. Decision context contains only the opaque personalization kind, existing authorized scopes, catalog/library ID/version/digest, sorted eligible IDs, approved baseline IDs, and bounded operator-declared provider/model/policy artifact identities. Observations contain **only** explicitly selected source fields: frozen prep samples carry their existing schema/digest/time-zero/sequence-zero provenance, and any explicitly selected `sim.*` samples retain their TOR time/sequence. Do not put the raw Condition, `base_warning` text/modalities, participant/session identity, endpoint, credential/header, hidden reasoning, or any unselected field in this request. Record a canonical request digest and disclosed source-field manifest with preparation/sample digests; persist the exact selected-only observation snapshot locally as specified below, but never retain the full request body. The opaque catalog IDs assume the external recommender is separately provisioned with the same approved catalog; this task does not send arbitrary HMI parameters or define its model prompt.
4. Add exact `llm_pda_llm_research_response_v1` with all existing correlation/provider/model/config/Condition/selection/epoch/trial echoes plus binding/catalog/library digests. A typed immutable selection proposal contains `message_stimulus_id` only when message scope is authorized, `delivery_stimulus_id` only when delivery scope is authorized, and optional `research_provenance`. A required authorized ID cannot be omitted; an unauthorized one must be absent. IDs must be members of the frozen eligible approved sets, not merely present somewhere in the library. Strictly reject raw `message`, `modalities`, paths, HMI/world commands, extra keys, duplicate JSON keys, non-finite/deep/oversized values, wrong schema, wrong echo, or inconsistent library identity. Keep v1 response parsing/proposal tests unchanged and dispatch response validation by the **frozen local request mode**, never by an untrusted response's schema string.
5. Give `research_provenance` an exact small allowlist: `generation_id`, `policy_version`/`policy_digest`, `knowledge_base_version`/`knowledge_base_digest`, `prompt_version`/`prompt_digest`, `instruction_version`/`instruction_digest`, `model`, `deployment_id`, `stimulus_library_version`/`stimulus_library_digest`, `provider_response_id`, and `finish_reason`. IDs/versions/reasons are bounded safe tokens; digests are lowercase SHA-256; no nested arbitrary metadata, free text, chain of thought, or extra fields. Compare library/model/deployment and any operator-declared expected artifact version/digest against the frozen binding, rejecting mismatches. Absent optional artifact pairs mean unavailable/not used and stay absent in audit; do not invent RAG/policy facts. Mark provider-reported generation/response/finish identifiers as claims, not independently attested execution. A provider-reported digest does not prove which remote bytes ran unless the operator independently bound that deployment to the declared artifact.
6. Preserve the one-worker, one-request transport and all current timeout, byte, secret-echo, no-retry, stale and bounded-join gates. Extend pending state/completion with an immutable research-mode binding, frozen library snapshot, catalog/selection/preparation digests and authorized scopes. `poll()` performs the existing current-trial/Condition checks **and** matching binding/library/catalog/preparation identity before producing a typed research completion. The worker never reads USD/Kit/HMI/logger/library files; only the owner thread validates selections and resolves. A late, wrong-mode, wrong-library, changed-preparation or stale Condition response yields a sanitized rejection/stale event and no plan/HMI.
7. On the Kit thread, dispatch typed v1 development completions through the existing merger unchanged. For research completions, start from the captured base WarningPlan only as an envelope, take selected IDs for authorized scopes and frozen approved baseline IDs for the other side, and call TASK-0021 `resolve_stimuli_to_plan(...)` with the frozen library digest. Set independent message/delivery sources to the external provider ID or a neutral binding-source ID as applicable; append only validated research provenance, request/catalog/binding digests and a `selection_validated` fact to plan provenance. Commit `last_plan` and call HMI/logger only after local resolution succeeds. If a post-response resolver/asset check fails, emit a typed `resolution_rejected` result with a bounded code **before HMI**, rather than only printing an exception; never silently fall back to a raw/fixed warning. HMI remains unaware of catalog and policy logic.
8. Keep audit separate by stage and destination. In the **local participant trial event log**, add an exact typed `llm_pda_research_disclosure_v1` record for each queued research request, linked by correlation ID and canonical request digest. It contains only the bounded selected-source snapshot actually serialized into `observations`: for each selected source, its schema, source simulation time, source sequence, selected field names and exact selected values, plus a SHA-256 computed over the canonical selected-sample payload **excluding** the digest field itself. Deep-copy it from the immutable request/sample object before dispatch so later world changes cannot alter evidence. Reject the request if this typed record cannot be validated or safely recorded; do not send externally without its local disclosure evidence. This is **not** a full request body: it excludes request metadata, decision context, Condition, unselected observations, endpoint, credentials, headers, and participant/session identity fields. The surrounding local trial file keeps its existing separate participant identity and frozen preparation audit. Operational diagnostics retain only correlation, source-field manifest, disclosure/request digests, byte counts, stage/result codes, and bounded provider claims, never disclosed values or raw bodies. Continue stage events for response validation, local ID resolution, selected IDs/library/WAV digests, validated-before-HMI status, and exact WarningPlan plus HMI execution result. A queued/sent disclosure record proves the precise outbound values, not that the remote service received them; response evidence establishes that the remote side returned a correlated result. Extend typed event records or add a distinct research event schema rather than accept arbitrary logger dictionaries. Keep monitor snapshots selected-only, bounded, defensive and cleared by the existing lifecycle.

Implementation sequence: add pure binding/request/response/provenance validators and tests; add the operator pretrial seam and frozen snapshots; add mode-aware provider pending/response validation; add owner-thread resolver dispatch and stage audit; then run offline and Omniverse regression. No final study-condition mapping, policy, prompts or KB content is introduced.

### Alternatives considered

- Reusing v1 response with optional stimulus IDs would weaken exact v1 field guarantees and let remote schema choice affect execution; use a separate exact contract and local mode dispatch.
- Sending the whole Condition/base warning or full library text/HMI parameters in research requests would enlarge disclosure and undermine ID-only selection; send approved choice IDs and digests.
- Treating returned IDs as executable without local TASK-0021 resolution would bypass approval, audio-asset integrity and provenance checks.
- Creating another transport worker/SDK path would duplicate lifecycle, secret and stale-response controls; reuse the bounded existing worker.

### Affected modules/files

- Likely edits: `external_llm_contracts.py` (typed research request/proposal/events), `external_llm_sources.py` (research request builder and prep-only selection gate), `external_llm_provider.py` (frozen mode/binding pending state, exact v2 validator and stage events), `external_llm_connector.py` only if shared strict parsing needs additive support, `condition_manager.py`/`warning_decision.py` (typed completion dispatch and local resolver), `scenario_manager.py`/`study_service.py` (pretrial binding, snapshot lifecycle, TOR/completion seam), `experiment_logger.py` (typed research audit). TASK-0021 `warning_stimuli.py` should remain the validation/resolution authority; no HMI modality redesign.
- Add `tests/test_research_selection_contracts.py` and targeted provider/source/decision/scenario-manager/logger lifecycle tests; update `docs/EXTERNAL_LLM_PIPELINE.md`, `docs/EXPERIMENT_SCHEMA.md`, and TASK-0021 documentation only where integration facts change. Do not edit saved Conditions/Scenarios, USD, traffic, ego, or participant data.

### Technical sources / API assumptions

- Governing repository sources: `docs/EXTERNAL_LLM_PIPELINE.md`, `docs/WARNING_STIMULI.md`, `docs/EXPERIMENT_SCHEMA.md`, and the implementation files above. No new NVIDIA/Omniverse, PhysX, OpenUSD, or external model SDK API is assumed; the new path reuses current Kit-thread and transport seams. Current standard-library strict JSON and HTTP/SSL behavior remains in `external_llm_connector.py`. Verify the actual target Kit runtime in QA rather than infer it from offline Python.

### Risks and assumptions

- A reported policy/KB/prompt digest is only a validated provider assertion unless the operator has independently registered the expected artifact identity. The plan/log should distinguish operator-declared expected values from provider-reported values. Missing provenance must stay visibly missing; a study requiring it must not be marked research-ready by a generic default.
- The approved library is an independent dependency; TASK-0021 ships only an empty template. Synthetic approved fixtures suffice for deterministic QA, but real study operation requires researcher-approved message/delivery/audio entries and separately approved personalization policy/prompt/KB artifacts.
- Choice-list/request growth may hit the existing 1 MB configured request limit; reject before network submission with a sanitized code rather than truncate or silently reduce the eligible catalog. Canonicalizing and checking audio hashes on the Kit thread is bounded by TASK-0021's asset limits; runtime QA should measure TOR latency. Research-mode default disclosure can be prep-only, but an explicitly selected registered `sim.*` field is permitted and must be audited; no field is included by implication.
- Local selected-value retention is necessary to reconstruct exactly what was placed in a live `sim.*` request; manifests/digests alone cannot recover transient TOR values. It increases sensitivity of the participant trial file, so keep the existing non-overwriting local storage protections, strict selected-field/type/size bounds, and no copying of values into operational diagnostics. If local disclosure logging fails, fail closed before worker submission. Distinguish outbound bytes queued/sent from confirmed remote receipt in analysis.
- Researcher-controlled unresolved inputs: exact personalization-kind vocabulary for a study, disclosed source/field set (including whether any live `sim.*` facts are needed), eligible stimulus IDs, the explicit approved counterpart baseline ID for each one-scope mode, provider/model/deployment binding, policy/KB/prompt/instruction version/digest values, and any requirement that optional provenance fields become mandatory for that study. This task supplies contracts and validation, not scientific defaults or approval of those values. If a one-scope binding lacks its approved counterpart baseline, reject before START; never derive it from the Condition's raw warning or a library first entry.

### Required automated tests

- Pure contract tests: canonical request bytes/digest independent of input key order; exact selected prep and optional explicitly selected `sim.*` fields only; no raw base warning, unselected fields, participant/session ID, endpoint, credential/header or hidden reasoning; invalid/absent selected field, wrong library/eligible pair, missing explicit one-scope counterpart, bad kind/ID/digest, duplicates, size/depth/non-finite values fail before transport.
- Exact response tests: all correlation/config/Condition/selection/binding/catalog/library echoes, authorized-scope required IDs, unauthorized-scope absence, approved eligible-set membership, strict metadata allowlist/bounds/pair completeness, expected-artifact consistency, and rejection of raw message/modalities, world/HMI commands, unknown fields, malformed/late/secret-echo responses.
- Lifecycle tests: no worker/request for fixed/disabled or no research binding; v1 remains byte/semantics compatible; one worker/in-flight, minimum interval, delayed response, timeout, reset/abort/complete/Condition change/provider disable/shutdown and bounded join; stale research completion cannot repopulate monitor or produce a plan.
- Resolution/audit tests: message-only, delivery-only and both scopes combine returned/baseline approved IDs correctly; exact TASK-0021 plan provenance and WAV hash; post-gate resolution failure emits typed rejection with no HMI/last-plan mutation. For a live selected `sim.*` field changed immediately after TOR, the local typed disclosure event must retain the exact outbound value/schema/time/sequence and canonical disclosure/request digests, while excluding unselected fields, request metadata/body, secrets, and identity; operational NDJSON must retain manifest/digests only. Logging failure must prevent submission. Verify claimed versus expected research provenance, validation-before-HMI evidence, and non-overwriting files. Run the four repository root validation/build commands.

### Required Omniverse/runtime tests

- After independent offline PASS, execute the repository's minimal Omniverse smoke then full applicable regression because the task changes an architecture boundary and crosses provider, decision, logging and HMI handoff. Verify unchanged fixed/no-warning and v1 development behavior; research setup with frozen preparation and an approved QA library emits one bounded request and locally resolved WarningPlan, with the exact chosen IDs, library/WAV digests, source IDs, research provenance, visual/audio execution and log evidence.
- Use a controlled loopback research responder for message-only, delivery-only, both, delayed and rejected cases. Keep Kit updating during delayed transport; compare the responder's parsed `observations` byte-equivalent values against the local typed disclosure event, including selected transient `sim.*` time/sequence, and verify diagnostics contain only manifest/digests. Test wrong correlation/digest/model/catalog/library, unapproved/out-of-set IDs, raw parameters, extra/oversized/secret-echo fields, unavailable selected prep, changed profile/Condition/library, response after deadline, and resolution-time asset corruption. In each rejection, verify no HMI and a sanitized stage-specific event. Exercise three reset/abort/disable/re-enable cycles, worker shutdown/join, cleared monitor, and unique non-overwriting logs. Physical audio acceptance remains governed by TASK-0021's target-lab approval limits.

### Edge cases

- One-scope research selection must leave the other side at the explicitly researcher-supplied, approved local counterpart ID; absent counterpart or invalid message×delivery audio pair rejects before START/plan. No study-specific counterpart is inferred from legacy Condition warning fields.
- A full-library digest may change while version text stays the same; both request and response must bind to the exact frozen digest, and the selected WAV hash must remain in the final plan.
- A profile assigned after binding or a new Scenario preparation changes frozen preparation identity; require explicit revalidation/rebinding before START, never reuse a prior trial's disclosed values.
- Provider echo of valid IDs with false/extra provenance, wrong artifact pair, missing required selection or post-accept asset corruption must not become a successful plan. An accepted transport response is distinct from a validated, presented warning.

### Research handoff

`RECOMMEND_DESIGN_REVIEW`

## 8. Orchestrator design decision

**Decision:** APPROVED
**Approved design revision:** TASK-0022-R1
**Acceptance criteria frozen:** YES

Notes:

Approve Section 7's additive, explicit research-mode binding and strict ID-selection wire contract. TASK-0021 remains the sole local stimulus validation/resolution authority; v1 development behavior, Condition/Scenario semantics, and the existing connector/worker/stale gate remain protected. The selected-only disclosure event must be validated and committed to the local participant log before network submission, while operational diagnostics retain only manifests and digests. A response claiming IDs is never treated as HMI-ready until it passes correlation, scope, catalog/library and local resolution gates. Provider-reported policy/RAG/prompt fields are bounded claims, with operator-bound expected identities checked when supplied. No real stimuli, policy content, prompts, knowledge base, or study factors are authorized by this approval. Frozen Pre-QA anchor SHA-256 is independently supplied as `1f8c0317a45c8555f27ae9a671386c87a7c9b8d332e36eecc5a1b4ff8a1483d3`; Implementation must not derive it from candidate-controlled files.

## 9. Implementation record

**Implementation Agent status:** PENDING

### Files changed

- ...

### Implementation summary

...

### Tests added/updated

- ...

### Commands executed

- ...

Record concise commands/results here; keep raw logs and machine-generated reuse/checkpoint evidence in the
task's QA evidence location.

### Deviations / blockers

`None` or describe `DESIGN_BLOCKER`.

### Implementation handoff

`READY_FOR_QA: NO`

## 10. QA record

**QA Agent status:** PENDING
**QA cycle:** 0
**Overall verdict:** PENDING

Append a new QA-cycle subsection for each rerun. Preserve prior cycles and their evidence.

### Automated/offline validation

- ...

### Omniverse/runtime environment

- application/build: ...
- scene: `scenes/highway_v4_physics.usda`
- runtime test status: `PENDING | EXECUTED | NOT_EXECUTED`

### Regression tests

- ...

### Feature tests

- ...

### Edge/adversarial tests

- ...

### Evidence/logs

- Full raw logs/evidence path on disk: ...
- Concise handoff excerpt/run ID: ...

### Failure details

If PASS: `None`.

### Failure classification recommendation

`NONE | DESIGN_ERROR | API_ASSUMPTION_ERROR | IMPLEMENTATION_ERROR | REGRESSION_ERROR | TEST_ERROR | ENVIRONMENT_ERROR | FLAKY_BEHAVIOR | UNKNOWN`

## 11. Orchestrator routing decision

**Route:** PENDING

**QA-triggered repair/retry cycles used:** 0 / 3

**Retry circuit breaker:** OPEN

Reason/evidence:

...

Count the initial QA failure as zero. Increment once when dispatching the first specialist for each
QA-triggered rework; all Research/Implementation/QA handoffs within that rework are one cycle. If cycle 3
also ends in QA FAIL, set status to `HUMAN_REVIEW_REQUIRED`, set the breaker to `TRIPPED`, stop automatic
specialist dispatches, and wait for researcher direction.

## 12. Researcher handoff

**Ready for researcher:** NO

Release-candidate artifact:

...

Manual acceptance steps:

1. ...

## 13. Researcher decision

`PENDING | USER_ACCEPTED | USER_REJECTED`

Notes:

...
