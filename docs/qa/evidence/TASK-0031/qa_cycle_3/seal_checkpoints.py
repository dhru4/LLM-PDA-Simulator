"""QA3 exact phase receipts using the existing harness; no automatic reuse waiver."""
import copy,hashlib,json,re,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[5];HERE=Path(__file__).resolve().parent;BASE=HERE.parent;sys.path.insert(0,str(ROOT))
from tools.qa import qa_harness as h
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest();rel=lambda p:p.relative_to(ROOT).as_posix()
def write(name,value):
 p=HERE/name;assert not p.exists(),name;p.write_text(json.dumps(value,indent=2)+'\n')
cp=BASE/'implementation/repair_3/checkpoint-after-01.json';assert sha(cp)=='ef4b0cf0f4e58599a496965d95c63d88687e27a153971fd47f2c5ccc7801a9c9';source=read(cp);baseline=read(BASE/'orchestrator/accepted_baseline.json');prior=read(HERE/'prior_evidence_checkpoint.json')['files']
assert all(sha(ROOT/p)==v['sha256'] for p,v in source['files'].items());write('source_checkpoint_after.json',{'result':'PASS','checkpoint_sha256':sha(cp),'source':source['files']})
assert all(sha(ROOT/p)==v for p,v in prior.items());write('historical_preservation_after.json',{'result':'PASS','count':len(prior),'files':prior})
assert read(HERE/'protected_preservation_after.json')['passed']
mp=BASE/'orchestrator/checkpoint_dependency_map.json';assert sha(mp)=='7df3b9420ba4f29bb5256273af6821f15792be9b5461fede9cbd847da8e00a5b';mapping=read(mp);derived=copy.deepcopy(mapping)
derived['candidate_source_checkpoint_sha256']=sha(cp)
derived['domain_paths']['qa_fault'] += [rel(HERE/'native_startup_fault.py'),rel(HERE/'run_native_startup_fault.py')]
derived['domain_paths']['qa_confidence']=[rel(HERE/x) for x in ['native_confidence.py','confidence_client.mjs','run_native_confidence.py']]
derived['domain_paths']['qa_common_native_recipe'].append(rel(HERE/'capture_runtime_dependencies.py'))
derived['check_impacts']['final_confidence_gate']['additional_domains'].append('qa_confidence')
derived['derivation']='QA3 additive exact helper mapping and repaired candidate digest. Original Root map/authority unchanged; no profile or high-risk exclusions.'
write('checkpoint_dependency_map_current.json',derived)
rules=['AGENTS.md','PROJECT_RULES.md','docs/DEVELOPMENT_WORKFLOW.md','docs/TEST_MATRIX.md','docs/qa/QA_PROTOCOL.md','docs/qa/REGRESSION_BASELINE.md','docs/RELEASE_PROCESS.md','docs/XR_WEBXR_GOVERNANCE.md','docs/qa/evidence/TASK-0031/orchestrator/qa_scope.json','docs/qa/evidence/TASK-0031/research/design-r1.md','docs/qa/evidence/TASK-0031/research/design-r1-config-clarification.md','docs/qa/evidence/TASK-0031/research/repair_3-ownership-review.md']
paths=sorted(set(source['files'])|set(baseline['baseline_source'])|set(rules)|{'scenes/highway_v4_physics.usda','docs/qa/evidence/TASK-0028/owner_override_5_20261004/qa/early_tor_1/early_tor_fixture.json','conditions/fixed_visual_only.json','conditions/no_warning_control.json','scenarios/m8_condition_demo.json','apps/kit1103/application_provenance.json','apps/kit1103/llmpda.sim.xr.kit','tools/launch_xr_gateway.py','tools/launch_meta_xr_simulator.py','tools/launch_kit1103.py','tools/create_xr_gateway_credentials.ps1','tools/qa/qa_harness.py','docs/qa/qa_harness_config.json'})
assert all((ROOT/p).is_file() for p in paths)
fp=h.fingerprint(ROOT,paths,{'task':'TASK-0031','cycle':3,'source_commit':source['head'],'candidate_checkpoint':sha(cp),'anchor_canonical_sha256':'2608d3d2daabd92a26563b3fa4a666d3a92702903b89cf1df76725f4b647304f','scope_sha256':sha(BASE/'orchestrator/qa_scope.json')});write('candidate_fingerprint.json',fp)
plans=[
 ('xr6_native_smoke',['smoke_b991e50433024201becd0f0a7fca7d7d'],['native_smoke.py','smoke_client.mjs','run_native.py']),
 ('xr6_native_feature',['feature_29098bbd2cbd42d9b66573c209ed9225'],['native_feature.py','feature_client.mjs','run_native_feature.py']),
 ('xr6_native_security',['adversarial_3fe423b787b64167bbcbf33e77a78c33'],['native_adversarial.py','adversarial_client.mjs','run_native_adversarial.py']),
 ('xr6_audit_fault_pre',['fault_pre_466e5e6809f04e6f961e99956ebe9ed7','startup_fault_9ac8cdd947dd4d4d815bb8fdb06201bb'],['native_fault.py','fault_client.mjs','run_native_fault.py','native_startup_fault.py','run_native_startup_fault.py']),
 ('xr6_audit_fault_post',['fault_post_3e8ef0558dce46408c3fd5655d94f29b'],['native_fault.py','fault_client.mjs','run_native_fault.py']),
 ('xr6_audit_bounds_cancellation',['bounds_16a5cd3fe43945b2ae5941adeadd92b9'],['native_bounds.py','bounds_client.mjs','run_native_bounds.py','independent_audit_bounds.py']),
 ('final_confidence_gate',['final_confidence_e03ee4f15b4447b08c25307ad8ef9fdf'],['native_confidence.py','confidence_client.mjs','run_native_confidence.py'])]
checks=[];all_runs=[];profile_diffs=[]
def row(cid,helpers):
 own=derived['check_impacts'][cid];reference=h.fingerprint(ROOT,paths+[rel(HERE/n) for n in helpers],fp['metadata'])
 return {'check_id':cid,'status':'PASS_CURRENT','origin':{'source_task':'TASK-0031','source_cycle':3,'source_commit':source['head']},'candidate':{'task':'TASK-0031','cycle':3,'commit':source['head'],'source_checkpoint_sha256':sha(cp)},'reference':reference,'fingerprint_digest':reference['digest'],'domains':sorted(set(derived['common_native_domains']+own['additional_domains'])),'dependencies':own.get('dependencies',derived['common_native_dependencies']),'valid':True,'invalidation_reason':None,'helper_sha256':{n:sha(HERE/n) for n in helpers},'evidence_sha256':{},'native_assertions':[]}
tier=row('xr6_tier1_repository',['run_tier1.py','preflight.mjs']);tier['evidence_sha256']={rel(HERE/n):sha(HERE/n) for n in ['tier1_commands.json','pre_qa_independent.json','production_import_preflight.json','validate_project.log','validate_usd_paths.log','unittest_full.log','javascript.log','build_extension.log']};tier['executed_commands']=read(HERE/'tier1_commands.json');assert tier['executed_commands']['result']=='PASS';assert read(HERE/'pre_qa_independent.json')['result']=='PRE_QA_READY';checks.append(tier)
for cid,runs,helpers in plans:
 helpers=helpers+['capture_runtime_dependencies.py'];item=row(cid,helpers);item['origin']['runs']=runs;item['runtime_dependencies']=[]
 for name in runs:
  d=HERE/name;all_runs.append(d);review=read(d/'independent_review.json');assert review['result']=='PASS' and review['natural_exit']==0
  frozen=read(d/'helper_inputs_before.json')
  # The startup run additionally freezes all sibling scripts; exact phase helpers existed before launch.
  for helper in helpers:
   assert item['helper_sha256'][helper]==frozen[str(HERE/helper)],(name,helper)
  native=read(d/'native.json')['checks'];assert all(x['passed'] for x in native)
  item['native_assertions'] += [{'check_id':cid+'.'+name.split('_')[0]+'.'+str(i+1)+'.'+x['name'],'status':'PASS_CURRENT','origin_run':name,'observed':x} for i,x in enumerate(native)]
  item['evidence_sha256'].update({rel(p):sha(p) for p in d.rglob('*') if p.is_file()})
  before=read(d/'runtime_dependencies_before.json');after=read(d/'runtime_dependencies_after.json');changed=[p for p,v in after['files'].items() if before['files'].get(p)!=v]
  item['runtime_dependencies'].append({'run':name,'before':before,'after':after,'changed_files':changed})
  leaves=[]
  for p,values in before['profile_setting_value_digests'].items():
   current=after['profile_setting_value_digests'][p]
   for key in sorted(set(values)|set(current)):
    if values.get(key)!=current.get(key):leaves.append({'file':p,'key':key,'before':values.get(key),'after':current.get(key)})
  profile_diffs.append({'run':name,'changed_files':changed,'changed_settings':leaves})
 item['reuse_constraint']='Compare exact recorded execution inputs and current candidate/dependencies through existing harness. Raw profiles may differ; no setting exclusions or automatic compatibility approval. Unknown or acceptance-relevant drift invalidates affected reuse. Current executed PASS remains factual.'
 if cid=='xr6_audit_bounds_cancellation':
  offline=HERE/'offline_bounds_83c774a3c134405e93212d631395950e';assert read(offline/'verdict.json')['result']=='PASS';item['offline_assertions']=read(offline/'results.json');item['evidence_sha256'].update({rel(p):sha(p) for p in offline.rglob('*') if p.is_file()});item['offline_provenance']='Exact real CommandAudit module loaded independently by path without Kit/package startup. Public for_tests seam only; not native evidence.'
 checks.append(item)
write('profile_dependency_review.json',{'runs':profile_diffs,'exclusions':[],'research_reference':{'path':rel(BASE/'research/repair_3-profile-provenance.md'),'sha256':sha(BASE/'research/repair_3-profile-provenance.md')},'assessment':'Installed-source explanation of startup progress denominator only; preserve raw values. No exact per-run writer proof or future reuse exemption inferred.'})
current=read(HERE/'final_process_inventory.json');owned=[read(d/'ownership.json')['identity'] for d in all_runs];ids={x['ProcessId'] for x in owned}
def birth(v):
 match=re.search(r'/Date\((\d+)\)/',str(v))
 if match:return int(match.group(1))
 from datetime import datetime
 return int(datetime.fromisoformat(v.replace('Z','+00:00')).timestamp()*1000)
assert not [x for x in current if any(x['ProcessId']==y['ProcessId'] and birth(x['CreationDate'])==birth(y['CreationDate']) and x['ExecutablePath']==y['ExecutablePath'] for y in owned)]
assert not [x for x in current if x['ParentProcessId'] in ids]
assert read(HERE/'final_endpoint_listeners.json')==[]
assert all(read(d/'credentials_cleanup.json')['removed'] for d in all_runs)
write('final_cleanup.json',{'result':'PASS','owned_kit_identities':owned,'all_natural_exit_zero':True,'owned_roots_and_children_absent':True,'port19443_listeners':[],'all_eight_credential_directories_removed':True,'no_forced_termination':True,'scene_sha256':sha(ROOT/'scenes/highway_v4_physics.usda'),'source21_unchanged':True,'prior_evidence649_unchanged':True,'protected4982_unchanged':True,'failed_journal_truth':'Injected failures retained quarantine through process lifetime; no clean audit recovery claimed for failed owners. Native process/resource teardown was natural and complete.'})
checkpoint={'schema_version':1,'task_id':'TASK-0031','qa_cycle':3,'overall_verdict':'PASS','source_map_sha256':sha(mp),'current_map_sha256':sha(HERE/'checkpoint_dependency_map_current.json'),'candidate_fingerprint':fp,'source_after_sha256':sha(HERE/'source_checkpoint_after.json'),'history_after_sha256':sha(HERE/'historical_preservation_after.json'),'checks':checks,'policy':'All current executions; no inherited/reused PASS. Future reuse requires exact harness fingerprints/dependency facts and impact eligibility. No profile exclusion; prior failures remain unchanged.'}
h.save_checkpoint(HERE/'phase_checkpoint_final.json',checkpoint);assert not h.validate_checkpoint(h.load_checkpoint(HERE/'phase_checkpoint_final.json'))
write('checkpoint_validation.json',{'result':'PASS','checkpoint_sha256':sha(HERE/'phase_checkpoint_final.json'),'stable_phase_ids':[x['check_id'] for x in checks],'native_assertions':sum(len(x['native_assertions']) for x in checks),'status_counts':{'PASS_CURRENT':len(checks)},'raw_harness_resume_plan':h.resume_plan(checkpoint,repaired_runtime_candidate=True),'future_rule':'No automatic extra runtime run from this receipt. Reevaluate eligibility and requirements; a newly repaired runtime candidate still requires final confidence.'})
print(json.dumps({'checks':len(checks),'native_assertions':sum(len(x['native_assertions']) for x in checks),'checkpoint_sha256':sha(HERE/'phase_checkpoint_final.json'),'cleanup':'PASS'}))
