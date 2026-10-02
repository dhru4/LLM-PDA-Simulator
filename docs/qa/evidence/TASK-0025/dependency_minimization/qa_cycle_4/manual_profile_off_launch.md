# Manual profile-off Task1 foundation review

Independent cycle4 PASS applies only to the approved minimal app foundation under the explicit guarded configuration and the two exact existing owner exceptions. Manual researcher acceptance remains pending. No merge, Task2, headset/session, frontend, gaze, participant controls, remote lifecycle or trial is authorized by this document. Saved-user normal defaults, streaming deployment and hardware were not validated.

From `D:/ov/LLM-PDA-Simulator`, inspect paths without starting Kit:

```powershell
python tools/launch_simulator.py --kit-root "D:/ov/kit-app-template/_build/windows-x86_64/release" --mode desktop --dry-run
python tools/launch_simulator.py --kit-root "D:/ov/kit-app-template/_build/windows-x86_64/release" --mode xr --dry-run
```

For guarded manual XR review, use the unchanged production launcher's argv construction and validation, append the exact tested guard flags, and wait for normal shutdown:

```powershell
@'
from pathlib import Path
import json, subprocess, sys
sys.path.insert(0, str(Path("tools").resolve()))
from launch_simulator import build_command, validate_paths
kit_root = Path("D:/ov/kit-app-template/_build/windows-x86_64/release")
mode = "xr"
validate_paths(kit_root, mode)
guards = [
    "--/app/extensions/registryEnabled=false",
    "--/app/settings/loadUserConfig=false",
    "--/app/settings/persistent=false",
    "--/app/extensions/generateVersionLock=false",
    "--/app/fastShutdown=false",
    "--/xr/persistence/enabled=false",
    "--/xr/profile/vr/enabled=false",
    "--/xr/profile/ar/enabled=false",
    "--/xr/profile/tabletar/enabled=false",
]
argv = build_command(kit_root, mode) + guards
print(json.dumps(argv, indent=2))
raise SystemExit(subprocess.call(argv, shell=False))
'@ | python -
```

The executable is release `kit/kit.exe`; positional app is repository `apps/llmpda.sim.xr.kit`. The unchanged launcher supplies runtime `exts`, runtime `extscache`, repository `apps`, repository extension `devPaths`, and `--enable llm_pda.simulator`. QA pinned `llm_pda.simulator-0.8.0`, used unique per-run full logs and an evidence-only observer; these are documented harness differences, not production changes. For desktop review change `mode = "desktop"` and retain guards.

Verify app reaches ready, source/base paths are correct and the minimal graph includes core109.0.0, OpenXR109.0.0 and CloudXR6.0.7. Profile/viewport/stage XR UI, SceneView XR/xr_utils and SimulatedXR are intentionally absent in this bounded foundation. Keep profiles disabled. Open `scenes/highway_v4_physics.usda` through the normal file UI, inspect the saved driver camera, and do not save source USD, activate XR or run a study trial. Close normally through the UI; retain logs. Repeat startup/full shutdown, then review desktop usability. The existing exact vendor exceptions remain conditional; any changed trace/new error/abnormal exit/process leak or mutation fails.

Exact automated observer reproduction, when Orchestrator routing authorizes another run, with a fresh evidence root:

```powershell
pwsh -NoProfile -File docs/qa/evidence/TASK-0025/dependency_minimization/qa_cycle_4/run_foundation_smoke.ps1 -Experience "D:/ov/LLM-PDA-Simulator/apps/llmpda.sim.xr.kit" -EvidenceRoot "docs/qa/evidence/TASK-0025/dependency_minimization/qa_cycle_4/manual_reproduction" -Mode xr
```

That wrapper still reports its raw strict FAIL for the approved vendor errors; the task-local post-run assessment additionally requires all functional/lifecycle gates, exact full traces at shutdown, exact Kit, unchanged fingerprints, natural exit0, delayed identity-verified zero owned processes and no other error. Do not treat raw exit0 alone as QA PASS. Manual inspection is foundation acceptance, not scientific trial or streaming/hardware acceptance.
