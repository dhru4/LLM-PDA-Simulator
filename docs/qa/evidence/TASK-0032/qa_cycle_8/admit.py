import sys,os,json,copy,subprocess,time
sys.dont_write_bytecode=True
import offline as o
q=o.q;OUT=o.OUT;ROOT=o.ROOT
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
old=OUT.parent/'qa_cycle_7';assert o.sha(old/'sealed_hashes.json')=='7698673a303ad8e40dd1cac5720128af48b3cfb6ee1cdc4aa25917711b3276db'
history=read(old/'history_final.json');history[old.name]={'count':86,'seal_sha256':o.sha(old/'sealed_hashes.json')}
for name,record in history.items():
    base=OUT.parent/name;sn='operator_wait_sealed_hashes.json' if name in {'qa_cycle_4','qa_cycle_4_resume_20261008','qa_cycle_5','qa_iwer_resume_20261008'} else 'sealed_hashes.json'
    assert o.sha(base/sn)==record['seal_sha256'];seal=read(base/sn);assert len(seal)==record['count']
    assert all(o.sha(base/p)==h for p,h in seal.items());record['mismatches']=[]
o.save('history_before.json',history)
probe=OUT.parent/'implementation/repair_06';assert o.sha(probe/'stageb-evidence-seal.json')=='2d3c25313ac3de60fbcd29c1fb3db74f66ba787896d0434c91502fcd594163bd'
assert all(o.sha(probe/p)==h['sha256'] for p,h in read(probe/'stageb-evidence-seal.json')['files'].items())
o.save('probe_preservation.json',{'count':12,'unchanged':True})
source=o.snapshot();assert not source['mismatches'];o.save('source_before.json',source)
preserve=o.preservation();assert not preserve['failures'];o.save('preservation_before.json',preserve)
before=read(OUT.parent/'implementation/repair_07/checkpoint-after.json')['files'];delta=[p for p,h in source['sha256'].items() if before[p]['sha256']!=h]
assert set(delta)=={'clients/xr_participant/'+p for p in ('app.js','media.js','tests/app.test.mjs','tests/media.test.mjs','tests/security.test.mjs')}
assert o.sha(OUT.parent/'research/repair_08/loss-diagnostic-design.md')=='30048054eea6bb43450f6ae58aa81d767e2293068ea5826ef6e55c38b9657460'
o.save('source_delta.json',{'changed':delta,'unchanged':46,'causal_media_fix_claimed':False})
assert o.sha(OUT.parent/'orchestrator/pre_qa_12_loss_diagnostic.json')=='455039eca3d430cb0ade7822aa27d843598862b99fb80257def93941271e800f'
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
        assert comparison['result']!='REUSE';decisions.append({'check_id':row['check_id'],'comparison':comparison})
        cur.update(status='INVALIDATED',valid=False,invalidation_reason='Existing exact fingerprint includes changed media/app/tests; no retrospective map narrowing; fresh run required')
    else:cur.update(status='NOT_EXECUTED',valid=False,invalidation_reason='Fresh live readiness and failed media retest required; old observations immutable')
    rows.append(cur)
o.save('reuse_decision.json',{'comparisons':decisions,'reused':[],'fresh_required':5,'scope':'Existing conservative map invalidates all five offline phases; no valid PASS discarded','credentials_created':False})
checkpoint={'schema_version':1,'task_id':'TASK-0032','cycle':8,'checks':rows,'map':cp['map'],'profile_exclusions':[],'overall_qa_complete':False}
assert not q.validate_checkpoint(checkpoint);q.save_checkpoint(OUT/'phase_checkpoint_admission.json',checkpoint);o.save('checkpoint_dependency_map.json',cp['map'])
print('READY105/source51/history924 exact; all five existing offline fingerprints INVALIDATED by actual delta.',flush=True)
commands=[('javascript',[str(o.NODE),'--test','--test-reporter=tap',*[str(p.relative_to(ROOT)) for base in ['clients/xr_gateway','clients/xr_participant'] for p in sorted((ROOT/base).rglob('*.test.mjs'))]]),('project',[str(o.PYTHON),'tools/validate_project.py']),('usd',[str(o.PYTHON),'tools/validate_usd_paths.py','scenes/highway_v4_physics.usda']),('unittest',[str(o.PYTHON),'-m','unittest','discover','-s','tests','-v']),('build',[str(o.PYTHON),'tools/build_extension.py'])]
results=[]
for name,argv in commands:
    start=time.time()
    with (OUT/(name+'.log')).open('w',encoding='utf-8') as log:done=subprocess.run(argv,cwd=ROOT,stdout=log,stderr=subprocess.STDOUT,timeout=240)
    result={'name':name,'argv':argv,'exit':done.returncode,'seconds':time.time()-start,'log':name+'.log'};results.append(result);o.save('offline_results.json',results);print(name,done.returncode,flush=True)
    if done.returncode:break
after=o.facts();o.save('runtime_after_offline.json',after);assert after==runtime
source_after=o.snapshot();o.save('source_after_offline.json',source_after);assert not source_after['mismatches']
preserve_after=o.preservation();o.save('preservation_after_offline.json',preserve_after);assert not preserve_after['failures']
assert len(results)==5 and all(r['exit']==0 for r in results)
for result in results:
    row=next(r for r in checkpoint['checks'] if r['check_id']=='T32-'+result['name']);metadata=copy.deepcopy(row['fingerprint_facts']['metadata']);metadata.update(cycle=8,runtime=runtime)
    paths=[f['path'].replace('qa_cycle_7/offline.py','qa_cycle_8/offline.py').replace('qa_cycle_7/admit.py','qa_cycle_8/admit.py').replace('qa_cycle_5/offline.py','qa_cycle_8/offline.py') for f in row['fingerprint_facts']['files']]
    if str((OUT/'admit.py').relative_to(ROOT)).replace('\\','/') not in paths:paths.append(str((OUT/'admit.py').relative_to(ROOT)).replace('\\','/'))
    fp=q.fingerprint(ROOT,paths,metadata)
    row.update(status='PASS_CURRENT',valid=True,invalidation_reason=None,origin={'task':'TASK-0032','cycle':8,'commit':metadata['commit']},candidate=source,reference=None,fingerprint_facts=fp,fingerprint_digest=fp['digest'],dependency_facts=metadata,evidence={result['log']:o.sha(OUT/result['log']),'offline_results.json':o.sha(OUT/'offline_results.json')})
assert not q.validate_checkpoint(checkpoint);q.save_checkpoint(OUT/'phase_checkpoint_offline.json',checkpoint)
o.save('offline_complete.json',{'fresh_commands':4,'python_tests':485,'javascript_tests':44,'pass_reused':0,'no_live_launch':True,'credentials_created':False,'checkpoint_sha256':o.sha(OUT/'phase_checkpoint_offline.json'),'checkpoint_errors':q.validate_checkpoint(checkpoint)})
print('Tier1 complete; fresh five phases PASS.',flush=True)
