"""Task31 phase/check evidence checkpoints via the existing deterministic harness."""
import json,hashlib,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[5];HERE=Path(__file__).resolve().parent;BASE=HERE.parent;sys.path.insert(0,str(ROOT))
from tools.qa import qa_harness as h
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
source=read(BASE/'implementation/checkpoint-after-02.json');baseline=read(BASE/'orchestrator/accepted_baseline.json')
paths=sorted(set(source['files'])|set(baseline['baseline_source'])|{'scenes/highway_v4_physics.usda','docs/qa/evidence/TASK-0028/owner_override_5_20261004/qa/early_tor_1/early_tor_fixture.json','conditions/fixed_visual_only.json','conditions/no_warning_control.json','scenarios/m8_condition_demo.json','apps/kit1103/application_provenance.json','apps/kit1103/llmpda.sim.xr.kit','tools/launch_xr_gateway.py','tools/launch_meta_xr_simulator.py','tools/launch_kit1103.py'})
fp=h.fingerprint(ROOT,paths,{'task':'TASK-0031','candidate_checkpoint':sha(BASE/'implementation/checkpoint-after-02.json'),'source_commit':source['head'],'approved_design':sha(BASE/'research/design-r1.md'),'scope':sha(BASE/'orchestrator/qa_scope.json'),'anchor':'2608d3d2daabd92a26563b3fa4a666d3a92702903b89cf1df76725f4b647304f'})
(HERE/'candidate_fingerprint.json').write_text(json.dumps(fp,indent=2)+'\n')
checks=[]
for cid,cycle,run,helpers in [
 ('xr6_native_smoke',2,'smoke_12f768ae494943e1a0779b7511b45e06',['native_smoke.py','smoke_client.mjs','run_native.py']),
 ('xr6_native_feature',1,'feature_94c842a105f248efa4170acba8e71e0d',['native_feature.py','feature_client.mjs','run_native_feature.py']),
 ('xr6_native_security',1,'adversarial_1b4b0a8fd03b4bb5b18d49a5aa1cd052',['native_adversarial.py','adversarial_client.mjs','run_native_adversarial.py'])]:
  folder=BASE/f'qa_cycle_{cycle}';d=folder/run;n=read(d/'native.json');assert all(x['passed'] for x in n['checks']);assert read(d/'exit.json')['exit_code']==0
  frozen=read(d/'helper_inputs_before.json');helper={name:sha(folder/name) for name in helpers}
  assert all(helper[name]==frozen[str(folder/name)] for name in helpers)
  assert all(sha(HERE/name)==helper[name] for name in helpers)
  evidence={str(p.relative_to(ROOT)).replace('\\','/'):sha(p) for p in d.rglob('*') if p.is_file()}
  reference=h.fingerprint(ROOT,paths,fp['metadata']);assert reference['digest']==fp['digest']
  checks.append({'check_id':cid,'status':'PASS_CURRENT','origin':{'task':'TASK-0031','cycle':cycle,'commit':source['head'],'run':run},'candidate':{'task':'TASK-0031','cycle':cycle,'source_checkpoint_sha256':sha(BASE/'implementation/checkpoint-after-02.json')},'reference':reference,'fingerprint_digest':reference['digest'],'domains':[cid,'xr6_production','accepted_runtime','scientific_inputs'],'dependencies':['pinned_kit1103','node24_ws','profile_config','tls_config_recipe'],'valid':True,'invalidation_reason':None,'helper_sha256':helper,'evidence_sha256':evidence,'native_assertions':[{'check_id':cid+'.'+str(i+1)+'.'+x['name'],'expected':'passed true','observed':x} for i,x in enumerate(n['checks'])],'reuse_constraint':'Historic native result retained as source-cycle PASS_CURRENT, not newly executed/reused. Evaluate task map and recorded runtime compatibility before any future reuse. Current binary/profile hashes cannot retroactively prove unrecorded historical bytes.'})
for cid in ['xr6_audit_fault_pre','xr6_audit_fault_post','xr6_audit_bounds_cancellation','final_confidence_gate']:
 checks.append({'check_id':cid,'status':'FAIL' if cid=='xr6_audit_fault_pre' else 'NOT_EXECUTED','origin':{'task':'TASK-0031','cycle':1,'commit':source['head']},'candidate':{'task':'TASK-0031','cycle':2,'commit':source['head']},'reference':fp,'fingerprint_digest':fp['digest'],'domains':[cid,'xr6_production','accepted_runtime','scientific_inputs'],'dependencies':['pinned_kit1103','node24_ws','profile_config','tls_config_recipe'],'valid':False,'invalidation_reason':'Prior exact-token assertion failed; required corrected test first' if cid=='xr6_audit_fault_pre' else 'Required coverage not executed'})
checkpoint={'schema_version':1,'task_id':'TASK-0031','purpose':'Sealed original source-cycle phase results, not an overall PASS or reuse assertion','candidate_source_fingerprint':fp,'runtime_dependency_facts':read(HERE/'runtime_dependency_facts.json'),'checks':checks}
h.save_checkpoint(HERE/'phase_checkpoint_initial.json',checkpoint)
assert not h.validate_checkpoint(h.load_checkpoint(HERE/'phase_checkpoint_initial.json'))
print(json.dumps({'checkpoint':'phase_checkpoint_initial.json','checks':len(checks),'native_assertions':sum(len(x.get('native_assertions',[])) for x in checks),'resume_plan':h.resume_plan(checkpoint,repaired_runtime_candidate=True)}))
