# Meta XR Simulator developer view

Task3 uses the installed Meta OpenXR Simulator through Kit's public system
OpenXR path. This is simulated native VR, with actual stereo rendering and
head/driver motion still subject to independent runtime QA. It is separate from
Task2's blocked CloudXR workstream and has no trial-start or world-write authority.

Kit110.3 viewing is an explicit migration option. The original command constructor
and110.2 app/runtime remain available; the new adapter rejects110.2 viewing.
Use the source checkout and the approved separate runtime:

```powershell
python tools/launch_kit1103.py --kit-root D:/ov/kit-app-template-llmpda-1103/_build/windows-x86_64/release --mode desktop --dry-run
python tools/launch_kit1103.py --kit-root D:/ov/kit-app-template-llmpda-1103/_build/windows-x86_64/release --mode desktop
python tools/launch_meta_xr_simulator.py --kit-root D:/ov/kit-app-template-llmpda-1103/_build/windows-x86_64/release --migration-receipt apps/kit1103/application_provenance.json --dry-run
python tools/launch_meta_xr_simulator.py --kit-root D:/ov/kit-app-template-llmpda-1103/_build/windows-x86_64/release --migration-receipt apps/kit1103/application_provenance.json --start-viewing
```

Both migration modes append the supported `--portable-root` path
`D:/ov/kit-app-template-llmpda-1103/_profiles/task3-1103`. This persistent task-owned
profile separates app data/configuration from the old shared0.1 profile while
keeping normal persistence/load defaults. It retains preferences between runs;
it never copies, resets or repairs the old profiles. First actual desktop or Meta
launch creates an exclusive ownership marker in an absent root; an existing
unowned root or changed marker fails admission. Root/ancestor/marker and unknown
reparse paths remain rejected. Exactly two documented desktop/XR uiapp cache
entries may be Windows mount-point directory junctions to one pinned physical
registry package. Copied directories, other targets/tags and nested links fail.
Admission checks the exact three-file/two-directory payload, hashes/sizes and
rechecks identity/target without following unknown links. The two previously
approved generated-metadata byte orders are the only accepted variants; this
does not establish missing historical archive/license coverage. Detached
admission facts are recorded in migration dry-run/actual-launch output. These
checks detect ordinary changes and provide no exclusive filesystem lock.
Dry-runs validate
only and create no profile. Portable mode still uses some global content/cache
paths; actual applied configuration and token paths require independent QA.

The migration desktop app explicitly selects vehicle110.3.2 with its matching
PhysX/property/demos/UI closure. The complete214-package graph is pinned and the
actual enabled vehicle package/path is a required public runtime peer. Default
input and manual takeover remain native QA requirements. Both migration modes
copy the parent environment and set child-only `OMNICLIENT_HUB_MODE=disabled`;
Meta also retains its exact `XR_RUNTIME_JSON` override. Normal launch waits for
Kit exit; interruption reports that Kit may remain running, without claiming
cleanup completion. Rollback keeps the original110.2 apps/runtime/profile and
does not migrate these new preferences or establish scientific equivalence.

The launcher defaults to `D:/MetaXR/meta_openxr_simulator.json` and the existing
`scenes/highway_v4_interface.json`. It validates static manifest/library/helper
inputs, preserves the foundation XR argv, and enables only the new Task3 adapter.
Viewing defaults off; `--start-viewing` requests activation after a valid source
stage is loaded. It does not open the scene or begin an experiment. The adapter
also exposes local `start_viewing()` and `stop_viewing()` methods.

The child argv includes exactly one `--/xr/persistence/enabled=false` startup
flag. The adapter requires raw persistence to be bool False before acquiring
native core/settings singletons or constructing a profile. Direct extension
enable without this startup configuration fails safely; late persistence
migration, legacy mode changes or native cache resets are not attempted.

The additive XR app sets `/app/hydra/renderSettings/saveUsdAttributes` to exact
boolFalse at startup for the entire XR process. The adapter verifies this raw
public readback, exact public Kit build/hash, Windows/Python ABI, and enabled
schema/viewport/XR Core/OpenXR package identities before acquiring native
singletons/callbacks, before viewing and during viewing. Unsupported or missing
readbacks fail closed. A changed setting or package while viewing triggers normal
owned teardown and records the error; it is never silently rewritten. The routing
setting is outside the nineteen per-view settings and is never restored toTrue
on disable. Direct desktop app and vendor defaults remain True. The explicit
migration desktop launcher appends exactly one startup
`--/app/hydra/renderSettings/saveUsdAttributes=false` after its portable-root args.
This routes renderer-generated/UI render opinions to the process session layer
instead of automatically serializing them to the active source edit target.
Scientific world/controller writes and the edit target are unchanged. Launch
selected migration desktop through the reviewed tool; original110.2 and direct
app defaults remain unchanged. This prevention candidate still requires native
authored ISO preservation proof in the previously failed saved case.

`apps/kit1103/application_provenance.json` is self-contained and pinned by the
launcher. It records all204 resolved packages, complete installed file hashes,
4,959 kernel archive-member hashes, exact app/old source/Meta/helper/toolchain
identities and the supported isolated kernel location after official staging.
Every migration launch validates the exact pinned inputs and graph; wrong roots,
changed/incomplete receipts or bytes reject with no110.2 fallback. Its constructor
changes the foundation app path and apps extension-folder path, retains the
portable-root args and adds only the desktop startup routing flag. XR argv
remains unchanged. Static
validation/dry-run performs no activation, dependency resolution or installation.
The independent root QA authority remains a test input, never a production fallback.

Kit110.3 OMPE-79040 and shipped public viewport code support session routing.
The schema helper's historical false/debug comment does not establish the native
ISO writer's behavior. The candidate has not proven that the native ISO removal
honors this switch; authoredISO100/source closure preservation, full desktop/
scientific baseline, visible two-eye color and Meta delivery remain required
independent QA. No project edit-target switch, layer lock or source repair exists.
Rollback uses `tools/launch_simulator.py` with the preserved110.2 desktop runtime;
it does not cure the recorded Task3 source-defect FAIL.

Only the Kit child receives `XR_RUNTIME_JSON` and `OMNICLIENT_HUB_MODE=disabled`.
The parent environment, registry, installed Meta files and preferences are not
changed. The existing owner Meta frontend (handoff PID3308) remains open. This
launcher never starts, stops, replaces or activates that frontend. It waits for
Kit's natural exit; interruption reports that Kit may still be running.

The adapter owns 19 transient settings: persistence, system runtime, and 17 VR
profile values. It verifies system/OpenXR and the three false stage-override
native readbacks before enable. It resolves all public native locations before
writing controls: runtime must be `/xr/system/openxr/runtime`; each fixed VR key
must resolve exactly to `/xr/<key>` or `/xr/profile/vr/<key>`. Persistent, default,
stage, other-profile, malformed, non-string and colliding locations fail before
control writes. The verified GUI token is `(profile/gui/layers, vr)`; other
native VR tokens retain `(profile/persistent/<key>, vr)`. Original `scale/value`
remains the fixed raw `/xr/profile/vr/scale/value` without an invented native
token or consumption claim. The existing scale controls request stage-relative
1:1 viewing with
`scale/relative=True`, `scale/factor=1.0` and raw `scale/value=1.0`. Source
metres-per-unit remains unchanged at .01; project code does not multiply head
poses or driver matrices. The same nineteen-setting ownership restores prior
scale values after native disable and preserves externally changed values.
Actual native scale readbacks and rendered metric translation gain require
independent QA; this correction makes no untested rendering or shutdown claim.
Actual path/readback types are logged before enable,
and teardown restores those exact owned paths rather than recomputing locations.
No public native setter fallback is used. This corrects the initial failure where
late persistence False and a transient Python prefix did not identify the
native persistent-flat settings locations. Startup resolution still needs
independent runtime QA. Initial view requires owned active XR and viewport, a
strictly positive integer native session, an actual head device with valid
position/orientation flags, finite rigid head pose and the validated existing
`ego.camera` world matrix. It schedules one total public initial teleport before
waiting for display output. The separately resolved, unique manifest `ego` role
must be an active/defined Xform and the direct parent of the validated
DriverCamera. Its current world matrix is validated as finite rigid within the
existing stage check. The native call uses this ego Xform as anchor and the
unchanged DriverCamera world matrix as initial view; neither source prim is
authored. Public `driver_path` retains the Camera role and `anchor_path` records
the selected ego role, without claiming native binding or rendered follow.
It retains the same one-call initialization and output-confirmation lifecycle;
head pose only gates readiness and never moves ego.
Ownership and an attempt receipt are recorded before the call, so partial native
scheduling failure retains cleanup ownership and cannot retry automatically.
The intended native composition retains the initial driver-seat offset while
the ego Xform moves and adds physical head motion, without another teleport or
project pose/navigation writes. Prior Camera-anchor dynamic follow failed;
compatible public Xform-anchor references support this narrow alternative,
but actual native eye transforms and rendered carry still require independent
QA. Driver/ego roles, direct hierarchy and rigid matrices remain validated during
viewing; invalid/replaced source runs the existing owned teardown.

Public `initial_view_attempt_count` counts lifetime native call attempts and
`initial_view_count` counts successful initialization calls. `calibration_count`
separately counts actual native output confirmations: it increments once only
when display is true for that initialized connection with current valid finite
head pose, without a second teleport. `output_confirmed` is cleared on stop;
the three cumulative counters survive explicit re-enable. Status distinguishes
`initializing`, `waiting_output` and confirmed `viewing`; failure/stopping/idle
retain precedence. Display false before confirmation remains waiting, never
success. Pose validity loss alone does not recenter. Session/head/XR/viewport
loss after initialization, output loss after confirmation, source-stage loss
and local timeline STOP require explicit restart. Invalid numeric poses still
stop safely. Initialization without output still requires inactive-before-detach
cleanup of its owned anchor.
The shared pure Task2 helper is hash-verified and privately loaded without its
extension package or bytecode writes in the preserved Task2 directory.

Stop viewing before disabling the extension or closing Kit. Keep application
updates running while its returned teardown task is pending: native inactive
must precede owned-anchor detach and compare-before-restore settings. The bound
is 300 updates or 30 seconds. Shutdown schedules this work; calling shutdown
does not prove completion. Logs report timeout, cancellation, request, detach,
restore and callback-release failures. Failed teardown blocks fresh activation;
settings and anchors remain retained if native inactive is unproven. The failed
ownership guard remains after callbacks release, blocks a second adapter, and
can clear only after an explicit stop retry proves cleanup. External
intervening settings values are preserved, and absent prior settings are removed.
An untracked late stop-done callback returns even if its task attribute was
already removed. A still-tracked cancelled or unfinished task retains the full
failure/ownership/restart-block path; ignoring a stale callback does not establish
successful native cleanup or release unresolved resources.

The offline mocked tests prove control/ownership logic only. Runtime QA must
prove actual two-eye scene pixels, Meta projection-layer provenance, supported
head movement, PhysX driver-follow/source isolation, settings and callback
restoration, natural Kit exit and desktop-after. Captures are permitted only
with native display true. The approved initial native bound is 50 seconds and
compositor recording is a unique 10-second file; no hardware-performance claim
or fabricated rendering evidence is made. Owner head-motion input may be needed
because the installed CLI has no approved absolute head-pose setter. This
source-checkout adapter is not included in the protected baseline simulator ZIP.

The separately owned initial-view diagnostic on the pinned Kit110.3/Meta207
stack recovered native display and genuine left/right cockpit/highway images
after one QA public initial teleport, before the previous candidate's separate
calibration call. This supports the ordering correction; revised-candidate QA
must make no QA teleport and verify exactly one candidate initialization plus
separate output confirmation. Native eye-image evidence does not establish
visible Meta frontend delivery. The installed CLI reported native MP4 recording
unsupported, while frontend session/layer delivery remains unproved; these
outcomes do not waive visible delivery, head/driver isolation or scientific QA.
