from pathlib import Path
import hashlib,json,runpy,subprocess,sys,time
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[4];sys.path.insert(0,str(ROOT))
from tools.qa.qa_harness import sha256_json,parse_pre_qa_manifest,run_pre_qa_gate
ANCHOR=Path('C:/Users/Dhru/.codex/visualizations/2026/10/15/01a13dbc-ee04-79f1-b1a3-e36e882f4fce/task36-r3-anchor.json')
EXPECTED='b58a6b709828508e9730d9fcef02a5e38075d5e4079b07d7c663ae20f0e9b121'
RUNNER=ROOT/'docs/qa/evidence/TASK-0036/orchestrator/run_pre_qa_r3.py'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def save(name,value):
    with (HERE/name).open('x') as f:json.dump(value,f,indent=2)
assert sha(RUNNER)=='12ee5c2ef98ba0c540802664a48a3f5b8c920a832441f1b8f00b399f5cd3c8fb'
anchor=json.loads(ANCHOR.read_text());assert sha256_json(anchor)==EXPECTED
assert anchor['task_id']=='TASK-0036' and anchor['task_revision']=='TASK-0036-r3'
# Authenticated runner pins its accepted preservation adapter independently.
runner=runpy.run_path(str(RUNNER))
gate=run_pre_qa_gate(ROOT,parse_pre_qa_manifest(ROOT/'docs/tasks/active/TASK-0036-xr-task-09-simulation-only-xr.md'),approved_anchor=ANCHOR,expected_anchor_digest=EXPECTED,path_unchanged_checker=runner['path_unchanged'])
save('pre-qa-independent.json',gate);assert gate['result']=='PRE_QA_READY';print('PRE_QA_READY',len(gate['evidence']),flush=True)
candidate=json.loads((HERE.parent/'implementation/connection_scope/candidate-build.json').read_text())
identity=[{'path':r['path'],'sha256':sha(ROOT/r['path']),'match':sha(ROOT/r['path'])==r['sha256']} for r in candidate['source_files']+candidate['artifacts']+candidate['external_participant_assets']]
save('candidate-identity.json',identity);assert all(r['match'] for r in identity)
commands=[['python','tools/validate_project.py'],['python','tools/validate_usd_paths.py','scenes/highway_v4_physics.usda'],['python','-m','unittest','discover','-s','tests','-v'],['python','tools/build_extension.py'],['node','--test','clients/xr_gateway/tests/gateway.test.mjs','clients/xr_gateway/tests/lifecycle.test.mjs','clients/xr_gateway/tests/participant.test.mjs']]
results=[]
for i,cmd in enumerate(commands,1):
    at=time.time()
    with (HERE/f'offline-{i}.log').open('xb') as f:r=subprocess.run(cmd,cwd=ROOT,stdout=f,stderr=subprocess.STDOUT,timeout=300)
    row={'command':cmd,'exit_code':r.returncode,'seconds':time.time()-at,'log':f'offline-{i}.log'};results.append(row);print(json.dumps(row),flush=True)
    if r.returncode:break
save('offline-results.json',results)
assert len(results)==len(commands) and all(r['exit_code']==0 for r in results)
assert all(sha(ROOT/r['path'])==r['sha256'] for r in identity)
