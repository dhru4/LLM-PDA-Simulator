# Manual head scale assessment r1

Read-only assessment, 2026-10-04. No code, settings, runtime control, or launch. Existing owner override only; no further cycle authorized by this finding.

## Captured facts

Run `qa/manual_normal_owner_1/runs/20261004T014035473131Z-107b3b801d124002b16fc19a31a0375f`: baseline and rotation ordinary head translation is [0,1.7000000476837158,0]; final translation phase is [18.936721801757812,1.7000000476837158,2.886035680770874]. Validity196623, native displayTrue, one initial view and calibration, same driver anchor. Final 3x3 differs from rotation-phase 3x3 because owner also used Up Arrow: final eye-image difference cannot establish translation-only visual effect or gain.

`native_evidence.json.resolution_snapshots`: before public start native token scale/factor=1.0/float and scale/relative=True/bool; after public start factor=1.0/float and relative=False/bool. Public native locations are exactly /xr/scale/factor and /xr/scale/relative. Candidate extension.py33 specifies those values. Profile raw scale/value1.0 is separately authored by candidate; it is not an independently invented native token.

All three small head_*_ready.json snapshots report physical_to_virtual linear rows approximately [-1,0,0], [0,1,0], [0,0,-1], translation [30,180.3000030517578,-64]. Thus the observed mapping has unit scale, not100. Scene highway_v4_physics.usda35 declares metersPerUnit0.01, Y-up38.

## Public contracts and version limits

Current installed core109.1.0 wrapper `D:/ov/kit-app-template-llmpda-1103/_build/windows-x86_64/release/extscache/omni.kit.xr.core-109.1.0+00c488ae.wx64.r.cp312/omni/kit/xr/core/scripts/xr_class_wrappers/xrcore_class_wrapper.py:413-439` documents physical-to-virtual transformation including anchor pose, anchor-to-origin pose and scaling. Coordinate getters151-169 distinguish XR and stage systems; input wrapper get_pose135-156 may be smoothed and separate virtual-world getter172+ returns virtual coordinates.

Official NVIDIA [core concepts](https://docs.omniverse.nvidia.com/xr/omniverse-spatial-docs/latest/development/core-concepts.html), coordinate sections274-355, explicitly declares physical/real-world units metres, get_pose real-world metres, and get_virtual_world_pose USD stage coordinates. The measured ordinary descriptor is the same public device-pose family, not a gaze/world-pose claim. The wrapper itself does not independently repeat the descriptor units, so metre interpretation relies on this public system contract; retain that provenance.

Public shipped NVIDIA reference `C:/Users/Dhru/AppData/Local/ov/data/exts/v2/omni.kit.xr.ui.window.profile-a08e8e2aa86e9dc4/omni/kit/xr/ui/window/profile/menu/xr_menu_scaling_frame.py`:59 defines Scale1:1=(relativeTrue,factor1);71 Centimeters=(False,.01);72 Meters=(False,1). Lines111-121 label XR metres/unit and compute factor*stageMPU only for relativeTrue. Lines140-146 convert absolute factor to factor/stageMPU for the UI scale value. Its config/extension.toml2 is109.0.0, with core>=109.0 dependency; this is reference source, not an enabled109.1 UI dependency or a runtime implementation dump. Current109.1 public XRTokens.h571-572 retains scaleFactor/scaleRelative token names. No UI extension was added or invoked.

## Interpretation and acceptance limit

Under the documented physical-metre interpretation, horizontal displacement magnitude is19.15538134697016 metres. Applying the actually captured unit-scale mapping yields19.15538134697016 stage units, or0.1915538134697016 scene metres using the authoredMPU. This is an evidenced100-fold mismatch relative to metric1:1 physical head translation; it is more concrete than the owner's qualitative small-effect report. It does not prove every rendered-eye sample's exact camera position because native virtual head/eye poses were not independently captured in these snapshots.

Rotation and nonzero ordinary head translation are established; isolated translation image response and metric1:1 rendered gain are not established. Do not declare those acceptance requirements PASS from image change, invent a tolerance, or reinterpret the source units. No scale correction is implemented/approved here. A future narrowly authorized correction could use the supported relative1:1 semantics and verify actual XR coordinateMPU, physical-to-virtual gain and virtual head/eyes against unchanged stageMPU, with isolated translation and source/ownership cleanup. That requires Root/owner routing after the current independent QA outcome; this finding does not authorize another launch/cycle.
