# Kit110.3 baseline-first QA preparation

PREPARATION ONLY. Task3/TASK-0028 manifest24 explicitly approves supported Kit110.2→110.3 migration and resumes
incomplete repair2/3, without increment/reset. Research design and exact availability/dependency resolution remain
pending. No execution, launch, gate, install, production change or verdict occurred for this preparation. Preserve
all prior FAIL/diagnostic/tool-error evidence, Task2's896 files/history, protected74 and unrelated303 files, old
runtime provenance/rollback and owner Meta frontend. Prior QA collector faults remain uncounted.

## Authority and invalidation

`docs/TEST_MATRIX.md`, `docs/qa/QA_PROTOCOL.md` and `docs/qa/qa_harness_config.json` require **full applicable
regression for a Kit/Omniverse-version change**, also dependency-map/baseline change and uncertain impact. No
targeted runtime reuse can satisfy this migration. Old native desktop/XR/source/cleanup/settings/dependency and
exception-applicability PASS facts remain historical for110.2, not110.3. Old offline outputs remain provenance;
required commands execute independently again for the reviewed migration candidate. Task1's foundation PASS
tested timeline/stage reopen, not complete StudyService/scientific trials; it cannot substitute for full regression.

Root must supply reviewed Research/Implementation scope, exact expected new runtime/application artifacts and
fresh machine-readable PRE_QA_READY before delegation. Independently verify the **unchanged historical105**
anchor/tuple and the separately owner-approved migration supplement/successor authority, with canonical digest(s)
supplied independently by Root, never candidate/defaulted metadata. Original expected anchor digest remains
`31c304d94d52246ef13abed05c86aa142b6760e3ce6b8ed70b8515ee383b0cc7` as historical authority. No new digest is invented
by this plan. Preserve original protections and approvals; source scientific semantics/loaded authoring gates
are unchanged.

## Runtime and dependency proof required before QA

Research must establish an available supported110.3 build and document the exact OMPE-79040 setting/API, lifetime,
default and session-routing behavior for that build. Release notes alone do not prove this host's implementation.
Record origin/version/hash of Kit SDK/kernel/app-template revision, generated app pair and dependency locks,
resolved extension IDs/manifests/canonical paths, Python/ABI, USD/Hydra/render-settings schema, PhysX/vehicle,
XRCore/OpenXR/CloudXR transitive packages, Meta runtime/CLI and GPU/driver/runtime dependencies actually changed.
Compare declared/generated locks to the real enabled graph at startup, scene load and restart. No mixed old/new
cache or unintended package resolution can be accepted as110.3 merely from a folder name.

Existing desktop source carries a110.2 generated lock and PhysX110.1.1 (Root's migration finding); source app
files are Task2-protected. Prefer the reviewed **additive** supported new-runtime/new-app identity method rather
than overwriting them. Exact candidate filenames/versions/argv cannot be chosen by QA before Research design.
Preserve the original runtime/build for rollback; verify its files are not patched by migration. No QA install,
replacement vendor package, private/native ABI probe, system runtime activation or unsupported fallback.

## Execution sequence after fresh dispatch

Stop at the first failing tier. Run migration **desktop baseline** through applicable full regression and edges
before activating Meta. A protected desktop/scientific regression returns to Root's owner-controlled boundary;
ordinary project launcher/config/test defects follow the remaining normal workflow. Neither permits weaker gates.

1. **Offline/app integrity.** Independently run `python tools/validate_project.py`,
   `python tools/validate_usd_paths.py scenes/highway_v4_physics.usda`, full
   `python -m unittest discover -s tests -v`, and `python tools/build_extension.py`; compile extension Python
   without importing Omniverse, verify version/config agreement and deterministic duplicate builds. Run existing
   `tools/validate_applications.py` and old desktop/XR + current Task3 default/opt-in dry runs without changing
   their expectations. Add reviewed migration-app/lock/launcher/schema-routing validations separately. Inspect
   all current tests, not a hardcoded366 count that could hide approved additions. Preserved baseline ZIP must
   remain byte-identical unless a separately approved package change is present; migration provenance is separate.
2. **New-runtime desktop smoke, XR off.** Default visible supported new desktop app, exact source extension,
   highway saved scene/required prims, public lifecycle/play/stop/reset observation, startup once, no duplicate
   windows/owners/controllers, raw error logs and clean natural shutdown. Scene source disk closure and loaded
   root serialization/edit target/authored camera ISO and ego-camera transforms match at paused boundaries.
   No Meta session or browser. Missing public probe API is an explicit QA TEST_ERROR/NOT_EXECUTED, not replacement
   logic or scene mutation. Recheck actual new runtime/dependency identity from public runtime metadata/logs.
3. **Full desktop scientific regression, then baseline edges.** Execute the matrix below through existing
   authoritative lifecycle and genuine PhysX, recording state/frame/simulation-time/config/log evidence.
   This baseline phase must PASS before Meta activation, even though migration is motivated by XR.
4. **Meta smoke on baseline-passing110.3.** Explicit local start with existing owner frontend and process-scoped
   runtime selection. Verify actual supported session-routing setting/native version and pre-enable prevention,
   nineteen exact independent public transient targets/readbacks and owned receipts. Authored ISO100, canonical
   root/edit target/loaded layer identities and source disk closure must remain unchanged before/every active
   observation/disable/stop. Composed100 alone cannot satisfy the authored-source invariant.
5. **Meta full acceptance and edges only after smoke PASS.** Actual two-eye color+Meta delivery, supported head
   rotation/translation and ego isolation, real PhysX vehicle carry, two sessions/tracking loss/stop/reset/stage
   loss/invalid config/source guards, desktop-after and final full applicable confidence/provenance checks.
   No required NOT_EXECUTED criterion becomes PASS; researcher manual acceptance follows independent overallPASS.

## Required desktop runtime regression matrix

Use `REGRESSION_BASELINE.md`'s twelve behaviors and `TEST_MATRIX.md`'s affected full-release minimum, without
changing Scenario/Condition JSON, timing thresholds, steering calibration, HMI wording/intensity or logger
semantics. Exact numeric acceptance comes from existing approved configs/contracts and baseline evidence;
unestablished cross-version tolerances require Root/Research resolution, never QA invention.

| Coverage | Existing definitions / required objective evidence |
|---|---|
| Connect/lifecycle | Exact v0.8.0 source extension and stable USD prims; existing StudyService/PlatformRuntime load/validate/preflight/resolve/arm/start/reset/abort/finalize/status/event flow, supported existing local-development path. No parallel manager or legacy Script Editor controllers. |
| Ego/physics/takeover | `ego_automation_test.json`: real `/World/WizardVehicle1/Vehicle` PhysX actor, approved lane/speed/heading/steering behavior before TOR; genuine automation release and manual authority at takeover. Do not teleport, write velocity/pose, or infer PhysX travel from authored transforms. |
| Traffic/perception | `perception_ttc_test.json`, `example_lead_vehicle.json`: deterministic kinematic traffic, six stable roots, geometry/unit/relative-speed/TTC observations; perception remains read-only and no unexpected actor/controller duplicates. |
| Events/TOR | `m5_event_demo.json`, `m5_event_demo_v2.json`: preserve legacy normalization, scheduled hazard/event execution and actual READY→AUTO→HAZARD→TOR→MANUAL→COMPLETE semantics/timing. Compare repeated runs at equal simulation-time/frame provenance, not host-wall-time alone. |
| HMI/Condition separation | `m7_hmi_demo.json`, `m8_condition_demo.json`; fixed visual-only/audio-only/visual+audio/no-warning controls: exact Condition/WarningPlan/actual backend result, no-warning produces none; HMI executes rather than chooses condition. Unsupported physical tactile backend is honestly scoped/NOT_EXECUTED if required; no fake delivery claim. |
| Logging/configuration | `m6_logging_demo.json`: actual complete/reset/abort records and safe finalization, unique developer identities/destinations, collision rejection/no overwrite. Scenario/Condition/config schemas, saved selections and current baseline DV/TOR/HMI semantics unchanged. No participant data reuse/write. |
| Reset/re-enable | Repeated START/reset; reset during event/HMI, deterministic initial state and cleared transients; disable/re-enable releases all stale UI/subscriptions/traffic/perception/controllers/workers; no duplicate run owners after reload/restart. |
| Boundary conditions | Existing valid low/high/no/dense traffic and configuration faults, aborted trial, simultaneous/transient state handling and frame timing where relevant; no scientific JSON rewrite merely to make the runtime pass. |

Kit migration affects scheduler/Kit-thread ownership as well as renderer/physics. Therefore include the existing
applicable external-provider runtime contract checks, with approved local fixtures only: fixed/no-warning zero
requests; explicit LIVE_EXTERNAL selected TOR-frame fields; prepared TOR zero requests/provider-free execution;
Kit updates continue during delayed request; delivery-only/message-only produce exactly one authorized plan;
malformed/large/wrong-ID/late/scope/world-command/secret-echo responses produce no HMI/world mutation;
three reset/abort/disable cycles release workers/connections/writers/stale completions. Preserve preparation
seal/revision/digest, selected-traffic update same-frame TOR cutoff, durable selected disclosure and typed redacted
logging contracts from the current Test Matrix. No external message/service install is authorized by this plan.
Root must freeze applicability/fixture provenance before execution; uncertainty expands coverage, not excludes it.

During approved actual trial motion, compare runtime observations to the same existing-authority XR-off control
case and expected scientific semantics. Legitimate baseline controller runtime authoring is distinguished by
same-control/frame provenance from XR view writes. Paused/activation/exit authoring remains exact. Across version
change, repeated deterministic110.3 trials and established110.2 baseline expectations must be compared; old
foundation smoke alone supplies no scientific equivalence trace. Do not silently approve a new physical/timing
baseline because the scene file hash is unchanged.

## Meta evidence, user input and bounded collection

Reuse the approved public XRSettings/core/status/OpenXR handle/head pose APIs only after their110.3 signatures
and coordinate contract are verified. No early profile construction, fallback getter, private native ABI or
raw/world pose attribution. Actual displayTrue permits at most one hmdLeft/right color capture pair and one
unique10s/fps30 compositor record, pinned to the current Kit/Meta runtime endpoint/time/session/projection views.
Inspect cockpit/road pixels in both eye images and correlated Meta delivery. Metadata/poses/counts/mono playback
are supporting evidence, never stereo proof. Native PNGs can use direct image inspection; any approved Chrome
review is only a new local recorded-media viewer, with Browser QA/use skills, preserving Task2 tabs/userChrome.

No approved public synthetic Meta head setter is established. After render smoke PASS, Root coordinates owner
Meta UI rotation then translation (existing supported keyboard/mouse controls); native CUA is disabled. Need
actual visible change and public pose (>1degree and >0.02m), paused ego/driver invariance1e-6 stage units, exact
authored-source invariance. Physical driving/takeover or audio/tactile confirmation may likewise need owner input
where supported public existing control evidence cannot establish actual behavior. Required missing evidence
blocks PASS. Real carry needs≥0.5m genuine PhysX ego travel, existing ego.camera local anchor, calibration once
per session/head/display identity, correct stage units and matching carried scene—not a transform-write fixture.

Keep activation observation50s, candidate stop300updates/30s and natural process-exit30s after ordinary public
quit; no late unbounded callbacks/captures. Per-phase source records/diffs and independent teardown observations
retain first FAIL while still capturing native inactive, nineteen exact restoration, ownership, candidate3→0,
QA/diagnostic observers0, profiler restoration, stage close and exact-birth owned endpoint/process absence.
Corrected pending-Task metadata serialization and finite WinError5 retry receipts remain task-local only;
helper preflight is required after dispatch, and errors are retained without project-cycle cost. Owner Meta3308
must remain open unless a separate current identity/owner instruction replaces that entry provenance.

Existing two Task1 shutdown exceptions were approved against exact110.2 runtime/trace/provenance. They do **not**
automatically apply on110.3. Preserve old evaluator/approval; if exact applicability fails, strict native errors
remain FAIL and Root must resolve authority rather than QA generalizing patterns. No new GPU/Meta/Hub waiver.
Desktop launch must remain usable without XR/Meta being required; any Hub child must naturally disappear.
Forced post-FAIL housekeeping is separate and cannot satisfy natural-zero-exit/callback/settings gates.

## Original105 and additive migration obligations needing Root authority

The original gate asserts preserved files, not actual new-runtime compatibility. Important immutable obligations:
`XR3-PROTECTED-3` application_provenance.json; `-4` llmpda.sim.kit; `-5` llmpda.sim.xr.kit; `-76` launch_simulator.py;
`-77/-78/-79/-80` general Kit probe/harness/runner/traffic probe. Existing launcher-prefix test
`XR3-TEST-EXISTS-1`/`XR3-TEST-PASS-1`, all other original tests, preserved schemas/science/source/governance and
Task2 snapshot authority stay unchanged. Their pass cannot prove new app-pair identity or a new dependency graph.

Root should freeze additional exact obligations for supported new app-pair/SDK/kernel/template provenance;
all migration source/config/locks with exact expected semantics and scope; documented routing setting/version
and non-source layer behavior; strict new launcher argv/child environment/no old/new mix; dependency/ABI inventory;
full desktop/scientific regression matrix and concrete tolerances/fixtures; rollback and immutable prior evidence;
source-authoring/ISO/stereo/head/driver/desktop-after/ownership/natural-exit evidence. New expected canonical trust
digest must come from Root/researcher separately. No candidate-controlled automatic refresh/default.

If the reviewed design preserves original apps and uses additive new identity, all original105 can continue
unchanged plus the new authority. If a deliberately approved migration edit conflicts with an original
path_unchanged obligation, adding extra checks cannot make that old assertion true: Root must obtain and record
explicit exact successor mapping under owner authority, preserve the old anchor/check/history and strengthen
the replacement with reviewed delta/hash/semantic/regression checks. QA must not silently change reference,
remove protected rows, widen allowlists or call an old PRE_QA_READY sufficient for a changed baseline. Research's
availability/design decides which exact supplemental IDs/paths are needed; none are frozen by this preparation.
