# TASK-0032 cumulative10: startup admission and signaling evidence

RECOMMEND_DESIGN_REVIEW. Owner-approved single chain; no automatic11. Research did not edit production/tests, launch Kit/browser/OpenUSD bindings, change settings or retry XR. All51 sources match repair_09 checkpointcf2f0b234f3ce5729a970f0203c3149c3713a5cea0fb1f437f66d4aa6f950511. Frozen105/externalcanonical5ba451b66c3a12edc94310dfafd8e1762fdef9147c81763c88b83a66d52c783a unchanged.

## Evidence, not a retroactive cause claim

QA9's first pre-scene status is failed=true/profilefalse/settings0, runtime system. The preceding log identifies anonymous World0; the actual exception was discarded. Current MediaOwner.update passes every non-None stage into strict resolve_view; any exception closes/latches the owner before later approved loading can recover it. An offline reproduction of the current source with a public-shaped anonymous root reaches exactly that six-scalar status, without a setting/profile/anchor mutation. This demonstrates a source startup defect consistent with QA9; it is not proof of the historical caught branch. The reproduction used USD doubles and a cleanup-barrier double, no native rendering or QA acceptance.

Preserve QA8 separately: real public sdk_stream_stopped code0xC0F22202, stateInitialized, stream_startedfalse, sessiontrue and cleanupcomplete. Repair09 demonstrated Native/WebRTC factory mismatch and corrected it; endpoint serverAddress/serverPort/secure/resourcePath consumption was proven against exact SDK6.1 and public docs. Neither this startup defect nor factory registration establishes the old failed signaling hop or a successful handshake. No codec/version/Meta/browser/TLS speculation or endpoint rollback is proposed.

## Narrow startup admission

Before any media acquisition, wait without settings/profile/anchor/world mutation when there is no stage, an anonymous root or a non-approved root. Waiting is explicitly not accepted/ready. Only the exact contract root qualifies; use public Sdf layer anonymous/realPath and resolved approved root comparison. Never admit by basename, anonymous tag or invented prims. Once that root is opened, keep the current complete units/role/prim/type/parent/rigid-transform validation; an approved-root malformed scene remains terminal failure, not indefinite waiting or fallback.

In the existing extension's stage-getter composition, use the same default public UsdContext and get_stage_state()==StageState.OPENED before initial validation. OPENING/CLOSING/CLOSED supplies no usable stage. This is an observation of stage availability, not a simulator lifecycle. The installed omni.usd1.18.0 public stub exports get_stage_state/StageState, and its [UsdContext](https://docs.omniverse.nvidia.com/kit/docs/omni.usd/1.18.0/omni.usd/omni.usd.UsdContext.html) and [StageState](https://docs.omniverse.nvidia.com/kit/docs/omni.usd/1.18.0/omni.usd/omni.usd.StageState.html) document these. Opened does not guarantee every asset/render operation; strict scene validation still decides admission. Use [SdfLayer](https://openusd.org/release/api/class_sdf_layer.html) public root identity rather than a private stage handle.

After acquisition, stage closure/replacement, owned setting changes, invalid scene/pose or API errors retain current terminal failure/cleanup. No reopening failed owners, automatic runtime retries, service creation, hidden Prepare/START or new subscriptions. Exactly one same post-update owner and current settings restoration/render barrier remain. Explicit ordinary shutdown/re-enable follows existing ownership release, not diagnostic phase values.

## All plan assumptions inspected

All17 existing setting tokens occur in installed public XRTokens.h/components, including non-persistent profile/gui/layers and translucencyAsOpacityOverride. XRSettings publicly accepts string or (setting,profile) tokens and delegates get_setting_location to its compiled implementation. XRProfile.get_persistent_path caches /xr or /persistent/xr based on persistence at wrapper construction; with false it returns /xr/profile/vr/. request_enable_profile('vr') publicly writes /xr/profile/vr/enabled. These support the existing token/persistence contract, not measured per-token resolutions in QA9.

Keep the exact /xr/persistence/enabled=false requirement, resolved runtime=/xr/system/openxr/runtime, profile path=/xr/profile/vr/, finite allowed resolved paths and uniqueness, before writes; keep exact readbacks and same-owner restoration. Do not loosen guards or replace them with guessed literal settings. Cached prefix from an earlier persistence-true construction remains a fail-closed possibility, not an established defect. All individual resolved values in QA9 are unknown after cleanup. Record a finite plan_resolution failure reason if a guard fails; raw resolved paths or setting values do not enter diagnostic output. Installed source hashes and complete token inventory are in observations.json.

## Finite local native observation

Keep get_media_status's exact six-field schema. Add separate local get_media_diagnostics() in the same extension module, returning None when unavailable or a fresh copied exact five-field record:

- phase: waiting_stage/waiting_root/waiting_open/scene_validation/plan_resolution/settings_write/profile_request/owned_settings/head_read/pose_validation/anchor/stopping/closed/failed;
- failure_phase: null or a member of that phase enum, first failure latched before cleanup;
- failure_reason: null or stage_access/stage_changed/scene_invalid/plan_path_mismatch/settings_operation/settings_readback/profile_request/owned_settings_changed/device_read/pose_invalid/anchor_operation/cleanup_operation/other;
- scene_admitted and cleanup_failed: exact booleans.

At each existing operation assign trusted constant phase/reason candidates; first caught failure retains only those constants. Never retain exception object, message, stack, token/path/value, SDK, stage, service, identity or input. Cleanup cannot overwrite first-failure provenance; existing cleanup_failed remains truthful. Diagnostics are read-only observations, never branching authority. No wire export/UI/console/file sink, callback or subscription. Validate fixed schema/enums at the public copier; reject invalid data as None without affecting runtime or masking errors. Existing six-scalar status, original exceptions/cleanup and fail-closed paths remain unchanged. A native helper can obtain finite before-open/admission/first-loss/cleanup snapshots without private instance inspection.

## Signaling boundary observation, independently necessary

Existing host _route validates exact media origin/auth/query/one-active admission; _proxy connects only fixed127.0.0.1:49100, expects upstream101, accepts downstream101 then relays bounded frames. Generic rejected counters cannot distinguish those boundaries. There is no retained QA8 request/HTTP/upstream outcome; static route correctness does not close this investigation.

Add only ParticipantServer.get_media_outcomes(), a local copied snapshot enabled strictly when existing development_enabled is True. No new route/config/transport/log sink. When false return None and retain no diagnostic attempts/counters. When enabled, keep at most8 first authenticated attempts per server lifetime; excess increments a saturated dropped count and continues original acceptance/resource behavior. Allocate a trusted ordinal1..8, never peer/request identity. One fixed record per attempt is updated in place (not an event queue). Fixed counters saturate at2147483647 for route_seen/admitted/origin_rejected/auth_rejected/query_rejected/active_rejected/dropped; unauthenticated rejection contributes only a fixed counter and cannot fill the attempt records.

Each attempt has exactly: attempt, phase, result, upstream_connected(bool), upstream_status(null or exact int100..599), downstream_accepted(bool). Phase enum admission/upstream_connect/upstream_upgrade/downstream_upgrade/relay/closed. Result enum pending/ok/rejected/connection_refused/timeout/eof/os_error/protocol_error/limit/expired/stopped/other. A terminal failure retains its originating phase; success transitions can advance. The connected/status/accepted fields preserve actual completed milestones after terminal relay closure. Use typed public socket timeout/connection errors or trusted branch constants, not arbitrary exception names/text or status coercion. upstream_status only reflects an actually parsed public response; upstream/downstream101 alone never means decoded media. Record downstream_accepted only after the existing101 send completes. No raw URLs/query, cookie/grant/proof, headers, error strings, response bodies, frames or payloads.

Update under existing ownership lock; copies contain only scalars/new lists/dicts, total snapshot maximum4096UTF8 bytes. Bound first8 retention/counters and guard diagnostic updates so unavailable/failed instrumentation cannot alter authorization, socket closure, acceptance or original errors. Do not inspect client/SDK private methods or change any handshake/header/relay semantics. The parent QA helper already owns the server instance and can sample this local method at readiness/first boundary/final shutdown into new QA evidence; no remote diagnostic endpoint is needed.

## Exact five-path proposal and tests

Root approval required before implementation:

1. app_exts/llmpda.xr.participant/llmpda_xr_participant/media.py: pre-acquisition root admission, first-failure phase/reason observation, unchanged strict acquired validation/cleanup.
2. app_exts/llmpda.xr.participant/llmpda_xr_participant/extension.py: public opened-stage getter and separate validated copied diagnostics accessor; preserve six-scalar status.
3. tests/test_xr_interface_composition.py: preserve all current cases and add/extend focused startup/diagnostic cases below.
4. tools/serve_xr_participant.py: exact-development-only local bounded proxy outcomes, no signaling behavior/policy change.
5. tests/test_xr_interface_web_host.py: actual verified-TLS/Sans-I/O tests of safe outcomes and unchanged acceptance.

Other46 sources remain exact, including browser/vendor/CSP/copy/control/service/science. No production document needs altered behavior wording or historical evidence rewriting.

Focused case names:

- test_media_waits_zero_owned_until_exact_opened_scene
- test_media_approved_root_malformed_fails_and_never_reopens
- test_media_owned_stage_loss_is_terminal
- test_media_plan_guards_and_first_failure_diagnostics_are_stable
- test_media_diagnostics_copies_fixed_scalars_without_changing_status
- test_media_diagnostics_never_mask_settings_cleanup_failure
- test_media_outcomes_disabled_by_default_and_snapshot_is_copied
- test_media_outcomes_record_admission_connect_upgrade_and_rejection_without_secrets
- test_media_outcomes_cap_attempts_and_do_not_change_acceptance
- test_media_outcome_shutdown_and_relay_completion_are_truthful

Composition tests must include None/anonymous/non-approved/opening->exact opened stage, zero mutation/one enable, approved-root bad units/roles/prims/matrices, resolved-path/persistence/duplicate/readback guard failures and cleanup before/after partial writes, closed/replaced acquired stages, stale/re-enable ownership and fixed copied schema/getter failures. Preserve real targeted render barrier assertions. Web-host tests exercise no route/auth/origin/duplicate/oversize relaxation, actual upstream connection refusal/timeout/HTTP rejection/malformed response versus successful101, clean relay/shutdown, bound8+overflow, fresh-copy/redaction and diagnostic failure injection without changing outcomes. Do not weaken old tests to classify a failed acceptance as a successful diagnostic.

## Fresh independent QA, no free probe

After unchanged frozen105 readiness: before-scene media waits without failure/ownership; after exact opened driving scene, fully validated owner selects cloudxr-webrtc, nonfailed profile ownership and actual PID-owned49100 listener. Capture separate native diagnostics if any plan/API failure occurs; registration/readback alone is insufficient. Old native startup/media receipts are invalidated by these relevant changes; other reuse requires independent exact dependency proof.

Only after native admission, one normal authenticated IWER browser attempt. Correlate the copied host outcomes with existing bounded browser SDK loss/stream receipts and finite helper UTC observations (no synchronization claim). Require actual frontend admission, upstream connect/101, downstream101, SDK Connected/stream-start and actual decoded cockpit/highway in both XR views. A rejected hop remains an actual failed tier with exact finite evidence, not PASS because diagnostics worked. Proceed to simulated head-look/pinch selection->Prepare->START/completion/RESET/EXIT/ABORT/reconnect and all remaining security/edge/confidence only after earlier gates pass. Separate actual installed Meta OpenXR Simulator native tier remains mandatory; IWER is not its substitute and no real-hand/eye/headset claim is made.

On any new error, stop and propose the next plan for owner review; no automatic11 or diagnostic-free retry. Preserve natural owned cleanup, deterministic source/settings restoration, all prior seals, accepted evidence and authorizations. No commit/push/merge/PASS/manual-acceptance claim. Startup admission fixes a demonstrated source boundary; actual historical causes and end-to-end operation remain subject to these fresh gates.
