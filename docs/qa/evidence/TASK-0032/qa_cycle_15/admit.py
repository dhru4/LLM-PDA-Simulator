import sys,json,os,copy
from pathlib import Path
sys.dont_write_bytecode=True
OUT=Path(__file__).resolve().parent;RUN=OUT/'browser_run';sys.path.insert(0,str(RUN))
from prepare import ROOT,old as o,q,sha,current_dependencies
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def save(n,v):(OUT/n).write_text(json.dumps(v,indent=2)+'\n')
OLD=OUT.parent/'qa_cycle_14';assert sha(OLD/'sealed_hashes.json')=='b74cc335b4f26dd5e36bcd2f0f08717f551c769215ae2ad4709a25a210cf5346'
history=read(OLD/'history_before.json');history[OLD.name]={'count':122,'seal_sha256':sha(OLD/'sealed_hashes.json')}
for name,r in history.items():
 base=OUT.parent/name;sn='operator_wait_sealed_hashes.json' if name in {'qa_cycle_4','qa_cycle_4_resume_20261008','qa_cycle_5','qa_iwer_resume_20261008','qa_cycle_13'} else 'sealed_hashes.json'
 assert sha(base/sn)==r['seal_sha256'] and all(sha(base/p)==h for p,h in read(base/sn).items())
save('history_before.json',history);source=o.snapshot();assert not source['mismatches'];save('source_before.json',source)
preserve=o.preservation();assert not preserve['failures'];save('preservation_before.json',preserve)
assert q.sha256_json(read(o.ANCHOR))=='5ba451b66c3a12edc94310dfafd8e1762fdef9147c81763c88b83a66d52c783a'
H=OUT.parent/'implementation/repair_15/warning_acquisition';assert sha(H/'freeze.json')=='067fccbf18ed2af3db7fb96f140d8ad50108e03a1b28fd9cf83149980db89d1d';assert all(sha(ROOT/p)==h for p,h in read(H/'freeze.json')['files'].items());save('capture_freeze_verified.json',read(H/'freeze.json'))
pins=read(OLD/'helper_pins.json')['root_supplied'];V=OUT.parent/'implementation/repair_13/browser_helper_v3';assert all(sha(V/n)==h for n,h in pins.items());assert all(sha(ROOT/p)==h for p,h in read(V/'freeze.json')['files'].items())
assert all(sha(p)==sha(OLD/'browser_run'/p.name) for p in RUN.iterdir() if p.suffix in ('.py','.ps1'))
runtime=o.facts();assert runtime==read(OLD/'runtime_after_offline.json');save('runtime_before.json',runtime)
deps=current_dependencies();save('dependencies_preflight.json',deps);prior=read(OLD/'browser_run/dependency_after.json');drift={p:{'prior':h,'current':deps['files'].get(p)} for p,h in prior['files'].items() if deps['files'].get(p)!=h};save('runtime_comparison.json',{'drift':drift,'exclusions':[]});assert not drift
test=read(OLD/'helper_test_reuse.json');original=test['prior'];assert sha(original['interpreter']['path'])==original['interpreter']['sha256'] and sha(V/'test_observation.py')==original['test_script_sha256'];save('helper14_reuse.json',test)
cp=q.load_checkpoint(OLD/'phase_checkpoint_final.json');comparisons=[];current={};ids=['T32-javascript','T32-project','T32-usd','T32-unittest','T32-build']
for row in cp['checks']:
 if row['check_id'] in ids:
  f=row['fingerprint_facts'];now=q.fingerprint(ROOT,[x['path'] for x in f['files']],f['metadata']);match=q.compare_fingerprints(f,now);assert match['result']=='REUSE';comparisons.append({'check_id':row['check_id'],'comparison':match});current[row['check_id']]=now['digest']
impact=q.repair_impact([],cp,cp['map'],current_fingerprints=current,changed_dependencies=['focused_capture'])
for row in cp['checks']:
 if row['check_id'] in ids:
  assert next(x for x in impact['checks'] if x['check_id']==row['check_id'])['action']=='REUSE'
  row['provenance']=q.make_reuse_evidence(check_id=row['check_id'],source_task='TASK-0032',source_cycle=14,source_commit=row['origin']['commit'],current_candidate='52485ee2a535690dd82e7aacc069d1561d0f7acf548a6f99db515068446f75da',fingerprint_facts=row['fingerprint_facts'],dependency_facts=row['dependency_facts'],reason='Exact source/runtime/harness fingerprint and no production changes; focused warning capture only')
  row.update(status='PASS_REUSED',valid=True)
 else:row.pop('provenance',None);row.update(status='NOT_EXECUTED',valid=False,invalidation_reason='Warning-only acquisition; previous scoped results preserved, no full Task7 rerun')
os.environ['XR_GATEWAY_WEBSOCKETS_PATH']=o.WS
gate=q.run_pre_qa_gate(ROOT,q.parse_pre_qa_manifest(ROOT/'docs/tasks/active/TASK-0032-xr-task-07-participant-interface.md'),approved_anchor=o.ANCHOR,expected_anchor_digest=o.EXPECTED);save('pre_qa_independent.json',gate);assert gate['result']=='PRE_QA_READY'
cp.update(cycle=15,cumulative_cycle=15,state='FOCUSED_ACQUISITION_ADMITTED',verdict=None,classification=None,first_failed_tier=None,overall_qa_complete=False);q.save_checkpoint(OUT/'phase_checkpoint_admission.json',cp)
save('reuse_decision.json',{'comparisons':comparisons,'impact':impact,'offline_reused':5,'helper14_reused':True,'no_full_suite_rerun':True})
save('recipe_frozen.json',{'helpers':{p.name:sha(p) for p in RUN.iterdir() if p.suffix in ('.py','.ps1')},'all_runtime_helpers_exact_qa14':True,'capture_recipe':read(H/'recipe.json'),'native_helper_pins':pins})
print('READY105/source51/prior1681 exact; five offline and14helper tests PASS_REUSED; no drift; frozen runtime/capture recipe verified.')
