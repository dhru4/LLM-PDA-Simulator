# TASK-0023 - Frozen pretrial warning preparation

**Status:** USER_ACCEPTED
**Created:** 2026-09-30
**Owner:** Orchestrator
**Baseline version:** v0.8.0 validated baseline plus TASK-0021 and TASK-0022 on `main` at `c5b84fb2afcaaa0629351ebaae61496672cb1115`
**Branch:** `codex/task-0023-frozen-warning-preparation`

## 1. Researcher request

Refactor warning generation and selection into an explicit **pretrial preparation** lifecycle. A preparation combines the selected Condition or warning policy, loaded personalization context, known scenario/preparation context, approved stimulus library, requested authorized personalization scopes, and any required external provider result. It produces one complete validated WarningPlan, freezes that plan with input provenance, and makes it available for later HMI execution independently of provider latency. Preparation can happen while the scenario is loaded before the driving trial. Fixed warnings use the same mechanism but resolve locally without a provider request. Expose meaningful not-prepared, preparing, prepared, failed, and stale status. Recognize changes to profile, scenario/context, Condition, stimulus library, or provider policy after preparation; prevent stale execution. Do not assume a number of study Conditions or fixed personalized components. The mentioned five-second lead time is an example, not a hardcoded trigger. Final study assignment and counterbalancing are outside this task. Do not commit or push this branch unless the task completes successfully.

## 2. Purpose / user value

Remove external network/model latency from the TOR execution path so fixed and personalized warnings can be comparably ready before the event. Preserve an auditable, immutable account of the exact validated stimulus and inputs that produced it.

## 3. Classification and scope

**task_class:** `CLASS_C`
**classification_rationale:** Novel lifecycle across provider, Condition, context, stimulus resolution, trial execution, and logging. It changes an architecture boundary relevant to experimental timing and therefore requires full design review and full applicable Omniverse QA.
**allow_list_pattern_id:** `N/A`
**allow_list_pattern_version:** `N/A`
**affected_domains:** warning preparation, decision/provider coordination, approved stimulus resolution, ScenarioManager/StudyService lifecycle, provenance logging, tests, documentation.
**protected_domains:** Scenario/Condition JSON semantics, authorized personalization scopes, fixed and legacy development paths, HMI execution contract, deterministic traffic and PhysX ego, read-only perception, participant data, reset/shutdown.
**expected_file_scope:** Preparation model/service and integration in `extension/llm_pda.simulator/llm_pda_simulator/`; targeted tests in `tests/`; `docs/EXPERIMENT_SCHEMA.md`, `docs/EXTERNAL_LLM_PIPELINE.md`, and related documentation. Exact paths await Research.
**known_pattern_reused:** `None`

### In scope

- Explicit preparation state machine and pretrial initiation/query surface independent of simulation time.
- Local fixed resolution and external authorized personalization converging on one validated frozen WarningPlan artifact.
- Canonical plan and source digests, selected stimulus IDs, provider generation/correlation identity, status, timestamp, and bounded failure/stale reason.
- Change detection and refusal to execute stale, failed, incomplete, or unprepared warnings; no provider call on the TOR execution path for prepared trials.
- Deterministic automated tests, full applicable Omniverse feature/regression/edge QA, and truthful execution logging.
- Record the observed Codex shell helper recovery in `docs/ENVIRONMENT.md` for future repository work.

### Out of scope

- Final study assignment, counterbalancing, number or identity of experimental Conditions, or choosing which components a study personalizes.
- New participant-facing words, HMI intensity values, prompt/knowledge-base content, or personalization policy.
- Hardcoding a five-second lead time, changing vehicle behavior, or silently changing saved Scenario/Condition JSON.

## 4. Protected baseline behavior

- HMI receives only a complete WarningPlan and does not decide the Condition or select stimuli.
- Existing fixed/no-warning and explicitly configured external modes preserve their approved meanings; requested personalization never falls back silently.
- Approved stimuli, assets, digests, scope authorization, strict provider validation, correlation, and stale-response rejection remain effective.
- RESET/reload/disable/shutdown release or invalidate transient work and leave no stale callback or worker.
- Logger records the actual plan/HMI result and never overwrites participant data or retains secrets/raw provider bodies.
- Scenario, Condition, traffic, ego, and perception ownership remain separate.

## 5. Researcher-controlled decisions

Actual study Conditions, personalization mapping or policy, scope selection for a study, stimuli approval, participant-facing wording, HMI intensity, prompts/knowledge-base content, and any safety-relevant behavior remain researcher-controlled. This task does not choose them.

## 6. Acceptance criteria

- [x] AC-1: A researcher-accessible pretrial action can prepare while a Scenario is loaded and the driving timeline has not begun; the preparation lifecycle is independent of TOR time.
- [x] AC-2: Both fixed and externally personalized paths produce one complete WarningPlan through a common validation/freeze boundary. Fixed preparation makes zero external requests.
- [x] AC-3: A prepared trial executes its frozen plan without waiting for or submitting a provider request at TOR. Unprepared, preparing, failed, and stale plans fail visibly and cannot silently execute a fixed substitute.
- [x] AC-4: Queryable status distinguishes `NOT_PREPARED`, `PREPARING`, `PREPARED`, `FAILED`, and `STALE` with a clear reason where applicable.
- [x] AC-5: The artifact is deeply immutable and carries canonical warning-plan, profile/context, scenario/preparation-context, Condition, stimulus-library, and provider-policy digests as applicable; it also records selected stimulus IDs, provider generation/correlation identity, preparation status, and timestamp.
- [x] AC-6: A relevant profile, scenario/context, Condition, library, provider policy, or requested-scope change marks the prior preparation stale and prevents later execution. Superseded/late provider completions cannot replace it.
- [x] AC-7: Requested personalization scopes remain general and independently authorized; no study-specific factor count, component mapping, or fixed lead time is embedded.
- [x] AC-8: Reset, abort, reload, and shutdown handle in-flight preparation deterministically, release resources, and preserve truthful logging of what was actually presented.
- [x] AC-9: Required offline checks and independent Omniverse smoke, regression, feature, and edge tests PASS before researcher handoff.

### Frozen Pre-QA obligations

**pre_qa_schema:** `llm_pda_pre_qa_v1`
**pre_qa_obligations_frozen:** YES
**pre_qa_freeze_authority:** Orchestrator approval TASK-0023-R1
**pre_qa_task_revision:** `TASK-0023-R1`
**pre_qa_source_commit:** `c5b84fb2afcaaa0629351ebaae61496672cb1115`
**pre_qa_researcher_approval_reference:** `TASK-0023-USER-REQUEST-2026-09-30`
**pre_qa_obligation_digest:** `8658699e8f5e0a0fb64228de77c86f5f841f2319c09996dbcdc6bcacf46d9e0f`

Approved read-only anchor path: `docs/qa/pre_qa_anchors/TASK-0023-v1.json`. The expected canonical SHA-256 is held in the Orchestrator handoff and must be supplied independently, never read or defaulted from candidate-controlled files.

```json
{
  "schema": "llm_pda_pre_qa_v1",
  "task_id": "TASK-0023",
  "obligations": [
    {
      "requirement_id": "PREQA-001",
      "description": "Pure warning preparation artifact and lifecycle module exists",
      "verification_type": "file_exists",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/warning_preparation.py",
      "required": true
    },
    {
      "requirement_id": "PREQA-002",
      "description": "Warning preparation tests pass",
      "verification_type": "test_passes",
      "target": "discover:tests/test_warning_preparation.py",
      "required": true
    },
    {
      "requirement_id": "PREQA-003",
      "description": "Fixed preparation is local and immutable",
      "verification_type": "test_exists",
      "target": "tests/test_warning_preparation.py#test_fixed_preparation_is_local_and_frozen",
      "required": true
    },
    {
      "requirement_id": "PREQA-004",
      "description": "External preparation completes before TOR execution",
      "verification_type": "test_exists",
      "target": "tests/test_warning_preparation.py#test_external_preparation_finishes_before_tor",
      "required": true
    },
    {
      "requirement_id": "PREQA-005",
      "description": "Changed inputs invalidate the prepared artifact",
      "verification_type": "test_exists",
      "target": "tests/test_warning_preparation.py#test_changed_inputs_make_preparation_stale",
      "required": true
    },
    {
      "requirement_id": "PREQA-006",
      "description": "Pretrial disclosure is durable before provider submission",
      "verification_type": "test_exists",
      "target": "tests/test_warning_preparation.py#test_pretrial_disclosure_precedes_provider_submit",
      "required": true
    },
    {
      "requirement_id": "PREQA-007",
      "description": "Late completion cannot replace the current artifact",
      "verification_type": "test_exists",
      "target": "tests/test_warning_preparation.py#test_late_completion_cannot_replace_prepared_artifact",
      "required": true
    },
    {
      "requirement_id": "PREQA-008",
      "description": "Existing constrained research selection tests pass",
      "verification_type": "test_passes",
      "target": "discover:tests/test_research_selection_contracts.py",
      "required": true
    },
    {
      "requirement_id": "PREQA-009",
      "description": "Existing external provider lifecycle tests pass",
      "verification_type": "test_passes",
      "target": "discover:tests/test_external_llm_provider.py",
      "required": true
    },
    {
      "requirement_id": "PREQA-010",
      "description": "Existing approved stimulus tests pass",
      "verification_type": "test_passes",
      "target": "discover:tests/test_warning_stimuli.py",
      "required": true
    },
    {
      "requirement_id": "PREQA-011",
      "description": "Existing non-overwriting logger tests pass",
      "verification_type": "test_passes",
      "target": "discover:tests/test_experiment_logger.py",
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
      "description": "Existing ScenarioManager seam tests pass",
      "verification_type": "test_passes",
      "target": "discover:tests/test_scenario_manager_seams.py",
      "required": true
    },
    {
      "requirement_id": "PREQA-014",
      "description": "Existing StudyService tests pass",
      "verification_type": "test_passes",
      "target": "discover:tests/test_study_service.py",
      "required": true
    },
    {
      "requirement_id": "PREQA-015",
      "description": "Saved Condition scientific semantics remain unchanged",
      "verification_type": "path_unchanged",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/condition_model.py",
      "required": true,
      "reference": "c5b84fb2afcaaa0629351ebaae61496672cb1115"
    },
    {
      "requirement_id": "PREQA-016",
      "description": "Saved Scenario scientific semantics remain unchanged",
      "verification_type": "path_unchanged",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/scenario_model.py",
      "required": true,
      "reference": "c5b84fb2afcaaa0629351ebaae61496672cb1115"
    },
    {
      "requirement_id": "PREQA-017",
      "description": "Approved stimulus validation and resolution remain unchanged",
      "verification_type": "path_unchanged",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/warning_stimuli.py",
      "required": true,
      "reference": "c5b84fb2afcaaa0629351ebaae61496672cb1115"
    },
    {
      "requirement_id": "PREQA-018",
      "description": "HMI execution semantics remain unchanged",
      "verification_type": "path_unchanged",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/hmi.py",
      "required": true,
      "reference": "c5b84fb2afcaaa0629351ebaae61496672cb1115"
    },
    {
      "requirement_id": "PREQA-019",
      "description": "Read-only perception remains unchanged",
      "verification_type": "path_unchanged",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/perception.py",
      "required": true,
      "reference": "c5b84fb2afcaaa0629351ebaae61496672cb1115"
    },
    {
      "requirement_id": "PREQA-020",
      "description": "PhysX ego control remains unchanged",
      "verification_type": "path_unchanged",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/ego_controller.py",
      "required": true,
      "reference": "c5b84fb2afcaaa0629351ebaae61496672cb1115"
    },
    {
      "requirement_id": "PREQA-021",
      "description": "Deterministic traffic remains unchanged",
      "verification_type": "path_unchanged",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/traffic_provider.py",
      "required": true,
      "reference": "c5b84fb2afcaaa0629351ebaae61496672cb1115"
    },
    {
      "requirement_id": "PREQA-022",
      "description": "Saved USD scene remains unchanged",
      "verification_type": "path_unchanged",
      "target": "scenes/highway_v4_physics.usda",
      "required": true,
      "reference": "c5b84fb2afcaaa0629351ebaae61496672cb1115"
    },
    {
      "requirement_id": "PREQA-023",
      "description": "Pre-QA trust harness remains unchanged",
      "verification_type": "path_unchanged",
      "target": "tools/qa/qa_harness.py",
      "required": true,
      "reference": "c5b84fb2afcaaa0629351ebaae61496672cb1115"
    }
  ]
}
```

## 7. Research / Solution Design

**Research Agent status:** COMPLETE

### Current implementation relevant to task

`ScenarioManager.prepare_trial` already freezes the optional category profile and projected Scenario preparation; `load_research_selection_binding` freezes an approved library and catalog before START. `run` checks their freshness, but `ConditionManager.activate_external_trial` creates the provider epoch/token only at START. `trigger_tor` then captures a post-TOR `ObservationContext` and calls `WarningDecisionManager.build_plan`; an external `begin` returns no plan, and `_drain_external_decision` later resolves and immediately presents it. Fixed plans are built at TOR. `WarningDecisionManager.last_plan`, `ConditionManager.last_warning_plan`, and HMI-facing plans are mutable dictionaries. The TASK-0022 research disclosure sink, `ExperimentLogger.record_research_disclosure`, requires an active participant event file and durably commits selected values before transport submission. These seams prevent a simple pretrial call to the current provider path.

### Recommended solution

1. Add a provider-neutral `WarningPreparation` owner with an explicit `prepare_warning(...)`, `preparation_status()`, and `prepared_warning()` seam through `StudyService` and `ScenarioManager`. Preparation is permitted after Scenario/Condition load while idle; it never starts the timeline, fires TOR, changes traffic, or presents HMI. The current researcher panel invokes `prepare_trial` only inside its START handler, so add a minimal **PREPARE WARNING** action there that applies the validated draft without starting the trial, plus a compact status/reason display; START must reuse that prepared identity rather than calling `prepare_trial` again and clearing it. Its states are `NOT_PREPARED`, `PREPARING`, `PREPARED`, `FAILED`, `STALE`. Return bounded reason and generation identity, not raw provider output. The five-second example remains an operator-chosen call time, not a timer or threshold.
2. Capture one canonical, versioned input record at the explicit preparation point: normalized Condition and authorization/requested scopes, frozen profile, full Scenario identity plus projected/captured preparation context, selected disclosure fields, approved library snapshot and IDs/catalog when applicable, and provider configuration/policy identities. Keep any captured `sim.*` values as a named, time/sequence-stamped preparation snapshot; do not silently substitute TOR values. Routine deterministic traffic motion after capture does not itself change that frozen input; changing the Scenario or explicitly replacing the captured context does. Reject unavailable selected fields. No participant/session ID enters the decision input or external request.
3. Local fixed and external paths converge on one finalization function: build the existing `llm_pda_warning_plan_v1`, resolve selected IDs through `resolve_stimuli_to_plan` where the approved library applies, validate completeness and authorized scope effects, then canonicalize and freeze the entire plan and provenance. A no-warning Condition yields a complete disabled plan. Legacy fixed Conditions without stimulus IDs retain their current exact message/modalities and record library/selected-ID provenance as not applicable; do not invent a catalog selection. Keep legacy external-v1 development semantics explicit while allowing its already authorized typed proposal to prepare early; research binding remains the required path for approved-ID selection. Neither path may silently fall back.
4. Make the stored artifact deeply immutable, preferably canonical UTF-8 plan bytes plus a digest and immutable metadata/input bytes (or an equivalently deep-frozen structure). Never expose a mutable reference. At execution, verify digest and current source identities, decode a fresh copy solely for the existing HMI/logger interfaces, and record the execution time separately. Do not rewrite `created_utc`, `simulation_time_s`, provenance, or digest at TOR. Artifact metadata includes plan digest, separate profile/scenario/preparation/Condition/library/provider-policy digests as applicable, requested scopes, selected IDs, generation/correlation/request identity, preparation timestamp, and preparation state. Keep secrets, endpoint, raw bodies, and identity out of artifact/provenance.
5. Move provider request ownership to a preparation generation independent of trial activation. Reuse the bounded one-worker transport and strict response validation, but correlate against the preparation generation/input digest rather than a token first created at START. A new preparation, changed input, reset of in-flight work, abort, disable, or shutdown invalidates pending ownership; late results cannot replace a frozen artifact. START may adopt a `PREPARED` artifact for the same source snapshot; reset/rerun of that same prepared trial retains the artifact if still current, while in-flight work is canceled. A fresh trial preparation clears it. Do not cancel an already frozen plan merely because the provider epoch advances at START/reset.
6. Preserve the TASK-0022 disclosure-before-submit guarantee. Before any pretrial research request and while the timeline is stopped, reserve a unique non-overwriting provisional participant event file using the selected trial log identity, durably commit the exact selected-only disclosure record, and have START adopt that same file after `reset_all` and provider activation without truncation; a missing/changed log identity or failed commit makes preparation `FAILED` and prevents submission. Fixed/no-warning preparation has no external disclosure, so it creates no provisional participant event file and ordinary logging still begins at START. Keep participant identity in local log ownership only, never in the request. This requires an explicit logger lifecycle API; do not call the current active-trial-only method without redesigning its ownership checks. If this exact pretrial reservation proves infeasible, return a design blocker to the Orchestrator rather than weakening the approved disclosure rule.
7. On input mutation, report `STALE` with a bounded reason and refuse START/TOR execution of the old artifact. At TOR, consume only a current `PREPARED` artifact through one common HMI path; record exact plan digest, selected IDs, preparation identity/status, and actual HMI result in the participant event log. No provider request, proposal completion, stimulus selection, or mutable plan construction occurs in the TOR callback. Decide whether an unprepared trial is blocked at START or reaches TOR and fails visibly; prefer blocking START so no participant is exposed to a trial with an absent warning. This is a runtime guard, not a new experimental fallback or Condition semantic.

### Alternatives considered

Rejected: merely queue the existing provider request five seconds before TOR. This still couples validity to a live timeline/event prediction and leaves no frozen, reusable artifact. Rejected: cache a mutable `WarningPlan` dictionary or provider proposal; either can drift after validation, and a proposal still needs TOR-time resolution. Rejected: write only a pretrial operational diagnostic and copy disclosure into the participant event log after START; that would weaken TASK-0022's durable participant-log-before-submit rule. Rejected: force every legacy fixed Condition through an empty/unselected stimulus library; that silently changes saved Condition meaning.

### Affected modules/files

Likely add `warning_preparation.py` (pure state/artifact/canonical validation) and focused tests. Integrate with `scenario_manager.py`, `study_service.py`, `condition_manager.py`, `warning_decision.py`, `external_llm_provider.py` and its request/context contracts, `experiment_logger.py`, and the existing `research_selection.py`/`warning_stimuli.py` resolver without changing their approval semantics. Update `docs/ARCHITECTURE.md`, `docs/EXPERIMENT_SCHEMA.md`, `docs/EXTERNAL_LLM_PIPELINE.md`, `docs/WARNING_STIMULI.md`, `docs/TEST_MATRIX.md`, and targeted test modules. No scene, traffic, physics, perception, or HMI modality redesign is needed.

### Technical sources / API assumptions

Repository sources: `PROJECT_RULES.md`, `docs/ARCHITECTURE.md`, `docs/EXPERIMENT_SCHEMA.md`, `docs/EXTERNAL_LLM_PIPELINE.md`, `docs/WARNING_STIMULI.md`, `docs/qa/QA_PROTOCOL.md`, and TASK-0021/22 manifests. Repository Memory v1 (`docs/memory/README.md`) is read-only advisory, with no approval or PASS authority; its independent-anchor lesson reinforces the Pre-QA gate. NVIDIA Kit's current [extension example](https://docs.omniverse.nvidia.com/kit/docs/kit-app-template/108.0/docs/streaming.html) pairs event subscriptions with `unsubscribe()` in `on_shutdown`; the preparation owner must likewise release callbacks and bounded worker resources. No new NVIDIA API is required if preparation uses the existing Kit-thread update drain.

### Risks and assumptions

The largest compatibility risk is the current provider's trial-token and active-logger coupling. Preserve a distinct preparation generation and a non-overwriting provisional participant log; do not reuse a START-created token or submit before durable disclosure. Fixed legacy plans may have no approved-library identity; represent that truthfully as not applicable. A prepared artifact cannot depend on live TOR observations; selected dynamic fields need an explicit captured preparation point, and the timestamp/sequence must be auditable. Changing provider policy means changing the operator-bound policy/version/digest identity, not attempting to detect unreported remote deployment changes. Local WAV bytes remain verified at HMI playback as the existing defense against post-preparation asset mutation. `WarningPlan` v1 provenance has a preparation-time timestamp; actual TOR/HMI time belongs to the execution event. No new study factors, scopes, wording, thresholds, or generation policy are inferred.

### Required automated tests

Test fixed, disabled, legacy external-v1, and approved-ID research preparation through the same finalizer; zero fixed/no-warning network requests; complete plan validation and deep immutability/copy isolation; deterministic canonical digests and source-specific staleness; selected-field/scope enforcement; approved-ID and WAV rejection; disclosure durability preceding submit; no participant identity in requests; provider timeout/malformed/wrong correlation/late result; superseded generation; pending reset/abort/shutdown; retained prepared artifact on same-trial reset; no TOR-path provider call; truthful plan/HMI event logging and non-overwrite of participant files. Include existing TASK-0021/22 contract, source, provider, logger, study, and decision tests plus four repository-root release-blocking commands.

### Required Omniverse/runtime tests

Tier 2: load the intended scene/extension, prepare fixed and research warnings before START with timeline stopped, query status, then cleanly disable. Tier 3: prove fixed and delayed external research paths become `PREPARED` before START, inspect canonical digests and selected IDs, run TOR and verify exactly one HMI execution without a TOR-time network request; exercise reset/rerun, actual plan/HMI logging, baseline traffic/ego/TOR behavior, and existing external-v1 compatibility. Tier 4: mutate each relevant input after preparation, reject stale START/TOR; delay/wrong-ID/invalid-scope/oversized response; asset tamper; disclosure commit failure; repeated prepare/reset/abort/disable cycles; confirm no stale callback/worker, no world mutation, no fixed fallback, and no overwritten participant file. Full applicable regression is required by architecture-boundary and multiple-subsystem triggers.

### Edge cases

Simultaneous reprepare and late completion; provider policy/configuration changed without Condition change; same-version library byte edit; profile reassignment; Scenario replaced while stage remains loaded; captured dynamic traffic data replaced; absent optional profile/field; no-warning plan; one authorized scope with approved counterpart; failed/stale status after reset; START before external completion; shutdown while a request is in flight; logger reservation collision or identity change; HMI playback-time WAV mismatch; malicious mutation of a returned plan copy; Kit timeline stopped during provider completion.

### Research handoff

`RECOMMEND_DESIGN_REVIEW`

## 8. Orchestrator design decision

**Decision:** APPROVED
**Approved design revision:** TASK-0023-R1
**Acceptance criteria frozen:** YES

Notes: Approved the Section 7 design. The researcher panel must offer a pre-START preparation action and status. The common finalizer freezes a complete validated plan; TOR only consumes it. External research disclosure must be durably committed to a non-overwriting participant event record before provider submission. START adopts that record. Fixed/no-warning preparation does not reserve a participant file. Captured preparation context is distinct from moving live traffic. The anchor is Orchestrator-owned and frozen before implementation; its canonical expected SHA-256 is supplied out of band.

## 9. Implementation record

**Implementation Agent status:** COMPLETE

### Files changed

- `docs/ENVIRONMENT.md`: narrow shell helper recovery note (Orchestrator-authored before implementation).
- `extension/llm_pda.simulator/llm_pda_simulator/warning_preparation.py`: canonical, immutable plan/input artifact and five-state lifecycle.
- `extension/llm_pda.simulator/llm_pda_simulator/scenario_manager.py`: pretrial preparation, source freshness, stopped-timeline provider completion, START guard, frozen TOR consumption, and lifecycle cleanup.
- `extension/llm_pda.simulator/llm_pda_simulator/experiment_logger.py`: unique pretrial participant event reservation, durable selected-only disclosure, tamper check, and START adoption.
- `extension/llm_pda.simulator/llm_pda_simulator/external_llm_provider.py`: generation-safe stale result handling and nonblocking bounded worker result transfer.
- `extension/llm_pda.simulator/llm_pda_simulator/study_service.py`: preparation/status/artifact and loaded-source query surfaces.
- `extension/llm_pda.simulator/llm_pda_simulator/scenario_editor.py`: PREPARE WARNING action, status, and START reuse of the prepared draft.
- `tests/test_warning_preparation.py`: artifact, status, staleness, pretrial disclosure, log adoption/tamper, and late result tests.
- `tests/test_scenario_manager_authority.py`, `tests/test_scenario_manager_seams.py`: updated source contracts for approved pretrial behavior.
- `docs/ARCHITECTURE.md`, `docs/EXPERIMENT_SCHEMA.md`, `docs/EXTERNAL_LLM_PIPELINE.md`, `docs/WARNING_STIMULI.md`, `docs/TEST_MATRIX.md`: documented the preparation and logging lifecycle.

### Implementation summary

Fixed and disabled warnings resolve locally through one validation/freeze boundary. External v1 and approved-ID research selection use the existing bounded worker and typed resolution before START. The artifact stores canonical plan and input bytes, SHA-256 digests, timestamp, generation/correlation, scopes, policy/library/profile/scenario identities, and selected stimulus IDs. START requires a current artifact, and TOR only presents a decoded copy and logs actual HMI outcome with artifact provenance. Research preparation reserves a unique participant event file and commits selected-only disclosure before request submission; START adopts the exact file. Reprepare/reset/abort/shutdown reject stale in-flight work, while same-source reset retains a frozen plan.

### Tests added/updated

Added `tests/test_warning_preparation.py` (six tests). Updated two source-contract tests to assert the approved pretrial boundary rather than obsolete TOR-time provider activation. Existing provider, research selection, stimulus, logger, decision, ScenarioManager, and StudyService suites pass.

### Commands executed

From repository root, all passed: `python tools/validate_project.py` (41 Python modules, 8 scenarios, 5 conditions); `python tools/validate_usd_paths.py scenes/highway_v4_physics.usda`; `python -m unittest discover -s tests -v` (316 tests); `python tools/build_extension.py` (development ZIP generated). `git diff --check` passed. No commit or push was made.

### Deviations / blockers

No approved-design deviation or design blocker. Omniverse smoke/regression/adversarial runtime acceptance remains for independent QA. The generated ZIP is a development build, not a researcher release candidate. The default shell helper failed before process creation; commands used the scoped escalated PowerShell workaround recorded in `docs/ENVIRONMENT.md`.

### Implementation handoff

`READY_FOR_PRE_QA: YES`

### QA cycle 0 repair 1 implementation addendum (2026-09-30)

QA cycle 0 found that `_warning_inputs()` parsed the external selection extension even for legacy fixed and no-warning Conditions. This raised before local warning resolution in the Kit feature smoke. I changed selection capture in `scenario_manager.py` to call `parse_selection` only when the Condition authorizes at least one personalization scope; fixed/no-warning inputs record an empty selected context. The external parser and its validation remain unchanged. `tests/test_warning_preparation.py` now executes the actual `_warning_inputs` method without importing Kit, proves that both legacy fixed and no-warning Conditions with no external extension reach a frozen plan, and proves an authorized external Condition still rejects the missing extension.

Repair checks from repository root all passed: `python tools/validate_project.py` (41 Python modules, 8 scenarios, 5 conditions); `python tools/validate_usd_paths.py scenes/highway_v4_physics.usda`; `python -m unittest discover -s tests -v` (317 tests); and `python tools/build_extension.py`. `git diff --check` passed. No commit or push was made. QA cycle 0 evidence remains in Section 10; independent Pre-QA replay and new Omniverse QA are required.

`READY_FOR_PRE_QA: YES` (repair 1)

## 10. QA record

**QA Agent status:** COMPLETE
**QA cycle:** 1
**Overall verdict:** PASS

### QA cycle 0 (historical FAIL)

### Automated/offline validation

Independent Pre-QA trust replay: `PRE_QA_READY`, 23/23, using the Orchestrator-supplied canonical anchor SHA-256 `508a88697f7d2c2abefef2b62e124cc7359ef66d63b9c489a96df392a826645c`. Tier 1 repository-root commands all exited 0: `python tools/validate_project.py`, `python tools/validate_usd_paths.py scenes/highway_v4_physics.usda`, `python -m unittest discover -s tests -v`, and `python tools/build_extension.py`. Full outputs are in the QA cycle 0 evidence directory.

### Omniverse/runtime environment

- application/build: `llmpda.sim 0.1.0`, Kit `110.2.0`, repository development extension `llm_pda.simulator-0.8.0`
- scene: `scenes/highway_v4_physics.usda`
- runtime test status: Tier 2 standard Kit smoke PASS; feature smoke FAIL; tiers 3–4 NOT_EXECUTED under the strict stop rule.

### Regression tests

The standard Kit smoke passed scene load, extension provenance, play/stop/reset, log observation, stage close, and clean process exit. Full applicable regression was NOT_EXECUTED after the Tier 2 feature smoke failure.

### Feature tests

Tier 2 fixed-warning pre-START preparation failed after the saved scene opened, the fixed Condition loaded successfully, and status reported `NOT_PREPARED`. `ScenarioManager.prepare_warning()` raised `ValueError: Condition extension 'llm_pda.external_context_v1' is required.` A legacy fixed Condition intentionally has no external context extension. This prevents fixed warnings from entering the common preparation lifecycle.

### Edge/adversarial tests

NOT_EXECUTED because Tier 2 failed.

### Evidence/logs

- Full raw logs/evidence path on disk: `docs/qa/evidence/TASK-0023/qa_cycle_0/`; Kit feature run `tier2_feature/20260930T191100223290Z-b30c14470865483b83ebf0cf9844b5ed/` includes `probe_evidence.json`, `wrapper_evidence.json`, `kit_stdout.log`, and `kit_run.log`. Standard smoke run: `tier2_smoke/20260930T190710268Z-a5fa581da90e4bffb98e862d581e86c3/`.
- Concise handoff excerpt/run ID: `20260930T191100223290Z-b30c14470865483b83ebf0cf9844b5ed`; `scenario_manager.py:737` calls `parse_selection(...)` unconditionally for fixed preparation; the parser rejects absent external extension.

### Failure details

Expected: loaded legacy fixed Condition resolves locally to a complete frozen `WarningPlan` before START, with no external selection extension or provider request. Observed: `prepare_warning()` raises before local resolution. Reproduce in Kit: open `highway_v4_physics.usda`; create `ScenarioManager`; load `m8_condition_demo.json` with `events=[]` and `fixed_visual_only.json`; call `prepare_trial`, confirm idle `NOT_PREPARED`, then call `prepare_warning` with a QA trial identity. Traceback and exact timestamps are in the feature-run evidence. No production repair was made by QA.

### Failure classification recommendation

`IMPLEMENTATION_ERROR`

### QA cycle 1 (repair 1): PASS

Independent Pre-QA trust replay: `PRE_QA_READY`, 23/23 required obligations, with the expected canonical anchor SHA-256 supplied separately by the Orchestrator (`508a88697f7d2c2abefef2b62e124cc7359ef66d63b9c489a96df392a826645c`). The replay is saved at `docs/qa/evidence/TASK-0023/qa_cycle_1/independent_pre_qa_replay.json`.

Tier 1: all four repository-root commands exited 0: `python tools/validate_project.py`, `python tools/validate_usd_paths.py scenes/highway_v4_physics.usda`, `python -m unittest discover -s tests -v` (317 tests), and `python tools/build_extension.py`. Complete outputs and command metadata are in `docs/qa/evidence/TASK-0023/qa_cycle_1/`. `git diff --check` also exited 0. No commit or push was made by QA.

Tier 2: the standard Kit smoke passed on `llmpda.sim 0.1.0`, Kit `110.2.0`, repository extension `llm_pda.simulator-0.8.0`, and `scenes/highway_v4_physics.usda`, including scene/prim and extension provenance, play/stop/reset, log observation, stage close, and clean natural exit. The exact cycle-0 fixed-warning failure was rerun in Kit and passed: pre-START fixed preparation reached `PREPARED`, retained its canonical digest through START/TOR/reset, and made no external request.

Tier 3: independent Kit runs passed for fixed and disabled local plans, delayed external-v1 preparation, approved-ID research selection through an isolated synthetic library, the researcher panel's PREPARE WARNING → START → RESET handlers, and scheduled traffic speed change → TOR → trial end. Assertions covered zero TOR-time provider requests, pretrial selected `sim.ego` data matching the captured read-only perception snapshot, canonical plan/source digests and defensive copy isolation, selected IDs and library digest, durable selected-only disclosure already present at provider submission, START adoption of that same participant event file, exactly one logged warning plan with matching preparation digest and actual HMI result, truthful disabled nonpresentation, unchanged world on perception update, movement of the PhysX ego and kinematic lead vehicle, takeover release, and deterministic event order. Reset retained the current frozen artifact.

Tier 4: Kit runs passed for unprepared START rejection; changed Condition, profile, Scenario, library bytes, provider enablement, and approved WAV bytes staling or blocking prior preparation; wrong request ID and oversized response failing without fixed fallback; delayed responses after reset/abort not restoring an artifact; explicit re-preparation recovery; changed pretrial participant-log identity blocking START; and disclosure commit failure blocking transport submission. Synthetic QA fixtures and loopback/injected transport were used. No live external provider, participant stimulus approval, or acoustic audibility claim was tested.

Evidence audit: `docs/qa/evidence/TASK-0023/qa_cycle_1/qa_cycle_1_audit.json` reports PASS for the independent anchor replay, four offline commands, standard Kit smoke, and ten selected feature/regression/edge Kit runs. Every selected run has full raw Kit stdout and `kit_run.log`, a natural zero process exit, run start/end markers, and no unexpected Kit error or traceback after the run marker. Earlier QA-fixture timing/observation failures remain preserved in separate run directories and were corrected only in QA-owned probe files. Full cycle-0 evidence remains unchanged. Failure classification for cycle 1: `NONE`.

## 11. Orchestrator routing decision

**Route:** Implementation `READY_FOR_PRE_QA` -> independently anchored `PRE_QA_READY` -> QA cycle 0 `FAIL / IMPLEMENTATION_ERROR` -> Implementation repair 1 -> renewed `PRE_QA_READY` -> QA cycle 1 `PASS` -> `READY_FOR_USER`
**QA-triggered repair/retry cycles used:** 1 / 3
**Retry circuit breaker:** OPEN

Reason/evidence: The Orchestrator ran the frozen TASK-0023-R1 gate against the approved read-only anchor using its independently retained canonical SHA-256. Result: `PRE_QA_READY`, 23/23 required obligations passed, no protected-path drift. Machine-readable evidence: `docs/qa/evidence/TASK-0023/pre_qa_readiness.json`. This is readiness evidence, not a QA correctness verdict. Initial QA cycle 0 is authorized; repair counter remains 0/3.

QA cycle 0 stopped at Tier 2 feature smoke. A legacy fixed Condition has no external context extension, but `ScenarioManager._warning_inputs` unconditionally calls `parse_selection`, causing `prepare_warning()` to raise before local resolution (`scenario_manager.py:737`; Kit run `20260930T191100223290Z-b30c14470865483b83ebf0cf9844b5ed`). I classify this `IMPLEMENTATION_ERROR` and dispatch the first QA-triggered repair to Implementation, incrementing the counter to 1/3. The allowed change is to make selection capture conditional on an authorized external selection path and add a regression for legacy fixed/no-warning preparation. Preserve the frozen anchor, Scenario/Condition semantics, provider validation, pretrial disclosure rule, and all cycle 0 evidence. After the repair, return through `READY_FOR_PRE_QA`; the Orchestrator must rerun the anchored gate before a new QA cycle.

Repair 1 returned `READY_FOR_PRE_QA` after guarding external selection capture and adding fixed/no-warning regression coverage. The Orchestrator reran the unchanged frozen anchor with the independently retained SHA-256: `PRE_QA_READY`, 23/23 required obligations, no protected-path drift; evidence is `docs/qa/evidence/TASK-0023/pre_qa_readiness_r1.json`. QA cycle 1 is authorized. The repair/retry counter remains 1/3 until another QA-triggered rework is dispatched.

QA cycle 1 issued independent PASS across the four required offline commands (317 tests), standard Kit smoke, and ten selected Kit feature/regression/edge runs. The task-specific evidence audit is `docs/qa/evidence/TASK-0023/qa_cycle_1/qa_cycle_1_audit.json`; full raw logs and preserved QA-fixture attempts remain under that cycle. The production candidate did not change during QA. I accept the QA PASS and move the task to `READY_FOR_USER` for researcher manual acceptance. No live provider or participant-approved warning library was tested, and software playback-call evidence is not physical audibility approval. No commit, push, merge, or validated tag was made.

## 12. Researcher handoff

**Ready for researcher:** YES — for controlled manual acceptance of the QA-approved simulator capability.

Release-candidate artifact: `dist/llm_pda.simulator-0.8.0.zip` (QA-built local package), SHA-256 `017db61db2c2393c855ba93113188b850d59d878d161105cd79c595bab4484ad`. This is not a validated release.

Manual acceptance steps:

1. Import the exact ZIP into the intended `llmpda.sim`/Kit environment, open `scenes/highway_v4_physics.usda`, and ensure no legacy Script Editor traffic/perception/scenario controller is running.
2. Load a fixed-warning Condition and Scenario. While the timeline is stopped, use **PREPARE WARNING** and confirm `PREPARED` and its plan/input digests before **START TRIAL**. Trigger TOR, verify one HMI execution and the matching plan digest in the participant event record, then RESET and confirm deterministic reuse.
3. If an approved stimulus library and external research provider are available, load the approved context/binding and authorized scopes, prepare before START, inspect selected IDs/library digest, then verify TOR uses the frozen plan without a new provider request. Change one input before START and confirm `STALE` blocks the old plan. Do not treat the bundled empty template or synthetic QA stimuli as participant-approved.
4. Disable and re-enable the extension and repeat a preparation. Confirm one researcher panel and no stale warning or callback. Record researcher acceptance or rejection here after manual review.

## 13. Researcher decision

`USER_ACCEPTED`

Notes: Researcher explicitly accepted and marked TASK-0023 completed on 2026-09-30 after independent QA PASS. This records acceptance of the frozen pretrial preparation capability; the live-provider, participant-approved stimulus, and manual lab checks listed above were not performed as part of QA. No merge to main or validated release tag is implied.
