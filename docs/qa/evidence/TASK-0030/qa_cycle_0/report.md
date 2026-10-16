# TASK-0030 initial independent QA cycle 0

**FAIL — UNKNOWN.** Tier2 clean application shutdown failed with a native carb tasking assertion. Stop at the first failing tier: Tier3 participant feature/full regression and Tier4 security/lifecycle/adversarial remain NOT_EXECUTED. No candidate repair or additional native test was performed.

## Independent admission and Tier1

Root supplied the external read-only task30-xr5-preqa-anchor.json and independent canonical SHA256 `2f468625d90d428190e043a040d6a6ef36cbc293c56066ab0e7beaab0ddf1eb1`. QA reran the unchanged deterministic gate with authorized read-only installed-runtime access: PRE_QA_READY,72 obligations PASS, no failures. Evidence: pre_qa_independent.json.

Implementation checkpoint-after-02.json file SHA256 independently matches `01907d44a1de5a854fb066536caa5ea2b1f97d7e22cb341bec018319864c3268`. Its19 source paths match before and after QA; source_checkpoint_before.json/source_checkpoint_after.json retain exact hashes. Baseline commit is3d071404066b6849c418d2b956b7f9f753851a9f and task branch codex/xr-task-05-status-scenario-selection. No prior-task PASS or checkpoint was reused as current validation.

Fresh Tier1 PASS: validate_project, validate_usd_paths scenes/highway_v4_physics.usda, unittest discover (433tests), build_extension, and both legacy/participant productionJS test suites (11tests). All commands exit0; exact commands/durations in tier1.json and full adjacent logs. Full Python run44.139s. QA helpers were copied/adapted only into this new evidence directory and frozen before native launch in helper_checkpoint_smoke.json.

## Failed native smoke

Run: `smoke_694fc85493674a28935233f46da67d92`. Owned Kit PID33088, created2026-10-07T05:23:17.074124Z, pinned Kit110.3 (`110.3.0+feature.371399.00c488ae.gl`) via accepted application/provenance/launcher composition. Original scene highway_v4_physics.usda and ego `/World/WizardVehicle1/Vehicle` opened. No media/headset/browser claim.

Operational assertions before shutdown passed: gateway startup/availability; identical editor-owned StudyService; production ParticipantClient v2 hello and exact safe status fields over verifiedTLS; existing local service prepare_warning/start/reset; gateway workers0 and subscriptionNone; borrowed service remains alive; timeline stopped and QA stage closed without saving. Nodev24.19.0 used `C:/Users/Dhru/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/bin/node.exe` with playwright-core1.62.1 diagnostic ws constructor, exact HTTPS Origin, compression disabled, and ephemeral public CA through NODE_EXTRA_CA_CERTS. No TLS bypass or persistent trust change. The v2 client disconnected view was also recorded.

Expected: after owned gateway/stage cleanup and APP.post_quit(0), Kit exits cleanly without native assertion or surviving owned process.

Observed: native.json records all14 operational assertions PASS and quit.json records post_quit code0 at2026-10-07T05:23:24.719652Z. Then console.log/kit.log record:

```text
2026-10-07T05:23:24Z [7,539ms] [Warning] [omni.kit.xr.core.plugin] Frame scheduled for rendering while in shutdown, canceling frame!
2026-10-07T05:23:24Z [7,695ms] [Error] [carb]
C:\g\413889743\rendering\_build\target-deps\carb_sdk_plugins\include\carb\tasking\TaskingUtils.h(367): __cdecl carb::tasking::TaskGroup::~TaskGroup(void)(): Assertion (empty()) failed: Destroying busy TaskGroup!
```

Kit remained alive more than50s after post_quit. Requested code0 is not a successful process-exit receipt. QA terminated the stuck owned process only after preserving its identity and full logs; resulting process exit4294967295 reflects forced cleanup, not natural success. Exact owned child identities were telemetry PID17772 (birth05:23:17.766818Z) and pinned-runtime Python PID12068 (birth05:23:19.708147Z). The precise assertion cause and candidate relationship are unestablished. The preceding XR frame warning is correlation, not a proven cause. Recommend UNKNOWN and bounded Research investigation of public native shutdown/lifecycle ordering; no speculative core/vendor/private-API repair or accepted-evidence reinterpretation.

Reproduction inputs: run_native.py smoke and native_smoke.py/smoke_client.mjs at frozen helper hashes; private protocol_version2 configuration, saved m8/no_warning demo with unique synthetic QA30_PRIVATE context; accepted pinned app/profile; fresh ephemeral credential directory. Current-task diagnostic fixture and saved-condition hashes were independently checked by the wrapper but no diagnostic trial was executed in Tier2. Existing local runtime calls use the editor's sole owner and close the QA stage before post_quit.

## Objective coverage and cleanup

| Requirement group | Result / evidence |
|---|---|
| Frozen authority/checkpoint and four commands/JS | PASS; gate72, source19,433Python/11JS |
| Native scene/same service/v2 verifiedTLS smoke/local start-reset | Operational assertions PASS; smoke native.json/client.json |
| Native clean application shutdown | FAIL; carb TaskGroup assertion, stuck process, forced_cleanup.json |
| Exact all reply families, catalog/selection/repeat/loadfailure/freshness/permissions/terminal projection | NOT_EXECUTED; blocked after Tier2 |
| Full native TOR/HMI/complete/reset/abort regression | NOT_EXECUTED; only minimal local start/reset smoke executed |
| WSS adversarial bounds/replay/live sentinel/three lifecycle cycles/stage recovery/confidence | NOT_EXECUTED; blocked after Tier2 |
| Browser/headset/media | NOT_EXECUTED; excluded by current admitted Node control-channel alternative |

Full raw console/Kit/client logs, launch inputs, process inventories, public certificate fingerprints, assertion and cleanup receipts remain on disk in the run directory. No credentials/grant values are logged. final_cleanup.json independently confirms no remaining identity-matched owned process, no port19443 listener and ephemeral credentials removed. No preexisting user process was terminated. Source USD hash before/after is `22ec6c5951943de46c3c1cacf11971486def1b31194f1ee241dc12b9d20a1266`; all19 candidate hashes unchanged. Prior Task4/Task3/Task2 evidence untouched. QA updated only this task's section10. Root owns failure routing/repair counting; no commit/push/merge or acceptance action.
