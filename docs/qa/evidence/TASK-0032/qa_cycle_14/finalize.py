import sys,json,datetime,copy
from pathlib import Path
sys.dont_write_bytecode=True
OUT=Path(__file__).resolve().parent;RUN=OUT/'browser_run';sys.path.insert(0,str(RUN))
from prepare import ROOT,old as o,q,sha
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def save(n,v):(OUT/n).write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8')
history=read(OUT/'history_before.json')
for name,r in history.items():
 base=OUT.parent/name;sn='operator_wait_sealed_hashes.json' if name in {'qa_cycle_4','qa_cycle_4_resume_20261008','qa_cycle_5','qa_iwer_resume_20261008','qa_cycle_13'} else 'sealed_hashes.json'
 assert sha(base/sn)==r['seal_sha256'];assert all(sha(base/p)==h for p,h in read(base/sn).items())
save('history_final.json',{'prior_files':sum(r['count'] for r in history.values()),'all_exact':True,'history':history})
for path,r in read(RUN/'prior_diagnostic_preservation.json').items():
 assert sha(ROOT/path)==r['sha256'] and all(sha(ROOT/p)==h for p,h in read(ROOT/path).items())
probe=OUT.parent/'implementation/repair_06';assert sha(probe/'stageb-evidence-seal.json')=='2d3c25313ac3de60fbcd29c1fb3db74f66ba787896d0434c91502fcd594163bd'
assert all(sha(probe/p)==r['sha256'] for p,r in read(probe/'stageb-evidence-seal.json')['files'].items())
source=o.snapshot();assert not source['mismatches'];save('source_final.json',source)
preserve=o.preservation();assert not preserve['failures'];save('preservation_final.json',preserve)
assert q.sha256_json(read(o.ANCHOR))==o.EXPECTED
checks=read(RUN/'native_checks.json');assert len(checks)==27 and all(r['passed'] for r in checks)
ex=read(RUN/'exit.json');clean=read(RUN/'final_owned_cleanup.json');cred=read(RUN/'credentials_cleanup.json')
assert ex['natural'] and ex['code']==0 and not clean['remaining_owned'] and not clean['relevant_listeners'] and not clean['actions']
assert cred['removed'] and cred['temporary_workspace_proof_absent'] and read(RUN/'https_shutdown.json')['returned']
assert read(RUN/'gui_shape_before_scene.json')==read(RUN/'gui_shape_after_disable.json')
logs=(RUN/'console.log').read_text(errors='replace');assert 'Traceback' not in logs and 'AttributeError' not in logs
save('native_log_review.json',{'sha256':sha(RUN/'console.log'),'actual_traceback_or_attribute_error':False,'bounded_matches':[{'line':i+1,'text':line} for i,line in enumerate(logs.splitlines()) if '[Error]' in line or 'Exception' in line or 'shutdown' in line or 'auto-exposure' in line]})
samples=[json.loads(x) for x in (RUN/'native_samples.ndjson').read_text().splitlines()];quality=read(RUN/'observer_quality.json');assert len(samples)==quality['sample_count']==quality['written_samples'] and not quality['failed'] and not quality['sample_overflow']
profile=read(RUN/'control_profile.json');assert profile['evidence_quality']=='usable' and profile['restored'] and not profile['active'] and not profile['cleanup_failed'] and profile['global_events_zero'] and profile['foreign_unchanged'] and profile['code_identity_valid']
assert profile['window_ms']>=30000 and profile['overhead_fraction']<=.05 and profile['maximum_handler_ms']<=50
save('monitoring_quality_summary.json',{k:v for k,v in profile.items() if k!='records'})
j=[json.loads(x) for x in (RUN/'command_journal.ndjson').read_text().splitlines()];assert len(j)==5
outcomes=[]
for i,command in ((1,'PREPARE'),(3,'START')):
 intent,outcome=j[i:i+2];assert intent['phase']=='intent' and outcome['phase']=='outcome' and intent['command']==outcome['command']==command and outcome['accepted'] is True and outcome['reason']=='none'
 assert all(intent[k]==outcome[k] for k in ('journal_id','audit_sequence','request_id','request_sequence','server_receive_monotonic_ns','server_receive_utc_ns'))
 outcomes.append({k:outcome[k] for k in ('command','accepted','resulting_state','reason','server_receive_utc_ns')})
save('authoritative_commands.json',{'matching_intent_outcome':True,'outcomes':outcomes,'no_RESET_ABORT':True,'sha256':sha(RUN/'command_journal.ndjson')})
complete=[r for r in samples if r['trial_state']=='COMPLETE'];assert complete and all(r['events_fired']==['diagnostic_early_tor','diagnostic_end'] and not r['automation_active'] and not r['logger_active'] for r in complete)
warning=[r for r in samples if r['warning_visible']];assert warning and all(r['hmi']['last_warning']['presented'] and r['hmi']['last_warning']['message_text_rendered'] and r['hmi']['last_warning']['message']=='TAKE OVER NOW' for r in warning)
capture=read(RUN/'browser/running.json');stamp=(RUN/'browser/running.jpg').stat().st_mtime
before=max((r for r in samples if r['utc']<=stamp),key=lambda r:r['utc']);after=min((r for r in samples if r['utc']>=stamp),key=lambda r:r['utc']);assert before['warning_visible'] and after['warning_visible']
failure={'assertion':'Native visual takeover warning must be visible in both streamed XR views','classification':'UNKNOWN','browser_observation_started_utc':capture['utc'],'screenshot_saved_utc':datetime.datetime.fromtimestamp(stamp,datetime.timezone.utc).isoformat(),'screenshot_sha256':sha(RUN/'browser/running.jpg'),'observed_image':'Native cockpit/highway and compact Running panels in BOTH views; TAKE OVER NOW warning not visible','native_before':before,'native_after':after,'first_visible_sample_utc':warning[0]['utc'],'last_visible_sample_utc':warning[-1]['utc'],'capture_interval_limit':'Observation call timestamp precedes screenshot save; exact screenshot acquisition/decoded frame presentation timestamp unavailable. No measured stream latency or root-cause claim.','pixel_observation':'Independent QA viewed exact saved running.jpg','gui_shape_admitted':read(RUN/'gui_shape_admitted.json'),'last_native_completion':complete[-1],'first_failure_stop':read(RUN/'stop_receipt.json')}
save('hmi_visibility_failure.json',failure)
science=read(RUN/'scientific_logs.json');assert len(science)==2 and all(sha(RUN/r['copy'])==r['sha256'] and sha(r['original'])==r['sha256'] for r in science)
save('trial_summary.json',{'complete_samples':len(complete),'final_time_s':complete[-1]['time_s'],'events':complete[-1]['events_fired'],'warning_first_sample':warning[0]['utc'],'warning_last_sample':warning[-1]['utc'],'native_warning_time_s':warning[0]['hmi']['last_warning']['time_s'],'automation_released':True,'logger_finalized':True,'archive_original_copy_exact':True,'archive_count':2,'native_sample_count':len(samples),'trial_count':1})
beforedep=read(RUN/'dependency_before_launch.json');afterdep=read(RUN/'dependency_after.json');save('runtime_final_comparison.json',{'drift':{p:{'before':h,'after':afterdep['files'].get(p)} for p,h in beforedep['files'].items() if afterdep['files'].get(p)!=h},'python_node_equal':beforedep['python_node']==afterdep['python_node'],'profile_exclusions':[]})
cp=q.load_checkpoint(OUT/'phase_checkpoint_admission.json')
for row in cp['checks']:
 if row['check_id'] in ('T32-javascript','T32-project','T32-usd','T32-unittest','T32-build'):
  row['fingerprint_digest']=row['fingerprint_facts']['digest'];row.pop('fingerprint',None);row['candidate']=source
meta={'runtime_before':beforedep,'runtime_after':afterdep,'helpers':read(RUN/'helper_freeze.json'),'recipe':read(RUN/'recipe_frozen.json'),'config_hashes':read(RUN/'private_config_fingerprints.json'),'launch':read(RUN/'launch.json'),'monitoring_quality':read(OUT/'monitoring_quality_summary.json'),'profile_exclusions':[]}
fp=q.fingerprint(ROOT,list(source['sha256'])+[str(p.relative_to(ROOT)).replace('\\','/') for p in RUN.glob('*.py')],meta)
common={'origin':{'task':'TASK-0032','cycle':14,'commit':'a5d47674615134e88d353cd743f41386b336b79d'},'candidate':source,'reference':None,'domains':['authority','task32_native','task32_browser'],'dependencies':list(meta),'fingerprint_facts':fp,'fingerprint_digest':fp['digest'],'dependency_facts':meta,'evidence':{str(p.relative_to(OUT)).replace('\\','/'):sha(p) for p in RUN.rglob('*') if p.is_file() and '__pycache__' not in p.parts}}
scopes={'T32-native_smoke':'27 native/helper/teardown checks natural0; not full baseline regression','T32-native_media_admission':'Healthy17 settings/currentstage/sameeditor service/cloudxr-webrtc/PIDowned49100/defaultTLS','T32-browser_connect':'Actual verifiedTLS Connect/catalog2','T32-browser_decoded_stereo_subset':'Actual native cockpit/highway BOTHviews +local panel, not HMI visibility PASS','T32-control_timing_quality':'30.022s localmonitor window1.78983percent/max1.024ms, cleanrelease; VM delivery overhead unmeasured','T32-native_teardown_subset':'Ten teardown checks/no actualexception/ownedresources clean/natural0','T32-simulated_head_pinch_selection':'Actual simulatedhead focus and pinch selects visualdemo','T32-browser_prepare_ui':'Ordinary polling renewed socket17:17:36; no persistent lostfeedback afterward/pendingPrepare; accepted PREPARE READY','T32-browser_start_completion_subset':'Explicit simulated START+confirmation, durableacceptedSTART, Running and naturalComplete, TOR3s/end11s/logsfinalized; streamedwarning failed'}
for cid,scope in scopes.items():
 row=next((r for r in cp['checks'] if r['check_id']==cid),None)
 if row is None:row={'check_id':cid};cp['checks'].append(row)
 row.update(copy.deepcopy(common),status='PASS_CURRENT',valid=True,invalidation_reason=None,scope=scope)
cp['checks'].append(dict(copy.deepcopy(common),check_id='T32-streamed_HMI_visibility',status='FAIL',valid=False,invalidation_reason='Native visible warning absent from saved stereo image during native warning interval; exact cause UNKNOWN',scope='No repeat or scientific change'))
cp.update(cycle=14,cumulative_cycle=14,state='COMPLETE_QA_CYCLE',verdict='FAIL',classification='UNKNOWN',first_failed_tier=3,overall_qa_complete=False,same_cycle_resume=False,automatic_retry=False)
assert not q.validate_checkpoint(cp);q.save_checkpoint(OUT/'phase_checkpoint_final.json',cp)
save('checkpoint_final_validation.json',{'errors':q.validate_checkpoint(cp),'sha256':sha(OUT/'phase_checkpoint_final.json')})
save('verdict.json',{'task':'TASK-0032','cycle':14,'verdict':'FAIL','classification':'UNKNOWN','first_failed_tier':3,'first_failed_assertion':failure['assertion'],'offline_fresh':5,'python_tests_fresh':507,'javascript_tests_fresh':53,'helper_tests_exact_reused':14,'native_checks_passed':27,'renewal_prepare_pass':True,'start_natural_completion_subset_pass':True,'streamed_HMI_visibility_pass':False,'native_natural_exit':0,'cleanup_complete':True,'source51_exact':True,'prior1559_exact':True,'remaining_required':'RESET/EXIT-ABORT/reconnect/loss, separate actual installedMeta, remainingnative/security/edge/confidence NOT_EXECUTED','proposal':'Read-only investigate native warning-window ownership, GUI projection and CloudXR frame path without modifying warning/science. Establish supported render contract before proposing narrow repair; no rerun authorized.'})
