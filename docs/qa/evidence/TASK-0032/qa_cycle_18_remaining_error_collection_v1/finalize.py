from pathlib import Path
import sys,json,hashlib,copy,datetime
sys.dont_write_bytecode=True
OUT=Path(__file__).resolve().parent;E=OUT.parent;ROOT=E.parents[3];H=E/'qa_cycle_18/remaining_error_collection_v1'
sys.path.insert(0,str(H));sys.path.insert(0,str(ROOT));import source_expectations_restore as o
from tools.qa import qa_harness as q
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(n,v):(OUT/n).write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8')
assert not (OUT/'sealed_hashes.json').exists()
source=o.snapshot();assert not source['mismatches']
pres=o.preservation();assert not pres['failures'];save('preservation_final.json',pres)
history=[];count=0
for seal in sorted(E.rglob('*sealed_hashes.json')):
 if seal.parent==OUT:continue
 entries=read(seal)
 for p,h in entries.items():assert sha(ROOT/p if p.replace('\\','/').startswith('docs/qa/evidence/') else seal.parent/p)==h
 count+=len(entries);history.append({'path':str(seal.relative_to(ROOT)),'sha256':sha(seal),'files':len(entries)})
assert count==4262;save('history_final.json',{'files_verified':count,'seals':history,'mismatches':[]})
assert sha(H/'freeze.json')=='b93d1c92f267f754a02525e2dd04115a5bbb0a6c62ad25b8c8abba1dff7e5321'
assert all(sha(H/n)==h for n,h in read(H/'freeze.json')['files'].items())
before=read(OUT/'dependency_before.json');after=read(OUT/'dependency_after.json')
assert before['static_pins']==after['static_pins'] and before['source']==after['source']==source
assert read(OUT/'exit.json')=={'code':0,'natural':True}
assert read(OUT/'supervisor_cleanup.json')['passed'] and not read(OUT/'listeners_after.json')
assert read(OUT/'credentials_cleanup.json')['all_absent']
assert not (ROOT/'logs/xr-task7-private-enrollment/enrollment-proof.txt').exists()
checks=read(OUT/'native_checks.json');assert all(v['passed'] for v in checks)
quality=read(OUT/'observer_quality.json');assert not quality['failed'] and not quality['sample_overflow'] and quality['sample_count']==quality['written_samples']==1298
rows=[json.loads(x) for x in (OUT/'command_journal.ndjson').read_text().splitlines()]
outcomes=[x for x in rows if x.get('phase')=='outcome'];counts={cmd:sum(x['command']==cmd and x['accepted'] is True for x in outcomes) for cmd in ('PREPARE','START','ABORT','RESET')}
assert counts=={'PREPARE':1,'START':1,'ABORT':0,'RESET':0}
phase=read(OUT/'phase_final.json');assert phase['phase']=='loss' and phase['trials']==1 and phase['loss_used']
for i in range(1,8):assert read(OUT/f'action_{i}_result.json')['passed']
complete=read(OUT/'boundary_completed_before.json');assert complete['trials']==1 and not complete['timeline'] and not complete['logger_active']
keys=('runtime_state','event_sequence','closed','preparation','time_s','events_fired','hmi','logger_active','timeline','trials')
state={k:complete[k] for k in keys};journal=sha(OUT/'journal_completed_before.ndjson')
for label in ('complete_exit_before','acceptance_before','media_loss_before','media_loss_after','final_connected_before','complete_reentry_final_before'):
 b=read(OUT/('boundary_'+label+'.json'));assert {k:b[k] for k in keys}==state
 assert sha(OUT/('journal_'+label+'.ndjson'))==journal
native=read(OUT/'native_current.json');assert native['trial_state']=='COMPLETE' and not native['logger_active'] and not native['xr_enabled'] and not native['xr_display']
records=read(OUT/'console_loss_observed.json')['records'];streams=[x for x in records if x['record'].get('event')=='stream_started']
assert len(streams)==2 and all(x['record']['sdk_state']=='Connected' and x['record']['stream_started'] for x in streams) and len({x['timestamp'] for x in streams})==2
loss=[x for x in records if x['record'].get('event') in ('view_loss','loss_cleanup')]
assert len(loss)==2 and loss[1]['record']['cleanup']=='complete' and loss[1]['record']['cleanup_error_name'] is None
dom=read(OUT/'loss_observed.json')['dom'];assert 'XR view lost. Demo may still be running.' in dom and 'button "Pinch press"' not in dom and 'button "Look left"' not in dom
def epoch(value):return datetime.datetime.fromisoformat(value.replace('Z','+00:00')).timestamp()
loss_delay=epoch(read(OUT/'loss_observed.json')['utc'])-read(OUT/'boundary_media_loss_before.json')['utc'];assert 0<=loss_delay<=30
cpfile=E/'qa_cycle_18/deleted_program_reentry_resume1_v1/phase_checkpoint_offline_resume.json';cp=q.load_checkpoint(cpfile)
for row in cp['checks']:
 fp=row['fingerprint_facts'];assert q.fingerprint(ROOT,[f['path'] for f in fp['files']],fp['metadata'])['digest']==fp['digest']
 for n,h in row['evidence'].items():assert sha(ROOT/n if n.replace('\\','/').startswith('docs/') else E/'qa_cycle_17'/n)==h
save('final_comparison.json',{'source':source,'static_count':len(after['static_pins']),'static_pins_unchanged':True,'helper_files':len(read(H/'freeze.json')['files']),'profile_before':before['profile'],'profile_after':after['profile'],'safe_settings_equal':before['profile']['settings']==after['profile']['settings'],'other_profile_drift':'UNKNOWN','native_pid':30336,'parent_pid':21280,'native_natural_exit':0,'parent_exit':0,'listeners_empty':True,'C_credentials_absent':True,'D_proof_absent':True,'persistent_TLS_untouched':True,'native_checks_passed':len(checks),'observer_quality':quality})
save('outcome.json',{'scoped_remaining_collection':'PASS','overall_verdict':'FAIL','overall_classification':'UNKNOWN','open_error':'Prior GEN2_CONFIRM_FOCUS remains OPEN_UNKNOWN; not retested or waived','natural_COMPLETE':True,'complete_state_reentry_both_decoded':True,'actual_streams':streams,'accepted_commands':counts,'trials':1,'Connect':2,'EnterXR':2,'EXIT':1,'completed_state':state,'completed_journal_sha256':journal,'profile_loss':{'one_public_disable':True,'native_inactive':True,'browser_loss_observed_within_s':loss_delay,'input_controls_removed':True,'diagnostics':loss,'cause_scope':'intentionally requested stopped native-profile disable, not network/headset failure','recovery':'NOT_EXECUTED_NOT_REQUIRED_IN_THIS_SCOPE'},'input_provenance':{'catalog_prepare_start_modal_exit_modal':'ordinary visible DOM keyboard prerequisite','START_confirm':'acquired simulated focus confirm5/-5 then pinch1/1','completed_EXIT_confirm':'acquired simulated focus confirm5/-5 then pinch2/2','initial_pose_locator_clicks':'no pose change; same visible controls keyboard activation then worked; not product cause attribution','DOM_confirmation_fallback':'NOT_USED','post_reentry_confirmation':'NOT_RETESTED; prior OPEN failure preserved'},'no_research_or_repair':True,'no_retry_or_extra_trial':True,'full_Task7_pass':False})
base=read(E/'qa_cycle_17/final_reconciliation_B1_pending/mapping.json')
refs={}
for key in ('warning','renewal','meta','container','N1','N2A','PRE','POST'):
 ref=base['references'][key];assert sha(ROOT/ref['path'])==ref['sha256'];refs[key]=ref
refs.update({'prior_current_repaired_checkpoint':{'path':'docs/qa/evidence/TASK-0032/qa_cycle_18_deleted_program_reentry_v1_resume1/phase_checkpoint_final.json','sha256':'07437c3a9f740b26ebeb76f52c61fc6a46af672bdd6237bdc78a98f1e3a29385'},'older_B1_confirmation_cancellation':{'path':'docs/qa/evidence/TASK-0032/qa_cycle_17_browser_residual_v1_resume2/final_reconciliation.json','sha256':sha(E/'qa_cycle_17_browser_residual_v1_resume2/final_reconciliation.json')},'current_offline':{'path':str(cpfile.relative_to(ROOT)),'sha256':sha(cpfile)},'current_reuse':{'path':str((H/'reuse.json').relative_to(ROOT)),'sha256':sha(H/'reuse.json')}})
save('final_reconciliation.json',{'authority':'Original frozen105+warning13/qa_scope_r1 and explicit owner limits; planning labels add no obligations','anchors':{'original':'5ba451b66c3a12edc94310dfafd8e1762fdef9147c81763c88b83a66d52c783a','warning':'62563f71765e1433688ecac19ad1194f1518b3636ceafe7be2ea860514f9ae18'},'source_checkpoint':o.CHECKPOINT_SHA,'gate30':'aca5717cb613cd867038531d9cb2bda4672d36fe9e4984f886aaf30717462569','references':refs,'proof_union':[{'scope':'Current63JS/24composition/517Python/four commands/helpers','status':'PASS_REUSED_EXACT','limit':'offline proofs only, all9 dependency projections/evidence exact'},{'scope':'Warning BOTH decoded full text/expiry/reset; native Meta identified Left-eye text/clear and original winsound playback initiation','status':'SCOPED_PRIOR_POSITIVES_RETAINED','limit':'No right-eye/audio endpoint/loudness/physical headset claim; original native renderer guard UNKNOWN and owner empty-container decision preserved'},{'scope':'Desktop/v1-v4/three-update reset, live sentinel/stage retirement/managed ownership, pre/post audit quarantine','status':'PASS_REUSED_SCOPED','limit':'Unchanged native/service/host/protocol source; diagnostic JS/panel delta does not alter these claim-specific execution paths; no fresh native replay'},{'scope':'Ordinary renewal and prior held-hand/blur cancellation/confirmation Cancel/control-session invalidation','status':'PASS_REUSED_SCOPED','limit':'Original source/dependency mapping retained; no invented physical network/READY-only/new input success'},{'scope':'Current repaired running EXIT oneABORT and ABORTED decoded second generation','status':'PASS_PREVIOUS_CURRENT_SOURCE','limit':'Exact prior123 seal; no repeat this session'},{'scope':'Natural COMPLETE/local EXIT zeroABORT/exact completed state+journal and actual decoded COMPLETE second generation','status':'PASS_CURRENT','limit':'One trial, two entries; not a single-session three-generation count claim'},{'scope':'Stopped public profile loss nativeinactive/browser feedback/input removal/no mutation and cleanup','status':'PASS_CURRENT','limit':'Public native-profile disable only, no native-profile recovery or physical device/network claim'},{'scope':'Post-reentry confirmation focus/pinch','status':'OPEN_UNKNOWN_FAIL','limit':'Prior gen2 focusnull/pinch1/1/noactivation remains; this session did not repeat it'},{'scope':'Final security/provenance/resource reconciliation','status':'SCOPED_PASS_OVERALL_FAIL','limit':'All current source/static/helper/protected/history and closure verified; fullTask7 acceptance blocked by mandatory unresolved input issue'}],'remaining_actual_error_set':[{'id':'GEN2_CONFIRM_FOCUS','status':'OPEN_UNKNOWN','evidence_root':'qa_cycle_18_deleted_program_reentry_v1_resume1','no_cause_inferred':True}],'new_independent_product_errors_observed':[],'unexecuted_limits':['Single shared-session three consecutive media generations not executed; ABORTED and COMPLETE transitions observed in separate admitted sessions','Post-reentry confirmation acquisition not re-tested','No physical headset/native Meta participant UI or audio-output audibility claims'],'full_Task7_pass':False,'research_action':'Batch review after this sealed collection, Orchestrator owned; no QA source changes/investigation'})
cp.update(verdict='FAIL',classification='UNKNOWN',first_failed_tier=3,runtime='REMAINING_COLLECTION_SCOPED_PASS_PRIOR_INPUT_FAILURE_OPEN',overall_Task7_pass=False,source_checkpoint_sha256=o.CHECKPOINT_SHA,remaining=['GEN2_CONFIRM_FOCUS OPEN_UNKNOWN; joint Root Research routing after collection'],prior_offline_checkpoint={'path':str(cpfile.relative_to(ROOT)),'sha256':sha(cpfile)})
for ident,names,scope in [
 ('T32-COMPLETE-reentry-current',['natural_complete_ui.json','boundary_completed_before.json','completed_exit_settled.json','action_4_result.json','action_5_result.json','generation2.jpg','console_decoded2.json'],'Actual settled COMPLETE/count1/acceptedSTART1/ABORT0, local EXIT and exact state/journal invariance, second Connected/new stream/BOTH native decoded views'),
 ('T32-stopped-profile-loss-current',['action_6_result.json','boundary_media_loss_before.json','boundary_media_loss_after.json','loss_observed.json','loss_view.jpg','console_loss_observed.json','boundary_final_connected_before.json'],'Once public disable, actual nativeinactive/browserloss/input disposal within30s, no world/journal mutation; not physical network loss/recovery'),
 ('T32-current-owned-cleanup',['native_checks.json','exit.json','supervisor_cleanup.json','observer_quality.json','credentials_cleanup.json','listeners_after.json'],'Native/parent natural0, strict owned release, complete samples/credential cleanup/source and prior preservation')]:
 cp['checks'].append({'check_id':ident,'status':'PASS_CURRENT','origin':{'task':'TASK-0032','cycle':17},'candidate':source,'reference':None,'domains':['current_remaining_runtime'],'dependencies':['source','profile','frozen_helper'],'valid':True,'invalidation_reason':None,'scope':scope,'evidence':{str((OUT/n).relative_to(ROOT)):sha(OUT/n) for n in names}})
q.save_checkpoint(OUT/'phase_checkpoint_final.json',cp)
save('verdict.json',{'verdict':'FAIL','classification':'UNKNOWN','scoped_remaining_collection':'PASS','new_independent_product_error':False,'open_error':'GEN2_CONFIRM_FOCUS prior sealed failure remains OPEN; no retest/waiver','COMPLETE_reentry':'PASS','stopped_profile_loss':'PASS','cleanup':'PASS','native_exit':0,'parent_exit':0,'trials':1,'regular_cycle':17,'full_Task7_pass':False,'next':'Root joint error review after sealed collection; QA made no repair/research'})
(OUT/'report.md').write_text(f'''# Remaining collection PASS; overall Task7 FAIL — prior input issue open

The sole unchanged no_warning trial naturally completed at11.002495s. One accepted PREPARE/START, no ABORT or RESET. START and completed EXIT confirmations had actual acquired simulated focus/pinch; ordinary DOM catalog/Prepare/modal actions established prerequisites only. Exact stopped state and journal remained identical across completed EXIT and second Connect/EnterXR. generation2.jpg shows BOTH actual native cockpit/highway views; a new Connected/stream_started receipt at23:00:06.755Z corroborates generation2. First stream22:57:39.680Z. This proves the tested COMPLETE transition; the previous session separately proves ABORTED re-entry, not three consecutive generations in one session.

One public request_disable_profile at23:00:35.406Z produced nativeinactive and unchanged state/journal. Existing console records sdk_stream_stopped followed cleanup complete at23:00:36.057Z. Browser loss feedback and removed developer input controls observed within{loss_delay:.3f}s, below30s. Loss screenshot preserves the approved cautious wording. No profile recovery, third entry, duplicate START, extra trial or investigation.

Prior GEN2_CONFIRM_FOCUS remains OPEN/UNKNOWN: the preceding sealed session's Ready/modal focusnull/pinch1/1/noactivation is not resolved or waived by this run. No new independent product error observed. Initial visible pose-control locator clicks did not change pose; keyboard activation of the same controls did. This is recorded as acquisition provenance, not inferred production cause. No DOM Confirm fallback was needed. Full Task7 PASS remains blocked pending joint review of the preserved input issue; no source repair or Research performed by QA.

Owned cleanup PASS: Kit30336 natural0,parent21280 exit0, strict identity guard/all independent finalizers pass; {len(checks)} native assertions,1298 accepted/written samples without failure/overflow (full NDJSON retained despite ringtail overwrite). Listeners and matching temporary C credentials absent; Root removed D proof. Persistent TLS/owner processes preserved. Source54/static93/helper24/protected inputs and4262 prior sealed files exact. Safe3profile settings unchanged; after-profile{after['profile']['raw_sha256']}, other historical drift UNKNOWN.

Final reconciliation reuses eligible current offline63JS/24composition/517Python and native Meta/warning/desktop/protocol/audit/security/renewal/cancellation scopes with original limits. No test replay or newly invented obligations. Current scope/source/dependency and cleanup evidence complete; unresolved mandatory confirmation input prevents overall acceptance. Same routed17, no Git actions.
''',encoding='utf-8')
save('sealed_hashes.json',{str(p.relative_to(OUT)):sha(p) for p in sorted(OUT.rglob('*')) if p.is_file() and '__pycache__' not in p.parts and p.name!='sealed_hashes.json'})
print(json.dumps({'files':len(read(OUT/'sealed_hashes.json')),**{n:sha(OUT/n) for n in ['sealed_hashes.json','report.md','verdict.json','phase_checkpoint_final.json','final_comparison.json','final_reconciliation.json']}}))
