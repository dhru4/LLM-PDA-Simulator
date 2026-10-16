import sys,os,json,copy,subprocess,time
sys.dont_write_bytecode=True
import offline as o
q=o.q;OUT=o.OUT;ROOT=o.ROOT
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
old=OUT.parent/'qa_cycle_10';assert o.sha(old/'sealed_hashes.json')=='d5d9b280b1e582a93ae88a5cad045439a5ca749343dac31498c6da6cf50f197c'
history=read(old/'history_final.json');history[old.name]={'count':77,'seal_sha256':o.sha(old/'sealed_hashes.json')}
for name,record in history.items():
    base=OUT.parent/name;sn='operator_wait_sealed_hashes.json' if name in {'qa_cycle_4','qa_cycle_4_resume_20261008','qa_cycle_5','qa_iwer_resume_20261008'} else 'sealed_hashes.json'
    assert o.sha(base/sn)==record['seal_sha256'];seal=read(base/sn);assert len(seal)==record['count']
    assert all(o.sha(base/p)==h for p,h in seal.items());record['mismatches']=[]
o.save('history_before.json',history)
probe=OUT.parent/'implementation/repair_06';assert o.sha(probe/'stageb-evidence-seal.json')=='2d3c25313ac3de60fbcd29c1fb3db74f66ba787896d0434c91502fcd594163bd'
assert all(o.sha(probe/p)==h['sha256'] for p,h in read(probe/'stageb-evidence-seal.json')['files'].items())
o.save('probe_preservation.json',{'count':12,'unchanged':True})
diagnostic_seals={
'execution-sealed-hashes.json':'1582adff2ac4c0a1bada8846e9333de55b56f6ba33e8792cb57792b606252757',
'probe-v3-execution-seal.json':'4074c0a8c502bb8960711dd383f41885e2c8c3ceb5fd2a7daedcf6dba659654d',
'probe-v4-execution-seal.json':'717a74aa5e605440d800be33cd8d7304fba96a806c2c28bc70ac663868c1a011'}
diagnostic_receipts={}
for name,h in diagnostic_seals.items():
    p=OUT.parent/'implementation/repair_11'/name;assert o.sha(p)==h;files=read(p);assert all(o.sha(ROOT/path)==digest for path,digest in files.items());diagnostic_receipts[name]={'sha256':h,'count':len(files),'mismatches':[]}
o.save('prior_binding_probe_preservation.json',diagnostic_receipts)
source=o.snapshot();assert not source['mismatches'];o.save('source_before.json',source)
preserve=o.preservation();assert not preserve['failures'];o.save('preservation_before.json',preserve)
before=read(OUT.parent/'implementation/repair_10/timing_repair/checkpoint-after.json')['files'];delta=[p for p,h in source['sha256'].items() if before[p]['sha256']!=h]
assert set(delta)=={'app_exts/llmpda.xr.participant/llmpda_xr_participant/media.py','app_exts/llmpda.xr.participant/llmpda_xr_participant/extension.py','tests/test_xr_interface_composition.py'}
assert o.sha(OUT.parent/'research/repair_11/gui-layers-contract-correction.md')=='d055bc7db79cfd55109da31ba6b7e654528071b56c7671ef4f801a0bb33c3a89'
o.save('source_delta.json',{'changed':delta,'unchanged':48,'causal_media_fix_claimed':False})
assert o.sha(OUT.parent/'orchestrator/pre_qa_17_gui_layers_ready.json')=='86d61dad5f54e90752ac2accee1e10c208b4424aad77f7d905cc7b3de823dbcf'
assert q.sha256_json(read(o.ANCHOR))==o.EXPECTED
os.environ['XR_GATEWAY_WEBSOCKETS_PATH']=o.WS
from tools.serve_xr_participant import websocket_api
websocket_api()
import websockets
assert websockets.__version__=='12.0';o.save('parent_dependency_preflight.json',{'version':websockets.__version__,'file':websockets.__file__,'sha256':o.sha(websockets.__file__),'credentials_created':False})
gate=q.run_pre_qa_gate(ROOT,q.parse_pre_qa_manifest(ROOT/'docs/tasks/active/TASK-0032-xr-task-07-participant-interface.md'),approved_anchor=o.ANCHOR,expected_anchor_digest=o.EXPECTED)
o.save('pre_qa_independent.json',gate);assert gate['result']=='PRE_QA_READY'
runtime=o.facts();o.save('runtime_before.json',runtime)
cp=q.load_checkpoint(old/'phase_checkpoint_final.json');assert not q.validate_checkpoint(cp)
decisions=[];rows=[]
for row in cp['checks']:
    cur=copy.deepcopy(row)
    if row['check_id'] in ['T32-javascript','T32-project','T32-usd','T32-unittest','T32-build']:
        fp=row['fingerprint_facts'];now=q.fingerprint(ROOT,[f['path'] for f in fp['files']],fp['metadata']);comparison=q.compare_fingerprints(fp,now)
        assert (comparison['result']=='REUSE')==(row['check_id']=='T32-javascript');decisions.append({'check_id':row['check_id'],'comparison':comparison})
        if row['check_id']=='T32-javascript':
            assert row['valid'] and runtime==read(old/'runtime_after_offline.json')
            provenance=q.make_reuse_evidence(check_id=row['check_id'],source_task='TASK-0032',source_cycle=8,source_commit=row['origin']['commit'],current_candidate=q.sha256_json(source),fingerprint_facts=now,dependency_facts=row['dependency_facts'],reason='All existing JS phase files/runtime exact; changed native Python files outside this existing map.')
            o.save('javascript_reuse.json',provenance)
            cur.update(status='PASS_REUSED',valid=True,reference=str(old/'phase_checkpoint_final.json'),provenance=provenance)
        else:cur.update(status='INVALIDATED',valid=False,invalidation_reason='Existing conservative fingerprint includes changed native sources; fresh required.')
    else:cur.update(status='NOT_EXECUTED',valid=False,invalidation_reason='Fresh live readiness and failed media retest required; old observations immutable')
    rows.append(cur)
o.save('reuse_decision.json',{'comparisons':decisions,'reused':['T32-javascript'],'fresh_required':4,'scope':'Native changes invalidate four conservative command phases; exact JS44 phase reused','credentials_created':False})
checkpoint={'schema_version':1,'task_id':'TASK-0032','cycle':11,'checks':rows,'map':cp['map'],'profile_exclusions':[],'overall_qa_complete':False}
assert not q.validate_checkpoint(checkpoint);q.save_checkpoint(OUT/'phase_checkpoint_admission.json',checkpoint);o.save('checkpoint_dependency_map.json',cp['map'])
print('READY105/source51/history1154 exact; four command fingerprints invalidated; JS44 exact reuse.',flush=True)
commands=[('project',[str(o.PYTHON),'tools/validate_project.py']),('usd',[str(o.PYTHON),'tools/validate_usd_paths.py','scenes/highway_v4_physics.usda']),('unittest',[str(o.PYTHON),'-m','unittest','discover','-s','tests','-v']),('build',[str(o.PYTHON),'tools/build_extension.py'])]
results=[]
for name,argv in commands:
    start=time.time()
    with (OUT/(name+'.log')).open('w',encoding='utf-8') as log:done=subprocess.run(argv,cwd=ROOT,stdout=log,stderr=subprocess.STDOUT,timeout=240)
    result={'name':name,'argv':argv,'exit':done.returncode,'seconds':time.time()-start,'log':name+'.log'};results.append(result);o.save('offline_results.json',results);print(name,done.returncode,flush=True)
    if done.returncode:break
after=o.facts();o.save('runtime_after_offline.json',after);assert after==runtime
source_after=o.snapshot();o.save('source_after_offline.json',source_after);assert not source_after['mismatches']
preserve_after=o.preservation();o.save('preservation_after_offline.json',preserve_after);assert not preserve_after['failures']
assert len(results)==4 and all(r['exit']==0 for r in results)
for result in results:
    row=next(r for r in checkpoint['checks'] if r['check_id']=='T32-'+result['name']);metadata=copy.deepcopy(row['fingerprint_facts']['metadata']);metadata.update(cycle=11,runtime=runtime)
    paths=[f['path'].replace('qa_cycle_10/offline.py','qa_cycle_11/offline.py').replace('qa_cycle_10/admit.py','qa_cycle_11/admit.py') for f in row['fingerprint_facts']['files']]
    if str((OUT/'admit.py').relative_to(ROOT)).replace('\\','/') not in paths:paths.append(str((OUT/'admit.py').relative_to(ROOT)).replace('\\','/'))
    fp=q.fingerprint(ROOT,paths,metadata)
    row.update(status='PASS_CURRENT',valid=True,invalidation_reason=None,origin={'task':'TASK-0032','cycle':11,'commit':metadata['commit']},candidate=source,reference=None,fingerprint_facts=fp,fingerprint_digest=fp['digest'],dependency_facts=metadata,evidence={result['log']:o.sha(OUT/result['log']),'offline_results.json':o.sha(OUT/'offline_results.json')})
assert not q.validate_checkpoint(checkpoint);q.save_checkpoint(OUT/'phase_checkpoint_offline.json',checkpoint)
o.save('offline_complete.json',{'fresh_commands':4,'python_tests':503,'javascript_tests':44,'pass_reused':1,'no_live_launch':True,'credentials_created':False,'checkpoint_sha256':o.sha(OUT/'phase_checkpoint_offline.json'),'checkpoint_errors':q.validate_checkpoint(checkpoint)})
print('Tier1 complete; four fresh phases PASS, JS44 PASS_REUSED.',flush=True)
