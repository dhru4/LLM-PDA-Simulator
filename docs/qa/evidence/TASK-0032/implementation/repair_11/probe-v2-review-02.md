# Cycle11 v2 offline fixture correction — ready for Root review

The owner superseded the earlier stop and authorized correcting this cycle's known
fixture error while continuing the task. Same cycle11, no increment or reset.

Only the offline Settings.get read injection changed: it now targets PREFIX child
paths. Prerequisite getters and prefix absence checks are untouched. The original
failed log and historical stop report remain preserved. V2 probe, its per-row
try/finally lifetime correction, diff, and proposed launch recipe are unchanged.

Fresh offline run: five methods PASS, exit 0, 0.115 seconds. The read-injection
subtest now reaches and verifies error_phase=read. Existing inspection/type,
array/serializer release-before-destroy, all22 successful rows, preexisting-prefix
preservation, and prior-receipt no-overwrite assertions also pass. These are public
API-shaped Python doubles; this establishes no native Carb representation facts.

All51 source hashes and all77 QA10 sealed artifacts verified unchanged. Zero native
launches; real result and fresh portable root remain absent. No full application
checks repeated because application sources are unchanged. The fixed proposed
recipe retains22 cases,10s work,30s render,240s process and32768byte output limits;
child-only environment removal, fixed non-XR prefix, and identity-scoped cleanup.

Ready for Root review of exact probe/test/recipe before any native execution.

## Artifact SHA-256

- `settings-contract-probe-v2.py`: `4e0704deb2600d7bd051e1a1fa65b4e85017cfcc0b3094a951d7358f93a74f59`
- `test_probe_v2.py`: `36f5431de1834570cd0f54857e27e650df40ea9358bc6035db0c36f1be6a5be7`
- `probe-v2.diff`: `4b93ab2cd87603e9b4a26ee517d178e035cf2d053d99e7542ae163cf08ad400f`
- `probe-v2-tests-01.log`: `b264e21165aef6d673c54cbab1b9c72100746e54fb812b6a71c0255207e4a8b6`
- `probe-v2-tests-02.log`: `bb80fbc77dfe5901d227e0810f3ef5fd4a3625430a7875566e02a923d73b9f35`
- `probe-v2-launch-recipe.json`: `33f1ba49e709b9313f60a3137401080749f0ffb7f1764350e2a8d2add21b630f`
