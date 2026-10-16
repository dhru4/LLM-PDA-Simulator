"""Independent Task 36 QA admission and strict tier-one runner."""
from pathlib import Path
import hashlib, json, os, subprocess, sys, time
ROOT=Path(__file__).resolve().parents[5]
OUT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from tools.qa.qa_harness import parse_pre_qa_manifest, run_pre_qa_gate, sha256_json
ANCHOR=Path('C:/Users/Dhru/.codex/visualizations/2026/10/15/01a13dbc-ee04-79f1-b1a3-e36e882f4fce/task36-r1-anchor.json')
EXPECTED='89798223fb80845d7fce86ed7eda0afb5b2fea6bf6499c264887a821d3830a89'
PRESERVE=Path('C:/Users/Dhru/.codex/visualizations/2026/10/13/01a1366c-9c03-7440-a7bb-c6c8a1fe5848/task35-restart-repair4-20261014-preservation.json')
PRESERVE_SHA='c06a0d29ae5ef4d605fb63469bedc4fec564244083f999420dd6ac60199be246'
PREEXISTING={'app_exts/llmpda.xr.streaming/config/extension.toml','app_exts/llmpda.xr.streaming/llmpda_xr_streaming/__init__.py','app_exts/llmpda.xr.streaming/llmpda_xr_streaming/extension.py'}
def write(name,value):
    with (OUT/name).open('x',encoding='utf8') as f:json.dump(value,f,indent=2)
def git(*args):return subprocess.run(['git',*args],cwd=ROOT,capture_output=True,text=True)
def unchanged(target,reference):
    diff=git('diff','--quiet',reference,'--',target)
    status=git('status','--porcelain','--untracked-files=all','--',target)
    if target!='app_exts':return diff.returncode==0 and status.returncode==0 and not status.stdout.strip(),'independent Git comparison'
    assert hashlib.sha256(PRESERVE.read_bytes()).hexdigest()==PRESERVE_SHA
    baseline=json.loads(PRESERVE.read_text())['protected_files']
    initial=json.loads((OUT.parent/'orchestrator/initial_checkout.json').read_text())['status']
    paths=[line[3:] for line in initial.splitlines() if line.startswith('?? ')]
    hashes={p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in PREEXISTING}
    ok=diff.returncode==status.returncode==0 and set(status.stdout.splitlines())=={'?? '+p for p in PREEXISTING}
    ok=ok and all(hashes[p]==baseline[p] and any(p==q or (q.endswith('/') and p.startswith(q)) for q in paths) for p in PREEXISTING)
    write('preservation-audit.json',{'passed':ok,'hashes':hashes,'preservation_sha256':PRESERVE_SHA,'status':status.stdout})
    return ok,'exact inventory and independently authenticated accepted Task8 hashes'
anchor=json.loads(ANCHOR.read_text())
assert sha256_json(anchor)==EXPECTED
assert anchor['task_id']=='TASK-0036' and anchor['task_revision']=='TASK-0036-r1'
assert anchor['source_commit']=='cdad92ab6631057588cf59c596640899f7fdee77'
assert anchor['researcher_approval_reference']=='researcher-task09-20261014'
root_receipt=json.loads((OUT.parent/'orchestrator/pre_qa_retry1_verified_environment.json').read_text())
assert root_receipt['result']=='PRE_QA_READY' and root_receipt['approved_anchor_digest']==EXPECTED
result=run_pre_qa_gate(ROOT,parse_pre_qa_manifest(ROOT/'docs/tasks/active/TASK-0036-xr-task-09-simulation-only-xr.md'),approved_anchor=ANCHOR,expected_anchor_digest=EXPECTED,path_unchanged_checker=unchanged)
write('pre-qa-independent.json',result)
print(result['result'],result['failed_required_ids'],flush=True)
if result['result']!='PRE_QA_READY':sys.exit(1)
candidate=json.loads((OUT.parent/'implementation/candidate-build.json').read_text())
identity=[]
for row in candidate['source_files']+candidate['artifacts']+candidate['external_participant_assets']:
    actual=hashlib.sha256((ROOT/row['path']).read_bytes()).hexdigest()
    identity.append({'path':row['path'],'sha256':actual,'passed':actual==row['sha256']})
write('candidate-identity.json',identity)
assert all(r['passed'] for r in identity)
commands=[['python','tools/validate_project.py'],['python','tools/validate_usd_paths.py','scenes/highway_v4_physics.usda'],['python','-m','unittest','discover','-s','tests','-v'],['python','tools/build_extension.py'],['node','--test','clients/xr_gateway/tests/gateway.test.mjs','clients/xr_gateway/tests/lifecycle.test.mjs','clients/xr_gateway/tests/participant.test.mjs']]
results=[]
for i,cmd in enumerate(commands):
    started=time.time()
    with (OUT/f'offline-{i+1}.log').open('xb') as f:
        completed=subprocess.run(cmd,cwd=ROOT,stdout=f,stderr=subprocess.STDOUT,timeout=300)
    results.append({'command':cmd,'exit_code':completed.returncode,'seconds':time.time()-started,'log':f'offline-{i+1}.log'})
    print(json.dumps(results[-1]),flush=True)
    if completed.returncode:break
write('offline-results.json',results)
sys.exit(0 if len(results)==len(commands) and all(r['exit_code']==0 for r in results) else 1)

