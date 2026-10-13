"""Finalize existing zero-trial evidence only. No runtime actions or diagnosis."""
from pathlib import Path
import sys,json,hashlib,copy,shutil
sys.dont_write_bytecode=True
OUT=Path(__file__).resolve().parent;E=OUT.parent;ROOT=E.parents[3];H=E/'qa_cycle_18/reentry_diagnostic_v2'
sys.path.insert(0,str(H));import source_expectations_diag as o
from tools.qa import qa_harness as q
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(name,v):(OUT/name).write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8')
source=o.snapshot();assert not source['mismatches']
pres=o.preservation();assert not pres['failures'];save('preservation_final.json',pres)
history=[];count=0
for seal in sorted(E.rglob('*sealed_hashes.json')):
 if seal.parent==OUT:continue
 entries=read(seal)
 for p,h in entries.items():
  path=ROOT/p if p.replace('\\','/').startswith('docs/qa/evidence/') else seal.parent/p
  assert sha(path)==h,str(path)
 count+=len(entries);history.append({'path':str(seal.relative_to(ROOT)),'sha256':sha(seal),'count':len(entries)})
assert count==3971;save('history_final.json',{'files_verified':count,'seals':history,'mismatches':[]})
before=read(OUT/'dependency_before.json');after=read(OUT/'dependency_after.json')
assert before['static_pins']==after['static_pins'] and before['source']==after['source']==source
for name,expected in [('exit.json',{'code':0,'natural':True})]:assert read(OUT/name)==expected
assert read(OUT/'supervisor_cleanup.json')['passed'] and not read(OUT/'listeners_after.json')
assert read(OUT/'credentials_cleanup.json')['all_absent']
assert not Path('D:/ov/LLM-PDA-Simulator/logs/xr-task7-private-enrollment/enrollment-proof.txt').exists()
checks=read(OUT/'native_checks.json');assert len(checks)==34 and all(r['passed'] for r in checks)
quality=read(OUT/'observer_quality.json');assert quality['sample_count']==quality['written_samples']==1419 and not quality['failed'] and not quality['sample_overflow']
assert not any(p['ProcessId'] in {18004,29556} for p in read(OUT/'processes_after.json'))
journals=[OUT/('journal_'+n+'_before.ndjson') for n in ('connected','complete_exit','reconnected')]
assert len({sha(p) for p in journals})==1
boundaries={n:read(OUT/('boundary_'+n+'_before.json')) for n in ('connected','complete_exit','reconnected')}
for b in boundaries.values():assert b['runtime_state']=='empty' and b['event_sequence']==0 and b['time_s']==0 and not b['events_fired'] and not b['timeline'] and not b['logger_active'] and b['trials']==0
console=read(OUT/'console_enter2.json');records=[r for r in console['records'] if r['record'].get('stage')=='sdk_create_session' or r['record'].get('kind')=='sdk_factory']
assert len(records)==2 and records[1]['record']=={'kind':'sdk_factory','error_code':'RENDERER_INIT'}
assert records[0]['record']=={'stage':'sdk_create_session','error_name':'Error','session_created':True,'sdk_factory_present':True,'cleanup_error_name':None}
grant=read(OUT/'private_config_fingerprints.json')['expires_at']
save('outcome.json',{'verdict':'FAIL','classification':'UNKNOWN','known_boundary':'sdk_create_session / RENDERER_INIT','underlying_renderer_cause':'UNKNOWN','safe_records':records,'grant_expiry_epoch':grant,'failure_epoch':1791687875.806,'grant_remaining_s_at_failure':grant-1791687875.806,'connects':2,'xr_entry_attempts':2,'local_EMPTY_exit':1,'trials':0,'generation1_decoded_both':True,'generation2_decoded':False,'keyboard_visible_EXIT_confirm':True,'earlier_locator_clicks_effect':'NONE_OBSERVED','mouse_action_labels_not_success_evidence':True,'zero_world_mutations':True,'journal_sha256':sha(journals[0]),'natural_kit_exit':0,'supervisor_tool_exit':0,'strict_identity_guard_passed':True,'native_checks':34,'written_samples':1419,'later_screenshot_feedback':'Connection lost. Demo may still be running.','later_feedback_cause':'NOT_DIAGNOSED','native_meta_replayed':False,'ABORTED_COMPLETE_repair_proof':False,'full_Task7_pass':False})
image_source=Path('C:/Users/Dhru/AppData/Local/Temp/codex-clipboard-3ac3ac65-1679-46e0-819c-c2b08f5daa19.png')
shutil.copyfile(image_source,OUT/'owner_supplied_kit_view.png')
save('owner_image_provenance.json',{'source':str(image_source),'source_sha256':sha(image_source),'copy_sha256':sha(OUT/'owner_supplied_kit_view.png'),'capture_time':'UNKNOWN_NOT_SUPPLIED','observed':'Kit viewport labeled DriverCamera, stereo highway, cockpit not visible; stage tree includes xr and usual World roots','relation_to_run_frame':'UNKNOWN','recorded_camera_transform':'NOT_RECORDED','source_USD_sha256':after['static_pins']['scenes/highway_v4_physics.usda'],'source_USD_unchanged':True,'existing_public_cleanup':'Before disable healthy pose_validation/scene_admitted; after disable owner released and runtime system; XR inactive and stage closed','camera_or_compositor_cause':'UNKNOWN; no new runtime/diagnosis performed'})
save('final_comparison.json',{'source':source,'static_pins_unchanged':True,'static_count':len(after['static_pins']),'profile_before':before['profile'],'profile_after':after['profile'],'safe_settings_equal':before['profile']['settings']==after['profile']['settings'],'other_profile_drift':'UNKNOWN','parent_process_exit':0,'owned_listeners_absent':True,'D_proof_absent':True,'all_ephemeral_C_credentials_absent':True,'persistent_TLS_untouched':True})
cp_path=E/'qa_cycle_18/reentry_diagnostic_v2_impact_correction/phase_checkpoint_offline_corrected.json';cp=q.load_checkpoint(cp_path)
cp.update(verdict='FAIL',overall_Task7_pass=False,first_failed_tier=3,classification='UNKNOWN',runtime='COMPLETE_WITH_KNOWN_REENTRY_FAILURE',source_checkpoint_sha256=o.CHECKPOINT_SHA,prior_offline_checkpoint={'path':str(cp_path.relative_to(ROOT)),'sha256':sha(cp_path)},remaining=['Second decoded generation/re-entry unresolved','ABORTED/COMPLETE-specific repaired re-entry not proved','Repeated generations/final profile loss and full confidence unresolved'])
for ident,status,ev,scope in [
 ('T32-current-native-setup-cleanup','PASS_CURRENT',['native_checks.json','exit.json','supervisor_cleanup.json','observer_quality.json'],'Package79, native34 including exact owned cleanup; no separate Meta trial'),
 ('T32-current-first-IWER-view','PASS_CURRENT',['generation1.jpg','boundary_connected_before.json','console_generation1_decoded.json'],'Actual BOTH cockpit/highway views; simulated input, no physical headset claim'),
 ('T32-current-EMPTY-local-exit','PASS_CURRENT',['exit_confirmation.json','exit1_settled.json','boundary_complete_exit_before.json','journal_connected_before.ndjson','journal_complete_exit_before.ndjson'],'Ordinary visible keyboard EXIT/Confirm; stopped disposal, zero journal/world mutation'),
 ('T32-current-EMPTY-reentry','FAIL',['enter2.json','console_enter2.json','generation2_unavailable.jpg','outcome.json'],'Second control Connect succeeds; SDK renderer creation fails; underlying cause UNKNOWN')]:
  cp['checks'].append({'check_id':ident,'status':status,'origin':{'task':'TASK-0032','cycle':17,'commit':'a5d47674615134e88d353cd743f41386b336b79d'},'candidate':source,'reference':None,'domains':['current_reentry_diagnostic'],'dependencies':['current_source','current_profile','frozen_recipe'],'valid':status=='PASS_CURRENT','invalidation_reason':None if status=='PASS_CURRENT' else 'Known second entry failure','scope':scope,'evidence':{str((OUT/n).relative_to(ROOT)):sha(OUT/n) for n in ev}})
q.save_checkpoint(OUT/'phase_checkpoint_final.json',cp)
save('verdict.json',{'verdict':'FAIL','classification':'UNKNOWN','first_failed_tier':3,'boundary':'second EMPTY XR entry: sdk_create_session, sdk_factory RENDERER_INIT','production_cause':'UNKNOWN','trial_count':0,'cleanup':'PASS','native_natural_exit':0,'parent_exit':0,'regular_cycle':17,'full_Task7_pass':False})
(OUT/'report.md').write_text('''# FAIL — known XR re-entry, SDK renderer initialization boundary

The first authenticated IWER generation displayed actual native cockpit/highway in BOTH views. The service remained EMPTY/NOT_PREPARED, event0/time0/no events/logger inactive/timeline stopped. Ordinary visible keyboard EXIT/Confirm reached Demo stopped and disposed input controls; earlier locator mouse actions had no observed effect and are not success evidence. All three boundary journal copies are byte-identical. Zero trials or world commands occurred.

Second control Connect succeeded. Second EnterXR showed XR unavailable. At 2026-10-11T03:04:35.806Z the exact preserved legacy record is sdk_create_session / Error / session_created=true / sdk_factory_present=true / cleanup_error_name=null; the separate approved fixed record is sdk_factory / RENDERER_INIT. About543 grant seconds remained. This identifies the bundled renderer-init wrapper, not the underlying WebGL reason. Later pre-pagehide screenshot showed Connection lost; no separate cause was investigated. No retry, second decoded view, ABORTED/COMPLETE-state proof or behavioral repair claim.

Cleanup PASS: Kit18004 natural0, parent26972 exit0,34 native assertions,1419/1419 written samples/no overflow or failure. Full NDJSON retained although bounded JSON ring tail was overwritten. Media/view/gateway/claim released, XR inactive, source stage closed; strict identity guard and all parent finalizers passed. Owned listeners/resources absent, matching C credentials removed and D proof absent; persistent TLS/owner processes preserved.

Source54 and89 static pins unchanged across the run. All3971 prior sealed entries, original frozen helpers/corrected metadata, and protected baseline/accepted evidence remain exact. Profile raw712ef701... changed to98c96ab5...; three safe settings unchanged, other drift UNKNOWN. Fresh offline57JS/24composition/517Python/9console/3cleanup plus four scoped reused rows remain in the checkpoint; no tests replayed here.

Owner-supplied Kit image is preserved separately with original hash: DriverCamera stereo highway without cockpit, capture time UNKNOWN. First browser generation showed cockpit; existing cleanup records prove owned media release/runtime restore, not the camera state at the owner screenshot. Saved source USD bytes are unchanged. Exact camera/compositor explanation is UNKNOWN, not inferred from pixels or namespace presence.

Proposed next step for Root review: narrowly resolve the public SDK/WebGL renderer-init contract from this fixed diagnostic; no speculative production patch or new runtime was executed. Full Task7 PASS remains blocked by unresolved re-entry and remaining required generation/loss/confidence facts. Prior native Meta evidence remains scoped and unreplayed.
''',encoding='utf-8')
save('sealed_hashes.json',{str(p.relative_to(OUT)):sha(p) for p in sorted(OUT.rglob('*')) if p.is_file() and '__pycache__' not in p.parts and p.name!='sealed_hashes.json'})
print(json.dumps({'files':len(read(OUT/'sealed_hashes.json')),**{n:sha(OUT/n) for n in ('sealed_hashes.json','report.md','verdict.json','phase_checkpoint_final.json')}}))
