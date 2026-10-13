import sys,json,hashlib,importlib.util,shutil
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
history=read(P/'history_before.json');history['qa_cycle_16_resume3']={'count':80,'seal_sha256':'a0fb6c30eaea27896cf70f5149b6edbc943b1858b49ec70b82f85402688d6177'};history['qa_cycle_16_resume4']={'count':119,'seal_sha256':'e152bf0ee278c4b1a406bd1ccd3f82b73492b8a812b7373ffbb4bf5691cbfb63'};count=0
for d,v in history.items():
 sn='operator_wait_sealed_hashes.json' if d in {'qa_cycle_4','qa_cycle_4_resume_20261008','qa_cycle_5','qa_iwer_resume_20261008','qa_cycle_13','qa_cycle_16_resume3'} else 'sealed_hashes.json'
 assert sha(E/d/sn)==v['seal_sha256'];seal=read(E/d/sn);assert all(sha(E/d/p)==h for p,h in seal.items());count+=len(seal)
assert count==2239;save('history_before.json',history)
s=o.snapshot();assert s['count']==54 and not s['mismatches'];save('source_before.json',s);pres=o.preservation();assert not pres['failures'];save('preservation_before.json',pres)
runtime=o.facts();assert runtime==read(P/'runtime_before.json');save('runtime_before.json',runtime)
cp=q.load_checkpoint(P/'phase_checkpoint_partial.json');comparisons=[]
for row in cp['checks']:
 if row['status'] in ('PASS_CURRENT','PASS_REUSED'):
  old=row['fingerprint_facts'];now=q.fingerprint(ROOT,[v['path'] for v in old['files']],old['metadata']);decision=q.compare_fingerprints(old,now);assert decision['result']=='REUSE';comparisons.append({'check_id':row['check_id'],'comparison':decision});row['status']='PASS_REUSED'
assert sha(P/'helper14.log')==read(P/'helper14_result.json')['log_sha256'] and read(P/'helper14_result.json')['exit']==0
sys.path.insert(0,str(H));from preflight import profile_snapshot
profile=profile_snapshot(Path(read(H/'recipe.json')['profile']['path']));assert profile['raw_sha256']=='5a8532fe4771aa61dd7c9f7bfbab065f2e302637b5ecd6fc7aab6911a12a27cb';assert profile['settings']==read(H/'current_profile.json')['settings']
B=N/'browser_run';B.mkdir()
f=read(P/'runtime_recipe_frozen.json')
for name,h in f['files'].items():assert sha(P/'browser_run'/name)==h;shutil.copyfile(P/'browser_run'/name,B/name)
(B/'current_profile.json').write_text(json.dumps(profile,indent=2)+'\n');f['files']['current_profile.json']=sha(B/'current_profile.json');f['profile_sha256']=profile['raw_sha256'];f['argv']=[x.replace('qa_cycle_16_resume3','qa_cycle_16_resume5') for x in f['argv']];f['output']=str(B);f['prior_attempt_seal']=sha(E/'qa_cycle_16_resume4/sealed_hashes.json');f['profile_exception']='Root approved fresh5a8532 baseline, same safe settings, unknown historical raw delta; no native reuse';capture=E/'qa_cycle_16_capture_plan'; assert sha(capture/'capture.js')=='eb1d258fd3d093e0bb1586505465e17bdc16274d09ea863fc578278dc8a73eb8'; assert sha(capture/'recipe.md')=='f21f59516e3efe604a301b6571ff76e875e5b14e6f645477c6cd10ddc15b1af5'; f['browser_capture']={str(capture/n):sha(capture/n) for n in ('capture.js','recipe.md','dry_run_final.json')}; f['previous_functional_checkpoint']=sha(E/'qa_cycle_16_resume4/phase_checkpoint_final.json'); f['native_reuse']=False; save('runtime_recipe_frozen.json',f)
cp.update(state='OFFLINE_READY',verdict=None,overall_qa_complete=False);cp.pop('partial_observations',None);assert not q.validate_checkpoint(cp);q.save_checkpoint(N/'phase_checkpoint_offline.json',cp)
save('reuse_decision.json',{'offline8':comparisons,'helper14_reused':sha(P/'helper14_result.json'),'gate118_reused':{'original':sha(P/'gate_original.json'),'warning':sha(P/'gate_warning.json')},'source54_exact':True,'prior2239_exact':True,'current_profile':profile,'native_reuse':False})
print(json.dumps({'READY':True,'source54':True,'prior2239':True,'offline8_reused':True,'helper14_reused':True,'runtime_recipe_sha256':sha(N/'runtime_recipe_frozen.json')}))
