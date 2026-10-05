# Additional4 QA preparation — no execution or verdict

Authority: manifest section71 and `../orchestrator/owner_authorization.md`. Exactly one additional cycle, focused first on the desktop authored-camera failure, then existing unfinished Task3 QA. Original3/3 and additional1/2/3 failures remain immutable. The2556-file snapshot is `../prior_task3_snapshot.json`; future admission/closeout must preserve it. This preparation launches no tests, gate or native runtime and changes no production source.

## Established failure boundary

Prior run `20261004T055830377193Z-51ef5ff7406c453d82e278f707745efd`, Kit6532, normal desktop/no XR adapters, exact `ego_automation_test / fixed_visual_only`:

| Boundary | Actual observation |
|---|---|
| Prepared full source, 2026-10-04T05:59:03.376083Z | DriverCamera authored ISO default100, composed100, timeline paused |
| Prepared world read,05:59:03.394530Z | Authored default100 and DriverCamera local transform preserved |
| Two ordinary paused update guards,05:59:03.507423Z and03.639074Z | Trial time0 and paused verified; ISO **not sampled** at these guards |
| Guarded public run returned,05:59:05.117186Z | Public runtime running; no synchronous ISO read captured |
| First playing read,05:59:05.198210Z | Trial1.60963s, authored ISO default absent/None, composed100 and camera local transform unchanged |
| Post-ABORT and post-service full raw USD | Exact `float exposure:iso = 100` becomes `float exposure:iso`; deletion survives cleanup |

Thus the observed loss interval is05:59:03.394530–05:59:05.198210Z. It includes the two paused updates, the public binder's pre-control inventory, public run and first playing update. The evidence does **not** locate the writer or prove synchronous run caused the deletion. The log's05:58:52Z mapping of `/rtx/post/tonemap/filmIso` to `OmniRtxCameraExposureAPI_1.exposure:iso` establishes a configured mapping, not causal attribution. Desktop effective `saveUsdAttributes=True` was observed. Source disk SHA22ec6c5951943de46c3c1cacf11971486def1b31194f1ee241dc12b9d20a1266 is unchanged; loaded authored opinion loss is distinct from saved-file mutation. No Kit1103-versus1102 causality established.

Raw authority remains additional3 `qa/final_extra3_handoff/qa_verdict.json`, `qa_report.md`, `prepared_to_post_abort_source.diff`, and the complete source/typed/log records under its saved-case run. Natural assertion exit1 remains recorded; exact owned processes/endpoints were absent5.219s, ownerMeta preserved. The combined zero-exit gate failure is not a process-leak claim.

## Reuse and invalidation

| Existing proof | Preparation disposition |
|---|---|
| Current affected17 Meta +13 migration tests, project/application validators, Root161 | Historical PASS, source-specific. Reuse unaffected predicates; rerun changed artifacts/required successor gate after actual approved design. No successor readiness claimed now. |
| Prior full384 units, USD validator, deterministic build, existing dryruns | Preserve historical PASS and dependency/source receipts. Only design-relevant invalidations rerun; no broad default replay. |
| Additional3 moving_ego_acceptance_4 scoped carry/reconnect PASS239 | Candidate9f5f/core109.1/PhysX110.3.2/Kit110.3/source dependencies pinned; genuine six eye images, exact ego anchor/DriverCamera view, fixed head, two candidate-owned initializations,19 settings,3 callbacks and natural0 cleanup. Eligible for reuse only if relevant effective XR configuration, adapter, runtime/dependency/source facts remain unchanged. |
| Earlier actual frontend/stereo/head rotation and scale-corrected translation | Preserve exact native/front-end/owner input provenance. No new manual input by default; any necessary input requires owner approval. |
| Additional3 desktop_after_moving_anchor_1 scoped PASS24 | Valid historical basic play/stop/reopen/ISO/graph/natural0 proof; it does not cover the failed public full-trial transition. Invalidate only affected desktop routing/startup/source predicates if correction changes them. |
| Failed saved case0 | FAIL, not reused as complete-case PASS. First affected check after fresh readiness. |
| Existing12 saved complete cases | All remain unfinished: eight scenarios with fixed_visual_only, three m8 alternate Conditions, m7 explicit selected-Condition retention with rawNone. Resume only uncompleted affected cases with immutable checkpoints. No C/P/L/provider campaign. |

The XR app explicitly overrides desktop `saveUsdAttributes` toFalse while depending on llmpda.sim0.1.1. A prospective desktop correction still needs exact static/effective-config dependency review before XR proof reuse; matching an intended setting alone is insufficient. No either-setting allowance or source-default rewrite is proposed.

## Minimal diagnostic, only if Research/Root requests it

Reuse the reviewed desktop wrapper/public zero-owner binder/exact first saved inputs and unique absent developer session. Default current application/runtime/child environment; no XR, settings toggles, camera/default writes, new subscriptions, tracing hooks or private APIs. Root must approve concrete probe and bounds before any launch; current preparation is not dispatch.

Capture small typed ISO snapshots at: opened/warmed source; post-factory; post-prepare; each of the two ordinary paused drain updates; immediately before the **guarded control request**; synchronous return; and at most three ordinary playing updates. Label request versus actual method-entry timing honestly because the binder performs its existing inventory before the public method. Each snapshot records composed/default HasInfo/value, layer identity/edit target, paused/playing/public trial time, unchanged local camera matrix and existing effective source-routing/filmIso values. No synthetic dt or shortened saved trigger. Full detached source text before transition and at first loss/bounded end is retained before any raising comparison.

On first actual loss, ordinary public ABORT at next main-update boundary. Independent logger/service/callback/loaded source/disk/stage/process observations must finish even when the first invariant fails. Original30s actual-quit process/endpoint deadline, no forced-PASS or manual restoration. Exact owner frontend admission and known chronological PID-reuse guards remain. Missing fields/API errors remain explicit. No new render/carry/manual campaign in this investigatory run.

## Post-design affected acceptance

Only after reviewed Implementation plus a fresh frozen successor PRE_QA_READY with independently supplied trusted digest: verify exact scope/reuse; independently rerun affected offline assertions; rerun failed authored-camera transition first; proceed to the existing12 saved semantic/HMI/event/reset/log cases only after it passes. Preserve each successful case checkpoint so a QA-only collector correction does not replay completed cases. Actual normal controller/PhysX/traffic source-value attribution remains required; no key-match equivalence, numerical tolerance, source normalization or scientific modifications. Finish only current desktop/XR checks invalidated by the actual correction. Overall PASS still requires all original applicable criteria; no partial proof or unexecuted complete-case criterion becomes PASS.
