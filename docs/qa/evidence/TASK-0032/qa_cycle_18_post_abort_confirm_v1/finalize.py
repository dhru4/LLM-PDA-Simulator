from pathlib import Path
import sys,json,hashlib
sys.dont_write_bytecode=True
OUT=Path(__file__).resolve().parent;E=OUT.parent;ROOT=E.parents[3];H=E/'qa_cycle_18/post_abort_confirm_v1'
sys.path.insert(0,str(H));sys.path.insert(0,str(ROOT));import source_expectations_confirm as o
from tools.qa import qa_harness as q
read=o.read;sha=o.sha
def save(n,v):(OUT/n).write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8')
assert not (OUT/'sealed_hashes.json').exists()
source=o.snapshot();assert not source['mismatches'];pres=o.preservation();assert not pres['failures'];save('preservation_final.json',pres)
history=[];total=0
for seal in sorted(E.rglob('*sealed_hashes.json')):
 if seal.parent==OUT:continue
 entries=read(seal)
 for n,h in entries.items():assert sha(ROOT/n if n.replace('\\','/').startswith('docs/qa/evidence/') else seal.parent/n)==h
 total+=len(entries);history.append({'path':str(seal.relative_to(ROOT)),'sha256':sha(seal),'files':len(entries)})
assert total==4401;save('history_final.json',{'entries':total,'seals':history,'mismatches':[]})
assert sha(H/'freeze.json')=='34ea3995c19f3973069f5a121b5457b8edebf82bc28c2a84c8c88da0f8585028'
assert all(sha(H/n)==h for n,h in read(H/'freeze.json')['files'].items())
before=read(OUT/'dependency_before.json');after=read(OUT/'dependency_after.json');assert before['static_pins']==after['static_pins'] and before['source']==after['source']==source
assert read(OUT/'exit.json')=={'code':0,'natural':True};assert read(OUT/'supervisor_cleanup.json')['passed'];assert not read(OUT/'listeners_after.json');assert read(OUT/'credentials_cleanup.json')['all_absent'];assert not (ROOT/'logs/xr-task7-private-enrollment/enrollment-proof.txt').exists()
checks=read(OUT/'native_checks.json');assert len(checks)==37 and all(x['passed'] for x in checks)
quality=read(OUT/'observer_quality.json');assert quality['sample_count']==quality['written_samples']==1266 and not quality['failed'] and not quality['sample_overflow']
rows=[json.loads(x) for x in (OUT/'command_journal.ndjson').read_text().splitlines()];outcomes=[x for x in rows if x.get('phase')=='outcome'];assert len(outcomes)==3
assert [(x['command'],x['accepted']) for x in outcomes]==[('PREPARE',True),('START',True),('ABORT',False)]
abort=outcomes[-1];assert abort['reason']=='stale' and abort['resulting_state']=='RUNNING'
boundary=read(OUT/'boundary_running_exit_before.json');assert boundary['runtime_state']=='running' and boundary['timeline'] and boundary['logger_active'] and boundary['trials']==1
ui=read(OUT/'running_exit_return.json');assert 'Could not confirm stop. Please ask the operator.' in ui['dom']
batch=read(OUT/'running_exit_batch.json');assert batch['error'] is None and batch['elapsed_ms']<9000
assert read(OUT/'phase_final.json')=={'phase':'running_exit','trials':1,'confirmation_accepted':False}
for n in (1,2,3):assert read(OUT/f'action_{n}_result.json')['passed']
cpfile=E/'qa_cycle_18/post_abort_confirm_checkpoint_validated.json';assert sha(cpfile)=='3cdec03462611eda866f31d6c77856a66b85b88c1f13b6c5564d42e2c7f6626c';cp=q.load_checkpoint(cpfile);assert not q.validate_checkpoint(cp)
for row in cp['checks']:
 fp=row['fingerprint_facts'];assert q.fingerprint(ROOT,[x['path'] for x in fp['files']],fp['metadata'])['digest']==fp['digest']
 for n,h in row['evidence'].items():assert sha(ROOT/n if n.replace('\\','/').startswith('docs/') else E/'qa_cycle_17'/n)==h
assert o.facts()==read(H/'independent_admission.json')['runtime']
save('final_comparison.json',{'source':source,'static_pins':len(after['static_pins']),'helper_files':42,'offline_rows':12,'all_current_fingerprints_exact':True,'history_entries':total,'profile_before':before['profile'],'profile_after':after['profile'],'historical_unallowlisted_drift':'UNKNOWN','restoration_or_exclusion':False,'guard_and_cleanup':read(OUT/'supervisor_cleanup.json'),'owned_exit':read(OUT/'exit.json'),'no_listeners':True,'ephemeral_credentials_absent':True,'persistent_TLS_preserved':True,'source_edits':False})
failure={'id':'EXIT_STOP_UNCONFIRMED','observed_ui':ui['dom'],'ui_utc':ui['utc'],'critical_batch_error':None,'critical_batch_elapsed_ms':batch['elapsed_ms'],'critical_batch_actions':len([x for x in batch['events'] if 'action' in x]),'audit':{k:abort[k] for k in ('command','request_sequence','server_receive_utc_ns','accepted','resulting_state','reason')},'native_boundary':{k:boundary[k] for k in ('utc','runtime_state','preparation','time_s','logger_active','timeline','trials')},'classification':'FAIL_UNKNOWN_UNDERLYING_CAUSE','existing_evidence_only':True,'no_diagnosis_or_retry':True,'not_CloudXR_connection_only':True}
save('failure_receipt.json',failure)
prior=E/'qa_cycle_18_remaining_error_collection_v1/final_reconciliation.json';assert sha(prior)=='e1802e5aefd23c7b67c1521bedd18ad290701beeb31e4f9ed263410ceb7ac2fa';reconciliation=read(prior)
save('final_reconciliation.json',{'authority':'Original105+warning13 unchanged; current owner cycle18 failed-test-only scope','source_checkpoint_sha256':o.CHECKPOINT_SHA,'gate32':'aecfa479108f06da9f351492f2d6ce2dcc0d78919624b406c7519dd3c2bdbc1a','offline_checkpoint_sha256':sha(cpfile),'prior_reconciliation':{'path':str(prior.relative_to(ROOT)),'sha256':sha(prior)},'eligible_prior_scope':reconciliation['references'],'execution_delta':'Only constructor pose() and input/composition tests;51 other source54 unchanged. Native Meta/text/audio/desktop/protocol/audit/event-isolation/science remain claim-specific prior proofs. COMPLETE reentry/stoppedloss remain historical eligible scopes, not replayed. No invented three-generation gate.','current_PASS_subsets':['Default trusted TLS/package79/native17/same-service admission','First-generation Connected stream and actual BOTH decoded cockpit/highway','Current first-generation zero pose/counters and simulated Confirm focus5/-5','Accepted PREPARE and START in required no_warning setup','Strict natural owned cleanup/source/history/credentials'],'new_open':[failure['id']],'still_not_executed':['GEN2_CONFIRM_FOCUS after repaired initialization','Second ordinary Connect/Enter/ABORTED-state input in this attempt','Second accepted START exactly once/current-generation confirmation proof'],'overall_Task7':'FAIL','confidence':'Current provenance/cleanup scopedPASS; mandatory focused test blocked by rejected ABORT. Prior runningEXIT PASS does not erase this new contradictory current outcome.','no_research_or_fix_by_QA':True})
verdict={'verdict':'FAIL','classification':'UNKNOWN_UNDERLYING_CAUSE','first_failure':failure['id'],'focused_test':'NOT_EXECUTED_DEPENDENCY_BLOCKED','setup_trials':1,'accepted_START':1,'accepted_ABORT':0,'rejected_ABORT':1,'entries':1,'new_connection_restart_eligible':False,'new_runtime_authorized':False,'cleanup':'PASS_SCOPED','full_Task7_pass':False};save('verdict.json',verdict)
save('phase_checkpoint_final.json',{'task':'TASK-0032','cycle':18,'verdict':verdict,'source':source,'offline_checkpoint':str(cpfile.relative_to(ROOT)),'offline_checkpoint_sha256':sha(cpfile),'failure_receipt_sha256':sha(OUT/'failure_receipt.json'),'final_reconciliation_sha256':sha(OUT/'final_reconciliation.json'),'cleanup_exit':read(OUT/'exit.json'),'cleanup_guard':read(OUT/'supervisor_cleanup.json'),'prior_history_preserved':total,'next_action':'Root-scoped review of existing EXIT stop-confirmation/ABORT stale boundary only; no QA diagnosis/repair/relaunch authorized by this receipt.'})
(OUT/'report.md').write_text('''# Focused QA18 result: FAIL

The first no_warning setup trial reached Running, but running EXIT/Confirm produced “Could not confirm stop. Please ask the operator.” The frozen input batch returned no tooling error in3.286s with16 actions. The existing durable journal records PREPARE accepted, START accepted, ABORT rejected with reason `stale` and resulting_state `RUNNING` (request_sequence77). The already-admitted native snapshot after this boundary still had timeline/logger active at time6.355855s. No ABORT success, disposal, second generation, or repaired GEN2_CONFIRM_FOCUS success is claimed. Underlying cause remains UNKNOWN; no investigation, retry or additional test followed.

Actual first-generation Connected/native cockpit-highway pixels in BOTH views, simulated0/0 then Confirm5/-5, PREPARED/Ready and accepted first START are scoped positives. New second-generation confirmation and second accepted START are NOT_EXECUTED due to the failed setup. This is not a CloudXR connection-only restart case.

Owned Kit360 and parent27048 exited naturally0. All37 native admission/cleanup assertions passed;1266 samples were accepted and written, no overflow/failure. Strict identity guard and independent parent finalizers passed; HTTPS/listeners closed, matching C credentials and approved D copy absent, persistent TLS preserved. Profile653ad00... changed to8946ee47... with the same three absent safe settings; other historical drift UNKNOWN, no restoration/exclusion.

Source54 checkpoint2f2fc7f7.../static96/helper42/dependencies and4401 prior sealed entries preserved. Validated12-row offline provenance remains exact: fresh8input/24composition plus scoped59JS/493Python reuse and eligible other commands/helpers; no monolithic aggregate rerun claim. Prior native Meta/text/audio, warning, desktop/protocol, audit/isolation, COMPLETE reentry and stopped-loss facts retain only their established scope and are not replayed. Original renderer/container uncertainty and physical/audio proof limits remain in referenced reconciliation.

Proposed next boundary for Root review: examine only the already-captured EXIT request/fresh-state/ABORT stale rejection and stop-confirmation contract, then approve any demonstrated minimal correction and exact affected failed-test setup. No source repair or new runtime was performed. Owner's later request to fix this issue is routed by Root after this immutable seal. Overall Task7 remains FAIL; no Git operations or release claim.
''',encoding='utf-8')
save('sealed_hashes.json',{p.name:sha(p) for p in sorted(OUT.iterdir()) if p.is_file() and p.name!='sealed_hashes.json'})
print(json.dumps({'files':len(read(OUT/'sealed_hashes.json')),**{n:sha(OUT/n) for n in ('sealed_hashes.json','report.md','verdict.json','phase_checkpoint_final.json','final_comparison.json','final_reconciliation.json')}}))
