import sys,os,json,copy
sys.dont_write_bytecode=True
import offline as o
q=o.q;OUT=o.OUT;ROOT=o.ROOT
prior=OUT.parent/'qa_cycle_5'
assert o.sha(prior/'operator_wait_sealed_hashes.json')=='27453f4842a40c8eccc7f4209292ae1a099f4ce0b97ba503a0bfb9a88d8a3d3e'
seal=json.loads((prior/'operator_wait_sealed_hashes.json').read_text());assert all(o.sha(prior/p)==h for p,h in seal.items())
history=json.loads((prior/'history_before.json').read_text())
for name,receipt in history.items():
    base=OUT.parent/name;sealname='operator_wait_sealed_hashes.json' if name in ('qa_cycle_4','qa_cycle_4_resume_20261008') else 'sealed_hashes.json'
    assert o.sha(base/sealname)==receipt['seal_sha256'];entries=json.loads((base/sealname).read_text(encoding='utf-8-sig'));assert all(o.sha(base/p)==h for p,h in entries.items())
history['qa_cycle_5']={'count':len(seal),'seal_sha256':o.sha(prior/'operator_wait_sealed_hashes.json'),'mismatches':[]}
final5=OUT.parent/'qa_cycle_5_resume_20261008';expected5='1796130c9156d1c9b00b36b2e51b7ffb6759f76a7def560ebc4f5bfa355a5558'
assert o.sha(final5/'sealed_hashes.json')==expected5
finalseal=json.loads((final5/'sealed_hashes.json').read_text());assert all(o.sha(final5/p)==h for p,h in finalseal.items())
history['qa_cycle_5_resume_20261008']={'count':len(finalseal),'seal_sha256':expected5,'mismatches':[]};o.save('history_before.json',history)
probe=OUT.parent/'implementation/repair_06';assert o.sha(probe/'stageb-evidence-seal.json')=='2d3c25313ac3de60fbcd29c1fb3db74f66ba787896d0434c91502fcd594163bd'
probe_files=json.loads((probe/'stageb-evidence-seal.json').read_text())['files'];assert all(o.sha(probe/p)==h['sha256'] for p,h in probe_files.items())
o.save('probe_preservation.json',{'count':len(probe_files),'mismatches':[],'seal_sha256':o.sha(probe/'stageb-evidence-seal.json')})
review=OUT.parent/'research/iwer_desktop_resume_20261008/configuration-review.md';assert o.sha(review)=='ce19b75725b1d4980deb421ed96116998d3a9a7394253c4d4788c1fff69ff167'
rootgate=OUT.parent/'orchestrator/pre_qa_10_iwer_resume.json';assert o.sha(rootgate)=='bbb67b7876be6975b106fa97972ebed94ca4146d6ee4ea5fb454c69a4d232665'
old_iwer=OUT.parent/'qa_iwer_resume_20261008';iwseal='33b3b6e5883749b0c666c8201f495ae1e97517980211e14741d1dbcc7e6ba413'
assert o.sha(old_iwer/'operator_wait_sealed_hashes.json')==iwseal
iwfiles=json.loads((old_iwer/'operator_wait_sealed_hashes.json').read_text());assert all(o.sha(old_iwer/p)==h for p,h in iwfiles.items())
history['qa_iwer_resume_20261008']={'count':len(iwfiles),'seal_sha256':iwseal,'mismatches':[]};o.save('history_before.json',history)
o.save('previous_enrollment_report.json',{'observation_utc':'2026-10-08T21:10:22.353Z','url':'https://localhost:19444/participant/enroll','public_status':'Permission denied.','prior_shutdown':'Natural exit0 and HTTPS shutdown at prior bounded stop19:56:04UTC; matching credentials removed','exact_owner_click_time':'UNKNOWN','http_response_status':'NOT_CAPTURED','cause':'UNKNOWN: generic enrollment message covers proof format, non-OK response and fetch failure; ended prior lease cannot authenticate now','auth_values_read':False})
source=o.snapshot();assert not source['mismatches'];o.save('source_before.json',source)
preserve=o.preservation();assert not preserve['failures'];o.save('preservation_before.json',preserve)
os.environ['XR_GATEWAY_WEBSOCKETS_PATH']=o.WS
from tools.serve_xr_participant import websocket_api
websocket_api()
import websockets
assert websockets.__version__=='12.0'
o.save('parent_dependency_preflight.json',{'version':websockets.__version__,'file':websockets.__file__,'sha256':o.sha(websockets.__file__),'credentials_created':False})
gate=q.run_pre_qa_gate(ROOT,q.parse_pre_qa_manifest(ROOT/'docs/tasks/active/TASK-0032-xr-task-07-participant-interface.md'),approved_anchor=o.ANCHOR,expected_anchor_digest='5ba451b66c3a12edc94310dfafd8e1762fdef9147c81763c88b83a66d52c783a')
o.save('pre_qa_independent.json',gate);assert gate['result']=='PRE_QA_READY'
path=prior/'phase_checkpoint_operator_wait.json';assert o.sha(path)=='88329c8d1a088bb50ab01b86baeaa711d04e21e356b40656be88039717762947'
cp=q.load_checkpoint(path);assert not q.validate_checkpoint(cp)
runtime=o.facts();o.save('runtime_before.json',runtime);reuse=[];rows=[]
for row in cp['checks']:
    current=copy.deepcopy(row)
    if row['check_id'] in ['T32-javascript','T32-project','T32-usd','T32-unittest','T32-build']:
        fp=row['fingerprint_facts'];now=q.fingerprint(ROOT,[f['path'] for f in fp['files']],fp['metadata']);assert q.compare_fingerprints(fp,now)['result']=='REUSE'
        facts=row['dependency_facts']['runtime'];assert runtime==facts
        record=q.make_reuse_evidence(check_id=row['check_id'],source_task='TASK-0032',source_cycle=5,source_commit='a5d47674615134e88d353cd743f41386b336b79d',current_candidate='2e11b4133570e9c1d9fdfe665ef60e44bb5c0b43d626f3a993544ebe70df5ab1',fingerprint_facts=now,dependency_facts=facts,reason='Owner-approved IWER route continuation in cumulative6; exact source/authority/helper fingerprints and current executable facts match sealed fresh QA5 offline checks. Browser route acceptance is fresh and not inferred from this offline reuse.')
        current.update(status='PASS_REUSED',reference={'checkpoint':str(path.relative_to(ROOT)),'sha256':o.sha(path)},provenance=record);reuse.append(record)
    else:current.update(status='NOT_EXECUTED',valid=False,invalidation_reason='New session readiness or original remaining browser/runtime gate pending; original observations preserved in immutable checkpoint')
    rows.append(current)
assert len(reuse)==5;o.save('offline_reuse.json',reuse)
value={'schema_version':1,'task_id':'TASK-0032','cycle':6,'checks':rows,'map':cp['map'],'profile_exclusions':[],'overall_qa_complete':False,'continuation':'owner approved explicit desktop IWER route20261008'}
assert not q.validate_checkpoint(value);q.save_checkpoint(OUT/'phase_checkpoint_offline.json',value)
print(json.dumps({'gate':'PRE_QA_READY','obligations':len(gate['evidence']),'source':source['count'],'prior_sealed':len(seal),'offline_pass_reused':5}))
