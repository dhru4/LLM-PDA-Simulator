"""Independent Task31 QA3 integrity, anchored gate and fresh tier-one commands."""
import hashlib,json,pathlib,subprocess,sys,time
ROOT=pathlib.Path(__file__).resolve().parents[5]
OUT=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from tools.qa import qa_harness as q
EXPECTED='2608d3d2daabd92a26563b3fa4a666d3a92702903b89cf1df76725f4b647304f'
ANCHOR=pathlib.Path('C:/Users/Dhru/.codex/visualizations/2026/10/07/01a11432-1596-7fc2-a2e5-e6fe562ebbaa/task31-xr6-preqa-anchor.json')
NODE=pathlib.Path('C:/Users/Dhru/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/bin/node.exe')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(n,v):
 p=OUT/n
 assert not p.exists(),str(p)
 p.write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8')
base=OUT.parent
checks={'implementation/repair_3/checkpoint-after-01.json':'ef4b0cf0f4e58599a496965d95c63d88687e27a153971fd47f2c5ccc7801a9c9','orchestrator/frozen_authority_handoff.json':'fe1d7d9473b2a32b25f0c08dc70de4e22fdaf577ac991491a598e64620726adf','research/design-r1.md':'377e4e605a57ae67f8e674ee9d6ee5c251019ade69848499d08ef854afb2a0eb','research/design-r1-config-clarification.md':'d6c532d733720efe874fc9d88f413bef40dde93f9e4bd7fc609a93f13da495b4','orchestrator/accepted_baseline.json':'b5afc46609c42f0f5bfb7bc7ad1c868c068a872a439b61c43a4a922413145aec'}
assert all(sha(base/p)==h for p,h in checks.items())
checkpoint=json.loads((base/'implementation/repair_3/checkpoint-after-01.json').read_bytes())
scope=json.loads((base/'orchestrator/frozen_authority_handoff.json').read_bytes())['exact_source_scope']
assert set(checkpoint['files'])==set(scope) and len(scope)==21
source={p:dict(sha256=sha(ROOT/p),bytes=(ROOT/p).stat().st_size) for p in scope}
assert source==checkpoint['files']
record=q.parse_pre_qa_manifest(ROOT/'docs/tasks/active/TASK-0031-xr-task-06-lifecycle-controls.md')
anchor=json.loads(ANCHOR.read_bytes());assert q.sha256_json(anchor)==EXPECTED
assert record['obligations']==anchor['obligations'] and len(anchor['obligations'])==99
assert all(record[k]==anchor[k] for k in ['task_id','task_revision','source_commit','researcher_approval_reference'])
rootgate=json.loads((base/'orchestrator/pre_qa_repair_3_ownership.json').read_bytes())
assert rootgate['result']=='PRE_QA_READY' and len(rootgate['evidence'])==99 and not rootgate['failed_required_ids']
save('source_checkpoint_before.json',dict(source=source,authority_hashes=checks,anchor_digest=EXPECTED,branch=subprocess.check_output(['git','branch','--show-current'],cwd=ROOT,text=True).strip(),head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),scene_sha256=sha(ROOT/'scenes/highway_v4_physics.usda')))
gate=q.run_pre_qa_gate(ROOT,record,approved_anchor=ANCHOR,expected_anchor_digest=EXPECTED)
save('pre_qa_independent.json',gate)
print('independent_gate',gate['result'],gate.get('failed_required_ids'),flush=True)
if gate['result']!='PRE_QA_READY':sys.exit(1)
commands=[('validate_project',[sys.executable,'tools/validate_project.py']),('validate_usd_paths',[sys.executable,'tools/validate_usd_paths.py','scenes/highway_v4_physics.usda']),('unittest_full',[sys.executable,'-m','unittest','discover','-s','tests','-v']),('javascript',[str(NODE),'--test','clients/xr_gateway/tests/gateway.test.mjs','clients/xr_gateway/tests/participant.test.mjs','clients/xr_gateway/tests/lifecycle.test.mjs']),('build_extension',[sys.executable,'tools/build_extension.py'])]
results=[]
for name,cmd in commands:
 start=time.monotonic()
 with (OUT/(name+'.log')).open('wb') as log:r=subprocess.run(cmd,cwd=ROOT,stdout=log,stderr=subprocess.STDOUT)
 results.append(dict(name=name,command=cmd,exit_code=r.returncode,seconds=time.monotonic()-start,log=name+'.log'))
 print(name,r.returncode,flush=True)
 if r.returncode:break
assert all(sha(ROOT/p)==source[p]['sha256'] for p in scope)
save('tier1_commands.json',dict(result='PASS' if len(results)==5 and all(r['exit_code']==0 for r in results) else 'FAIL',results=results,node_version=subprocess.check_output([str(NODE),'--version'],text=True).strip(),source_unchanged=True))
sys.exit(int(any(r['exit_code'] for r in results)))
