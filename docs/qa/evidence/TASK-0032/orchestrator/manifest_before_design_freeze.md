# TASK-0032 - XR Integration Task 7: participant-facing XR interface

**Status:** RESEARCHING  
**Created:** 2026-10-07  
**Owner:** Orchestrator  
**Baseline version:** v0.8.0; accepted xr-integration a5d47674615134e88d353cd743f41386b336b79d

## 1. Researcher request

Owner manually ACCEPTS XR Integration Task6 at2c8cab9 on codex/xr-task-06-lifecycle-controls. Preserve all Task6 QA evidence/history, merge accepted Task6 into xr-integration, create the exact branch xr/task-07-participant-interface from updated accepted baseline. This is XR Integration Task7, not repository/main Task7. Acceptance-only commit a5d4767 preserves source2c8cab9, was fast-forwarded/pushed to integration, and is this task baseline. Task2 remains unaccepted.

Build a demo participant interface usable without the researcher control panel. Target flow: Connect -> Enter XR -> Choose approved demo -> START -> Running -> Complete / RESET / EXIT. Authoritative Omniverse status, approved catalog selection, START, allowed RESET, EXIT, confirmation/dismiss and participant-friendly connection/status/error feedback. Gaze/look targeting, hand-pinch selection, large stable seated controls; traditional controllers not required for main flow. Keep interaction gaze separate from later research-gaze logging. Handle simulator unavailability, XR/stream failure, permission denial, absent hand tracking/gaze, disconnect/reconnect. Never auto-START after reconnect. Do not expose Condition/research configuration, provider settings, personalization/calibration internals, researcher controls or filesystem paths. Reuse Task4-6 gateway/catalog/status/selection/lifecycle commands; no duplicate simulator logic.

Run implementation -> initialQA -> up to3 automatic repair cycles -> PASS or HUMAN_REVIEW_REQUIRED. Initial QA does not count. Only on PASS report changes/tests, commit/push Task7 and stop for manual acceptance. Do not merge Task7 until explicit acceptance.

## 2. Purpose / user value

Allow a seated demo participant to operate the streamed authoritative Omniverse experience through a bounded participant frontend, preserving simulator/research ownership.

## 3. Classification and scope

**task_class:** `CLASS_C`
**classification_rationale:** New participant XR input/view frontend integrates streaming, authenticated lifecycle controls, session loss and capability handling. Full design and independent native/client/runtime QA required.
**allow_list_pattern_id:** `N/A`
**allow_list_pattern_version:** `N/A`
**affected_domains:** Participant XR view/input/connection/control projection, scoped browser composition and launch/test tooling; exact seams pending Research.
**protected_domains:** Accepted XR1/3/4/5/6 source/evidence/history; unaccepted Task2 and other preexisting dirty files; governance; desktop simulator; USD/physics/vehicle/traffic/perception/HMI/Condition/provider/scientific/recording definitions; sole StudyService/PlatformRuntime and authenticated WSS contract.
**expected_file_scope:** PENDING Research exact source scope. Prefer new isolated participant client and tests/tooling, reuse accepted gateway as-is. Existing unaccepted clients/meta_webxr and Task2 extensions must not be changed or silently included.
**known_pattern_reused:** `None`

### In scope

- ...

### Out of scope

- ...

## 4. Protected baseline behavior

List current behavior that must remain unchanged.

- ...

## 5. Researcher-controlled decisions

Participant wording remains owner-controlled under AGENTS/governance. Research must propose a concrete bounded copy list for owner review, reuse approved catalog labels, and define EXIT vs ongoing trial safely before implementation. Investigate no-researcher-panel demo preparation through existing services and supported media/input APIs without altering study/Condition authority; report any missing contract or owner-controlled choice. Do not assume physical hardware support from simulated evidence.

## 6. Acceptance criteria

Use objective, observable criteria whenever possible.

- [ ] AC-1 Actual participant flow through approved catalog/status/lifecycle with no researcher panel interaction and no duplicate simulator logic.
- [ ] AC-2 Supported XR gaze/look targeting plus hand-pinch primary selection; stable large seated controls; no traditional controller required. Explicit source validity and availability; interaction-only, zero research gaze transport/logging.
- [ ] AC-3 Status/command display reflects authoritative simulator replies; readiness gates fail closed; no auto-START/retry after reconnect or uncertain mutation outcome.
- [ ] AC-4 Simulator/stream/XR permission/tracking loss handled with approved safe feedback, confirmation/dismiss and deterministic bounded teardown/reconnect; no duplicate callbacks.
- [ ] AC-5 No researcher/provider/Condition/personalization/calibration/internal paths or unrestricted data exposed; approved IDs only; existing WSS security remains.
- [ ] AC-6 Fresh applicable automated/browser/native/runtime feature and edge QA; preserve all accepted evidence/source/history and unrelated preexisting files. Required unexecuted runtime checks block PASS.
- [ ] AC-7 PASS-only Task7 commit/push; stop for manual acceptance; no Task7 merge.

### Frozen Pre-QA obligations

Before Implementation, the approved design must freeze a compact deterministic obligation set. Record its
schema, authority, SHA-256 digest, and machine-readable JSON here. All v1 obligations are explicit required
checks; do not use general requirement language or model interpretation.

**pre_qa_schema:** `llm_pda_pre_qa_v1`
**pre_qa_obligations_frozen:** `NO | YES`
**pre_qa_freeze_authority:** ...
**pre_qa_task_revision:** `...`
**pre_qa_source_commit:** `...`
**pre_qa_researcher_approval_reference:** `...`
**pre_qa_obligation_digest:** `PENDING`

Approved read-only anchor path: `...`
Expected canonical anchor SHA-256: supplied independently by the Orchestrator/researcher handoff, never
defaulted from this candidate manifest or from the anchor. Do not provide an anchor generation/update CLI.

```json
{"schema": "llm_pda_pre_qa_v1", "task_id": "TASK-XXXX", "obligations": []}
```

## 7. Research / Solution Design

**Research Agent status:** RECOMMEND_DESIGN_REVIEW. Research completed statically; no production/test/vendor edits or runtime/QA launches.

### Current implementation relevant to task

Accepted Task4-6 provide narrow authenticated control and the sole editor-owned StudyService, but no participant renderer or explicit remote warning preparation. Accepted selection calls prepare_trial, not prepare_warning. Public get-existing borrows only; Task7 needs an opt-in same-editor ensure seam, without a researcher panel, second service, closed-owner resurrection or default selection. Task2 remains UNACCEPTED and protected. Existing tools/launch_xr_participant.py is accepted Task5 source, not a new file; Task7 uses new tools/launch_xr_interface.py.

### Recommended solution

Explicit select -> Prepare -> START through pinned v4 with typed PREPARE {host_revision}, safe prepareAllowed/preparing projection and exact server-approved context. Calls only existing StudyService.prepare_warning on the existing owner post-update boundary. Preparation is once per successful selection generation, with source/context/mode/acknowledgment/revision/lifecycle/resource checks; START retains full authoritative readiness. Existing v1/v2/v3/default clients, schemas, launchers and tests remain exact. Add explicit audit schema2 using the existing bounded fsynced writer, truthful accepted/audit separation and quarantine; schema1 unchanged.

Isolated Task7 frontend renders CloudXR media through public pinned6.1 Session APIs, followed by a local per-eye WebGL panel. Stable current head-look plus hand-pinch is the primary interaction; controllers do not satisfy it. Eye/head/simulated/lost provenance remains local and distinct, with no research gaze logging. Approved copy41 and exact additional owner label Prepare are the only UI wording; approved EXIT behavior is unchanged. Reconnect/RESET never auto-prepare or auto-START; uncertain mutations require operator review, not retry.

A bounded HTTPS/static helper serves exact /participant/ routes, one-use authenticated POST enrollment/bootstrap and scoped HttpOnly/Secure/SameSite cookie. Media signaling proxies only the fixed loopback CloudXR49100 upstream; existing WSS control authentication remains separate. No generic Kit application events, arbitrary proxy endpoints, secret URL/storage/logs or TLS bypass. V4 alone accepts the standard benign browser compression offer while negotiating no compression; legacy offer rejection stays exact. Demo bundles use explicit existing VALIDATION mode, no invented DEMO mode or Condition/identity defaults.

### Alternatives considered

Rejected hidden autoPrepare, replayed select or HTTPS mutation; default/preseed catalog/context; Task2 import/acceptance; private vendor APIs; generic Kit messages; default schema widening/downgrade; unbounded proxy/public grants; Node action beside a view as genuine XR selection. Physical-device proof cannot be inferred from simulation and is not a newly imposed PASS gate for the owner's installed-simulator target.

### Affected modules/files

Root canonical scope: docs/qa/evidence/TASK-0032/orchestrator/approved_scope_r1.json, 15 modified seams plus36 new paths (51 total). Design contains the exact file list and47 focused case names in six Python modules and four Node modules. All added paths were absent at research handoff; existing accepted launcher preserved. No scientific business-method/source USD/Condition/governance changes proposed. Research does not approve implementation or freeze authority.

### Technical sources / API assumptions

Design: docs/qa/evidence/TASK-0032/research/design-r1.md, SHA256 `28bf4426f024792369257c78f37d6c34b1f528922db2af32e8cdef874fdb07c2`.
Source/API receipt: docs/qa/evidence/TASK-0032/research/observations-r1.json, SHA256 `13569a5e3e7bf54672ce372c714ddca70e7e6e9052765b87cb2779e3fe711c57`. It records exact hashes for required repo docs, accepted source, installed public XR wrappers/config/tests/header and primary source URLs; every listed file was found.

Public StudyService warning_preparation_sources exposes scenario/condition/provider_policy_digest, not private captured-context internals. Installed cloudxr6.0.8 runtime tests and XRCore public profile/teleport/input wrappers establish candidate composition APIs. NVIDIA pinned CloudXR.js6.1 Session/Options/Delegates, proxy recipe and6.x compatibility support the design; current6.2 sample is reference only. WHATWG confirms browser extension offers/cookie semantics. Public websockets12 Sans-I/O server/client supports the bounded proxy. Static API evidence does not claim fresh runtime success.

### Risks and assumptions

Fresh QA must establish verified browser TLS, pinned SDK exact signaling/render interoperability, decoded stereo media, actual synthetic hand-pinch/head-look and visible production UI commands. Installed Meta simulator native display alone is not browser XR proof. Physical Quest/real optical hand or eye sensing/comfort/latency remains untested and a manual acceptance limitation, not an invented extra device gate. Inherited stock CloudXR relay scope is preserved as accepted Task4 architecture; no new generic application messages or claim of vendor isolation. Any concrete runtime/API incompatibility blocks QA rather than causing fallback or private patches.

### Required automated tests

All four repository release checks, exact legacy/full regression,47 proposed focused cases (design table), protected baseline/Task2/vendor-license checks and Root frozen readiness gate. Include v4-only browser offer without compression, wire/header/body/connection/queue/deadline bounds, origin/cookie/private bootstrap, sole-service/context/artifact eligibility, duplicate/replay/loss rejection, audit pre/post-failure truth, registry/quarantine/reload and owned cleanup. Tests are obligations proposed for Root freeze, not executed results.

### Required Omniverse/runtime tests

Fresh no-panel/no-private-manager/no-preseed native EMPTY select -> PREPARE -> finished artifact -> START -> real TOR/HMI/logger/natural COMPLETE -> RESET/reselect/PREPARE/START/ABORT using current admitted unchanged validation fixtures. Root must record current-task fixture admission; prior acceptance/waivers are not reused authority. Prove same editor service, actual deterministic reset, true audit outcomes, stage/reload faults and natural exit0.

Fresh trusted HTTPS browser and explicit simulated WebXR head/hand input must drive the visible production participant interface while native CloudXR decoded highway/cockpit imagery is actually rendered in both views and control uses authenticated v4. Node-only control or native Meta viewing is separate evidence, not substitution. Require honest synthetic provenance and loss/reconnect/unknown/EXIT behavior. Physical device behavior stays unclaimed. Freeze helpers/inputs and identity-checked cleanup before execution.

### Edge cases

Initial empty selection; prepare pending/failure/repeat/live-external/stale context; no catalog; rejected or unknown command; session read budget/reconnect; head/hand/view loss; ABORT-closes-session EXIT reconciliation; completion while runtime remains RUNNING; stage replacement/reload; audit writer failure/retained ownership; TLS/browser permission/media failure. Fail closed with approved participant wording and no hidden mutation.

### Research handoff

**RECOMMEND_DESIGN_REVIEW.** Final report and observations above are stable. Root owns scope approval, frozen Pre-QA authority and Implementation dispatch. Research runtime/QA cycles:0. Historical copy proposal bytes and all prior task/QA records remain unchanged.

## 8. Orchestrator design decision

**Decision:** PENDING  
**Approved design revision:** N/A  
**Acceptance criteria frozen:** NO

Notes:

Owner explicitly approves the proposed EXIT behavior on2026-10-07, unchanged from research/participant-copy-proposal-r1.md SHA2565fe512d5259703ab821a3da18f86bd5deb94839fdd9e0aaeac7be2231e298474. The41 strings remain PENDING until the owner reviews the exact list/table and explicitly approves. Scope/design/Pre-QA freeze still pending Research. Approval record orchestrator/owner_exit_approval_20261007.json. No implementation wording or new EXIT variation authorized.


### Participant copy approval completed - 2026-10-07

Owner approves all41 strings with exact edits25/26/27/29/31/38; all other strings approved unchanged. Root canonical finite copy is orchestrator/approved_participant_copy.json SHA2567a7323c264f74fb144b6e215f9cf2c410f04f1810519f707cd459bcf4853f621. Previously approved EXIT behavior remains unchanged. Old proposal and pending notes are preserved historically. Implementation must match this exact finite copy, reuse approved catalog text verbatim, and never display raw exception/vendor/internal paths. Design/scope and Pre-QA freeze remain pending Research; copy approval alone does not bypass those stages.


### Owner optional Prepare action - 2026-10-07

Owner: "if needed you can add the prepare option to the UI as well so the flow/logic remains similar to omniverse". This permits a narrow explicit Prepare action if needed, using existing service preparation and preserving approved EXIT, exact41 wording and no auto-START. Root routes the technical seam to Research before freezing implementation: select -> Prepare -> START must not disguise methods, weaken accepted protocol versions, expose researcher configuration or introduce scientific defaults. Any necessary additive versioned protocol is a design decision still pending, not yet implementation permission. Button action term Prepare follows the owner request; no additional prose is authorized.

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
