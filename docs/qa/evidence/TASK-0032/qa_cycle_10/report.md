# TASK-0032 cumulative QA10 — FAIL

**UNKNOWN**, first failed Tier2: `media_native_healthy`. Pre-scene startup waiting now passes, but after the approved scene opens the public diagnostics report settings_write/settings_readback failure and cleanup_failed=true. No enrollment request, browser attempt, selection/trial command, retry or production repair occurred. The earlier QA8 signaling failure remains open.

## Observed boundary

At23:31:43.124UTC before QA scene-open, status is zero-owned/nonfailed; diagnostics are waiting_root, no first failure, scene_admitted=false and cleanup_failed=false. The approved highway stage then opens; targeted current viewport two-frame barrier and exact public StageState.OPENED/root checks pass. Same sole editor service, EMPTY/no preseed and v4 gateway pass. Registry contains cloudxr and cloudxr-webrtc.

At23:31:52.236UTC after the render barrier, status reports profile_owned=false, anchor_owned=false, stopping=false, failed=true, setting_count=0, calibrations=0. Diagnostics: phase=failed, failure_phase=settings_write, failure_reason=settings_readback, scene_admitted=true, cleanup_failed=true. Admission snapshot23:31:52.276UTC repeats these facts; actual49100 listener query returns an empty list. Runtime readback is system. `media_native_healthy` fails at23:31:54.085UTC. No native_ready/admission marker was published and no operational WebRTC profile/listener success is claimed.

Production source retains the first failure before terminal cleanup. The finite diagnostic identifies the write/readback boundary but does not expose the setting path, requested/returned types/values, caught exception or cleanup branch. No guess about an empty array, specific setting, timeout, renderer or SDK is promoted to cause. The later public status/diagnostic becomesNone after ordinary extension disable; that observation does not erase the earlier cleanup_failed=true and is not media clean-shutdown proof.

The parent-owned public ParticipantServer.get_media_outcomes snapshots at startup, observed changes and before/after HTTPS shutdown all contain zero counters and no attempts. Thus no media route admission, upstream connect/status or downstream101 occurred. This is diagnostic evidence of no attempted browser signaling, not resolution of QA8. Trusted default TLS HTTPS200 and safe served security headers are retained. Operational command journal contains only its header; no audited mutation.

## Validation and preservation

Independent frozen gate READY105; external canonical5ba451b66c3a12edc94310dfafd8e1762fdef9147c81763c88b83a66d52c783a and source51 timing-repair checkpoint9c6217cdc002b29187a74ba6180ca7e013843540a14319af2b39bf28c1d86f3c verified. Exact approved five changed files; other46 remain unchanged. Four existing conservative command fingerprints INVALIDATED and rerun fresh: project, USD, full495 Python tests and build PASS. JS44 PASS_REUSED through identical existing fingerprint/runtime facts, with explicit provenance. No retrospective map narrowing or old native factory PASS inherited.

QA-only helpers frozen before launch: zero-owned waiting, exact approved OPENED stage, public copied media status/diagnostics, registry/readback/PID-owned listener, bounded parent-owned signaling snapshots and existing render/ownership cleanup. Before/after runtime/profile/config/input fingerprints retained without exclusions. Source51, protected6777/preexisting1052/acceptedTask6raw1381, refs/index, all1077 prior QA files, portable-probe12 and current offline33 seal unchanged.

## Cleanup and blocking gaps

Kit35852 and HTTPSparent29108 exited naturally; Kitexit1 explicitly signals the failed assertion. HTTPS shutdown returned. Native checks:21 passed,1 failed. External teardown observed XR inactive, current same-context two-frame barriers, runtime system unchanged, gateway worker/writer/subscription release, audit claim release, stopped timeline and unsaved stage closure. Scene SHA22ec6c5951943de46c3c1cacf11971486def1b31194f1ee241dc12b9d20a1266 unchanged. Existing extension-reference and renderer-frame-in-shutdown warnings remain in raw logs. No assertion suppression or forced exit.

Identity cleanup confirms no owned processes/listeners19443/19444/49100, no kills and no owner process touched. Exact matching ephemeral control/interface/proof removed; temporaryDproof absent. Persistent CA/leaf cert/key/trust unchanged. Browser and Meta windows were not touched. These successful external cleanup observations are distinct from production media cleanup_failed=true; do not claim that media cleanup passed.

Required operational WebRTC profile/listener, actual authenticated signaling, decoded cockpit/highway BOTH XR views, simulated head-look/pinch catalog/PREPARE/START/completion/RESET/EXIT-ABORT/reconnect, separate actual installed Meta native tier, remaining native baseline/compatibility/audit faults, security/edge and final confidence are NOT_EXECUTED and block PASS. No physical-headset or real-hand/eye claim.

Proposed next plan for owner/Root review: inspect public Carb setting-write/readback types and the exact plan token/value contract with bounded allowlisted observations; distinguish the first failing operand from subsequent cleanup failure using retained timing/public APIs. Preserve guards and do not normalize, weaken or bypass them speculatively. After an approved correction and fresh gate, re-establish native readiness and continue the still-open QA8 signaling path. This is a proposal only: no additional probe, implementation, retry or automatic11. HUMAN_REVIEW_REQUIRED. Full raw logs and safe diagnostics remain under browser_run.
