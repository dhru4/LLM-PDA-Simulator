from pathlib import Path
import hashlib,json,sys,time,subprocess,platform
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[4];PREV=HERE.parent/'qa_cycle_2'
sys.path.insert(0,str(ROOT));sys.path.insert(0,str(ROOT/'tools'))
from tools.qa.qa_harness import make_reuse_evidence,repair_impact,validate_checkpoint
import xr_demo_runtime as runtime,launch_kit1103 as kit
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert json.loads((HERE/'pre-qa-independent.json').read_text())['result']=='PRE_QA_READY'
assert json.loads((HERE/'candidate-identity.json').read_text())==json.loads((PREV/'candidate-identity.json').read_text())
baseline=Path('C:/Users/Dhru/.codex/visualizations/2026/10/13/01a1366c-9c03-7440-a7bb-c6c8a1fe5848/task35-restart-repair4-20261014-preservation.json')
assert sha(baseline)=='c06a0d29ae5ef4d605fb63469bedc4fec564244083f999420dd6ac60199be246'
protected=json.loads(baseline.read_text())['protected_files']
candidate={r['path'] for r in json.loads((HERE/'candidate-identity.json').read_text())}
protected_facts={p:h for p,h in protected.items() if p not in candidate and not p.startswith('docs/') and p!='.gitattributes'}
assert all((ROOT/p).is_file() and sha(ROOT/p)==h for p,h in protected_facts.items())
private=Path('C:/Users/Dhru/AppData/Local/Packages/OpenAI.Codex_2p2nqsd0c76g0/LocalCache/Local/LLMPDA/XR-Task8')
profile=runtime.load_profile(private/'launcher.profile.json')
runtime.import_originals(ROOT,profile['websockets_path']);runtime.verify_renderer(ROOT)
kit.validate_receipt(profile['kit_root']);kit.validate_profile()
assert profile['credential_seconds']==900
refs=['offline-results.json','exe_smoke/result.json','service_smoke/supervisor.json']
admission=json.loads((PREV/'smoke-admission.json').read_text())
for row in admission['checkpoints']:assert sha(PREV/row['checkpoint'])==row['sha256']
assert all(r['exit_code']==0 for r in json.loads((PREV/refs[0]).read_text()))
assert all(json.loads((PREV/r).read_text())['passed'] for r in refs[1:])
facts={'candidate':json.loads((HERE/'candidate-identity.json').read_text()),'protected_inputs_verified':len(protected_facts),'accepted_baseline':'cdad92ab6631057588cf59c596640899f7fdee77'}
deps={'native_pinned_receipt_revalidated':True,'renderer_42_files_revalidated':True,'participant_vendor_and_websockets_verified':True,'existing_profile_validation':True,'python':platform.python_version(),'node':subprocess.check_output(['node','--version'],text=True).strip(),'kit_identity':kit.runtime_identity(),'no_candidate_or_dependency_repair':True,'same_host_and_private_temp':str(private/'test-temp')}
checks=[]
for name in refs:
    ev=make_reuse_evidence(check_id=name,source_task='TASK-0036',source_cycle=2,source_commit=facts['accepted_baseline'],current_candidate=facts['accepted_baseline'],fingerprint_facts=facts,dependency_facts=deps,reason='Unmodified candidate and protected inputs; native dependency pins revalidated; prior unrelated offline and smoke PASS receipts intact. QA-only media restore/readiness and immutable earlyTOR fixture correction affects the new runtime fixture, not retained offline/exactEXE/service smoke obligations.')
    checks.append({'check_id':name,'status':'PASS_REUSED','origin':'qa_cycle_2','candidate':facts,'reference':{'path':str(PREV/name),'sha256':sha(PREV/name)},'domains':['offline' if name==refs[0] else 'runtime_smoke'],'dependencies':['native_pins','candidate'],'valid':True,'invalidation_reason':None,'provenance':ev})
checkpoint={'schema_version':1,'checks':checks}
assert not validate_checkpoint(checkpoint)
impact=repair_impact([],checkpoint,json.loads((ROOT/'docs/qa/qa_harness_config.json').read_text()),changed_dependencies=[])
assert all(x['action']=='REUSE' for x in impact['checks'])
result={'passed':True,'status':'PASS_REUSED','at':time.time(),'checkpoint':checkpoint,'impact':impact,'browser_acceptance':'NOT_EXECUTED; must execute now'}
(HERE/'reuse-admission.json').write_text(json.dumps(result,indent=2)+'\n')
print('OFFLINE_AND_BOTH_SMOKE_PASS_REUSED',flush=True)
