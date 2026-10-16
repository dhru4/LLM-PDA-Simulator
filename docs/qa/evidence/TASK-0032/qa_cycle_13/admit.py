import sys,json,copy,subprocess,os
sys.dont_write_bytecode=True
import offline as o
ROOT=o.ROOT;OUT=o.OUT;q=o.q;old=OUT.parent/'qa_cycle_12';H=OUT.parent/'implementation/repair_13/browser_helper_v3'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
assert o.sha(old/'sealed_hashes.json')=='26ec30a3ec9ad8417977ee26d2b8cd87319bce71b935844bf73b8442b67cee1e'
history=read(old/'history_final.json');history[old.name]={'count':113,'seal_sha256':o.sha(old/'sealed_hashes.json')}
for name,r in history.items():
    base=OUT.parent/name;sn='operator_wait_sealed_hashes.json' if name in {'qa_cycle_4','qa_cycle_4_resume_20261008','qa_cycle_5','qa_iwer_resume_20261008'} else 'sealed_hashes.json'
    assert o.sha(base/sn)==r['seal_sha256'];seal=read(base/sn);assert len(seal)==r['count'] and all(o.sha(base/p)==h for p,h in seal.items());r['mismatches']=[]
o.save('history_before.json',history)
for path,r in read(old/'prior_diagnostic_preservation_final.json').items():
    p=ROOT/path;assert o.sha(p)==r['sha256'] and all(o.sha(ROOT/rel)==h for rel,h in read(p).items())
o.save('prior_diagnostic_preservation.json',read(old/'prior_diagnostic_preservation_final.json'))
assert q.sha256_json(read(o.ANCHOR))==o.EXPECTED
assert o.sha(OUT.parent/'orchestrator/pre_qa_19_local_monitoring_ready.json')=='740695fb980649fb287b6836d90da113acdcd26fa614afb093476c41e775e3b9'
source=o.snapshot();assert not source['mismatches'];o.save('source_before.json',source)
preserve=o.preservation();assert not preserve['failures'];o.save('preservation_before.json',preserve)
pins={'freeze.json':'85cd1996741e47c0031e552e511b95ff2d38be042f29200a724c4a5e933789b1','recipe.json':'15af65f1b2ad0a5cb9e43d12f6fcbf92f01b5353b2e6120ad8fe82fd29f1a922','observation.py':'f3cdbbdc6308e4218cbac22ef3de7c127307c559e4d3a8fa3d86aac1c312bdcd','native_observer.py':'144a168b94e651ffc6c0bed564d236ace3be6eb9b721f6946daccafc488f8c76'}
assert all(o.sha(H/n)==h for n,h in pins.items())
assert all(o.sha(ROOT/p)==h for p,h in read(H/'freeze.json')['files'].items())
assert all(o.sha(OUT/'browser_run'/n)==pins[n] for n in ('observation.py','native_observer.py'))
o.save('helper_pins.json',{'root_supplied':pins,'all_freeze_pins_verified':True,'copied_helpers_exact':True})
os.environ['XR_GATEWAY_WEBSOCKETS_PATH']=o.WS
from tools.serve_xr_participant import websocket_api
websocket_api()
import websockets
assert websockets.__version__=='12.0'
o.save('parent_dependency_preflight.json',{'version':websockets.__version__,'path':websockets.__file__,'sha256':o.sha(websockets.__file__)})
gate=q.run_pre_qa_gate(ROOT,q.parse_pre_qa_manifest(ROOT/'docs/tasks/active/TASK-0032-xr-task-07-participant-interface.md'),approved_anchor=o.ANCHOR,expected_anchor_digest=o.EXPECTED)
o.save('pre_qa_independent.json',gate);assert gate['result']=='PRE_QA_READY'
runtime=o.facts();assert runtime==read(old/'runtime_after_offline.json');o.save('runtime_before.json',runtime)
assert o.sha(websockets.__file__)==read(old/'parent_dependency_preflight.json')['sha256']
cp=q.load_checkpoint(old/'phase_checkpoint_final.json');comparisons=[];current={}
for row in cp['checks']:
    if row['check_id'] in ['T32-javascript','T32-project','T32-usd','T32-unittest','T32-build']:
        facts=row['fingerprint_facts'];now=q.fingerprint(ROOT,[f['path'] for f in facts['files']],facts['metadata']);match=q.compare_fingerprints(facts,now);assert match['result']=='REUSE';comparisons.append({'check_id':row['check_id'],'comparison':match});current[row['check_id']]=now['digest']
impact=q.repair_impact([],cp,cp['map'],current_fingerprints=current,changed_dependencies=['helpers','recipe','profile_quality'])
o.save('reuse_decision.json',{'comparisons':comparisons,'impact':impact,'changed_production_paths':[],'actual_change':'Versioned QA helper only; obligation/source authority unchanged, existing offline helper/runtime/file fingerprints exact','reused':5,'native_related_fresh':True})
for row in cp['checks']:
    if row['check_id'] in current:
        decision=next(r for r in impact['checks'] if r['check_id']==row['check_id']);assert decision['action']=='REUSE'
        row['provenance']=q.make_reuse_evidence(check_id=row['check_id'],source_task='TASK-0032',source_cycle=12,source_commit=row['origin']['commit'],current_candidate='83fcda0e14784b4018a3f3578d7338aef182474ac7746adf577e4de587db8861',fingerprint_facts=row['fingerprint_facts'],dependency_facts=row['dependency_facts'],reason='Exact existing fingerprint, Python/Node binary version/hash and installed websocket hash unchanged; helper-only change does not affect offline execution')
        row.update(status='PASS_REUSED',valid=True,invalidation_reason=None)
    else:
        row.pop('provenance',None);row.update(status='NOT_EXECUTED',valid=False,invalidation_reason='Fresh corrected native monitoring quality and all remaining acceptance required; old observations preserved')
cp.update(cycle=13,cumulative_cycle=13,verdict=None,overall_qa_complete=False);q.save_checkpoint(OUT/'phase_checkpoint_admission.json',cp);o.save('checkpoint_dependency_map.json',cp['map'])
exe=ROOT.parent/'kit-app-template-llmpda-1103/_build/windows-x86_64/release/kit/python/python.exe'
facts={'path':str(exe),'sha256':o.sha(exe),'version':subprocess.check_output([str(exe),'--version'],text=True).strip()}
with (OUT/'helper_tests.log').open('w') as stream:r=subprocess.run([str(exe),'-B',str(H/'test_observation.py')],cwd=ROOT,stdout=stream,stderr=subprocess.STDOUT,timeout=60)
assert o.sha(exe)==facts['sha256'];o.save('helper_test_result.json',{'exit':r.returncode,'interpreter':facts,'test_script_sha256':o.sha(H/'test_observation.py'),'log_sha256':o.sha(OUT/'helper_tests.log')})
assert r.returncode==0 and 'Ran 14 tests' in (OUT/'helper_tests.log').read_text() and 'skipped' not in (OUT/'helper_tests.log').read_text().lower()
o.save('offline_ready.json',{'READY105':True,'source51_exact':True,'prior_qa1363_exact':True,'offline_pass_reused':5,'helper_tests_fresh':14,'credentials_created':False,'live_launched':False})
print('READY105/source51/history1363; five exact PASS_REUSED;14 fresh helper tests PASS; no credentials/runtime.')
