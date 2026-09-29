# TASK-0019 - Versioned personalization and preparation context

**Status:** USER_ACCEPTED
**Created:** 2026-09-29
**Owner:** Orchestrator
**Baseline version:** v0.8.0 plus task 18 branch lineage (`47a1938`); task 18 was separately marked `USER_ACCEPTED` on 2026-09-29, with no validated tag

## 1. Researcher request

Add a small, versioned, frozen personalization context loaded before a trial from presession or manually assigned categories. Keep it independent of participant/session identity, give it a deterministic digest, log the exact locally used context, and expose approved fields through explicit external data-source selection. Add a separate stable scenario/preparation source; keep both distinct from live TOR-time measurements. No live sensing or inference, condition coupling, unapproved free text, study-specific personalization logic, or changed warning behavior.

## 2. Purpose / user value

Provide reproducible, privacy-conscious preparation inputs for a future external RAG/LLM or other personalization method without changing current experiment conditions.

## 3. Classification and scope

**task_class:** `CLASS_C`
**classification_rationale:** New versioned context and external-source boundary affect schema, data minimization, logging, and runtime lifecycle across multiple subsystems; no exact ACTIVE CLASS A pattern is established.
**allow_list_pattern_id:** `N/A`
**allow_list_pattern_version:** `N/A`
**affected_domains:** external data-source registry, trial preparation, local logging, configuration/schema
**protected_domains:** participant/session identity, Scenario/Condition semantics, fixed warning behavior, live measurements, traffic/ego/PhysX/HMI ownership, external security boundary
**expected_file_scope:** relevant `extension/llm_pda.simulator/llm_pda_simulator` context/source/integration modules, tests, schema/developer docs, this manifest and QA evidence; exact files pending Research
**known_pattern_reused:** `None`

### In scope

- A bounded, versioned, immutable personalization context and deterministic identity.
- Stable, separate scenario/preparation context with a frozen source identity.
- Explicit opt-in selection of these fields in the existing external-source architecture.
- Local provenance logging and deterministic lifecycle, with tests.

### Out of scope

- Live physiological sensing, eye tracking, emotion or fatigue inference, and devices.
- Study-specific condition changes, prompts, RAG/LLM behavior, or warning personalization rules.
- Participant/session identifiers in personalization or automatic external requests.
- Sensitive or unnecessary free text.

## 4. Protected baseline behavior

- Existing Scenario and Condition JSON meanings remain unchanged.
- Existing selected live sources and provider-neutral WarningPlan/HMI flow remain unchanged.
- Fixed trials need no profile and no new external payload by default.
- Participant data cannot be overwritten; reset and extension re-enable remain deterministic.

## 5. Researcher-controlled decisions

No study design, condition, personalization logic, participant wording, or HMI levels are authorized by this task. Research should keep the schema structural and minimal.

## 6. Acceptance criteria

- [x] AC-1: A small allowlisted v1 context can be loaded before trial, validated, frozen, and assigned a stable digest independent of input key order.
- [x] AC-2: Participant/session IDs and arbitrary free text are rejected or excluded from the context and external payload.
- [x] AC-3: A stable pretrial scenario context is frozen separately from live runtime observations.
- [x] AC-4: Registry-driven external selection exposes namespaced approved preparation fields only when selected; unselected fields are absent, and frozen observations cannot drift during a request.
- [x] AC-5: Trial-local audit records exact context version/digest and approved canonical values used, without overwriting existing participant data.
- [x] AC-6: Missing, malformed, stale, and reset/reload cases fail clearly and preserve baseline behavior; no silent personalized-to-fixed fallback.
- [x] AC-7: Required offline validation and independent applicable Omniverse QA execute successfully before researcher handoff.

### Frozen Pre-QA obligations

**pre_qa_schema:** `llm_pda_pre_qa_v1`
**pre_qa_obligations_frozen:** YES
**pre_qa_freeze_authority:** Orchestrator approval TASK-0019-R1
**pre_qa_task_revision:** `TASK-0019-R1`
**pre_qa_source_commit:** `47a1938cd719f9b86b09698d5bf2d873ea9fdf66`
**pre_qa_researcher_approval_reference:** `TASK-0019-RESEARCHER-REQUEST-2026-09-29`
**pre_qa_obligation_digest:** `35c8d019c7f5b93b16092adaadef96384bac5d306ee0075bfc42ab8504942656`

Approved read-only anchor path: `docs/qa/pre_qa_anchors/TASK-0019-v1.json`
Expected canonical anchor SHA-256: supplied independently by Orchestrator to the gate and QA; do not trust or default from candidate-controlled files.

```json
{
  "schema": "llm_pda_pre_qa_v1",
  "task_id": "TASK-0019",
  "obligations": [
    {
      "requirement_id": "PREQA-001",
      "description": "Pure versioned personalization and scenario preparation contracts exist",
      "verification_type": "file_exists",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/personalization_context.py",
      "required": true
    },
    {
      "requirement_id": "PREQA-002",
      "description": "Personalization and scenario preparation deterministic tests pass",
      "verification_type": "test_passes",
      "target": "discover:tests/test_personalization_context.py",
      "required": true
    },
    {
      "requirement_id": "PREQA-003",
      "description": "External source selection and request minimization regression passes",
      "verification_type": "test_passes",
      "target": "discover:tests/test_external_llm_sources.py",
      "required": true
    },
    {
      "requirement_id": "PREQA-004",
      "description": "External provider lifecycle and selected-source rejection regression passes",
      "verification_type": "test_passes",
      "target": "discover:tests/test_external_llm_provider.py",
      "required": true
    },
    {
      "requirement_id": "PREQA-005",
      "description": "Scenario manager preparation and lifecycle seam regression passes",
      "verification_type": "test_passes",
      "target": "tests.test_scenario_manager_seams",
      "required": true
    },
    {
      "requirement_id": "PREQA-006",
      "description": "Study service preparation facade regression passes",
      "verification_type": "test_passes",
      "target": "tests.test_study_service",
      "required": true
    },
    {
      "requirement_id": "PREQA-007",
      "description": "Trial logger provenance and non-overwrite regression passes",
      "verification_type": "test_passes",
      "target": "tests.test_experiment_logger",
      "required": true
    },
    {
      "requirement_id": "PREQA-008",
      "description": "Researcher external selection binding regression passes",
      "verification_type": "test_passes",
      "target": "discover:tests/test_researcher_external_llm.py",
      "required": true
    },
    {
      "requirement_id": "PREQA-009",
      "description": "Saved experiment configuration selection regression passes",
      "verification_type": "test_passes",
      "target": "tests.test_experiment_configuration",
      "required": true
    },
    {
      "requirement_id": "PREQA-010",
      "description": "Condition authorization and warning safety boundary remain unchanged",
      "verification_type": "path_unchanged",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/warning_decision.py",
      "required": true,
      "reference": "47a1938cd719f9b86b09698d5bf2d873ea9fdf66"
    },
    {
      "requirement_id": "PREQA-011",
      "description": "Scenario scientific schema remains unchanged",
      "verification_type": "path_unchanged",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/scenario_model.py",
      "required": true,
      "reference": "47a1938cd719f9b86b09698d5bf2d873ea9fdf66"
    },
    {
      "requirement_id": "PREQA-012",
      "description": "Read-only perception remains unchanged",
      "verification_type": "path_unchanged",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/perception.py",
      "required": true,
      "reference": "47a1938cd719f9b86b09698d5bf2d873ea9fdf66"
    },
    {
      "requirement_id": "PREQA-013",
      "description": "PhysX ego controller remains unchanged",
      "verification_type": "path_unchanged",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/ego_controller.py",
      "required": true,
      "reference": "47a1938cd719f9b86b09698d5bf2d873ea9fdf66"
    },
    {
      "requirement_id": "PREQA-014",
      "description": "Deterministic traffic provider remains unchanged",
      "verification_type": "path_unchanged",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/traffic_provider.py",
      "required": true,
      "reference": "47a1938cd719f9b86b09698d5bf2d873ea9fdf66"
    },
    {
      "requirement_id": "PREQA-015",
      "description": "HMI execution backend remains unchanged",
      "verification_type": "path_unchanged",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/hmi.py",
      "required": true,
      "reference": "47a1938cd719f9b86b09698d5bf2d873ea9fdf66"
    },
    {
      "requirement_id": "PREQA-016",
      "description": "Saved USD scene remains unchanged",
      "verification_type": "path_unchanged",
      "target": "scenes/highway_v4_physics.usda",
      "required": true,
      "reference": "47a1938cd719f9b86b09698d5bf2d873ea9fdf66"
    },
    {
      "requirement_id": "PREQA-017",
      "description": "External transport and credential boundary remain unchanged",
      "verification_type": "path_unchanged",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/external_llm_connector.py",
      "required": true,
      "reference": "47a1938cd719f9b86b09698d5bf2d873ea9fdf66"
    },
    {
      "requirement_id": "PREQA-018",
      "description": "Pre-QA trust harness remains unchanged",
      "verification_type": "path_unchanged",
      "target": "tools/qa/qa_harness.py",
      "required": true,
      "reference": "47a1938cd719f9b86b09698d5bf2d873ea9fdf66"
    }
  ]
}
```

## 7. Research / Solution Design

**Research Agent status:** COMPLETE

### Current implementation relevant to task

- TASK-0017 supplies `DataSourceDescriptor`, `DataSourceRegistry`, `ObservationContext`, `ObservationSample`, canonical JSON/SHA-256 helpers, and the exact Condition `extensions["llm_pda.external_context_v1"]` source/field selection. `ExternalLLMProvider.begin()` validates the selection, collects selected samples, and builds the canonical request. The connector is transport-only. TASK-0018 discovers source descriptors through `StudyService.external_llm_descriptors()`, so registered fields flow to its checkbox selection UI.
- `ScenarioManager.prepare_trial()` normalizes and validates a Scenario and Condition. `run()` resets state, activates the external trial, starts the timeline, then starts `ExperimentLogger`. `trigger_tor()` captures the live `ObservationContext` on the Kit thread. Reset/abort/completion/shutdown invalidate external ownership. The current `ObservationContext` contains only runtime perception, automation, trial, and runtime mappings.
- `ExperimentLogger.start_trial()` stores local participant/session identifiers plus exact Scenario and Condition snapshots in a unique, non-overwriting trial event file. External operational events are deliberately typed and redacted. The new preparation audit belongs in trial metadata, never in operational LLM diagnostics or participant identity fields.
- Scenario v2 has stable normalized pretrial facts (`scenario_name`, `random_seed`, enabled event trigger/action definitions). No Scenario/Condition schema change is needed. There is no current driver-profile owner or frozen pretrial context.

### Recommended solution

1. Add a pure `personalization_context.py` module with an exact `llm_pda_personalization_context_v1` input schema and immutable canonical snapshot. Required keys: `schema` and `profile_category_id`. Optional keys: `visual_availability`, `auditory_availability`, `preferred_modality`, `workload_category`, `driving_familiarity`, `automation_familiarity`, `personalization_rule_version`. Permit only explicitly documented short ASCII category tokens/enumerated values; reject extra keys, nested objects, free text, identifiers named participant/session, oversized values, and non-JSON values. Suggested availability codes: `available`, `limited`, `unavailable`, `unspecified`; modality: `visual`, `auditory`, `tactile`, `none`, `unspecified`; workload: `low`, `medium`, `high`, `unspecified`; familiarity: `none`, `basic`, `experienced`, `unspecified`. These are externally assigned labels only: the simulator does not infer them or give them decision semantics. Use an exact short token syntax for category/rule IDs, document that `profile_category_id` must name a category rather than a person, and make the external rule version optional because no rule is executed in this task. Absence of an optional field is distinct from `unspecified` and is never silently filled.
2. Compute a full-context digest as SHA-256 of existing `canonical_json_bytes()` over the exact validated, versioned canonical object. Freeze by defensive copying at load/finalization and expose copies or immutable values only. Define a separate `llm_pda_scenario_preparation_v1` snapshot derived only from the normalized, validated, loaded Scenario before START: `scenario_schema`, a bounded safe `scenario_name` if suitable for external disclosure, `scenario_digest` of the full normalized Scenario, `random_seed`, and a small bounded `planned_hazards` summary derived from enabled `traffic_speed_change` events using fixed fields such as action type, approved traffic target, trigger type, and finite trigger/target-speed values. Exclude arbitrary descriptions, event free text, participant/session IDs, Condition contents, TOR measurements, and live hazard/TTC values. If existing Scenario names cannot meet a safe token bound, preserve the local Scenario unchanged and mark that preparation field unavailable to external selection; the digest and typed hazard summary remain usable. Give the preparation snapshot its own schema/digest, distinct from the full Scenario digest. Do not modify Scenario normalization or existing event meanings.
3. Add explicit pretrial loading through `StudyService`/`ScenarioManager` (a validated mapping or JSON file read through a narrow loader, never via `experiment_context`/participant or Condition). Allow assignment only while no trial is running or logging. A fresh `prepare_trial()` must not inherit a previous trial's profile; require explicit assignment for the new preparation, or expose an explicit prepare argument with default `None`. At START, before timeline play, external activation, and logger start, freeze the currently prepared profile and scenario snapshot together; reject an invalid or stale preparation without changing trial state. A missing profile remains legal for fixed trials and scenario-only external selection. If a selected personalization source is unavailable, fail the external request with the existing typed rejection path, never substitute a fixed warning. Keep the frozen pair for deterministic RESET/re-run of the same prepared trial; clear on new preparation and shutdown. Do not carry profile data across participants through implicit defaults.
4. Extend the existing immutable `ObservationContext` with an explicitly named, frozen preparation mapping or typed snapshots. At TOR, copy those pretrial snapshots into the observation envelope without recomputing from mutable manager/profile/scenario state. Register `prep.personalization.v1` and `prep.scenario.v1` as ordinary `DataSource` adapters in `default_registry()`. Their descriptor fields are the approved individual fields, including `schema` and digest fields where useful. `collect()` returns `ObservationSample` from the frozen preparation values and lets `DataSourceRegistry` apply exact field selection. For preparation samples set `simulation_time_s=0.0` and `source_sequence=0` (documented as pretrial origin), or add a backward-compatible explicit origin marker; do not stamp them with TOR simulation time/sequence. Existing live `sim.*` sources retain TOR semantics. No unstructured profile dictionary or entire Scenario enters `metadata`, `decision_context`, or the connector. No source is selected by default. TASK-0018 descriptor-driven UI should reveal the new fields without hard-coded UI edits; verify the display group and saved selection round trip.
5. Extend `ExperimentLogger.start_trial()` with a separate local `personalization_context` snapshot (`schema`, canonical values, digest) and `scenario_preparation` snapshot/digest, deep-copied into the unique trial event file. Record exact assigned pretrial input, including fields not selected externally, for local provenance; record selected source/field manifest and existing request/selection digests through the current typed LLM event path. Never put participant/session IDs in either preparation object or the outbound request. Do not log a raw file path, arbitrary profile text, or entire outbound request. Preserve CSV columns, existing event semantics, and non-overwrite naming.
6. Keep Condition v1 and external selection schema v1 unchanged; v1 of each new source makes field meaning explicit. Later semantic changes require new context/source schema and source IDs. Document category meanings, canonicalization, sample origin, loading order, local versus external disclosure, and absence/failure behavior in `docs/EXPERIMENT_SCHEMA.md` and `docs/EXTERNAL_LLM_PIPELINE.md`.

**Implementation sequence:** pure validation/frozen snapshots and unit tests; scenario projection and tests; registry adapters/request tests; service/manager lifecycle integration; logger audit; documentation and full regressions. If an explicit loader is added, retain source-file contents only long enough to validate and freeze; never retain participant identity in its API.

### Alternatives considered

- Adding a `profile` dictionary to `decision_context` or provider metadata: rejected because it bypasses exact registry selection and weakens data minimization.
- Adding driver fields to `LiveState`, Perception, Scenario, or Condition: rejected because those owners represent measured world state, physical scenario, and study manipulation respectively; it also risks changing existing JSON semantics.
- Sampling profile/scenario anew at TOR: rejected because pretrial provenance could drift if a mutable object changes between START and TOR.
- Building a separate preparation transport/prefetch path: rejected because this task asks for reusable data sources, not a new communication path or timing policy. A future move out of the TOR path can consume the same frozen snapshots without changing their identity.

### Affected modules/files

- Add `extension/llm_pda.simulator/llm_pda_simulator/personalization_context.py` (pure schema, canonicalization, freeze, scenario projection; a separate preparation module is acceptable if clearer).
- Modify `external_llm_contracts.py` (`ObservationContext` additive frozen preparation input), `external_llm_sources.py` (two adapters/registry), `scenario_manager.py` (pretrial owner, capture, lifecycle), `study_service.py` and possibly `platform_runtime.py` (explicit pretrial load/prepare seam), `experiment_logger.py` (local audit).
- Add/update targeted `tests/test_personalization_context.py`, `tests/test_external_llm_sources.py`, `tests/test_external_llm_provider.py`, `tests/test_scenario_manager_seams.py`, `tests/test_experiment_logger.py`, and TASK-0018 descriptor/selection tests where affected. Update `docs/EXPERIMENT_SCHEMA.md`, `docs/EXTERNAL_LLM_PIPELINE.md`, and this manifest. Do not change scene, USD paths, PhysX, traffic, perception, HMI, or experimental Condition files.

### Technical sources / API assumptions

- Repository contracts and lifecycle: `external_llm_contracts.py`, `external_llm_sources.py`, `external_llm_provider.py`, `scenario_manager.py`, `experiment_logger.py`, `scenario_model.py`, `study_service.py`, `platform_runtime.py`; architecture/selection contract in `docs/EXTERNAL_LLM_PIPELINE.md`; TASK-0017 and TASK-0018 manifests. This design uses Python standard-library JSON/SHA-256 already wrapped by `canonical_json_bytes()`/`canonical_digest()` and introduces no Omniverse, USD, PhysX, network, or vendor API assumption. External documentation is not needed for these repo-local mechanisms.

### Risks and assumptions

- A token syntax cannot prove a `profile_category_id` is non-identifying. The schema rejects obvious identity keys, and the loading API/docs must explicitly require a category ID; QA should verify no participant/session propagation. Study operators remain responsible for category assignments.
- `ObservationSample` currently names simulation time and source sequence. Fixed pretrial `0.0/0` must be documented and tested so external consumers do not interpret preparation as a TOR measurement. A future request schema may add explicit preparation/runtime partitions; this task keeps v1 wire compatibility.
- `scenario_name` and existing event IDs are researcher-authored strings. Do not transmit them without strict validation; omission of an unsafe selected field must reject selection rather than silently sanitize it. `scenario_digest` alone does not disclose content.
- Logger metadata contains participant identity locally by design. Keep the new canonical context as a separate field; no identity lookup or automatic copying. Monitor snapshots currently show selected observations, so selected profile values can appear in the in-memory researcher monitor; document this and clear it under the existing lifecycle.
- Preparation must be frozen before side effects of START. A later mutation of caller-owned JSON, manager scenario, or profile input must not alter the active snapshot/digest. Reject attempts to replace an active context; re-preparation explicitly establishes a new one.

### Required automated tests

- Key-order-independent digest; schema/version rejection; unknown/sensitive/free-text/nested/oversized field rejection; enum and token validation; optional absent versus explicit `unspecified`; defensive immutability after caller mutation.
- Scenario projection from validated normalized Scenario: enabled known hazard summary only, bounded finite numeric values, stable digest across key order, no Condition/live measurements/arbitrary event text, unsafe-name behavior, and unchanged legacy Scenario semantics.
- Exact registry descriptors and selected-only request observations; new source schemas/digests/origin time and sequence; unselected profile absent; missing selected profile rejects without fallback; participant/session canary absent from serialized request and monitor. Existing live-source sample behavior remains unchanged.
- Prepare/START/RESET/re-run/new prepare/abort/complete/shutdown lifecycle: freeze before trial effects; no stale cross-participant profile; caller mutation does not drift; active replacement rejected; fixed/no-warning paths make no request.
- Trial event file records exact canonical local context plus digests once per run; non-overwriting second run; CSV compatibility and no profile/file path in operational diagnostics.
- Existing four release-blocking commands, including `python tools/validate_project.py`, `python tools/validate_usd_paths.py scenes/highway_v4_physics.usda`, `python -m unittest discover -s tests -v`, and `python tools/build_extension.py`.

### Required Omniverse/runtime tests

- Prepare with a manually assigned profile and scenario; START and TOR under an explicitly selected external Condition; capture the outgoing request and verify only selected `prep.*` fields, fixed pretrial sample origin, matching local trial-log context/digests, and no participant/session IDs. Verify current live `sim.*` fields still reflect the TOR frame and accepted provider output still goes only through WarningPlan/HMI.
- Run fixed/no-warning with no profile: no external request or behavior change. Run an external condition selecting an unavailable profile: explicit rejection/no HMI from external output. Mutate source input after START and verify TOR payload/log retain the frozen version.
- RESET and rerun same preparation produce identical preparation digests; new preparation for another participant starts without inherited profile; abort/complete/disable/re-enable clear old request/monitor state and cannot deliver stale output. Run required baseline and external-provider regression per `docs/TEST_MATRIX.md` and `docs/qa/QA_PROTOCOL.md`.

### Edge cases

- Missing profile; malformed/unknown schema; extra `participant_id`/`session_id` key; arbitrary prose/Unicode token; oversized values; unknown category enum; incompatible preferred modality and availability (record assignment without inventing behavioral reconciliation); mutation between load, prepare, START, and TOR; selected missing field; invalid scenario hazard numeric/unsafe name; multiple enabled hazards and deterministic ordering; reset followed by new participant; delayed stale response after reset/shutdown.

### Research handoff

`RECOMMEND_DESIGN_REVIEW`

## 8. Orchestrator design decision

**Decision:** APPROVED
**Approved design revision:** TASK-0019-R1
**Acceptance criteria frozen:** YES

Notes: Approved the section 7 design and AC-1 through AC-7. Use the exact v1 enum/token allowlist and freeze before START side effects. An unsafe researcher-authored scenario name is unavailable externally without altering the local Scenario. No profile is inherited on a fresh preparation; RESET/re-run of the same prepared trial preserves its frozen digest. The profile and scenario preparation sources are opt-in and retain the existing Condition selection/wire schema. Full applicable regression is required because the change crosses the external-source, lifecycle, and logging boundaries. The researcher request authorizes the capability, not study-specific personalization logic or a validated release.

## 9. Implementation record

**Implementation Agent status:** COMPLETE

### Files changed

Added `personalization_context.py`; modified `external_llm_contracts.py`,
`external_llm_sources.py`, `scenario_manager.py`, `study_service.py`,
`platform_runtime.py`, and `experiment_logger.py`. Updated
`docs/EXPERIMENT_SCHEMA.md` and `docs/EXTERNAL_LLM_PIPELINE.md`. Added
`tests/test_personalization_context.py`; updated
`tests/test_external_llm_sources.py`, `tests/test_external_llm_provider.py`,
`tests/test_scenario_manager_seams.py`, `tests/test_study_service.py`,
`tests/test_experiment_logger.py`, `tests/test_researcher_external_llm.py`,
and `tests/test_experiment_configuration.py`.

### Implementation summary

The strict v1 profile loader freezes assigned category values and canonical SHA-256
identity. A separate scenario projection freezes approved pretrial hazard facts and
its own digest. Fresh preparation clears the previous profile; an explicit idle
loading seam assigns a new one. START rejects missing/stale scenario preparation
before reset, provider activation, or timeline play. RESET/rerun retains the frozen
pair; shutdown clears it. TOR copies that pair into `ObservationContext`, where two
ordinary `prep.*` adapters expose only exact selected fields with pretrial sample
origin 0.0/0. Trial event metadata deep-copies the local audit independently of
participant/session metadata. Existing Condition, wire, and live source schemas
remain unchanged.

### Tests added/updated

Added strict schema, key order/digest, defensive copy, unsafe/absent field, and
scenario projection tests. Extended registry/request minimization, missing-profile
provider rejection, manager lifecycle seam, StudyService facade, logger
non-overwrite, descriptor UI, and saved selection round-trip regressions.

### Commands executed

PASS: `python tools/validate_project.py`; `python tools/validate_usd_paths.py
scenes/highway_v4_physics.usda`; `python -m unittest discover -s tests -v`
(283 tests); `python tools/build_extension.py`; targeted frozen-obligation
test modules; `git diff --check`.

### Deviations / blockers

No design deviation or blocker. Omniverse runtime behavior remains for independent
QA. A category token cannot prove non-identifying semantics; operators must assign
group IDs rather than person IDs. Existing non-integer legacy random seeds remain
valid locally but are unavailable as external preparation fields.

### Implementation handoff

`READY_FOR_PRE_QA: YES`

## 10. QA record

**QA Agent status:** COMPLETE
**QA cycle:** 0
**Overall verdict:** PASS

### Automated/offline validation

Independent Pre-QA replay: `PRE_QA_READY`, 18/18 required obligations, exact approval tuple and caller-supplied canonical anchor SHA-256 `f7c0390aaae0341c30dda47d0e7ffefa0c46498a87c540000886df6e4aa24f77` verified. Tier 1 PASS: `python tools/validate_project.py` (exit 0); `python tools/validate_usd_paths.py scenes/highway_v4_physics.usda` (exit 0); `python -m unittest discover -s tests -v` (283 tests, exit 0); `python tools/build_extension.py` (exit 0). Raw command outputs are in `docs/qa/evidence/TASK-0019/qa_cycle_0/`.

### Omniverse/runtime environment

- application/build: real local `llmpda.sim 0.1.0` on NVIDIA Kit `110.2.0`, source extension `llm_pda.simulator-0.8.0` from this repository
- scene: `scenes/highway_v4_physics.usda`
- runtime test status: `PASS`. Tier 2 smoke run `20260929T165934403Z-d965668176174e2d8ca0bb135743ed35`: 10/10 Kit checks, stage/prim and extension provenance, play/stop/reset, log/error observability, clean stage close, natural process exit 0, zero unexpected Kit errors. Tier 3 and 4 runs below also exited naturally with zero unexpected Kit errors.

### Regression tests

Tier 3 full baseline/external regression run `20260929T171540009Z-1f141d112ab54aa5bf84e24c694ea095`: 50/50 checks PASS. Covered real PhysX ego, kinematic traffic, read-only TTC/perception, scheduled hazard/TOR/manual state sequence, fixed/no-warning zero requests, selected live TOR-frame sources, authorized message-only and delivery-only WarningPlans/HMI, deterministic reset, non-overwriting logger, worker shutdown, and source/UI selection. Actual `JsonHttpConnector` loopback run `20260929T171204670Z-5918ada611dd408b8ff15e76daa8149b`: 17/17 checks PASS, including the real HTTP request body and secret-header boundary.

### Feature tests

The frozen profile and scenario preparation were selected through ordinary `prep.*` sources in real Kit. Exact selected fields and `simulation_time_s=0.0`/`source_sequence=0` matched the outgoing requests. Caller mutation after preparation did not change the request or local event-file audit; participant/session identity and unselected profile fields were absent. The approved enabled hazard was projected before START. The researcher UI exposed both preparation sources, and a saved external selection round-tripped. The loopback HTTP request carried only selected preparation fields while live `sim.*` samples retained TOR-frame values; accepted output still produced one WarningPlan/HMI.

### Edge/adversarial tests

Tier 4 complete adversarial/lifecycle run `20260929T171406938Z-2e716f867572464f91b2d3df03cc0582`: 56/56 checks PASS. Malformed, oversized, wrong-ID/correlation, unauthorized, world-command, secret-echo, transport-error, and timeout responses caused no HMI/world mutation. Repeated reset/abort/complete and disable/re-enable released workers and stale state. TASK-0019 cases passed: active profile replacement rejected; stale prepared Scenario rejected before logger/timeline effects; RESET/rerun retained digest and non-overwriting audits despite caller mutation; fresh preparation cleared the previous profile; selecting an absent profile produced zero transport calls and zero HMI.

### Evidence/logs

- Full raw logs/evidence path on disk: `docs/qa/evidence/TASK-0019/qa_cycle_0/`, including Pre-QA replay, four offline command logs, Kit wrapper/probe JSON, complete copied Kit logs, and QA-only fixtures. The first four Tier 3 attempts and first full Tier 4 attempt are preserved there as QA fixture setup/assertion errors; no production assertion remained failing after correcting the QA-only fixture for idle preparation, normalized Scenario oracle, exact privacy field names, and Kit teardown settling.
- Final PASS run IDs: smoke `20260929T165934403Z-d965668176174e2d8ca0bb135743ed35`; Tier 3 baseline/feature `20260929T171540009Z-1f141d112ab54aa5bf84e24c694ea095`; Tier 3 real HTTP `20260929T171204670Z-5918ada611dd408b8ff15e76daa8149b`; Tier 4 complete `20260929T171406938Z-2e716f867572464f91b2d3df03cc0582`.

### Failure details

No unresolved production failure. Intermediate QA-only fixture failures were corrected without modifying production code or repository tests. No required case remains `NOT_EXECUTED`.

### Failure classification recommendation

`NONE`

## 11. Orchestrator routing decision

**Route:** QA cycle 0 PASS -> READY_FOR_USER

**QA-triggered repair/retry cycles used:** 0 / 3
**Retry circuit breaker:** OPEN

Reason/evidence: Orchestrator ran the frozen gate with the independently held canonical anchor SHA-256 `f7c0390aaae0341c30dda47d0e7ffefa0c46498a87c540000886df6e4aa24f77`; all 18 required obligations passed. Machine-readable evidence: `docs/qa/evidence/TASK-0019/pre_qa_readiness.json`. Independent QA replayed it and issued PASS for all four offline checks, real Kit smoke, full runtime/HTTP regression, and Tier 4 edge/lifecycle tests; see section 10. No QA-triggered repair cycle was consumed. QA-only fixture corrections are preserved in cycle-0 evidence; no production change followed QA.

## 12. Researcher handoff

**Ready for researcher:** YES - independent QA cycle 0 PASS

Release-candidate artifact: `dist/llm_pda.simulator-TASK-0019.zip` (byte-identical copy of the QA-approved `0.8.0` build)
SHA-256: `b16796955cc7a3f66a8920b141c51b2a92747fb0d5e75ff20312656d367e3c83`

This QA-approved TASK-0019 artifact was separately accepted by the researcher on 2026-09-29; it is not a validated release or tag. The package includes the task 18 branch lineage, whose acceptance is recorded in its own completed manifest.

Manual acceptance steps:

1. Import this exact ZIP into the intended Omniverse/Kit environment, open `scenes/highway_v4_physics.usda`, enable the extension, and ensure no legacy Script Editor traffic/perception/scenario controller is active.
2. Prepare a trial through the existing StudyService workflow, then explicitly call `StudyService.load_personalization_context()` with a category-only v1 mapping such as `{"schema":"llm_pda_personalization_context_v1","profile_category_id":"groupA","visual_availability":"available","preferred_modality":"visual"}`. Record the returned digest. Do not use a participant or session identifier as the category ID.
3. In the existing External LLM / AI Integration section, explicitly select only the needed `prep.personalization.v1` and `prep.scenario.v1` fields alongside any desired live `sim.*` fields. Use only a lab-approved deterministic endpoint and an existing authorized external Condition; no study condition or prompt is supplied by this task.
4. START and reach TOR. Confirm the last request contains only selected preparation fields, with preparation sample time/sequence `0.0/0`, while selected `sim.*` values reflect the TOR frame. Confirm participant/session IDs and unselected profile fields are absent. Verify the event log stores the exact local profile and scenario preparation values/digests separately from participant/session metadata.
5. RESET and rerun the same preparation; confirm the preparation digests remain identical and a new log file is created. Prepare a different trial without loading a profile; confirm it does not inherit the prior profile. Selecting the absent profile source must produce an explicit rejected request with no external HMI action.
6. Run fixed/no-warning Conditions without a profile and confirm baseline behavior and zero external requests. Disable/re-enable the extension and confirm no duplicate worker/callback or stale request view. Record `USER_ACCEPTED` or `USER_REJECTED` after the intended lab check; only acceptance permits a validated merge/tag.

## 13. Researcher decision

`USER_ACCEPTED`

Notes: The researcher explicitly directed `USER_ACCEPTED` for TASK-0019 in this conversation on 2026-09-29. No new lab/Omniverse manual-test evidence was provided with that direction, and this record does not claim a new manual test run. The independent QA PASS and artifact SHA-256 above remain the tested evidence. No merge to `main` or validated release tag is performed by this acceptance-record update.
