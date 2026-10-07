# TASK-0030 independent QA repair cycle 2

**PASS.** Fresh independent admission, all four QA tiers and the final native confidence check passed. The19-file production candidate stayed unchanged throughout QA. No prior overall PASS, Research probe or task waiver substitutes for current evidence.

## Authority, candidate and automated checks

Independent read-only anchor: external task30-xr5-preqa-anchor.json; Root-supplied expected canonical SHA256 `2f468625d90d428190e043a040d6a6ef36cbc293c56066ab0e7beaab0ddf1eb1`. Fresh gate result PRE_QA_READY72/72. Checkpoint-after-02.json file SHA256 `01907d44a1de5a854fb066536caa5ea2b1f97d7e22cb341bec018319864c3268` independently verified; all19 source hashes match before and after. See pre_qa_independent.json and source_checkpoint_before/after.json. Candidate remains on codex/xr-task-05-status-scenario-selection from accepted3d071404066b6849c418d2b956b7f9f753851a9f.

Fresh Tier1: validate_project, validate_usd_paths scenes/highway_v4_physics.usda, unittest discover433 tests, build_extension, and legacy/new JS suites11 tests; all exit0. Exact commands/durations/raw logs in tier1.json and adjacent logs. A further independent QA-only offline Host/Dispatcher START-exception probe passes; its provenance is explicitly separate from native validation below.

## Environment and fresh native runs

Pinned Kit110.3 `110.3.0+feature.371399.00c488ae.gl`, accepted app/profile/provenance/launcher, original highway_v4_physics.usda and real PhysX ego `/World/WizardVehicle1/Vehicle`. Production ParticipantClient/transport/protocol modules ran in Node24.19.0 at `C:/Users/Dhru/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/bin/node.exe`, diagnostic playwright-core1.62.1 ws constructor, exact HTTPS Origin, compression disabled, ephemeral public CA via NODE_EXTRA_CA_CERTS, certificate verification enabled. No truststore, renderer, profile, parallelStartup or fastShutdown setting change. This validates the real native control channel, not a browser/headset/media system.

| Tier | Run | Native checks | Process result |
|---|---|---:|---|
| 2 | smoke_484715695576441eae1d05a27e7184b8 |16 (original14 plus two render barriers)|Natural exit0, PID18016|
| 3 | feature_b94a83e430cf412e9aa58e5b14ef270e |48|Natural exit0, PID26092|
| 4 | adversarial_ef0c094331fc4f94b35978df7af3818f |49|Natural exit0, PID25544|

Full raw Kit/console/client logs, exact client replies/native observations, helper/input hashes, public credential fingerprints, process inventories and cleanup receipts remain in each directory. No Error, Traceback, native assertion or busy TaskGroup appeared. All actual process exits are recorded, not inferred from post_quit. Public NEW_FRAME waits requested2 frames with30s bound after open and before stage closure; stage recovery also waits for the new rendered stage. They returned with the expected viewport/context and unchanged stage identity. Original shader/tasking failure cause is not asserted; no global vendor quiescence guarantee is inferred. Current required clean-exit gates pass.

## Participant feature matrix

The real v2 path generated63 captured feature responses. Exact envelope/profile correlation and safe payload/view key sets were checked on hello, catalog, status, all mutation outcomes and every received structured error. Private grant/context/source/error/path canaries were absent. Observed outcomes: status, selected, started, reset, aborted. Structured error codes: unauthorized, unknown_selection, invalid_state, not_ready, stale, load_failed. Queue expiry and permission errors additionally execute over native WSS in Tier4.

| Required case | Objective evidence / result |
|---|---|
| Initial no service |Exact correlated unauthorized error, revision0, connectedtrue, all seven world/action flags false, selectednull, reasonunavailable, and identical ParticipantClient.view. This is the corrected exact cycle1 assertion, not generic-error acceptance.|
| Same service/no selection |After local normal editor initialization and reconnect, gateway identity equals existing editor StudyService; world not loaded and START denied. No parallel lifecycle is constructed.|
| Approved catalog/optional description |Two-entry pagination returns only approved IDs/labels; omitted description stays absent, present description equals saved approved Condition description. Second page is deterministic.|
| Valid/unknown/path selection |Existing prepare succeeds once, unprepared view denies START. Unknown ID preserves prepared binding/readiness; path rejected before business call. Public runtime event_sequence unchanged on rejected operations. Native malformed path/method vectors also close in Tier4.|
| Repeated selection |Fresh repeat produces exactly one public runtime command event and invalidates prior warning. Stale repeat rejects. Existing local preparation restores readiness.|
| Real load failure |Private invalid-lane bundle is rejected by existing service validation; gateway binding clears, ready/startAllowed false, no timeline starts. No rollback or invalid study execution. Private error canary absent from wire.|
| Initial identity/preparation/artifact freshness |Normal prepare_warning populates exact configured identity; selection/session survives, host revision advances; stale START rejects and refreshed START is admitted. No automatic preparation or context rewrite.|
| Running/terminal |Real START yields runningtrue/startAllowedfalse; selection while running rejects with no runtime command. Actual scheduler COMPLETE while PlatformRuntime remains RUNNING yields completedtrue/runningfalse/readyfalse/startAllowedfalse/resetAllowedtrue; START and reselection reject until RESET.|
| RESET/ABORT |Authoritative structured closing receipts returned; ParticipantClient immediately clears disconnected view. RESET retains actual loaded world with selectednull. After3updates time0/events-empty/HMI-clear/perceptionnull/timeline-stopped and exact prepared ego/front transforms. ABORT stops/finalizes actual run and projects abortedtrue; reconnect sees authoritative terminal flags.|
| Context/mode/source/permissions |Different context through existing preparation produces stale/nonready denial; existing LIVE_EXTERNAL mode remains START-denied. Private-config permission restart gives readytrue/startAllowedfalse/reasonunauthorized. Restored permission recovers. Existing local approved source reprepare retires old selection/session without replacing the editor service.|
| Transient post-admission START exception |Separate independent offline QA service-double fault uses actual RuntimeState and production Host/Dispatcher/Sessions/protocol, one attempted START, correlated rejected error, false ready/startAllowed/running, no private exception/path/raw-state leakage or false started result. Root confirms this path needs no private native fault injection; start_exception_probe.json labels unit provenance. Native successful/pre-admission START checks above are separate.|

All frozen unit suites also freshly cover unknown/contradictory observations, artifact integrity, unsupported context, device-health nonfabrication, safe Unicode/text budgets, partial exceptions, version/schema/resource boundaries and legacy compatibility. No native private patch or synthetic service state is used.

## Applicable native baseline

Current-task admitted early_tor_fixture.json SHA256 `4995f0847781c07cb4df471c636c973df63aba05ba09ada45dc8aa5ae3fd93a2` and saved fixed_visual_only/no_warning_control Conditions were loaded unchanged in local private catalog with fresh synthetic QA30 identities. Both actual productionJS START trials execute scheduler TOR3.0s, release automation to manual authority, exact frozen WarningPlan, and normal end8s later. Visual/control completion observed11.015505s/11.002372s. No forced TOR/end, new scientific definition, private manager change or inherited waiver.

Actual visual backend/window is present at TOR and then clears; independent BEFORE/DURING/AFTER image inspection confirms absent/TAKE OVER NOW/cleared. No-warning control executes no warning backend/display while retaining TOR/release/completion. Native samples show live perception and automation/manual transitions. Complete/reset/abort CSV/events are copied into feature evidence with source hashes; later trials and final audit rehash original files and prove no overwrite. Unique synthetic identities avoid participant data; repeated identities use existing safe run suffixes. No manual keypress performance, audio/tactile device or headset behavior is claimed.

The unchanged saved m8 scenario is additionally observed in the lifecycle run:255 samples through8.025448s, lead_brake first observed6.029717s, minimum finite TTC716.05s, no eligible<5s TOR. Conditional nontrigger is recorded honestly; no all-events-by-deadline assertion or altered threshold.

## Native security, resources and lifecycle

All33 named native security cases pass. They include wrong/legacy/mixed subprotocol and v1 envelope rejection; Origin/path/compression/duplicate/header-line checks; TLS/plaintext/auth/second-session protection; forbidden outer event/arbitrary method/path/replay; binary/fragment/over-wire/duplicate-JSON/nested/payload/declared2^63-1 inputs; partial-frame/HTTP/hello/30s authenticated-idle deadlines; two pre-TLS slots; control/application floods; actual queue TTL and full input queue; status-only command denial. Exact case names/durations in runtime_summary.json/client.json. Remaining count/byte/rate/output/expiry boundaries also have fresh frozen offline coverage, not a claim that every timing limit waited15minutes natively.

Observed maxima:2 workers, input queue32, output queue1; configured queues32. Intentional bounded QA main-thread stalls with no running trial establish actual expiry and queue rejection, and leave business event_sequence unchanged. The live native sentinel `task30.qa.forbidden` receives both local positive controls and zero network events. This proves the tested WSS path has no client-selected generic Kit dispatch; it does not disable or qualify NVIDIA's separate stock relay.

Three explicit production-client disconnect/reconnect plus actual public extension disable/enable cycles pass: active-HMI reset; saved m8/localreset/stale-session denial; abort. Old generations release workers/socket/acceptor/subscription; desktop service survives; one new owned acceptor/subscription is observed. Five measured gateway releases including permission changes take0.609–0.625s. Local reprepare invalidates old session. Stage loss closes old service/session; reopening borrows the editor's genuine replacement service. Final fresh select/prepare/START/RESET confidence passes deterministic zero-time/transient cleanup and current same-owner identity. Adversarial output scan checks64 text artifacts for the real ephemeral grant and finds none.

## Final integrity and scope

final_cleanup.json confirms all three naturalexit0 processes, zero remaining owned/pinned-runtime/diagnostic-Node processes, zero port19443 listener, no forced termination, credentials removed, stages closed unsaved, preexisting processes untouched. Source USD hash remains `22ec6c5951943de46c3c1cacf11971486def1b31194f1ee241dc12b9d20a1266`; all19 candidate source hashes match the approved checkpoint. Prior cycle0/1, Research, Task4/Task3 and unaccepted Task2 evidence remains immutable. QA did not change production/science/governance/vendor settings or commit/push/merge.

No required current-task case remains NOT_EXECUTED. Browser/headset/media remain explicitly NOT_EXECUTED under the frozen Node control-channel alternative; offline START exception provenance is explicit and Root-admitted within unchanged scope. This PASS permits Root's normal packaging/manual acceptance handoff, not Task5 merge or researcher acceptance. Evidence summary: runtime_summary.json, final_cleanup.json, source_checkpoint_after.json, start_exception_probe.json and raw run directories.

