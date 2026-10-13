import sys,os,json,subprocess,time
sys.dont_write_bytecode=True
import offline as o
ROOT=o.ROOT;OUT=o.OUT;q=o.q;OLD=OUT.parent/'qa_cycle_13_resume_20261009'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
history=read(OUT.parent/'qa_cycle_13/history_final.json')
history.update({'qa_cycle_13':{'count':88,'seal_sha256':'f4c558b8d53f6df2f606b6aba4a7b455d9fe51a6e07d313105e6318afe50c1ff'},OLD.name:{'count':108,'seal_sha256':'50bc1c22f0407791623a3fd0a6e97018ceb2b9a362f0bea1d16aadac9f717f31'}})
for name,r in history.items():
 base=OUT.parent/name;sn='operator_wait_sealed_hashes.json' if name in {'qa_cycle_4','qa_cycle_4_resume_20261008','qa_cycle_5','qa_iwer_resume_20261008','qa_cycle_13'} else 'sealed_hashes.json'
 assert o.sha(base/sn)==r['seal_sha256'];seal=read(base/sn);assert len(seal)==r['count'] and all(o.sha(base/p)==h for p,h in seal.items())
o.save('history_before.json',history)
source=o.snapshot();assert not source['mismatches'];o.save('source_before.json',source)
preserve=o.preservation();assert not preserve['failures'];o.save('preservation_before.json',preserve)
assert q.sha256_json(read(o.ANCHOR))==o.EXPECTED
H=OUT.parent/'implementation/repair_13/browser_helper_v3';pins=read(OUT.parent/'qa_cycle_13/helper_pins.json')['root_supplied']
assert all(o.sha(H/n)==h for n,h in pins.items()) and all(o.sha(ROOT/p)==h for p,h in read(H/'freeze.json')['files'].items())
assert all(o.sha(OUT/'browser_run'/n)==pins[n] for n in ('native_observer.py','observation.py'))
o.save('helper_pins.json',{'root_supplied':pins,'all_freeze_pins_verified':True})
os.environ['XR_GATEWAY_WEBSOCKETS_PATH']=o.WS
gate=q.run_pre_qa_gate(ROOT,q.parse_pre_qa_manifest(ROOT/'docs/tasks/active/TASK-0032-xr-task-07-participant-interface.md'),approved_anchor=o.ANCHOR,expected_anchor_digest=o.EXPECTED)
o.save('pre_qa_independent.json',gate);assert gate['result']=='PRE_QA_READY'
print('READY105 / source51 / history1559 verified',flush=True)
runtime=o.facts();o.save('runtime_before.json',runtime);assert runtime==read(OLD/'runtime_before.json')
cp=q.load_checkpoint(OLD/'phase_checkpoint_final.json');comparisons=[];current={};fresh=[]
ids=['T32-javascript','T32-project','T32-usd','T32-unittest','T32-build']
for row in cp['checks']:
 if row['check_id'] in ids:
  facts=row['fingerprint_facts'];now=q.fingerprint(ROOT,[f['path'] for f in facts['files']],facts['metadata']);match=q.compare_fingerprints(facts,now);comparisons.append({'check_id':row['check_id'],'comparison':match});current[row['check_id']]=now['digest']
  if match['result']!='REUSE':fresh.append(row['check_id'])
impact=q.repair_impact(['clients/xr_participant/app.js','clients/xr_participant/tests/app.test.mjs'],cp,cp['map'],current_fingerprints=current,changed_dependencies=[])
for row in cp['checks']:
 if row['check_id'] in ids:
  decision=next(r for r in impact['checks'] if r['check_id']==row['check_id'])
  if decision['action']!='REUSE' and row['check_id'] not in fresh:fresh.append(row['check_id'])
o.save('reuse_decision.json',{'comparisons':comparisons,'impact':impact,'fresh':fresh,'source_delta':['clients/xr_participant/app.js','clients/xr_participant/tests/app.test.mjs'],'native_fresh':True})
print('Fresh offline phases: '+','.join(fresh),flush=True)
commands={'T32-javascript':[str(o.NODE),'--test','--test-reporter=tap',*[str(p.relative_to(ROOT)) for base in ['clients/xr_gateway','clients/xr_participant'] for p in sorted((ROOT/base).rglob('*.test.mjs'))]],'T32-project':[str(o.PYTHON),'tools/validate_project.py'],'T32-usd':[str(o.PYTHON),'tools/validate_usd_paths.py','scenes/highway_v4_physics.usda'],'T32-unittest':[str(o.PYTHON),'-m','unittest','discover','-s','tests','-v'],'T32-build':[str(o.PYTHON),'tools/build_extension.py']}
results=[]
for cid in ids:
 if cid in fresh:
  start=time.time();log=cid+'.log'
  with (OUT/log).open('w') as stream:r=subprocess.run(commands[cid],cwd=ROOT,stdout=stream,stderr=subprocess.STDOUT,timeout=240)
  results.append({'check_id':cid,'argv':commands[cid],'exit':r.returncode,'seconds':time.time()-start,'log':log});o.save('offline_results.json',results);print(cid,r.returncode,flush=True);assert r.returncode==0
 for row in cp['checks']:
  if row['check_id']!=cid:continue
  facts=row['fingerprint_facts'];now=q.fingerprint(ROOT,[f['path'] for f in facts['files']],facts['metadata'])
  row.update(status='PASS_CURRENT' if cid in fresh else 'PASS_REUSED',valid=True,invalidation_reason=None)
  if cid in fresh:
   row.pop('provenance',None);row['fingerprint_facts']=now;row['fingerprint']=now['digest'];row['evidence']=[str(OUT/(cid+'.log'))];row['origin']['cycle']=14
  else:row['provenance']=q.make_reuse_evidence(check_id=cid,source_task='TASK-0032',source_cycle=13,source_commit=row['origin']['commit'],current_candidate='52485ee2a535690dd82e7aacc069d1561d0f7acf548a6f99db515068446f75da',fingerprint_facts=now,dependency_facts=row['dependency_facts'],reason='Exact fingerprint/runtime match and harness impact REUSE for unrelated offline check')
for row in cp['checks']:
 if row['check_id'] not in ids:row.pop('provenance',None);row.update(status='NOT_EXECUTED',valid=False,invalidation_reason='Fresh corrected frontend and remaining required runtime acceptance')
cp.update(cycle=14,cumulative_cycle=14,verdict=None,overall_qa_complete=False);q.save_checkpoint(OUT/'phase_checkpoint_admission.json',cp)
o.save('source_after_offline.json',o.snapshot());o.save('runtime_after_offline.json',o.facts());assert o.facts()==runtime
test=read(OUT.parent/'qa_cycle_13/helper_test_result.json');assert o.sha(test['interpreter']['path'])==test['interpreter']['sha256'] and o.sha(H/'test_observation.py')==test['test_script_sha256'];o.save('helper_test_reuse.json',{'prior':test,'exact':True})
o.save('offline_ready.json',{'READY105':True,'fresh':fresh,'reused':[x for x in ids if x not in fresh],'helper14_exact_reused':True,'credentials_created':False})
print('OFFLINE READY',flush=True)
