import json,hashlib,shutil
from pathlib import Path
N=Path(__file__).resolve().parent;R=N.parent/'qa_cycle_16_resume';B=R/'browser_run';NB=N/'browser_run'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,v):p.write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8')
before=read(B/'dependency_before_launch.json');after=read(B/'dependency_after.json')
delta={p:{'before':h,'after':after['files'].get(p)} for p,h in before['files'].items() if after['files'].get(p)!=h}
assert len(delta)==1 and next(iter(delta)).endswith('user.config.json')
assert before['python_node']==after['python_node']
assert {k:v for k,v in before['profile'].items() if k!='raw_sha256'}=={k:v for k,v in after['profile'].items() if k!='raw_sha256'}
save(N/'profile_comparison.json',{'raw_delta':delta,'allowlisted_records_identical':True,'before':before['profile'],'after':after['profile'],'unallowlisted_semantic_delta':'UNKNOWN','native_reuse_valid':False})
save(NB/'current_profile.json',after['profile'])
for name in ('phase_checkpoint_offline.json','reuse_decision.json','offline_ready.json','source_before.json'):shutil.copyfile(R/name,N/name)
f=read(R/'runtime_recipe_frozen.json')
for n,h in f['files'].items():
 if n!='current_profile.json':assert sha(NB/n)==h
f['files']['current_profile.json']=sha(NB/'current_profile.json')
f['argv']=[s.replace('qa_cycle_16_resume','qa_cycle_16_resume2') for s in f['argv']]
f['output']=str(NB)
f['profile_sha256']=after['profile']['raw_sha256']
f['scheduling_correction']='Connect/catalog and Enter XR, observe decoded stereo FIRST; then arm once30s, require usable clean active-stream quality BEFORE selection/START.'
f['profile_exception']={'old_snapshot':read(R/'runtime_recipe_frozen.json')['files']['current_profile.json'],'new_snapshot':sha(NB/'current_profile.json'),'new_raw':after['profile']['raw_sha256'],'allowlisted_identical':True,'native_reuse':False,'root_review_required':True}
f['prior_attempt_seal']=sha(R/'sealed_hashes.json');f['production_helper_changes']=[]
save(N/'runtime_recipe_frozen.json',f)
save(N/'continuation_admission.json',{'same_source54':True,'same_helper_pins_except_declared_profile_snapshot':True,'same_runtime_dependency_files_except_raw_profile':True,'current_profile':after['profile']['raw_sha256'],'prior_seal':sha(R/'sealed_hashes.json'),'offline8_reuse':True,'helper10_reuse':sha(R/'helper10_result.json'),'runtime_started':False})
print(json.dumps({'prior_seal':sha(R/'sealed_hashes.json'),'prior_report':sha(R/'report.md'),'prior_verdict':sha(R/'verdict.json'),'next_recipe':sha(N/'runtime_recipe_frozen.json'),'profile_snapshot':sha(NB/'current_profile.json'),'profile_comparison':sha(N/'profile_comparison.json')}))
