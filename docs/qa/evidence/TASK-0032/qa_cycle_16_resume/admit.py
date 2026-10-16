import sys,os,json,hashlib,importlib.util,copy,subprocess,time
from pathlib import Path
sys.dont_write_bytecode=True
OUT=Path(__file__).resolve().parent;E=OUT.parent;ROOT=OUT.parents[4];sys.path.insert(0,str(ROOT))
spec=importlib.util.spec_from_file_location('oldqa',E/'qa_cycle_15_warning/offline.py');o=importlib.util.module_from_spec(spec);spec.loader.exec_module(o)
from tools.qa import qa_harness as q
read=o.read;sha=o.sha
H=E/'implementation/repair_16/package_admission_helper_r2'
def save(n,v):(OUT/n).write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8')
assert sha(H/'freeze.json')=='bacd85f90d4b429bcb93d4971d9f0e4389fe9ea3b4ca757e311e9729eea61175'
assert sha(H/'recipe.json')=='45029be019f973925532da9eec0a25a030f40e0fc287aece0512be48a15670d2'
assert all(sha(H/p)==r['sha256'] for p,r in read(H/'freeze.json')['files'].items())
s= o.snapshot();assert s['count']==54 and not s['mismatches'];save('source_before.json',s)
assert q.sha256_json(read(o.ANCHOR))==o.EXPECTED and q.sha256_json(read(o.WARNING_ANCHOR))==o.WARNING_EXPECTED
os.environ['XR_GATEWAY_WEBSOCKETS_PATH']=o.WS
for name,manifest,anchor,digest in [('original',q.parse_pre_qa_manifest(ROOT/'docs/tasks/active/TASK-0032-xr-task-07-participant-interface.md'),o.ANCHOR,o.EXPECTED),('warning',read(E/'orchestrator/warning_pre_qa_obligations.json'),o.WARNING_ANCHOR,o.WARNING_EXPECTED)]:
 r=q.run_pre_qa_gate(ROOT,manifest,approved_anchor=anchor,expected_anchor_digest=digest);save('gate_'+name+'.json',r);assert r['result']=='PRE_QA_READY'
history=read(E/'qa_cycle_15_warning/history_before.json');history['qa_cycle_15_warning']={'count':74,'seal_sha256':'3288a1a1bd9f633a28642139a69e376e2015f25d32e932c5ff605ca90dc358ac'}
history['qa_cycle_16']={'count':56,'seal_sha256':'c0477f50ae7ed4feeb03bb6ebb804ddf91d66fec93f3307ad6434accfa619fac'}
for d,v in history.items():
 sn='operator_wait_sealed_hashes.json' if d in {'qa_cycle_4','qa_cycle_4_resume_20261008','qa_cycle_5','qa_iwer_resume_20261008','qa_cycle_13'} else 'sealed_hashes.json';assert sha(E/d/sn)==v['seal_sha256'];assert all(sha(E/d/p)==h for p,h in read(E/d/sn).items())
save('history_before.json',history);pres=o.preservation();save('preservation_before.json',pres);assert not pres['failures']
runtime=o.facts();assert runtime==read(E/'qa_cycle_15_warning/runtime_after_offline.json');save('runtime_before.json',runtime)
cp=q.load_checkpoint(E/'qa_cycle_15_warning/phase_checkpoint_final.json');comparisons=[]
impact=q.repair_impact([],cp,cp['map'],changed_dependencies=['package_admission_helper','native_profile'])
for row in cp['checks']:
 if row['status'] in ('PASS_CURRENT','PASS_REUSED'):
  old=row['fingerprint_facts'];now=q.fingerprint(ROOT,[v['path'] for v in old['files']],old['metadata']);decision=q.compare_fingerprints(old,now);comparisons.append({'check_id':row['check_id'],'comparison':decision});assert decision['result']=='REUSE'
  row['provenance']=q.make_reuse_evidence(check_id=row['check_id'],source_task='TASK-0032',source_cycle=row['origin']['cycle'],source_commit=row['origin']['commit'],current_candidate=o.CHECKPOINT_SHA,fingerprint_facts=now,dependency_facts=row['dependency_facts'],reason='Exact existing offline source/helper/runtime fingerprint; source54 unchanged; package admission helper is separately freshly tested; raw native profile drift disallows native reuse, not unrelated offline verification')
  row.update(status='PASS_REUSED',valid=True)
 else:row.update(status='NOT_EXECUTED',valid=False,invalidation_reason='QA16 current native package/profile/observer integration must execute; prior failure preserved');row.pop('provenance',None)
with (OUT/'helper10.log').open('w',encoding='utf-8') as log:
 proc=subprocess.run([str(o.PYTHON),'-B',str(H/'test_preflight.py')],cwd=ROOT,stdout=log,stderr=subprocess.STDOUT,timeout=60)
save('helper10_result.json',{'exit':proc.returncode,'tests':10,'log_sha256':sha(OUT/'helper10.log'),'helper_freeze':sha(H/'freeze.json')});assert proc.returncode==0
save('reuse_decision.json',{'comparisons':comparisons,'impact':impact,'fresh_helper10':True,'runtime_reuse':False,'native_profile':'6dde0398da1d5a7ddd0447520bddfdc765b978e400fe897eb525b67c068e0cc1','historical_profile_delta':'UNKNOWN','source_changes':[]})
cp.update(state='OFFLINE_READY',verdict=None,classification=None,first_failed_tier=None,overall_qa_complete=False,qa_unblock_attempt=16,regular_cycle=15)
assert not q.validate_checkpoint(cp);q.save_checkpoint(OUT/'phase_checkpoint_offline.json',cp)
save('offline_ready.json',{'READY118':True,'source54_exact':True,'prior1907_exact':True,'offline_reused':len(comparisons),'fresh_helper10':True,'runtime_started':False})
print('Independent READY118/source54/prior1907;8 offline phases PASS_REUSED;10 helper tests fresh PASS; native reuse disabled.',flush=True)
