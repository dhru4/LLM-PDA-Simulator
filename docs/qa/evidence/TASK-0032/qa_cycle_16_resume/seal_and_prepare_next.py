import json,hashlib,shutil,time
from pathlib import Path
R=Path(__file__).resolve().parent; E=R.parent; N=E/'qa_cycle_16_resume2'; B=R/'browser_run'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,v):p.write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8')
checks=read(B/'native_checks.json'); assert all(x['passed'] for x in checks)
assert read(B/'exit.json')['code']==0 and read(B/'exit.json')['natural']
assert read(B/'credentials_cleanup.json')['removed']
assert not read(R/'final_owned_cleanup.json')['owned_processes'] and not read(R/'final_owned_cleanup.json')['listeners']
assert not read(B/'source_after.json')['mismatches']
assert not read(B/'preservation_after.json')['failures']
history=read(R/'history_before.json')
for d,v in history.items():
 sn='operator_wait_sealed_hashes.json' if d in {'qa_cycle_4','qa_cycle_4_resume_20261008','qa_cycle_5','qa_iwer_resume_20261008','qa_cycle_13'} else 'sealed_hashes.json'
 assert sha(E/d/sn)==v['seal_sha256']
 assert all(sha(E/d/p)==h for p,h in read(E/d/sn).items())
save(R/'history_final.json',{'exact':True,'files':1907})
profile=read(B/'control_profile.json'); profile.pop('records',None)
v={'verdict':'FAIL','scope':'QA acquisition timing only; overall Task7 incomplete','classification_recommendation':'TEST_ERROR','regular_cycle':15,'qa_unblock_attempt':16,'production_defect_established':False,'first_failed_requirement':'Once-only 30-second quality window completed before Enter XR; active decoded-stream coverage NOT_EXECUTED','package_checks':79,'native_checks':len(checks),'actual_stereo_pixels':'browser/media_observed.jpg','warning_view_before_trial':{'owned':True,'visible':False,'failed':False},'quality':profile,'trial_started':False,'natural_exit':0,'owned_cleanup':True,'source54_exact':True,'prior1907_exact':True,'continuation':'Root approved unchanged helper with arm after first decoded frames, before selection/START'}
save(R/'verdict.json',v)
cp=read(R/'phase_checkpoint_offline.json'); cp.update(state='SCOPED_FAIL',verdict='FAIL',classification='TEST_ERROR',overall_qa_complete=False,first_failed_tier=3,executed_subsets=v);save(R/'phase_checkpoint_final.json',cp)
(R/'report.md').write_text('# Scoped QA timing failure\n\nPackage admission 79/79, native startup and cleanup '+str(len(checks))+'/'+str(len(checks))+', default verified TLS, Connect/catalog and actual cockpit/highway in both decoded views passed. The native warning view was owned, hidden and healthy.\n\nThe once-only monitor passed its measured limits (2.1275%, maximum 1.351 ms) and released cleanly, but its 30-second window ended before XR entry because context restoration delayed the action. Active-stream quality is unproved. No selection, PREPARE, START, warning trial or scientific mutation occurred. This is a QA acquisition scheduling error, not a demonstrated production defect.\n\nKit exited naturally with code 0; HTTPS shutdown returned; all owned listeners/processes and exact matching ephemeral credentials were removed. The observer retained 1249/1249 samples with no overflow or failure. Source54 and prior1907 sealed artifacts remain exact. Raw native profile facts remain unexcluded; historical semantic drift remains unknown.\n\nRoot authorized same-helper continuation in a unique directory: establish decoded stereo first, arm once for 30 seconds, require usable clean quality, then interact. No prior receipt is rewritten and regular cycle15 is unchanged.\n',encoding='utf-8')
seal={p.relative_to(R).as_posix():sha(p) for p in R.rglob('*') if p.is_file() and '__pycache__' not in p.parts and p.name!='sealed_hashes.json'};save(R/'sealed_hashes.json',seal)
N.mkdir(); NB=N/'browser_run';NB.mkdir()
f=read(R/'runtime_recipe_frozen.json')
for n,h in f['files'].items():assert sha(B/n)==h;shutil.copyfile(B/n,NB/n)
before=read(B/'dependency_before_launch.json'); after=read(B/'dependency_after.json')
assert before['files']==after['files'] and before['python_node']==after['python_node']
assert before['profile']['raw_sha256']==after['profile']['raw_sha256']
for name in ('phase_checkpoint_offline.json','reuse_decision.json','offline_ready.json','source_before.json'):
 shutil.copyfile(R/name,N/name)
f['argv']=[s.replace('qa_cycle_16_resume','qa_cycle_16_resume2') for s in f['argv']]
f['scheduling_correction']='Observe Connect/catalog, Enter XR and first decoded stereo; then create arm marker once, require 30-second usable active-stream coverage and clean release BEFORE selection/START.'
f['prior_attempt_seal']=sha(R/'sealed_hashes.json');f['production_helper_changes']=[]
save(N/'runtime_recipe_frozen.json',f)
save(N/'continuation_admission.json',{'same_source54':True,'same_helper_pins':True,'same_runtime_dependency_files':True,'same_current_profile':after['profile']['raw_sha256'],'prior_seal':sha(R/'sealed_hashes.json'),'offline8_reuse':True,'helper10_reuse':sha(R/'helper10_result.json'),'root_scheduling_correction_approved':True,'runtime_started':False})
print(json.dumps({'seal':sha(R/'sealed_hashes.json'),'sealed_files':len(seal),'report':sha(R/'report.md'),'verdict':sha(R/'verdict.json'),'next_recipe':sha(N/'runtime_recipe_frozen.json')}))
