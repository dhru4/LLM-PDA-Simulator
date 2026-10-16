# TASK-0032 cycle9 WebRTC factory correction

READY_FOR_PRE_QA. Same cumulative9/latest1of1; no new repair count. No implementation
blocker. Historical signaling failure's rejected hop remains unproven. Offline tests
do not establish factory startup, signaling listener, decoded media or Meta acceptance.

## Exact approved change

MediaOwner.plan selects cloudxr-webrtc in the existing resolved transient runtime
setting. A byte assertion proves this literal is the sole media.py change. Existing
setting readback, public profile enable, ownership/restoration and frame barrier are
unchanged. Participant startup requires that exact registered runtime type; a native
cloudxr-only registry does not satisfy it.

extension.get_media_status() exposes only a fresh copied fixed six-scalar status:
profile_owned, anchor_owned, stopping, failed, setting_count and calibrations.
It returns None without the current published media owner, on status-read failure,
unexpected keys/types or invalid negative counts. It exposes no owner, settings,
SDK/service, credential, path or simulator object, and adds no network or log channel.
During owned shutdown the current status remains observable; clean completed shutdown
removes publication, while failed retained ownership remains observable as failure.

Only these three approved paths changed; all other48 candidate sources match repair08
checkpoint98047595f3dba994e713fd576547c74d9717c2982fff49791d59025821b1d48d.
JS, CSP, diagnostics, proxy, transport/auth, SDK/vendor pins, copy and science remain exact.

## Tests and actual results

The existing named composition tests now prove absent, native-only, wrong-name,
malformed and throwing registries fail before media/gateway construction, settings
access or subscription. Exact WebRTC and mixed registries admit one owner across
three re-enable cycles. Status-copy mutation cannot reach ownership state; unavailable,
read-error, malformed, failed and shutdown states are covered. No automatic service
mutation occurs. Media tests prove runtime write/readback before the single profile
enable, fail-closed ignored readback, prior native restoration, and preservation of
external runtime changes. All pre-existing render-target, stage replacement/close,
timeout/cancellation, resource and lifetime/barrier assertions remain.

- First focused run:4 PASS, exit0 (focused-01.log retained).
- Final focused composition:4 PASS, exit0.
- All JavaScript:44 PASS, zero skipped, exit0.
- python tools/validate_project.py:PASS, exit0.
- python tools/validate_usd_paths.py scenes/highway_v4_physics.usda:PASS, exit0.
- python -m unittest discover -s tests -v:485 PASS, exit0.
- python tools/build_extension.py:PASS, exit0.

Actual commands/durations/log hashes are in results.json. Existing primary Python3.12,
Node24 and pinned installed websockets12 were used, with authorized narrow package
read/owned-loopback TLS test elevation. No native/browser attempt, global runtime,
persistent profile/.kit, vendor, environment/trust, science or Git modification occurred.

## Checkpoint and QA handoff

51-file before/after validation checkpoint SHA256:
`cf2f0b234f3ce5729a970f0203c3149c3713a5cea0fb1f437f66d4aa6f950511`. Source bytes stayed fixed through all final checks.

- `app_exts/llmpda.xr.participant/llmpda_xr_participant/extension.py`: `4b24bf32c79ee05e6deb26aad524b278db21f1f73cab5cd8775a0e9c38655767` (3709 bytes).
- `app_exts/llmpda.xr.participant/llmpda_xr_participant/media.py`: `a9d67feb07737ffdb367a1aa03e583d71e182933a2c82fcf95a4c22e129006bc` (8817 bytes).
- `tests/test_xr_interface_composition.py`: `ce57bc87fa3238654d37f5ce20c013c61f4959a46dac4073bb0f4e833d8e763d` (21203 bytes).

All83 retained QA8 artifacts and seal0dcd1b7452af16021cc598ec9bf826f500199efb25fc78bb78960c445869c4e3
were verified unchanged before and after. Original source bodies/checkpoint, scoped.diff,
before-verification.json and comparison.json preserve exact scope provenance. Previous
QA evidence and frozen105/external anchor were neither edited nor executed.

Root runs the unchanged deterministic gate. Independent QA must freshly establish
WebRTC factory/readback, nonfailed owned profile, PID-owned49100 listener, actual
decoded IWER stereo and participant controls, separate installed Meta OpenXR Simulator
native validation and all remaining cleanup/security/confidence gates. IWER success
cannot substitute for Meta. No physical headset/real hand/eye claim. Old native
composition/media receipts cannot validate the changed runtime selection. A new formal
failure ends this cycle with Root review; no automatic cycle10 is authorized.
