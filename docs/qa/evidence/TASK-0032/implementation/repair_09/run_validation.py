"""Bounded repair verification; no readiness gate or native/browser execution."""
import difflib
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time

ROOT=Path(__file__).resolve().parents[6]
OUT=Path(__file__).resolve().parent
original=json.loads((OUT/'checkpoint-original.json').read_text(encoding='utf-8'))
allowed={'app_exts/llmpda.xr.participant/llmpda_xr_participant/media.py','app_exts/llmpda.xr.participant/llmpda_xr_participant/extension.py','tests/test_xr_interface_composition.py'}

def checkpoint():
    return dict(baseline=original['baseline'],files={p:{'bytes':(ROOT/p).stat().st_size,'sha256':hashlib.sha256((ROOT/p).read_bytes()).hexdigest()} for p in original['files']})

def verify_qa_seal():
    qa=ROOT/'docs/qa/evidence/TASK-0032/qa_cycle_8'
    seal=qa/'sealed_hashes.json'
    assert hashlib.sha256(seal.read_bytes()).hexdigest()=='0dcd1b7452af16021cc598ec9bf826f500199efb25fc78bb78960c445869c4e3'
    entries=json.loads(seal.read_text(encoding='utf-8'))
    for name,expected in entries.items():assert hashlib.sha256((qa/name).read_bytes()).hexdigest()==expected,name
    return len(entries)

before=checkpoint()
assert {p for p in original['files'] if original['files'][p]!=before['files'][p]}==allowed
verify_qa_seal()
raw=(json.dumps(before,sort_keys=True,indent=2)+'\n').encode()
(OUT/'checkpoint-before.json').write_bytes(raw)
diff=[]
for name in sorted(allowed):
    old=(OUT/(Path(name).name+'.before')).read_text(encoding='utf-8')
    new=(ROOT/name).read_text(encoding='utf-8')
    diff.extend(difflib.unified_diff(old.splitlines(keepends=True),new.splitlines(keepends=True),fromfile=name+' (before)',tofile=name+' (after)'))
(OUT/'scoped.diff').write_text(''.join(diff),encoding='utf-8',newline='\n')
old=(OUT/'media.py.before').read_bytes()
assert old.replace(b"result=[(runtime,'cloudxr')]",b"result=[(runtime,'cloudxr-webrtc')]")== (ROOT/'app_exts/llmpda.xr.participant/llmpda_xr_participant/media.py').read_bytes()
env=dict(os.environ,XR_GATEWAY_WEBSOCKETS_PATH='C:/Users/Dhru/AppData/Local/ov/data/exts/v2/omni.kit.pip_archive-02f133f0ec657f1a/pip_prebundle',PYTHONIOENCODING='utf-8')
commands=[('focused',[sys.executable,'-m','unittest','discover','-s','tests','-p','test_xr_interface_composition.py','-v']),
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
comparison=dict(files=51,changed_paths=sorted(allowed),unaffected_files=48,unaffected_unchanged=True,before_after_unchanged=True,
                exact_runtime_and_public_status_scope=True,qa_sealed_files_unchanged=verify_qa_seal(),
                checkpoint_sha256=hashlib.sha256(raw).hexdigest(),all_exits_zero=all(r['exit']==0 for r in results))
(OUT/'comparison.json').write_text(json.dumps(comparison,indent=2)+'\n',encoding='utf-8');print(json.dumps(comparison),flush=True)
sys.exit(0 if comparison['all_exits_zero'] else 1)
