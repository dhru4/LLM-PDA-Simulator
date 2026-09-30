# TASK-0024 - Prepared warning execution at TOR

**Status:** USER_ACCEPTED
**Created:** 2026-09-30
**Owner:** Orchestrator
**Baseline version:** v0.8.0 plus accepted TASK-0021–0023; branch point `6fa35ae90c048a7e349485630b4a718a70fb57dd`
**Branch:** `codex/task-0024-prepared-tor-execution`

## 1. Researcher request

Make the runtime warning path for a prepared trial execute the already frozen WarningPlan immediately when TOR occurs: `TOR -> retrieve frozen plan -> HMI`. START must reject a missing, failed, incomplete, or stale preparation, including changes to Condition, profile, scenario/preparation context, approved stimulus library, provider policy, or other bound inputs. Keep the generic asynchronous provider system for an explicitly selected legacy/live development or research mode, but never silently fall back from prepared mode to live generation. Apply the prepared path to fixed and externally personalized warnings. Preserve takeover/control-authority behavior independently of warning selection. Link the prepared-plan digest to the plan sent to HMI and to actual backend execution in logs. A trial must continue if the external service becomes unavailable after successful preparation. Do not introduce study-cell assumptions. The researcher requires a new branch, no commit unless the task succeeds, and no merge to `main` even if it succeeds.

The researcher subsequently added an in-trial capability to send traffic context to an external LLM before TOR and let a validated response replace the existing prepared warning when needed. A response that requires no update leaves the existing plan in force. The researcher explicitly directed this update capability to be implemented in TASK-0024. TOR must still execute a frozen local plan without a service wait, and this task must not grant the external system vehicle-control authority.

## 2. Purpose / user value

Remove provider/network latency and availability from the TOR warning execution boundary for research-grade trials while preserving explicit live decision capability and comparable fixed/personalized runtime behavior. Allow an authorized traffic-context update to replace the local plan before TOR without moving network work into TOR.

## 3. Classification and scope

**task_class:** `CLASS_C`
**classification_rationale:** Safety-adjacent simulator-core runtime and experimental timing boundary across START, TOR, provider lifecycle, HMI, and logs; full design and independent Omniverse QA are required.
**allow_list_pattern_id:** `N/A`
**allow_list_pattern_version:** `N/A`
**affected_domains:** warning execution mode, START eligibility, TOR warning routing, prepared artifact validity and in-trial revision, selected traffic disclosure, external provider separation, HMI/log provenance, tests and architecture documentation.
**protected_domains:** takeover authority/release semantics, Scenario and Condition JSON meanings, authorized personalization scopes, fixed/disabled and explicit live development behavior, participant data, traffic, PhysX ego, read-only perception, reset/shutdown.
**expected_file_scope:** Targeted simulator runtime modules under `extension/llm_pda.simulator/llm_pda_simulator/`, focused tests under `tests/`, architecture/external-pipeline/test documentation, this manifest and QA evidence. Exact files await Research.
**known_pattern_reused:** `None`

### In scope

- Explicit prepared/frozen versus legacy/explicit live warning execution modes without silent transition between them.
- START guard and pre-START staleness validation for prepared mode.
- TOR fast path consuming only the frozen WarningPlan and preserving existing vehicle handoff.
- Provenance linking preparation digest, HMI input, and actual backend execution.
- Deterministic fixed and personalized prepared paths, service-loss resilience, failure/edge testing and independent runtime QA.
- An explicit in-trial pre-TOR update request using authorized read-only traffic context, with a validated keep-or-replace result committed as a new frozen plan before TOR.

### Out of scope

- Removing the generic asynchronous provider framework or defining final study conditions/counterbalancing.
- New warning wording, intensity, prompts, knowledge-base scope, personalization policy, or safety-relevant vehicle behavior.
- Reinterpreting existing saved Scenario/Condition JSON or silently enabling live mode.
- External vehicle-control commands, study-specific traffic sampling times or final experimental-cell logic.

## 4. Protected baseline behavior

- HMI executes a complete WarningPlan; it does not choose a Condition or stimulus.
- TOR continues to request takeover and release automation according to the existing control-authority lifecycle.
- Explicit provider requests retain strict authorization, response validation, correlation, disclosure, and bounded worker/shutdown behavior.
- Fixed/no-warning paths remain network-free; requested personalization never silently becomes fixed or live.
- Logs record actual HMI/backend outcomes with non-overwriting participant files and no raw provider bodies or secrets.
- Deterministic reset, re-enable, and shutdown leave no stale warnings, callbacks, or workers.

## 5. Researcher-controlled decisions

Study-cell assignments, which warning components a study personalizes, participant wording, HMI intensity, prompts/knowledge-base content, provider policy, and safety-relevant vehicle behavior remain researcher-controlled. This task makes no such choices.

## 6. Acceptance criteria

- [ ] AC-1. A prepared trial has an explicit execution mode with one current, complete, validated frozen WarningPlan; START rejects all other prepared-mode states and performs current-input staleness checks before timeline or vehicle start.
- [ ] AC-2. At TOR in prepared mode, no provider submission, poll, wait, transport, generation, or fallback is required; the frozen plan is copied/validated for HMI without delaying vehicle handoff.
- [ ] AC-3. Fixed and externally personalized prepared warnings use the same TOR execution path and produce equivalent preparation-to-HMI provenance shape.
- [ ] AC-4. Explicit legacy/live external decision mode remains available under a clear operator-controlled distinction, with no silent entry from prepared mode or changed saved Condition semantics.
- [ ] AC-5. A provider becoming unavailable after PREPARED does not prevent START or change TOR HMI output when all bound preparation inputs remain current.
- [ ] AC-6. Changing any bound preparation input before START marks/rejects the artifact as stale; an unprepared or failed requested personalization blocks START without making a TOR-time request.
- [ ] AC-7. Trial events link the immutable prepared-plan digest to the exact plan passed to HMI and the actual visual/audio/tactile backend execution result; mismatches or incomplete execution are visible, never reported as success.
- [ ] AC-8. Takeover/control authority, event ordering, reset, abort, completion, shutdown, and non-overwriting logs retain their prior behavior.
- [ ] AC-9. All required root validators, focused tests, and independent Omniverse feature/regression/edge QA pass, including delayed/unavailable provider after preparation and explicit live-mode regressions.
- [ ] AC-10. During an active prepared trial, an explicit pre-TOR update may disclose only authorized traffic fields through the bounded provider interface; a validated keep result retains the current frozen plan and a validated replacement is atomically frozen before TOR with a new digest and revision link.
- [ ] AC-11. A pending, failed, malformed, unauthorized, or late update never mutates the plan at TOR or after TOR. The simulator executes the last valid frozen plan, records the update outcome and exact plan revision used, and does not silently describe an update failure as a provider decision to keep.
- [ ] AC-12. Update timing and authorization remain explicit and study-neutral; external output cannot command traffic, ego control, takeover thresholds, HMI backends, or arbitrary participant-facing text outside approved scopes/stimuli.

### Frozen Pre-QA obligations

**pre_qa_schema:** `llm_pda_pre_qa_v1`
**pre_qa_obligations_frozen:** YES
**pre_qa_freeze_authority:** Orchestrator approval TASK-0024-R1
**pre_qa_task_revision:** `TASK-0024-R1`
**pre_qa_source_commit:** `6fa35ae90c048a7e349485630b4a718a70fb57dd`
**pre_qa_researcher_approval_reference:** `TASK-0024-REQUEST-AND-TRAFFIC-UPDATE-2026-09-30`
**pre_qa_obligation_digest:** `106096eb3b0e7cbc3b6a8ba8e61d308c0c820113dd9c812e54d2f5d6d06cdc7d`

Approved read-only anchor path: `docs/qa/pre_qa_anchors/TASK-0024-v1.json`.
Expected canonical anchor SHA-256: supplied independently by the Orchestrator; never trusted or defaulted from candidate files.

```json
{
  "schema": "llm_pda_pre_qa_v1",
  "task_id": "TASK-0024",
  "obligations": [
    {
      "requirement_id": "PREQA-001",
      "description": "Prepared TOR execution tests pass",
      "verification_type": "test_passes",
      "target": "discover:tests/test_prepared_warning_execution.py",
      "required": true
    },
    {
      "requirement_id": "PREQA-002",
      "description": "START rejects missing or stale prepared warning",
      "verification_type": "test_exists",
      "target": "tests/test_prepared_warning_execution.py#test_start_requires_current_prepared_warning",
      "required": true
    },
    {
      "requirement_id": "PREQA-003",
      "description": "Prepared TOR consumes a sealed plan without provider work",
      "verification_type": "test_exists",
      "target": "tests/test_prepared_warning_execution.py#test_prepared_tor_uses_sealed_plan_without_provider",
      "required": true
    },
    {
      "requirement_id": "PREQA-004",
      "description": "Provider outage after preparation does not prevent prepared execution",
      "verification_type": "test_exists",
      "target": "tests/test_prepared_warning_execution.py#test_service_outage_after_preparation_keeps_frozen_plan",
      "required": true
    },
    {
      "requirement_id": "PREQA-005",
      "description": "Explicit live mode remains separate from prepared mode",
      "verification_type": "test_exists",
      "target": "tests/test_prepared_warning_execution.py#test_explicit_live_mode_is_isolated",
      "required": true
    },
    {
      "requirement_id": "PREQA-006",
      "description": "Traffic update keep and approved replacement are distinct",
      "verification_type": "test_exists",
      "target": "tests/test_prepared_warning_execution.py#test_traffic_update_keep_and_replace_before_tor",
      "required": true
    },
    {
      "requirement_id": "PREQA-007",
      "description": "Traffic disclosure is durable before update submission",
      "verification_type": "test_exists",
      "target": "tests/test_prepared_warning_execution.py#test_selected_traffic_disclosure_precedes_update_submit",
      "required": true
    },
    {
      "requirement_id": "PREQA-008",
      "description": "Late or invalid update retains the last frozen revision",
      "verification_type": "test_exists",
      "target": "tests/test_prepared_warning_execution.py#test_late_invalid_update_retains_last_frozen_revision",
      "required": true
    },
    {
      "requirement_id": "PREQA-009",
      "description": "Execution log links prepared digest, HMI input and backend result",
      "verification_type": "test_exists",
      "target": "tests/test_prepared_warning_execution.py#test_execution_digest_and_backend_outcome_are_linked",
      "required": true
    },
    {
      "requirement_id": "PREQA-010",
      "description": "Warning preparation regression passes",
      "verification_type": "test_passes",
      "target": "discover:tests/test_warning_preparation.py",
      "required": true
    },
    {
      "requirement_id": "PREQA-011",
      "description": "External provider regression passes",
      "verification_type": "test_passes",
      "target": "discover:tests/test_external_llm_provider.py",
      "required": true
    },
    {
      "requirement_id": "PREQA-012",
      "description": "New versioned update contract module exists",
      "verification_type": "file_exists",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/warning_update_contracts.py",
      "required": true
    },
    {
      "requirement_id": "PREQA-013",
      "description": "Warning execution architecture documentation exists",
      "verification_type": "file_exists",
      "target": "docs/ARCHITECTURE.md",
      "required": true
    },
    {
      "requirement_id": "PREQA-014",
      "description": "Traffic update and external pipeline documentation exists",
      "verification_type": "file_exists",
      "target": "docs/EXTERNAL_LLM_PIPELINE.md",
      "required": true
    },
    {
      "requirement_id": "PREQA-015",
      "description": "Condition scientific schema remains unchanged",
      "verification_type": "path_unchanged",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/condition_model.py",
      "reference": "6fa35ae90c048a7e349485630b4a718a70fb57dd",
      "required": true
    },
    {
      "requirement_id": "PREQA-016",
      "description": "Scenario scientific schema remains unchanged",
      "verification_type": "path_unchanged",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/scenario_model.py",
      "reference": "6fa35ae90c048a7e349485630b4a718a70fb57dd",
      "required": true
    },
    {
      "requirement_id": "PREQA-017",
      "description": "PhysX ego control implementation remains unchanged",
      "verification_type": "path_unchanged",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/ego_controller.py",
      "reference": "6fa35ae90c048a7e349485630b4a718a70fb57dd",
      "required": true
    },
    {
      "requirement_id": "PREQA-018",
      "description": "Deterministic traffic implementation remains unchanged",
      "verification_type": "path_unchanged",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/traffic_provider.py",
      "reference": "6fa35ae90c048a7e349485630b4a718a70fb57dd",
      "required": true
    },
    {
      "requirement_id": "PREQA-019",
      "description": "Read-only perception implementation remains unchanged",
      "verification_type": "path_unchanged",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/perception.py",
      "reference": "6fa35ae90c048a7e349485630b4a718a70fb57dd",
      "required": true
    },
    {
      "requirement_id": "PREQA-020",
      "description": "Saved USD scene remains unchanged",
      "verification_type": "path_unchanged",
      "target": "scenes/highway_v4_physics.usda",
      "reference": "6fa35ae90c048a7e349485630b4a718a70fb57dd",
      "required": true
    },
    {
      "requirement_id": "PREQA-021",
      "description": "Pre-QA trust harness remains unchanged",
      "verification_type": "path_unchanged",
      "target": "tools/qa/qa_harness.py",
      "reference": "6fa35ae90c048a7e349485630b4a718a70fb57dd",
      "required": true
    }
  ]
}
```

## 7. Research / Solution Design

**Research Agent status:** RECOMMEND_DESIGN_REVIEW

### Current implementation relevant to task

TASK-0023 added `WarningPreparation` and `FrozenWarning`: `finish()` checks plan shape/Condition, stores canonical plan/input bytes and SHA-256 digests, and `plan_copy()` checks the frozen plan digest. `ScenarioManager.run()` already rejects a non-`PREPARED` status before reset/automation/timeline. The UI also compares draft Scenario/Condition/provider-policy digests before `run()`. Fixed and external preparations converge on this artifact.

The remaining gap is at the execution boundary. `trigger_tor()` calls `prepared_warning()`, which calls `preparation_status()` and recomputes `_warning_inputs()`; that looks up the provider and reloads the installed stimulus library. `_validate_research_binding_current()` additionally calls provider `readiness()`. Thus provider availability or library access can still prevent an already-started trial's TOR, and the exception occurs **before** `trial_state.tor()` and `request_takeover()`. `_on_update()` invokes `_drain_external_decision()` on every update, even during a prepared running trial; it polls the provider and flushes provider events. TOR also calls `mark_external_hmi_execution()` and `_flush_external_events()` after HMI. The participant `warning_plan` event embeds preparation audit, plan and HMI record, but it does not explicitly compare the frozen digest with the exact HMI input/returned plan or compute a complete backend outcome. `HMIManager.present_warning_plan()` reports individual `backend_status` values; its `presented` flag can be true when an ordinary requested backend failed. Prior to TASK-0023 (`6fa35ae^`), START activated the external trial and TOR built/submitted a live decision; that code is a compatibility reference, not permission to default to live mode.

### Recommended solution

1. Add a **warning execution mode** separate from the existing `RuntimeMode` (the latter governs participant/developer control authority). Use two explicit values, e.g. `PREPARED` and `LIVE_EXTERNAL`. Select it per trial through `ScenarioManager.prepare_trial`/`StudyService` and a small experimenter control. Default is `PREPARED`; never infer live from a failed preparation, provider ID, or loaded Condition. Keep mode out of existing Scenario, Condition, and experiment-configuration JSON, and log the chosen mode in trial metadata. Reject mode change during a running/logging trial; switching modes while idle invalidates any prepared execution seal. `LIVE_EXTERNAL` requires an explicitly configured external provider and a Condition with authorized personalization scope. It restores the earlier asynchronous TOR request path and its provider epoch/correlation/disclosure/strict gate, including research-ID selection when explicitly bound. It does not permit a fixed fallback. Fixed and no-warning Conditions use the prepared mode.
2. At prepared START, do all dynamic current-input checks **once, before** `reset_all()`, automation start or `timeline.play()`: Scenario/preparation digest, full Condition/scopes/selection, profile, binding/library digest and approved IDs, provider **configuration/policy digest**, captured context, and draft GUI inputs. Require exactly one `PREPARED` artifact for the current generation, digest-valid canonical plan/input bytes, complete WarningPlan and matching Condition. Research binding checks should compare frozen identities and installed library bytes, but must not call provider readiness/network/credential health after `PREPARED`; service availability is not a bound policy change. A provider configuration replacement/disable still stales or rejects. Seal the original artifact as revision 0 in a running-trial warning slot with generation/input digest, plan digest, copied audit and trial identity. Reject missing/failed/stale/incomplete preparations before moving the vehicle. Do not revive one by silently preparing at START or TOR. RESET of the same prepared trial restores revision 0 and clears update transients; new preparation, mode switch, abort, completion and shutdown clear the running slot. Recheck immediately before play if any START-side operation can invalidate it.
3. In prepared `trigger_tor()`, close the local update-acceptance gate at method entry and consume only the current slot revision: digest-checked `plan_copy()`, then `HMIManager.present_warning_plan(copy, time_s)`. No `prepared_warning()`/`preparation_status()`/`_warning_inputs()`, provider submission, polling, waiting, selection resolution or installed-library load at TOR. A completion processed on the Kit thread **before** entry may commit; one processed after entry is late even if its transport finished earlier. The local HMI may still verify a selected packaged WAV at playback; a missing/tampered asset is recorded as backend failure, never replaced. Keep takeover request and release independent from warning execution: a corrupt slot, HMI exception, or log/audit exception must be visibly recorded as a warning failure and cannot skip the existing control-authority release/finally path. Keep normal TOR state/event order and next-frame MANUAL transition. No provider audit callback sits on prepared TOR's critical path.
4. Implement each traffic update as an **explicit, operator/API-triggered, pre-TOR request** on an active `PREPARED` trial: e.g. `StudyService.request_pre_tor_warning_update()` -> `ScenarioManager.request_pre_tor_warning_update()`. It is never auto-scheduled by Scenario JSON or submitted by TOR. Reject if not running, wrong mode, TOR gate closed, another update is pending, the provider's existing minimum interval has not elapsed, no authorized personalization scope, no current research binding/approved library, or no explicitly selected traffic fields. Sequential operator requests may create successive revisions; each request binds the exact current parent revision and the existing one-in-flight limit. Select only Condition-authorized fields from `sim.front_vehicle.v1` and/or `sim.lane_context.v1`; capture one read-only `perception.snapshot()`/`ObservationContext` on the Kit thread at that call and fail closed on unavailable/malformed selected data. Do not send unselected ego/profile/traffic fields or arbitrary USD state. The call returns a sanitized request state/correlation, not a plan. The operator chooses *when* to call it; this design adds no study sampling time or automatic trigger. A future timed trigger requires separate researcher approval.
5. Add a separate versioned provider-neutral update contract, not a reinterpretation of `llm_pda_llm_request_v1`/`llm_pda_llm_research_response_v1`. The existing research response requires selected IDs and has no `keep` action. The new bounded canonical request carries exact mode/epoch/trial token/correlation/sequence, Condition/selection/config/binding/catalog/library digests, current frozen revision/digest, and selected traffic samples with source schemas/timestamps/digests; no participant/session identity, endpoint, credentials, raw Condition, or vehicle command. Its exact response echoes those identities and has one typed tagged result: `keep` with no stimuli, or `replace` with only the Condition-authorized message/delivery approved stimulus IDs and bounded allowlisted provenance. Reject unknown fields, unsolicited scope, unauthorized IDs, mixed keep/replace, stale revision/epoch, duplicate keys, oversized/non-finite values, secret echoes and late deadline. Expose a typed terminal outcome (`keep`, `replace`, `timeout`, `reject`, `transport_error`, `stale`) to the Kit-thread owner in addition to sanitized provider diagnostics; a missing completion must never be inferred as `keep`. Use the existing single bounded worker, transport limits, one-in-flight rule and no retry; extend the provider entry point for this request rather than adding a second worker or provider-specific world access. Preserve the old live/development and pretrial research contracts unchanged.
6. For `replace`, resolve IDs on the Kit thread against the already frozen approved catalog/library snapshot, using explicit baseline counterpart IDs for an unpersonalized scope. Check the fully formed WarningPlan against the active Condition and existing `WarningPreparation.finish()`-equivalent structural/scope rules **before** committing. Construct a fresh immutable revision with parent digest, original preparation generation/input digest, new plan digest, correlation/request/disclosure/sample digests and revision number; atomically swap the running slot only if mode/trial/epoch/Condition/current parent revision still match and the pre-TOR gate is open. Never mutate revision 0 or the active slot in place. `keep` leaves the slot untouched and logs a validated provider choice. A rejected/malformed/timeout/transport/asset-resolution/pending-at-TOR result leaves the last valid revision in force and has a distinct reason from `keep`; after TOR, abort, reset, completion or shutdown, invalidate ownership and discard late output. This is an explicit researcher-requested no-update behavior, never described as a successful provider choice or a fallback to fixed/live generation. A provider outage after START leaves revision 0 executable.
7. Drain asynchronous completions during stopped pretrial `PREPARING`, during an active prepared trial **only while its explicit update is pending**, or during the explicitly selected live mode. Stop routine provider polling in a running prepared trial without a request. `reset_all(preserve_warning=True)` invalidates provider epoch while preserving the original local artifact; the request method activates a new provider trial identity only when called, so START never needs service health. Rebind the disclosure sink for an active trial to `record_research_disclosure` (pretrial preparation used `record_pretrial_research_disclosure`), and require a durable selected-only disclosure commit before enqueueing the update request. Lifecycle invalidation/shutdown still drains sanitized provider events; late completions cannot replace a slot. Live mode uses a separate TOR/update branch with the prior asynchronous behavior, and a pending live response never drives prepared HMI.
8. Add a local warning execution audit shared by fixed and personalized prepared warnings. Record at START mode, generation, original plan digest and input digest. Record update request/selected sample manifest and digest, disclosure commit, keep/reject/timeout/late/accepted replacement, parent and new revision digests, and `none_requested` or `pending_at_tor` when applicable. At TOR, compute canonical SHA-256 of the exact plan object passed to HMI, compare it to the current frozen revision digest, and compare the returned HMI record's `warning_plan` to that input. Persist those results with the existing `warning_plan` event, revision lineage, selected plan provenance, time, modality `backend_status`, and an explicit `execution_complete`/failure reason. For enabled modalities, completion requires every requested backend call to report success; for disabled warnings, `not_applicable` is valid rather than false success. Preserve existing `presented` meaning if compatibility requires it, but never use it alone to claim full delivery. An HMI exception or plan mismatch yields a failed/incomplete event. The local participant log is authoritative; provider operational audit is sanitized/fail-safe and cannot gate HMI or takeover. Preserve non-overwriting disclosure/log behavior and no raw bodies/secrets.

**Proposed sequence:** introduce mode and START revision-0 seal; add the explicit traffic-update contract/selected disclosure and pure revision validator; wire one pending request plus Kit-thread atomic commit/cutoff; remove dynamic prepared TOR/provider polling and restore isolated live branch; add execution-integrity audit; update operator UI/docs and focused tests; then all root checks and independent Omniverse QA. Orchestrator must freeze exact Pre-QA obligations before Implementation.

### Alternatives considered

- Keep `prepared_warning()` at TOR and make its recheck less strict: rejected because any mutable provider/library access can fail after START and block takeover.
- Cache the live provider output but keep polling during a prepared trial: rejected because prepared execution would still depend on provider lifecycle and add frame work unrelated to HMI.
- Change saved Condition JSON to encode the mode: rejected because existing experimental Condition semantics must remain stable; the mode is an operator runtime choice.
- Suppress all post-START asset checks: rejected because an approved WAV can change or disappear; the backend must report actual playback failure rather than claim delivery.
- Reuse the exact existing research response schema for traffic updates: rejected because it requires IDs for enabled scopes and cannot express a typed `keep`; silently interpreting a missing proposal as keep would hide failures. Add a distinct versioned contract while reusing transport and source registry.
- Poll automatically every frame or make TOR wait for a pending update: rejected because it adds implicit study timing/network dependency at TOR and can compromise repeatability. Explicit pre-TOR requests with one in flight are the bounded mechanism.

### Affected modules/files

- Expected production scope: `extension/llm_pda.simulator/llm_pda_simulator/scenario_manager.py` (mode, START seal, explicit request, Kit-thread commit/cutoff, TOR routing), `warning_preparation.py` (pure immutable revision/plan validator), `external_llm_provider.py` (typed update request/completion through existing worker), `external_llm_contracts.py` and `research_selection.py` or a focused `warning_update_contracts.py` (new exact keep/replace schemas), `external_llm_sources.py` (explicit traffic-only selection support), `condition_manager.py`/`warning_decision.py` (validated proposal resolution and live/prepare dispatch), `experiment_logger.py` (selected disclosure/update lineage/execution outcome), `hmi.py` (backend completeness or robust execution record), `study_service.py` (explicit operator API), `scenario_editor.py` (minimal mode/update control and status). Reuse `warning_stimuli.py` resolver without changing approved asset semantics.
- Expected tests: `tests/test_warning_preparation.py`, `tests/test_scenario_manager_seams.py`, `tests/test_external_llm_provider.py`, `tests/test_external_llm_sources.py`, `tests/test_research_selection_contracts.py`, `tests/test_study_service.py`, `tests/test_researcher_external_llm.py`/`tests/test_researcher_control.py`, plus focused update-contract/revision/audit tests if clearer. Update `docs/ARCHITECTURE.md`, `docs/EXTERNAL_LLM_PIPELINE.md`, `docs/EXPERIMENT_SCHEMA.md`, `docs/TEST_MATRIX.md` to describe both modes, the optional selected traffic update and recorded outcome. No scene/USD, traffic, ego-control implementation, saved Condition/Scenario schema, or study content changes are proposed.

### Technical sources / API assumptions

- Primary evidence is repository code at branch point `6fa35ae`: `scenario_manager.py` (`run`, `trigger_tor`, `_on_update`, `_warning_inputs`, `_validate_research_binding_current`, `reset_all`), `warning_preparation.py`, `condition_manager.py`, `hmi.py`, `experiment_logger.py`, `external_llm_provider.py`, `external_llm_sources.py`, `research_selection.py`, `scenario_editor.py`; prior live routing is in `git show 6fa35ae^:.../scenario_manager.py`. Existing `tests/test_scenario_manager_seams.py` checks textual TOR reuse but does not prove zero runtime provider/library calls. `sim.front_vehicle.v1` and `sim.lane_context.v1` are already registered read-only source adapters; `ExternalLLMProvider.begin()` currently uses the full Condition selection, and `llm_pda_llm_research_response_v1` has no keep result. Its pretrial disclosure sink is not appropriate for an active-trial update. These require explicit new routing/schema, not a silent reuse of v1 semantics.
- NVIDIA [omni.timeline Python usage](https://docs.omniverse.nvidia.com/kit/docs/omni.timeline/latest/USAGE_PYTHON.html) and [Timeline API](https://docs.omniverse.nvidia.com/kit/docs/omni.timeline/latest/omni.timeline/omni.timeline.Timeline.html) document `get_timeline_interface()`, `play()`, `stop()` and `is_playing()`. The design needs no new Omniverse API. Treat the lab's recorded Kit `110.2.0` in `docs/ENVIRONMENT.md` as the runtime target; verify callback/timeline ordering in that application, because current online docs may be newer.

### Risks and assumptions

- Provider `readiness()` currently checks operational availability in binding validation; removing it only from **post-success currentness/START** is essential. Preparation and explicit live START still require their own readiness policy. Configuration digest, selection, research binding, library digest and captured context remain frozen scientific inputs. A worker/service outage without config mutation is not staleness.
- A removed/altered approved WAV after START can still make actual audio playback fail; the plan and selection stay frozen. Do not infer hard real-time latency from Python/Kit or `winsound`; this task removes provider transport/resolution from TOR, and QA measures TOR-to-HMI timings without inventing a study threshold.
- Existing `presented` is insufficient for full delivery, especially ordinary audio/tactile failure. A new explicit outcome must distinguish no-warning intent, partial delivery and complete delivery without silently redefining historical fields.
- The explicit update is feasible without a new Omniverse API or worker, but currently `begin()` uses all selected Condition sources and the v1 research response cannot represent keep. The update must restrict the submitted selection to authorized traffic fields and introduce a separate exact response schema. Its in-trial disclosure must be durably committed to the already active unique participant file before the worker is queued; a failed commit rejects submission. The provider cannot authorize additional fields by echoing them.
- An update completion and TOR can occur in the same frame. The owner-thread order decides: accepted before `trigger_tor()` entry commits; all later results are stale. The plan at TOR may differ from revision 0 only through a logged valid replacement; pending/error means retain the last valid plan and record why.
- No new study policy, HMI values, participant wording, selection logic, takeover threshold, or control-authority behavior is assumed. The exact UI/API naming is an Orchestrator design decision; live mode must remain visibly opt-in and auditable.

**Researcher follow-up included in TASK-0024:** The update is an explicit optional action within prepared mode; the initial validated plan remains executable throughout the trial. The deterministic acceptance cutoff is entry to `trigger_tor()` on the Kit thread; no study-time threshold is assumed. The Condition's existing authorization booleans limit replacement to approved message/delivery scope, and the existing research binding/catalog limit it to approved stimuli. Existing disclosure selection limits the traffic fields, and a new in-trial local disclosure must precede submission. No external output gains traffic/ego/takeover authority. The researcher still controls *whether and when* the update API is called, the selected fields, scopes, provider policy/prompt and any eventual study-cell mapping. If the intended study requires automatic trigger timing, additional approved authorization fields, or free-form warning text outside approved stimuli, those are precise researcher-controlled decisions requiring a separate design decision; this bounded implementation does not invent them.

### Required automated tests

- Pure artifact tests: incomplete/corrupt plan rejection; current vs changed Condition, Scenario, profile, context, research binding/library and provider config; generation/late-completion isolation; fixed, disabled and personalized artifacts yield equivalent seal shape.
- Manager seam/behavior tests with fakes: START rejects each non-prepared state before `reset_all`, automation or timeline play; service health fails after PREPARED yet START succeeds when bound digests stay current; mode change invalidates seal; prepared TOR forbids `poll`, `begin`, `build_warning_plan`, `readiness`, library load and fallback; provider loss after START leaves HMI input digest unchanged. Use executable fake behavior, not only source-string assertions.
- Explicit live tests: no implicit transition from failed prepared; fixed/no-warning cannot select `LIVE_EXTERNAL`; authorized external live request starts at TOR, completion is asynchronous and gated by existing correlation/scope/epoch rules; reset/abort/shutdown reject late responses; research disclosure still precedes live submission.
- Audit tests: sealed digest equals exact HMI input and returned plan; mutate one copy to force mismatch; visual/audio/tactile backend failure and HMI exception mark incomplete; disabled plan reports `not_applicable`; logging error never blocks control release. Verify non-overwriting participant paths and redacted provider events. Run all four repository-root validation/build commands.
- Update-contract tests: only selected `sim.front_vehicle.v1`/`sim.lane_context.v1` fields disclosed, exact canonical request/digest, durable active-trial disclosure before enqueue, one worker/in-flight and minimum interval, `keep` vs `replace` exact tagged response, scope/catalog/provenance validation, malformed/secret/extra field rejection and no world-control command. Confirm existing v1 development/research contracts still parse unchanged.
- Revision/cutoff tests: valid replace atomically advances digest/parent/revision; keep does not; sequential accepted replacements advance from the latest revision, while unavailable provider, submit rejection, timeout, invalid ID/asset, pending at TOR and late completion retain the last valid revision with distinct audited outcomes. Inject completion immediately before/after TOR entry, reset/abort/shutdown, wrong epoch/trial token/Condition/base revision, concurrent duplicate request and repeated TOR. Verify TOR itself never calls provider/library code and that the last valid plan alone reaches HMI.

### Required Omniverse/runtime tests

- Tier 2 smoke in the recorded lab app/scene: extension enable, prepare fixed trial, START/TOR/reset/shutdown, visible state/log capture, no duplicate callback/window.
- Tier 3 full applicable regression (multiple interacting runtime subsystems): fixed visual/audio, no-warning, approved research selection with audio, explicit live external path, TOR/HMI timestamps and exact digest linkage, backend status, authority request/release and next-frame MANUAL, traffic/ego/perception, abort/completion/reset, non-overwriting files. Confirm no provider call on prepared TOR and that external unavailability after successful preparation does not alter HMI.
- Feature runtime cases: run an active prepared trial with explicitly selected front/lane traffic fields, trigger one update before TOR, inspect selected-only disclosure on disk before submission, then exercise typed keep and approved replacement in separate trials. Confirm revision lineage and exact selected plan digest at HMI. Record update-trigger/snapshot/commit/TOR timestamps and prove no TOR provider work or change in ego/traffic authority.
- Tier 4 edges: change each bound input before START (including library file and provider config), failed/late preparation, provider offline/credential loss after PREPARED, delayed live response, corrupt/missing approved WAV after START, HMI backend failure, repeated TOR/reset/start and extension re-enable/shutdown. Collect state and event/log evidence, not screenshots alone. No PASS without actual runtime execution.
- Update edges: provider unavailable after START, no update request, pending at TOR, timeout/reject/keep/late response, unauthorized ID/scope, selected traffic unavailable, disclosure-file failure, approved asset failure, same-frame completion/TOR ordering, repeated request, reset/abort/complete during pending work. Verify the original or last accepted frozen plan executes and the reason is logged separately from validated keep.

### Edge cases

- Service outage after PREPARED vs operator disabling/reconfiguring provider before START are different: outage permits START, configuration change stales it. Library change before START stales; asset loss after START is an execution failure, not a new plan or live fallback.
- A requested personalized response that fails, times out, is incomplete, or arrives after invalidation never yields PREPARED. A fixed disabled WarningPlan is complete even though it intentionally invokes no HMI modality.
- TOR must release automation even if the seal is unexpectedly corrupt, HMI raises, provider operational event write fails, or participant warning-event write fails; preserve a visible failure without falsely logging success. Repeated TOR must not issue a second provider request or silently change the sealed plan.
- Explicit live mode should not inherit a stale prepared artifact; RESET/abort/completion/shutdown must clear live pending work and reject late callbacks. Restored live research disclosure must still be committed before submission and preserve unique participant files.
- An active prepared update is allowed only with explicit traffic selection, authorized scopes and a frozen approved research binding. No binding, no selected traffic fields, disabled warning, fixed/no-warning Condition or unsupported provider rejects the update call without changing its plan. A changed binding/config after START is disallowed by existing active-trial rules; stale/mismatched response is rejected.
- Failed or absent update and a validated `keep` both preserve the plan but are scientifically different and must have different log events. A replacement accepted just before TOR is the only new revision permitted at execution. A late completion may be drained for audit after TOR, but may never touch HMI or plan state.

### Research handoff

`RECOMMEND_DESIGN_REVIEW` — Seal revision 0 at prepared START; permit explicit in-trial selected-traffic update requests through the existing single bounded worker and a new exact typed keep/replace contract; commit only validated approved-stimulus replacements before TOR entry; execute the current frozen revision at TOR without provider work. Preserve explicit legacy live mode and independent takeover release. Main risks are provider readiness hidden in binding checks, active-trial disclosure routing, same-frame cutoff, HMI completeness semantics and accidental provider work on TOR. Full applicable offline and Omniverse regression is required.

### QA-triggered failure investigation — cycle 2, 2026-09-30

**Scope and evidence.** This appends to the approved R1 design; it does not revise it. In exact `update_replace` run `20260930T204417701123Z-b316d097e7e9495aa863b02229e872f3`, `probe_evidence.json` reported PASS, with revision 0 sealed, selected-only disclosure before submission, replacement revision 1 and exact updated HMI/log assertions. The provider operational file ended with `shutdown`/`joined`. `kit_run.log` recorded `RUN_END PASS` at 6.560 s, then during global Kit plugin shutdown UJITSO shader work reported `INVALIDHANDLE_ERROR(3)` and `HandleDatabase.h:1262` (`mapped is already destroyed`) at 6.604–6.605 s. The strict wrapper failed on the native modal/300 s timeout. In unchanged-candidate/probe retry `20260930T205508731857Z-374ff55c261e486991014792cad4b5ec`, the same probe passed and provider again recorded `shutdown`/`joined`; `RUN_END PASS` was at 6.620 s, followed by UJITSO/RTX `Corrupted header` and `TaskGroup::~TaskGroup` (`Destroying busy TaskGroup!`) at 6.710–6.714 s. The strict wrapper correctly failed on abnormal Windows exit `0xC0000005` and unexpected errors. These are two distinct native signatures after the feature probe, not evidence of a successful QA run.

**Timing observation and limit.** The QA probe awaits `open_stage_async()`, then only three `app.next_update_async()` calls before constructing `ScenarioManager`; in `finally` it shuts the manager, closes the stage, writes PASS and immediately posts an uncancellable quit. In both failed logs, additional RTX plugins were still starting near or even after `RUN_END` while Kit began global shutdown (`carb.ujitsodefault.plugin` shutdown at 6.577/6.645 s). This supports a *plausible* QA-harness fast-quit/renderer-startup race. It does not establish the NVIDIA task or handle owner, nor rule out a candidate interaction. The candidate's `ScenarioManager.shutdown()` returned, released its update subscription, and the provider logged a bounded worker join; no candidate Python traceback or unjoined-worker evidence appears in these narrow records. Historical TASK-0021 had the same native TaskGroup signature in one provider-lifecycle run and a clean unchanged-candidate repeat. TASK-0022 premerge had repeated native teardown failures; a QA-only scene-open first-rendered-frame await with 30 s bound then produced a clean focused run. That history supports testing the timing hypothesis but does not prove it for TASK-0024.

**Recommended route:** keep both official FAILs and classification `UNKNOWN` until a new strict wrapper completes. Orchestrator may route this same cycle-2 rework to Omniverse QA for a **QA-only** copied replacement probe that adds exactly one bounded `await asyncio.wait_for(context.next_frame_async(), timeout=30.0)` after successful stage open and before creating/using `ScenarioManager`; record elapsed readiness and fail the probe on timeout or closed stage. NVIDIA's [UsdContext API](https://docs.omniverse.nvidia.com/kit/docs/omni.usd/1.12.4/omni.usd/omni.usd.UsdContext.html) defines `next_frame_async()` as waiting for a Kit frame-complete event, while `next_update_async()` waits for an update event; use the installed Kit API/version verified in TASK-0022's QA-only correction. Keep existing manager/provider/stage cleanup, `RUN_END` marker, natural zero exit, no unexpected Kit error, and no residual process gates unchanged. Do not suppress native lines, extend timeout without bound, terminate Kit as PASS, alter production/anchor/scientific behavior, or discard failed evidence. QA should independently fingerprint the unchanged candidate/Kit/scene and copied probe delta, rerun `update_replace` first, then resume only invalidated and required `NOT_EXECUTED` checks under the QA protocol if the exact case exits cleanly. If the bounded frame barrier times out or native failure recurs, stop at Tier 3 and return the new timestamped native signature plus renderer/startup/close order to Orchestrator for renewed classification; candidate lifecycle investigation then becomes justified before any production repair. The barrier is a diagnostic QA-only synchronization, not a claim that a rendered frame guarantees all RTX background work is complete.

## 8. Orchestrator design decision

**Decision:** APPROVED
**Approved design revision:** TASK-0024-R1
**Acceptance criteria frozen:** YES

Notes: I approve Research's explicit PREPARED versus LIVE_EXTERNAL mode split, START-sealed revision 0, operator-triggered selected-traffic update using the existing authorization and approved-stimulus concepts, new exact keep/replace update contract through the existing bounded worker, Kit-thread atomic revision before TOR, and provider-free TOR execution. The update trigger is an explicit API/UI action, not an invented scenario event or five-second rule. Failed/pending/late updates retain the last valid frozen revision with a distinct log outcome; they are never represented as a provider keep decision. Vehicle control and takeover authority remain separate. The full AC-1–12 above and the 21 machine-readable obligations are frozen for Implementation. The independently retained canonical anchor SHA-256 is held outside candidate-controlled files and will be supplied directly to Pre-QA and QA. No commit is authorized before successful independent QA.

## 9. Implementation record

**Implementation Agent status:** READY_FOR_PRE_QA

### Files changed

`scenario_manager.py`, `warning_preparation.py`, `external_llm_provider.py`, new
`warning_update_contracts.py`, `experiment_logger.py`, `study_service.py`,
`platform_runtime.py`, `scenario_editor.py`; `tests/test_prepared_warning_execution.py`,
`tests/test_scenario_manager_seams.py`; `docs/ARCHITECTURE.md`,
`docs/EXTERNAL_LLM_PIPELINE.md`, `docs/EXPERIMENT_SCHEMA.md`, `docs/TEST_MATRIX.md`.

### Implementation summary

Added explicit default PREPARED and opt-in LIVE_EXTERNAL execution modes. Prepared START verifies
current frozen inputs and seals revision 0 before vehicle/timeline start. Prepared TOR closes
updates and executes only immutable local plan bytes, with exact HMI-input/returned-plan digest
comparison, backend completeness audit and independent takeover release. Explicit selected-traffic
requests use the existing single bounded worker, a new exact keep/replace contract, durable
active participant disclosure before submit, and Kit-thread approved-stimulus resolution into a
new immutable revision. Invalid, late, pending or failed results retain the last valid revision.
The provider and UI have no automatic update schedule or study-cell assumptions.

### Tests added/updated

Added eight exact named prepared execution tests covering START, provider-free TOR, outage,
explicit live routing, keep/replace, durable selected disclosure before real worker submission,
late rejection, and digest/backend audit. Updated the older scenario seam assertion for the
sealed TOR slot. Full 325-test suite passes.

### Commands executed

From repository root: `git diff --check` PASS; `python tools/validate_project.py` PASS
(42 modules, 8 scenarios, 5 conditions); `python tools/validate_usd_paths.py
scenes/highway_v4_physics.usda` PASS; `python -m unittest discover -s tests -v` PASS
(325 tests); `python tools/build_extension.py` PASS.

### Deviations / blockers

No approved-design deviation or implementation blocker. Omniverse runtime behavior remains
for independent QA; no commit or push was made.

### Implementation handoff

`READY_FOR_QA: NO`

### Cycle 5 implementation repair (2026-09-30)

QA's read-only audit identified a repeated-TOR production defect. `trigger_tor()` now acts on
`RunningWarningSlot.close_at_tor()` returning `False`: later explicit TOR calls still perform the
existing takeover request/release path, but do not present HMI or emit a second `warning_plan` or
cutoff update event from the already-consumed frozen revision. The post-TOR pending-update branch
previously recorded `late_after_tor` immediately on cancellation without observing a response.
It now records `pending_cancelled_after_tor` in the local event and provider cancellation reason;
the provider is invalidated without polling and the sealed plan remains unchanged.

Added executable tests `test_repeated_prepared_tor_presents_once_and_releases_each_time` and
`test_pending_update_cutoff_logs_cancellation_without_claiming_late_response` in
`tests/test_prepared_warning_execution.py`. Focused tests PASS (10 tests). After repair, from the
repository root: `git diff --check` PASS; `python tools/validate_project.py` PASS;
`python tools/validate_usd_paths.py scenes/highway_v4_physics.usda` PASS;
`python -m unittest discover -s tests -v` PASS; `python tools/build_extension.py` PASS.
No QA-owned probe/evidence or frozen anchor was edited; no commit or push was made.

### Cycle 6 implementation repair (2026-09-30)

QA identified that an explicit `complete_trial(stop_timeline=True)` outside `_on_update()`
set `_pending_log_finalize`, stopped the timeline, and left no frame to reach the deferred
finalizer. `complete_trial()` now records one terminal zero-delta logger update and finalizes
immediately for calls outside the event scheduler. The scheduler path retains deferred
finalization until `EventScheduler.update()` appends its end event, then finalizes in the
same frame. A shared guarded finalizer clears the pending state after a completed save.
Provider invalidation and cancellation event draining still precede finalization. No HMI
`presented` semantics were changed.

Added real participant-event-file regressions for off-frame explicit completion with and
without a pending update, and scheduler-triggered completion. They verify `COMPLETE`, reason,
duration, cancellation and scheduler events, `_last_saved_events`, and exactly one stop event.
Focused prepared execution tests PASS (13 tests). After repair, repository-root
`git diff --check`, `python tools/validate_project.py`, `python tools/validate_usd_paths.py
scenes/highway_v4_physics.usda`, `python -m unittest discover -s tests -v`, and
`python tools/build_extension.py` all PASS. QA-owned probes/evidence and frozen anchor were
untouched; no commit or push was made.

## 10. QA record

**QA Agent status:** FAIL
**QA cycle:** 0
**Overall verdict:** FAIL (Tier 3 runtime shutdown)

### Automated/offline validation

Independent anchor replay: `PRE_QA_READY` 21/21 against the caller-supplied SHA-256 `102c9e2fa672fc804f9149246eb7aa4324c845e7cf0f67a3311cb327470b805d`. Tier 1 PASS: all four repository-root commands (`validate_project.py`, `validate_usd_paths.py`, 325-test `unittest` suite, `build_extension.py`); full logs in `docs/qa/evidence/TASK-0024/qa_cycle_0/`.

### Omniverse/runtime environment

- application/build: Kit `llmpda.sim.kit`, extension from this checkout; Tier 2 smoke wrapper PASS, natural exit 0, stage lifecycle and log scan PASS, no unexpected errors.
- scene: `scenes/highway_v4_physics.usda`
- runtime test status: `FAIL` in Tier 3 after a native Kit assertion blocked clean shutdown.

### Regression tests

Tier 3 completed PASS runs for fixed visual prepared warning, no-warning, delayed synthetic external preparation, approved-stimulus research selection, selected-traffic keep update, and scheduled traffic/PhysX ego/TOR/completion/reset regression. The selected-traffic replacement feature probe reached PASS assertions, but its Kit process failed the required clean-shutdown gate. Remaining Tier 3 cases were `NOT_EXECUTED` after this failure.

### Feature tests

The replacement probe observed sealed revision 0 at START, selected-only active disclosure durably written before transport, a validated replacement frozen as revision 1 with a new digest, exact approved replacement presented by HMI, no TOR-time provider request, and participant event logging. Its in-process probe result was PASS; the independent launcher result was FAIL because Kit did not exit. This is not an overall feature PASS.

### Edge/adversarial tests

`NOT_EXECUTED` due to the Tier 3 stop rule.

### Evidence/logs

- Full raw logs/evidence path on disk: `docs/qa/evidence/TASK-0024/qa_cycle_0/`.
- Failing run ID: `20260930T204417701123Z-b316d097e7e9495aa863b02229e872f3`; see `tier3_update_replace/<run_id>/wrapper_evidence.json`, `probe_evidence.json`, `kit_stdout.log`, `kit_run.log`, and `native_assertion_dialog.png`.

### Failure details

At approximately 2026-09-30 20:44:24 UTC, after HMI presented `QA APPROVED UPDATED WARNING`, trial logging finished, and ScenarioManager shutdown reported, Kit logged RTX/UJITSO shader build `INVALIDHANDLE_ERROR(3)` followed by a native `HandleDatabase.h(1262)` assertion: `HandleDatabase::release: Precondition failure: mapped is already destroyed`. The researcher-supplied dialog identified process 24504. The bounded launcher reached 300 s timeout (`exit_code=-1`, `timed_out=true`, `probe_status=PASS`); process 24504 was absent at post-timeout inspection. Clean shutdown is required, so Tier 3 FAIL. No production traceback establishes candidate causality.

### Failure classification recommendation

`ENVIRONMENT_ERROR` provisionally: the observed failure is a native Kit renderer/handle assertion during shutdown; candidate causality is unresolved. An independently clean rerun of the exact failure and remaining Tier 3/Tier 4 checks is required before PASS.

### QA cycle 1 — targeted retry

**QA Agent status:** FAIL
**Overall verdict:** FAIL at the exact Tier 3 `update_replace` retry; stop rule applied.

The independent frozen-anchor replay remained `PRE_QA_READY` 21/21 using the caller-supplied SHA-256 `102c9e2fa672fc804f9149246eb7aa4324c845e7cf0f67a3311cb327470b805d` (`qa_cycle_1/pre_qa_replay.json`). The QA fingerprint audit confirmed the same branch/base, candidate source and test files, Kit executable/experience, scene, approved anchor, and byte-identical feature probe/old launcher; all original inputs predated the cycle-0 failing run (`qa_cycle_1/fingerprint.json`). A machine audit reused six unrelated cycle-0 PASS runtime checkpoints only after checking wrapper exit 0, all probe assertions, and no unexpected Kit errors (`qa_cycle_1/reuse_audit.json`). No new Tier 1/2 PASS is claimed.

The exact replacement probe ran first under a QA-only strict launcher. Run ID `20260930T205508731857Z-374ff55c261e486991014792cad4b5ec`; its in-process checks again passed: durable selected-only active disclosure before request, replacement frozen as revision 1, approved replacement shown by HMI, no TOR-time request, and participant events saved. The wrapper **failed**: Kit PID 7896 exited with Windows status `3221225477` (`0xC0000005`), `natural_exit=false`, `probe_status=PASS`, and unexpected native errors after ScenarioManager shutdown. The raw log records `omni.rtx` shader reflection `Corrupted header` followed by `TaskingUtils.h(367)` assertion `Destroying busy TaskGroup!`. It did not require timeout or QA termination. Full evidence: `docs/qa/evidence/TASK-0024/qa_cycle_1/update_replace/20260930T205508731857Z-374ff55c261e486991014792cad4b5ec/` (`wrapper_evidence.json`, `probe_evidence.json`, `kit_stdout.log`, `kit_run.log`). Remaining Tier 3 and all Tier 4 cases are `NOT_EXECUTED`.

**Failure classification recommendation:** `UNKNOWN`. Two replacement runs passed Python/HMI assertions but failed during native Kit teardown with different RTX/tasking assertions. The repeated association warrants investigation; current evidence does not establish whether the cause is Kit environment alone or a candidate interaction. No QA PASS or researcher release handoff is authorized.

### QA cycle 2 — bounded frame-readiness rework

**QA Agent status:** FAIL
**Overall verdict:** FAIL at Tier 3 newly added explicit-live probe; stop rule applied.

The installed `omni.usd` 1.16.0 package statically exposes `UsdContext.next_frame_async`; the QA-only copied probe parsed and differed from the cycle-1 feature probe only by one 30-second bounded first-frame await and readiness record. Candidate, Kit executable/experience, scene and approved-anchor fingerprints were unchanged (`qa_cycle_2/setup_audit.json`, `probe_delta.diff`). The independent trust replay again returned `PRE_QA_READY` 21/21 with the caller-supplied approved SHA-256 (`qa_cycle_2/pre_qa_replay.json`). The prior six unrelated PASS runtime checkpoints remain supported by cycle-1 `reuse_audit.json`; they are not newly executed PASS.

The corrected exact `update_replace` probe **passed** under the strict wrapper, run `20260930T210514155677Z-6fa3be880aba409ba0854eff2462cd23`: first USD frame completed in 7.734 s with the same stage open; all 26 probe checks passed; Kit exited naturally with code 0, no unexpected errors and no new residual Kit PID. The researcher-panel `ui` regression also passed with the same strict gates, run `20260930T210638829804Z-0e1c1056a7104df2b889519f23687597`.

The newly added `LIVE_EXTERNAL` QA fixture failed at `live_start_no_prepared_slot`, run `20260930T210832230446Z-d1b3543722024825b5f7067df70c5b5f`. It checked `timeline.is_playing()` **synchronously immediately** after `ScenarioManager.run(identity)`, while the established prepared-trial QA probe waits three Kit updates before asserting START state. The raw log shows ego automation and participant logging started; no candidate traceback or native renderer failure occurred. The fixture raised `AssertionError`, produced probe FAIL and Kit exit 1, and the strict wrapper recorded no residual new Kit PID. This check did not establish an implementation defect. Remaining Tier 3 and all Tier 4 cases are `NOT_EXECUTED` under the mandated first-failure stop rule. Full logs/probe/wrapper: `docs/qa/evidence/TASK-0024/qa_cycle_2/live/20260930T210832230446Z-d1b3543722024825b5f7067df70c5b5f/`.

**Failure classification recommendation:** `TEST_ERROR`. Repair the QA-only live fixture to await the same bounded post-START update frames used by existing probes, then rerun its exact failure before resuming remaining checks. No production repair is supported by this failure.

### QA cycle 3 — final automatic retry

**QA Agent status:** FAIL
**Overall verdict:** FAIL at Tier 3 synthetic approved-audio fixture; stop rule applied. No further automatic QA retry is authorized.

The QA-owned live fixture differed from cycle 2 by exactly one bounded `app.next_update_async()` after `manager.run(identity)`; the original timeline/no-slot assertions remained. Static parse, newly added mode timing/ownership audit, unchanged candidate/Kit/scene/anchor fingerprints, unchanged strict wrapper, and machine-checked prior PASS checkpoint dependencies all passed (`qa_cycle_3/setup_audit.json`, `live_fixture_delta.diff`). The independent frozen-anchor replay was again `PRE_QA_READY` 21/21 using the caller-supplied canonical SHA-256 (`qa_cycle_3/pre_qa_replay.json`).

The exact `LIVE_EXTERNAL` failure rerun passed under strict natural-zero-exit, no-unexpected-error and no-residual-process gates, run `20260930T211302820403Z-416723fd9fc845969ffe7075a45ae156`. The next required Tier 3 case, `research_audio`, failed in run `20260930T211327368911Z-467b5d2eaa2a4d80ba1677aec7b0a318`. Its QA library and WAV were copied into the evidence directory outside the installed stimulus package root; the WAV SHA-256 matched the QA fixture. `HMI` called `verify_packaged_audio()` with the installed package root, correctly rejected the outside-package path and recorded `audio_failure_category=asset_verification_failed`, `backend_status.approved_audio=false`, `presented=false`. The participant event recorded `execution_outcome=incomplete`, `failure_reason=backend_incomplete`, and equal sealed/HMI input/returned plan digests. The QA fixture nevertheless asserted `presented == plan.enabled`, producing `AssertionError` at `one_truthful_warning_execution_logged`. The strict wrapper recorded probe FAIL, Kit exit 1, no residual new Kit PID and only the fixture's expected error line. This is a faulty positive-audio QA stimulus placement/assertion, not proof of an implementation defect; the incomplete backend audit was truthful.

**Failure classification recommendation:** `TEST_ERROR`. The positive approved-audio case has not passed. All later Tier 3 and all Tier 4 cases remain `NOT_EXECUTED`. Full logs, participant event, probe and wrapper are preserved under `docs/qa/evidence/TASK-0024/qa_cycle_3/research_audio/20260930T211327368911Z-467b5d2eaa2a4d80ba1677aec7b0a318/`. This is the final automatic QA retry (3/3); further work requires Orchestrator circuit-breaker routing and explicit researcher direction. No QA PASS or release handoff is authorized.

### QA cycle 4 — researcher-directed narrow retry

**QA Agent status:** FAIL
**Overall verdict:** FAIL at the first corrected positive-audio Tier 3 probe; no further automatic or user-directed retry was authorized.

The QA batch setup audit verified unchanged candidate/Kit/scene/anchor hashes, byte identity of 97 copied extension files, matching SHA-256 for all synthetic approved WAV assets under a QA-isolated extension package, separate `asset_edge` negative fixture logic, static parse, and nine prior PASS checkpoint dependencies (`qa_cycle_4/setup_audit.json`, `audio_fixture_probe.diff`, `audio_fixture_runner.diff`). Independent Pre-QA anchor replay returned `PRE_QA_READY` 21/21 with the caller-supplied SHA-256 (`qa_cycle_4/pre_qa_replay.json`). These checks did not catch a relative scene-interface dependency in the isolated package layout.

The strict `research_audio` wrapper failed in run `20260930T212138961785Z-d0ec480327394cb7b608d5ea834ea781`. Stage open and bounded first-frame readiness passed. `ScenarioManager.__init__` then raised `FileNotFoundError` for `docs/qa/evidence/TASK-0024/qa_cycle_4/scenes/highway_v4_interface.json`: its package-local `isolated/llm_pda.simulator/scenes/highway_v4_interface.json` was also absent, so the fallback repository-relative path resolved inside the QA evidence directory. The QA-isolated copy contained the extension and WAV but omitted that required scene-interface manifest. Probe status was FAIL; Kit exited 1 with no residual new Kit PID. The positive audio HMI path was `NOT_EXECUTED` in this run. Full wrapper, probe, stdout and Kit logs are preserved under `docs/qa/evidence/TASK-0024/qa_cycle_4/research_audio/20260930T212138961785Z-d0ec480327394cb7b608d5ea834ea781/`.

**Failure classification recommendation:** `TEST_ERROR` — incomplete QA-isolated package setup, no production defect established. The researcher authorized exactly one post-breaker retry; this cycle failed, so QA stops without changing the fixture or launching further Kit tests. All remaining Tier 3, Tier 4, consistency and final-confidence checks remain `NOT_EXECUTED`. No PASS or release handoff is authorized; further direction belongs to the researcher and Orchestrator.

### QA cycle 5 — researcher-directed batch fixture correction

**QA Agent status:** FAIL
**Overall verdict:** FAIL at the first Tier 4 `edge_stale` run; required stop rule applied.

Before Kit, QA copied the exact repository `scenes/highway_v4_interface.json` into the isolated extension package and verified its SHA-256 and `ScenarioManager` package lookup. An exhaustive QA-only audit confirmed the candidate/Kit/scene/anchor fingerprints, 97 copied extension files, synthetic library and WAV hashes, installed package-root default, positive WAV verification, separate outside-package and tampered-WAV rejection, config/scene path dependencies, remaining fixture mode setup, and nine prior PASS checkpoint dependencies (`qa_cycle_5/setup_audit.json`, `probe_delta.diff`). Independent frozen-anchor replay was `PRE_QA_READY` 21/21 using the caller-supplied SHA-256 (`qa_cycle_5/pre_qa_replay.json`).

Tier 3 completed PASS: corrected positive approved-audio run `20260930T213037194136Z-36423196b0e6415aacbc8cadb2cd4a87` recorded successful playback, complete backend outcome and equal sealed/HMI digests; post-PREPARED credential-outage run `20260930T213103783170Z-c4b9098999bc43fc9556bc749041d1b8` started and executed without a TOR-time provider request; fixed visual-plus-tone run `20260930T213254453593Z-27fb7a0fecea485db3f528caac31316f` and fixed tone-only run `20260930T213327630707Z-55b4756096734d6da29a08daba167da0` reported complete actual backends. Each strict wrapper exited naturally with code 0, no unexpected Kit errors or residual new Kit process. `qa_cycle_5/tier3_audit.json` independently checked 13 current/reused runtime cases, exact plan/HMI digest linkage, backend status, fixed/personalized provenance shape, typed keep versus revision-1 replacement, explicit live mode and provider-free prepared TOR. Tier 3 overall PASS is limited to these controlled QA stimuli and loopback provider; no live provider or participant-approved stimulus was exercised.

Tier 4 `edge_stale` run `20260930T213522975162Z-c8768ce3a3964d909ced936c5c47611d` passed unprepared START rejection and Condition/profile staleness/repreparation checks. After the Scenario was changed, `preparation_status()` was correctly `STALE`. `ScenarioManager.run()` checks the scenario preparation digest first and raises `Prepared scenario context is missing or stale.` The inherited QA `_start_blocked()` helper accepts only four other exact messages, omitting this legitimate rejection. Its `changed_scenario_stale_and_start_blocked` assertion therefore failed despite the product blocking START. Probe status was FAIL; Kit exited 1 with only the probe traceback and no residual process. Full raw evidence is under `docs/qa/evidence/TASK-0024/qa_cycle_5/edge_stale/20260930T213522975162Z-c8768ce3a3964d909ced936c5c47611d/`. Remaining Tier 4 and final confidence are `NOT_EXECUTED` under the stop rule.

**Failure classification recommendation:** `TEST_ERROR`. The currently evidenced defect is the QA helper's incomplete accepted-error list; no implementation defect is established by this run. No production or approved-anchor edits were made. QA stops and returns the complete evidence to Orchestrator for researcher-directed routing; no QA PASS or release handoff is authorized.

### QA cycle 6 — full fresh validation after Implementation repair

**QA Agent status:** FAIL. **Overall verdict:** FAIL at Tier 4 `backend_after_start`; strict first-failure stop applied. **Classification recommendation:** `TEST_ERROR`.

QA independently replayed the frozen anchor against the Orchestrator-supplied canonical SHA-256 `102c9e2fa672fc804f9149246eb7aa4324c845e7cf0f67a3311cb327470b805d`: `PRE_QA_READY` 21/21 (`qa_cycle_6/pre_qa_replay.json`). The batch static preflight parsed all QA fixtures, verified exact candidate/package code, scene-interface and synthetic WAV/library hashes, the stale-START whitelist, distinct late/cutoff probes, and strict wrapper gates (`qa_cycle_6/static_preflight.json`). All four fresh Tier 1 repository-root commands passed with raw logs. Tier 2 Kit smoke passed. Thirteen fresh Tier 3 strict Kit probes and `qa_cycle_6/tier3_audit.json` passed: fixed/no-warning, external research, selected-traffic keep/replace, synthetic approved audio, prepared service outage, fixed visual+tone/tone-only, explicit live mode, researcher UI, and scheduled traffic/PhysX/ego/TOR regression. Each completed with natural exit 0, no unexpected Kit errors and no residual new Kit PID. These are controlled QA stimuli and loopback responses, not a live provider or participant-approved study library.

Tier 4 strict runs `edge_stale`, `repeat_tor`, and `asset_after_start` passed. The next run, `backend_after_start` ID `20260930T221002321946Z-a0e9dcef35f645d0a1270dac7ab33a37`, failed the QA assertion `post_start_backend_failure_truthfully_logged`; probe FAIL and Kit exit 1, no native assertion or residual PID. Its saved participant event reported one warning plan, visual backend `false`, `message_text_rendered=false`, `execution_outcome=incomplete`, `failure_reason=backend_incomplete`, equal sealed/HMI digests, and `tor_release` from automation to keyboard-manual. The QA assertion incorrectly required historical `hmi_execution.presented=false` for an ordinary visual backend failure, contrary to approved Section 7, which preserves `presented` semantics and uses explicit execution/backend status for delivery truth. It also checked current automation after `reset_trial()`, when automation is reinitialized. No distinct production defect is established by this run. The exact failing probe, wrapper, raw Kit logs, participant event, and consolidated static audit of remaining QA fixture expectations are preserved under `qa_cycle_6/`, especially `failure_and_fixture_audit.md`. Later Tier 4 modes and final confidence are `NOT_EXECUTED` under the mandatory stop rule. QA made no production or approved-anchor edit and issued no PASS or researcher-testing handoff.

### QA cycle 7 — researcher-directed batch correction and full fresh validation

**QA Agent status:** PASS. **Overall verdict:** PASS for the approved TASK-0024 acceptance scope with controlled QA stimuli and loopback provider responses.

The independent frozen-anchor replay returned `PRE_QA_READY` 21/21 using the caller-supplied canonical SHA-256 `102c9e2fa672fc804f9149246eb7aa4324c845e7cf0f67a3311cb327470b805d` (`qa_cycle_7/pre_qa_replay.json`). The batch QA-only fixture preflight passed 25/25 checks, including unchanged candidate/package code, Kit and scene fingerprints, resource hashes, branch-specific expectation matrix, and strict runner gates (`static_preflight.json`, `offline_review.md`, `expectation_matrix.json`). All four fresh Tier 1 repository-root checks passed with separate full logs; Tier 2 Kit smoke passed with natural zero exit, released lifecycle, and no unexpected errors.

All 13 fresh Tier 3 Kit cases passed: fixed and disabled conditions; external and research personalization; selected-traffic keep and replacement; packaged synthetic audio; prepared provider outage; fixed visual/audio variants; live mode; researcher UI; and scheduled traffic/PhysX/ego/TOR regression. The independent `tier3_audit.json` passed against the saved wrapper and participant-event evidence. All 22 fresh Tier 4 cases passed, covering stale inputs, repeated TOR, post-START asset/backend failures, invalid/pending/late/same-frame/timeout/outage/disclosure/duplicate updates, reset/abort/completion, unavailable traffic, unauthorized scope, sequential replacement, external and researcher edges, invalid assets, and extension re-enable. Every case used a strict wrapper requiring natural exit 0, no unexpected native/Python error, and no residual new Kit process. `final_confidence.json` reports `pass=true` after checking all 35 current runs and actual participant event files, including the distinct finalized and abandoned provisional research-edge files.

Full raw logs, per-run wrapper/probe and participant-event evidence, Tier 1 logs, Tier 2 smoke, audits, and the final confidence result are preserved under `docs/qa/evidence/TASK-0024/qa_cycle_7/`. Earlier cycle 0–6 FAIL records remain intact. This PASS covers the approved controlled QA setup; live provider service behavior and participant-approved study stimulus content were not exercised. No production code or approved anchor was edited, and QA did not commit or push.

## 11. Orchestrator routing decision

**Route:** DRAFT -> RESEARCHING -> DESIGN_REVIEW -> READY_FOR_IMPLEMENTATION -> IMPLEMENTING -> READY_FOR_PRE_QA -> PRE_QA_READY -> READY_FOR_QA -> QA cycle 0 FAIL / ENVIRONMENT_ERROR -> QA-only retry cycle 1 FAIL / UNKNOWN -> Research investigation and QA cycle 2 FAIL / TEST_ERROR -> QA-only retry cycle 3 FAIL / TEST_ERROR -> HUMAN_REVIEW_REQUIRED -> researcher-directed QA cycle 4 FAIL / TEST_ERROR -> HUMAN_REVIEW_REQUIRED -> researcher-directed batch QA correction cycle 5 FAIL / TEST_ERROR -> Research consolidated audit -> Implementation repair -> PRE_QA_READY -> researcher-directed QA cycle 6 FAIL / TEST_ERROR -> Research lifecycle audit -> Implementation repair -> PRE_QA_READY -> researcher-directed QA cycle 7 PASS -> QA_PASSED -> READY_FOR_USER
**QA-triggered repair/retry cycles used:** 3 / 3
**Retry circuit breaker:** TRIPPED; automatic retries remain prohibited; researcher explicitly directed a batch correction and Implementation routing for proven production defects after cycle 4

Reason/evidence: Task created on its own branch from accepted TASK-0023; Research completed a design for the original request and the researcher's added in-trial traffic update. Orchestrator approved TASK-0024-R1 and froze its Pre-QA anchor before Implementation. Implementation passed all four root checks (325 unit tests) and returned READY_FOR_PRE_QA without committing. The Orchestrator independently ran the frozen gate using the retained canonical anchor SHA-256 `102c9e2fa672fc804f9149246eb7aa4324c845e7cf0f67a3311cb327470b805d`: `PRE_QA_READY`, 21/21 required obligations, no failed IDs or protected-path drift. Machine-readable evidence is `docs/qa/evidence/TASK-0024/pre_qa_readiness.json`. This is readiness, not a QA verdict. Initial QA cycle 0 is authorized; repair count remains 0/3.

Cycle 0 stopped at Tier 3 replacement run `20260930T204417701123Z-b316d097e7e9495aa863b02229e872f3`: the probe passed its warning-revision/HMI assertions, then Kit logged RTX/UJITSO `INVALIDHANDLE_ERROR(3)` and a native `HandleDatabase.h:1262` assertion that blocked clean shutdown; the wrapper timed out after 300 seconds. The researcher observed the same modal for PID 24504. I classify the official QA failure as `ENVIRONMENT_ERROR` provisionally because the recorded failure is in native renderer teardown and no candidate Python assertion or traceback establishes causality; this is not a claim that the candidate is correct. Historical TASK-0021/0022 QA contains intermittent native UJITSO/renderer shutdown assertions, but this exact handle assertion has not yet been reproduced on an equivalent run. Preserve cycle-0 FAIL and all logs. I dispatch QA-only retry cycle 1 (1/3): independently verify unchanged candidate/Kit/scene/probe fingerprints and the prior PASS checkpoints, rerun the exact replacement case first with the strict wrapper and natural-exit/error gates, then finish invalidated and NOT_EXECUTED Tier 3/Tier 4 checks only after a clean wrapper PASS. QA may add a fail-fast, QA-only assertion watcher to avoid another 300-second modal timeout, but must preserve the assertion as FAIL and terminate only the identified QA-owned Kit PID after evidence capture. No production, frozen-anchor, saved-schema, vehicle-control or scientific-policy change is authorized. A repeated failure stops this cycle for renewed routing; no PASS reuse without fingerprint provenance.

Cycle 1 independently replayed the frozen gate `PRE_QA_READY` 21/21 and verified unchanged candidate/Kit/scene/anchor/probe fingerprints; six unaffected Kit PASS checkpoints were revalidated as `PASS_REUSED`. The exact replacement probe again emitted `RUN_END PASS`, then at approximately 20:55:15 UTC Kit logged RTX shader-reflection `Corrupted header` and native `TaskGroup::~TaskGroup ... Destroying busy TaskGroup!` during teardown. The strict wrapper recorded abnormal Windows exit `0xC0000005` (`3221225477`), natural exit false and unexpected errors for run `20260930T205508731857Z-374ff55c261e486991014792cad4b5ec`; no modal timeout this time. The earlier `HandleDatabase` assertion and this `TaskGroup` assertion are not identical. The failure repeats on the replacement-associated run, but the cause remains unproven, so I classify cycle 1 `UNKNOWN`, not a candidate implementation defect or an environment-only defect. Tier 3 remainder and Tier 4 remain `NOT_EXECUTED`. At dispatch of the next specialist, the QA-triggered counter advances to 2/3. Route a narrow Research investigation of the two exact failure records, the QA probe's scene/renderer/shutdown timing, prior TASK-0021/0022 native teardown evidence, and candidate lifecycle only as needed. Research must recommend a bounded test-only or production repair route with evidence; no extra Kit rerun, production edit, weakened wrapper, or silent PASS reuse is authorized yet.

Research's appended Section 7 investigation found both probes and provider joins passed, with native RTX/UJITSO errors 44–94 ms after `RUN_END` while renderer plugins were still starting. A fast QA quit overlapping renderer startup is plausible, not proven. I approve a QA-only copied probe for the **same cycle-2 rework**: after scene open, await exactly one `UsdContext.next_frame_async()` under a 30-second wall-clock bound, record readiness elapsed/closed-stage evidence, then run the otherwise unchanged replacement assertions and cleanup. QA must statically verify the installed API, fingerprint the copy and unchanged candidate/Kit/scene, preserve both prior FAILs, and retain strict natural-zero-exit, unexpected-error, and residual-process gates. Any timeout/native error is FAIL; only a clean exact replacement wrapper may reopen remaining required Tier 3/Tier 4 checks and final confidence. No production, approved-anchor, Condition/Scenario, HMI wording, or vehicle-control edit is authorized. This is not a new QA-triggered dispatch cycle; the counter remains 2/3 until another failed routed cycle would require a third dispatch.

QA cycle 2's copied replacement probe passed 26/26 assertions with first-frame readiness in 7.734 seconds, natural Kit exit 0, no unexpected errors and no residual Kit PID; the panel UI run also passed. Tier 3 then stopped on a **QA-only fixture error** in new live-mode run `20260930T210832230446Z-d1b3543722024825b5f7067df70c5b5f`: after `manager.run(identity)`, line 289 of `task_0024_remaining_probe.py` immediately asserted `manager.timeline.is_playing()` without yielding a Kit update frame, whereas existing passing probes await updates. The log shows ego automation and participant logging started, then this exact fixture assertion failed. Its wrapper correctly reported FAIL, probe FAIL, exit 1 and no residual PID. I classify this cycle `TEST_ERROR`; it does not establish a production failure. Remaining Tier 3/Tier 4 stay `NOT_EXECUTED` and all prior FAILs remain preserved. At dispatch of QA-only retry cycle 3, the counter advances to 3/3. The allowed correction is to await a bounded normal Kit update after live `manager.run()` before retaining the same timeline/no-prepared-slot assertion, with a static audit of all remaining new fixture timing/ownership assumptions before any Kit run. QA must independently fingerprint unchanged candidate/Kit/scene/anchor and precise fixture delta, replay the frozen gate, rerun the exact live failure first under strict wrapper, then required invalidated/NOT_EXECUTED Tier 3/Tier 4 and confidence only if clean. No production/frozen-anchor/condition/vehicle/participant-data semantic change is authorized. If cycle 3 yields any overall QA FAIL, set `HUMAN_REVIEW_REQUIRED`, trip the automatic breaker, and stop all specialist dispatch until explicit researcher direction.

QA cycle 3 replayed the anchor `PRE_QA_READY` 21/21 and verified unchanged candidate/Kit/scene/anchor fingerprints. The corrected live-mode run passed its unchanged assertions with a clean strict wrapper. The next required positive-audio run `20260930T211327368911Z-467b5d2eaa2a4d80ba1677aec7b0a318` placed a synthetic WAV under the QA evidence directory outside HMI's installed stimulus package root. HMI correctly rejected it as `asset_verification_failed`, recorded `backend_status.approved_audio=false`, retained exact frozen/HMI digests and marked `execution_outcome=incomplete`; the QA fixture incorrectly required `hmi.presented == plan.enabled` and raised `one_truthful_warning_execution_logged`. The strict wrapper recorded probe FAIL, exit 1, no residual PID. I classify this `TEST_ERROR`, not a demonstrated production fault. All remaining Tier 3 and Tier 4 checks are `NOT_EXECUTED`; QA cannot issue PASS. This is the third failed QA-triggered retry, so per `docs/DEVELOPMENT_WORKFLOW.md` the circuit breaker is `TRIPPED` and status is `HUMAN_REVIEW_REQUIRED`. No further Research, Implementation or QA dispatch, Kit run, commit, push, merge, release-candidate handoff or tag is authorized automatically. The researcher must explicitly direct whether to resume a narrowly scoped QA-only fixture correction and required remaining QA, revise scope, or stop the task. Preserve all four QA-cycle records and the unchanged production candidate.

Researcher direction received on 2026-09-30: explicitly authorize **one additional QA-only cycle 4** to correct the positive-audio synthetic fixture's package-root placement, retain the separate tampered/outside-package asset-rejection case, and complete remaining required Kit checks. This is a researcher-directed exception after the automatic 3/3 breaker; the counter is not reset and the breaker stays tripped for any future automatic dispatch. Production code, approved anchor, frozen obligations, scientific semantics, and prior QA FAIL evidence remain unchanged. QA must statically verify the exact fixture delta and packaged WAV hash, independently replay the frozen anchor with the Orchestrator-supplied digest, revalidate candidate/Kit/scene and PASS checkpoint fingerprints, run the corrected positive-audio case first under strict wrapper, then only invalidated/NOT_EXECUTED Tier 3/Tier 4 and a confidence gate if it passes. Any cycle-4 FAIL returns to `HUMAN_REVIEW_REQUIRED` without another automatic attempt.

Cycle 4 failed before HMI in run `20260930T212138961785Z-d0ec480327394cb7b608d5ea834ea781`: the QA-only isolated extension had the approved WAV but omitted `scenes/highway_v4_interface.json`. `ScenarioManager` resolves that manifest from its package first or a repository-relative fallback; the isolated package had neither path. Kit exited with probe FAIL and no residual process. QA classified `TEST_ERROR`; no production defect was established. The researcher then directed the Orchestrator to **fix all errors found in one go, not one by one, and pass implementation errors to Implementation**. This is explicit post-breaker direction for a batch QA-fixture correction and evidence-based routing, not a reset of the 3/3 automatic counter. Orchestrator read-only audit found the missing scene manifest and checked package-relative paths in all extension Python modules: `scenario_manager.py` requires the scene manifest and `warning_stimuli.py` binds the stimuli root; optional example/condition installation is guarded by existence. QA must perform its independent exhaustive prelaunch audit of every remaining fixture mode, copy the exact scene manifest into the QA-isolated package, verify its SHA-256 against the repository source, verify all synthetic WAV/library hashes and module/package path resolution, and batch any other QA-only setup corrections found before Kit. The positive-audio case must run first under the strict wrapper, then all remaining required Tier 3/Tier 4 and confidence checks. Preserve negative tampered/outside-package rejection, earlier FAIL evidence, production candidate, and frozen anchor. If a production defect is demonstrated, collect all available static/offline evidence and route the consolidated implementation fault list to Implementation; a production repair returns through Pre-QA and fresh independent QA. A QA failure cannot be reported as PASS.

Cycle 5 passed Tier 3 with clean strict wrappers for prepared outage, fixed visual+tone, fixed tone-only and the corrected packaged positive audio. The first Tier 4 `edge_stale` run failed solely because QA's `_start_blocked()` exact-message whitelist omitted `Prepared scenario context is missing or stale.` although the product reported `STALE` and blocked START. QA preserved FAIL, classified `TEST_ERROR`, and stopped. At the researcher's direction to address errors together, Research completed a read-only audit of all remaining Tier 4 branches. It identified three QA coverage defects to batch before further Kit: the stale-message whitelist, an `update_late` case that duplicates `update_pending`, and self-comparing update log assertions; it also identified missing Tier 4 checks listed in the frozen task acceptance. Research found a production control-flow defect: `ScenarioManager.trigger_tor()` ignores `RunningWarningSlot.close_at_tor()` returning `False`, so a repeated explicit TOR can present the frozen plan and log `warning_plan` twice. Orchestrator confirmed those code paths at `scenario_manager.py` and `warning_preparation.py`; `TrialState.tor()` does not block a second TOR in an active trial. Route this one production defect to Implementation for idempotent prepared warning execution and a focused test, preserving takeover release behavior. Implementation should also inspect whether `_drain_warning_update()` labels cancellation as `late_after_tor` before seeing a late response; change it only if the label misstates recorded behavior, with a focused test if changed. No QA-only fixture edits belong to Implementation. After repair, rerun all four required root checks and the frozen Pre-QA gate with Orchestrator-held anchor digest, then independent QA with the batch fixture corrections and full Tier 3/Tier 4/confidence gates. The automatic retry counter remains 3/3 and prior FAILs remain preserved.

Implementation repaired prepared repeated-TOR warning execution so only the first TOR presents HMI and writes warning-plan/update events, while each explicit TOR still runs takeover request/release behavior. It corrected the unobserved-response audit label to `pending_cancelled_after_tor` and added two focused tests. `git diff --check` and all four required root checks passed; no QA fixture, frozen anchor, commit or push changed. Orchestrator reran the deterministic Pre-QA gate after these obligation-relevant edits using the independently retained canonical anchor SHA-256 `102c9e2fa672fc804f9149246eb7aa4324c845e7cf0f67a3311cb327470b805d`: `PRE_QA_READY`, 21/21, zero failed required IDs; evidence `docs/qa/evidence/TASK-0024/pre_qa_readiness_after_repair.json`. This authorizes independent QA cycle 6 under the researcher's batch-fix direction and is not a QA correctness verdict. Because production changed, candidate-sensitive Kit PASS checkpoints must be rerun, not silently inherited. QA should batch correct all three identified fixture defects and add coverage for repeated TOR, late response after TOR, exact HMI/backend/digest linkage, WAV loss/backend failure after START, update timeout/provider unavailability/disclosure failure, duplicate request, pending reset/abort/completion, same-frame cutoff and final consistency/confidence from actual event files. QA retains strict natural-zero-exit, no unexpected Kit errors, no residual process and no hidden live fallback. If a production defect appears, gather evidence and route it to Implementation; no QA PASS without full required gates.

Cycle 6 passed the independent anchor replay, four fresh root checks, Tier 2 Kit smoke, 13 fresh Tier 3 runs and three Tier 4 runs (`edge_stale`, `repeat_tor`, `asset_after_start`). The first `backend_after_start` Tier 4 run failed a QA-only assertion: the approved design preserves historical `HMI.presented` meaning for ordinary visual backend failure and uses `execution_outcome=incomplete` plus `backend_status.visual_text=false` to report actual delivery. The participant event did exactly that with matching sealed/HMI digests and `tor_release`. The fixture also checked takeover authority after reset, when reset had restored initial automation. QA preserved official FAIL and classified `TEST_ERROR`; remaining Tier 4/confidence were not executed. Research's independent read-only review found additional QA fixture timing/coverage gaps: the `update_cutoff` sleep permits an update drain before TOR; late/pending participant-event assertions need distinct proofs; asset mutation should be isolated/restored even on Kit crash; static preflight needs branch-specific expected outcomes and a real final confidence audit. These are QA-owned changes before further Kit runs. Research also found a production lifecycle defect, independently confirmed by Orchestrator: an explicit `complete_trial(stop_timeline=True)` outside `_on_update` sets `_pending_log_finalize` then stops the timeline; subsequent `_on_update` returns before the only finalize block, stranding an active participant log. Route this bounded defect to Implementation for deterministic completion/finalization with focused test(s), preserving scheduled completion and abort/reset behavior. This is at the researcher's explicit request to route implementation errors to Implementation. No HMI `presented` semantic change is authorized. After repair, rerun root checks, the frozen Pre-QA gate and independent QA. Prior QA FAIL evidence is preserved; automatic retry counter remains 3/3.

Implementation repaired off-frame explicit completion: it now captures terminal logger state and events and finalizes immediately when no scheduler frame owns completion, while scheduled completion still defers until its end event is appended and finalizes once. Three focused tests use real participant event files for ordinary explicit completion, pending-update cancellation and scheduled completion; 13/13 focused tests, `git diff --check` and all four root checks passed. No QA fixture, approved anchor, commit or push changed. Orchestrator reran the frozen Pre-QA gate with the independently held anchor SHA-256 `102c9e2fa672fc804f9149246eb7aa4324c845e7cf0f67a3311cb327470b805d`: `PRE_QA_READY`, 21/21, zero failed required IDs; evidence `docs/qa/evidence/TASK-0024/pre_qa_readiness_after_repair_2.json`. This authorizes independent QA cycle 7 under the researcher's batch-fix direction. QA should prepare all fixture corrections in `qa_cycle_7` first, including backend/authority assertion timing, deterministic same-frame cutoff, distinct pending/late log proofs, per-run audio asset isolation, and a branch-specific expectation matrix; then request read-only Orchestrator/Research inspection before Kit to reduce another serial fixture stop. Fresh candidate-sensitive Tier 1–4 and confidence gates remain required after the fixture audit. Automatic retry counter remains 3/3, and all previous FAILs remain preserved.

QA cycle 7 issued independent **PASS**. The frozen anchor replay was `PRE_QA_READY` 21/21 using the caller-supplied canonical SHA; QA-only static preflight passed 25/25; all four fresh root checks, Tier 2 Kit smoke, 13 fresh Tier 3 modes and their participant-event audit, and 22 fresh Tier 4 modes passed. `docs/qa/evidence/TASK-0024/qa_cycle_7/final_confidence.json` reports `pass=true` for all 35 strict Kit mode wrappers and their event-file checks; every Kit case exited naturally with code 0, no unexpected errors and no residual new Kit process. Earlier FAIL evidence remains intact. I accept this QA PASS and move the task through `QA_PASSED` to `READY_FOR_USER` for researcher manual acceptance. These controlled QA runs used synthetic approved-package WAVs and loopback/injected provider responses; they do not establish live-provider behavior, physical audio audibility or participant approval of stimuli. The automatic retry counter remains 3/3 and tripped, but no further QA work is required for this candidate. The researcher explicitly directed a commit and push of this successful branch without merging `main`; branch publication is a development/RC handoff, not researcher acceptance or a validated release tag.

## 12. Researcher handoff

**Ready for researcher:** YES — for controlled manual acceptance of the QA-approved prepared-warning capability.

Release-candidate artifact: `dist/llm_pda.simulator-0.8.0.zip` (QA-built local package), SHA-256 `584fc605a3ff8e77fe98e9bedef57fc2f8d98426f88c3eaa184377a6a4f281c4`. This is not a validated release.

Manual acceptance steps:

1. Import the exact ZIP into the intended `llmpda.sim`/Kit environment, open `scenes/highway_v4_physics.usda`, and ensure no legacy Script Editor traffic/perception/scenario controller is running.
2. With a fixed Condition, prepare before START, confirm the frozen plan digest, start, trigger TOR and verify one HMI execution with matching sealed/HMI/backend log digests. Repeat TOR and confirm warning execution remains single while takeover release remains correct.
3. With an authorized external research binding and approved stimulus library, prepare before START, then explicitly request a selected-traffic update while driving. Inspect a keep result and an approved replacement in separate controlled trials; verify only the validated pre-TOR replacement changes the frozen revision and TOR makes no external request. Confirm a pending/failed/late update retains the last valid revision.
4. Change a bound input before START and confirm stale preparation blocks the trial. After successful preparation, interrupt the provider and confirm the prepared trial still executes. Reset, complete and re-enable the extension to check event-file finalization, one panel/subscription and clean shutdown. Record acceptance or rejection here after manual review. The synthetic QA stimuli are not participant-approved.

## 13. Researcher decision

`PENDING`

Notes: Independent QA passed in cycle 7. Researcher manual Omniverse acceptance remains pending; branch commit/push and release-candidate delivery do not imply `USER_ACCEPTED`, a merge, or a validated release tag.

**2026-09-30 researcher decision: `USER_ACCEPTED`.** The researcher explicitly directed the Orchestrator to mark TASK-0021 through TASK-0024 completed/user accepted and merge all four branches to `main`, after checking that their features work together. This supersedes the pending decision above. The request does not report that the researcher performed the manual lab/Omniverse checks listed in Section 12; no such checks are claimed here. Integration validation and merge are Orchestrator-owned follow-up work, and this decision alone is not a validated release tag.
