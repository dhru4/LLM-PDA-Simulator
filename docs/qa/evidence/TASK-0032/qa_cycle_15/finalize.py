import sys,json,copy,datetime
from pathlib import Path
sys.dont_write_bytecode=True
OUT=Path(__file__).resolve().parent; RUN=OUT/'browser_run';sys.path.insert(0,str(RUN))
from prepare import ROOT,old as o,q,sha
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def save(n,v):(OUT/n).write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8')
history=read(OUT/'history_before.json')
for name,r in history.items():
 base=OUT.parent/name;sn='operator_wait_sealed_hashes.json' if name in {'qa_cycle_4','qa_cycle_4_resume_20261008','qa_cycle_5','qa_iwer_resume_20261008','qa_cycle_13'} else 'sealed_hashes.json'
 assert sha(base/sn)==r['seal_sha256'] and all(sha(base/p)==h for p,h in read(base/sn).items())
save('history_final.json',{'prior_files':sum(r['count'] for r in history.values()),'all_exact':True,'history':history})
source=o.snapshot();assert not source['mismatches'];save('source_final.json',source)
preserve=o.preservation();assert not preserve['failures'];save('preservation_final.json',preserve)
assert q.sha256_json(read(o.ANCHOR))=='5ba451b66c3a12edc94310dfafd8e1762fdef9147c81763c88b83a66d52c783a'
cap=read(OUT/'captures/capture-01.json');assert not (OUT/'captures/capture-01.jpg').exists()
save('capture_redaction_removal.json',{'path':'captures/capture-01.jpg','sha256_before_removal':cap['sha256'],'removed':True,'archive_copy_created':False,'reason':'Unexpected foreground Codex pixels incidentally included enrollment proof preview; deleted only new unsealed image, no contents transcribed. Capture metadata preserved.','root_authorized_removal':True,'persistent_TLS_unchanged':True})
checks=read(RUN/'native_checks.json');quality=read(RUN/'observer_quality.json');profile=read(RUN/'control_profile.json')
samples=[json.loads(x) for x in (RUN/'native_samples.ndjson').read_text().splitlines()]
assert len(samples)==quality['sample_count']==quality['written_samples']==1059
assert not quality['sample_overflow'] and quality['failed']
assert not any(r['trial_state'] in ('RUNNING','COMPLETE') or r['warning_visible'] for r in samples)
assert profile['evidence_quality']=='usable' and profile['restored'] and not profile['active'] and not profile['cleanup_failed']
assert profile['window_ms']>=30000 and profile['overhead_fraction']<=.05 and profile['maximum_handler_ms']<=50
save('monitoring_quality_summary.json',{k:v for k,v in profile.items() if k!='records'})
j=[json.loads(x) for x in (RUN/'command_journal.ndjson').read_text().splitlines()]
commands=[r for r in j if r.get('phase')=='outcome'];assert len(commands)==1 and commands[0]['command']=='PREPARE' and commands[0]['accepted'] and commands[0]['resulting_state']=='READY'
save('authoritative_commands.json',{'outcomes':[{k:r[k] for k in ('command','accepted','resulting_state','reason','server_receive_utc_ns')} for r in commands],'journal_sha256':sha(RUN/'command_journal.ndjson'),'START_count':0,'trial_count':0,'warning_samples':0,'sample_count':len(samples),'observer_failed':True,'sample_overflow':False,'ring_overwritten':True,'ring_overwrite_cause_not_inferred':True})
ex=read(RUN/'exit.json');clean=read(RUN/'final_owned_cleanup.json');cred=read(RUN/'credentials_cleanup.json')
assert ex['natural'] and ex['code']==1 and not clean['remaining_owned'] and not clean['relevant_listeners'] and not clean['actions']
assert cred['removed'] and cred['temporary_workspace_proof_absent'] and read(RUN/'https_shutdown.json')['returned']
assert read(RUN/'gui_shape_before_scene.json')==read(RUN/'gui_shape_after_disable.json')
failed=[r for r in checks if not r['passed']];assert len(failed)==1 and failed[0]['name']=='observer_evidence_quality'
logs=(RUN/'console.log').read_text(errors='replace')
save('native_log_review.json',{'sha256':sha(RUN/'console.log'),'actual_traceback': 'Traceback' in logs,'actual_attribute_error':'AttributeError' in logs,'tail':logs.splitlines()[-6:],'failure_origin':'Observer failure flag is not accompanied by a recorded exact exception. Do not infer ring overwrite caused failure.'})
save('cleanup_summary.json',{'native_checks_passed':sum(r['passed'] for r in checks),'native_checks_failed':failed,'natural_exit':ex,'full_native_smoke_pass':False,'owned_resources_clean':True,'https_shutdown':True,'no_kills':True,'settings_restored':True,'credentials_removed':True,'no_participant_data_created':read(RUN/'scientific_logs.json')==[]})
before=read(RUN/'dependency_before_launch.json');after=read(RUN/'dependency_after.json')
save('runtime_final_comparison.json',{'drift':{p:{'before':h,'after':after['files'].get(p)} for p,h in before['files'].items() if after['files'].get(p)!=h},'python_node_equal':before['python_node']==after['python_node'],'profile_exclusions':[]})
failure={'first_failed_tier':3,'classification':'UNKNOWN','assertion':'Qualification native screenshot must show the verified owned Kit window and readable warning presentation surface before START','binding':read(OUT/'capture_binding.json'),'capture_receipt':cap,'observed_pixels':'Foreground Codex UI, not the requested Kit application. Possible occlusion/capture targeting issue; exact mechanism unknown. No warning conclusion.','sensitive_image_removed':True,'qualification_native_images':1,'qualification_browser_images':0,'complete_qualification_pairs':0,'additional_setup_browser_images':1,'total_image_calls':2,'cadence':'Native API duration3.2011098s; no native/browser pair or cross-tool cadence qualified. No four-second warning coverage claim.','trial_STARTED':False,'capture_deadline_started':False,'secondary':'observer_evidence_quality false during cleanup; natural exit1; exact underlying helper exception unrecorded','next_step':'Root review supported targeted-window capture/occlusion behavior and safe preview closure before proposing another acquisition; inspect observer finish flag separately. No runtime retry or implementation by QA.'}
save('qualification_failure.json',failure)
cp=q.load_checkpoint(OUT/'phase_checkpoint_admission.json')
meta={'runtime_before':before,'runtime_after':after,'helpers':read(RUN/'helper_freeze.json'),'recipe':read(OUT/'recipe_frozen.json'),'config_fingerprints':read(RUN/'private_config_fingerprints.json'),'launch':read(RUN/'launch.json'),'capture_metadata':cap,'monitoring_quality':read(OUT/'monitoring_quality_summary.json'),'profile_exclusions':[]}
fp=q.fingerprint(ROOT,list(source['sha256'])+[str(p.relative_to(ROOT)).replace('\\','/') for p in RUN.glob('*.py')],meta)
common={'origin':{'task':'TASK-0032','cycle':15,'commit':'a5d47674615134e88d353cd743f41386b336b79d'},'candidate':source,'reference':None,'domains':['authority','task32_native','task32_browser'],'dependencies':list(meta),'fingerprint_facts':fp,'fingerprint_digest':fp['digest'],'dependency_facts':meta,'evidence':{str(p.relative_to(OUT)).replace('\\','/'):sha(p) for p in RUN.rglob('*') if p.is_file() and '__pycache__' not in p.parts}}
scopes={'T32-native_media_admission':'Healthy17/currentstage/sameeditorservice/cloudxr-webrtc/PIDowned49100/defaultTLS; teardown observer failed separately','T32-browser_connect':'Actual authenticated Connect/catalog2','T32-browser_decoded_stereo_subset':'QA observed native cockpit/highway in BOTH decoded IWER views, tool image only; no warning visibility result','T32-control_timing_quality':'30.006s clean localmonitor1.5455percent/max1.3653ms; not full observer quality','T32-simulated_head_pinch_selection':'Ordinary simulated focus/pinch selected visual diagnostic','T32-browser_prepare_ui':'Ordinary Prepare/pinch, actual Ready plus durable accepted PREPARE; no trial'}
for cid,scope in scopes.items():
 row=next((r for r in cp['checks'] if r['check_id']==cid),None)
 if row is None:row={'check_id':cid};cp['checks'].append(row)
 row.update(copy.deepcopy(common),status='PASS_CURRENT',valid=True,invalidation_reason=None,scope=scope)
for cid,reason in [('T32-warning_capture_qualification','Native capture pixels do not show requested Kit; no START'),('T32-native_observer_quality','Observer finish failed; natural exit1; fullnativePASS prohibited')]:
 cp['checks'].append(dict(copy.deepcopy(common),check_id=cid,status='FAIL',valid=False,invalidation_reason=reason))
cp.update(cycle=15,cumulative_cycle=15,state='COMPLETE_FOCUSED_ACQUISITION',verdict='FAIL',classification='UNKNOWN',first_failed_tier=3,overall_qa_complete=False,same_cycle_resume=False,automatic_retry=False)
assert not q.validate_checkpoint(cp);q.save_checkpoint(OUT/'phase_checkpoint_final.json',cp)
save('checkpoint_final_validation.json',{'errors':q.validate_checkpoint(cp),'sha256':sha(OUT/'phase_checkpoint_final.json')})
save('verdict.json',{'task':'TASK-0032','cycle':15,'scope':'Owner warning-only acquisition; not whole Task7 acceptance','verdict':'FAIL','classification':'UNKNOWN','first_failed_tier':3,'first_failed_assertion':failure['assertion'],'offline_PASS_REUSED':5,'helper_tests_PASS_REUSED':14,'native_admission_subset':True,'control_media_setup_subset':True,'qualification_complete_pairs':0,'START_count':0,'warning_trial_executed':False,'native_exit_code':1,'observer_quality_failed':True,'resource_cleanup_complete':True,'source51_exact':True,'prior1681_exact':True,'overall_Task7_PASS':False,'remaining':'Warning acquisition/visibility and original unfinished Task7 gates NOT_EXECUTED; no source repair or further runtime authorized by QA'})
print('Final checks/checkpoint/verdict written; source51/prior1681 preserved. FAIL UNKNOWN, no START; cleanup complete, natural exit1 observer-quality failure.')
