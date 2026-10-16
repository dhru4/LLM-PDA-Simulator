import json,os,subprocess
from offline import ROOT,OUT,q,sha,save,facts,PYTHON,WS,snapshot
old=ROOT/'docs/qa/evidence/TASK-0032/qa_cycle_1'
cp=old/'phase_checkpoint_final.json';assert sha(cp)=='ce832e91b4e580d8253dd9dce2ef186246b8c64ca49766df26c5ab828b92139c'
checkpoint=q.load_checkpoint(cp)
oldseal=json.loads((old/'sealed_hashes.json').read_text());assert all(sha(old/p)==h for p,h in oldseal.items())
row=next(x for x in checkpoint['checks'] if x['check_id']=='T32-javascript');fp=row['fingerprint_facts']
metadata=dict(fp['metadata']);metadata['runtime']=facts()
current=q.fingerprint(ROOT,[p['path'] for p in fp['files']],metadata)
comparison=q.compare_fingerprints(fp,current)
changed=['app_exts/llmpda.xr.gateway/llmpda_xr_gateway/wss.py','tests/test_xr_interface_protocol.py']
impact=q.repair_impact(changed,checkpoint,checkpoint['map'],{row['check_id']:current['digest']})
jsaction=next(x for x in impact['checks'] if x['check_id']==row['check_id'])
assert comparison['result']=='REUSE' and jsaction['action']=='REUSE'
reuse=q.make_reuse_evidence(check_id=row['check_id'],source_task='TASK-0032',source_cycle=1,source_commit='a5d47674615134e88d353cd743f41386b336b79d',current_candidate='9524bd3f504e7639873b17b0b51926ca8e00a6a69a516e30480e3071ad6f89a0',fingerprint_facts=current,dependency_facts=metadata['runtime'],reason='Exact standalone JS source/tests/rules/helper/runtime fingerprint equality; two Python ingress/test repairs map only to native domain. No native/browser integration result reused.')
reuse['source_commit']='a5d47674615134e88d353cd743f41386b336b79d'
reuse['evidence_digest']=q.sha256_json({k:v for k,v in reuse.items() if k!='evidence_digest'})
save('javascript_pass_reused.json',reuse)
save('reuse_decision.json',{'checkpoint_sha256':sha(cp),'comparison':comparison,'impact':impact,'source51':snapshot(),'reused':['T32-javascript'],'full_applicable_required':q.full_regression_required(['multiple_interacting_subsystems','major_schema_change']),'native_profile_exclusions':[]})
os.environ['XR_GATEWAY_WEBSOCKETS_PATH']=WS
with (OUT/'protocol_retest.log').open('w') as log:
    result=subprocess.run([str(PYTHON),'-m','unittest','discover','-s','tests','-p','test_xr_interface_protocol.py','-v'],cwd=ROOT,stdout=log,stderr=subprocess.STDOUT,timeout=90)
save('protocol_retest.json',{'exit':result.returncode,'native':False,'provenance':'Fresh real loopback TLS automated protocol regression; not Kit evidence'})
raise SystemExit(result.returncode)
