import sys,json,copy,subprocess
from pathlib import Path
sys.dont_write_bytecode=True
OUT=Path(__file__).resolve().parent;RUN=OUT/'browser_run'
sys.path.insert(0,str(RUN))
from prepare import ROOT,old as o,sha,current_dependencies,q
OLD=OUT.parent/'qa_cycle_13'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def save(n,v):(OUT/n).write_text(json.dumps(v,indent=2)+'\n')
assert sha(OLD/'operator_wait_sealed_hashes.json')=='f4c558b8d53f6df2f606b6aba4a7b455d9fe51a6e07d313105e6318afe50c1ff'
seal=read(OLD/'operator_wait_sealed_hashes.json');assert len(seal)==88 and all(sha(OLD/p)==h for p,h in seal.items())
history=read(OLD/'history_final.json')
for name,r in history.items():
    base=OUT.parent/name;sn='operator_wait_sealed_hashes.json' if name in {'qa_cycle_4','qa_cycle_4_resume_20261008','qa_cycle_5','qa_iwer_resume_20261008'} else 'sealed_hashes.json'
    assert sha(base/sn)==r['seal_sha256'] and all(sha(base/p)==h for p,h in read(base/sn).items())
save('historical_preservation.json',{'qa13_files':88,'prior_files':sum(r['count'] for r in history.values()),'all_exact':True})
assert q.sha256_json(read(o.ANCHOR))=='5ba451b66c3a12edc94310dfafd8e1762fdef9147c81763c88b83a66d52c783a'
source=o.snapshot();assert not source['mismatches'];save('source_before.json',source)
preserve=o.preservation();assert not preserve['failures'];save('preservation_before.json',preserve)
pins=read(OLD/'helper_pins.json')['root_supplied'];H=OUT.parent/'implementation/repair_13/browser_helper_v3'
assert all(sha(H/n)==h for n,h in pins.items()) and all(sha(ROOT/p)==h for p,h in read(H/'freeze.json')['files'].items())
assert all(sha(RUN/n)==pins[n] for n in ('native_observer.py','observation.py'))
runtime=o.facts();assert runtime==read(OLD/'runtime_before.json');save('runtime_before.json',runtime)
test=read(OLD/'helper_test_result.json');assert sha(test['interpreter']['path'])==test['interpreter']['sha256'];assert sha(H/'test_observation.py')==test['test_script_sha256']
cp=q.load_checkpoint(OLD/'phase_checkpoint_operator_wait.json');comp=[]
for row in cp['checks']:
    if row['status']=='PASS_REUSED':
        facts=row['fingerprint_facts'];current=q.fingerprint(ROOT,[r['path'] for r in facts['files']],facts['metadata']);check=q.compare_fingerprints(facts,current);assert check['result']=='REUSE';comp.append({'id':row['check_id'],'comparison':check})
    else:row.update(status='NOT_EXECUTED',valid=False,invalidation_reason='Fresh endpoint/monitoring quality and required remaining checks; prior subset preserved')
assert len(comp)==5
gate=q.run_pre_qa_gate(ROOT,q.parse_pre_qa_manifest(ROOT/'docs/tasks/active/TASK-0032-xr-task-07-participant-interface.md'),approved_anchor=o.ANCHOR,expected_anchor_digest='5ba451b66c3a12edc94310dfafd8e1762fdef9147c81763c88b83a66d52c783a');assert gate['result']=='PRE_QA_READY';save('pre_qa_independent.json',gate)
cp.update(state='SAME_CYCLE_RESUMED',same_cycle_resume=True,overall_qa_complete=False);q.save_checkpoint(OUT/'phase_checkpoint_admission.json',cp)
save('reuse_decision.json',{'offline_comparisons':comp,'offline_reused':5,'helper14_tests_reused':test,'helper_source_and_interpreter_exact':True,'fresh_runtime_required':True,'no_offline_rerun':True})
current=current_dependencies();save('dependencies_preflight.json',current);prior=read(OLD/'browser_run/dependency_after.json')
save('runtime_comparison.json',{'drift':{p:{'prior':h,'current':current['files'].get(p)} for p,h in prior['files'].items() if current['files'].get(p)!=h},'profile_exclusions':[]})
save('recipe_frozen.json',{'pins':pins,'helpers':{p.name:sha(p) for p in RUN.iterdir() if p.suffix in ('.py','.ps1')},'all_helpers_exact_prior':all(sha(p)==sha(OLD/'browser_run'/p.name) for p in RUN.iterdir() if p.suffix in ('.py','.ps1')),'recipe':read(H/'recipe.json'),'same_cycle':13,'credentials_created':False})
print('READY105/source51/prior88+1363 exact; five offline phases and14helpertests eligible reuse; live helpers unchanged.')
