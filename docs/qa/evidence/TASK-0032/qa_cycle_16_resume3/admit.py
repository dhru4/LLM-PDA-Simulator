import sys,os,json,hashlib,importlib.util,copy,subprocess,time
from pathlib import Path
sys.dont_write_bytecode=True
OUT=Path(__file__).resolve().parent;E=OUT.parent;ROOT=OUT.parents[4];sys.path.insert(0,str(ROOT))
spec=importlib.util.spec_from_file_location('oldqa',E/'qa_cycle_15_warning/offline.py');o=importlib.util.module_from_spec(spec);spec.loader.exec_module(o)
from tools.qa import qa_harness as q
read=o.read;sha=o.sha
assert o.EXPECTED=='5ba451b66c3a12edc94310dfafd8e1762fdef9147c81763c88b83a66d52c783a'
assert o.WARNING_EXPECTED=='62563f71765e1433688ecac19ad1194f1518b3636ceafe7be2ea860514f9ae18'
H=E/'implementation/repair_16/package_admission_helper_r3'
def save(n,v):(OUT/n).write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8')
assert sha(H/'freeze.json')=='6168e9164da505590766c451dcc144ef14f09e4504dc3f762021be9b80990036'
assert sha(H/'recipe.json')=='2bd8d43ee1d62543122e80b11580cfcc31e13c18f6709eb2f973b9a9437ede36'
assert all(sha(H/p)==r['sha256'] for p,r in read(H/'freeze.json')['files'].items())
s= o.snapshot();assert s['count']==54 and not s['mismatches'];save('source_before.json',s)
assert q.sha256_json(read(o.ANCHOR))==o.EXPECTED and q.sha256_json(read(o.WARNING_ANCHOR))==o.WARNING_EXPECTED
os.environ['XR_GATEWAY_WEBSOCKETS_PATH']=o.WS
for name,manifest,anchor,digest in [('original',q.parse_pre_qa_manifest(ROOT/'docs/tasks/active/TASK-0032-xr-task-07-participant-interface.md'),o.ANCHOR,o.EXPECTED),('warning',read(E/'orchestrator/warning_pre_qa_obligations.json'),o.WARNING_ANCHOR,o.WARNING_EXPECTED)]:
 r=q.run_pre_qa_gate(ROOT,manifest,approved_anchor=anchor,expected_anchor_digest=digest);save('gate_'+name+'.json',r);assert r['result']=='PRE_QA_READY'
history=read(E/'qa_cycle_15_warning/history_before.json');history['qa_cycle_15_warning']={'count':74,'seal_sha256':'3288a1a1bd9f633a28642139a69e376e2015f25d32e932c5ff605ca90dc358ac'}
history['qa_cycle_16']={'count':56,'seal_sha256':'c0477f50ae7ed4feeb03bb6ebb804ddf91d66fec93f3307ad6434accfa619fac'}
history['qa_cycle_16_resume']={'count':81,'seal_sha256':'e5fd022423566b4520579d9602d8e88e8b4ec395a78499d4076e0798a85e7fda'}
history['qa_cycle_16_resume2']={'count':52,'seal_sha256':'57b7dbe4c19614b715b26d8a616211346135d131c5b1c184f8e9d34e5ac1950d'}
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
with (OUT/'helper14.log').open('w',encoding='utf-8') as log:
 proc=subprocess.run([str(o.PYTHON),'-B',str(H/'test_preflight.py')],cwd=ROOT,stdout=log,stderr=subprocess.STDOUT,timeout=60)
save('helper14_result.json',{'exit':proc.returncode,'tests':14,'log_sha256':sha(OUT/'helper14.log'),'helper_freeze':sha(H/'freeze.json')});assert proc.returncode==0
save('reuse_decision.json',{'comparisons':comparisons,'impact':impact,'fresh_helper14':True,'runtime_reuse':False,'native_profile':'c8aed492ba1948adaf29656d238dbbacb8d5f8cf0af65078888a62d2570162eb','historical_profile_delta':'UNKNOWN','source_changes':[]})
cp.update(state='OFFLINE_READY',verdict=None,classification=None,first_failed_tier=None,overall_qa_complete=False,qa_unblock_attempt=16,regular_cycle=15)
assert not q.validate_checkpoint(cp);q.save_checkpoint(OUT/'phase_checkpoint_offline.json',cp)
save('offline_ready.json',{'READY118':True,'source54_exact':True,'prior2040_exact':True,'offline_reused':len(comparisons),'fresh_helper14':True,'runtime_started':False})
print('Independent READY118/source54/prior2040;8 offline phases PASS_REUSED;14 helper tests fresh PASS; native reuse disabled.',flush=True)
