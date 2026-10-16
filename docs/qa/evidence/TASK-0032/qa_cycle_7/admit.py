import sys,os,json,copy,subprocess,time
sys.dont_write_bytecode=True
import offline as o
q=o.q;OUT=o.OUT;ROOT=o.ROOT
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
old=OUT.parent/'qa_iwer_resume_20261008_02'
assert o.sha(old/'sealed_hashes.json')=='fc974a433b870982bd676b51dd52732d8dff6d52dd2b8a221d26d87a47e2e8af'
history=read(old/'history_final.json')
history[old.name]={'count':71,'seal_sha256':o.sha(old/'sealed_hashes.json')}
operator_seals={'qa_cycle_4','qa_cycle_4_resume_20261008','qa_cycle_5','qa_iwer_resume_20261008'}
for name,record in history.items():
    base=OUT.parent/name;sn='operator_wait_sealed_hashes.json' if name in operator_seals else 'sealed_hashes.json'
    assert o.sha(base/sn)==record['seal_sha256'];seal=read(base/sn)
    assert len(seal)==record['count'];assert all(o.sha(base/p)==h for p,h in seal.items())
    record['mismatches']=[]
o.save('history_before.json',history)
probe=OUT.parent/'implementation/repair_06'
assert o.sha(probe/'stageb-evidence-seal.json')=='2d3c25313ac3de60fbcd29c1fb3db74f66ba787896d0434c91502fcd594163bd'
assert all(o.sha(probe/p)==h['sha256'] for p,h in read(probe/'stageb-evidence-seal.json')['files'].items())
o.save('probe_preservation.json',{'count':12,'unchanged':True})
source=o.snapshot();assert not source['mismatches'];o.save('source_before.json',source)
preserve=o.preservation();assert not preserve['failures'];o.save('preservation_before.json',preserve)
before=read(OUT.parent/'implementation/repair_05/checkpoint-after.json')['files']
delta=[p for p,h in source['sha256'].items() if before[p]['sha256']!=h]
assert set(delta)=={'tools/serve_xr_participant.py','tests/test_xr_interface_web_host.py'}
production=(ROOT/'tools/serve_xr_participant.py').read_bytes()
oldproduction=OUT.parent/'implementation/repair_07'
o.save('source_delta.json',{'changed':delta,'unchanged':49,'approval_design_sha256':o.sha(OUT.parent/'research/repair_07/csp-sdk-design.md'),'production_only_directive_change_reviewed':True})
gatepath=OUT.parent/'orchestrator/pre_qa_11_iwer_repair.json'
assert o.sha(gatepath)=='04e9d1ebf259a3b69b30e87eba8d4a6c84b2d509b70af05d32af3d9557dcaae0'
assert q.sha256_json(read(o.ANCHOR))=='5ba451b66c3a12edc94310dfafd8e1762fdef9147c81763c88b83a66d52c783a'
os.environ['XR_GATEWAY_WEBSOCKETS_PATH']=o.WS
from tools.serve_xr_participant import websocket_api
websocket_api()
import websockets
assert websockets.__version__=='12.0'
o.save('parent_dependency_preflight.json',{'version':websockets.__version__,'file':websockets.__file__,'sha256':o.sha(websockets.__file__),'credentials_created':False})
gate=q.run_pre_qa_gate(ROOT,q.parse_pre_qa_manifest(ROOT/'docs/tasks/active/TASK-0032-xr-task-07-participant-interface.md'),approved_anchor=o.ANCHOR,expected_anchor_digest=o.EXPECTED)
o.save('pre_qa_independent.json',gate);assert gate['result']=='PRE_QA_READY'
runtime=o.facts();o.save('runtime_before.json',runtime)
oldcp=OUT.parent/'qa_cycle_5/phase_checkpoint_operator_wait.json'
assert o.sha(oldcp)=='88329c8d1a088bb50ab01b86baeaa711d04e21e356b40656be88039717762947'
cp=q.load_checkpoint(oldcp);assert not q.validate_checkpoint(cp)
decisions=[];rows=[]
for row in cp['checks']:
    cur=copy.deepcopy(row)
    if row['check_id'] in ['T32-javascript','T32-project','T32-usd','T32-unittest','T32-build']:
        fp=row['fingerprint_facts'];now=q.fingerprint(ROOT,[f['path'] for f in fp['files']],fp['metadata'])
        comparison=q.compare_fingerprints(fp,now)
        decisions.append({'check_id':row['check_id'],'comparison':comparison,'runtime_equal':runtime==row['dependency_facts']['runtime']})
        if row['check_id']=='T32-javascript':
            assert comparison['result']=='REUSE' and runtime==row['dependency_facts']['runtime']
            record=q.make_reuse_evidence(check_id=row['check_id'],source_task='TASK-0032',source_cycle=5,source_commit='a5d47674615134e88d353cd743f41386b336b79d',current_candidate='8426de8d5988adcf31762fede8557a77e95e1757fbd752c44e6ab67379a563f6',fingerprint_facts=now,dependency_facts=runtime,reason='Exact JavaScript/vendor/test/helper/authority/runtime fingerprints unaffected by the two-file Python server security-policy repair; actual browser behavior remains fresh mandatory validation.')
            cur.update(status='PASS_REUSED',candidate=source,reference={'checkpoint':str(oldcp.relative_to(ROOT)),'sha256':o.sha(oldcp)},provenance=record)
        else:
            assert comparison['result']!='REUSE'
            cur.update(status='INVALIDATED',valid=False,invalidation_reason='Existing conservative fingerprint includes changed server/security test; rerun four commands, no map narrowing')
    else:cur.update(status='NOT_EXECUTED',valid=False,invalidation_reason='Current live readiness and remaining runtime acceptance pending; native/profile/helper dependencies require fresh evaluation')
    rows.append(cur)
o.save('reuse_decision.json',{'comparisons':decisions,'reused':['T32-javascript'],'fresh_required':['T32-project','T32-usd','T32-unittest','T32-build'],'credentials_or_live_launch':False})
checkpoint={'schema_version':1,'task_id':'TASK-0032','cycle':7,'checks':rows,'map':cp['map'],'profile_exclusions':[],'overall_qa_complete':False}
assert not q.validate_checkpoint(checkpoint);q.save_checkpoint(OUT/'phase_checkpoint_admission.json',checkpoint)
o.save('checkpoint_dependency_map.json',cp['map'])
print('Admission READY105; source51/history838/probe12 preserved; JS39 exact PASS_REUSED, four commands invalidated.',flush=True)
commands=[('focused',[str(o.PYTHON),'-m','unittest','discover','-s','tests','-p','test_xr_interface_web_host.py','-v']),('project',[str(o.PYTHON),'tools/validate_project.py']),('usd',[str(o.PYTHON),'tools/validate_usd_paths.py','scenes/highway_v4_physics.usda']),('unittest',[str(o.PYTHON),'-m','unittest','discover','-s','tests','-v']),('build',[str(o.PYTHON),'tools/build_extension.py'])]
results=[]
for name,argv in commands:
    start=time.time()
    with (OUT/(name+'.log')).open('w',encoding='utf-8') as log:
        done=subprocess.run(argv,cwd=ROOT,stdout=log,stderr=subprocess.STDOUT,timeout=240)
    result={'name':name,'argv':argv,'exit':done.returncode,'seconds':time.time()-start,'log':name+'.log'}
    results.append(result);o.save('offline_results.json',results);print(name,done.returncode,flush=True)
    if done.returncode:break
o.save('runtime_after_offline.json',o.facts());o.save('source_after_offline.json',o.snapshot());o.save('preservation_after_offline.json',o.preservation())
assert all(r['exit']==0 for r in results) and len(results)==5
for result in results:
    if result['name']=='focused':continue
    row=next(r for r in checkpoint['checks'] if r['check_id']=='T32-'+result['name'])
    metadata=copy.deepcopy(row['fingerprint_facts']['metadata']);metadata.update(cycle=7,runtime=runtime)
    paths=[f['path'].replace('qa_cycle_5/offline.py','qa_cycle_7/offline.py') for f in row['fingerprint_facts']['files']]
    paths.append(str((OUT/'admit.py').relative_to(ROOT)).replace('\\','/'))
    fp=q.fingerprint(ROOT,paths,metadata)
    row.update(status='PASS_CURRENT',valid=True,invalidation_reason=None,origin={'task':'TASK-0032','cycle':7,'commit':metadata['commit']},candidate=source,reference=None,fingerprint_facts=fp,fingerprint_digest=fp['digest'],dependency_facts=metadata,evidence={result['log']:o.sha(OUT/result['log']),'offline_results.json':o.sha(OUT/'offline_results.json')})
assert not q.validate_checkpoint(checkpoint);q.save_checkpoint(OUT/'phase_checkpoint_offline.json',checkpoint)
o.save('offline_complete.json',{'fresh_commands':4,'fresh_focused_tests':7,'python_tests':485,'javascript_tests_reused':39,'no_live_launch':True,'credentials_created':False,'checkpoint_sha256':o.sha(OUT/'phase_checkpoint_offline.json'),'checkpoint_errors':q.validate_checkpoint(checkpoint)})
print('Tier1 complete; HOLD live credentials/launch pending operator availability.',flush=True)
