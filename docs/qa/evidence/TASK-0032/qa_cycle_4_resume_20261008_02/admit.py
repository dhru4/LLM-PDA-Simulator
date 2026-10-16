import sys,os,json,copy
from pathlib import Path
sys.dont_write_bytecode=True
import offline as o
q=o.q;OUT=o.OUT;ROOT=o.ROOT
os.environ['XR_GATEWAY_WEBSOCKETS_PATH']=o.WS
from tools.serve_xr_participant import websocket_api
api=websocket_api()
import websockets
assert websockets.__version__=='12.0'
o.save('parent_dependency_preflight.json',{'passed':True,'configured_path':o.WS,'package':websockets.__file__,'package_sha256':o.sha(websockets.__file__),'version':websockets.__version__,'public_api_types':[x.__name__ for x in api[:2]],'credentials_created':False,'runtime_launched':False})
source=o.snapshot();assert not source['mismatches'];o.save('source_before.json',source)
preserve=o.preservation();assert not preserve['failures'];o.save('preservation_before.json',preserve)
history={}
for directory in ('qa_cycle_0','qa_cycle_1','qa_cycle_2','qa_environment_resume_20261007','qa_cycle_3'):
    base=OUT.parent/directory;seal=json.loads((base/'sealed_hashes.json').read_text(encoding='utf-8-sig'))
    bad=[p for p,h in seal.items() if o.sha(base/p)!=h];assert not bad
    history[directory]={'count':len(seal),'mismatches':bad}
partial=OUT.parent/'qa_cycle_4';seal=json.loads((partial/'operator_wait_sealed_hashes.json').read_text(encoding='utf-8-sig'))
assert o.sha(partial/'operator_wait_sealed_hashes.json')=='a6ac731e119431dcef334edc8228fa118f88619135e49dd8462f79c3e3e728fe'
bad=[p for p,h in seal.items() if o.sha(partial/p)!=h];assert not bad
history['qa_cycle_4']={'count':len(seal),'mismatches':bad}
resume=OUT.parent/'qa_cycle_4_resume_20261008';seal=json.loads((resume/'operator_wait_sealed_hashes.json').read_text(encoding='utf-8-sig'))
assert o.sha(resume/'operator_wait_sealed_hashes.json')=='93a8717c1c4b35ed2dc86dab39391896340087c48b9760f987dc7a5cf9b6ba9e'
bad=[p for p,h in seal.items() if o.sha(resume/p)!=h];assert not bad
history['qa_cycle_4_resume_20261008']={'count':len(seal),'mismatches':bad}
o.save('history_before.json',history)
result=q.run_pre_qa_gate(ROOT,q.parse_pre_qa_manifest(ROOT/'docs/tasks/active/TASK-0032-xr-task-07-participant-interface.md'),approved_anchor=o.ANCHOR,expected_anchor_digest='5ba451b66c3a12edc94310dfafd8e1762fdef9147c81763c88b83a66d52c783a')
o.save('pre_qa_independent.json',result);assert result['result']=='PRE_QA_READY'
print('Independent gate READY',len(result['evidence']),flush=True)
path=ROOT/'docs/qa/evidence/TASK-0032/qa_cycle_3/phase_checkpoint_final.json';assert o.sha(path)=='bcba9844a76d114ba4764e8549010e4c8d873c096577a925b04858a10b0e9d3c'
cp=q.load_checkpoint(path);assert not q.validate_checkpoint(cp);rows=[];reuse=[];actual=o.facts()
o.save('runtime_before.json',actual)
for prior in cp['checks']:
    if prior['status']!='PASS_CURRENT':continue
    fp=prior['fingerprint_facts'];current=q.fingerprint(ROOT,[x['path'] for x in fp['files']],fp['metadata'])
    comparison=q.compare_fingerprints(fp,current);assert comparison['result']=='REUSE',prior['check_id']
    facts=prior['dependency_facts']['runtime'];assert all(actual[p]['sha256']==v['sha256'] for p,v in facts.items())
    evidence=q.make_reuse_evidence(check_id=prior['check_id'],source_task='TASK-0032',source_cycle=3,source_commit='a5d47674615134e88d353cd743f41386b336b79d',current_candidate='35ddb73bac4cb70764ef6e50c35dfdb7dce57d6ebbc5cdc0a62b1fe236bd98e7',fingerprint_facts=current,dependency_facts=facts,reason='Exact unchanged source/helper/authority fingerprints and current executable bytes; only new QA parent launch environment is corrected, outside these completed offline checks.')
    reuse.append(evidence);row=copy.deepcopy(prior);row.update(status='PASS_REUSED',reference={'checkpoint':str(path.relative_to(ROOT)),'sha256':o.sha(path)},provenance=evidence);rows.append(row)
assert len(reuse)==5;o.save('offline_reuse.json',reuse)
for prior in cp['checks']:
    if prior['status']=='PASS_CURRENT':continue
    row=copy.deepcopy(prior);row.update(status='NOT_EXECUTED',valid=False,invalidation_reason='Required current scoped failure retest or remaining coverage pending',origin={'task':'TASK-0032','cycle':4});rows.append(row)
checkpoint={'schema_version':1,'task_id':'TASK-0032','cycle':4,'checks':rows,'map':cp['map'],'overall_qa_complete':False,'profile_exclusions':[]}
assert not q.validate_checkpoint(checkpoint);q.save_checkpoint(OUT/'phase_checkpoint_offline.json',checkpoint)
o.save('reuse_decision.json',{'offline_pass_reused':5,'new_native_required':'Parent dependency correction and minimal readiness/clean shutdown; then original unexecuted Meta/browser and remaining acceptance','whole_scientific_baseline_rerun':False,'old_native_profile_ws_limits_preserved':True})
print(json.dumps({'reused':len(reuse),'source':source['count'],'history':history}))
