from pathlib import Path
import sys,json
sys.dont_write_bytecode=True
OUT=Path(__file__).resolve().parent;E=OUT.parent;ROOT=E.parents[3]
H=E/'qa_cycle_18/post_abort_stable_exit_resume1_v1'
sys.path.insert(0,str(H));sys.path.insert(0,str(ROOT))
import source_expectations_confirm as o
from tools.qa import qa_harness as q
read=o.read;sha=o.sha
def save(n,v):(OUT/n).write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8')
assert not (OUT/'sealed_hashes.json').exists()
source=o.snapshot();assert not source['mismatches']
pres=o.preservation();assert not pres['failures'];save('preservation_final.json',pres)
history=[];total=0
for seal in sorted(E.rglob('*sealed_hashes.json')):
    if seal.parent==OUT:continue
    entries=read(seal)
    for n,h in entries.items():assert sha(ROOT/n if n.replace('\\','/').startswith('docs/qa/evidence/') else seal.parent/n)==h
    total+=len(entries);history.append({'path':str(seal.relative_to(ROOT)),'sha256':sha(seal),'files':len(entries)})
assert total==4557;save('history_final.json',{'entries':total,'seals':history,'mismatches':[]})
assert sha(H/'freeze.json')=='d5276173ed81d4dbeb2c3805c831e01007c9b543264a07014975e5aed55c68dd'
assert all(sha(H/n)==v for n,v in read(H/'freeze.json')['files'].items())
before=read(OUT/'dependency_before.json');after=read(OUT/'dependency_after.json')
assert before['source']==after['source']==source and before['static_pins']==after['static_pins']
assert o.facts()==read(H/'verification.json')['runtime']
assert before['profile']['settings']==after['profile']['settings']
assert read(OUT/'exit.json')=={'code':0,'natural':True}
assert read(OUT/'supervisor_cleanup.json')['passed'] and read(OUT/'credentials_cleanup.json')['all_absent']
assert not read(OUT/'listeners_after.json') and not (ROOT/'logs/xr-task7-private-enrollment/enrollment-proof.txt').exists()
checks=read(OUT/'native_checks.json');assert all(x['passed'] for x in checks)
quality=read(OUT/'observer_quality.json');assert quality['sample_count']==quality['written_samples']==1401 and not quality['failed'] and not quality['sample_overflow']
assert read(OUT/'phase_final.json')=={'phase':'confirmation','trials':1,'confirmation_accepted':False}
assert read(OUT/'quit.json')['code']==0 and read(OUT/'quit.json')['trials']==1
for n in range(1,7):assert read(OUT/f'action_{n}_result.json')['passed']
rows=[json.loads(x) for x in (OUT/'command_journal.ndjson').read_text().splitlines()]
outcomes=[x for x in rows if x.get('phase')=='outcome']
assert [(x['command'],x['accepted']) for x in outcomes]==[('PREPARE',True),('START',True),('ABORT',True),('PREPARE',True)]
exit_batch=read(OUT/'running_exit_batch.json');assert exit_batch['error'] is None and exit_batch['gate']['qualified'] and exit_batch['exit_elapsed_ms']<=3250
aborted=read(OUT/'boundary_running_exit_before.json')
assert aborted['runtime_state']=='aborted' and not aborted['logger_active'] and not aborted['timeline'] and aborted['trials']==1
final=read(OUT/'boundary_final_before.json')
assert final['runtime_state']=='armed' and final['preparation']=='PREPARED' and not final['logger_active'] and not final['timeline'] and final['trials']==1
batch=read(OUT/'confirm_second_batch.json')
assert batch['error']=='focus_dwell_not_observed' and not batch['submitted_once']
assert all('"selectstart":0,' in e['state'] and '"selectend":0,' in e['state'] for e in batch['events'])
assert '"yaw":5,"pitch":-5,' in batch['events'][-1]['state'] and '"focus":null' in batch['events'][-1]['state']
cpfile=H/'phase_checkpoint_offline.json';cp=q.load_checkpoint(cpfile);assert not q.validate_checkpoint(cp)
for row in cp['checks']:
    fp=row['fingerprint_facts'];assert q.fingerprint(ROOT,[x['path'] for x in fp['files']],fp['metadata'])['digest']==fp['digest']
    for n,v in row['evidence'].items():assert sha(ROOT/n if n.replace('\\','/').startswith('docs/') else E/'qa_cycle_17'/n)==v
save('final_comparison.json',{'source':source,'static_pins':len(after['static_pins']),'helper_files':25,'offline_rows':12,'current_fingerprints_exact':True,'history_entries':total,'profile_before':before['profile'],'profile_after':after['profile'],'historical_drift':'UNKNOWN','restoration_or_exclusion':False,'cleanup':read(OUT/'supervisor_cleanup.json'),'natural_exit':read(OUT/'exit.json'),'native_checks':len(checks),'observer_quality':quality,'ephemeral_credentials_absent':True,'listeners_absent':True,'TLS_preserved':True})
failure={'id':'GEN2_CONFIRM_FOCUS','classification':'UNKNOWN','expected':'Current second-generation simulated pose5/-5 acquires Confirm continuously >=250ms, then one pinch yields exactly one accepted additional START.','observed':'Fresh0/0 input and counters, actual Ready/PREPARED, STARTmodal; pose5/-5 remained focus:null through bounded driver observations. Driver refused pinch.','driver_error':batch['error'],'elapsed_ms':batch['elapsed_ms'],'submitted_once':False,'events':len(batch['events']),'first_event_utc':batch['events'][0]['utc'],'last_event_utc':batch['events'][-1]['utc'],'final_native':{k:final[k] for k in ('utc','runtime_state','preparation','time_s','logger_active','timeline','trials')},'second_START':'NOT_EXECUTED_ACQUISITION_BLOCKED','cause':'UNKNOWN; no attribution to product geometry, input generation, or fixture timing without investigation','no_retry_or_diagnosis':True,'not_CloudXR_connection_only':True}
save('failure_receipt.json',failure)
prior=E/'qa_cycle_18_remaining_error_collection_v1/final_reconciliation.json'
assert sha(prior)=='e1802e5aefd23c7b67c1521bedd18ad290701beeb31e4f9ed263410ceb7ac2fa'
previous=read(prior)
save('final_reconciliation.json',{'authority':'Unchanged original105+warning13 and current owner failed-test-only scope; regular18/routed19 QA-only','source_checkpoint_sha256':o.CHECKPOINT_SHA,'gate32_sha256':'aecfa479108f06da9f351492f2d6ce2dcc0d78919624b406c7519dd3c2bdbc1a','offline_checkpoint_sha256':sha(cpfile),'prior_reconciliation':{'path':str(prior.relative_to(ROOT)),'sha256':sha(prior)},'eligible_prior_scopes':previous['references'],'prior_proof_limits':'Retain native Meta Left-eye/text and real Windows playback-initiation only, original renderer/container uncertainty, simulated browser input, actual COMPLETE reentry/stopped loss and scoped audit/security/desktop/isolation proofs. No invented same-session three-generation requirement or hardware/audio audibility claim. No prior failed artifacts relabeled.','current_PASS_subsets':['Package79/native17/sole service/default-trustedTLS','Actual BOTH decoded generation1 and generation2 cockpit/highway images','Post-TOR actual stable gate; one accepted START and exactly one accepted ABORT; fresh stopped truth and browser disposal','Ordinary ABORTED reconnect, current zeroed pose/counters, actual gen2 PREPARED','Strict native/parent natural0 cleanup, released resources, exact source/dependency/history preservation'],'current_failure':failure,'remaining_required':['Post-ABORT current Confirm focus and one simulated pinch acceptance','Exactly one additional START/current-generation no duplicate control proof','Final full confidence after required focused runtime succeeds'],'not_replayed':'Eligible production/offline/native Meta/warning/audio/desktop/protocol/audit/security/scientific/COMPLETE/loss tests','overall_Task7':'FAIL','research_or_repair_performed':False})
verdict={'verdict':'FAIL','classification':'UNKNOWN','first_failure':'GEN2_CONFIRM_FOCUS','focused_test':'FAILED_ACQUISITION','trial_count':1,'entries':2,'accepted_START':1,'accepted_ABORT':1,'second_pinch':False,'second_START':'NOT_EXECUTED','cleanup':'PASS_SCOPED','regular_cycle':18,'routed_QA_label':19,'new_runtime_authorized':False,'full_Task7_pass':False}
save('verdict.json',verdict)
save('phase_checkpoint_final.json',{'task':'TASK-0032','cycle':18,'routed_QA_label':19,'verdict':verdict,'source':source,'helper_freeze_sha256':sha(H/'freeze.json'),'offline_checkpoint_sha256':sha(cpfile),'failure_receipt_sha256':sha(OUT/'failure_receipt.json'),'final_reconciliation_sha256':sha(OUT/'final_reconciliation.json'),'cleanup_exit':read(OUT/'exit.json'),'cleanup_guard':read(OUT/'supervisor_cleanup.json'),'current_profile':after['profile'],'prior_history_preserved':total,'next_action':'Root review of exact current-generation focus acquisition evidence and supported next plan. No automatic retry, pose search, test, research or production repair authorized by this receipt.'})
(OUT/'report.md').write_text(f'''# Focused stable-exit resume: FAIL

The corrected QA setup reached the existing post-TOR gate and successfully performed one running EXIT/Confirm. The journal records PREPARE, START and ABORT accepted exactly once. EXIT acquisition took {exit_batch['exit_elapsed_ms']:.3f} ms within the unchanged 3250 ms bound; fresh authoritative state was ABORTED with timeline/logger stopped. The view disposed normally. This scoped success does not rewrite the historical stale rejection.

The second ordinary Connect/Enter produced real cockpit/highway imagery in BOTH decoded views. Fresh simulated pose and counters were 0/0. After visible selection/Prepare established PREPARED/Ready, the original focused driver opened the START confirmation and set yaw5/pitch-5. Confirm focus remained null; the bounded driver returned `focus_dwell_not_observed` after {batch['elapsed_ms']:.3f} ms, without submitting a pinch. A later preserved observation still showed null focus. The final native state remained armed/PREPARED at time0, logger/timeline inactive and trial_count1. There was no second START, fallback, search, retry or diagnosis. Underlying cause remains UNKNOWN; no product-versus-fixture cause is asserted.

Evidence: `running_exit_batch.json`, `journal_running_exit_before.ndjson`, `boundary_running_exit_before.json`, `generation1.jpg`, `generation2.jpg`, `confirm_second_batch.json`, `confirm_target_failure.txt/.jpg`, `console_confirm_target_failure.json`, `boundary_final_before.json`, and final durable `command_journal.ndjson`. Simulated desktop input is not physical headset/Meta hand evidence.

Owned Kit30000/parent30308 exited naturally0. All {len(checks)} actual native admission/cleanup assertions passed;1401 observations were accepted and written with no failure/overflow. Strict identity guard and all parent finalizers passed. Matching temporary credentials and approved D proof are absent; listeners closed; persistent TLS retained. Current profile is {after['profile']['raw_sha256']}; safe three settings match, other drift UNKNOWN without restoration/exclusion.

Source54, static98, helper25, runtime fingerprints, all4557 prior sealed entries and protected history remain exact. Twelve offline rows are valid PASS_REUSED, including six stable-driver fixtures through exact output-namespace equivalence; no tests replayed. Existing native Meta/text/audio, warning, desktop/protocol, audit/security/isolation, COMPLETE reentry and stopped-loss evidence retains its original scope and limits. The required current-generation Confirm/second START and full confidence remain blocked. No new runtime, Research, production repair, counter increment or Git operation.

Proposed next boundary for owner/Root review: the current-generation focus acquisition at the fixed approved pose, using this existing receipt and explicit fixture/projection limits. Do not infer a fix or launch another attempt without scoped authorization.
''',encoding='utf-8')
save('sealed_hashes.json',{p.name:sha(p) for p in sorted(OUT.iterdir()) if p.is_file() and p.name!='sealed_hashes.json'})
print(json.dumps({'files':len(read(OUT/'sealed_hashes.json')),'native_checks':len(checks),'profile_after':after['profile']['raw_sha256'],**{n:sha(OUT/n) for n in ('sealed_hashes.json','report.md','verdict.json','phase_checkpoint_final.json','final_comparison.json','final_reconciliation.json')}}))
