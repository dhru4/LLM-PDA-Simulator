"""Independent affected QA only. Sequential checks; no native app launch."""
import ast,hashlib,json,re,subprocess,sys,time
from datetime import datetime,timezone
from pathlib import Path
ROOT=Path('D:/ov/LLM-PDA-Simulator');HERE=Path(__file__).resolve().parent
OUT=HERE/'offline_desktop_routing_2';OUT.mkdir(exist_ok=False)
EXPECTED='b19fe0e63edaca6003efb54014500da2532fca93b5db24358558c02fee920533'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def canonical(v):return hashlib.sha256(json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()
gate_path=HERE.parent/'orchestrator/pre_qa_desktop_routing_2.json';gate=read(gate_path)
assert sha(gate_path)=='fe4e460869775e0734b70b7bbcb8eae9e3677adfacac0e7e79a4888cd0e133a9'
assert gate['result']=='PRE_QA_READY' and len(gate['evidence'])==168 and not gate['failed_required_ids']
assert gate['approved_anchor_digest']==EXPECTED and gate['execution']['actual_harness_execution'] is True
anchor_path=Path('C:/Users/Dhru/.codex/visualizations/2026/10/02/01a0fe81-3c1c-7192-8a7f-863a0f2324f3/xr-task-03-desktop-routing-override4-preqa-anchor.json')
anchor=read(anchor_path);assert canonical(anchor)==EXPECTED
tuple_expected={'task_id':'TASK-0028','task_revision':'xr-task-03-desktop-routing-override4','trust_design_revision':'xr-task-03-desktop-routing-override4','source_commit':'663bc46017d6ddff83acb283a8615e2e9c90b546','researcher_approval_reference':'2026-10-04-researcher-approved-xr-task3-extra-cycle-4'}
assert {k:anchor[k] for k in tuple_expected}==tuple_expected
sys.path.insert(0,str(ROOT))
from tools.qa.qa_harness import parse_pre_qa_manifest,pre_qa_obligation_digest
frozen=parse_pre_qa_manifest(ROOT/'docs/tasks/active/TASK-0028-xr-task-03-meta-xr-simulator.md')
assert frozen['obligations']==anchor['obligations']
assert pre_qa_obligation_digest(frozen)==gate['candidate_obligation_digest']=='d60a3c6641fb51aaf3b2556815bbff34840ee1c11cb82fd4d457baa6048b7c47'
old=read(anchor_path.with_name('xr-task-03-moving-ego-anchor-override3-preqa-anchor.json'))
assert canonical(old)=='b07d7f492cc878f0e3be2561487d6cd3c6bbae3bee5ee32e3e96f6c669fc2de8'
new_by_id={o['requirement_id']:o for o in anchor['obligations']}
assert all(new_by_id[o['requirement_id']]==o for o in old['obligations']) and len(old['obligations'])==161
authority=HERE.parent/'orchestrator/desktop_routing_authority.json'
assert sha(authority)=='9c4c0eaed230dbf81cc07d3b5bb9561d1a0468d495d836a79bbb49018f81adf2'
tree=ast.parse((HERE/'saved_migration_cases_1/run_saved_cases.py').read_text())
node=next(v for v in ast.walk(tree) if isinstance(v,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='expected_sources' for t in v.targets))
pins=ast.literal_eval(node.value)
sources=[{'path':p,'expected':v,'actual':sha(ROOT/p)} for p,v in pins.items()]
assert len(sources)==9 and all(row['actual']==row['expected'] for row in sources)
preservation=[]
prior=read(HERE.parent/'prior_task3_snapshot.json')
protected=read(ROOT/'docs/qa/evidence/TASK-0028/orchestrator/kit1103_owner_approval_20261003/preservation_before_migration_preqa.json')
for group,rows in (('prior2556',prior['files']),('protected1273',protected['protected'])):
    for row in rows:
        p=Path(row['path']);p=p if p.is_absolute() else ROOT/p
        expected=row.get('sha256',row.get('expected_sha256'))
        preservation.append({'group':group,'path':str(p),'expected':expected,'actual':sha(p)})
assert len(prior['files'])==2556 and len(protected['protected'])==1273
assert all(row['actual']==row['expected'] for row in preservation)
(OUT/'preservation.json').write_text(json.dumps(preservation,indent=2),encoding='utf-8')
git={name:subprocess.check_output(cmd,cwd=ROOT,text=True).strip() for name,cmd in (('branch',['git','branch','--show-current']),('head',['git','rev-parse','HEAD']),('task2',['git','rev-parse','xr/task-02-webxr-streaming']))}
assert git=={'branch':'codex/xr-task-03-meta-xr-simulator','head':'663bc46017d6ddff83acb283a8615e2e9c90b546','task2':'663bc46017d6ddff83acb283a8615e2e9c90b546'}
checks=[]
for name,args in (('migration_tests',['-m','unittest','discover','-s','tests','-p','test_kit1103_migration.py','-v']),('project',['tools/validate_project.py']),('applications',['tools/validate_applications.py'])):
    path=OUT/(name+'.log');start=time.monotonic()
    with path.open('wb') as log:p=subprocess.run([sys.executable,'-B',*args],cwd=ROOT,stdout=log,stderr=subprocess.STDOUT)
    row={'name':name,'command':[sys.executable,'-B',*args],'exit_code':p.returncode,'seconds':time.monotonic()-start,'path':str(path),'sha256':sha(path)}
    checks.append(row);print(json.dumps(row),flush=True)
    (OUT/'progress.json').write_text(json.dumps(checks,indent=2),encoding='utf-8')
    assert p.returncode==0,row
test_log=(OUT/'migration_tests.log').read_text();match=re.search(r'Ran (\d+) tests',test_log)
assert match and int(match[1])==16 and '\nOK\n' in test_log
reuse_path=ROOT/'docs/qa/evidence/TASK-0028/owner_override_3_20261003/qa/tier1_moving_anchor_summary.json'
result={'status':'PASS','scope':'Independent affected desktop-routing offline only; no native acceptance yet','signed_by':'Independent Omniverse QA Agent /root/qa','utc':datetime.now(timezone.utc).isoformat(),
 'gate_result':'PRE_QA_READY','gate_required_count':168,'expected_anchor_digest':EXPECTED,'root_gate_path':str(gate_path),'root_gate_sha256':sha(gate_path),'root_gate_exit_code':0,'root_gate_exit_provenance':'Independent Orchestrator dispatch literal +actual completed harness receipt, not a fabricated absent JSON exit_code field',
 'independent_anchor_tuple':tuple_expected,'candidate_obligation_digest':gate['candidate_obligation_digest'],'old161_obligation_objects_unchanged':True,'source_checkpoint_matches':True,'source_rows':sources,'git':git,'preservation_counts':{'prior':2556,'protected':1273,'current_candidate':9},
 'checks':checks,'affected_test_count':16,'prior_reuse':{'path':str(reuse_path),'sha256':sha(reuse_path),'scope':'Prior17Meta tests/adapter/native carry/reconnect/head proofs retained: exact unchanged adapter, Meta tests, XR app/argv, package/runtime/science files. Unrelated full384/USD/build evidence remains historical; no replay or fresh broad PASS claimed. Desktop routing/source/full-case transition invalidated and will run first.'},
 'native':'NOT_EXECUTED; conditional authorized failedcase0-first launch only after this receipt and fresh admission','manual_input':'NOT_AUTHORIZED'}
(HERE/'tier1_desktop_routing_summary.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
print(json.dumps({'status':'PASS','affected_tests':16,'validators':2,'prior_preserved':2556,'protected_preserved':1273}),flush=True)
