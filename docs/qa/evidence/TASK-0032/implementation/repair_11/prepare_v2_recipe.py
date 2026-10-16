"""Record the proposed exact single native launch recipe; never launch it."""
import hashlib
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[6]
OUT=Path(__file__).resolve().parent
kit='D:/ov/kit-app-template-llmpda-1103/_build/windows-x86_64/release/kit/kit.exe'
probe=OUT/'settings-contract-probe-v2.py'
recipe=dict(disposition='ROOT_REVIEW_REQUIRED_NOT_EXECUTED',maximum_launches=1,
    argv=[kit,'D:/ov/LLM-PDA-Simulator/apps/kit1103/llmpda.sim.xr.kit',
        '--ext-folder','D:/ov/kit-app-template-llmpda-1103/_build/windows-x86_64/release/exts',
        '--ext-folder','D:/ov/kit-app-template-llmpda-1103/_build/windows-x86_64/release/extscache',
        '--ext-folder','D:/ov/LLM-PDA-Simulator/apps/kit1103',
        '--portable-root','D:/ov/LLM-PDA-Simulator/logs/xr-task7-repair11-settings-probe/portable',
        '--/log/file=D:/ov/LLM-PDA-Simulator/docs/qa/evidence/TASK-0032/research/repair_11/probe/kit.log',
        '--exec',probe.as_posix()],
    child_environment_remove_names=['LLMPDA_XR_GATEWAY_CONFIG','LLMPDA_XR_CONTROL_VERSION','LLMPDA_XR_INTERFACE_CONFIG'],
    global_environment_changes=False,hidden_background=True,work_seconds=10,render_seconds=30,process_seconds=240,
    rows=22,result_max_bytes=32768,result_path='D:/ov/LLM-PDA-Simulator/docs/qa/evidence/TASK-0032/research/repair_11/probe/result.json',
    transient_prefix='/exts/llmpda.xr.participant/repair11SettingsContractProbe',
    preflight=['verify all frozen hashes and source51/QA10 seals','require absent portable root and prior result',
        'capture runtime-selection/protected receipts before and after','record owned PID creation time and executable hash; track only identity-proven children'],
    cleanup='Natural quit first; deadline/failure cleanup restricted to positively identified owned PID+creation+executable identities, no unrelated processes.',
    probe_sha256=hashlib.sha256(probe.read_bytes()).hexdigest(),
    native_probe_launches_so_far=0)
(OUT/'probe-v2-launch-recipe.json').write_text(json.dumps(recipe,indent=2)+'\n',encoding='utf-8')
print(json.dumps(dict(recipe_sha256=hashlib.sha256((OUT/'probe-v2-launch-recipe.json').read_bytes()).hexdigest(),probe_sha256=recipe['probe_sha256'])))
