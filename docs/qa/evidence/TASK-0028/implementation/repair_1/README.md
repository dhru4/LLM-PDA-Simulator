# TASK-0028 repair1 r2 implementation handoff

READY_FOR_PRE_QA. Same counted repair1/3; no independent repaired-candidate QA
has been run by Implementation. Initial implementation evidence, initial signed
QA0 FAIL and unchanged-candidate diagnostic remain preserved.

Approved read-only Research revision `repair1-design-r2.md` raw SHA256 verified:
`1fbd9c97c4e8673e010d26390f107d4745e6c37a8f37e67fad9019c4ac2e90d6`.
Original frozen105 obligations/tuple/anchor unchanged. Independently supplied
expected external canonical SHA256 remains
`31c304d94d52246ef13abed05c86aa142b6760e3ce6b8ed70b8515ee383b0cc7`.
Implementation did not run or regenerate the gate.

## Exact delta

Only four of the original six sources changed:

- `tools/launch_meta_xr_simulator.py`: exactly one child startup
  `--/xr/persistence/enabled=false`; protected foundation argv prefix and two
  child environment overrides unchanged.
- `app_exts/llmpda.xr.meta_simulator/llmpda_xr_meta_simulator/extension.py`:
  require raw persistence is bool False before native core/settings singleton
  acquisition; check it again before profile construction. Preflight every
  fixed public native location before control writes. Runtime is only the exact
  `/xr/system/openxr/runtime`; each existing VR key permits only its exact
  `/xr/<key>` or `/xr/profile/vr/<key>` location. GUI uses the verified
  `(profile/gui/layers, vr)` token. Original raw scale/value path remains without
  a new token or native-consumption claim. Non-string, persistent/default/stage/
  user/other-profile/malformed/colliding locations fail before control writes.
  Owned setter records actual raw readback/path/types, strict native system/
  OpenXR/three exact-false checks precede enable, and teardown restores the exact
  originally owned paths. No native setter or alternate-path fallback.
- `tests/test_meta_xr_simulator.py`: strengthened the same nine frozen methods;
  test-side native token/location mapping is independent of candidate writes.
- `docs/XR_META_SIMULATOR.md`: startup requirement, exact native-location
  ownership contract and remaining runtime uncertainty documented.

Config and package initializer unchanged. Existing 19-setting ownership,
detached normalized snapshots/external edits, three callbacks/rollback,
calibration/output/session/head guard, source/helper isolation, native inactive
before anchor detach/restore, bounded async shutdown and failed-ownership guard
remain intact. Source checkpoint records all six before/after raw hashes and
asserts exactly this four-file delta.

## Tests and results

Same nine methods pass, now covering both independently supplied flat/profile
layouts; exactly one startupFalse flag default/opt-in; rejection of startup
True/None/0/1/string/array before any native singleton/profile acquisition;
17 public token locations before writes, correct GUI spelling/no invented scale
token; every token's persistent/default/stage/user/other-profile/malformed/type
fault and alias collision rejected with zero control writes/enables; native
True/0/None/string failures before enable; actual mapped-path restoration after
partial activation/getter failures, changed mapping during cleanup, array
normalization/detached snapshots/external edits/pending disable; preserved
calibration/loss/startup/callback/teardown/source/896-file cases. No mocked value
is offered as native rendering evidence.

All final checks exited0 using Python3.12.4 at
`C:/Users/Dhru/AppData/Local/Programs/Python/Python312/python.exe`:

| Check | New raw evidence | Result |
|---|---|---|
| `tools/validate_project.py` | `validate_project.log` | PASS42modules/8scenarios/5conditions/v0.8.0 |
| `tools/validate_usd_paths.py scenes/highway_v4_physics.usda` | `validate_usd_paths.log` | PASS USDA text fallback |
| `-m unittest discover -s tests -v` | `unit_discovery.log` | PASS366tests |
| `tools/build_extension.py` | `build_extension.log` | PASS baseline ZIP |
| `-m unittest discover -s tests -p test_meta_xr_simulator.py -v` | `task3_targeted.log` | PASS9methods |
| Task3 default/opt-in dry runs | `task3_dry_run.log`, `task3_opt_in_dry_run.log` | PASS, each exactly one startupFalse flag |
| Protected foundation desktop/XR dry runs | `foundation_desktop_dry_run.log`, `foundation_xr_dry_run.log` | PASS |
| Four-source syntax, unchanged TOML, exact four-file delta, 896 hashes | `syntax_scope_protection.log`, `source_checkpoint.json` | PASS |

Dry runs use the existing Kit release, read actual installed manifest/DLL/helper
inputs and create no process. Baseline ZIP hash remains
`584fc605a3ff8e77fe98e9bedef57fc2f8d98426f88c3eaa184377a6a4f281c4`.
All896 Task2 snapshot rows match raw snapshot authority SHA256
`8bb3302b851fdd2362ba0b4b4afa755eb740d868663179236d2a2e024dfd5a02`.
Only the preexisting protected `.gitignore` tracked diff remains. No protected
baseline/Task2/USD/science/vendor/governance/QA-rule/anchor edits occurred.

No DESIGN_BLOCKER or approved-scope deviation. No native Kit/Meta/browser
launch/query, owner-frontend input/termination, registry/preferences/install,
staging/commit/push/merge occurred. Startup native location resolution, actual
Meta binding/stereo/head/driver-follow/source/natural-exit/desktop acceptance
remain unexecuted and independent QA-owned. A native persistent/unexpected path
or getter disagreement will still fail closed, without a speculative fallback.
