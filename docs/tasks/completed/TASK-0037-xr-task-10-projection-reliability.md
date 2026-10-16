# TASK-0037 - XR Task 10 projection and reconnect reliability

**Status:** USER_ACCEPTED
**Created:** 2026-10-15
**Owner:** Orchestrator
**Baseline version:** v0.8.0 scientific baseline; accepted Task9 at 71136991f7b30c70162c1819bf1faf988a3ecc78
**Branch:** codex/xr-task-10-projection-reliability

## 1. Researcher request

Task 9 is complete and accepted. Preserve all Task9 evidence, EXE work and architecture.
Create codex/xr-task-10-projection-reliability. Scope ONLY Quest/WebXR -> CloudXR ->
rendered-view projection. Inspect actual causes before edits: WebXR/CloudXR/WebGL
lifecycle, page/visibility/session events, cleanup, generations, stale callbacks,
timers/pollers and status. Make smallest supported corrections for fresh Connect ->
Enter XR -> stereo -> loss -> Exit XR -> Reconnect -> Enter XR -> fresh projection.
Only one owned XR/media session; retire listeners/frames/timers/media exactly once;
stale callbacks cannot affect replacements. Distinguish media loss from simulator
failure. Add Exit XR while active and Reconnect after projection/session loss to
existing webpage. Exit releases XR/media and returns to webpage; Reconnect uses
existing authenticated connection/Enter XR flow. Neither automatically STARTs,
RESETs, ABORTs or otherwise changes simulator lifecycle. No simulator/physics/
scenario changes. Prioritize focused checks and real Quest2 where available;
exercise stable projection, exit/reentry, loss/status, two reconnects, no duplicates,
and independent PC simulation. Do not rerun unrelated simulator/physics tests unless
directly invalidated. Investigation -> focused fix -> focused validation -> frozen
Pre-QA -> independent QA; maximum3 implementation-defect repair cycles. If PASS,
report cause/fixes/Quest and reconnect results, necessary docs, commit/push, stop
for manual acceptance. No release tag.

### Researcher scope addition - 2026-10-15

"there is also a bug which stops me from closing the exe sometime. add that in scope for this task"

This explicitly adds intermittent EXE close/shutdown reliability. Investigate actual
current shutdown cause, including preserved Task9 excluded-shutdown failures, before
approving a focused fix. No permission to force-kill, bypass ownership/quarantine,
delete data, or change simulator/physics/scenarios. Task9 evidence and its prior
narrow PASS remain unchanged. Independent QA must now exercise affected close and
resource-retirement behavior as well as projection recovery. Scope/Pre-QA will be
frozen after both Research reports; no implementation has started.

Further researcher clarification: "the exe shutdown isse happened becasue i might
have closed omnivrese firstbefore pressing stop in exe". Prioritize child-first
normal Omniverse close then EXE Stop/window-close. This is a tentative reproduction
clue, not proof of the root cause. Investigate launcher reconciliation before
considering any broader native warning-namespace repair.

## 2. Purpose / user value

Recover projected view without page refresh, Omniverse restart, or trial mutation.

## 3. Classification and scope

**task_class:** `CLASS_B`
**classification_rationale:** Existing projection lifecycle bug with technical uncertainty; standard investigation and independent QA.
**allow_list_pattern_id:** N/A
**allow_list_pattern_version:** N/A
**affected_domains:** Participant browser XR/media projection ownership and recovery controls; researcher-added EXE close/owned shutdown reliability.
**protected_domains:** All scientific/native simulator code, physics/scenarios/USD, protocol/auth, vendor pins, EXE/launcher architecture except minimum approved close correction, prior evidence, governance.
**expected_file_scope:** clients/xr_participant app/media/index/copy and focused tests; narrow relevant docs; TASK-0037 manifest/evidence. Final exact scope follows projection and shutdown research; possible launcher/native owned-release files require explicit root design approval.
**known_pattern_reused:** None

### In scope

- Participant projection ownership/setup/loss/reentry and the two recovery controls.
- EXE cleanup recovery after the owned Omniverse child has exited, under the added request.
- Focused regression, real native/browser projection QA, child-first close QA, candidate EXE rebuild if launcher changes.

### Out of scope

- Simulator/physics/scenario, trial command semantics, participant scientific wording.
- Broad native warning namespace/shutdown redesign, prior failed repairs or vendor upgrades.
- Automatic XR/trial restart, authentication bypass, force-kill or stale-lease deletion.

## 4. Protected baseline behavior

Preserve Task9 code outside approved paths, evidence, installed accepted EXE, all
scientific/native/source-scene/transport/security semantics. Preserve the exact
prior dist candidate and receipt before rebuilding Task10. New evidence never
rewrites earlier records. Root snapshot captures13920 tracked and additional
artifact hashes plus the complete pre-existing status; external read-only copy is
pinned by byteSHA80d533fe60650e8df47ef167c7ac6fed01371c956ee0a02bfa219e1f0fff7f92.
Existing dirty .gitignore and untracked earlier work are not task changes.

## 5. Researcher-controlled decisions

Exit XR and Reconnect wording/actions explicitly authorized. No other scientific or participant wording changes authorized. Direct task instruction narrows validation to projection; unrelated simulator/physics checks are preserved, not rerun unless invalidated. Researcher clarification: they personally observed the failures during manual Quest2 testing, do not recall the exact symptom, and Quest2 is unavailable for independent QA. Browser-skill diagnosis/QA is explicitly authorized. Original physical failure trigger remains UNKNOWN until causal evidence supports it. Emulation never claimed physical Quest evidence.

## 6. Acceptance criteria

Use objective, observable criteria whenever possible.

- [ ] AC-1 Root cause supported by production traces/reproductions before changes.
- [ ] AC-2 Existing authenticated Connect and Enter XR establish fresh projection.
- [ ] AC-3 Exit XR cleans owned resources once and permits reentry without trial actions.
- [ ] AC-4 Media/session loss accurately shown, independent of simulator/control state.
- [ ] AC-5 Explicit Reconnect recovers twice without refresh/restart/duplicates or stale effects.
- [ ] AC-6 Stale callbacks, pending setup/cleanup, GL/session/page loss are covered.
- [ ] AC-7 PC simulation lifecycle independent; protected code/evidence/artifacts preserved.
- [ ] AC-9 EXE Stop/window-close succeeds for diagnosed affected states, safely retires owned resources and preserves data; no forced termination or swallowed ownership failures.
- [ ] AC-8 Focused checks, frozen Pre-QA and independent live projection QA pass; actual Quest availability/results disclosed.

### Frozen Pre-QA obligations

**pre_qa_schema:** `llm_pda_pre_qa_v1`
**pre_qa_obligations_frozen:** YES
**pre_qa_freeze_authority:** Orchestrator under researcher-xr10-and-child-first-close-20261015
**pre_qa_task_revision:** `TASK-0037-r1`
**pre_qa_source_commit:** `71136991f7b30c70162c1819bf1faf988a3ecc78`
**pre_qa_researcher_approval_reference:** `researcher-xr10-and-child-first-close-20261015`
**pre_qa_obligation_digest:** `f008dfc84bdd07012d50f19ee4f6aa223ddd6da381a8d31cd775319d349e7de7`

Approved read-only anchor: `C:/Users/Dhru/.codex/visualizations/2026/10/16/01a142eb-7cbe-7f81-9c14-0584068b2811/task37-r1-anchor.json`.
Expected canonical SHA256 supplied independently by root: `97acfdb8a10f2de4f605e6b819b9b4bff2727577a749fb8a44cc50013ac5cb76`.
Root-owned admission checks exact changed-path scope, baseline dirty files,
preexisting native files, and preserved Task9 candidate artifacts. It never derives
expected authority from candidate content. Implementation may not edit admission
files, external anchors, expected digests, or weaken obligations.

```json
{
  "schema": "llm_pda_pre_qa_v1",
  "task_id": "TASK-0037",
  "obligations": [
    {
      "requirement_id": "XR10-001",
      "verification_type": "test_passes",
      "target": "discover:tests/test_xr_projection_reliability.py",
      "required": true
    },
    {
      "requirement_id": "XR10-002",
      "verification_type": "test_passes",
      "target": "discover:tests/test_xr_demo_close_recovery.py",
      "required": true
    },
    {
      "requirement_id": "XR10-003",
      "verification_type": "test_passes",
      "target": "discover:tests/test_xr_demo_launcher.py",
      "required": true
    },
    {
      "requirement_id": "XR10-004",
      "verification_type": "test_passes",
      "target": "discover:tests/test_xr_demo_packaging.py",
      "required": true
    },
    {
      "requirement_id": "XR10-005",
      "verification_type": "test_passes",
      "target": "discover:tests/test_xr_interface_web_host.py",
      "required": true
    },
    {
      "requirement_id": "XR10-006",
      "verification_type": "test_exists",
      "target": "tests/test_xr_projection_reliability.py#test_projection_reliability_js",
      "required": true
    },
    {
      "requirement_id": "XR10-007",
      "verification_type": "test_exists",
      "target": "tests/test_xr_projection_reliability.py#test_existing_participant_js_regressions",
      "required": true
    },
    {
      "requirement_id": "XR10-008",
      "verification_type": "test_exists",
      "target": "tests/test_xr_demo_close_recovery.py#test_retained_timeout_then_owned_child_exit_reconciles_same_controller",
      "required": true
    },
    {
      "requirement_id": "XR10-009",
      "verification_type": "test_exists",
      "target": "tests/test_xr_demo_close_recovery.py#test_live_or_unknown_child_retains_owner_and_never_deletes_or_closes",
      "required": true
    },
    {
      "requirement_id": "XR10-010",
      "verification_type": "test_exists",
      "target": "tests/test_xr_demo_close_recovery.py#test_partial_file_cleanup_or_changed_lease_is_not_retry_eligible",
      "required": true
    },
    {
      "requirement_id": "XR10-011",
      "verification_type": "test_exists",
      "target": "tests/test_xr_demo_close_recovery.py#test_recovery_preserves_unknown_files_prior_runs_and_participant_data",
      "required": true
    },
    {
      "requirement_id": "XR10-012",
      "verification_type": "file_exists",
      "target": "clients/xr_participant/tests/projection_reliability.test.mjs",
      "required": true
    },
    {
      "requirement_id": "XR10-013",
      "verification_type": "file_exists",
      "target": "docs/qa/evidence/TASK-0037/research/projection-design.md",
      "required": true
    },
    {
      "requirement_id": "XR10-014",
      "verification_type": "file_exists",
      "target": "docs/qa/evidence/TASK-0037/research/shutdown-design.md",
      "required": true
    },
    {
      "requirement_id": "XR10-015",
      "verification_type": "path_unchanged",
      "target": "task37_protected_inventory",
      "required": true,
      "reference": "71136991f7b30c70162c1819bf1faf988a3ecc78"
    }
  ]
}
```

## 7. Research / Solution Design

**Research Agent status:** PENDING

### Current implementation relevant to task

...

### Recommended solution

...

### Alternatives considered

...

### Affected modules/files

...

### Technical sources / API assumptions

- ...

### Risks and assumptions

- ...

### Required automated tests

- ...

### Required Omniverse/runtime tests

- ...

### Edge cases

- ...

### Research handoff

`PENDING | RECOMMEND_DESIGN_REVIEW | BLOCKED_NEEDS_RESEARCHER_DECISION | BLOCKED_TECHNICAL_UNCERTAINTY`

### Projection research completed â€” 2026-10-15

Projection Research status: `RECOMMEND_DESIGN_REVIEW`.

Current-production probes reproduced compatibility-phase context loss aborting entry,
entry before old session.end retirement, natural XR end lacking page recovery notification,
and legacy EXIT being inactive inside XR. Original Quest2 incident trigger remains UNKNOWN.
The proof uses production imports and public API doubles, not native or hardware evidence.

Recommended minimal projection design: per-attempt pending/retirement ownership barrier;
compatibility-phase-specific context loss handling; terminal end/loss page notification;
media-only Exit XR; explicit Reconnect -> Enter XR through unchanged authenticated control;
current-state-derived nav gating and page-lifetime checks around pending awaits. No automatic
trial action, speculative visibility timeout, auth/vendor/native/physics change. Preserve
single poller and independent control/media states. Exact projection scope is app.js,
media.js, index.html, copy.js, focused participant JS tests and relevant interface docs.

Proposed frozen test wrapper: `tests/test_xr_projection_reliability.py`, class
`ProjectionReliabilityTests`, methods `test_projection_reliability_js` and
`test_existing_participant_js_regressions`; new behavioral JS suite
`clients/xr_participant/tests/projection_reliability.test.mjs`. Exact proposed case
names are in the detailed design. Preserve prior regression assertions unless a
narrow approved ownership/notification change supersedes them.

Detailed solution, rejected alternatives, sequence, primary versioned API sources, risks,
focused tests and Task9-based native/browser QA plan:
`docs/qa/evidence/TASK-0037/research/projection-design.md`.
Executed research proof:
`docs/qa/evidence/TASK-0037/research/projection-probes.mjs` and `projection-probes.json`.
No production change, native launch, browser run or QA verdict by Projection Research.
Separate EXE shutdown research is pending; this projection recommendation does not approve
or reinterpret Task9 excluded shutdown behavior.

### EXE close research

Research recommends the bounded design in
`docs/qa/evidence/TASK-0037/research/shutdown-design.md`.
Production-import probes establish that ordinary child-first zero/nonzero exit
already calls cleanup, but a dead worker with a retained lease never reconciles
after its exact child subsequently exits. Three Close calls leave the same
controller/window/lease and call cleanup zero times. The fix is limited to
explicit, serialized retry of a proven predeletion resource-drain failure after
the exact owned child exits. Live/unknown child, changed lease, partial deletion
and ambiguous ownership remain blocked. No native warning repair is approved.
Native reproduction of the researcher's tentative sequence remains for QA.

## 8. Orchestrator design decision

**Decision:** APPROVED
**Approved design revision:** TASK-0037-r1
**Acceptance criteria frozen:** YES

Approve research/projection-design.md and research/shutdown-design.md, whose
production-import probes demonstrate actionable defects without claiming the
unrecorded Quest incident's cause. Projection production scope: app.js, media.js,
index.html, copy.js under clients/xr_participant. Shutdown production scope:
tools/xr_demo_launcher.py and tools/xr_demo_runtime.py only. Existing architecture,
all native app_exts/scientific/scene/vendor/auth/protocol code remain unchanged.

Required focused implementation and QA checks are new projection and close suites,
all existing participant JS suites, existing launcher/packaging/web-host suites,
project validation, dependency verification, and unchanged build entrypoints.
User explicitly prohibits unrelated simulator/physics reruns: preserve their
previous PASS evidence/source, label not rerun, do not claim fresh execution.
Extension ZIP is unchanged; candidate EXE must be rebuilt because launcher changes,
with Task9 artifact backups already preserved. No installed EXE replacement.

Independent QA follows Pre-QA and affected tiers. Require actual browser/IWER with
native CloudXR, Exit/reentry, two loss/Reconnect/reentries, one-owner/poller checks,
media/control separation and PC-authoritative continuation with no auto commands.
Require exact rebuilt-EXE smoke and native child-first normal-close/Stop/X behavior.
Retained-timeout recovery branch needs deterministic real-controller coverage;
only claim native reproduction if it actually occurs. No timeout manufacture,
force-kill, vendor patch, native warning repair or quarantine bypass. Existing
native shutdown failure is not silently accepted; if it blocks the newly scoped
child-first sequence, preserve exact failure and route diagnosis.

Researcher accepts browser QA substitute for unavailable Quest2. Final manual
acceptance remains required. At most3 implementation-defect repair cycles after
initial QA failure; environment/test errors preserve evidence and need root routing.
Root must review finite native fixture source/plan before launch.

Root implementation-review clarification (same frozen obligations): the WebXR
specification's end() algorithm rejects InvalidStateError when the session has
already ended, while UA shutdown queues the end event after device/resource
release. Handle queued natural-end versus explicit Exit/loss as an ordinary
retirement race, not a permanent unrecoverable state. Keep exact-attempt end
proof until retirement and detach its observer once; distinguish successful
local cleanup from failed SDK/panel disposal. Exact end confirmation plus clean
local cleanup may discharge an already-ended end() rejection. Generic errors,
missing proof, or actual local cleanup failure remain fail-closed. Add the focused
queued-end race case; no name-only swallowing or new timeout. Primary source:
https://immersive-web.github.io/webxr/#dom-xrsession-end (read during root review).

## 9. Implementation record

**Implementation Agent status:** READY_FOR_PRE_QA

### Files changed

- Production: clients/xr_participant/{app.js,media.js,index.html,copy.js}; tools/{xr_demo_launcher.py,xr_demo_runtime.py}.
- Existing tests: clients/xr_participant/tests/{app.test.mjs,media.test.mjs,security.test.mjs,simulation_only.test.mjs}.
- New tests: clients/xr_participant/tests/projection_reliability.test.mjs; tests/test_xr_projection_reliability.py; tests/test_xr_demo_close_recovery.py.
- Docs: docs/XR_PARTICIPANT_INTERFACE.md; docs/XR_DEMO_EXE.md. This section/status and new implementation evidence only.
- Generated candidate EXE/build receipt under dist/xr-demo. Installed EXE and simulator ZIP unchanged.

### Implementation summary

Per-attempt entry/retirement barrier, compatibility-phase context-loss handling,
current-state nav, natural-end/SDK-terminal loss notification, media-only Exit XR,
explicit authenticated Reconnect, page lifetime/BFCache guards, and preserved
control-only reconnect while media remains active. No automatic trial commands.
Root clarified queued WebXR end/InvalidStateError retirement: exact session event
plus clean local cleanup can discharge that ordinary race; generic failures remain blocked.

Same-controller EXE cleanup retry is eligible only for a pre-deletion resource
failure, after the initial worker exits and the exact child handle reports exit.
Lease/run/physical-path verification occurs under the acquisition mutex before
allowed deletion. One background worker, retained original errors, no live/unknown
owner bypass, no force-kill/native repair/relaunch or data overwrite.

### Tests added/updated

11 named projection behavior tests (including pending API work, compatibility,
queued-end race, failures, natural end, two reconnects, stale callbacks, pagehide,
BFCache, visibility, control/media separation and one poller); 12 close-recovery
tests including real controller/temp-file cleanup and responsive Tk polling.
All 62 prior JS cases remain. Only superseded retirement timing, terminal status,
separate exact-end listener accounting, authorized copy and DOM controls changed.
Exact assertion-level explanation: docs/qa/evidence/TASK-0037/implementation/handoff.md.

### Commands executed

- python -m unittest discover -s tests -p test_xr_projection_reliability.py -v: PASS, 2 Python entries /73 JS cases.
- New close-recovery suite: PASS12; unchanged launcher suite: PASS96; packaging: PASS10; web-host: PASS11.
- python tools/validate_project.py: PASS.
- python tools/fetch_xr_participant_dependencies.py --verify: PASS.
- build/xr-demo-build-env/Scripts/python.exe tools/build_xr_demo_exe.py: exit0.
- git diff --check: PASS.

Raw logs and first-write check receipts: docs/qa/evidence/TASK-0037/implementation/.
Focused1 stale Task9 packaging receipt failure is preserved; rebuilt packaging passed
focused2. Focused2 JS listener-accounting assertion was updated to verify both exact
owned listeners, then focused3 passed. No QA cycle consumed or self-QA claim.
Candidate EXE SHA256: 4b37acdc60d3e2a3a294290ca3df86ebc8bd2b6944535f14cf8a7fb8366f485e.
Unrelated simulator/physics checks and extension build NOT_RERUN per researcher scope;
prior evidence preserved without fresh-execution claims. No native/hardware launch.

### Deviations / blockers

None. Generic session-end/local-disposal failures and unresolved promises retain the
retirement barrier; no success claimed for those states. Root's exact-event clarification
is implemented. Frozen anchors/runner/root evidence and protected source remain untouched.

### Implementation handoff

`READY_FOR_PRE_QA: YES` â€” Orchestrator gate and independent QA remain required.
Detailed scoped handoff: docs/qa/evidence/TASK-0037/implementation/handoff.md.

### Repair cycle 1 â€” QA0 feedback-loss correction

Root authorized the narrow app.js Exit XR completion correction after QA0 source
snapshot completion. Success/failure now preserves non-media control/lifecycle
warnings. Empty/media-owned feedback is replaced using current uncertainty,
control-session and connected status at async completion; no stale idle title
is inferred from media retirement. No trial command or wording change.

Changed app.js and tests/projection_reliability.test.mjs only, plus this record
and new implementation/repair1 evidence. Added one behavioral regression with30
combinations covering loss before/during pending leave, failure/success and
uncertainty/audit warnings. It fails against QA0 code and passes after correction.
Focused projection Python wrapper: PASS2 entries /74 JS cases (12 projection +62
existing). git diff --check: PASS. Exact diff and proof:
docs/qa/evidence/TASK-0037/implementation/repair1/handoff.md.

Candidate EXE, build receipt, installed EXE and simulator ZIP hashes unchanged;
all receipt-owned Python source hashes match. Browser/test edits are not embedded,
so no EXE rebuild or unrelated rerun. Frozen obligations/anchor unchanged.
No native launch, staging or commit. READY_FOR_PRE_QA: YES; independent QA pending.

## 10. QA record

**QA Agent status:** QA_PASSED
**QA cycle:** 1
**Overall verdict:** PASS (cycle1 environmental resume; prior failures preserved)

Append a new QA-cycle subsection for each rerun. Preserve prior cycles and their evidence.

### Cycle 0 - independent QA in progress

Root handoff supplies the anchor, runner, baseline snapshot and candidate EXE
digests independently. `qa_cycle_0/offline.py` authenticates those inputs and reruns
the frozen gate and focused applicable union. Native launch waits for root review
of the finite fixture source and offline contracts. Browser Use / host Chrome is
the authorized unavailable-Quest substitute; no physical Quest result is claimed.

Cycle0 progress: independent frozen gate15/15 PASS and all8 focused offline checks
exit0 (projection2 Python entries/73JS, close12, launcher96, packaging10, webhost11,
project validation, dependency verification, diff check). Raw logs and receipts
are in `docs/qa/evidence/TASK-0037/qa_cycle_0/`.

Exact candidate EXE smoke: human-assisted PASS for native launch/readiness, idle
normal Kit-first close then EXE X. Researcher explicitly confirms that sequence
and that Stop was not pressed. Independent production diagnostic records
child_exit_zero1792126651.689 then stopped; EXE exit0 at1792126656.206, no owned
family/listeners/current lease. This preceded the600s timer. Native log confirms
scene opened, XR view destroyed, CloudXR stopped and stage/managers closed. Original
profile/Task9 lease/retained run and candidate hashes remain unchanged. Prior
ambiguous reused-PID lease was left intact; root admitted an isolated QA run_root
with all other profile values unchanged. Raw log and final facts: `exe-smoke/`.

Native UI capture hung, then returned a foreground Codex screenshot for the
selected Kit window. QA sent no UI input. That tooling limitation is retained;
human action plus independent native evidence establishes only the actual tested
close path. Stop click/overlap and projection/active-media closure remain pending.
The feature fixture and13 offline contracts are prepared; no
second native launch has occurred, pending root source admission.

### Cycle0 final verdict - FAIL / IMPLEMENTATION_ERROR

The subsequently admitted source-composed feature run established actual stereo,
Exit/reentry, two native media-loss/restore + explicit Reconnect/Enter recoveries,
accurate media-loss status, and independent active-media control recovery. Four
stream starts were observed; native trial event_sequence remained0 until explicit
PC actions. Source, native logs, browser outcomes and receipts are preserved.

First required failure: after explicit PC select/prepare/START disconnected control,
the page correctly displayed `Connection lost. Demo may still be running.` Clicking
Exit XR changed it to `Choose a demo` while native state remained running,
timeline=true,event_sequence2,control_connected=false (sample1792127357.7900805,
sim20.638348s,egoZ2486.9707). The Exit handler clears feedback unconditionally and
paints stale non-running status. Expected retained explicit uncertainty until
authoritative reconnect. No automatic trial mutation was observed.

QA stopped acceptance immediately; only safe public abort/finish followed. Abort
settled ABORTED/timeline false/logger false at1792127396.5711012; writer2113/2113
closed cleanly. Running-trial reentry, active-projection close, actual Stop/X overlap
and final confidence checks remain NOT_EXECUTED. No production repair by QA.

Full report: `docs/qa/evidence/TASK-0037/qa_cycle_0/report.md`; exact failed source
and relevant tests/hashes: `failed-candidate/`; browser record:
`browser-observations.json`; actual native evidence: `feature/`. Root owns repair
routing/counter and human teardown. Prior passing checks are scoped evidence, not
overall approval or permission to reuse invalidated checks after repair.

### Cycle1 preparation - independently admitted offline

Repair1 independent external anchor/runner/baseline/EXE authentication and frozen
Pre-QA gate15/15 PASS. Affected projection wrapper2 entries/all74 JS and diff check
PASS. Finite fixture13 contracts PASS; raw receipts/logs under `qa_cycle_1/`.
`repair-impact.json` pins QA0-to-QA1 production identity and reuse/invalidation.
QA0 exact EXE idle-close and media/control loss passes remain scoped evidence;
repaired Exit presentation and previously unexecuted runtime cases are rerun.
`feature-plan.md` requires exact failure-first, running-trial reentry/independence,
confidence native loss/reconnect and active-projection child-first normal closure.
No native launch yet; root source admission and prior GUI closure are required.

### Cycle1 final verdict - FAIL / ENVIRONMENT_ERROR

Normal human browser enrollment did not complete within the admitted600s run.
No authenticated redirect or repaired/browser runtime assertions executed. Native
remained EMPTY/IDLE, sim0, timeline false and event0. Only finite observer finish
ran; writer2630/2630 closed cleanly. No new product defect or QA production repair.
Required exact repaired Exit, running-trial reentry, confidence reconnect and
active-projection close/Stop-X assertions remain NOT_EXECUTED.

Normal qa_timer Stop1792128942.4179335, stopped1792128944.0213108, Kit12640 exit0,
lease absent/listeners empty. Root then authorized QA-only supervisor8066/PID28456
Ctrl-C; exactPID absence verified normal host. This is harness cleanup, not GUI
acceptance. Final preservation verifies original profile/Task9 lease/run, scene,
EXE and admitted production unchanged. `qa_cycle_1/report.md` and
`final-preservation.json` contain details. Root owns blocked routing/counter1/3;
no relaunch, commit or release approval.

### Cycle1 environmental resume preparation

Researcher is present and requested fresh enrollment. New `qa_cycle_1_resume/`
evidence uses the same reviewed finite behavior with only output/diagnostic/trial
identities changed. Independent external authority and current7 production hash
checks PASS; prior offline receipts retained verbatim with their original dates.
Fresh root frozen gate/admission required before launch. Counter remains root-owned
1/3; no product repair. Previous environmental FAIL remains preserved.

### Cycle1 environmental resume final - PASS / NONE

Fresh root frozen15 PRE_QA_READY and read-only source admission authenticated;
all7 current production hashes match independently checked QA1. Prior74 JS and13
fixture contracts retained with original timestamps, exact reuse rationale and
identity proof. No additional implementation repair or unrelated tests.

Normal human enrollment succeeded. Actual stereo16:14:56.725Z. Exact failed path
now PASS: PC select/prepare/START disconnects control; Exit retains connection-lost
warning while native stays running/event2. Explicit Reconnect/Enter and healthy
Exit/reentry both preserve that same trial, fresh streams16:15:53.323/16:16:14.785Z,
native motion/event2 unchanged. Explicit abort event3; native confidence loss has
accurate status/complete cleanup,20update+exactPID readiness, public Reconnect/Enter
fresh stereo16:17:21.183Z. No implicit trial mutation or duplicate live owner observed.

Finish retained active projection, writer1160/1160 clean. Researcher exactly:
Closed Omniverse; Stop was disabled; closed launcher. Child_exit_zero1792167482.795,
Kit exit0, GUI normal_closed, supervisor exit0 before600s timer. Final normal-host
receipt verifies no owned processes/listeners/current lease and all8 preservation
checks. Browser final loss cleanup complete16:18:01.520Z. No force kill/source save.

Exact EXE idle smoke and two independent reconnect cycles reuse QA0 under unchanged
identity. Stop was not clicked;12 focused real-controller tests supply overlap and
retained-timeout proof. No manufactured live timeout; no physical Quest2 result.
Browser/IWER substitute was explicitly authorized. Full final report:
`docs/qa/evidence/TASK-0037/qa_cycle_1_resume/report.md`; raw native `feature/`,
browser-observations.json and final-preservation.json. Prior FAIL records remain.
QA PASS permits root handoff; researcher manual acceptance/release tag not granted.

### Automated/offline validation

PASS: independent frozen gate15, affected74 JS/2 wrapper entries,13 fixture
contracts; unchanged focused QA0 close12/launcher96/packaging10/webhost11 plus
project/dependency checks reused under pinned identity. Fresh root gate also PASS.

### Omniverse/runtime environment

Pinned Kit110.3/CloudXR; scene `scenes/highway_v4_physics.usda` unchanged.
Runtime status EXECUTED/PASS within approved Chrome3/IWER substitute scope.
Exact rebuilt EXE idle smoke QA0; source-composed candidate feature runtime QA1
resume. Normal human enrollment and active-projection child-first close attributed.

### Regression tests

PASS affected Exit uncertainty regression, prior participant suites, lifecycle
ownership/stale completion cases. QA1 repair changes only app Exit feedback/test.

### Feature tests

PASS repaired warning retention, running-trial Exit/reentry/explicit reconnect,
media loss accuracy/recovery, no implicit PC lifecycle changes, normal close.

### Edge/adversarial tests

PASS deterministic retained timeout/one recovery worker/stale recovery safeguards.
Actual Stop overlap and forced timeout not claimed; native successful child-first
cleanup disabled Stop as expected. Physical Quest2 remains outside available scope.

### Evidence/logs

Final report and receipts: `docs/qa/evidence/TASK-0037/qa_cycle_1_resume/`.
Resume run `e2554c64f7ecbd8d7ab6997ced79443d`, Kit28736, exit0.
Prior independently scoped evidence: `qa_cycle_0/` and `qa_cycle_1/`.

### Failure details

None outstanding in approved scope. Prior implementation/environment failures
remain above with repaired/resumed evidence; no release or manual acceptance claim.

### Failure classification recommendation

NONE.

## 11. Orchestrator routing decision

**Route:** Independent scoped PASS in qa_cycle_1_resume/report.md completes repair1. The exact failed Exit-warning case, running-trial reentry, confidence media recovery and active-projection child-first close passed; prior scoped passes remain preserved with explicit provenance. Commit/push this feature branch and stop for researcher manual acceptance. No merge or release tag.

**QA-triggered repair/retry cycles used:** 1 / 3

**Retry circuit breaker:** OPEN

Reason/evidence:

Repair cycle 1: QA0 found an implementation defect in the new Exit XR success
handler: unconditionally clearing feedback erased the existing disconnected
warning after an explicit PC START invalidated control. The page showed Choose
a demo while the native timeline continued running at event_sequence 2. Approved
repair scope is current-owner Exit XR status preservation and focused regression
coverage in participant app/tests only. Preserve disconnected/uncertain lifecycle
feedback across successful or failed media retirement; no trial command or native
change. Rerun focused affected checks and the unchanged frozen Pre-QA before QA
resume. Preserve QA0 passed cases and run the exact failure first on resume.

Independent focused offline checks and all 15 frozen obligations passed. Native
smoke preflight encountered a preserved prior lease with a reused live PID; the
old lease/run/profile were retained unchanged and a separate private QA profile
differing only in run_root was approved. No production change or implementation
repair cycle was needed. Windows UI capture then stalled/returned the wrong
window. The researcher manually closed Omniverse first, then the EXE window,
explicitly without pressing Stop. Independent process and production diagnostics
confirmed child_exit_zero, EXE exit 0, no owned listeners and no isolated lease;
native log inspection confirmed orderly shutdown. QA assessed this exact
human-assisted idle close smoke as PASS. Subsequent QA0/repair1 runtime evidence completed browser recovery and active
projection close. Actual Stop-click overlap was not performed; focused controller
tests cover that boundary. Overall scoped PASS is recorded above. No physical Quest 2
test is claimed. Original profiles, retained private data and Task9 work remain
unchanged; isolated smoke admission and evidence are under qa_cycle_0/exe-smoke.

Count the initial QA failure as zero. Increment once when dispatching the first specialist for each
QA-triggered rework; all Research/Implementation/QA handoffs within that rework are one cycle. If cycle 3
also ends in QA FAIL, set status to `HUMAN_REVIEW_REQUIRED`, set the breaker to `TRIPPED`, stop automatic
specialist dispatches, and wait for researcher direction.

## 12. Researcher handoff

**Ready for researcher:** YES - scoped QA PASS; manual acceptance pending.

Release-candidate artifact:

`dist/xr-demo/LLM-PDA-XR-Demo.exe`, SHA256
`4b37acdc60d3e2a3a294290ca3df86ebc8bd2b6944535f14cf8a7fb8366f485e`.
The installed accepted EXE and simulator ZIP remain unchanged. Branch:
`codex/xr-task-10-projection-reliability`. No validated tag or merge.

Confirmed code defects and fixes: compatibility-time WebGL context loss was
misclassified as terminal; asynchronous XR retirement released ownership too
soon; natural/terminal media changes could leave stale page state; launcher
cleanup could not reconcile a later owned-child exit after its worker failed.
Generation/retirement guards, current-owner notifications, explicit Exit XR and
Reconnect, and a guarded same-controller cleanup retry address these defects.
QA additionally found and repaired Exit XR erasing a control-loss warning.
The precise trigger of the original remembered Quest incident remains unknown.

Focused validation: 74 participant JS cases; close recovery 12, launcher 96,
packaging 10 and web-host 11; project/dependency checks and frozen Pre-QA 15/15.
Independent runtime PASS combines the exact-EXE idle close smoke, two native media
reconnect cycles, repaired failure-first live validation, running-trial exit and
reentry, another confidence reconnect, and active-projection normal native close.
Human sequence: Omniverse closed first, Stop was disabled, then launcher X.
No live timeout or actual Stop overlap is claimed; focused controller tests cover
those paths. No trial automatically STARTed/RESET/ABORTed during XR recovery.
All runtime resources cleared. Full protected-baseline hash audit preserved
13,905 files, including scientific sources and Task9 evidence.

Manual acceptance steps:

1. Launch the candidate above using the existing private setup and enroll Quest2.
2. Connect, Enter XR, verify stable stereo; use Exit XR and explicitly re-enter.
3. Exercise media loss and explicit Reconnect/Enter XR at least twice; confirm
   truthful status and continued independent PC simulator lifecycle.
4. Close Omniverse first, then the launcher; use Stop if it remains enabled.
5. Report acceptance or any failure. No merge/tag before explicit acceptance.

Quest2 was unavailable for independent QA; authorized Chrome/IWER/native CloudXR
was used. No physical headset performance/latency/eye-gaze claim is made.

## 13. Researcher decision

`PENDING`

Notes:

...

## Researcher acceptance and integration continuation - 2026-10-16

Researcher explicitly stated: "i manually accept xr  task 10. Continue in this same chat and current integration task. Merge the accepted XR branches into `xr-integration`, validate and QA the combined result, then merge it into `main`. Exclude XR Task which are not completed/accepted, preserve history, and stop on any failure or answers needs from me".

Task10 is USER_ACCEPTED at source commit
658df025d99ef2b571d5312e7c1d0c98f6f601bc. This acceptance supersedes earlier
pending-acceptance statements only. Prior failures, scoped QA PASS and hardware
coverage limitations remain unchanged; no additional headset testing is inferred.
This manifest moves to completed for the accepted Task10 delivery. The requested
integration continues under this same record and chat, with its separate status
BLOCKED pending researcher direction; Task10 acceptance itself is not blocked.

Read-only local integration preflight found that xr-integration is at a5d4767
(accepted Task6), main at ed505ed, accepted Task8 at cdad92a, Task9 at 7113699,
and Task10 at 658df02. git merge-base --is-ancestor confirms unaccepted Task7
checkpoint d7d791f is an ancestor of Task10; Task2 checkpoint 1410ce8 is not.
Task8's manifest explicitly says it was built from preserved unaccepted Task7
working state. Task7's active manifest retains HUMAN_REVIEW_REQUIRED and its
unresolved post-ABORT/reconnect Confirm/look-focus failure, with no full PASS or
researcher acceptance. Accepting Tasks8-10 does not silently accept Task7.

A normal history-preserving merge of Tasks8-10 therefore includes the unaccepted
Task7 checkpoint and its production changes. Excluding those changes requires a
separately defined extraction/reconstruction and dependency review, while including
them requires an explicit researcher scope decision. No merge, history rewrite,
revert, cherry-pick, production change, combined QA or release tag was attempted.
Stop here as requested. main and xr-integration remain unchanged; existing local
unrelated changes and all historical evidence remain preserved. Researcher must
choose how to treat inherited Task7 code before integration implementation.
