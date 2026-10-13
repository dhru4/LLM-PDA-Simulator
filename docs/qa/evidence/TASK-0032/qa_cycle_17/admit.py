import sys,json,hashlib,importlib.util,subprocess,time,os,shutil
from pathlib import Path
sys.dont_write_bytecode=True
N=Path(__file__).resolve().parent; E=N.parent; ROOT=N.parents[4]; P=E/'qa_cycle_16_resume6'; H=E/'implementation/repair_16/package_admission_helper_r3'
sys.path.insert(0,str(ROOT));sys.path.insert(0,str(N))
import source_expectations_v17 as o
from tools.qa import qa_harness as q
read=o.read;sha=o.sha
def save(n,v):(N/n).write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8')
assert q.sha256_json(read(o.ANCHOR))=='5ba451b66c3a12edc94310dfafd8e1762fdef9147c81763c88b83a66d52c783a'
assert q.sha256_json(read(o.WARNING_ANCHOR))=='62563f71765e1433688ecac19ad1194f1518b3636ceafe7be2ea860514f9ae18'
assert sha(o.CHECKPOINT)=='a51163da293fae7847bfefaacd70412c87d21327eaab9e970eecdc031e407c80'
assert sha(E/'implementation/repair_17/placement_batch/freeze.json')=='f86dc67aa7b9fe7a113622ae169038fd65d643fc76edc1df5ac2c370c06bb701'
assert sha(E/'orchestrator/pre_qa_28_placement_batch_ready.json')=='ea3f003b3b042c2ba7fd6f42b74fe694fe46b7b56d936e0978d3b456a5b537b3'
assert sha(H/'freeze.json')=='6168e9164da505590766c451dcc144ef14f09e4504dc3f762021be9b80990036'
assert all(sha(H/p)==v['sha256'] for p,v in read(H/'freeze.json')['files'].items())
history=read(P/'history_before.json');history[P.name]={'count':128,'seal_sha256':'ddbd42dea41087fe1b7192c617d544874581d8269f0892e4d3910ee552771ccc'}
count=0
for d,v in history.items():
 found=[p for p in (E/d/'sealed_hashes.json',E/d/'operator_wait_sealed_hashes.json') if p.exists() and sha(p)==v['seal_sha256']];assert len(found)==1,d
 seal=read(found[0]);assert all(sha(E/d/p)==h for p,h in seal.items()),d;count+=len(seal)
assert count==2445;save('history_before.json',history)
s=o.snapshot();assert s['count']==54 and not s['mismatches'];save('source_before.json',s)
prior=read(P/'source_before.json');changed=[p for p,h in s['sha256'].items() if prior['sha256'][p]!=h]
assert set(changed)=={'app_exts/llmpda.xr.participant/llmpda_xr_participant/warning_view.py','tests/test_xr_warning_view.py'}
save('source_delta.json',{'changed':changed,'unchanged':52})
pres=o.preservation();assert not pres['failures'];save('preservation_before.json',pres)
runtime=o.facts();prior_runtime=read(P/'runtime_after_offline.json');assert runtime[str(o.NODE)]==prior_runtime[str(o.NODE)];save('runtime_before.json',runtime)
save('runtime_drift.json',{'current':runtime,'prior':prior_runtime,'initial_failure':'QA dependency equality assertion before tests/runtime','classification':'ENVIRONMENT_CHANGE','action':'Refresh affected Python and helper14, retain exact Node/Kit helper16 facts'})
os.environ['XR_GATEWAY_WEBSOCKETS_PATH']=o.WS
g=q.run_pre_qa_gate(ROOT,q.parse_pre_qa_manifest(ROOT/'docs/tasks/active/TASK-0032-xr-task-07-participant-interface.md'),approved_anchor=o.ANCHOR,expected_anchor_digest='5ba451b66c3a12edc94310dfafd8e1762fdef9147c81763c88b83a66d52c783a')
w=q.run_pre_qa_gate(ROOT,read(E/'orchestrator/warning_pre_qa_obligations.json'),approved_anchor=o.WARNING_ANCHOR,expected_anchor_digest='62563f71765e1433688ecac19ad1194f1518b3636ceafe7be2ea860514f9ae18')
save('pre_qa_independent.json',{'original':g,'warning':w});assert g['result']==w['result']=='PRE_QA_READY'
cp=q.load_checkpoint(P/'phase_checkpoint_final.json');comparisons=[]
for row in cp['checks']:
 if row['status'] in ('PASS_CURRENT','PASS_REUSED'):
  old=row['fingerprint_facts'];now=q.fingerprint(ROOT,[x['path'] for x in old['files']],old['metadata']);decision=q.compare_fingerprints(old,now);comparisons.append({'check_id':row['check_id'],'comparison':decision})
  if row['check_id']=='T32-javascript':
   assert decision['result']=='REUSE';row.update(status='PASS_REUSED',valid=True);row['provenance']=q.make_reuse_evidence(check_id=row['check_id'],source_task='TASK-0032',source_cycle=row['origin']['cycle'],source_commit=row['origin']['commit'],current_candidate=o.CHECKPOINT_SHA,fingerprint_facts=old,dependency_facts=row['dependency_facts'],reason='Exact JS53/source/Node fingerprints; placement-only native change')
  else:row.update(status='NOT_EXECUTED',valid=False,invalidation_reason='Changed native placement/source; fresh applicable phase required');row.pop('provenance',None)
kitpy=Path('D:/ov/kit-app-template-llmpda-1103/_build/windows-x86_64/release/kit/python/python.exe')
assert sha(kitpy)=='97f5b57ad5a91f8ddfc359500dcf3d29d3fa4ffe77035593a7ec7fbc47d76e12'
helper16=read(P/'runner_correction.json');assert helper16['sha256']==sha(kitpy)
priorresults=read(P/'fresh_python_results_corrected.json')
for x in priorresults:assert sha(P/x['log'])==x['log_sha256'] and x['exit']==0
helper_pins={str(p.relative_to(ROOT)):sha(p) for folder in (H,E/'implementation/repair_15/native_warning_helper_r2') for p in folder.glob('*.py')}
save('helper_reuse.json',{'status':'PASS_REUSED','helper14':14,'helper16':16,'original_receipt':sha(P/'fresh_python_results_corrected.json'),'source_files':helper_pins,'runtime':runtime,'kit_python':{'path':str(kitpy),'sha256':sha(kitpy)},'reason':'Only production placement/test changed; helper code/pins and correct interpreter bytes identical. Full-source old fingerprint overapproximates helper dependency; explicit scoped mapping retains strict tests.'})
commands=[('focused',[str(o.PYTHON),'-B','-m','unittest','discover','-s','tests','-p','test_xr_warning_view.py','-v']),('composition',[str(o.PYTHON),'-B','-m','unittest','discover','-s','tests','-p','test_xr_interface_composition.py','-v']),('project',[str(o.PYTHON),'-B','tools/validate_project.py']),('usd',[str(o.PYTHON),'-B','tools/validate_usd_paths.py','scenes/highway_v4_physics.usda']),('unittest',[str(o.PYTHON),'-B','-m','unittest','discover','-s','tests','-v']),('build',[str(o.PYTHON),'-B','tools/build_extension.py'])]
results=[]
commands.append(('helper14',[str(o.PYTHON),'-B',str(H/'test_preflight.py')]))
print('Independent READY118; source54/two delta/prior2445; JS53 and Kit helper16 reusable. Fresh affected Python/helper14 checks.',flush=True)
for name,command in commands:
 start=time.time()
 with (N/(name+'.log')).open('w',encoding='utf-8') as log:r=subprocess.run(command,cwd=ROOT,stdout=log,stderr=subprocess.STDOUT,timeout=240)
 results.append({'name':name,'argv':command,'exit':r.returncode,'seconds':time.time()-start,'log':name+'.log','log_sha256':sha(N/(name+'.log'))});save('offline_results.json',results);print(name,r.returncode,flush=True);assert r.returncode==0
assert o.facts()==runtime and o.snapshot()==s;save('runtime_after_offline.json',runtime)
helper_receipt=read(N/'helper_reuse.json');helper_receipt.update(helper14='PASS_CURRENT',helper14_result=results[-1],status='helper16 PASS_REUSED; helper14 PASS_CURRENT');save('helper_reuse.json',helper_receipt)
for row in cp['checks']:
 name={'T32-warning-unit8':'focused','T32-composition-unit24':'composition'}.get(row['check_id'],row['check_id'].removeprefix('T32-'))
 if name in {x[0] for x in commands}:
  meta={'runtime':runtime,'command':next(x for x in results if x['name']==name),'source_checkpoint':o.CHECKPOINT_SHA}
  fp=q.fingerprint(ROOT,list(s['sha256'])+[Path(__file__).relative_to(ROOT).as_posix()],meta)
  row.update(status='PASS_CURRENT',valid=True,invalidation_reason=None,candidate=s,origin={'task':'TASK-0032','cycle':17,'commit':row['origin']['commit']},fingerprint_facts=fp,dependency_facts=meta,evidence={name+'.log':sha(N/(name+'.log'))})
 if row['check_id']=='T32-warning-helper16':
  fp=q.fingerprint(ROOT,list(helper_pins),{'runtime':runtime,'kit_python_sha256':sha(kitpy)});row.update(status='PASS_REUSED',valid=True,invalidation_reason=None,fingerprint_facts=fp,dependency_facts=read(N/'helper_reuse.json'),evidence={'helper_reuse.json':sha(N/'helper_reuse.json')});row['provenance']=q.make_reuse_evidence(check_id=row['check_id'],source_task='TASK-0032',source_cycle=16,source_commit=row['origin']['commit'],current_candidate=o.CHECKPOINT_SHA,fingerprint_facts=fp,dependency_facts=row['dependency_facts'],reason='Exact helper files and pinned Kit interpreter; isolated placement has no helper-test dependency')
sys.path.insert(0,str(H));from preflight import profile_snapshot
profile=profile_snapshot(Path(read(H/'recipe.json')['profile']['path']));assert profile['raw_sha256']=='a10b14f010172c3eedab47288c7ffd31d48ca988cb25a857b96b787c826b3ee6';assert profile['settings']==read(H/'current_profile.json')['settings']
B=N/'browser_run';B.mkdir();f=read(P/'runtime_recipe_frozen.json')
for name,h in f['files'].items():assert sha(P/'browser_run'/name)==h;shutil.copyfile(P/'browser_run'/name,B/name)
prep=(B/'prepare.py').read_text();assert "qa_cycle_15_warning/offline.py" in prep;(B/'prepare.py').write_text(prep.replace('qa_cycle_15_warning/offline.py','qa_cycle_17/source_expectations_v17.py'),encoding='utf-8')
(B/'current_profile.json').write_text(json.dumps(profile,indent=2)+'\n',encoding='utf-8')
for name in ('prepare.py','current_profile.json'):f['files'][name]=sha(B/name)
f.update(argv=[x.replace('qa_cycle_16_resume6','qa_cycle_17') for x in f['argv']],output=str(B),profile_sha256=profile['raw_sha256'],profile_exception='Root current a10b14f baseline, same three safe records; historical drift UNKNOWN/no native reuse',source_checkpoint=o.CHECKPOINT_SHA,source_expectation_utility=sha(N/'source_expectations_v17.py'),fresh_gate28_sha256=sha(E/'orchestrator/pre_qa_28_placement_batch_ready.json'),prior_attempt_seal=sha(P/'sealed_hashes.json'),expectation_delta_only=True)
capture=E/'qa_cycle_16_capture_plan/capture.js';assert sha(capture)=='eb1d258fd3d093e0bb1586505465e17bdc16274d09ea863fc578278dc8a73eb8'
cap=capture.read_text();assert 'qa_cycle_16_resume[0-9]+' in cap;(N/'capture.js').write_text(cap.replace('qa_cycle_16_resume[0-9]+','qa_cycle_17'),encoding='utf-8');f['current_capture_sha256']=sha(N/'capture.js');f['capture_delta']='Output allowlist changes only to exact qa_cycle_17; all cadence/bounds unchanged'
save('runtime_recipe_frozen.json',f)
cp.update(state='OFFLINE_READY',verdict=None,classification=None,cycle=17,overall_qa_complete=False);cp.pop('executed_subsets',None);assert not q.validate_checkpoint(cp);q.save_checkpoint(N/'phase_checkpoint_offline.json',cp)
save('reuse_decision.json',{'comparisons':comparisons,'source_delta':changed,'javascript53':'PASS_REUSED','helper14_16':'PASS_REUSED exact scoped dependencies','fresh_python':results,'native_reuse':False,'preserved_history':count})
print(json.dumps({'OFFLINE_READY':True,'recipe_sha256':sha(N/'runtime_recipe_frozen.json'),'capture_sha256':sha(N/'capture.js')}),flush=True)
