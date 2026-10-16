import sys,json,datetime
from pathlib import Path
sys.dont_write_bytecode=True
N=Path(__file__).resolve().parent;E=N.parent;R=E.parents[3];Q=E/'qa_cycle_17';H=E/'qa_cycle_18/combined_reentry_v3'
sys.path[:0]=[str(R),str(Q)]
import source_expectations_v17 as o
from tools.qa import qa_harness as q
read=o.read;sha=o.sha
def save(n,v):(N/n).write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8')
admission=read(N/'admission_copy.json');before=read(N/'dependency_before.json');after=read(N/'dependency_after.json')
assert sha(E/'orchestrator/qa18_combined_reentry_v3_admission.json')=='3c8fe10cca241b9046132c667b91b0c33df8aa4ba08480d0ac050fa05c3fdd29'
assert sha(H/'freeze.json')=='13205023c9eb99589090004aae9105b0ca79bd65774ad3364a6f479bcbfff5a9'
assert all(sha(H/p)==h for p,h in read(H/'freeze.json')['files'].items())
assert before['source']==after['source']==o.snapshot() and not after['source']['mismatches']
assert before['static_pins']==after['static_pins']==read(H/'recipe.json')['static_pins']
assert q.sha256_json(read(o.ANCHOR))=='5ba451b66c3a12edc94310dfafd8e1762fdef9147c81763c88b83a66d52c783a'
assert q.sha256_json(read(o.WARNING_ANCHOR))=='62563f71765e1433688ecac19ad1194f1518b3636ceafe7be2ea860514f9ae18'
assert sha(E/'orchestrator/pre_qa_28_placement_batch_ready.json')=='ea3f003b3b042c2ba7fd6f42b74fe694fe46b7b56d936e0978d3b456a5b537b3'
count=0
for item in admission['independent_review']['sealed_receipts']:
    path=R/item['path'];assert sha(path)==item['sha256']
    files=read(path);assert len(files)==item['count']
    for p,h in files.items():
        target=R/p if p.replace(chr(92),'/').startswith('docs/') else path.parent/p
        assert target.resolve().is_relative_to(R) and sha(target)==h;count+=1
assert count==3779
pres=o.preservation();assert not pres['failures']
save('preservation.json',{'source54_exact':True,'static86_exact':True,'helper26_exact':True,'prior_sealed_files_exact':count,'protected':pres,'profile_before':before['profile'],'profile_after':after['profile'],'safe_setting_records_unchanged':before['profile']['settings']==after['profile']['settings'],'other_profile_drift':'UNKNOWN','no_restoration_or_exclusion':True})
checks=read(N/'native_checks.json');assert len(checks)==43 and all(x['passed'] for x in checks)
assert read(N/'native_package_admission.json')['passed'] and len(read(N/'native_package_admission.json')['checks'])==79
assert read(N/'exit.json')=={'code':0,'natural':True} and read(N/'quit.json')['code']==0 and read(N/'quit.json')['trials']==1
assert read(N/'supervisor_cleanup.json')['passed'] and read(N/'credentials_cleanup.json')['all_absent'] and read(N/'https_shutdown.json')['returned']
assert not read(N/'listeners_after.json')
owned=read(N/'ownership.json');parent=read(N/'launch.json')['parent_pid'];after_process=read(N/'processes_after.json')
assert not any(p['ProcessId']==owned['ProcessId'] or p['ParentProcessId']==owned['ProcessId'] for p in after_process)
assert not Path('D:/ov/LLM-PDA-Simulator/logs/xr-task7-private-enrollment/enrollment-proof.txt').exists()
assert [p for p in read(N/'processes_before.json') if p['Name'].lower()=='metaxrsimulator.exe']==[p for p in after_process if p['Name'].lower()=='metaxrsimulator.exe']
samples=[json.loads(x) for x in (N/'native_samples.ndjson').read_text().splitlines()];quality=read(N/'observer_quality.json')
assert quality['sample_count']==quality['written_samples']==len(samples)==1039 and not quality['failed'] and not quality['sample_overflow']
journal=[json.loads(x) for x in (N/'command_journal.ndjson').read_text().splitlines()];outcomes=[r for r in journal if r.get('phase')=='outcome']
assert [(r['command'],r['accepted'],r['resulting_state']) for r in outcomes]==[('PREPARE',True,'READY'),('START',True,'RUNNING'),('ABORT',True,'ABORTED')]
batch=read(N/'running_exit_batch.json');assert batch['error'] is None and batch['elapsed_ms']<9000
settled=read(N/'boundary_reconnected_before.json');failed=read(N/'boundary_final_connected_before.json')
fields=('runtime_state','event_sequence','preparation','time_s','events_fired','hmi','logger_active','timeline','trials')
assert all(settled[k]==failed[k] for k in fields) and settled['runtime_state']=='aborted' and not settled['logger_active'] and not settled['timeline']
assert sha(N/'journal_reconnected_before.ndjson')==sha(N/'journal_final_connected_before.ndjson')==sha(N/'command_journal.ndjson')
assert 'Demo stopped.' in (N/'trial1_exit_settled.txt').read_text() and 'Pinch press' not in (N/'trial1_exit_settled.txt').read_text()
assert 'XR unavailable.' in (N/'generation2_entered.txt').read_text()
records=read(N/'console_enter2.json')['records'];entry=[r for r in records if r['record'].get('stage')=='sdk_create_session'];assert len(entry)==1
assert entry[0]['record']=={'stage':'sdk_create_session','error_name':'Error','session_created':True,'sdk_factory_present':True,'cleanup_error_name':None}
assert not (N/'acceptance_unlocked.json').exists() and read(N/'phase_final.json')['phase']=='running_exit'
postabort=[r for r in read(N/'console_exit1_settled.json')['records'] if r['prefix']=='XRControl outcome ' and r['timestamp']>='2026-10-11T02:14:09.000Z']
assert any(r['record']['phase']=='status' and r['record']['event']=='result' and r['record']['connected'] for r in postabort)
save('running_exit_proof.json',{'batch_elapsed_ms':batch['elapsed_ms'],'accepted_outcomes':[{'command':r['command'],'state':r['resulting_state'],'receive_utc_ns':r['server_receive_utc_ns']} for r in outcomes],'fresh_post_abort_control':postabort,'native_settled':{k:settled[k] for k in fields},'demo_stopped_and_input_removed':True,'source_branch':'Pinned app.js running EXIT awaits durable ABORT then connect/refresh renew:false and checks nonrunning before dispose; finite status result02:14:09.864 plus native ABORTED and observed Demo stopped correlate this public flow. Private client state is not read.','label_limits':'ready snapshot was NOT_PREPARED; running_exit snapshot was just before ABORT. Settled operands and journal establish result, not filenames.'})
verdict={'verdict':'FAIL','classification':'UNKNOWN','first_failed_tier':3,'failure':'Known XR re-entry unavailable family, now observed after aborted-state EXIT','record':entry[0],'underlying_sdk_error':'UNKNOWN; no raw message/stack/network/private state inspected','prior_complete_state_case':'NOT_EXECUTED this run; aborted and COMPLETE boundary causes are not assumed identical','running_exit':'PASS_CURRENT','native_exit':0,'parent_exit':0,'native_assertions':43,'trials':1,'remaining':['Generation2 actual decoded aborted reconnect','Second natural-completion prerequisite and exact COMPLETE-state generation3 re-entry','Three actual decoded media generations','Final stopped native-profile loss','Full frozen security/confidence union'],'automatic_retry':False,'regular_cycle':17,'full_task_pass':False}
save('verdict.json',verdict)
scope=[('T32-combined-running-EXIT','PASS_CURRENT','One ordinary simulated pinch START/EXIT/Confirm batch3.145s, durable PREPARE/START/ABORT once, fresh status/native ABORTED before disposed UI; source-backed correlation, no private state'),('T32-combined-generation1','PASS_CURRENT','Actual BOTH decoded native cockpit/highway IWER images, simulated catalog pinch and ordinary visible Prepare; not Meta/headset'),('T32-combined-aborted-reentry','FAIL','One generation2 Connect succeeded then EnterXR sdk_create_session Error; cleanup_error_name null, no decoded second view'),('T32-combined-COMPLETE-reentry','NOT_EXECUTED','Trial2 locked; original COMPLETE-specific boundary remains uncovered'),('T32-combined-three-generations-profile-loss','NOT_EXECUTED','First failure stopped before generation3 and profile-loss seam'),('T32-combined-owned-cleanup','PASS_CURRENT','Native43/43, writer1039/1039, same-context close/release, natural Kit0/parent0, HTTPS/credentials/listeners clean with strict identity guard'),('T32-final-security-confidence-union','NOT_EXECUTED','Eligible previous proofs retained; unresolved actual re-entry/loss facts still block fullPASS')]
save('current_scope.json',{'checks':[{'check_id':a,'status':b,'scope':c} for a,b,c in scope],'setup_package_checks':79,'native_assertions':43,'trial_count':1,'console_calls':8,'safe_console_only':True,'no_new_quality_or_warning_audio_meta_test':True,'acquisition_issues':['First Prepare numeric node detached; locator click returned without mutation. Exact NOT_PREPARED/header-only journal established no command before fresh visible Prepare click.','Filename ready and running_exit are observation labels only; see exact settled operands.']})
cp=q.load_checkpoint(E/'qa_cycle_17_browser_residual_v1_resume2/phase_checkpoint.json');deps={'source':after['source'],'static':after['static_pins'],'before':before['profile'],'after':after['profile'],'helper_freeze':sha(H/'freeze.json'),'admission':sha(N/'admission_copy.json')};fp=q.fingerprint(R,[p for p in after['static_pins'] if not Path(p).is_absolute()],deps);evidence={p.name:sha(p) for p in N.iterdir() if p.is_file() and p.suffix in ('.json','.ndjson','.txt','.jpg')}
for cid,status,detail in scope:cp['checks'].append({'check_id':cid,'status':status,'origin':{'task':'TASK-0032','cycle':17,'commit':cp['checks'][0]['origin']['commit']},'candidate':after['source']['sha256'],'reference':None,'domains':['browser','media','lifecycle'],'dependencies':deps,'valid':True,'invalidation_reason':None,'fingerprint_facts':fp,'fingerprint_digest':fp['digest'],'dependency_facts':deps,'evidence':evidence,'scope':detail})
cp.update(state='KNOWN_REENTRY_CAPTURED',verdict='FAIL',classification='UNKNOWN',overall_qa_complete=False,verdict_scope='Current combined remaining acceptance; historical and current scoped positive proof preserved');assert not q.validate_checkpoint(cp);q.save_checkpoint(N/'phase_checkpoint.json',cp)
(N/'report.md').write_text('''# Combined participant QA: FAIL / UNKNOWN re-entry

Running EXIT passed before the risky reconnect. The single managed action batch took3.145s and obtained simulated focus/pinch START, EXIT and Confirm with250ms focus qualification. The journal records one accepted durable PREPAREâ†’STARTâ†’ABORT, ending ABORTED at2.902271simseconds. Fresh connected status completed02:14:09.864Z after ABORT; native state was aborted/loggerfalse/timelinefalse, followed by Demo stopped and input/canvas disposal. The pinned public EXIT branch checks fresh nonrunning status before disposing. This is correlated public evidence, not private client inspection. No second trial or retry occurred.

Generation1 showed actual native cockpit/highway in BOTH IWER views. Generation2 ordinary Connect succeeded, but EnterXR returned XR unavailable at02:14:42.843Z. The newly retained finite existing diagnostic is stage=sdk_create_session, error_name=Error, session_created=true, sdk_factory_present=true, cleanup_error_name=null. It narrows the boundary; the underlying SDK error remains UNKNOWN. This is the known re-entry failure family after an aborted trial. It does not prove that the earlier COMPLETE-state failure has the same cause. Trial2 stayed locked, so exact COMPLETE re-entry, generation3 and final native-profile loss remain NOT_EXECUTED. No crash investigation, raw SDK/network capture, production edit or additional attempt.

Evidence: generation1.jpg; running_exit_batch.json; running_exit_proof.json; trial1_exit_settled.txt and exit1_disposed.jpg; journal_reconnected_before.ndjson; console_enter2.json; generation2_entered.txt and generation2_unavailable.jpg. Console API was qualified before Connect; eight finite allowlisted captures, no auth data/URLs/unknown console strings. First Prepare stale-node/no-effect locator actions are documented: a header-only journal and NOT_PREPARED snapshot proved no command before the subsequent successful ordinary visible click. The filenames ready/running_exit are timing labels, not state claims.

Cleanup passed independently: Kit7516 natural0, parent10552 exit0,43/43 native checks,1039 accepted=written full samples/no overflow/failedfalse, owner/claim/settings/render barriers/stage release, HTTPS returned, no owned child/listener left, exact-match temporary C credentials removed and approved D copy absent. Persistent TLS and preexisting Meta were preserved. Strict identity guard remained failclosed; the owned telemetry helper was already absent, not forcibly killed. Raw before/after profile hashes and identical safe settings are retained; other historical drift UNKNOWN without restoration/exclusion.

Source54/static86/frozen26/Gate118/both independently supplied anchors/protected files and3779 earlier sealed files remained exact. Prior warning/audio/desktop/protocol/cancellation/renewal/security/audit proofs are preserved with their limits; no replay. IWER is simulated desktop input, separate from eligible native Meta left-eye text/Windows playback initiation. Full Task7 PASS remains blocked by actual re-entry/repeated-generation/profile-loss facts and the final confidence union.

Next step is Root's already-authorized narrow public SDK createSession/disconnect contract review and smallest demonstrated repair within the same regular17 cycle. No speculative fix, automatic retry, new lease or Git operation was performed by QA.
''',encoding='utf-8')
manifest=R/'docs/tasks/active/TASK-0032-xr-task-07-participant-interface.md';t=manifest.read_text(encoding='utf-8');pos=t.index('\n## 11.')
entry='''\n### QA combined v3: running EXIT PASS; known re-entry FAIL captured\n\nOne admitted shared session: package79/native43 passed, actual BOTH decoded IWER views, one no_warning trial. Simulated STARTâ†’running EXITâ†’Confirm batch3.145s produced exactly one durable ABORT, fresh nonrunning/nativeABORTED and disposed Demo stopped UI. Second ordinary Connect then EnterXR02:14:42.843Z failed: existing safe diagnostic sdk_create_session / Error / session_created=true / factory=true / cleanup_error=null. Underlying cause UNKNOWN; prior COMPLETE-specific failure not conflated. Stop after this first re-entry failure, no second trial/generation3/profileloss/retry. Kit7516 natural0, parent10552 exit0, writer1039/1039 and owned cleanup all passed; no guard bypass. Source54/static86/helper26/prior3779/protected/anchors/Gate unchanged. Immutable qa_cycle_18_combined_reentry_v3 report/verdict/phase_checkpoint and seal retain partial PASS and exact remaining NOT_EXECUTED. Regular17 unchanged; no production/Git changes.\n'''
assert '### QA combined v3: running EXIT PASS; known re-entry FAIL captured' not in t;manifest.write_text(t[:pos]+'\n'+entry+t[pos:],encoding='utf-8')
save('sealed_hashes.json',{p.name:sha(p) for p in sorted(N.iterdir()) if p.is_file() and p.name!='sealed_hashes.json'})
print(json.dumps({'count':len(read(N/'sealed_hashes.json')),'seal':sha(N/'sealed_hashes.json'),'report':sha(N/'report.md'),'verdict':sha(N/'verdict.json'),'checkpoint':sha(N/'phase_checkpoint.json'),'profile_after':after['profile']['raw_sha256']}))
