"""Independent initial QA gate, preservation and offline command receipts."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[5]
OUT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from tools.qa import qa_harness as q

EXPECTED = '5ba451b66c3a12edc94310dfafd8e1762fdef9147c81763c88b83a66d52c783a'
ANCHOR = Path('C:/Users/Dhru/.codex/visualizations/2026/10/07/01a11432-1596-7fc2-a2e5-e6fe562ebbaa/task32-xr7-preqa-anchor-trust-complete.json')
PYTHON = Path('C:/Users/Dhru/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe')
NODE = Path('C:/Users/Dhru/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/bin/node.exe')
WS = 'C:/Users/Dhru/AppData/Local/ov/data/exts/v2/omni.kit.pip_archive-02f133f0ec657f1a/pip_prebundle'

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def save(name, value): (OUT/name).write_text(json.dumps(value, indent=2)+'\n', encoding='utf-8')
def read(p): return json.loads((ROOT/p).read_text(encoding='utf-8'))
def git(*args): return subprocess.check_output(['git', *args], cwd=ROOT).decode().strip()
def snapshot():
    checkpoint = ROOT/'docs/qa/evidence/TASK-0032/implementation/repair_02/checkpoint-after.json'
    assert sha(checkpoint)=='9524bd3f504e7639873b17b0b51926ca8e00a6a69a516e30480e3071ad6f89a0'
    files=read(checkpoint)['files']
    current={p:sha(ROOT/p) for p in files}
    mismatches=[p for p in files if current[p]!=files[p]['sha256']]
    return dict(count=len(files),sha256=current,mismatches=mismatches)

def preservation():
    baseline=read('docs/qa/evidence/TASK-0032/orchestrator/baseline_before_task7.json')
    scope=read('docs/qa/evidence/TASK-0032/orchestrator/approved_scope_r1.json')
    failures=[]; counts={}
    for group in ['tracked_baseline','preexisting_untracked']:
        files={p:h for p,h in baseline[group].items() if p not in scope['modified']}
        counts[group]=len(files)
        failures += [p for p,h in files.items() if not (ROOT/p).is_file() or sha(ROOT/p)!=h]
    prior=read('docs/qa/evidence/TASK-0031/orchestrator/manual_acceptance_20261007/acceptance.json')['prior_evidence_files']
    counts['accepted_task6_raw']=len(prior)
    failures += [p for p,h in prior.items() if not (ROOT/p).is_file() or sha(ROOT/p)!=h]
    failures += ['ref:'+r for r,h in baseline['refs'].items() if git('rev-parse',r)!=h]
    if git('rev-parse','HEAD')!=baseline['accepted_baseline']: failures.append('HEAD')
    if git('branch','--show-current')!=baseline['branch']: failures.append('branch')
    if git('diff','--cached','--name-only'): failures.append('index')
    return dict(counts=counts,failures=failures)

def facts():
    return {str(p):{'sha256':sha(p),'version':subprocess.check_output([str(p),'--version'],text=True).strip()} for p in [PYTHON,NODE]}

def main():
    before=snapshot(); save('source_before.json',before); assert not before['mismatches']
    prior=preservation();save('preservation_before.json',prior);assert not prior['failures']
    save('runtime_before.json',facts())
    manifest=ROOT/'docs/tasks/active/TASK-0032-xr-task-07-participant-interface.md'
    anchor=json.loads(ANCHOR.read_text(encoding='utf-8'))
    assert q.sha256_json(anchor)==EXPECTED
    os.environ['XR_GATEWAY_WEBSOCKETS_PATH']=WS
    result=q.run_pre_qa_gate(ROOT,q.parse_pre_qa_manifest(manifest),approved_anchor=ANCHOR,expected_anchor_digest=EXPECTED)
    save('pre_qa_independent.json',result)
    assert result['result']=='PRE_QA_READY',result.get('failed_required_ids')
    print('Independent gate READY',len(result['evidence']),flush=True)
    commands=[('project',[str(PYTHON),'tools/validate_project.py']),('usd',[str(PYTHON),'tools/validate_usd_paths.py','scenes/highway_v4_physics.usda']),('unittest',[str(PYTHON),'-m','unittest','discover','-s','tests','-v']),('build',[str(PYTHON),'tools/build_extension.py']),('javascript',[str(NODE),'--test','--test-reporter=tap',*[str(p.relative_to(ROOT)) for base in ['clients/xr_gateway','clients/xr_participant'] for p in sorted((ROOT/base).rglob('*.test.mjs'))]])]
    reuse=read(OUT/'javascript_pass_reused.json')
    assert reuse['status']=='PASS_REUSED' and reuse['source_cycle']==1
    commands=[c for c in commands if c[0]!='javascript']
    receipts=[]
    for name,command in commands:
        started=time.time()
        with (OUT/(name+'.log')).open('w',encoding='utf-8') as log:
            completed=subprocess.run(command,cwd=ROOT,stdout=log,stderr=subprocess.STDOUT,timeout=240)
        receipts.append(dict(name=name,argv=command,exit=completed.returncode,seconds=time.time()-started,log=name+'.log'))
        save('offline_results.json',receipts)
        print(name,completed.returncode,flush=True)
        if completed.returncode:break
    save('runtime_after_offline.json',facts());save('source_after_offline.json',snapshot())
    save('preservation_after_offline.json',preservation())
    return 0 if all(x['exit']==0 for x in receipts) and len(receipts)==len(commands) else 1

if __name__=='__main__':raise SystemExit(main())
