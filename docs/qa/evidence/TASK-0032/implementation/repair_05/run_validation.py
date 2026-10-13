"""Scoped repair receipts; no readiness gate, native execution or Git mutation."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time

ROOT=Path(__file__).resolve().parents[6]
OUT=Path(__file__).resolve().parent
original=json.loads((OUT.parent/'repair_03/checkpoint-after.json').read_text(encoding='utf-8'))
allowed={'clients/xr_participant/app.js','clients/xr_participant/media.js','clients/xr_participant/tests/app.test.mjs','clients/xr_participant/tests/media.test.mjs','clients/xr_participant/tests/security.test.mjs'}
def checkpoint():
    return dict(baseline=original['baseline'],files={p:{'bytes':(ROOT/p).stat().st_size,'sha256':hashlib.sha256((ROOT/p).read_bytes()).hexdigest()} for p in original['files']})
before=checkpoint()
assert {p for p in original['files'] if original['files'][p]!=before['files'][p]}==allowed
raw=(json.dumps(before,sort_keys=True,indent=2)+'\n').encode()
(OUT/'checkpoint-before.json').write_bytes(raw)
env=dict(os.environ,XR_GATEWAY_WEBSOCKETS_PATH='C:/Users/Dhru/AppData/Local/ov/data/exts/v2/omni.kit.pip_archive-02f133f0ec657f1a/pip_prebundle',PYTHONIOENCODING='utf-8')
commands=[('focused',['node','--test','--test-reporter=tap','clients/xr_participant/tests/app.test.mjs','clients/xr_participant/tests/media.test.mjs','clients/xr_participant/tests/security.test.mjs']),
 ('javascript',['node','--test','--test-reporter=tap',*map(str,sorted((ROOT/'clients/xr_gateway/tests').glob('*.mjs'))),*map(str,sorted((ROOT/'clients/xr_participant/tests').glob('*.mjs')))]),
 ('project',[sys.executable,'tools/validate_project.py']),
 ('usd',[sys.executable,'tools/validate_usd_paths.py','scenes/highway_v4_physics.usda']),
 ('unittest',[sys.executable,'-m','unittest','discover','-s','tests','-v']),
 ('build',[sys.executable,'tools/build_extension.py'])]
results=[]
for name,command in commands:
    started=time.monotonic();log=OUT/(name+'-final.log')
    with log.open('wb') as stream:result=subprocess.run(command,cwd=ROOT,env=env,stdout=stream,stderr=subprocess.STDOUT)
    record=dict(name=name,command=command,exit=result.returncode,seconds=round(time.monotonic()-started,3),log=log.name,sha256=hashlib.sha256(log.read_bytes()).hexdigest())
    results.append(record);(OUT/'results.json').write_text(json.dumps(results,indent=2)+'\n',encoding='utf-8');print(json.dumps(record),flush=True)
after=checkpoint();assert after==before
(OUT/'checkpoint-after.json').write_bytes(raw)
comparison=dict(files=51,changed_paths=sorted(allowed),unaffected_files=46,unaffected_unchanged=True,before_after_unchanged=True,
                checkpoint_sha256=hashlib.sha256(raw).hexdigest(),all_exits_zero=all(r['exit']==0 for r in results))
(OUT/'comparison.json').write_text(json.dumps(comparison,indent=2)+'\n',encoding='utf-8');print(json.dumps(comparison),flush=True)
sys.exit(0 if comparison['all_exits_zero'] else 1)
