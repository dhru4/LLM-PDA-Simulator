import hashlib,json,subprocess,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=Path('D:/ov/LLM-PDA-Simulator')
sys.path.insert(0,str(ROOT))
from tools.qa import qa_harness as q
EXPECTED='31c304d94d52246ef13abed05c86aa142b6760e3ce6b8ed70b8515ee383b0cc7'
PLAN_SHA='c4ebb30fa1a405ebd8d0ec228c75ac13fb4d2218d397ad89b58a7c66556943d3'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(n,obj):(HERE/n).write_text(json.dumps(obj,indent=2))
plan=ROOT/'docs/qa/evidence/TASK-0028/research/repair2-iso-writer-diagnostic-plan.md'
assert sha(plan)==PLAN_SHA
prior=ROOT/'docs/qa/evidence/TASK-0028/qa_repair_1/acceptance'
scope=json.loads((prior/'scope_final.json').read_text())
rows=[{**r,'now':sha(ROOT/r['path'])} for r in scope['rows']]
assert len(rows)==1279 and all(r['now']==r['sha256'] for r in rows)
write('protected_scope_before.json',{'rows':rows,'mismatches':[]})
history=[]
for folder in ('qa_cycle_0','qa_repair_1'):
    for p in (ROOT/'docs/qa/evidence/TASK-0028'/folder).rglob('*'):
        if p.is_file():history.append({'path':str(p.relative_to(ROOT)),'sha256':sha(p)})
write('prior_qa_immutable_before.json',history)
manifest=ROOT/'docs/tasks/active/TASK-0028-xr-task-03-meta-xr-simulator.md'
anchor=Path('C:/Users/Dhru/.codex/visualizations/2026/10/02/01a0fe81-3c1c-7192-8a7f-863a0f2324f3/xr-task-03-r1-preqa-anchor.json')
gate=q.run_pre_qa_gate(ROOT,q.parse_pre_qa_manifest(manifest),approved_anchor=anchor,expected_anchor_digest=EXPECTED)
write('independent_pre_qa.json',gate)
assert gate['result']=='PRE_QA_READY' and len(gate['evidence'])==105 and not gate['failed_required_ids']
assert gate['approval_tuple']=={'task_id':'TASK-0028','task_revision':'xr-task-03-r1-meta-system-openxr','trust_design_revision':'xr-task-03-r1-meta-system-openxr','source_commit':'663bc46017d6ddff83acb283a8615e2e9c90b546','researcher_approval_reference':'2026-10-02-researcher-start-xr-task3-meta-simulator'}
branch=subprocess.check_output(['git','branch','--show-current'],cwd=ROOT,text=True).strip()
head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
assert branch=='codex/xr-task-03-meta-xr-simulator' and head==gate['approval_tuple']['source_commit']
files=['meta_smoke_probe.py','iso_observer.py','collector.py','cleanup_collector.py','evidence_writer.py','run_native_smoke.py']
for name in files:compile((HERE/name).read_text(),str(HERE/name),'exec')
write('helper_preflight.json',{'status':'PASS_NO_NATIVE_CALLS','plan_sha256':PLAN_SHA,'compiled':files,'files':{name:sha(HERE/name) for name in files},'preserved_rows':1279,'prior_qa_files':len(history),'callback_caps':{'usd':16,'carb':16,'paths':64,'fields':16,'python_frames':24,'settings':7},'live_meta_queries':False,'capture':False,'branch':branch,'head':head,'tier1_reuse':'Unchanged reviewed six source files; prior independently passing366 units/validators/build/dry runs remain valid, not repeated for passive diagnostic.'})
print(json.dumps({'preflight':'PASS','gate':105,'rows':1279,'prior_qa':len(history),'no_native_calls':True}))
