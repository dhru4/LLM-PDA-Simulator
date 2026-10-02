# Exact profile-off manual launch / reproduction

These commands reproduce the tested guarded configuration; they are not an acceptance claim. Current cycle 3 is FAIL. No profile, headset, CloudXR client, remote commands or trial may be activated in this scoped review. Runtime defaults with saved user preferences have not been validated.

From `D:/ov/LLM-PDA-Simulator`, first inspect each production launcher argv without starting Kit:

```powershell
python tools/launch_simulator.py --kit-root "D:/ov/kit-app-template/_build/windows-x86_64/release" --mode desktop --dry-run
python tools/launch_simulator.py --kit-root "D:/ov/kit-app-template/_build/windows-x86_64/release" --mode xr --dry-run
```

For profile-off manual XR review, construct the original production launcher argv and append the exact approved guard values. Review this as a reproduction command, not a request to resume the failed QA tier:

```powershell
$xrArgv = @(python tools/launch_simulator.py --kit-root "D:/ov/kit-app-template/_build/windows-x86_64/release" --mode xr --dry-run | ConvertFrom-Json)
$xrGuardFlags = @(
  '--/app/extensions/registryEnabled=false',
  '--/app/settings/loadUserConfig=false',
  '--/app/settings/persistent=false',
  '--/app/extensions/generateVersionLock=false',
  '--/app/fastShutdown=false',
  '--/xr/persistence/enabled=false',
  '--/xr/profile/vr/enabled=false',
  '--/xr/profile/ar/enabled=false',
  '--/xr/profile/tabletar/enabled=false'
)
$xrArguments = @($xrArgv[1..($xrArgv.Count - 1)]) + $xrGuardFlags
& $xrArgv[0] @xrArguments
```

The argv supplies three `--ext-folder` locations: runtime `exts`, runtime `extscache`, repository `apps`, plus repository extension `devPaths` and `--enable llm_pda.simulator`. QA additionally pinned `--enable llm_pda.simulator-0.8.0`, set a unique per-run full log, and loaded an evidence-only observer. No normal production launcher changes were made.

To reproduce the exact observer run after appropriate Orchestrator routing, use the preserved strict wrapper with a fresh evidence directory (never overwrite prior runs):

```powershell
pwsh -NoProfile -File docs/qa/evidence/TASK-0025/environment_resumption/qa_cycle_3/run_foundation_smoke.ps1 -Experience "D:/ov/LLM-PDA-Simulator/apps/llmpda.sim.xr.kit" -EvidenceRoot "docs/qa/evidence/TASK-0025/environment_resumption/qa_cycle_3/manual_reproduction" -Mode xr
```

For visual review, keep every XR profile disabled. Open `scenes/highway_v4_physics.usda` from the normal file UI, inspect the saved driver camera, and do not save source USD, activate a profile/session or run a study trial. Close normally through the UI to exercise full shutdown. Record errors and do not convert exit code 0 into an error-free PASS. For desktop reproduction use the same guard flags with mode desktop / repository `apps/llmpda.sim.kit`. Current required repeat and desktop-after confidence were not executed because XR failed.
