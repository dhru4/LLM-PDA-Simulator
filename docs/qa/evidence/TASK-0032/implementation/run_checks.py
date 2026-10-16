"""Implementation command receipts; never executes the readiness gate or native QA."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time

ROOT=Path(__file__).resolve().parents[5]
OUT=Path(__file__).resolve().parent
parser=argparse.ArgumentParser();parser.add_argument('label');parser.add_argument('--full',action='store_true');args=parser.parse_args()
env=dict(os.environ,XR_GATEWAY_WEBSOCKETS_PATH='C:/Users/Dhru/AppData/Local/ov/data/exts/v2/omni.kit.pip_archive-02f133f0ec657f1a/pip_prebundle',PYTHONIOENCODING='utf-8')
commands=[('focused',[sys.executable,'-m','unittest','discover','-s','tests','-p','test_xr_interface_*.py','-v']),
          ('javascript',['node','--test','--test-reporter=tap',*map(str,sorted((ROOT/'clients/xr_gateway/tests').glob('*.mjs'))),*map(str,sorted((ROOT/'clients/xr_participant/tests').glob('*.mjs')))])]
if args.full:commands += [('project',[sys.executable,'tools/validate_project.py']),('usd',[sys.executable,'tools/validate_usd_paths.py','scenes/highway_v4_physics.usda']),('unittest',[sys.executable,'-m','unittest','discover','-s','tests','-v']),('build',[sys.executable,'tools/build_extension.py'])]
results=[]
for name,command in commands:
    start=time.monotonic();log=OUT/f'{name}-{args.label}.log'
    with log.open('wb') as stream:run=subprocess.run(command,cwd=ROOT,env=env,stdout=stream,stderr=subprocess.STDOUT)
    result=dict(name=name,command=command,exit=run.returncode,seconds=round(time.monotonic()-start,3),log=str(log.relative_to(ROOT)),sha256=hashlib.sha256(log.read_bytes()).hexdigest());results.append(result)
    (OUT/f'results-{args.label}.json').write_text(json.dumps(results,indent=2),encoding='utf-8');print(json.dumps(result),flush=True)
sys.exit(1 if any(x['exit'] for x in results) else 0)
