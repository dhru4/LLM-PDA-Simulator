"""Independent task-scoped QA admission and offline checks; never launches native."""
from pathlib import Path
import hashlib, importlib.util, json, os, subprocess, sys, time
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[4]
sys.path.insert(0,str(ROOT))
from tools.qa.qa_harness import parse_pre_qa_manifest, run_pre_qa_gate, sha256_json
EXTERNAL=Path('C:/Users/Dhru/.codex/visualizations/2026/10/16/01a142eb-7cbe-7f81-9c14-0584068b2811')
EXPECTED='97acfdb8a10f2de4f605e6b819b9b4bff2727577a749fb8a44cc50013ac5cb76'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
runner=HERE.parent/'orchestrator/run_pre_qa.py'
assert sha(runner)=='ab3120043f17fb22b3f066be83374476589babea4ee7bda80fb1243e2598b786'
assert sha(EXTERNAL/'task37-initial-checkout.json')=='80d533fe60650e8df47ef167c7ac6fed01371c956ee0a02bfa219e1f0fff7f92'
assert sha(ROOT/'dist/xr-demo/LLM-PDA-XR-Demo.exe')=='4b37acdc60d3e2a3a294290ca3df86ebc8bd2b6944535f14cf8a7fb8366f485e'
anchor=EXTERNAL/'task37-r1-anchor.json'
assert sha256_json(json.loads(anchor.read_text()))==EXPECTED
spec=importlib.util.spec_from_file_location('root_admission',runner)
admission=importlib.util.module_from_spec(spec);spec.loader.exec_module(admission)
scratch='C:/Users/Dhru/AppData/Local/Packages/OpenAI.Codex_2p2nqsd0c76g0/LocalCache/Local/LLMPDA/XR-Task8/test-temp'
os.environ['TEMP']=os.environ['TMP']=scratch
record=parse_pre_qa_manifest(ROOT/'docs/tasks/active/TASK-0037-xr-task-10-projection-reliability.md')
result=run_pre_qa_gate(ROOT,record,approved_anchor=anchor,expected_anchor_digest=EXPECTED,path_unchanged_checker=admission.protected_scope)
with (HERE/'pre-qa-independent.json').open('x') as f:json.dump(result,f,indent=2)
print(json.dumps({'result':result['result'],'failures':result['failed_required_ids']}),flush=True)
assert result['result']=='PRE_QA_READY'
rows=[]
checks=[(n,[sys.executable,'-m','unittest','discover','-s','tests','-p',n+'.py','-v']) for n in ('test_xr_projection_reliability','test_xr_demo_close_recovery','test_xr_demo_launcher','test_xr_demo_packaging','test_xr_interface_web_host')]
checks += [('validate-project',[sys.executable,'tools/validate_project.py']),('dependencies',[sys.executable,'tools/fetch_xr_participant_dependencies.py','--verify']),('diff-check',['git','diff','--check'])]
for name,cmd in checks:
    started=time.time()
    with (HERE/(name+'.log')).open('x') as log:
        r=subprocess.run(cmd,cwd=ROOT,stdout=log,stderr=subprocess.STDOUT,timeout=240)
    rows.append(dict(name=name,command=cmd,exit_code=r.returncode,started=started,ended=time.time()))
    print(json.dumps(rows[-1]),flush=True)
    if r.returncode:break
with (HERE/'offline-results.json').open('x') as f:json.dump(rows,f,indent=2)
assert len(rows)==len(checks) and all(r['exit_code']==0 for r in rows)
