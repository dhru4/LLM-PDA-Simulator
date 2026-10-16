# Warning placement proposal — review only

**RECOMMEND_DESIGN_REVIEW. No implementation, trial or new repair cycle is authorized by this report.** Source54 remains unchanged. Owner requests the proposal and remaining Task7 summary, then stop.

## Observed issue

I inspected `qa_cycle_16_resume6/browser/warning_paced_10.jpg` and13. Both contain the streamed cockpit/highway and yellow warning text in both decoded XR views. The visible prefix is `TAKE OVER`; the rear-view mirror occupies the area of its right end. The frozen `conditions/fixed_visual_only.json:13` and scientific condition snapshot specify **TAKE OVER NOW**, not a shortened message. QA confirms simulated yaw5/pitch−5 stayed unchanged during the trial; no physical headset/eye claim.

Ledger capture-call brackets: image10 at19:20:05.737–05.789UTC; image13 at19:20:07.237–07.333UTC. These are host screenshot times, not source-frame timestamps. Native samples show actual executed source visibility and owned/nonfailed WarningView while XR display is enabled. Thus warning delivery is now demonstrated, while full-message readability fails at the tested pose. The screenshots strongly support mirror occlusion; they do not establish a complete renderer-depth model or visibility across other poses.

## Smallest proposed adjustment

`app_exts/llmpda.xr.participant/llmpda_xr_participant/warning_view.py:53–59` uses the existing public `XRPrimPathTransformBasis(camera)` and local scene transform. Move only the vertical offset from **+0.15m to−0.10m**: `(x,y,z)=(0,−0.10,−1.0)` meters relative to the admitted DriverCamera. This lowers the text25cm from its current mirror-height location, aiming below the mirror and above the compact participant panel. Retain existing `meters_per_unit` conversion, depth1m, width0.70m/height0.14m,800×160 widget, font64, centered yellow text, word wrapping and exact source text.

This uses the already installed/pinned public renderer transform supported by the vendor's `test_primpath_transform_basis.py:55–60`; no new rendering API or dependency. Preserve camera/stage/service identity checks, post-update ownership, executed-HMI visibility, expiry/reset/abort clearing and teardown. No WarningPlan, Condition, HMI intensity/timing/text, camera/ego/physics change; no source USD edits, mirror movement, depth-test override, protocol/browser/audio/tactile change. The proposed coordinate is a reviewable view choice, **not a proven pixel clearance guarantee**. Other cockpit geometry, the participant panel or other head poses may still obscure it; fresh focused evidence decides.

Exact proposed production/test scope: only `warning_view.py` and `tests/test_xr_warning_view.py`. Update the existing `test_warning_view_uses_camera_basis_units_and_bright_text_only` to assert `(0,−0.10,−1)` at meter units and `(0,−10,−100)` at centimeter units, with the same scale/widget/style/session-only/root-unchanged checks. No broad new unit battery or synthetic screenshot assertions. Run the affected placement case; independently reuse eligible unchanged checks rather than rerun the whole task.

## Focused QA if the owner approves

One bounded existing diagnostic trial at retained simulated yaw5/pitch−5, unchanged early-TOR scenario/Condition and ordinary selection/Prepare/confirmed START. Reuse supported paced capture (≤12s/24images and current byte limits). Require readable **full TAKE OVER NOW in both decoded views**, no mirror/panel covering any word, then actual native source expiry and decoded clear. Verify view cleanup/root-layer/source bytes and only indispensable admission/cleanup; no optical precision, end-to-end latency or real-hand claim. Preserve older partial-text images and all prior passes. Any new unrelated issue follows report/plan/stop; this proposal allocates no automatic cycle.

## Remaining Task7 status

Current focused evidence establishes stream delivery in both views, simulated input/selection and existing trial execution/clear/reset/clean teardown; it is not full Task7 acceptance. Full-message warning readability remains outstanding. Separate installed-Meta native validation and auditory listening remain outstanding; successful winsound/backend logging alone is not heard-output proof. CloudXR audio and tactile checks are excluded by the owner. QA/Root must reconcile the remaining frozen lifecycle/loss/reconnect/EXIT/security/audit/confidence obligations against exact eligible checkpoints; none is silently waived by this focused placement proposal. Do not replay already passed unrelated checks merely to restate this finding. Final independent full Task7 PASS and later researcher acceptance remain required.

Stop for owner review; no source change or runtime action taken by Research.
