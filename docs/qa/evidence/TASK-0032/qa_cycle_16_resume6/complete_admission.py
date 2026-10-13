import sys,json,hashlib,importlib.util,shutil,subprocess,time,os
from pathlib import Path
sys.dont_write_bytecode=True
N=Path(__file__).resolve().parent;E=N.parent;ROOT=N.parents[4];P=E/'qa_cycle_16_resume3';H=E/'implementation/repair_16/package_admission_helper_r3';sys.path.insert(0,str(ROOT))
from tools.qa import qa_harness as q
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def save(n,v):(N/n).write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8')
spec=importlib.util.spec_from_file_location('oldqa',E/'qa_cycle_15_warning/offline.py');o=importlib.util.module_from_spec(spec);spec.loader.exec_module(o)
assert q.sha256_json(read(o.ANCHOR))=='5ba451b66c3a12edc94310dfafd8e1762fdef9147c81763c88b83a66d52c783a'
assert q.sha256_json(read(o.WARNING_ANCHOR))=='62563f71765e1433688ecac19ad1194f1518b3636ceafe7be2ea860514f9ae18'
assert sha(H/'freeze.json')=='6168e9164da505590766c451dcc144ef14f09e4504dc3f762021be9b80990036';assert sha(H/'recipe.json')=='2bd8d43ee1d62543122e80b11580cfcc31e13c18f6709eb2f973b9a9437ede36'
assert all(sha(H/p)==v['sha256'] for p,v in read(H/'freeze.json')['files'].items())
history=read(P/'history_before.json');history['qa_cycle_16_resume3']={'count':80,'seal_sha256':'a0fb6c30eaea27896cf70f5149b6edbc943b1858b49ec70b82f85402688d6177'};history['qa_cycle_16_resume4']={'count':119,'seal_sha256':'e152bf0ee278c4b1a406bd1ccd3f82b73492b8a812b7373ffbb4bf5691cbfb63'};history['qa_cycle_16_resume5']={'count':78,'seal_sha256':'dd3f7b1961777f41982acbe9756ae6a09846fb412d64d920c36e7a0401179fbe'};count=0
for d,v in history.items():
 sn='operator_wait_sealed_hashes.json' if d in {'qa_cycle_4','qa_cycle_4_resume_20261008','qa_cycle_5','qa_iwer_resume_20261008','qa_cycle_13','qa_cycle_16_resume3','qa_cycle_16_resume5'} else 'sealed_hashes.json'
 assert sha(E/d/sn)==v['seal_sha256'];seal=read(E/d/sn);assert all(sha(E/d/p)==h for p,h in seal.items());count+=len(seal)
assert count==2317;save('history_before.json',history)
s=o.snapshot();assert s['count']==54 and not s['mismatches'];save('source_before.json',s);pres=o.preservation();assert not pres['failures'];save('preservation_before.json',pres)
runtime=o.facts();save('runtime_before.json',runtime)
prior_runtime=read(P/'runtime_before.json');assert runtime[str(o.NODE)]==prior_runtime[str(o.NODE)]
assert runtime[str(o.PYTHON)]['sha256']=='10d845f50a2af64e3500bb2fcb348b5bc98a75d8ddada63e45ba1da6a1fc79d1'
cp=q.load_checkpoint(P/'phase_checkpoint_partial.json');comparisons=[]
for row in cp['checks']:
 if row['status'] in ('PASS_CURRENT','PASS_REUSED'):
  old=row['fingerprint_facts'];now=q.fingerprint(ROOT,[v['path'] for v in old['files']],old['metadata']);decision=q.compare_fingerprints(old,now);assert decision['result']=='REUSE';comparisons.append({'check_id':row['check_id'],'comparison':decision});row['status']='PASS_REUSED'
assert sha(P/'helper14.log')==read(P/'helper14_result.json')['log_sha256'] and read(P/'helper14_result.json')['exit']==0
os.environ['XR_GATEWAY_WEBSOCKETS_PATH']=o.WS
results=read(N/'fresh_python_results.json')
assert [x['name'] for x in results]==['focused','composition','project','usd','unittest','build','helper16']
assert all(x['exit']==0 and sha(N/x['log'])==x['log_sha256'] for x in results[:6])
failed=results[-1];results=results[:6]
kitpy=Path('D:/ov/kit-app-template-llmpda-1103/_build/windows-x86_64/release/kit/python/python.exe')
assert sha(kitpy)=='97f5b57ad5a91f8ddfc359500dcf3d29d3fa4ffe77035593a7ec7fbc47d76e12'
assert subprocess.check_output([str(kitpy),'--version'],text=True).strip()=='Python 3.12.13'
commands=[('helper16',[str(kitpy),'-B',str(E/'implementation/repair_15/native_warning_helper_r2/test_observation.py')]),('helper14',[str(o.PYTHON),'-B',str(H/'test_preflight.py')])]
for name,command in commands:
 start=time.time();logname=name+'_corrected.log'
 with (N/logname).open('w',encoding='utf-8') as log:r=subprocess.run(command,cwd=ROOT,stdout=log,stderr=subprocess.STDOUT,timeout=60)
 results.append({'name':name,'argv':command,'exit':r.returncode,'seconds':time.time()-start,'log':logname,'log_sha256':sha(N/logname)});save('fresh_python_results_corrected.json',results);print(name,r.returncode,flush=True)
 assert r.returncode==0
save('runner_correction.json',{'classification':'TEST_ERROR','failed_invocation_preserved':failed,'required_kit_python':str(kitpy),'sha256':sha(kitpy),'version':'Python 3.12.13','no_source_or_test_changes':True,'passed_four_commands_and_517_not_repeated':True})
assert o.facts()==runtime and o.snapshot()==s;save('runtime_after_offline.json',o.facts())
for row in cp['checks']:
 name={'T32-warning-unit8':'focused','T32-composition-unit24':'composition','T32-warning-helper16':'helper16'}.get(row['check_id'],row['check_id'].removeprefix('T32-'))
 if name in {x['name'] for x in results}:
  meta={'runtime':runtime,'command':next(x for x in results if x['name']==name),'source_checkpoint':o.CHECKPOINT_SHA,'dependency_change':'Python executable changed, version unchanged; actual fresh execution'}
  paths=sorted(set(list(s['sha256'])+[x['path'] for x in row['fingerprint_facts']['files']]+[Path(__file__).relative_to(ROOT).as_posix()]))
  fp=q.fingerprint(ROOT,paths,meta);row.update(status='PASS_CURRENT',valid=True,invalidation_reason=None,candidate=s,origin={'task':'TASK-0032','cycle':16,'commit':row['origin']['commit'],'attempt':'resume6'},fingerprint_facts=fp,dependency_facts=meta,evidence={next(x['log'] for x in results if x['name']==name):next(x['log_sha256'] for x in results if x['name']==name)});row.pop('provenance',None)
save('helper14_result.json',{'exit':0,'tests':14,'log_sha256':sha(N/'helper14_corrected.log'),'helper_freeze':sha(H/'freeze.json'),'runtime':runtime})
sys.path.insert(0,str(H));from preflight import profile_snapshot
profile=profile_snapshot(Path(read(H/'recipe.json')['profile']['path']));assert profile['raw_sha256']=='20afcce9504160b78e866b2edb8203da5e0808f4a3be2e4681705cf075a225d0';assert profile['settings']==read(H/'current_profile.json')['settings']
B=N/'browser_run';B.mkdir()
f=read(P/'runtime_recipe_frozen.json')
for name,h in f['files'].items():assert sha(P/'browser_run'/name)==h;shutil.copyfile(P/'browser_run'/name,B/name)
(B/'current_profile.json').write_text(json.dumps(profile,indent=2)+'\n');f['files']['current_profile.json']=sha(B/'current_profile.json');f['profile_sha256']=profile['raw_sha256'];f['argv']=[x.replace('qa_cycle_16_resume3','qa_cycle_16_resume6') for x in f['argv']];f['output']=str(B);f['prior_attempt_seal']=sha(E/'qa_cycle_16_resume5/operator_wait_sealed_hashes.json');f['profile_exception']='Root approved fresh20afcce baseline, same safe settings, unknown historical raw delta; no native reuse';capture=E/'qa_cycle_16_capture_plan'; assert sha(capture/'capture.js')=='eb1d258fd3d093e0bb1586505465e17bdc16274d09ea863fc578278dc8a73eb8'; assert sha(capture/'recipe.md')=='f21f59516e3efe604a301b6571ff76e875e5b14e6f645477c6cd10ddc15b1af5'; f['browser_capture']={str(capture/n):sha(capture/n) for n in ('capture.js','recipe.md','dry_run_final.json')}; f['previous_functional_checkpoint']=sha(E/'qa_cycle_16_resume4/phase_checkpoint_final.json'); f['native_reuse']=False; f['parent_runtime']=runtime; f['kit_python']={'path':str(kitpy),'sha256':sha(kitpy),'version':'Python 3.12.13'}; f['fresh_gate27_sha256']=sha(E/'orchestrator/pre_qa_27_runtime_refresh_ready.json'); save('runtime_recipe_frozen.json',f)
cp.update(state='OFFLINE_READY',verdict=None,overall_qa_complete=False);cp.pop('partial_observations',None);assert not q.validate_checkpoint(cp);q.save_checkpoint(N/'phase_checkpoint_offline.json',cp)
save('reuse_decision.json',{'prior_file_comparisons':comparisons,'javascript53_reused':True,'fresh_python_checks':results,'python_drift':read(N/'runtime_drift.json'),'gate118_unchanged_authority':{'original':sha(P/'gate_original.json'),'warning':sha(P/'gate_warning.json')},'source54_exact':True,'prior2317_exact':True,'current_profile':profile,'native_reuse':False})
print(json.dumps({'READY':True,'source54':True,'prior2317':True,'javascript53_reused':True,'fresh_python_commands':8,'runtime_recipe_sha256':sha(N/'runtime_recipe_frozen.json')}))


