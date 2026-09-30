# TASK-0022 - Constrained External Personalization Selection

**Status:** USER_ACCEPTED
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

- [x] AC-1. The constrained path uses a distinct versioned typed request/response contract and opt-in preparation boundary; existing v1 development behavior and Conditions remain semantically unchanged.
- [x] AC-2. The request contains only explicitly selected, validated context fields plus stable preparation, personalization-kind, approved catalog/choice identity, and bounded reproducibility metadata; no participant/session ID, credential, header, hidden reasoning, or unselected field is sent.
- [x] AC-3. The response accepts only validated approved message/delivery stimulus IDs and allowlisted bounded provenance. Arbitrary message text, HMI parameters, unknown fields, stale/mismatched catalog or correlation, and oversized/malformed data fail closed.
- [x] AC-4. Accepted IDs resolve against the prepared immutable stimulus-library snapshot into a WarningPlan before HMI. The plan and actual outcome retain selected IDs, library version/digest, independent selection sources, and sanitized research provenance.
- [x] AC-5. Existing asynchronous transport, finite bounds, stale-response/condition-digest gate, lifecycle invalidation, and no-silent-fallback behavior are preserved for both paths.
- [x] AC-6. A typed local trial event records the exact bounded selected-only values queued for disclosure, with source schema/time/sequence and canonical digest, before submission; sanitized operational audit records the field manifest/digests, provider/model/policy/RAG/prompt provenance, validation decision, selected IDs, and actual plan/HMI outcome without raw bodies or secrets.
- [x] AC-7. Required offline checks and independent Omniverse feature, regression, edge, and lifecycle QA pass before researcher handoff.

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

### Premerge Kit teardown investigation (2026-09-29; QA-only recommendation)

The premerge TASK-0015 reset probes `20260929T223243030Z-12ef04ccd8094042b1d51e5dff54c8c0` (cycle 0) and `20260929T224423398Z-eed3d0140ba94a3ba0f97fe4f6914ba4` (cycle 1 confidence) both recorded 3/3 probe checks PASS and `LLM_PDA_TASK0015 RUN_END ... status=PASS`, then failed during native Kit shutdown. The former logged `UJITSOAgent : Invalid result in inputHashesDone` and a Carbonite `TaskGroup::~TaskGroup ... Destroying busy TaskGroup!` assertion at about 7.1 s; the latter logged the same assertion after `UsdManager::initializeHydraEngineInstance` completed at 6.833 s, **after** renderer shutdown began at 6.790 s. In both, `omni.kit.renderer.init.plugin` reported that fast shutdown would delay waiting for GPU-foundation parallel startup. The companion passing run `20260929T224412365Z-b4ffe60948694fdd96e9f950218c8207` also requested fast shutdown but exited naturally, so that message alone does not prove failure. These observations point most strongly to a timing-sensitive Kit RTX/Hydra/Carbonite startup-versus-teardown race, not a demonstrated TASK-0022 production regression. The exact native TaskGroup owner remains unconfirmed. TASK-0021 cycle 2 recorded the same late-Hydra/assertion sequence; TASK-0011's prior controlled comparison found 0/5 candidate and 0/5 accepted-baseline reproductions and explicitly left attribution unresolved (`docs/tasks/completed/TASK-0011-f3-world-ownership-traffic.md`).

The QA-only probe at `docs/qa/evidence/TASK-0022/premerge_integration/task_0015_reset_probe.py` opens the scene in `corrected_failure()` (lines 343-349), runs quick checks, then stops the timeline, closes the stage, waits eight update ticks and immediately calls `post_uncancellable_quit()` (lines 389-401). Its failed runs ended at approximately 6.8-7.0 s, while a longer TASK-0022 Kit run recorded app-ready at 4.8 s, Hydra initialization at 6.9 s and RTX ready at 13.8 s. `is_app_ready()` or a fixed number of update ticks therefore does not establish renderer readiness. NVIDIA documents that `omni.kit.renderer.init` starts GPU resources in parallel by default on Windows ([renderer initialization overview](https://docs.omniverse.nvidia.com/kit/docs/omni.kit.renderer.init/1.0.1/Overview.html)); Kit's `postUncancellableQuit` evaluates shutdown on the next update ([IApp API](https://docs.omniverse.nvidia.com/kit/docs/carbonite/206.14/api/classomni_1_1kit_1_1IApp.html)). NVIDIA exposes `UsdContext.next_frame_async(viewport=None, n_frames=1)` to await a completed frame ([UsdContext API](https://docs.omniverse.nvidia.com/kit/docs/omni.usd/1.13.3/omni.usd/omni.usd.UsdContext.html)) and documents `StageRenderingEventType.NEW_FRAME` as an RTX readiness signal in its [streaming readiness sample](https://docs.omniverse.nvidia.com/ovas/latest/configuration/streaming-probes.html). The installed Kit `omni.usd-1.16.0` implements `next_frame_async` through an Events 2.0 `NEW_FRAME` observer in `D:/ov/kit-app-template/_build/windows-x86_64/release/extscache/omni.usd-1.16.0+698af100.wx64.r.cp312/omni/usd/_impl/__init__.py` (lines 140-165); the installed `omni.kit.viewport.ready-1.0.9` uses the same event at `omni/kit/viewport/ready/viewport_ready.py` (lines 283-292). The old `get_rendering_event_stream` API is deprecated in this installed `omni.usd` (line 175). NVIDIA's [Events 2.0 guide](https://docs.omniverse.nvidia.com/kit/docs/kit-manual/latest/guide/events.html) requires retaining and then releasing the observer guard.

For the one authorized further QA attempt, recommend a **QA-probe-only** bounded first-rendered-frame barrier immediately after the scene-open check in `corrected_failure()`, while the stage is still open and before its fast tests/quit. A minimal implementation is `await asyncio.wait_for(omni.usd.get_context().next_frame_async(), timeout=30.0)` with measured wait/result in probe evidence; alternatively use an explicit Events 2.0 `NEW_FRAME` observer with `try/finally` guard release. A missing frame must fail the probe on the timeout and still perform normal timeline/stage cleanup. Keep the existing wrapper's strict natural exit code 0, no timeout/forced termination, and no unexpected Error/Fatal/assertion gates; a clean probe marker alone remains insufficient. Do not suppress native log lines, alter the Kit experience to hide RTX, or change candidate production code on this evidence. This barrier is a supported mitigation hypothesis, not proof of the exact native defect; the next independent QA run must demonstrate whether it resolves the failure.

## 8. Orchestrator design decision

**Decision:** APPROVED
**Approved design revision:** TASK-0022-R1
**Acceptance criteria frozen:** YES

Notes:

Approve Section 7's additive, explicit research-mode binding and strict ID-selection wire contract. TASK-0021 remains the sole local stimulus validation/resolution authority; v1 development behavior, Condition/Scenario semantics, and the existing connector/worker/stale gate remain protected. The selected-only disclosure event must be validated and committed to the local participant log before network submission, while operational diagnostics retain only manifests and digests. A response claiming IDs is never treated as HMI-ready until it passes correlation, scope, catalog/library and local resolution gates. Provider-reported policy/RAG/prompt fields are bounded claims, with operator-bound expected identities checked when supplied. No real stimuli, policy content, prompts, knowledge base, or study factors are authorized by this approval. Frozen Pre-QA anchor SHA-256 is independently supplied as `1f8c0317a45c8555f27ae9a671386c87a7c9b8d332e36eecc5a1b4ff8a1483d3`; Implementation must not derive it from candidate-controlled files.

## 9. Implementation record

**Implementation Agent status:** READY_FOR_PRE_QA

### Files changed

- `research_selection.py` (new pure binding, request, response, disclosure contracts).
- `external_llm_contracts.py`, `external_llm_provider.py`, `warning_decision.py`, `condition_manager.py` (typed research path and local resolution).
- `experiment_logger.py`, `scenario_manager.py`, `study_service.py` (pretrial binding, selected-only durable disclosure, lifecycle and HMI audit).
- `docs/EXTERNAL_LLM_PIPELINE.md`, `docs/EXPERIMENT_SCHEMA.md`, `docs/WARNING_STIMULI.md`, and `tests/test_research_selection_contracts.py`.

### Implementation summary

Added an explicit pretrial research binding that freezes the active Condition and source selection, preparation/profile digests, approved catalog/library identity, eligible IDs and complete message/delivery pair bindings. The binding rejects disabled warnings, stale or unapproved choices, identity mismatches, more than 64 eligible pairs, and changed packaged assets; each distinct asset is verified once. Research request and response have distinct exact schemas: only selected observation values are disclosed, and only authorized eligible IDs can be returned. Optional provider provenance is bounded, paired where appropriate, and labeled as claims. A validated selected-only disclosure event is committed to the local trial event file before the existing asynchronous connector receives the request. The provider reuses the v1 worker, timeout, correlation, stale-response and secret-echo gates, while the Kit thread resolves returned IDs through the TASK-0021 snapshot before HMI. Typed stage events record rejection, validated selection, and actual HMI execution without full request/response bodies. Existing v1 development behavior and `warning_stimuli.py`/HMI remain unchanged.

### Tests added/updated

- Added 11 focused research contract/integration tests, including all five frozen `PREQA-003` through `PREQA-007` test method names. Cases cover exact disclosure, raw-field rejection, one-scope counterpart, before-submit commit, stale response, local resolution, eligible-pair cap, model/deployment identity, provider claims, both scopes, and typed resolution failure. Existing offline suite remains intact.

### Commands executed

- `python tools/validate_project.py` — PASS (`40` Python modules compiled; `8` scenarios; `5` conditions).
- `python tools/validate_usd_paths.py scenes/highway_v4_physics.usda` — PASS (USDA text fallback).
- `python -m unittest discover -s tests -v` — PASS (`310` tests).
- `python tools/build_extension.py` — PASS (`dist/llm_pda.simulator-0.8.0.zip`).
- `git diff --check` — PASS (no whitespace errors; Git reported only the manifest's CRLF normalization notice).

Record concise commands/results here; keep raw logs and machine-generated reuse/checkpoint evidence in the
task's QA evidence location.

### Deviations / blockers

None. The approved anchor was not edited or used to derive its expected digest. No Omniverse QA verdict is claimed.

### Implementation handoff

`READY_FOR_PRE_QA: YES`

## 10. QA record

**QA Agent status:** PASS
**QA cycle:** 4
**Overall verdict:** PASS

Append a new QA-cycle subsection for each rerun. Preserve prior cycles and their evidence.

### Cycle 0 — 2026-09-29 — FAIL / TEST_ERROR

### Automated/offline validation

- Independent approved-anchor replay: `PRE_QA_READY`, 26/26, using the independently supplied canonical SHA-256 `1f8c0317a45c8555f27ae9a671386c87a7c9b8d332e36eecc5a1b4ff8a1483d3` (`qa_cycle_0/independent_pre_qa.json`).
- Tier 1 PASS: all four required root commands (`validate_project.py`, `validate_usd_paths.py`, full unittest discovery: 310 tests, `build_extension.py`); full outputs in `qa_cycle_0/*.log`.

### Omniverse/runtime environment

- application/build: `D:\ov\kit-app-template\_build\windows-x86_64\release\kit\kit.exe`, `llmpda.sim.kit`; built `llm_pda.simulator-0.8.0` package staged under `qa_cycle_0/isolated/llm_pda.simulator` with QA-only synthetic library.
- scene: `scenes/highway_v4_physics.usda`
- runtime test status: Tier 2 EXECUTED/PASS; Tier 3 EXECUTED/FAIL (QA harness); Tier 4 NOT_EXECUTED under stop-at-first-failing-tier rule.

### Regression tests

- Tier 2 fresh Kit smoke PASS, run `20260929T212905009Z-14092a26ec0747dbae9a2c71dfcd46e6` (full run directory under `qa_cycle_0/kit_smoke`).
- Tier 3 baseline trials, deterministic reset, config/re-enable, external v1 default and HTTP loopback, and provider lifecycle PASS in six separately logged Kit runs under `qa_cycle_0/tier3_kit` (run prefixes `20260929T212939`, `213010`, `213024`, `213106`, `213137`, `213207`).

### Feature tests

- First official TASK-0022 research Kit probe wrapper FAIL, run `20260929T213650046Z-5c3a8bc3d0854f17bb0cf0dc52486c84`: QA-only assertion checked nonexistent `provenance.library_digest`; candidate had already committed selected-only disclosure before one loopback request and presented a resolved visual warning. Correct field is `provenance.stimulus_library_digest`.
- Two diagnostic QA-only harness reruns also wrapper FAIL: `20260929T213749912Z-4e306403172445198228e8c9c08687aa` read the loopback disclosure list before the server thread filled it; `20260929T213823019Z-ce7d772db06e4860aab64ac705b7efcc` incorrectly required no HMI before an intentionally undelayed delivery response. No candidate assertion failure was established by these harness errors.
- Corrected diagnostic probe PASS with 32 checks, run `20260929T213854001Z-0841f98b98614a9587b05b20cb18b27a`; this is diagnostic evidence only and does not convert cycle 0 to PASS. It exercised message-only, delivery-only, both, delayed HTTP response, exact isolated candidate import path, durable selected-only disclosure, ID resolution, HMI, exact synthetic WAV hash, and non-overwriting logs. The delivery trial's saved HMI event records `approved_audio_playback_call_succeeded=true`, matching the selected WAV hash and no backend error; this establishes software playback-call success, not physical audibility.

### Edge/adversarial tests

- NOT_EXECUTED: Tier 4 wrong echoes/IDs/raw fields/secret echoes, stale responses, asset corruption, reset/abort/disable/re-enable cycles and confidence gate. Stop required after the first official Tier 3 FAIL.

### Evidence/logs

- Full raw logs, per-run probe and wrapper JSON: `docs/qa/evidence/TASK-0022/qa_cycle_0/`; each Kit run has a copied complete `kit_run.log`.
- Concise handoff: first failing official run `20260929T213650046Z-5c3a8bc3d0854f17bb0cf0dc52486c84`; `AssertionError: message_chosen_ids_provenance` due to QA-only wrong field name. Exact imported candidate source was the isolated current package.

### Failure details

Tier 3 test harness failed after valid candidate behavior; no production-code repair was made. The QA protocol requires stopping and issuing FAIL for this cycle. Corrected diagnostic runs are preserved separately for Orchestrator retry routing.

### Failure classification recommendation

`TEST_ERROR` (recommendation to Orchestrator; cycle verdict remains FAIL).

### Cycle 1 — 2026-09-29 — FAIL / FLAKY_BEHAVIOR

**Independent anchor and candidate:** Replayed `TASK-0022-v1.json` using the independently supplied expected SHA-256 `1f8c0317a45c8555f27ae9a671386c87a7c9b8d332e36eecc5a1b4ff8a1483d3`; `PRE_QA_READY`, 26/26, same candidate obligation digest. Current source SHA-256 for all eight changed implementation modules matches the isolated package used in cycle 0. Source, test, documentation, package, and QA harness file hashes and timestamps are recorded in `qa_cycle_1/candidate_fingerprint.json`; every changed implementation/test/doc file predates cycle-0 runtime. Cycle 1 reran the required gates and did not claim `PASS_REUSED` for them.

**Tier 1 and smoke:** All four root validation/build commands exited 0, including 310 tests; complete logs under `qa_cycle_1/`. Fresh Kit smoke PASS, run `20260929T214432576Z-d74dfb94671c438bb6b025e7a59c3f2b`.

**Tier 3 feature and regression:** Corrected research feature probe was the first official Tier 3 retry and PASS (32 checks, clean Kit exit), run `20260929T214504101Z-e7487660645448828be8150133989d13`. It used the current isolated candidate package, QA-only synthetic approved library and controlled HTTP loopback for message-only, delivery-only, both, delayed response, durable selected-only disclosure before request, local resolution/HMI, exact selected WAV hash, and unique trial logs. TASK-0015 baseline regression PASS, run `20260929T214551876Z-ee2683a3326b456abeadd408e8bc3592`.

**First failing check:** TASK-0015 reset regression run `20260929T214617107Z-2b056367542f4bd6b11f30d287287216`, Kit PID `26576`, wrapper **FAIL**. Its Python probe reported PASS and `RUN_END status=PASS`, including deterministic reset during HMI. During native renderer/plugin teardown at `2026-09-29T21:46:24Z`, Kit asserted `carb::tasking::TaskGroup::~TaskGroup(): Assertion (empty()) failed: Destroying busy TaskGroup!` at `TaskingUtils.h:367` and exited `-1073741819`. No Kit process remained. The same native shutdown assertion occurred in TASK-0021 cycle 2 and its narrow repeat passed under the same candidate then; that precedent supports an intermittent Kit teardown classification. This cycle's failure remains a real runtime/wrapper FAIL; the evidence does not establish a TASK-0022 Python implementation assertion failure.

**Stop and evidence:** Remaining Tier 3 regressions, Tier 4 adversarial/lifecycle checks, and final confidence gate are `NOT_EXECUTED` under the stop-at-first-failing-tier rule. Full copied Kit logs, probe/wrapper JSON, launcher outputs and offline logs are under `docs/qa/evidence/TASK-0022/qa_cycle_1/`. No production repair or anchor edit was made. Classification recommendation to Orchestrator: `FLAKY_BEHAVIOR` (native Kit teardown); overall QA cycle 1 verdict: **FAIL**.

### Cycle 2 — 2026-09-29 — FAIL / TEST_ERROR

**Independent gate and reuse:** Replayed the frozen R1 anchor with independently supplied SHA-256 `1f8c0317a45c8555f27ae9a671386c87a7c9b8d332e36eecc5a1b4ff8a1483d3`; `PRE_QA_READY`, 26/26. All 15 implementation/test/doc/package/harness SHA-256 fingerprints match cycle 1. Scene, Kit executable and experience hashes and pre-cycle timestamps are captured in `qa_cycle_2/runtime_dependency_fingerprint.json`. Cycle-1 Tier 1 (four exit-0 commands, 310 tests), fresh Kit smoke, 32-check research feature probe, and TASK-0015 baseline regression are `PASS_REUSED`, with machine-readable source run/log, candidate fingerprint, dependency and digest provenance in `qa_cycle_2/pass_reused_checkpoints.json`. They are not claimed as newly executed cycle-2 PASS.

**Tier 3:** The exact previously failed TASK-0015 reset regression passed with clean Kit exit, run `20260929T214928112Z-5f5648b6f9694a25aa9f7db3a769512d`. Remaining full-applicable configuration/re-enable, external v1 default, external v1 HTTP loopback, and provider lifecycle regressions each passed with clean wrappers, runs `20260929T214957024Z-c30918b60ed44f3e921bd9fc83dccce1`, `20260929T215028279Z-242aeaf2269d4ed79d51681de5671e06`, `20260929T215054313Z-61aa107030a14a74b60de39be6c21479`, and `20260929T215111472Z-6822d6ee87e145b0abc5439c6de956a8`.

**Tier 4 completed before failure:** TASK-0022 research adversarial Kit probe PASS, 62 checks, run `20260929T215407382Z-864dbce0a1a5471482afa4859b9db734`. It rejected wrong correlation/catalog/library/model, unapproved IDs, raw HMI fields, extra/oversized/secret-echo data, missing selection and false provenance; checked post-binding WAV corruption, stale reset/abort response, local selected-only disclosure before each request, no HMI on rejection, sanitized typed events, missing counterpart/preparation, and profile rebind. External v1 lifecycle Tier 4 PASS (56 checks), run `20260929T215457593Z-83ef9f72b6214a51805709a29e771f4a`; provider lifecycle Tier 4 PASS (18 checks), run `20260929T215526682Z-cadc8dc47fe046d090494f41b3cc0e26`.

**First failing Tier 4 check:** TASK-0015 reset Tier 4 run `20260929T215537981Z-beaddff3799a41fc9865a27f29c2a816` wrapper/probe **FAIL**, process exit 1, at `reenable_no_duplicate_ui_or_callback`: expected one new editor, one visible window and subscription; observed `enable=True, editors=0, windows=1`. Earlier checks in the same probe passed, including disable-during-run shutdown. Kit log records the extension's new `on_startup` and `Startup completed successfully` with one visible window. The QA-only probe imported `se.ScenarioEditor` before disabling the extension and used `find_editors(se.ScenarioEditor)` with `isinstance` after re-enable; reloading the module changes class identity, so that stale class can miss the new editor. This is a QA instrumentation defect, not evidence that zero editors exist. The official wrapper failure remains a cycle FAIL. The probe must reacquire the current class after each re-enable for a future retry; no probe correction or rerun occurred within cycle 2.

**Stop and evidence:** Final confidence gate and any further Tier 4 cases are `NOT_EXECUTED` under the first-failing-tier rule. Full Kit logs, probe/wrapper JSON, QA-only scripts, fingerprint and reuse evidence are under `docs/qa/evidence/TASK-0022/qa_cycle_2/`. No production code or frozen anchor changed. Classification recommendation to Orchestrator: `TEST_ERROR`; overall QA cycle 2 verdict: **FAIL**.

### Cycle 3 — 2026-09-29 — FAIL / TEST_ERROR

**Independent trust and reuse:** Replayed `TASK-0022-v1.json` with the independently supplied expected canonical SHA-256 `1f8c0317a45c8555f27ae9a671386c87a7c9b8d332e36eecc5a1b4ff8a1483d3`; `PRE_QA_READY`, 26/26, same candidate obligations. All 15 candidate and prior-harness hashes matched cycle 1, all three scene/Kit/experience hashes matched cycle 2, and 14/15 QA probe/runner hashes matched cycle 2. The sole intentional difference was the QA-only TASK-0015 reset Tier-4 probe: SHA-256 `cf0303f57a6329054b1dfe3f3690bd4594fbd8222874e631e86e66d2ffa4c06e` -> `29b565fdb20ee50fdd99762d01899467a26b49c43b762d8bf87b25a2347181d8`. It now discovers active editors across module generations and reacquires the current `ScenarioEditor` class after re-enable; the one-editor, one-window, one-subscription and repeated-reload gates remain exact. Ten unaffected Tier-1/smoke/Tier-3/Tier-4 PASS checkpoints are `PASS_REUSED` with per-check source run, SHA-256, dependency and digest evidence in `qa_cycle_3/pass_reused_checkpoints.json`, not described as newly executed.

**Previously failed Tier 4 check:** Corrected TASK-0015 reset/re-enable Kit probe PASS, all 16 checks, clean exit and zero unexpected error lines, run `20260929T220058110Z-3cf7f480220148f38042c4373b4449a7`. The formerly failing `reenable_no_duplicate_ui_or_callback` now observed exactly one live current-generation editor and one visible window, and the repeated re-enable gate observed the same after two more cycles. Cycle-2 wrapper FAIL and its raw logs remain preserved.

**Completed acceptance coverage:** The unaffected full applicable baseline, fixed/no-warning, configuration, external v1, HTTP loopback, provider lifecycle and research feature checks passed in cycles 1/2 and were reused only under the verified fingerprints above. Cycle-2 TASK-0022 research adversarial Kit probe (62 checks), external lifecycle (56), and provider lifecycle (18) remain valid PASS checkpoints. They cover selected-only durable disclosure before loopback request; bounded ID-only response, strict correlation/catalog/library/model/provenance rejection; local approved-library resolution before HMI; exact selected WAV digest and software playback-call outcome; no HMI on rejection or asset corruption; stale reset/abort/timeout and three provider lifecycle cycles; no operational secret/identity disclosure; and non-overwriting trial files. No real participant stimulus was used.

**Pre-supplemental confidence checks:** Two more corrected TASK-0015 Tier-4 full reload runs PASS with clean exits (`20260929T220200238Z-093bcbca82ba436e9fb6f84b62b2fa07`, `20260929T220221687Z-ea19b4361d6749f8ac2a76927a34ecd7`); provider lifecycle repeat PASS (`20260929T220242759Z-8f9472723f9c4dac94f57260c7b7bf53`); current research feature repeat PASS, 32 checks (`20260929T220253754Z-8fb8410e1b2f4eaa821eb461aed8bc67`). Its delivery-only and both-scope participant events record `approved_audio_playback_call_succeeded=true`, backend `approved_audio=true`, null failure category and exact selected WAV SHA-256 `963059a6682d16659402204d207e458a5be4adf44f49a3d6d827fdaa066b9296`. This verifies software playback-call success, not physical audibility. All these wrappers exited 0 with no unexpected Kit errors or residual Kit process.

**Supplemental required edge audit and first failure:** Final review identified three explicit research-mode Kit edge obligations not exercised in the earlier Tier-4 probe: changed local Condition and same-version changed library before START, and a response after its deadline. Official supplemental run `20260929T220803454Z-92b5c1d1e4ff49b98561bc4684b2297a` passed all 12 Python assertions: both stale bindings rejected before request, and the late response produced a typed rejection with no HMI. Nevertheless, its **wrapper FAIL** is authoritative: the QA-only localhost responder caught `BrokenPipeError` and `ConnectionResetError` but omitted Windows `ConnectionAbortedError`. Writing the intentionally late response to the already closed socket emitted `ConnectionAbortedError [WinError 10053]` and an unexpected Kit stderr traceback at `2026-09-29T22:08:11Z`; Kit itself exited 0 and the Python probe emitted `RUN_END status=PASS`. This is a QA harness error, not an established candidate implementation failure. The preceding confidence checks remain PASS evidence but do not convert the failed wrapper to PASS. QA stopped without correcting or rerunning the supplemental probe. The post-supplemental final confidence gate is `NOT_EXECUTED`.

**Evidence and verdict:** Full Kit logs, probes/wrappers, anchor replay, fingerprints, PASS_REUSED records, confidence results and the failed supplemental wrapper are under `docs/qa/evidence/TASK-0022/qa_cycle_3/`, with cycles 0–2 retained. No production code or frozen anchor was changed. Classification recommendation to Orchestrator: `TEST_ERROR`; cycle 3 overall verdict: **FAIL**. This final automatic retry exhausts the 3/3 QA-triggered counter; Orchestrator owns circuit-breaker and human-review routing. Researcher manual Omniverse acceptance was not reached.

### Cycle 4 — 2026-09-29 — PASS (researcher-authorized additional QA-only cycle)

**Independent trust and checkpoint audit:** Replayed frozen `TASK-0022-v1.json` using the independently supplied expected canonical SHA-256 `1f8c0317a45c8555f27ae9a671386c87a7c9b8d332e36eecc5a1b4ff8a1483d3`; `PRE_QA_READY`, 26/26. All 15 candidate/prior-harness hashes match the earlier candidate, all three scene/Kit/experience hashes match, and 8/9 current QA-only probe/runner hashes match cycle 3. The sole difference is the authorized supplemental localhost probe correction, SHA-256 `461683ad50504c2889d51ee51d5d711c9b40d2e35e72dcea838a6ea76423a4df` -> `e8d7bb2c1ca64580cd332d5bf61e25bb7020b9c71f257556dd78b975c0cf638c`. It catches Windows `ConnectionAbortedError` alongside other closed-socket errors only while the deliberately late response is armed; unrelated socket exceptions remain visible. The wrapper's unexpected-error gate was unchanged. Eleven unaffected Tier-1/smoke/Tier-3/Tier-4 PASS checkpoints are `PASS_REUSED` with per-check source run, fingerprint, dependency and digest provenance in `qa_cycle_4/pass_reused_checkpoints.json`; none is described as newly executed in cycle 4.

**Exact failed Tier-4 probe rerun:** Official supplemental Kit run `20260929T221756567Z-00b2ab5182c34aa287aab6884cd4a07f` **PASS**, all 12 Python assertions, clean Kit exit 0, zero unexpected log errors and no residual Kit process. It verified changed local Condition rejects before START/request, same-version changed library digest rejects before START/request, and a response after deadline logs `external_llm_timeout` then `external_llm_stale` with no HMI. The local disclosure preceded the controlled loopback request and the typed audit excluded secrets/identity. Cycle-3 wrapper FAIL remains preserved and is not relabeled.

**Final simulator-side confidence:** QA synthetic library bytes were restored exactly after the mutation test. Controlled-loopback TASK-0022 research feature probe `20260929T221903353Z-0451a32c30f74639886620cef17865e3` **PASS**, 32 checks, clean Kit exit 0 and zero unexpected errors. Message-only, delivery-only and both scopes resolved approved IDs locally, retained exact library/WAV digests, presented HMI and wrote unique trial logs. Delivery-only and both participant events record `approved_audio_playback_call_succeeded=true`, backend `approved_audio=true`, null failure category and selected WAV SHA-256 `963059a6682d16659402204d207e458a5be4adf44f49a3d6d827fdaa066b9296`. This verifies software playback-call success, not physical audibility. Earlier adversarial and three-cycle provider lifecycle gates remain valid under the unchanged fingerprints. Per researcher instruction, no live external-provider integration was attempted; the controlled localhost responder covers simulator-side request/response behavior.

**Evidence and verdict:** Full current Kit logs, probe and wrapper JSON, independent anchor replay, candidate/runtime/QA-probe comparisons and checkpoint reuse evidence are under `docs/qa/evidence/TASK-0022/qa_cycle_4/`. Cycles 0–3, including all FAIL logs, remain intact. No production code or frozen anchor was edited. All applicable scoped QA tiers and the post-supplemental confidence gate pass; cycle 4 overall verdict: **PASS**. Researcher manual Omniverse acceptance remains a separate release gate.

### Premerge integration QA — cycle 0 — 2026-09-29 — FAIL / FLAKY_BEHAVIOR

**Scope and provenance:** This is a separate researcher-requested verification of the combined TASK-0021 + TASK-0022 tree before either branch merges to main; it does not revise either earlier task QA PASS or consume a QA-triggered retry. Clean branch `codex/task-0022-constrained-personalization` at `5536d1ffbfeb007bd7cafbaa0574b06799c8ee9a` has tree `baa3ff7597d006fad42b894218d923f12614d372`; TASK-0021 tip `0c38ee022e98fbec932745acd917ef5ce0bdbeeb` is an ancestor, and refreshed `origin/main` `564aac86d1cab14efac368964c74d5e43270b3de` is the merge base. The new build ZIP SHA-256 is `c84dbc70f1f44c569c87e8a82c8c1b88016aebcdd4c1d2b9eb23cabbc6eab334`. The isolated Kit feature package adds only a QA synthetic library to that ZIP; all 40 packaged Python files are byte-identical to current extension source. Source hashes and fixture bytes are recorded in `premerge_integration/source_fingerprint.json` and `package_provenance.json`. No earlier runtime result was substituted for a fresh required check.

**Tier 1 and Tier 2:** All four fresh repository-root checks PASS with exit 0: `python tools/validate_project.py`, `python tools/validate_usd_paths.py scenes/highway_v4_physics.usda`, `python -m unittest discover -s tests -v` (310 tests), and `python tools/build_extension.py`. Fresh Kit smoke PASS with clean wrapper, source/scene/control/log validation and shutdown, run `20260929T222843500Z-4597e110008547689e895fdf0982f4bd` using `D:\ov\kit-app-template\_build\windows-x86_64\release\kit\kit.exe`, `llmpda.sim.kit`, and `scenes/highway_v4_physics.usda`. Complete command and Kit logs are under `docs/qa/evidence/TASK-0022/premerge_integration/`.

**Tier 3 before failure:** Current combined-build TASK-0021 synthetic warning-library Kit probe PASS, 33/33, run `20260929T223047401Z-d6e0ff283df64216b69f3e959d12179c`, covering exact ZIP/WAV bytes, visual/tone/speech/composite resolution, software playback-call outcome, truthful HMI logging, and stop/reset behavior. Current combined-build TASK-0022 research Kit probe PASS, 32/32, run `20260929T223111851Z-9acc05e0cf564c4a9d9f9d8f576b4893`, covering selected-only disclosure before controlled localhost request, ID-only correlation, local library resolution/HMI, exact synthetic WAV provenance and non-overwriting logs for message, delivery and both scopes. TASK-0015 baseline regression PASS, run `20260929T223217809Z-d02b5966a242479c9549ef8d1d18c966`. Each wrapper exited 0 with no unexpected Kit errors. Synthetic entries are not participant-approved stimuli; software playback-call success does not establish physical audibility.

**First failing check and strict stop:** TASK-0015 Tier-3 reset-during-HMI regression run `20260929T223243030Z-12ef04ccd8094042b1d51e5dff54c8c0` has **wrapper FAIL**. Its Python probe passed all 3 assertions, including deterministic reset, and emitted `RUN_END status=PASS`; then Kit logged `[Error] [omni.ujitso] UJITSOAgent : Invalid result in inputHashesDone` and native `carb::tasking::TaskGroup::~TaskGroup(): Assertion (empty()) failed: Destroying busy TaskGroup!` at `2026-09-29T22:32:50Z`. Kit exited `-1073741819`; no residual Kit process remained. Full raw `kit_run.log`, probe/wrapper JSON and launcher log are preserved in that run directory. The same native shutdown pattern occurred intermittently in earlier TASK-0021 and TASK-0022 QA cycles; no candidate Python assertion failure is established. Classification recommendation to Orchestrator: `FLAKY_BEHAVIOR`. The failing wrapper controls this **premerge overall FAIL**. Remaining Tier-3 configuration, external v1 and provider lifecycle regressions, all Tier-4 adversarial/lifecycle checks and any final confidence gate are `NOT_EXECUTED` under the first-failing-tier rule. No production or approved-anchor file was changed; no merge or push was performed.

### Premerge integration QA — cycle 1 — 2026-09-29 — FAIL / FLAKY_BEHAVIOR

**Targeted-resume trust:** This is the Orchestrator-dispatched premerge retry 1/3, not a revision of TASK-0022's completed feature QA. Independent `premerge_integration/cycle1/reuse_audit.json` verifies unchanged combined HEAD `5536d1ffbfeb007bd7cafbaa0574b06799c8ee9a` and tree `baa3ff7597d006fad42b894218d923f12614d372`; clean production paths; Task-21/22 source hashes; all 40 isolated package Python files byte-identical to source; exact fresh-build and QA-only synthetic ZIP and fixture hashes; unchanged Kit executable, experience and scene hashes; and source wrapper/probe/raw-log provenance. Cycle-0 Tier 1 four exit-0 commands (310 unit tests), fresh Kit smoke run `20260929T222843500Z-4597e110008547689e895fdf0982f4bd`, TASK-0021 33/33 run `20260929T223047401Z-d6e0ff283df64216b69f3e959d12179c`, TASK-0022 32/32 run `20260929T223111851Z-9acc05e0cf564c4a9d9f9d8f576b4893`, and TASK-0015 baseline run `20260929T223217809Z-d02b5966a242479c9549ef8d1d18c966` are `PASS_REUSED` under that audit, not newly executed cycle-1 checks. The cycle-0 failed reset is not reused as a PASS.

**Previously failed Tier-3 check and remaining regression:** The exact TASK-0015 reset-during-HMI probe passed its wrapper and natural Kit exit in run `20260929T223718226Z-e83c7928718645c8bc32924703d78ab0`. Fresh TASK-0016 configuration/re-enable, TASK-0017 external v1 default, TASK-0017 HTTP loopback, and TASK-0018 provider lifecycle regressions also passed clean wrappers, respectively `20260929T223748543Z-88d3b45aced04d2e8557c71303fbe189`, `20260929T223819904Z-8994afacde424f25931bf5762acd183d`, `20260929T223844976Z-1b93a3a28f234cf2b5e6a0c0ae1f29ff`, and `20260929T223902099Z-d870ee15984a4becb98b2bcdcf347586`. No live external provider was available or claimed; the HTTP checks used controlled localhost.

**Tier 4:** Fresh TASK-0021 synthetic-library stimulus/audio edge probe PASS 39/39, `20260929T223956876Z-20f33239e76f412a9e5ff5a0c0abe862`; TASK-0022 adversarial constrained selection PASS 62/62, `20260929T224018358Z-aa74388c75e94e999292911cc3c67bc0`; changed-Condition/library and late-response supplemental PASS 12/12, `20260929T224051286Z-f351f81b38cb42fb9e9404ca3998393e`. Legacy TASK-0015 reset/re-enable, TASK-0016 config, TASK-0017 default and HTTP lifecycle, and TASK-0018 provider lifecycle edge probes passed 16/16, 27/27, 56/56, 56/56, and 18/18 checks in runs `20260929T224131218Z-e9745b8c29ec480284ddf0c34b496f55`, `20260929T224152424Z-1030c5a39e914b6cae3a1c2270c9eb4e`, `20260929T224217673Z-5fd26e9864124d208d1d4a7d1f277a66`, `20260929T224247839Z-249df35f8f7442259bbf0477aecd0eb0`, and `20260929T224316948Z-b70ff55416414f69be2d2d1ca032808c`. All Tier-3/4 wrappers exited 0 with no unexpected Kit errors or residual Kit process. The post-edge package and synthetic fixture integrity audit passed. Software playback-call success is not a physical audibility or participant-stimulus approval claim.

**Final confidence failure and verdict:** The first additional TASK-0015 reset/shutdown repetition passed, `20260929T224412365Z-b4ffe60948694fdd96e9f950218c8207`. The second repetition, run `20260929T224423398Z-eed3d0140ba94a3ba0f97fe4f6914ba4`, passed all three Python checks, including deterministic reset, and emitted `RUN_END status=PASS`; then Kit PID `16164` presented the native `carb::tasking::TaskGroup::~TaskGroup(): Assertion (empty()) failed: Destroying busy TaskGroup!` at `2026-09-29T22:44:30Z`. After correlating its command line with that run ID, QA terminated only the asserted process; the wrapper then copied the complete Kit log. Its final wrapper is **FAIL**, exit `-1`, with the assertion in `kit_run.log`, no residual Kit process, and 3/3 probe PASS. This is a real wrapper/runtime failure after probe completion; evidence does not establish a candidate Python assertion failure. The earlier same-signature cycle-0 failure and intervening clean runs support `FLAKY_BEHAVIOR` as the classification recommendation, without claiming the underlying native cause is resolved. Later TASK-0021/TASK-0022 feature confidence probes are `NOT_EXECUTED` under strict stop. Overall premerge integration cycle-1 verdict: **FAIL**. Full launchers, wrappers, probes, raw Kit logs, fingerprints and machine-readable verdict are under `docs/qa/evidence/TASK-0022/premerge_integration/`; cycle-0 FAIL remains intact. No production or anchor edit, merge or push occurred.

### Premerge integration QA — cycle 2 — 2026-09-29 — PASS (researcher-authorized final focused attempt)

**Candidate and checkpoint audit:** This is a distinct premerge integration retry on the unchanged combined TASK-0021 + TASK-0022 tree, HEAD `5536d1ffbfeb007bd7cafbaa0574b06799c8ee9a`, tree `baa3ff7597d006fad42b894218d923f12614d372`; no production or anchor artifact changed. Independent audits before and after the sole Kit run both PASS and have identical SHA-256 (`7F1AAEDEC700DA47AC4FEF2F48101A34EFF5E7AA30651966FAB65988F1FD094B`). They verify clean production paths, exact TASK-0021/22 source and 40/40 isolated package Python bytes, build and QA synthetic ZIP/fixture hashes, Kit executable/experience/scene hashes, the Orchestrator-approved QA-only probe and launcher hashes, and each prior PASS checkpoint's wrapper/probe/full-log identity and intended source. Audits are `premerge_integration/cycle2/preflight_reuse_audit.json` and `post_run_reuse_audit.json`; the approved harness delta/hashes are in `cycle2/harness_prep.json`. Cycle-0 Tier-1 four root checks (310 unit tests), Tier-2 smoke, and cycle-0/1 eight Tier-3 and eight Tier-4 PASS Kit wrappers are `PASS_REUSED` under this independent provenance, not newly executed in cycle 2. Both earlier premerge FAIL cycles and their logs remain preserved and are not reclassified.

**Sole fresh Kit check:** The researcher-authorized focused TASK-0015 Tier-3 reset-during-HMI/quit probe ran once as `20260929T225830535Z-26157f496e824a698682c1d7b2b209ac` through `run_task_0015_reset_frame_ready.ps1 -Tier 3`. After the scene-open check, the installed `omni.usd` next-frame awaitable completed in `7.687 s` under its `30 s` timeout while the stage remained open. The probe recorded explicit `corrected_failure_frame_ready` PASS and deterministic reset PASS, 4/4 checks total. Its `RUN_START` and `RUN_END status=PASS` markers were present; wrapper **PASS**, natural Kit exit `0`, no timeout or forced termination, zero unexpected Kit error lines and no residual Kit process. The complete 925,168-byte `kit_run.log` SHA-256 is `1941FBC77D659CD1B4BF617E56443589FAEF132D188ADFD1F45F82E2DCD4D1C0`; probe, wrapper and launcher evidence are under `docs/qa/evidence/TASK-0022/premerge_integration/`. No other Kit probe or full-matrix rerun was launched in this final attempt.

**Verdict and limits:** The independently valid Tier-1 through Tier-4 PASS checkpoints plus the clean focused reset/quit reproduction satisfy the requested simulator-side combined premerge gate. Overall premerge integration cycle-2 verdict: **PASS**; machine-readable result is `premerge_integration/cycle2/premerge_verdict.json`. The earlier native `TaskGroup` assertion's owning component and root cause remain unproven, and this clean run does not prove it cannot recur. No live personalization provider exists; localhost checks establish the simulator-side contract only. Synthetic library entries are not participant-approved stimuli, and successful software playback calls do not establish physical audibility. No production repair, merge or push was performed; researcher manual acceptance and release decisions remain separate.

## 11. Orchestrator routing decision

**Route:** Implementation `READY_FOR_PRE_QA` -> independently anchored `PRE_QA_READY` -> QA cycle 0 `FAIL / TEST_ERROR` -> QA-only cycle 1 `FAIL / FLAKY_BEHAVIOR` -> QA-only cycle 2 `FAIL / TEST_ERROR` -> QA-only cycle 3 `FAIL / TEST_ERROR` -> `HUMAN_REVIEW_REQUIRED` -> researcher-authorized QA-only cycle 4 `PASS` -> `QA_PASSED`

**QA-triggered repair/retry cycles used:** 4 / 4 (three automatic; one additional cycle explicitly authorized by the researcher on 2026-09-29)

**Retry circuit breaker:** TRIPPED for automatic dispatch; explicit researcher authorization permits cycle 4 only

Reason/evidence:

The Orchestrator verified the approved read-only TASK-0022-R1 anchor with the independently supplied canonical SHA-256 `1f8c0317a45c8555f27ae9a671386c87a7c9b8d332e36eecc5a1b4ff8a1483d3` and ran the frozen gate on the implementation candidate. Result: `PRE_QA_READY`, 26/26 required obligations, no failures, exit 0. Machine-readable evidence: `docs/qa/evidence/TASK-0022/pre_qa_readiness.json`. The candidate changes no protected scientific/physical/HMI/library paths in the anchor. QA cycle 0 is authorized; the repair/retry counter remains 0/3.

Cycle 0 ended `FAIL / TEST_ERROR` because the QA probe asserted an incorrect provenance field and its early diagnostic reruns contained QA-only synchronization and HMI-timing assumptions. A corrected diagnostic probe passed 32 checks. QA stopped before Tier 4 and preserved all official evidence under `docs/qa/evidence/TASK-0022/qa_cycle_0/`. No production artifact or approved anchor changed. The Orchestrator classified this as a QA-only harness correction and dispatched cycle 1 to Omniverse QA; the retry counter increments once here, at dispatch. QA must independently verify candidate and checkpoint fingerprints, run the corrected probe as an official check, then finish remaining required tiers. Previous failures remain part of the audit record.

Cycle 1's corrected official task-22 research probe passed 32 checks, but the TASK-0015 reset regression wrapper failed when Kit asserted `Destroying busy TaskGroup!` during native teardown after its Python probe and `RUN_END` marker had passed. The user observed the same modal for PID 26576; the process has exited. The assertion also occurred intermittently in TASK-0021 QA, where a narrow unchanged-candidate repeat passed. I classify this cycle as `FLAKY_BEHAVIOR`, with no established task-22 production defect, and dispatch QA-only cycle 2 to reproduce that exact reset regression under the unchanged candidate. The retry counter increments to 2/3 at this dispatch. Preserve the failed run, verify candidate/checkpoint fingerprints independently, and continue through remaining required tiers only after the failing regression passes cleanly. A repeat failure ends cycle 2 immediately.

Cycle 2 repeated the exact TASK-0015 reset regression with a clean Kit exit, passed all remaining Tier 3 regressions, and passed the task-22 research, external v1, and provider-lifecycle Tier 4 probes. The TASK-0015 reload Tier 4 probe then failed its editor-count assertion: it retained the pre-disable `ScenarioEditor` class object for an `isinstance` query after extension reload. Kit reported a new successful startup and one visible window. I classify this cycle `TEST_ERROR`; the official FAIL and full run evidence remain under `docs/qa/evidence/TASK-0022/qa_cycle_2/`. No candidate or anchor changed. I dispatch QA-only cycle 3 to correct the stale-class instrumentation and rerun the failing probe, retaining an explicit one-editor/one-window/one-subscription ownership check. The retry counter increments to 3/3 at dispatch. QA must independently verify candidate and reused checkpoint fingerprints, finish all outstanding tests and the final confidence gate, and stop on first failure. If cycle 3 ends FAIL, the circuit breaker trips and the task moves to `HUMAN_REVIEW_REQUIRED` without further automatic specialist dispatch.

Cycle 3's corrected reload probe and confidence repeats passed, and the added research edge probe passed all 12 in-simulator assertions for changed Condition/library before START and a late response. Its official wrapper nevertheless failed because the QA-only localhost server emitted an uncaught Windows `ConnectionAbortedError [WinError 10053]` while the deliberately late response was being abandoned. Kit itself exited 0. QA correctly issued `FAIL / TEST_ERROR`, preserved the official run under `docs/qa/evidence/TASK-0022/qa_cycle_3/`, and stopped before subsequent confidence checks. No candidate implementation defect was established. With 3/3 QA-triggered retries used, I trip the circuit breaker and set `HUMAN_REVIEW_REQUIRED`. No further Research, Implementation, or QA dispatch is authorized automatically. The researcher may explicitly authorize another QA-only run after correcting the loopback exception handling, or give another direction; the failed wrapper cannot be reclassified as PASS.

Researcher override on 2026-09-29: the researcher explicitly authorized **one more repair cycle for this same task**, after diagnosis and role-appropriate routing. I inspected the official cycle-3 supplemental probe and wrapper before dispatch. Its QA-only `Gateway.Handler.do_POST` catches `BrokenPipeError` and `ConnectionResetError` around a deliberately delayed response, but Windows raised `ConnectionAbortedError [WinError 10053]` from `wfile.write`, which escaped to Kit stderr and caused the strict wrapper FAIL. The 12/12 in-simulator assertions, late-response rejection/no-HMI checks, `RUN_END status=PASS`, and Kit exit 0 support `TEST_ERROR`; no production or approved-anchor change is indicated. This authorization permits exactly cycle 4 and does not reset or erase the earlier counter/failures. I dispatch Omniverse QA alone to make a narrowly scoped QA-harness correction, preserve the strict unexpected-error gate, independently verify candidate/checkpoint fingerprints and frozen anchor, rerun the failed supplemental check officially, and complete remaining confidence checks only if earlier tiers pass. A cycle-4 FAIL returns to `HUMAN_REVIEW_REQUIRED` without another automatic dispatch.

The researcher also clarified that no live external personalization system currently exists and authorized skipping or reducing tests that depend on one. Cycle 4 therefore uses the synthetic localhost provider solely to verify the simulator-side contract and may reuse independently fingerprinted earlier PASS checkpoints. No live-provider integration claim or extra broad external-system testing is required; the failed official wrapper still needs a clean corrected rerun, and required simulator/runtime gates remain in force.

Cycle 4 PASS: independent frozen-anchor replay returned `PRE_QA_READY` 26/26; all candidate and runtime dependency hashes matched prior checkpoints. QA corrected only the synthetic loopback responder for the expected Windows closed-socket exception, retained the strict wrapper error gate, and reran the exact failed supplemental probe officially: 12/12 assertions, clean Kit exit, no unexpected stderr. The controlled-loopback research feature confidence run also passed 32/32 checks. Earlier relevant Tier 1–4 PASS checkpoints were reused only with recorded fingerprint/dependency provenance. Full cycle-4 evidence remains on disk under `docs/qa/evidence/TASK-0022/qa_cycle_4/`; cycles 0–3 FAIL evidence remains intact. I accept the independent QA PASS and move the task to `QA_PASSED`. No live provider, actual participant stimuli, or physical audio audibility was tested or claimed. Researcher manual acceptance remains pending, and the automatic retry breaker does not authorize any further cycle.

Premerge integration routing on 2026-09-29: the researcher separately requested QA of the exact combined TASK-0021 + TASK-0022 tree before merging either branch. This verification is distinct from the already completed task-22 feature QA. The first premerge cycle failed at the TASK-0015 reset regression: all three Python assertions and `RUN_END` passed, then Kit emitted `UJITSOAgent` and `Destroying busy TaskGroup!` native shutdown errors and exited `-1073741819`. QA correctly stopped before later tiers. The same native shutdown signature occurred intermittently during the prior task QA, and no candidate Python failure was established. I classify this premerge result `FLAKY_BEHAVIOR` and dispatch Omniverse QA to reproduce the exact reset regression on the unchanged combined tree, then finish outstanding tiers only after a clean wrapper PASS. This is premerge integration QA retry 1/3; it does not reset or erase the task-22 feature QA counter or any failed run. No production edits, merge, or push are authorized until premerge QA issues PASS. Reused checkpoints require independently verified source, dependency, and evidence fingerprints.

Premerge integration cycle 1 passed the full outstanding Tier 3 and Tier 4 matrix but failed during a second, identical TASK-0015 reset confidence run. The probe again passed 3/3 and emitted `RUN_END PASS`; native RTX/Hydra/Carbonite shutdown asserted `Destroying busy TaskGroup!` in PID 16164. QA stopped and preserved the run. The researcher explicitly asked to fix the issue and try only once more if needed, without rerunning everything. Task-specific Research/Solution review found the strongest supported cause to be Kit's fast quit overlapping parallel renderer startup, while the exact NVIDIA task-group owner remains unproven. I approve a QA-only bounded first-frame readiness barrier in a copied TASK-0015 probe: after successful scene open, await one official `UsdContext.next_frame_async()` completion with a 30-second wall-clock timeout, record elapsed/readiness, fail on timeout, and preserve normal cleanup, natural-zero-exit and unexpected-error wrapper gates. QA prepared `task_0015_reset_frame_ready_probe.py` and its launcher without running Kit; I reviewed the narrow diff, installed API and static Python/PowerShell parse evidence in `premerge_integration/cycle2/harness_prep.json`. No production or approved-anchor artifact changes. I dispatch exactly one focused premerge QA attempt (retry 2/3 by integration accounting, but the researcher's final allowed run); independently reverify source, fixture, Kit and prior PASS checkpoint fingerprints, run only the corrected reset/quit probe, and reuse the previously passed matrix if its provenance remains valid. Any failure stops the merge and requires renewed researcher direction; no automatic rerun follows.

Premerge integration cycle 2 PASS: independent preflight and post-run audits agree on unchanged candidate, package, fixture, Kit, scene, probe, and earlier PASS checkpoint hashes. The only fresh Kit run used the corrected QA-only reset probe: rendered-frame readiness completed in 7.687 seconds, all 4/4 probe checks passed, Kit exited naturally with code 0, and the wrapper found zero unexpected errors or residual process. QA issued overall premerge PASS with prior Tier 1–4 checkpoints explicitly marked `PASS_REUSED`. I accept this bounded combined-tree QA verdict for the researcher's requested merge, preserving both earlier premerge FAILs and the limitation that the native NVIDIA task-group owner is unproven and a clean run does not prove nonrecurrence. This authorizes integration of the unchanged production tree into `main`; it does not claim live-provider integration, physical audibility, or a validated release tag.

Count the initial QA failure as zero. Increment once when dispatching the first specialist for each
QA-triggered rework; all Research/Implementation/QA handoffs within that rework are one cycle. If cycle 3
also ends in QA FAIL, set status to `HUMAN_REVIEW_REQUIRED`, set the breaker to `TRIPPED`, stop automatic
specialist dispatches, and wait for researcher direction.

## 12. Researcher handoff

**Ready for researcher:** YES — simulator-side feature review and controlled testing may begin after independent QA PASS. Live-provider integration and researcher acceptance are pending.

Release-candidate artifact: none assembled in this task. The tested development package is `dist/llm_pda.simulator-0.8.0.zip` (SHA-256 `c84dbc70f1f44c569c87e8a82c8c1b88016aebcdd4c1d2b9eb23cabbc6eab334`); it is not a validated release.

Manual acceptance steps:

1. Review the opt-in research binding and selected-only request/response contract in `docs/EXTERNAL_LLM_PIPELINE.md` and `docs/WARNING_STIMULI.md` against the intended study workflow.
2. When a live personalization provider and researcher-approved message/delivery library exist, prepare a trial, bind the approved catalog, and run the intended Omniverse/lab acceptance trials. Verify locally resolved IDs, library digest, disclosure, provider provenance, and recorded HMI outcome.
3. Accept or reject the behavior after those manual trials. Only a separately assembled release candidate that passes the release process may be merged or tagged as a validated release.

## 13. Researcher decision

`USER_ACCEPTED`

Notes:

After QA PASS and the researcher handoff, the researcher explicitly accepted and marked TASK-0022 completed on 2026-09-30. This records acceptance of the QA-approved simulator-side capability; it does not claim a live provider, participant-approved stimuli, or physical audio validation was tested. No validated release tag is implied.
