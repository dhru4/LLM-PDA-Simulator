# Controlled initial driver view — diagnostic only

`RECOMMEND_DESIGN_REVIEW`: one supported, bounded initial-view experiment before any production correction. No production source/test/settings/dependency edits are proposed here; original141 gate and all prior failures stay preserved. This remains owner override1/1. Research has not launched or operated native XR.

## Actual evidence and inference limit

Unchanged run `qa/submission_diagnostic_1/runs/20261003T225808267821Z-690931666799492b9022d29b6056eafc` had three public anchor snapshots: empty path and physical-to-virtual None, including two stable session65537/head-valid196623 observations. All displayFalse/calibration0, viewport updatesTrue. Complete public graph221enabled/233installed verifies renderer/Hydra/usdrt/core109.1/OpenXR109.1/CloudXR6.0.8 and **no** livestream.webrtc/app. Both Meta layer calls timed out6s, so layers remain UNKNOWN. Registered eye LdrColor1680x1760 is not color submission proof. Signed diagnostic source/settings/cleanup results and raw failure remain intact.

Current public wrapper `.../omni.kit.xr.core-109.1.0+00c488ae.wx64.r.cp312/omni/kit/xr/core/scripts/xr_class_wrappers/xrcore_class_wrapper.py:413–431` directly calls the native transform getter and maps an empty result to None. There is no Python display check. Native implementation/return gating is not exposed in the installed public source inspected; thus None neither proves nor excludes a native display dependency. Empty path alone is compatible with scene-origin mode. Do not infer a proven initialization cause.

The independent source lead is exact reference **ordering**: cached official ui.window.viewport109.0 reference calls public anchor reset/teleport after XR/profile/viewport enable without requiring displayTrue. Current adapter waits for displayTrue before any initial-view request. Current109.1 public `schedule_teleport_to_view(stage_anchor,view_pose)` explicitly schedules stage anchor and initial view so the user's camera matches that view; it declares no displayTrue prerequisite. `anchor-lifecycle-source-comparison-r1.md` preserves exact old-reference version/hash/lines and current API semantics. This supports a controlled initial-view test, not a blanket guard removal, full UI addition, or proof that it will recover output.

## Admission and sole QA-owned operation

Use the unchanged candidate, current device/profile, same process-local runtime and full source/ownership guards. No trial motion, head movement, persistent/runtime baseline setting changes, new modules, sample build, layer toggles or extra native instance.

Create one owned main-update observer with `order=-1`, unique name, before candidate's default-order0 observer executes each update. Current project subscription uses default0. Public Carbonite `create_subscription_to_pop(fn,order=0,name='')` supports lower-order-first, including negative orders; verify actual installed signature/order with public `get_subscription_to_pop_order` if available, never change the candidate subscription order. This permits first output observation before a possible existing candidate calibration call. Own/release this extra observer, no monkeypatch/vendor interception/event pumping.

Admit exactly one scheduling attempt only when all hold on the same main update:

- Public candidate `get_status()` says viewingTrue, stoppingFalse, shutdownFalse, cleanup_errorNone, calibration_count0, owned_anchorFalse, intended ego.camera driver path; no private field access or writes.
- Public XRCore is_xr_enabled and is_xr_viewport_enabled are exactTrue; current_profile_name is `vr`; actual display is exactFalse before the controlled operation.
- Public OpenXR session handle is a positive integer (not bool), unchanged from the preceding observed sample; same stage/context/root/edit target and approved source closure. No external XR owner, stage replacement or unexpected ownership transition.
- Head device `/user/head` is present and its public ordinary `get_pose_desc()` has integer validity flags with position/orientation valid `(flags & 3)==3`; validate finite rigid4x4 through the pinned existing driver helper. No raw/gaze claim or fake pose.
- Reuse the exact hashed Task2 pure driver helper/scene interface, unchanged `resolve_driver_role` with current source root/metersPerUnit, UsdGeom.Camera validation and public world-matrix getter. Resolve the existing `ego.camera`, currently `/World/WizardVehicle1/Vehicle/DriverCamera`; do not hard-code a substitute or author/copy a camera. Validate that driver world matrix as finite rigid4x4.

Immediately record pre-call native handle/device/source/anchor/transform/display/public candidate status and the exact driver matrix. Mark the QA scheduling attempt and cleanup ownership **before** invoking `XRCore.get_singleton().schedule_teleport_to_view(driver_path,driver_world_matrix)`, because a raised exception may follow partial scheduling. Call it once only; no retry/reset/secondQAteleport. Do not call schedule_set_stage_anchor as an additional operation. The API performs transient native view alignment; no headset pose is applied to ego or USD camera transforms.

## Observation, duplicate-attempt attribution and exit

Sample at most three post-call native/public/source snapshots, recording output readiness, physical-to-virtual validity, public bound path, session/head and candidate calibration_count/owned_anchor. The order-1 observer should record first displayTrue with the **pre-candidate-update** public status; if observation ordering cannot be verified, do not claim first recovery preceded candidate calibration.

The unchanged candidate may schedule its existing once-only calibration teleport if display becomesTrue. Do not hide, intercept or prevent that via private flags: record the public count/ownership transition and distinguish **one QA attempt** from **one possible candidate attempt**. This experiment therefore does not certify the production once-per-connection obligation. First displayTrue while calibration_count0 narrows the recovery to the controlled operation; real both-eye images/Meta visible scene are still mandatory for color proof. Any image collected after a candidate attempt must retain that attribution. An effect establishes a supported correction candidate, not final acceptance; subsequent implementation must make exactly one initial teleport in total and separately wait for output success.

Queue existing approved hmdLeft/right native color captures only after actual displayTrue, bounded by the original deadline. Use the approved compositor record/Root inspect-only visual observation only within remaining time; no queued capture while displayFalse. No further layer RPC is necessary merely to reproduce its prior timeout. Preserve any unavailable visual evidence explicitly.

Stop by45seconds from activation (never exceed50), independently of output. Call the candidate's **public** stop_viewing and await its returned teardown task; do not read or set private flags. If the candidate public status showed owned_anchorTrue, its existing native-inactive detach must be observed before the QA ownership receipt is discharged; record that it cleared the shared anchor. If it never adopted anchor ownership (black/calibration0), QA retains its own receipt and, **only after native XR is actually inactive in the exclusive owned run**, calls public detach_stage_anchor once to clear its own scheduled anchor. No detach while XRactive or after an unowned external-session change. If inactivity/ownership/source identity cannot be proved, report cleanupFAIL and retain ownership evidence; do not force-cleanup-asPASS or mutate source to restore it.

Verify source serialized layers/edit target/ISO authored100/composed100/ego-camera/disk closure unchanged throughout and after cleanup; nineteen candidate settings restored/ownership clear, candidate and QA callbacks released, stageclose, natural process and owned-child absence, owner Meta preserved. Unknown, additional or changed source opinions are FAIL. Preserve all original raw results and independent snapshots.

## Decision after the experiment

- Finite transform **and actual scene/color output recovered**, source preserved, safe cleanup: propose narrow adapter/test/doc lifecycle correction with separate initial-attempt state and output-success state; keep exact output/calibration acceptance and loss behavior. No automatic production edit from this plan.
- Transform becomes finite but displayFalse/black persists: record negative display result; no anchor-order production fix is justified as streaming repair.
- No effect or operation rejected: preserve negative/contract evidence and ask NVIDIA for the supported initial-stage/color-submission contract on the exact stack; no fullUI/private/native scheduling fallback.
- OutputTrue without actual scene or cleanup/source proof: incomplete diagnostic, no acceptance or causal cure claim.

Primary public event source: [IEventStream](https://docs.omniverse.nvidia.com/kit/docs/kit-manual/109.0.6/carb.events/carb.events.IEventStream.html); shipped current declaration is `D:/ov/kit-app-template-llmpda-1103/_build/windows-x86_64/release/kit/kernel/py/carb/events/_events.pyi`, C++ contract `kit/dev/include/carb/events/IEvents.h`. Current XR public getter/teleport declaration and pinned cached reference ordering are the version-specific API basis; no native/private implementation inferred.
