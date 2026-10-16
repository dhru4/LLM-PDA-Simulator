from pathlib import Path
import hashlib,json,runpy,subprocess,sys,time
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[4];sys.path.insert(0,str(ROOT))
from tools.qa.qa_harness import sha256_json,parse_pre_qa_manifest,run_pre_qa_gate
ANCHOR=Path('C:/Users/Dhru/.codex/visualizations/2026/10/15/01a13dbc-ee04-79f1-b1a3-e36e882f4fce/task36-r2-anchor.json')
EXPECTED='1fa85e9190575dcc55f868490f8ee3e1694ac3082ed4c5bbca698660312d63fe'
RUNNER=ROOT/'docs/qa/evidence/TASK-0036/orchestrator/run_pre_qa_r2.py'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def save(name,value):
    with (HERE/name).open('x') as f:json.dump(value,f,indent=2)
assert sha(RUNNER)=='bcc74e15987dd490afc07ad05b27d16cca120e43ce524ed7b3cd2e0efdcb532b'
anchor=json.loads(ANCHOR.read_text());assert sha256_json(anchor)==EXPECTED
assert anchor['task_id']=='TASK-0036' and anchor['task_revision']=='TASK-0036-r2'
assert all(sha(ROOT/p)==h for p,h in anchor['root_admission_hashes'].items())
runner=runpy.run_path(str(RUNNER))
gate=run_pre_qa_gate(ROOT,parse_pre_qa_manifest(ROOT/'docs/tasks/active/TASK-0036-xr-task-09-simulation-only-xr.md'),approved_anchor=ANCHOR,expected_anchor_digest=EXPECTED,test_runner=runner['run_test'])
save('pre-qa-independent.json',gate);assert gate['result']=='PRE_QA_READY';print('PRE_QA_READY',len(gate['evidence']),flush=True)
candidate=json.loads((HERE.parent/'implementation/repair4/candidate-build.json').read_text())
identity=[{'path':r['path'],'sha256':sha(ROOT/r['path']),'match':sha(ROOT/r['path'])==r['sha256']} for r in candidate['source_files']+candidate['artifacts']+candidate['external_participant_assets']]
save('candidate-identity.json',identity);assert all(r['match'] for r in identity)
commands=[['python','tools/validate_project.py'],['python','tools/validate_usd_paths.py','scenes/highway_v4_physics.usda'],['python','-m','unittest','discover','-s','tests','-v'],['python','tools/build_extension.py'],['node','--test','clients/xr_gateway/tests/gateway.test.mjs','clients/xr_gateway/tests/lifecycle.test.mjs','clients/xr_gateway/tests/participant.test.mjs'],['python','-m','unittest','discover','-s',str(HERE),'-p','test_native_feature_contract.py','-v']]
results=[]
for i,cmd in enumerate(commands,1):
    at=time.time()
    with (HERE/f'offline-{i}.log').open('xb') as f:r=subprocess.run(cmd,cwd=ROOT,stdout=f,stderr=subprocess.STDOUT,timeout=300)
    row={'command':cmd,'exit_code':r.returncode,'seconds':time.time()-at,'log':f'offline-{i}.log'};results.append(row);print(json.dumps(row),flush=True)
    if r.returncode:break
save('offline-results.json',results)
assert len(results)==len(commands) and all(r['exit_code']==0 for r in results)
assert all(sha(ROOT/r['path'])==r['sha256'] for r in identity)
