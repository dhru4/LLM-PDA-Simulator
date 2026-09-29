# TASK-0020 - Integrate accepted task 15-19 lines

**Status:** USER_ACCEPTED
**Created:** 2026-09-29
**Owner:** Orchestrator
**Baseline version:** v0.8.0 / task 14 `main`, with separately accepted task 15-16 and task 17-19 branches

## 1. Researcher request

Integrate the accepted task 15-16 branch with the accepted task 17-19 branch on a dedicated integration branch, run full QA on the combined code as one build, and report whether all applicable checks pass. The researcher explicitly requires every accepted feature of tasks 15, 16, 17, 18, and 19 to work in the combined version. Do not merge into `main` or tag a release.

## 2. Purpose / user value

Establish whether the previously separate, researcher-accepted capabilities coexist safely in one simulator build before a future `main` merge decision.

## 3. Classification and scope

**task_class:** `CLASS_C`
**classification_rationale:** Two branches diverged at task 14. Their combined UI, configuration, external-I/O, personalization, lifecycle, and logging behavior has not been validated as one tree; conflict resolution and full runtime regression are required.
**allow_list_pattern_id:** `N/A`
**allow_list_pattern_version:** `N/A`
**affected_domains:** researcher control panel, experiment configuration, external LLM sources/provider, preparation context, trial lifecycle and logging, packaging
**protected_domains:** Scenario/Condition semantics, PhysX ego, deterministic traffic, read-only perception, WarningPlan/HMI authorization, participant data, safe shutdown
**expected_file_scope:** merge of `codex/task-0016-reproducible-experiment-config` into this branch based on `codex/task-0019-personalization-context`; only conflict-resolution files, tests, documentation, task manifest, anchor, and QA evidence may change thereafter; exact conflict scope pending Research
**known_pattern_reused:** `None`

### In scope

- Preserve the accepted task 15-16 and 17-19 capabilities together.
- Resolve branch conflicts without silently changing experimental or participant-facing semantics.
- Run full offline, packaging, and real Omniverse QA on the exact integrated tree.

### Out of scope

- New features, study conditions, prompts, sensors, or participant wording.
- Merge to `main`, validated release tag, or production deployment.

## 4. Protected baseline behavior

- Preserve accepted task 15-19 functionality and their task-specific validations.
- Keep ego, traffic, perception, Scenario/Condition, HMI, data non-overwrite, and external security boundaries intact.
- Keep reset, shutdown, and reload deterministic.

## 5. Researcher-controlled decisions

No scientific design change is authorized. Any conflict requiring a choice in study semantics, participant-facing wording, personalization logic, or safety behavior is a design blocker for researcher decision.

## 6. Acceptance criteria

- [ ] AC-1: The integration branch contains the accepted task 15-16 and 17-19 branch tips in its ancestry and has no unresolved conflicts.
- [ ] AC-2: Every accepted feature and applicable acceptance criterion from each of tasks 15, 16, 17, 18, and 19 works in the combined version, demonstrated by a per-task feature matrix and objective automated/Kit evidence; this includes legacy v1 and external v2 configuration workflows, registry-driven external controls, profile/scenario preparation sources, and local audit.
- [ ] AC-3: No accepted Scenario/Condition semantics, participant data rules, ego/traffic/perception ownership, WarningPlan/HMI authorization, or external secret boundary regress.
- [ ] AC-4: The four release-blocking offline commands and packaging pass on the exact combined tree.
- [ ] AC-5: Independent Omniverse QA executes smoke, full applicable regression, task 15-19 feature coverage, and relevant edge/lifecycle cases and issues PASS; no required case is `NOT_EXECUTED`.
- [ ] AC-6: The exact tested integrated build and its digest are identified for researcher review, without merging to `main` or tagging.

### Frozen Pre-QA obligations

**pre_qa_schema:** `llm_pda_pre_qa_v1`
**pre_qa_obligations_frozen:** YES
**pre_qa_freeze_authority:** Orchestrator approval TASK-0020-R1
**pre_qa_task_revision:** `TASK-0020-R1`
**pre_qa_source_commit:** `878537961ba974989b0082de0bbf9dc9de1d26eb`
**pre_qa_researcher_approval_reference:** `TASK-0020-RESEARCHER-REQUEST-2026-09-29`
**pre_qa_obligation_digest:** `5d6c97ec291be7aeee9c943d711a7eb8d062a900184298fc2905078e72320be0`

Approved read-only anchor path: `docs/qa/pre_qa_anchors/TASK-0020-v1.json`
Expected canonical anchor SHA-256: supplied independently by Orchestrator to the gate and QA; do not trust or default from candidate-controlled files.

```json
{
  "schema": "llm_pda_pre_qa_v1",
  "task_id": "TASK-0020",
  "obligations": [
    {
      "requirement_id": "PREQA-001",
      "description": "Accepted fixed-scene workflow guidance from task 16 is present",
      "verification_type": "file_exists",
      "target": "docs/U2_WORKFLOW.md",
      "required": true
    },
    {
      "requirement_id": "PREQA-002",
      "description": "Researcher control mapping exists",
      "verification_type": "file_exists",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/researcher_control.py",
      "required": true
    },
    {
      "requirement_id": "PREQA-003",
      "description": "Versioned experiment configuration module exists",
      "verification_type": "file_exists",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/experiment_configuration.py",
      "required": true
    },
    {
      "requirement_id": "PREQA-004",
      "description": "External researcher binding exists",
      "verification_type": "file_exists",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/researcher_external_llm.py",
      "required": true
    },
    {
      "requirement_id": "PREQA-005",
      "description": "Versioned preparation context exists",
      "verification_type": "file_exists",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/personalization_context.py",
      "required": true
    },
    {
      "requirement_id": "PREQA-006",
      "description": "Combined feature integration tests exist",
      "verification_type": "file_exists",
      "target": "tests/test_integration_accepted_work.py",
      "required": true
    },
    {
      "requirement_id": "PREQA-007",
      "description": "Combined v1/v2 and selected preparation integration tests pass",
      "verification_type": "test_passes",
      "target": "discover:tests/test_integration_accepted_work.py",
      "required": true
    },
    {
      "requirement_id": "PREQA-008",
      "description": "Task 15 researcher control regression passes",
      "verification_type": "test_passes",
      "target": "tests.test_researcher_control",
      "required": true
    },
    {
      "requirement_id": "PREQA-009",
      "description": "Task 16 and 18 configuration regression passes",
      "verification_type": "test_passes",
      "target": "tests.test_experiment_configuration",
      "required": true
    },
    {
      "requirement_id": "PREQA-010",
      "description": "Task 18 external researcher binding regression passes",
      "verification_type": "test_passes",
      "target": "discover:tests/test_researcher_external_llm.py",
      "required": true
    },
    {
      "requirement_id": "PREQA-011",
      "description": "External source registry and selection regression passes",
      "verification_type": "test_passes",
      "target": "discover:tests/test_external_llm_sources.py",
      "required": true
    },
    {
      "requirement_id": "PREQA-012",
      "description": "External provider lifecycle regression passes",
      "verification_type": "test_passes",
      "target": "discover:tests/test_external_llm_provider.py",
      "required": true
    },
    {
      "requirement_id": "PREQA-013",
      "description": "External connector and secret boundary regression passes",
      "verification_type": "test_passes",
      "target": "discover:tests/test_external_llm_connector.py",
      "required": true
    },
    {
      "requirement_id": "PREQA-014",
      "description": "Task 19 preparation schema and digest regression passes",
      "verification_type": "test_passes",
      "target": "discover:tests/test_personalization_context.py",
      "required": true
    },
    {
      "requirement_id": "PREQA-015",
      "description": "Fixed-scene study workflow regression passes",
      "verification_type": "test_passes",
      "target": "tests.test_study_workflow",
      "required": true
    },
    {
      "requirement_id": "PREQA-016",
      "description": "Study service lifecycle regression passes",
      "verification_type": "test_passes",
      "target": "tests.test_study_service",
      "required": true
    },
    {
      "requirement_id": "PREQA-017",
      "description": "Scenario manager and TOR seam regression passes",
      "verification_type": "test_passes",
      "target": "tests.test_scenario_manager_seams",
      "required": true
    },
    {
      "requirement_id": "PREQA-018",
      "description": "Trial logger provenance and non-overwrite regression passes",
      "verification_type": "test_passes",
      "target": "tests.test_experiment_logger",
      "required": true
    },
    {
      "requirement_id": "PREQA-019",
      "description": "Platform runtime ownership regression passes",
      "verification_type": "test_passes",
      "target": "tests.test_platform_runtime",
      "required": true
    },
    {
      "requirement_id": "PREQA-020",
      "description": "Saved USD scene is unchanged from accepted task 19",
      "verification_type": "path_unchanged",
      "target": "scenes/highway_v4_physics.usda",
      "required": true,
      "reference": "878537961ba974989b0082de0bbf9dc9de1d26eb"
    },
    {
      "requirement_id": "PREQA-021",
      "description": "Scenario scientific schema is unchanged",
      "verification_type": "path_unchanged",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/scenario_model.py",
      "required": true,
      "reference": "878537961ba974989b0082de0bbf9dc9de1d26eb"
    },
    {
      "requirement_id": "PREQA-022",
      "description": "Condition scientific schema is unchanged",
      "verification_type": "path_unchanged",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/condition_model.py",
      "required": true,
      "reference": "878537961ba974989b0082de0bbf9dc9de1d26eb"
    },
    {
      "requirement_id": "PREQA-023",
      "description": "PhysX ego controller is unchanged",
      "verification_type": "path_unchanged",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/ego_controller.py",
      "required": true,
      "reference": "878537961ba974989b0082de0bbf9dc9de1d26eb"
    },
    {
      "requirement_id": "PREQA-024",
      "description": "Deterministic traffic provider is unchanged",
      "verification_type": "path_unchanged",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/traffic_provider.py",
      "required": true,
      "reference": "878537961ba974989b0082de0bbf9dc9de1d26eb"
    },
    {
      "requirement_id": "PREQA-025",
      "description": "Read-only perception is unchanged",
      "verification_type": "path_unchanged",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/perception.py",
      "required": true,
      "reference": "878537961ba974989b0082de0bbf9dc9de1d26eb"
    },
    {
      "requirement_id": "PREQA-026",
      "description": "Warning decision and authorization boundary is unchanged",
      "verification_type": "path_unchanged",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/warning_decision.py",
      "required": true,
      "reference": "878537961ba974989b0082de0bbf9dc9de1d26eb"
    },
    {
      "requirement_id": "PREQA-027",
      "description": "HMI execution backend is unchanged",
      "verification_type": "path_unchanged",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/hmi.py",
      "required": true,
      "reference": "878537961ba974989b0082de0bbf9dc9de1d26eb"
    },
    {
      "requirement_id": "PREQA-028",
      "description": "External transport and credential boundary is unchanged",
      "verification_type": "path_unchanged",
      "target": "extension/llm_pda.simulator/llm_pda_simulator/external_llm_connector.py",
      "required": true,
      "reference": "878537961ba974989b0082de0bbf9dc9de1d26eb"
    },
    {
      "requirement_id": "PREQA-029",
      "description": "Pre-QA trust harness is unchanged",
      "verification_type": "path_unchanged",
      "target": "tools/qa/qa_harness.py",
      "required": true,
      "reference": "878537961ba974989b0082de0bbf9dc9de1d26eb"
    }
  ]
}
```

## 7. Research / Solution Design

**Research Agent status:** COMPLETE

### Current implementation relevant to task

- Verified common ancestor `d38f29ae01b1c670eeb8e90c6ed005a7ba93ff23`. The current integration branch is at TASK-0019 tip `878537961ba974989b0082de0bbf9dc9de1d26eb`; TASK-0016 accepted tip is `ed48773b524db207e5a73eb4dd2f72e7e1c07fd6`. Neither accepted tip is yet an ancestor of the other. A real merge commit, rather than a squash or copied files, is required by AC-1.
- TASK-0016 brings the accepted TASK-0015 one-panel fixed-scene researcher workflow and TASK-0016 strict v1 configuration, native picker, atomic draft load, Save/Save As, and non-overwrite rules. TASK-0019 lineage independently carries those same `researcher_control.py`, `tests/test_researcher_control.py`, `tests/test_study_workflow.py`, and `config/extension.toml` contents byte-for-byte, then extends the UI/configuration with TASK-0017/18 external LLM selection and TASK-0019 frozen preparation sources. Its distinct runtime/provider/personalization modules are not changed by TASK-0016.
- Read-only `git merge-tree` from the verified base reports textual conflict markers in exactly three code/test paths: `experiment_configuration.py` (both branches added it), `scenario_editor.py`, and `tests/test_experiment_configuration.py` (both added it). The TASK-0019 versions are additive supersets of TASK-0016 code/tests in a direct tip-to-tip diff. Overlapping documentation includes `docs/EXPERIMENT_SCHEMA.md`, `docs/UI_GUIDELINES.md`, and `extension/llm_pda.simulator/docs/README.md`; these need semantic review even where Git can auto-merge. TASK-0016-only `docs/U2_WORKFLOW.md`, completed manifests, anchors, and QA evidence should enter intact.
- The TASK-0019 documentation currently lost detailed TASK-0015/16 workflow descriptions and the extension README contains older manual Scenario/Condition UI instructions. A mechanical merge or blanket one-side document choice would leave contradictory researcher guidance. TASK-0018 claims backward-compatible v1 load/save behavior, but `ScenarioEditor._current_configuration_payload()` currently always passes `external_llm` to `build_configuration()`, which chooses v2 when that argument is present. This apparent v1 Save upgrade requires a focused integration test and, if reproduced, a narrow repair preserving v1 files when no external data is intended; do not silently rewrite an associated v1 file as v2.

### Recommended solution

1. On the dedicated integration branch at TASK-0019 tip, make a normal merge of exact TASK-0016 commit `ed48773b524db207e5a73eb4dd2f72e7e1c07fd6` with two parents. Preserve both parents' committed historical manifests, approval anchors, and QA records as historical evidence; do not edit them or treat either prior QA PASS as combined-build PASS. Do not merge into `main` or tag.
2. Resolve the three code/test conflict files by using the TASK-0019 implementation as the starting content, then review it against each TASK-0016 hunk rather than accepting a whole-file merge blindly. In `experiment_configuration.py`, retain exact v1 validator, canonical UTF-8 save/load, installed-condition verification, local path and non-overwrite behavior; retain additive strict v2 settings, namespaced selection, materialized Condition, and secret exclusions. In `scenario_editor.py`, retain TASK-0015/16 panel, native picker, associated-path/draft rollback, START/RESET/ABORT handling and add the collapsed TASK-0018 section, registry-generated fields including TASK-0019 `prep.*`, operational readiness, authorization, and monitor. In `tests/test_experiment_configuration.py`, retain every v1 case and additive v2/preparation cases; add a UI seam case for v1 Save retaining its schema and source file when external controls are untouched. The identical common files should remain unchanged.
3. Compose the three overlapping docs as an explicit union: restore the accepted fixed-scene panel, five supported saved Condition signatures, native picker, draft-versus-active START/RESET, v1 canonical/non-overwrite/load-validation details from TASK-0015/16; retain TASK-0017/18 external source/authorization/v2/security material and TASK-0019 pretrial context rules. Remove old manual Scenario/Condition-load/preview instructions that no longer describe the primary UI. Keep `docs/U2_WORKFLOW.md` from TASK-0016 and reconcile any present-day workflow text there if needed without changing scientific semantics.
4. Add only integration-level tests needed to prove coexistence: v1/v2 configuration and save-path behavior, task 15 fixed warning selection, registry-generated prep fields and exact saved disclosure, frozen profile/scenario digest and local audit, and reset/abort/re-enable. Do not change Scenario/Condition content, prompts, participant wording, vehicle/perception/HMI behavior, or the external transport/security boundary. If a genuine conflict requires one of those choices, return a design blocker to the Orchestrator/researcher.
5. Record post-merge ancestry (`git merge-base --is-ancestor` for both tips), no unmerged paths/markers, exact candidate commit and ZIP SHA-256, and merged actual file scope. The Orchestrator freezes a TASK-0020-specific Pre-QA anchor/digest from its approved design; previous task anchors cannot be reused as approval for this combined candidate. Run the gate before independent QA. Require full applicable QA because this is a branch integration across UI, configuration, source selection, lifecycle, and logging.

### Alternatives considered

- Squash/cherry-pick or copy TASK-0016 files into TASK-0019: fails the requested two-tip ancestry and obscures integration provenance.
- Keep TASK-0016 versions of conflicting code files wholesale: would discard accepted TASK-0018 v2 external controls and TASK-0019 preparation selection. Keep TASK-0019 versions wholesale without comparison: risks losing TASK-0016 guarantees, especially v1 Save and documentation.
- Run only each branch's prior QA or only offline tests: no evidence that the combined build works in Kit; the full combined runtime matrix is mandatory.

### Affected modules/files

- Conflict resolution: `extension/llm_pda.simulator/llm_pda_simulator/experiment_configuration.py`, `scenario_editor.py`, `tests/test_experiment_configuration.py`; possible focused UI tests in `tests/test_researcher_external_llm.py` or a new integration test if v1 Save repair is required.
- Documentation reconciliation: `docs/EXPERIMENT_SCHEMA.md`, `docs/UI_GUIDELINES.md`, `extension/llm_pda.simulator/docs/README.md`, and check `docs/U2_WORKFLOW.md` for stale statements. TASK-0020 manifest, new approved anchor, and new QA evidence are task-owned. All other accepted source files should merge unchanged unless focused combined testing proves a defect and the Orchestrator routes it.

### Technical sources / API assumptions

- Primary sources: read-only `git merge-base`, `git diff`, `git merge-tree`, `git show` on the two exact accepted tips; accepted TASK-0015/16 and TASK-0017/18/19 manifests, current source/tests, `docs/DEVELOPMENT_WORKFLOW.md`, `docs/TEST_MATRIX.md`, `docs/qa/QA_PROTOCOL.md`. The proposed merge introduces no new Kit/USD/PhysX API; preserve already validated native picker and runtime/provider APIs, then verify them together in the exact intended Omniverse build.

### Risks and assumptions

- Git auto-merge success does not establish semantic compatibility. The documentation drift is already visible, and the v1 UI Save behavior merits a regression test. If the v1 conversion is found to be an accepted TASK-0018 change, record the exact acceptance authority before altering it; absent that authority, preserve TASK-0016 v1 behavior.
- Configuration v2 must continue to omit credential values/references, connector/provider implementation IDs, participant/session IDs, and preparation values. Profile values enter the external request only via explicit selected `prep.*` fields; local audit remains separate and unique per trial.
- The integration may introduce callback/picker/worker ownership interactions even when overlapping source text is additive. QA must exercise repeated open/close, START/RESET/ABORT, delayed external response, stale rejection, and logging finalization in one Kit process.
- Historical QA evidence and anchors reference their original source commits. They are provenance, not reusable PASS for the integrated tree. A new release-candidate ZIP SHA-256 must identify the actually tested build; no `main` merge or validated tag is authorized.

### Required automated tests

**Integrated per-task acceptance matrix.** These are new checks on one combined candidate, not reuse of historical PASS. QA must record a result for every row and every listed acceptance group; a representative subset does not satisfy AC-5. Historical probes are starting fixtures and must be bound to the new source commit/build, with any stale assertion updated without weakening the requirement.

| Accepted task / criteria | Required combined behavior | Automated evidence to run | Required real Kit coverage / historical probe starting point |
|---|---|---|---|
| TASK-0015 AC-1–8 | Single compact fixed-scene panel without Study Studio/bundle/authoring; six existing traffic controls; ego and hazard/TOR/trial-end mappings; exact five saved Condition signatures and unsupported-combination rejection; read-only monitor; START/RESET/ABORT, logger and no duplicate ownership. | `tests.test_researcher_control`, `tests.test_study_workflow`, `tests.test_scenario_model`, `tests.test_condition_model`, `tests.test_scenario_manager_seams`, `tests.test_trial_state`, `tests.test_warning_decision`, `tests.test_experiment_logger`. | Re-run/adapt TASK-0015 `task_0015_kit_probe.py` and `task_0015_reset_probe.py` from accepted TASK-0016 ancestry: actual panel, six actor/ego settings, all five Condition/HMI outcomes, deterministic event/TTC/manual sequence, reset/logging, one window/subscription after re-enable. |
| TASK-0016 AC-1–9 | Native single-instance picker; complete canonical v1 draft including seed, all six actors, ego, hazard/TOR/end and exact installed Condition; atomic load; associated Save and non-overwriting Save As; strict malformed/drift/unsupported/I/O failures; identity excluded and draft-only until START. | Full `tests.test_experiment_configuration` and `tests.test_researcher_control`, including a new explicit v1 Load→Save and Load→edit→Save As UI seam assertion that retains v1 schema, preserves source bytes until Save, and does not alter participant/session/trial fields. | Re-run/adapt TASK-0016 `task_0016_kit_probe.py`: native picker open/cancel/close/re-enable; canonical v1 Save/Load for every control and five Condition signatures; Save As fork; atomic rollback on invalid file/model setter; malformed/duplicate/BOM/oversize/actor-set/impossible-TTC/Condition drift and file failure cases. |
| TASK-0017 AC-1–11,13 | Neutral source registry and live TOR fields; exact selected canonical request; bounded HTTPS/loopback connector and secret boundary; strict schema/scope/correlation/epoch/deadline gate; typed proposal only via WarningPlan/HMI; redacted audit, zero network for fixed/no-warning, one worker and safe invalidation. AC-12's former absence of UI is deliberately superseded by accepted TASK-0018; RAG remains absent. | `tests.test_external_llm_contracts`, `tests.test_external_llm_sources`, `tests.test_external_llm_connector`, `tests.test_external_llm_provider`, `tests.test_warning_decision`, `tests.test_experiment_logger`, lifecycle seams. | Re-run/adapt final TASK-0017 `qa_cycle_10/task_0017_kit_probe.py` and TASK-0019 `qa_cycle_0/task_0017_regression_probe.py`: live TOR selection, loopback HTTP and secret header, delayed nonblocking response, delivery-only/message-only exactly one plan, invalid/late/wrong-ID/null/scope/world-command/secret-echo rejection, throttle, fixed zero requests, three cleanup cycles. |
| TASK-0018 AC-1–16 | One collapsed AI section; independent operational/read/influence controls; registry-generated current/future and `prep.*` fields; no-network Test Connection/readiness; exact selection and Condition scopes; v1/v2 load/save/Save As, no secrets/identity in config; redacted monitor/details across success/failure/reset; provider/HMI boundaries and no RAG/devices. | `tests.test_researcher_external_llm`, `tests.test_experiment_configuration`, `tests.test_researcher_control`, `tests.test_external_llm_sources`, `tests.test_external_llm_provider`; explicit v1/v2 UI load/save preservation and future-source descriptor case. | Re-run/adapt TASK-0018 `task_0018_kit_probe.py` and `task_0018_adversarial_probe.py`: section controls and groups, readiness without wire call, v1/v2 picker round trips, exact role/selection persistence, redacted views, real loopback result, three reset/abort/complete and disable/re-enable cycles, malformed/timeout/late response UI states. |
| TASK-0019 AC-1–7 | Strict versioned category profile and scenario preparation, canonical stable digests, no participant/session/free text, pretrial frozen origin, selected-only `prep.*` request, local non-overwriting audit, unavailable/stale/reset/reload fail-closed behavior without fixed fallback. | `tests.test_personalization_context`, `tests.test_external_llm_sources`, `tests.test_external_llm_provider`, `tests.test_scenario_manager_seams`, `tests.test_experiment_logger`, `tests.test_researcher_external_llm`, `tests.test_experiment_configuration`; combined selected live+prep v2 round trip. | Re-run/adapt TASK-0019 `qa_cycle_0/task_0017_regression_probe.py` and its recorded Tier 3/4 assertions: selected-only profile/scenario values at 0.0/0 versus live TOR values, caller-mutation freeze and matching local digest/audit, UI selection and loopback request, absent profile zero transport/HMI, stale prepared Scenario, reset/rerun digest, new-participant clearing, abort/disable/re-enable. |

QA must also retain the full baseline checks in `docs/TEST_MATRIX.md`/`docs/qa/QA_PROTOCOL.md`: PhysX ego, deterministic traffic, read-only perception/TTC, TOR/manual state, actual HMI delivery, logger non-overwrite, shutdown and packaging. Record every required case in a TASK-0020 coverage ledger as `PASS` or `FAIL`; `NOT_EXECUTED` blocks PASS. The historical probe paths above enter with the merged TASK-0016 history where applicable; QA may compose a new integrated probe but must preserve their assertions and add interactions across tasks.

- Both source tips are ancestors of the merge commit; working/index trees have no unmerged paths, conflict markers, or unintended content loss; compare `researcher_control.py`, common tests, and extension manifest with accepted hashes. Review actual merge diff against both parents and document every non-merge repair.
- TASK-0015/16 fixed-scene mapping, supported modality signatures, v1 strict/canonical configuration load, atomic draft hydration, native picker path/non-overwrite behavior, v1 Save/Save As; TASK-0018 v2 settings/selection/authorization/secret exclusion and v1 compatibility; TASK-0019 source descriptors, prep digest/freeze/selection/audit. Add a combined v2 round trip selecting live and prep fields, and fixed v1 behavior with external controls untouched.
- Existing external provider contracts, bounded transport, response authorization/epoch/deadline, fixed/no-warning no-network paths, warning plan/HMI provenance, logger non-overwrite, and reset/shutdown tests.
- Four release-blocking commands on the exact merged tree: `python tools/validate_project.py`, `python tools/validate_usd_paths.py scenes/highway_v4_physics.usda`, `python -m unittest discover -s tests -v`, and `python tools/build_extension.py`; inspect built ZIP root and compute SHA-256. Run frozen TASK-0020 Pre-QA gate before delegating independent QA.

### Required Omniverse/runtime tests

- Tier 1 offline/static/unit and package gate; Tier 2 actual Kit extension enable, scene opening, single panel/subscription/picker/worker smoke; Tier 3 full baseline and TASK-0015/16/17/18/19 feature regression in one build; Tier 4 malformed/unknown config, unsupported modality, selected unavailable prep source, delayed/invalid/oversized/wrong-ID external responses, and repeated reset/abort/disable/re-enable. Follow `docs/qa/QA_PROTOCOL.md` and stop at the first failing tier.
- In the panel, test v1 Load -> edit -> Save As (source unchanged), Save to associated path, v2 Load -> selected live + prep fields and exact authorization restoration, external disabled fixed no-network trial, selected profile/scenario preparation trial with matching frozen request/local log digests, and no participant/session or secret leakage. Exercise START under each supported fixed Condition and TOR/HMI result. Verify deterministic RESET and unique logger files across runs; no stale callback/worker after disable/re-enable.
- QA evidence must bind the exact merge commit and ZIP digest, list every required case as executed PASS/FAIL, and issue PASS only if all applicable runtime tests actually pass. Prior per-task PASS does not substitute for this cycle.

### Edge cases

- V1 file loaded while external UI defaults are disabled; v1 Save and Save As format/source identity; v2 loaded with disabled external but retained selected fields; missing saved Condition or invalid extension; no profile selected versus selected unavailable profile; profile from prior participant on new preparation; unsafe scenario name; delayed response after RESET; UI picker dismissal/shutdown; repeated enable/re-enable in one Kit process; source-branch historical docs versus current merged UI instructions.

### Research handoff

`RECOMMEND_DESIGN_REVIEW`

## 8. Orchestrator design decision

**Decision:** APPROVED
**Approved design revision:** TASK-0020-R1
**Acceptance criteria frozen:** YES

Notes: Approved section 7 and the five-task acceptance matrix. Merge exact accepted TASK-0016 tip into the TASK-0019-based integration branch with both tips as ancestors. Resolve only the identified code/test and documentation conflicts, retaining every accepted TASK-0015–0019 feature. A focused v1 Save repair is allowed only if the combined test proves the regression; preserve v2 external semantics. Do not change scientific/participant-facing/safety rules, merge to main, or tag. Full applicable regression is mandatory. The frozen gate is a readiness check, not QA approval.

## 9. Implementation record

**Implementation Agent status:** COMPLETE

### Files changed

The real merge of accepted TASK-0016 tip
`ed48773b524db207e5a73eb4dd2f72e7e1c07fd6` into TASK-0019 tip
`878537961ba974989b0082de0bbf9dc9de1d26eb` is commit
`70e5445b3c9c9bf691ab563b5702537c23d88686`, with those exact two parents.
Against TASK-0019, production/config/test scope is exactly modified
`extension/llm_pda.simulator/llm_pda_simulator/experiment_configuration.py`,
`extension/llm_pda.simulator/llm_pda_simulator/scenario_editor.py`, and
`tests/test_experiment_configuration.py`; added
`tests/test_integration_accepted_work.py`. Reconciled
`docs/EXPERIMENT_SCHEMA.md`, `docs/UI_GUIDELINES.md`,
`docs/U2_WORKFLOW.md`, and `extension/llm_pda.simulator/docs/README.md`.
The merge also adds intact accepted TASK-0015/16 historical manifests, anchors,
and evidence under `docs/tasks/completed/`, `docs/qa/pre_qa_anchors/`, and
`docs/qa/evidence/`. This TASK-0020 manifest and its read-only approved anchor
are task-owned files; the anchor content was not edited.

### Implementation summary

Resolved exactly three Git conflicts: `experiment_configuration.py`,
`scenario_editor.py`, and `tests/test_experiment_configuration.py`. The strict
v1 validator body is AST-identical to TASK-0016 after renaming, and its v1
payload construction remains identical. All 20 TASK-0016 configuration
functions and 39 editor methods remain; 27 editor methods are AST-identical,
and the 12 changed methods were checked against the tip-to-tip diff for
additive external controls. All 13 TASK-0016 configuration test functions
remain with identical AST bodies. The editor now retains loaded v1 schema on
Save/Save As when external controls are untouched, retains loaded v2 even if
external enablement is off, and switches to v2 only for explicit external
settings, fields, or authorization. Associated-path and atomic draft rollback
state include the schema. Accepted fixed-scene, external, and preparation
modules otherwise remain intact. Protected baseline paths and byte-identical
common files (`researcher_control.py`, its tests, study workflow tests, and
extension manifest) have no merge delta.

### Tests added/updated

Added `tests/test_integration_accepted_work.py` (2 tests) for actual editor
v1 Load→Save and Load→edit→Save As behavior, associated path/source
preservation, identity isolation, v2 live+`prep.*` selection round trip,
pretrial versus TOR sample origin, frozen profile values, and matching local
trial audit digests. Retained all TASK-0016 v1 cases and TASK-0018/19 v2 cases.

### Commands executed

PASS: `python tools/validate_project.py`; `python tools/validate_usd_paths.py
scenes/highway_v4_physics.usda`; `python -m unittest discover -s tests -v`
(285 tests); `python tools/build_extension.py`. The generated direct-import
`dist/llm_pda.simulator-0.8.0.zip` contains 54 entries with root directories
`conditions`, `config`, `docs`, `examples`, `llm_pda_simulator`, and `scenes`,
including `config/extension.toml` and `personalization_context.py`. ZIP SHA-256:
`1b7b0223ffa9ea4013a2a19779f6332c443a1855a38c5d5ff99e1b2aab67eb43`.
Both `git merge-base --is-ancestor` checks returned 0; no unmerged paths or
conflict markers remain. `git diff --cached --check` passed for all edited
conflict-resolution/docs/test paths. Historical accepted QA fixtures include
preexisting whitespace, so their merge additions were preserved byte-for-byte.

### Deviations / blockers

No design blocker. Automatic approval review rejected two proposed blanket
`--ours`/script resolutions because they could discard TASK-0016 features.
Implementation stopped those operations, compared each accepted function/test
and replacement hunk, preserved exact v1 logic, resolved small hunks manually,
then resolved the two grouped editor hunks with AST assertions. The focused v1
Save regression was reproduced from the editor call path and repaired with
combined tests. Independent real Kit QA and the Orchestrator-owned anchored
Pre-QA gate remain required; historical PASS records are not claimed for the
combined build.

### Implementation handoff

`READY_FOR_PRE_QA: YES`

## 10. QA record

**QA Agent status:** COMPLETE
**QA cycle:** 0
**Overall verdict:** PASS

### Automated/offline validation

- Independently replayed the frozen Pre-QA gate with approved read-only anchor `docs/qa/pre_qa_anchors/TASK-0020-v1.json` and caller-supplied expected canonical digest `0af797bada7099d7759ab3598db3d4d9b296ab2983a8c8755480e896b670849e`: `PRE_QA_READY`, 29/29 required obligations. Evidence: `docs/qa/evidence/TASK-0020/qa_cycle_0/pre_qa_replay.json`.
- Candidate HEAD `9272579de10325a3fbcea3a4a704e90d5e7d7d87`; real merge `70e5445b3c9c9bf691ab563b5702537c23d88686`. Both accepted tips are ancestors; no unmerged index entries. Built ZIP contains 54 entries including extension manifest and personalization module; SHA-256 `1b7b0223ffa9ea4013a2a19779f6332c443a1855a38c5d5ff99e1b2aab67eb43` (`zip_identity.json`).
- Tier 1 PASS: `python tools/validate_project.py`; `python tools/validate_usd_paths.py scenes/highway_v4_physics.usda`; `python -m unittest discover -s tests -v` (285 tests); `python tools/build_extension.py`. All exit 0. Raw output: `validate_project.log`, `validate_usd_paths.log`, `unittest.log`, `build_extension.log` in the cycle evidence directory.

### Omniverse/runtime environment

- application/build: `D:\ov\kit-app-template\_build\windows-x86_64\release\kit\kit.exe` with `llmpda.sim.kit`, extension `llm_pda.simulator-0.8.0` loaded from this repository's source path
- scene: `scenes/highway_v4_physics.usda`
- runtime test status: Tier 2 PASS, Tier 3 PASS, Tier 4 PASS; 12 final PASS Kit runs, 330 passing probe assertions, natural process exits, full copied Kit logs, no remaining Kit process. Tier 2 run `20260929T181118477Z-d18a56a8a1ab4bfebc0ad8d20bc7da49` passed 10/10 smoke checks.

### Regression tests

- TASK-0015 fixed panel, all six actors, PhysX ego, time/TTC TOR, five saved Conditions/HMI, monitor, deterministic reset and logging: Tier 3 run `20260929T181407597Z-4214af6b99aa4df1b4d2a0830a8a3fa0`; focused active-HMI reset run `20260929T182201176Z-c2763172e02341fe966562af73540da7`.
- TASK-0016 native picker, five canonical v1 signatures, atomic load, Save/Save As, associated path, draft-only START/RESET behavior, participant identity separation: Tier 3 run `20260929T181448352Z-5aa72c683aa14e519c3f3c44a6cc89d3`.
- TASK-0017/19 combined runtime, live TOR sources, frozen selected preparation, request/audit digests, fixed zero network, plan/HMI, read-only perception, deterministic traffic, unique logger and shutdown: Tier 3 run `20260929T182103553Z-30a434c779004bf7811c92b802e674ab`; actual loopback HTTP/secret-header run `20260929T181850524Z-b6f2f25c9a6348bab02bf80cade75cd8`.

### Feature tests

- TASK-0018 operational/read/influence controls, registry and future fields, v1/v2 persistence, no-network readiness, redacted monitor through reset/abort/complete and re-enable: Tier 3 run `20260929T181702128Z-a6a8e09f0fc14d5889419da3d6c9fac0`.
- Same-process integration explicitly exercised v1 Load -> edit -> Save As -> associated Save with unchanged source and excluded local identity, then v2 selection of live plus `prep.*`, selected-only frozen request values at preparation origin `0.0/0`, TOR-time live values, and matching local audit in run `20260929T182103553Z-30a434c779004bf7811c92b802e674ab`.
- Per-task TASK-0015–0019 acceptance groups, baseline, and interactions are individually mapped to raw PASS assertions in `docs/qa/evidence/TASK-0020/qa_cycle_0/coverage_ledger.json`: 33 PASS case groups, zero required `NOT_EXECUTED` or FAIL.

### Edge/adversarial tests

- TASK-0015 Tier 4 run `20260929T182225558Z-d3ba4e84f8d7475f82fd4fe4001e53f6`: unsupported modalities, invalid controls, reset/abort, stage close/reopen, repeated extension re-enable and one owner.
- TASK-0016 Tier 4 run `20260929T182251889Z-21fc22a9312d4680ad44852ba4765dfe`: malformed/oversize/drift/missing Condition, transactional setter and atomic I/O failures, picker dismissal and extension/path cases, active-HMI draft isolation.
- TASK-0017/19 Tier 4 run `20260929T182334862Z-1cddfc4d61774c76b9a33859e4f88c0b`: malformed, oversized, wrong-correlation/ID, unauthorized, world-command and secret-echo responses; timeout, delayed replies after reset/abort/complete, throttle, worker cleanup, selected unavailable profile, stale Scenario, frozen digest reset/rerun, new preparation clearing, repeated re-enable.
- TASK-0018 adversarial Tier 4 run `20260929T182411263Z-4bed4cef8fbe40d78f0a12a3debc62a0`; UI/readiness Tier 4 run `20260929T182439502Z-299cea76d3ff4d7eb4f1126119af362c`; all PASS.

### Evidence/logs

- Full raw logs, probe JSON, wrapper JSON, QA-only fixture copies and ledger: `docs/qa/evidence/TASK-0020/qa_cycle_0/`.
- Each run directory retains its complete `kit_run.log`; `coverage_ledger.json` gives per-case run ID, assertion names, probe path and package identity.

### Failure details

- Three initial Kit attempts failed because of QA-only fixture setup, with raw evidence retained: TASK-0015 historical helper called `prepare_trial` while the timeline was active (`20260929T181239905Z-18bebcafeb214059b9bd0e3b18626726`); TASK-0018 fixture sent a second request inside the configured minimum interval (`20260929T181606203Z-60b430c5ed8e42439c9e10c0cb2d8863`); new integrated QA assertion omitted the required `condition_dir` argument (`20260929T182041383Z-f7c454f52adb4c92a82d88bdfab5b948`). Only QA evidence fixtures were corrected, without weakening assertions or editing production/tests; each corrected run passed. No unresolved production assertion or runtime blocker.

### Failure classification recommendation

`NONE` (resolved QA-only fixture setup issues: `TEST_ERROR`)

## 11. Orchestrator routing decision

**Route:** USER_ACCEPTED; researcher directed merge to `main` after independent QA cycle 0 PASS

**QA-triggered repair/retry cycles used:** 0 / 3
**Retry circuit breaker:** OPEN

Reason/evidence: On 2026-09-29, the Orchestrator independently ran the frozen
TASK-0020-R1 Pre-QA gate against the approved read-only anchor using the
handoff SHA-256 `0af797bada7099d7759ab3598db3d4d9b296ab2983a8c8755480e896b670849e`.
Result: `PRE_QA_READY`; all 29 required obligations passed, with no failed IDs.
The candidate obligation digest matched the frozen value
`5d6c97ec291be7aeee9c943d711a7eb8d062a900184298fc2905078e72320be0`.
Evidence: `docs/qa/evidence/TASK-0020/pre_qa_readiness.json`.
Candidate HEAD: `9272579de10325a3fbcea3a4a704e90d5e7d7d87`; merge commit:
`70e5445b3c9c9bf691ab563b5702537c23d88686`. Both accepted tips are
ancestors. Independent QA verified the exact merged artifact and completed
the frozen task 15–19 coverage ledger: 33 PASS case groups, 12 passing real
Kit runs, 330 passing assertions, zero required NOT_EXECUTED or FAIL entries.
All four offline commands passed, including 285 unit tests. Three initial
QA-only fixture setup errors were preserved and corrected with no production
edits; no QA-triggered repair cycle was consumed. See section 10 and
`docs/qa/evidence/TASK-0020/qa_cycle_0/coverage_ledger.json`.

## 12. Researcher handoff

**Ready for researcher:** YES - independent QA cycle 0 PASS

Integrated artifact: `dist/llm_pda.simulator-TASK-0020.zip`, a byte-identical
copy of the QA-approved `dist/llm_pda.simulator-0.8.0.zip` build. SHA-256:
`1b7b0223ffa9ea4013a2a19779f6332c443a1855a38c5d5ff99e1b2aab67eb43`.
Integration branch: `codex/task-0020-integrate-accepted-work`.
The five source tasks were previously `USER_ACCEPTED`. On 2026-09-29, the
researcher explicitly directed merging this QA-approved integrated build to
`main`. That direction is recorded as acceptance of TASK-0020 for merging;
no separate manual lab test evidence accompanied it. This record does not
claim a new researcher-run Omniverse test or authorize a validated release tag.

Manual acceptance steps:

1. Load this exact ZIP in the intended lab Kit setup with
   `scenes/highway_v4_physics.usda`; ensure no legacy Script Editor controllers
   are running. Confirm one researcher panel and the six existing traffic controls.
2. Run the five supported saved Conditions. Verify the expected fixed/no-warning
   HMI outcomes, TOR/manual transition, deterministic RESET, and unique trial logs.
3. Load a v1 experiment configuration, edit it, Save As, then Save to its associated
   path. Confirm v1 schema and participant/session separation. Load a v2 file and
   confirm its external controls, source selection, and authorization persist.
4. Before a trial, load a category-only personalization context and select approved
   `prep.*` plus desired live `sim.*` fields. At TOR, confirm the outgoing request
   contains only those fields and the local audit records matching frozen digests,
   with no participant/session identity or secret content sent.
5. Repeat RESET, abort, and extension disable/re-enable. Confirm no stale warning,
   callback, worker, profile carryover, or overwritten log. Record a separate
   `USER_ACCEPTED` or `USER_REJECTED` decision for TASK-0020 after the lab check.

## 13. Researcher decision

`USER_ACCEPTED`

Notes: The researcher explicitly requested "merge it to main" in this
conversation on 2026-09-29 after receiving the integrated QA PASS report.
This is the acceptance and merge authorization for TASK-0020. The prior
instruction not to merge applied to the earlier QA/integration stage and is
superseded by this request. No new manual lab/Omniverse acceptance evidence
was supplied; do not label or tag this as a validated release on that basis.
