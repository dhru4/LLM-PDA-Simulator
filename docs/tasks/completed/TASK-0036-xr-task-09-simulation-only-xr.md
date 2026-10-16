# TASK-0036 - XR Task 9 simulation-only participant view

**Status:** USER_ACCEPTED
**Created:** 2026-10-14
**Owner:** Orchestrator
**Baseline version:** v0.8.0 scientific baseline; researcher-accepted XR Task 8 at cdad92a
**Branch:** codex/xr-task-09-simulation-only-xr

## 1. Researcher request

Researcher explicitly manually accepts Task 8. Preserve all accepted Task 8 code,
evidence, QA history, EXE work and architecture. This is a participant-experience
design change, not a new simulator architecture. Preserve EXE -> HTTPS/WSS ->
enrollment/connect -> Enter XR. After entering XR remove participant scenario,
START and menu controls; show only streamed Omniverse simulation and one small,
unobtrusive connection-status indicator. PC/researcher panel selects demo,
prepares and starts trial; Quest enters XR and shows simulation plus status.

Investigate observed 'Connection lost' while PC START still caused simulation
motion in headset. Correct real client/session status, distinguish control/WSS
from CloudXR/media, and handle disconnect/reconnect/stale status. Do not disable
or change PC START to hide inconsistency. Status wording: Connected,
Reconnecting, Disconnected. No automatic START on Enter XR. Preserve stream,
head tracking, warning/audio, shutdown, webpage, enrollment/authentication,
CloudXR/WSS, scene and authoritative Omniverse/StudyService/PlatformRuntime.
Do not modify USD, physics, traffic, scenarios or scientific behavior.

Add focused tests for no menu, accurate connection state and disconnect/reconnect,
no stale loss during active XR, independent PC selection/preparation/START, and
no trial start on XR entry. Run focused validation then normal independent QA.
If successful update design/manifest, rebuild required demo artifacts, commit/push
and stop for manual acceptance. Maximum three QA-triggered repair cycles.

Researcher clarification 2026-10-15: "also make sure that if coneection is lost
the user can click connect and try again without any bugs" (existing webpage
Connect / Enter XR buttons shown). This clarifies existing disconnect/reconnect
acceptance: normal Connect retry after control loss, safe repeated clicks, and
Connect then Enter XR after media service recovery must work without duplicate
connections/pollers, stale failure display, or automatic trial mutation. It does
not authorize bypassing authentication or recreating unavailable native services.

## 2. Purpose / user value

Participant sees the simulation without trial-control distractions or misleading
connection warnings. Researcher remains the sole operational trial controller.

## 3. Classification and scope

**task_class:** CLASS_B
**classification_rationale:** Existing frontend behavior change with uncertain
connection-state cause; standard research/design and independent runtime QA.
**allow_list_pattern_id:** N/A
**allow_list_pattern_version:** N/A
**known_pattern_reused:** None
**affected_domains:** XR participant presentation and client connection reporting.
**protected_domains:** Scientific core, source USD, traffic/physics/scenarios,
StudyService/PlatformRuntime authority, TLS/authentication, EXE lifecycle and
accepted Task 8 history; owner-controlled XR governance.
**expected_file_scope:** clients/xr_participant presentation/client modules and
focused tests, relevant XR docs, this manifest and TASK-0036 evidence; precise
scope frozen following research. No unrelated dirty files staged.

## 4. Protected baseline behavior

Preserve launch/enrollment/connect/Enter XR, actual streamed world/head tracking,
warning/audio, owned shutdown and desktop operation. No new simulator or trial
lifecycle. Preserve previous QA verdicts and their explicit limitations.

## 5. Researcher-controlled decisions

The request explicitly approves removal of in-XR controls and the three status
labels. Governance's earlier selection/start product goal is superseded for this
task by that direct instruction; governance file itself remains unchanged.
Any additional scientific or participant wording change requires researcher scope.

## 6. Acceptance criteria

- [x] AC-1 Existing EXE/HTTPS/WSS/enrollment/auth/connect/Enter XR flow retained; QA6 exercised unchanged source-composed launcher, not the rebuilt exact EXE binary.
- [x] AC-2 In XR only simulation plus one small status indicator; no scenario/start/menu controls.
- [x] AC-3 Indicator uses approved labels and accurately derives relevant XR/media connection state; WSS and media remain distinct.
- [x] AC-4 Disconnect/reconnect and stale callback/status cases passed live and focused deterministic tests; no observed stale loss or false connected in tested cases.
- [x] AC-5 PC selection, preparation and START remain independent and authoritative, including active stream with control loss.
- [x] AC-6 Enter XR never starts/prepares/selects a trial automatically in tested cases.
- [x] AC-7 Stream/input/reset verified; native warning/audio/shutdown/scientific code byte-preserved under the explicit QA6 scope override below. Prior shutdown defect remains excluded, not resolved or broadly validated.
- [x] AC-8 Focused checks, normal four checks and independent connection-focused QA PASS; required artifacts rebuilt and recorded.

Researcher scope override for QA6 (2026-10-15): simulation-only XR already works;
remaining objective is reconnect without stale state or duplicate resources.
Existing native warning/audio/scientific/shutdown code must remain byte-preserved.
The separately recorded Omniverse shutdown defect and its attempted repair are
excluded from Task9. Do not gate connection testing on that repair or a broad
native warning/shutdown regression fixture. Observe and record actual cleanup;
no shutdown PASS is implied by a connection-focused PASS. All other connection,
authentication, simulator-authority and no-auto-START criteria remain required.

### Frozen Pre-QA obligations

**pre_qa_schema:** `llm_pda_pre_qa_v1`
**pre_qa_obligations_frozen:** YES
**pre_qa_freeze_authority:** Orchestrator under researcher-connection-only-qa-20261015
**pre_qa_task_revision:** `TASK-0036-r3`
**pre_qa_source_commit:** `cdad92ab6631057588cf59c596640899f7fdee77`
**pre_qa_researcher_approval_reference:** `researcher-connection-only-qa-20261015`
**pre_qa_obligation_digest:** `7b81eb67d5166271f8478b09a354bb38821472f5bb06dfaf16ef52ac2513be0e`

Approved read-only anchor: `C:/Users/Dhru/.codex/visualizations/2026/10/15/01a13dbc-ee04-79f1-b1a3-e36e882f4fce/task36-r3-anchor.json`. Expected canonical SHA-256 is supplied independently by root handoff, never derived from this manifest.

```json
{
  "schema": "llm_pda_pre_qa_v1",
  "task_id": "TASK-0036",
  "obligations": [
    {
      "requirement_id": "XR9-001",
      "verification_type": "test_passes",
      "target": "discover:tests/test_xr_simulation_only.py",
      "required": true
    },
    {
      "requirement_id": "XR9-002",
      "verification_type": "test_exists",
      "target": "tests/test_xr_simulation_only.py#test_focused_simulation_only_js",
      "required": true
    },
    {
      "requirement_id": "XR9-003",
      "verification_type": "test_exists",
      "target": "tests/test_xr_simulation_only.py#test_existing_participant_js_regressions",
      "required": true
    },
    {
      "requirement_id": "XR9-004",
      "verification_type": "test_passes",
      "target": "discover:tests/test_xr_interface_preparation.py",
      "required": true
    },
    {
      "requirement_id": "XR9-005",
      "verification_type": "test_passes",
      "target": "discover:tests/test_xr_interface_composition.py",
      "required": true
    },
    {
      "requirement_id": "XR9-006",
      "verification_type": "test_passes",
      "target": "discover:tests/test_xr_interface_protocol.py",
      "required": true
    },
    {
      "requirement_id": "XR9-007",
      "verification_type": "test_passes",
      "target": "discover:tests/test_xr_interface_web_host.py",
      "required": true
    },
    {
      "requirement_id": "XR9-008",
      "verification_type": "path_unchanged",
      "target": "docs/XR_WEBXR_GOVERNANCE.md",
      "required": true,
      "reference": "cdad92ab6631057588cf59c596640899f7fdee77"
    },
    {
      "requirement_id": "XR9-009",
      "verification_type": "path_unchanged",
      "target": "scenes",
      "required": true,
      "reference": "cdad92ab6631057588cf59c596640899f7fdee77"
    },
    {
      "requirement_id": "XR9-010",
      "verification_type": "path_unchanged",
      "target": "extension",
      "required": true,
      "reference": "cdad92ab6631057588cf59c596640899f7fdee77"
    },
    {
      "requirement_id": "XR9-011",
      "verification_type": "path_unchanged",
      "target": "app_exts",
      "required": true,
      "reference": "cdad92ab6631057588cf59c596640899f7fdee77"
    },
    {
      "requirement_id": "XR9-012",
      "verification_type": "path_unchanged",
      "target": "clients/xr_gateway",
      "required": true,
      "reference": "cdad92ab6631057588cf59c596640899f7fdee77"
    },
    {
      "requirement_id": "XR9-013",
      "verification_type": "path_unchanged",
      "target": "clients/xr_participant/vendor",
      "required": true,
      "reference": "cdad92ab6631057588cf59c596640899f7fdee77"
    },
    {
      "requirement_id": "XR9-014",
      "verification_type": "path_unchanged",
      "target": "clients/xr_participant/index.html",
      "required": true,
      "reference": "cdad92ab6631057588cf59c596640899f7fdee77"
    },
    {
      "requirement_id": "XR9-015",
      "verification_type": "path_unchanged",
      "target": "clients/xr_participant/enroll.html",
      "required": true,
      "reference": "cdad92ab6631057588cf59c596640899f7fdee77"
    },
    {
      "requirement_id": "XR9-016",
      "verification_type": "path_unchanged",
      "target": "clients/xr_participant/enroll.js",
      "required": true,
      "reference": "cdad92ab6631057588cf59c596640899f7fdee77"
    },
    {
      "requirement_id": "XR9-017",
      "verification_type": "path_unchanged",
      "target": "clients/xr_participant/client.js",
      "required": true,
      "reference": "cdad92ab6631057588cf59c596640899f7fdee77"
    },
    {
      "requirement_id": "XR9-018",
      "verification_type": "path_unchanged",
      "target": "clients/xr_participant/interaction.js",
      "required": true,
      "reference": "cdad92ab6631057588cf59c596640899f7fdee77"
    },
    {
      "requirement_id": "XR9-019",
      "verification_type": "path_unchanged",
      "target": "clients/xr_participant/dependencies.json",
      "required": true,
      "reference": "cdad92ab6631057588cf59c596640899f7fdee77"
    },
    {
      "requirement_id": "XR9-020",
      "verification_type": "path_unchanged",
      "target": "tools/xr_demo_launcher.py",
      "required": true,
      "reference": "cdad92ab6631057588cf59c596640899f7fdee77"
    },
    {
      "requirement_id": "XR9-021",
      "verification_type": "path_unchanged",
      "target": "tools/xr_demo_runtime.py",
      "required": true,
      "reference": "cdad92ab6631057588cf59c596640899f7fdee77"
    },
    {
      "requirement_id": "XR9-022",
      "verification_type": "path_unchanged",
      "target": "tools/xr_demo_kit_bootstrap.py",
      "required": true,
      "reference": "cdad92ab6631057588cf59c596640899f7fdee77"
    },
    {
      "requirement_id": "XR9-023",
      "verification_type": "path_unchanged",
      "target": "tools/xr_demo_lan.py",
      "required": true,
      "reference": "cdad92ab6631057588cf59c596640899f7fdee77"
    },
    {
      "requirement_id": "XR9-024",
      "verification_type": "path_unchanged",
      "target": "tools/xr_demo_hotspot.py",
      "required": true,
      "reference": "cdad92ab6631057588cf59c596640899f7fdee77"
    },
    {
      "requirement_id": "XR9-025",
      "verification_type": "path_unchanged",
      "target": "tools/build_xr_demo_exe.py",
      "required": true,
      "reference": "cdad92ab6631057588cf59c596640899f7fdee77"
    },
    {
      "requirement_id": "XR9-026",
      "verification_type": "path_unchanged",
      "target": "tools/serve_xr_participant.py",
      "required": true,
      "reference": "cdad92ab6631057588cf59c596640899f7fdee77"
    },
    {
      "requirement_id": "XR9-027",
      "verification_type": "path_unchanged",
      "target": "tools/qa/qa_harness.py",
      "required": true,
      "reference": "cdad92ab6631057588cf59c596640899f7fdee77"
    },
    {
      "requirement_id": "XR9-028",
      "verification_type": "file_exists",
      "target": "clients/xr_participant/tests/simulation_only.test.mjs",
      "required": true
    },
    {
      "requirement_id": "XR9-029",
      "verification_type": "file_exists",
      "target": "docs/qa/evidence/TASK-0036/research/design.md",
      "required": true
    }
  ]
}
```

## 7. Research / Solution Design

**Research Agent status:** RECOMMEND_DESIGN_REVIEW
**Design revision:** TASK-0036-research-r1

Detailed design, exact source/test scope, state table, primary vendor sources and
runtime strategy: [research/design.md](../../qa/evidence/TASK-0036/research/design.md).

Confirmed source mechanism: the immersive Panel currently displays the webpage's
WSS-derived sticky `COPY.disconnected` feedback while XRView independently renders
live CloudXR media. A deterministic read-only production-import probe reproduces
both the misleading active-media label and its persistence after control recovery:
[probe result](../../qa/evidence/TASK-0036/research/status_cause_probe.json).
The original incident's exact WSS/network trigger remains unknown.

Recommend separate `xrContent()` with one approved media status label and no
buttons/footer; small status-only Panel draw with zero hit targets; active/starting
XR activation guard; current-generation SDK stream-start/state/loss ownership; and
clearing only obsolete control-disconnected feedback on valid authoritative control
recovery. Connected means current active media, independent of WSS. Reconnecting
means an actual media setup attempt. No current media/terminal loss means
Disconnected. Old callbacks cannot alter a replacement session. Preserve existing
media loss cleanup and explicit Enter XR reentry; no automatic retry or trial action.

Production scope: `clients/xr_participant/{app.js,media.js,panel.js,copy.js}`.
Focused new JS suite: `clients/xr_participant/tests/simulation_only.test.mjs`.
Python discovery wrapper: `tests/test_xr_simulation_only.py`, class
`SimulationOnlyXRTests`, methods `test_focused_simulation_only_js` and
`test_existing_participant_js_regressions`. Existing JS tests may add coverage or
update explicitly superseded XR-menu expectations while retaining unrelated checks.
Docs: participant README, XR_PARTICIPANT_INTERFACE.md, XR_DEMO_EXE.md, this manifest
and TASK-0036 evidence. Gateway, vendor, auth, launcher source and scientific/native
production files stay unchanged; rebuild existing demo artifacts with current tools.

Runtime QA must independently prove real native media plus trusted browser/IWER
composition, PC selection/preparation/START while in XR and under control-only loss,
media loss/reentry, warning/head tracking and owned cleanup. Relevant existing
Task 7/8 harness paths and explicit prior limitations are recorded in the design.
Physical Quest sensing/comfort remain distinct researcher manual acceptance claims.
No unresolved researcher-controlled decision, new architecture or governance edit.

### Additional authorized repair 4 research - 2026-10-15

**Research disposition:** RECOMMEND_DESIGN_REVIEW; diagnostic-only scratch first.
[repair4-design.md](../../qa/evidence/TASK-0036/research/repair4-design.md) records
the causal findings and bounded proposal. The cycle4 same-row timeline assertion
contradicts documented next-frame timeline semantics; its synchronous 2.23MB
evidence write spans the observed stale-heartbeat interval. Neither justifies a
scientific change, timeout increase or status-readiness relaxation.

Retained server/journal references satisfy the existing drain predicate when their
resources are closed. The actual unresolved predicate is retained participant
media/diagnostic getters, gated by `_active` ownership retirement. The exact
WarningView/completion/quarantine branch was not observed. A namespace/reference
lifetime issue is plausible, not proven; no production repair is recommended
without the missing facts. Preserve all quarantine and resource checks.

Root approved preparation of one diagnostic-only scratch run before any supported
Implementation and final independent QA cycle5, inside this same authorized
repair chain. [Probe plan](../../qa/evidence/TASK-0036/research/repair4_probe/plan.md)
and five Python files are prepared for root source/launch review. The probe uses
the unchanged controller/bootstrap, immutable earlyTOR fixture and public service
actions once; bounded fresh-update completion; one off-thread bounded evidence
writer; and read-only weak ownership/warning plus public USD/Fabric census facts
across normal Stop. It has no cleanup overrides, forced GC, namespace edits or
second trial. No native launch by Research.

Ten offline probe contract tests passed in0.258s under normal-host execution with
the approved Task8 test-temp. The first restricted attempt stalled in Python's
asyncio loopback self-pipe before entering a test body and was stopped; preserved
in [source receipt](../../qa/evidence/TASK-0036/research/repair4_probe/source-receipt.json).
The receipt contains exact reviewed-file hashes and the offline log digest, and
is not launch approval. Existing29-obligation readiness remains required. Any
supported production repair requires root-scoped additive r2 anchor protection
before Implementation; final QA failure ends the extra authorization.

### Repair 4 diagnostic conclusion and supported proposal - 2026-10-15

This append supersedes the preceding unobserved-branch hypothesis and pre-launch
status; prior findings remain historical. Root subsequently authorized the sole
diagnostic launch, and the researcher clarified that diagnostic work for a design
proposal is permitted. This was not independent QA or an acceptance PASS.

The first COMPLETE snapshot had timeline=true; one fresh update 31.922ms later
had timeline=false with unchanged simulation time and inactive logger. Normal
Stop reached media task result=true and gateway_clean=true. WarningView public
release operations succeeded, but final namespace verification rejected a retained
base and quarantined the owner. Both USD and Fabric censuses found one untyped
node with no children or original system path. Zero attributes in this diagnostic
means zero of five inspected drawable attributes, not zero of all properties.
Evidence: [probe run](../../qa/evidence/TASK-0036/research/repair4_probe/run/).

Root reports supervisor DIAGNOSTIC_COMPLETE with normal Stop failed; the researcher
then closed Kit PID32168 normally. Root verified its absence and all three ports
free at17:40:16Z, recorded in
[human-close receipt](../../qa/evidence/TASK-0036/orchestrator/repair4_diagnostic_human_close.json).
Retained run/lease history remains subject to the unchanged dead-owner recovery.

**Research disposition:** RECOMMEND_DESIGN_REVIEW for the narrow production repair
specified in [repair4-design.md](../../qa/evidence/TASK-0036/research/repair4-design.md).
Scope is participant warning_view.py and focused tests in test_xr_warning_view.py
and test_xr_interface_composition.py. After successful public release and the
existing media/render barrier, retire only an exact owned residual empty root.
Require captured stage/session identity, original absence provenance, exact claim,
complete child/property/relationship checks, no semantic metadata or foreign
layer contribution, and original system-path absence in both backends. Use public
session-targeted USD and no-prefetch Fabric APIs; then require actual namespace
absence before releasing ownership. Any unknown fact or failure stays quarantined.
The design names nine focused tests and primary API documentation. It does not
authorize accepting a present namespace, clearing quarantine, extending deadlines,
or changing bootstrap, gateway, media, journal, profile, scene or science behavior.

Mandatory additive r2 protection must approve this one production-file exception
before Implementation, preserving other frozen obligations. If the installed public
APIs cannot prove exclusive inert ownership, return an implementation blocker.
No further Research runtime action is proposed. Independent QA cycle5 must verify
the repaired normal shutdown and all remaining Task36 acceptance obligations.

## 8. Orchestrator design decision

**Decision:** APPROVED
**Approved design revision:** TASK-0036-research-r1
**Acceptance criteria frozen:** YES

Root approves research/design.md exact scope and state table. Preserve pre-XR page
structure and protocol; active immersive actions are intentionally superseded.
Historical tests may be updated only for those explicitly removed controls; security,
authentication, cleanup and scientific assertions remain. Save preexisting generated
artifacts before rebuild; no install/private setup/network/Git actions by Implementation.

Root scope clarifications are preserved in orchestrator/scope_clarifications.md:
additive copy expectation, exact Task9 source hash overrides and Git byte-preservation
attributes. No frozen obligation changed. Initial Pre-QA failure XR9-011 was a root
baseline-adapter error: three preexisting untracked streaming files are unchanged
against authenticated accepted Task8 hashes. Second adapter attempt mishandled
Git directory-level status; both failed receipts remain. Corrected admission passed
all29; see pre_qa_admitted_baseline.json. QA must independently verify the same
accepted baseline, exact untracked inventory and original admission. No cycles used.

## 9. Implementation record

**Implementation Agent status:** READY_FOR_PRE_QA

Implemented approved r1 in exactly app.js/media.js/panel.js/copy.js: separate small
status-only XR badge, no immersive action targets, current-attempt media readiness
independent of control/WSS, selective obsolete feedback cleanup, generation-bound
pending confirmation cancellation, retired callback guards and owned cleanup.

Changed tests: new simulation_only.test.mjs (12 cases), new
SimulationOnlyXRTests Python wrapper plus real StudyService PC facade regression;
existing app.test.mjs superseded XR-menu/recovery expectations and security.test.mjs
exact approved-copy expectation only. Root additionally approved precise literal
hash overrides in test_xr_interface_composition.py for seven changed Task9 files;
all protected sets/hash/security/native assertions retained. Original test preserved.
Docs updated: participant README, XR_PARTICIPANT_INTERFACE.md, XR_DEMO_EXE.md.

All four required commands PASS; full unittest run: 658 tests. Focused new/existing
JS: 12/12 and 50/50; gateway JS: 17/17. Pinned EXE build PASS. Original artifacts
preserved before rebuilding. Exact commands, source and 14 served-route asset hashes,
artifact hashes, environment attempts and limitations:
[implementation handoff](../../qa/evidence/TASK-0036/implementation/handoff.md),
[final checks](../../qa/evidence/TASK-0036/implementation/checks-final.json),
[candidate build](../../qa/evidence/TASK-0036/implementation/candidate-build.json).

Initial sandbox/default-TEMP and mismatched scratch failures preserved, then resolved
by root-authorized environment-only run using the existing approved Task8 private
test scratch. No test/security relaxation or private deployment edit. Following full
PASS, root-approved EOL-only normalization of two touched JS tests and exact hash
refresh passed focused wrappers and all 24 composition tests on final bytes; before
hashes/bytes preserved. Root owns separate .gitattributes changes.

No production-scope deviation, protected native/scientific edit, native launch,
installation, network change, Git mutation or anchor/obligation edit. Required
native/browser/Quest acceptance remains unexecuted by Implementation. Root runs the
independently anchored Pre-QA gate; no QA self-approval or repair cycle consumed.

### Additional authorized repair 4 implementation - 2026-10-15

**Implementation Agent status:** READY_FOR_PRE_QA

Implemented the approved final repair4 design in only participant
`warning_view.py`. Captured original namespace/stage/session and system-path
facts; retained exact claim and original-absence provenance. Successful public
releases discharge registration and drop vendor object references before final
verification. Early verification cannot remove a root. Final verification
prevalidates both backends, including complete children/attributes/relationships,
USD authored properties and child/property specs, exact session-only prim stack,
and exhaustive authored metadata field rejection. Remove only the exact inert
root under captured session edit context, revalidate no-prefetch Fabric before
its public removal, and require actual absence before claim retirement. Unknown,
foreign, failed or partial cleanup latches failure/quarantine; no forced GC,
vendor-private calls, source saves, deadline changes or cleanup bypass.

Added the exact seven WarningView and two composition tests frozen in r2;
preserved existing assertions and required no exact-hash expectation refresh.
Focused tests: 15 WarningView and 26 composition PASS. All four normal repository
commands PASS; full unittest discovery: 667 tests. Pinned
`build/xr-demo-build-env/Scripts/python.exe tools/build_xr_demo_exe.py` PASS.
All tests/builds ran with approved escalated normal-host/private TEMP/TMP.

Prior generated ZIP/EXE/receipt and candidate receipt are preserved before both
builds. New source, artifact and all 14 served-asset identities are recorded in
[repair4 candidate build](../../qa/evidence/TASK-0036/implementation/repair4/candidate-build.json).
The accepted installed `D:/ov/XR Demo/LLM-PDA-XR-Demo.exe` remains byte-identical
at SHA256 `32406038a75a310a73383c3549871e63d38c7e3dfb28c55a63cee9d1d45cf7e4`.
Exact commands, timings and log hashes are in
[repair4 checks](../../qa/evidence/TASK-0036/implementation/repair4/checks.json);
scope, public API qualification and remaining runtime work are in the
[repair4 handoff](../../qa/evidence/TASK-0036/implementation/repair4/handoff.md).

Per root confirmation, unchanged composition treats final=True as its existing
media-completion verification boundary. A failed/cancelled media result still
retains the original owner/quarantine even if the strictly inert namespace can
retire. No extension/media/gateway/bootstrap/scientific/admission/anchor edits.
No native launches, install, commit/push or QA claim by Implementation. Root runs
the authenticated r2 gate before independent cycle5; all native shutdown and
Connect/reconnect acceptance remain the independent QA role. This completes
Implementation within the same one additional chain, without a new retry count.

### Researcher-approved connection-only restoration - 2026-10-15

**Implementation Agent status:** READY_FOR_PRE_QA

Following the explicit scope correction and connection-focused QA6 authorization
recorded in section12, preserved the final shutdown experiment code/tests,
current generated artifacts/receipts and complete repair4 implementation record
under `implementation/connection_scope/excluded_shutdown_before/`. Original
repair4 and every failed QA record remain unchanged. The preceding repair4
candidate is historical and excluded from the current connection-only candidate;
its implementation results are not a shutdown QA PASS.

Authenticated repair4/before.json against the independently supplied exact
path/size/hash tuples before writing, then restored exactly warning_view.py,
test_xr_warning_view.py and test_xr_interface_composition.py from repair4/before/.
Restored hashes respectively are
`cb279edc46807da82f7acf84469ccda1730d53115668f95ed8fd592940635782`,
`16f3eb2cd44edb11fb2b3b6815ecf3203e11e4ee461d57f9e179525ce6cbf7c8`, and
`ff02fb7cd7a6c6b419d7bc0d03354386688537d73307233be094be46a001faf8`.
The composition file retains the original Task9 hash overrides. No other
production file changed. Working simulation-only XR presentation, minimal status
indicator and all frontend assets remain byte-identical.

Focused original Task9 wrapper: 3 tests PASS; original composition: 24 PASS;
original warning baseline: 8 PASS. All four normal repository commands PASS;
full discovery: 658 tests. Pinned EXE rebuild PASS. All tests/builds used the
approved escalated normal-host/private TEMP/TMP environment. Current artifacts
were preserved before either build. Accepted installed Task8 EXE remains
SHA256 `32406038a75a310a73383c3549871e63d38c7e3dfb28c55a63cee9d1d45cf7e4`.
No production/test edits followed the complete run.

Evidence: [restoration](../../qa/evidence/TASK-0036/implementation/connection_scope/restoration.json),
[checks](../../qa/evidence/TASK-0036/implementation/connection_scope/checks.json),
[fresh candidate receipt](../../qa/evidence/TASK-0036/implementation/connection_scope/candidate-build.json),
and [handoff](../../qa/evidence/TASK-0036/implementation/connection_scope/handoff.md).
No new shutdown repair, native launch, installation, commit/push, anchor/helper
edit or QA claim. Root owns authenticated r3 admission. Independent QA6 remains
responsible for normal/pending/repeated Connect, explicit XR reentry, fresh status,
stale callback/resource rejection, no automatic START and independent PC authority.
The QA5 shutdown defect remains an excluded known issue, not a claimed fix.

## 10. QA record

**QA Agent status:** COMPLETE
**QA cycle:** 1
**Overall verdict:** FAIL
**Failure classification recommendation:** ENVIRONMENT_ERROR

Independent anchor/approval/obligation audit passed all 29 obligations. Exact
candidate identities, all four required offline checks (658 Python tests), focused
participant wrappers and 17 gateway JS tests passed. Native EXE smoke reached
stage/service/gateway/media ready, EMPTY and paused, but failed
`bounded_normal_stop` after Computer Use snapshot calls stalled. UI Stop was
NOT_EXECUTED. Native public control smoke and runtime acceptance tiers remain
NOT_EXECUTED; no production defect inferred.

Verified exact owned stop-marker cleanup completed: normal child exit zero,
launcher stopped, native run/lease/listeners absent. Root then cleaned the exact
remaining GUI/bootstrap processes. Final independent process inspection finds
all three PIDs absent. Alt+F4 input completion was not observed and is not UI close
PASS. Original failure and raw logs remain preserved. No repair or new native run
after failure.

Evidence and proposed environment-only retry strategy:
[cycle 1 report](../../qa/evidence/TASK-0036/qa_cycle_1/report.md).
Root owns routing and retry count; this cycle does not authorize a retry.

### Cycle 2 - authorized environment-only retry 1

**QA Agent status:** COMPLETE
**QA cycle:** 2
**Overall verdict:** FAIL
**Failure classification recommendation:** ENVIRONMENT_ERROR
**Blocking test:** trusted_browser_enrollment_and_native_media (NOT_EXECUTED)

Fresh independent anchor/readiness audit passed all 29 obligations. All four
required offline checks (658 Python tests), focused participant wrappers and 17
gateway JS tests passed. Exact EXE timer-driven normal shutdown smoke passed.
Thirteen public native service smoke checks passed, including actual Kit110.3
START, ego/traffic motion, deterministic RESET, ABORT, finalized logs and original
log preservation. These PASS checkpoints remain in cycle2/smoke-admission.json.

A separate authorized source-composed GUI/native observer reached healthy EMPTY
and paused state. Trusted browser enrollment page loaded and 13 public served
assets matched candidate hashes; IWER correctly rejected unauthenticated access.
Researcher enrollment was not completed during the unchanged 600-second bound.
Actual authenticated media, in-XR badge/menu, PC controls under live media/WSS loss,
head-view/warning/audio and full affected runtime/edge acceptance remain
NOT_EXECUTED. No trial action was sent while enrollment was pending; native event
sequence stayed zero. No secret/cookie import or production/configuration change.

Normal timer shutdown completed: native exit0, run/lease/listeners absent, GUI
closed normally. Exact candidate hashes remained unchanged. Enrollment tab was
preserved without reading or changing unsent field contents; stopped-run URL is
no longer served. Cycle2 is FAIL/auth-dependent, not a production-defect finding.
Retry1 was unsuccessful (1/3 consumed); root owns routing and any further dispatch.

[Cycle 2 report](../../qa/evidence/TASK-0036/qa_cycle_2/report.md).
Cycle 1 failure remains preserved above. No automatic retry was started.

### QA cycle 3 / authorized retry 2 (2026-10-15)

**FAIL - TEST_ERROR.** Independent all29 gate passed; unchanged candidate/pinned dependencies and receipt provenance admitted cycle2 offline and both smoke as PASS_REUSED. Actual normal human enrollment, native stereo media with one Connected badge, no automatic START, public PC select/prepare/START and ego motion during media/control loss, head yaw/pinch nonmutation, RESET/ABORT and explicit control reconnect were observed. Genuine native profile-disable loss cleaned up, but positive explicit reentry failed (SDK3237093890, stream_started=false) because this QA fixture had no restore step and xr_enabled remained false. Stopped at first failed required check; no production defect inferred. Successful repeated reentry/planned renewal/warning/audio/completion and remaining regression NOT_EXECUTED. Normal operator_stop completed, Kit exit0, GUI normal close, run/lease/listeners absent, candidate and scientific log hashes preserved. Retry2/3 unsuccessful; root owns routing. Full report and exact evidence: `docs/qa/evidence/TASK-0036/qa_cycle_3/report.md`, `verdict.json`, `reuse-admission.json`, `browser-observations.json`, and feature raw observations. No new runtime after FAIL.

### QA cycle 4 / final authorized retry 3 (2026-10-15)

**FAIL.** Independent all29 gate and unchanged candidate/dependency provenance passed; prior offline and both smoke retained as PASS_REUSED. Approved finite native preflight passed public media disable/restore with actual enabled/render/owned-listener readiness, then unchanged earlyTOR public select/prepare/START. Actual native visual/audio execution and logger COMPLETE were observed. First COMPLETE sample at17:15:00.137Z still had timeline=true; fixture wrote338 full snapshots synchronously before asserting. Launcher initiated status_invalid/time/stale normal stop at17:15:04.703Z; completion_stops_and_finalizes assertion recorded17:15:09.617Z. Immediate assertion timing and synchronous QA evidence I/O are possible test confounds; no frontend defect established. Normal cleanup failed with drain_timeout, exact Kit32200/run227f7fba4fb47dd54d093f28818d7487/lease retained, allreservedlisteners absent. Root received exact identity/normal-stop acknowledgement handoff for normal user closure; QA did not force kill or delete private evidence. Candidate and both scientific CSV/event hashes preserved. No browser fixture/enrollment launched. Plannedrenewal, Connect repeated/pending retry, restored-media repeated reentry/stale cleanup, remaining browser warning/regression and successful shutdown remain NOT_EXECUTED/incomplete. Retry3/3 exhausted; root owns HUMAN_REVIEW_REQUIRED/TRIPPED routing. Evidence: `docs/qa/evidence/TASK-0036/qa_cycle_4/report.md`, `verdict.json`, and `preflight/retained-cleanup-handoff.json`. No further runtime attempt.

Cycle4 cleanup addendum: root classifies overall failure UNKNOWN (possible TEST_ERROR in immediate timeline assertion; synchronous evidence-I/O/status-freshness confound and drain_timeout unresolved). Researcher subsequently closed the QA Omniverse window normally; root verified PID32200 and all three reserved listeners absent at17:18:59Z. Retained private run/lease remain preserved. This does not change original normal-shutdown FAIL or cycle4 FAIL. Root final protected-file audit reports all13,541 unchanged.

### QA cycle 5 / additional researcher-authorized cycle (2026-10-15)

**FAIL.** Independent r2 anchor/runner and all40 obligations passed; fresh four repository checks (667 Python tests), gateway17 JS tests and final12 QA contracts passed. One admitted native qualification observed actual warning/audio and finalized logs; COMPLETE settled to timeline stopped on the next fresh update. Normal operator_stop failed required retirement: original owner quarantined, warning release clean but cleanup_complete=false with USD/Fabric base and session spec retained. Bootstrap drain_timeout; supervisor FAIL18:08:37Z, run/lease retained. Writer66/66 closed without error and both scientific log hashes preserved. Exact Kit31152/run a1cf20d924b65f5eb917bca0383abdae still present at18:10:30Z, reserved listeners absent; root requested normal researcher window close. No forced cleanup or further launch. Failure classification recommendation UNKNOWN; no frontend connection defect established. Fresh EXE smoke and all browser connection/reconnect/media acceptance NOT_EXECUTED. Researcher's subsequent connection-only scope direction does not change this historical r2 FAIL; root owns separate routing. Evidence: `docs/qa/evidence/TASK-0036/qa_cycle_5/report.md`, `verdict.json`, native qualification receipts and cleanup identity. Prior cycles remain preserved.

### QA cycle6 / researcher-authorized connection-only scope (2026-10-15)

**CONNECTION-FOCUSED PASS.** Independent r3 all29 gate and candidate identity passed; fresh four checks658 Python tests (participant regressions included), gateway17 JS tests,12 QA contracts and supplemental controlled overlapping-Connect test passed. One source-composed unchanged GUI/native fixture with normal human enrollment demonstrated initial actual stream, two control-loss recoveries, repeated/pending Connect handling, two genuine native media losses with public restore20updates/render/healthy owner/exactPID49100 witnesses and actual fresh browser stream after each, accurate channel-separated status/no stale loss, no autoSTART, one live session and approximately1Hz polling, single input event pair and no duplicate mutation. Explicit PC select/prepare/START moved ego/traffic during lost and recovered control with media live; RESET/ABORT were bounded cleanup only. Natural240-request live renewal NOT_EXECUTED under approved unchanged-impact assessment; fresh deterministic renewal/stale/uncertainty coverage passed. First supplemental QA-only test failed parsing before product assertions; root-approved separate brace-only copy passed its first actual execution, original failure preserved. Normal operatorStop observed Kit24520 exit0/GUI close/run lease listeners absent; no broad shutdown validation claim.1749/1749 writer jobs closed, scientific and candidate hashes preserved. No connection failure or extra native launch. Physical Quest acceptance remains researcher-only. QA5 and excluded warning/shutdown defect remain preserved. Full evidence/report: `docs/qa/evidence/TASK-0036/qa_cycle_6/report.md` and `verdict.json`. Root owns final routing/release.

## 11. Orchestrator routing decision

**Route:** Additional cycle4 approved design -> Implementation -> authenticated r2 gate -> independent QA5
**QA-triggered repair/retry cycles used:** 5 total (3 automatic + 2 separately researcher-authorized additional cycles)
**Retry circuit breaker:** CLOSED after connection-focused QA6 PASS; authorized work finished, no additional cycle or repair authorized
Initial failure is not a repair. Count each routed rework once; preserve evidence.
After third failed repair set HUMAN_REVIEW_REQUIRED and stop automatic delegation.

Cycle 1 FAIL is preserved in qa_cycle_1/report.md. Native capture and input tools
stalled; bounded_normal_stop failed. No production defect is inferred. Exact owned
native cleanup completed, then root terminated the two verified leftover GUI
processes after confirming no native process, lease or reserved listeners remained.

Retry 1 dispatch: unchanged candidate, frozen anchor/requirements and all 29
obligations independently supplied again. Root gate
orchestrator/pre_qa_retry1_verified_environment.json is PRE_QA_READY. An earlier
default-sandbox gate attempt stalled and was terminated with its exact child
processes; orchestrator/retry1-sandbox-stall.json preserves that environment issue.
Use the already validated Task8 private test-temp environment for checks.

Authorized environment-only retry strategy: existing launcher bounded QA timer
through DemoWindow.stop, native public StudyService/PlatformRuntime smoke probes,
and host-managed browser DOM/screenshots for actual media feature tests only after
smoke PASS. No further native snapshot/input calls, production/profile/auth changes,
or acceptance weakening. UI Stop remains NOT_EXECUTED, never relabeled as executed.
Browser auth must follow normal trusted enrollment; stop for root if user action is
required. Retry 1 was counted once at this specialist dispatch; its downstream
cycle 2 result is FAIL because required authenticated media tests were NOT_EXECUTED.

Retry 1 harness clarification: after exact rebuilt EXE smoke, QA may compose the
unchanged DemoWindow and DemoController in a QA-only source runner. A factory
adapter may supply only the existing popen injection seam to append the native QA
observer/probe through --exec. Verify launcher/controller/bootstrap hashes; retain
normal enrollment, Reveal UI, timer and shutdown. This is source-composed runtime
evidence, explicitly distinct from the exact-EXE lifecycle smoke, not a production
repair or participant UI change. Researcher enters proof through normal browser
enrollment if needed; QA must not import external secrets into the browser.

Final routing: classify cycle 2 as ENVIRONMENT_ERROR, specifically a missing human
enrollment dependency. Both native smoke components and fresh offline checks
passed; authenticated browser/media acceptance did not execute. No production
defect is inferred and no acceptance requirement is waived. A further unattended
retry would repeat the same blocker, so no retry 2 is dispatched. Counter remains
1/3 and circuit OPEN. Resume when the researcher is available to enter the fresh
launcher proof directly into the normal trusted browser enrollment page. Do not
reuse the stopped run's proof or treat its preserved tab as an active session.

Root independently confirmed final native process/run/lease/listener cleanup.
orchestrator/preservation_post_runtime.json verifies all 13,541 protected tracked
files unchanged. Rebuilt EXE/ZIP hashes still match implementation/candidate-build.json.
Accepted Task8 manifests preserve all prior bytes except the authorized status
replacement, with acceptance appended (orchestrator/accepted-manifest-preservation.json).
Unrelated initial work remains untouched. No Task9 commit, push, merge, or tag was
performed because the researcher's successful-QA condition has not been met.

### Retry 2 dispatch - 2026-10-15

Researcher returned and explicitly requested: "restart the qa again. i am back".
This resolves the prior availability blocker and authorizes a fresh bounded normal
enrollment run. No source or acceptance change is proposed. Root's frozen gate
orchestrator/pre_qa_retry2_20261015.json passed all 29 obligations; preservation
audit preservation_retry2_20261015.json passed all 13,541 protected tracked files.
Independent QA must authenticate the unchanged anchor with root-supplied expected
digest, inspect current candidate/dependency/environment identity, and independently
determine checkpoint reuse eligibility. Reused checks must say PASS_REUSED, never
newly executed PASS; unknown eligibility requires the applicable fresh checks.
Continue required unexecuted browser/native media acceptance, with an immediate
researcher enrollment handoff when the normal trusted page is ready. Preserve all
earlier failures and the existing 600-second GUI timer and 900-second credential
configuration. No native UI helper calls, external secret/cookie import, production
repair, profile/trust/security change or requirement weakening. Existing authorized
source-composed GUI/native QA-only observer remains allowed. Counter increments
once at this dispatch to 2/3; cycle 3 outcome pending.

### Final retry 3 dispatch - 2026-10-15

Root classifies cycle 3 as TEST_ERROR: the positive reentry assertion ran while
the QA fixture still held the native XR profile disabled. No production defect
is established. Root gate `orchestrator/pre_qa_retry3_20261015.json` is
PRE_QA_READY for all 29 frozen obligations. This dispatch consumes the final
retry once, including fixture correction and subsequent independent QA cycle 4.
Any cycle 4 FAIL sets HUMAN_REVIEW_REQUIRED and stops automatic delegation.

QA may create new cycle-4 evidence/harness files only; preserve all prior evidence
and candidate bytes. First submit the corrected finite action harness for root
review before launching. Restore each deliberate media loss through the existing
public `XRCore.request_enable_profile('vr')` and require actual `is_xr_enabled()`,
bounded native updates/render/listener readiness, and healthy unchanged media
owner before positive reentry. `profile_owned=true` alone is not readiness.
Do not mutate private media ownership, profile, credentials, trust, or native code.
A reversible native recovery preflight must precede the user-timed browser run.

For actual warning/audio/completion use the unchanged previously approved
VALIDATION diagnostic fixture
`docs/qa/evidence/TASK-0028/owner_override_5_20261004/qa/early_tor_1/early_tor_fixture.json`,
SHA256 `4995f0847781c07cb4df471c636c973df63aba05ba09ada45dc8aa5ae3fd93a2`,
and unchanged `conditions/fixed_visual_audio.json`. Authenticate its bytes and
preflight public service usage. No scenario/condition or scientific change.

Explicitly verify the researcher's Connect clarification: normal Connect after
control loss, repeated/pending clicks without duplicate pollers or commands,
native producer restored then Connect + Enter XR, repeated loss/reentry, retired
callbacks/stale feedback, and no automatic trial START. Preserve uncertainty
latches; reconnect must never retry a trial mutation. Exercise planned control
renewal using its existing timing. Separate bounded fixtures are allowed within
this cycle only after clean normal completion, with each existing 600-second GUI
and 900-second credential bound and fresh human enrollment. Stop at the first
failed required assertion. Synthetic IWER evidence must remain distinct from
physical Quest/manual acceptance. Independently authenticate reuse eligibility;
reused checks must be labeled PASS_REUSED. No requirement is waived.

Root reviewed cycle-4 `native_feature.py`, `preflight.py`, and `feature_gui.py`
before launch. Approved the finite public recovery preflight and, only after its
PASS, the authenticated browser fixture. Each restore requires a separate exact
Kit-owned port49100 listener witness before browser reentry. Natural renewal is
observed while EMPTY before PC mutations. No additional repair count is consumed
by this review; retry3 remains the final dispatched cycle.

### Final retry outcome and circuit breaker

Cycle 4 is FAIL. The native-only preflight passed one deliberate media disable /
public restore and its exact owned-listener check. The immutable early-TOR trial
reached COMPLETE and finalized both scientific outputs; native warning visibility
and successful audio backend execution were observed. The first COMPLETE sample
still had timeline=true. The QA observer then synchronously wrote 338 detailed
snapshots (2,231,234 bytes) before asserting timeline stopped. During that write,
the launcher detected a stale heartbeat and initiated normal stop. The later
assertion failed, and native shutdown reached drain_timeout with retained journal
and server references. No frontend defect is established. Root classification is
UNKNOWN with a QA timing confound; a deferred timeline transition / test assertion
error is possible, not proven. No production or scientific repair is authorized
by this finding, and no further specialist investigation is dispatched after the
third unsuccessful retry.

Researcher normally closed the owned Kit window after automatic stop failed.
Root independently verified PID32200 absent, all reserved listeners absent, and
the original scene unchanged. Retained run/lease and quarantine evidence were
not deleted or force-cleared; no forced process termination occurred.
`orchestrator/final_human_close_20261015.json` records this separate cleanup
observation without converting automatic shutdown to PASS.
`orchestrator/preservation_final_retry3_20261015.json` verifies all 13,541 protected
tracked files unchanged. Earlier QA history and candidate artifacts are retained.
No browser fixture launched in cycle4; repeated media reentry, pending/repeated
normal Connect behavior and natural control renewal remain unverified in runtime.
The circuit is TRIPPED, counter3/3; explicit researcher direction is required for
any further repair/retry. No Task9 commit/push or release acceptance handoff.

### Researcher-authorized additional cycle - 2026-10-15

Researcher explicitly directed: "i approve one more repair and qa cycle. fix the
test timing and shutdown issues, then verify connect and repeated reconnect work.
stop for manual acceptance after qa passes."

This authorizes exactly one additional routed repair chain and downstream QA
cycle5, not a reset of the prior three failures or an unlimited retry allowance.
Count increments once at Research dispatch to four total; Research -> approved
Implementation -> Pre-QA -> independent QA are one cycle. Prior evidence remains
immutable. A further QA FAIL trips the breaker again and requires human review.

Route the investigation-required UNKNOWN to Research read-only: explain the
same-update COMPLETE/timeline observation, synchronous QA evidence write and
heartbeat freshness, and retained journal/server shutdown drain. Propose a
bounded correction preserving production stop/ownership checks, timing limits,
auth and scientific behavior. Do not merely increase timeouts or waive failure
assertions. Any supported production repair must be scoped and approved by root,
implemented by Implementation, covered by focused tests, and frozen into an
updated authenticated readiness obligation if necessary. QA harness repairs
must preserve a true completion assertion after bounded settling and avoid
blocking the native update loop. Existing retained run/lease must pass the
unchanged supported dead-owner recovery path, never manual deletion/bypass.

The downstream acceptance includes clean owned shutdown, normal Connect after
loss, repeated/pending clicks, repeated native-media loss/restore followed by
Connect + Enter XR, no stale status/duplicate resources/automatic START, natural
control renewal, and all original simulation-only XR requirements. If QA passes,
finish authorized scoped documentation/artifact/commit/push work and stop for
manual acceptance; no merge or validated release tag.

Root approves `research/repair4-design.md` for diagnostic-first investigation.
The immediate same-frame timeline assertion is API_ASSUMPTION_ERROR under the
documented Kit frame-integrity contract; retain the first observation and assert
fresh settled state after bounded updates. QA's synchronous 2.2MB evidence write
is a supported starvation path. Use bounded primitive telemetry and one off-thread
writer, and revoke QA lifecycle commands once original launcher stop begins.
The participant-retirement failure remains UNKNOWN: retained gateway journal /
server references already satisfy their drain predicate and must not be cleared.

Before final independent QA, Research may prepare exactly one root-reviewed
diagnostic-only scratch run under `research/repair4_probe` to read existing
ownership/WarningView completion and owned namespace facts. No production edits,
cleanup wrapping, forced GC, namespace removal, profile/auth change, or acceptance
claim is permitted. Root's `pre_qa_repair4_diagnostic_admission.json` passed all29
unchanged obligations. Require offline probe contracts and root source review
before launch. This is diagnosis within the one approved repair chain, not an
additional QA acceptance cycle or an allowance to retry a failed QA verdict.
If it identifies a production defect, root must approve the exact repair and
freeze any required additive r2 obligations before Implementation. Original gate,
data, prior failures and accepted Task8 behavior remain protected.

Root reviewed the six probe files, independently verified their hashes against
`research/repair4_probe/source-receipt.json`, and verified the log hash for all10
offline contracts passing in the established normal-host/private-TEMP environment.
The restricted-environment attempt stalled before test bodies and is preserved.
One native diagnostic launch is authorized by the read-only external
`task36-repair4-diagnostic-approval.json` (current visualization directory), byte
SHA256 `746fed8b48af3cbda9b05f7fe028185e666fc55c8ff480ca4b79f1d3578fc33e`.
Source changes or another launch are not authorized by that receipt. No QA PASS
may be inferred from this diagnostic; final independent QA remains required.

Researcher clarified that diagnostics by Research are acceptable while preparing
a design proposal; acceptance testing remains the independent QA role. The sole
probe completed diagnosis, not QA: first COMPLETE had timeline=true, one fresh
update later timeline=false; native media and gateway shutdown succeeded, but
WarningView final namespace verification quarantined the owner. The census found
one untyped base with absent system child in both backends; its five drawable
attribute checks do not prove absence of every property. Researcher normally
closed diagnostic Kit32168; root verified process/listeners absent in
`orchestrator/repair4_diagnostic_human_close.json`. Retained evidence stays intact.

Root APPROVES the final supported design in `research/repair4-design.md`: production
scope is only `app_exts/llmpda.xr.participant/llmpda_xr_participant/warning_view.py`.
Add the nine specified focused warning-view/composition tests. Discharge public
release operations once; release vendor references, preserve exact claim and
observation facts, and after the existing barrier remove only an exhaustively
verified inert, exclusively owned session/Fabric root. Inspect all children,
properties/relationships, metadata and layer contributions; no prefix-only
ownership. Use supported public APIs with explicit no-prefetch Fabric reads.
Require actual absence in both backends before owner retirement. Unknown/foreign/
partial-failure cases retain quarantine. No bootstrap, gateway, media, scientific,
condition, scenario, trust, profile or saved-scene edits. No timeout widening.

Frozen r2 contains40 required obligations. All original obligations remain except
XR9-011's whole-app_exts prohibition is explicitly revised to a root-owned,
hash-pinned exact inventory/preservation check exempting only warning_view.py.
All other native files match the authenticated accepted Task8 baseline. Original
r1 anchor/manifest are preserved. New read-only anchor `task36-r2-anchor.json` has
independently supplied canonical SHA256
`1fa85e9190575dcc55f868490f8ee3e1694ac3082ed4c5bbca698660312d63fe`;
freeze receipt is `orchestrator/repair4-r2-freeze.json`. Implementation may not
edit admission files/anchors or derive the expected digest from candidate state.
This handoff remains the same additional cycle; no retry count increment.

Implementation's original model returned capacity errors twice before starting
the repair. Researcher explicitly approved replacement with GPT-6.1 Sol, then
specified High reasoning for Implementation. Root interrupted the briefly
started default-effort replacement and dispatched `implementation_repair4_high`
with model `gpt-6.1-sol`, reasoning `high`, same approved scope. These service /
worker-setting events are not extra repair or QA cycles. Root-owned r2 gate runner
is `orchestrator/run_pre_qa_r2.py`; it authenticates the external digest and pinned
scope-admission code before evaluating all40 obligations.

## 12. Researcher handoff

### Researcher scope correction and connection-only QA6 authorization

Researcher: "keep focus on xr to omniverse connection issue. other ominiverse
issue are out of scope for this task". After root explained that the approved
extra cycle ended before reconnect testing and asked about one connection-focused
cycle with the recorded shutdown defect outside scope, researcher explicitly
answered: "Yes—connection-focused QA only".

QA5 remains FAIL: fresh completion timing passed, actual native warning/audio and
logger finalization were observed, but the warning namespace/owner remained
quarantined at normal shutdown. Browser repeated reconnect was NOT_EXECUTED.
Preserve all QA5/repair4 evidence; do not reinterpret this failure as PASS.

Root narrows the candidate to the original Task9 connection/presentation change.
Implementation must preserve the shutdown experiment separately, then restore
warning_view.py, test_xr_warning_view.py and test_xr_interface_composition.py
exactly from implementation/repair4/before/, whose recorded hashes predate the
shutdown experiment and retain the original Task9 composition hash overrides.
No new shutdown repair, scientific change or further native diagnostic is allowed.
Implementation remains GPT-6.1 Sol / High. Run appropriate checks and refresh
artifact identities after exact restoration; root owns admission.

Frozen r3 restores all29 original connection/presentation/preservation obligations
and full native immutability, removing only obligations for the now-excluded
shutdown experiment. Both earlier anchors and failed receipts remain preserved.
External task36-r3-anchor.json expected canonical SHA256 supplied by root:
`b58a6b709828508e9730d9fcef02a5e38075d5e4079b07d7c663ae20f0e9b121`.
Root runner run_pre_qa_r3.py SHA256:
`12ee5c2ef98ba0c540802664a48a3f5b8c920a832441f1b8f00b399f5cd3c8fb`.

QA6 must test live XR/control state separation, normal/pending/repeated Connect,
loss/restoration with repeated explicit Enter XR, stale state/callback rejection,
single indicator/no immersive menu, no automatic START, and independent PC
select/prepare/START/motion. Ordinary launcher startup/enrollment/security and
source preservation remain required. Record shutdown as the explicit excluded
known issue, observe normal cleanup and request human close if retained; never
force cleanup or claim whole-runtime shutdown PASS. No broad warning/scientific
regression experiment may block reaching connection acceptance in this scope.
One connection-focused QA verdict consumes this authorization; no automatic
retry follows a failure. Manual acceptance remains required after scoped QA PASS.

Root verified exact restoration and all13,541 protected files unchanged. The r3
gate returned PRE_QA_READY/all29 in
orchestrator/pre_qa_r3_connection_candidate.json. Independent QA6 is admitted by
orchestrator/qa6-connection-handoff.md under the explicit connection-only scope.

Researcher further clarified that the no-menu XR presentation already works and
reconnect reliability is the main remaining goal. Researcher also instructed:
if this QA fails, preserve causal evidence and report a proposed repair/research
plan specifically for reconnectivity; do not start an additional cycle.
Root reviewed six QA6 fixture files and final12 harness contracts after fresh
independent all29/658-test validation. One connection fixture is authorized by
external task36-qa6-connection-approval.json, byte SHA256
`e83bda36221b24dda848da796abf43cf7169b19402174416d4dafa8b273c8bf3`.
No standalone shutdown experiment is part of this fixture. Any required connection
failure ends execution and returns evidence plus a proposed plan only.

Root's first r2 execution returned PRE_QA_NOT_READY for XR9-011 and XR9-040
because the generic discovery adapter only accepts tests/ paths, whereas these
two frozen checks reside in evidence directories. All other 38 obligations
passed. Root preserved that receipt and the original runner, then wired the
existing test_runner seam to execute exactly those two frozen discovery targets
with bounded subprocesses, successful exit status and exact nonzero test counts
(1 and 10). All other targets still use the unchanged default runner. Anchor,
tuple, obligations, production and tests remain unchanged. This admission wiring
correction is not a QA failure or another repair cycle. Corrected root runner
SHA256: bcc74e15987dd490afc07ad05b27d16cca120e43ce524ed7b3cd2e0efdcb532b.

Corrected execution `orchestrator/pre_qa_r2_adapter_corrected.json` returned
PRE_QA_READY: all40 required obligations passed with authenticated unchanged r2
authority. Root admits independent QA cycle5 under the one additional authorized
chain, using `orchestrator/qa5-handoff.md`; no extra retry allowance is created.

Independent QA authenticated all40 obligations and passed fresh repository checks
(667 Python tests), gateway checks and final12 QA fixture contracts. Root reviewed
the six-file native qualification source/plan and verified exact hashes plus the
final contract log. One native qualification launch is admitted by read-only
external `task36-qa5-native-approval.json`, byte SHA256
`d8445553d03b0b4c361ed9e82bcdb702a5af167b07323eccaed28195da30e18c`.
Earlier10-contract offline log remains preserved beside the final12-contract log.
The qualification must prove actual namespace/owner retirement and normal process,
run, lease and listener cleanup before later browser/reconnect fixtures.

**Ready for researcher:** YES, for the expressly narrowed connection-only scope.
Independent QA6 issued CONNECTION-FOCUSED PASS. Two actual media loss/reentry
cycles, repeated control loss/reconnect, pending-connect success/failure/recovery,
accurate separate status, one connection/poller, PC-authoritative movement and no
automatic trial commands passed. Runtime used Chrome/IWER with real Omniverse
streaming; physical Quest manual acceptance remains pending. All658 Python tests,
four normal checks, focused JS/gateway and QA fixture checks passed. Root verified
all13,541 protected files unchanged. The excluded shutdown experiment and every
earlier FAIL are preserved; no native shutdown production repair remains.

Candidate: dist/xr-demo/LLM-PDA-XR-Demo.exe, SHA256
`47662b1a5e824546ef88c68b26de7ddb867e6c8efa35ed6c04d1ff2d6029981e`.
Installed accepted Task8 EXE remains unchanged. QA6 did not launch this exact
rebuilt EXE, run physical Quest, or perform natural240-request live renewal;
unchanged launcher/native code and deterministic renewal were checked. Final
normal cleanup happened to pass in QA6 but does not resolve the separate prior
shutdown defect. See qa_cycle_6/report.md and orchestrator/final-handoff.md.

Manual acceptance: launch the candidate, enroll Quest normally, Connect and Enter
XR; confirm simulation plus small status indicator. Select/prepare/START on PC.
After connection loss, use normal Connect and explicit Enter XR as needed; repeat
and confirm fresh stream/status with no automatic trial restart. Researcher must
accept or reject Task9 explicitly. No merge or validated release tag before that.

## 13. Researcher decision

USER_ACCEPTED on 2026-10-15. Researcher explicitly stated: "Yes, push commit a175e3c including the QA evidence to dhru4/LLM-PDA-Simulator on codex/xr-task-09-simulation-only-xr. i also manually accept this task".

Acceptance applies to the approved connection-only Task9 scope and candidate a175e3c5e2917c5431fb39b5d32746c6e54b6801. The exact commit was pushed to the authorized origin/branch before this acceptance record. Earlier pending statements are preserved as chronological handoff history. This decision does not add physical Quest test evidence or broaden QA6 coverage; recorded limitations and the excluded Omniverse shutdown issue remain documented. No additional repair or QA cycle was started. Task8 acceptance remains unchanged. No merge or release tag was requested.
