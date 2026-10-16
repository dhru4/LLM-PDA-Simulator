"""Seal owner-interrupted loss run; read-only Meta scope reconciliation. No runtime."""
import sys,json
from pathlib import Path
sys.dont_write_bytecode=True
N=Path(__file__).resolve().parent;E=N.parent;R=E.parents[3];Q=E/'qa_cycle_17';H=E/'qa_cycle_18/remaining_nonreconnect_v1'
sys.path[:0]=[str(R),str(Q)]
import source_expectations_v17 as o
from tools.qa import qa_harness as q
read=o.read;sha=o.sha
def save(name,value):(N/name).write_text(json.dumps(value,indent=2)+'\n',encoding='utf-8')
assert not (N/'sealed_hashes.json').exists()
assert sha(H/'freeze.json')=='e4f7f0c3e494b54d42db683c4e7db46b8c8490a03e689655ce1e07cd6abbfa14'
assert all(sha(H/p)==h for p,h in read(H/'freeze.json')['files'].items())
assert sha(E/'orchestrator/qa18_remaining_nonreconnect_v1_admission.json')=='579b03399ff234a76e5372e791fdc58cf7cb40236f6bb879ae526bd56f44211f'
before=read(N/'dependency_before.json');after=read(N/'dependency_after.json')
assert before['source']==after['source']==o.snapshot() and not after['source']['mismatches']
assert before['static_pins']==after['static_pins']==read(H/'recipe.json')['static_pins']
assert q.sha256_json(read(o.ANCHOR))=='5ba451b66c3a12edc94310dfafd8e1762fdef9147c81763c88b83a66d52c783a'
assert q.sha256_json(read(o.WARNING_ANCHOR))=='62563f71765e1433688ecac19ad1194f1518b3636ceafe7be2ea860514f9ae18'
assert sha(E/'orchestrator/pre_qa_28_placement_batch_ready.json')=='ea3f003b3b042c2ba7fd6f42b74fe694fe46b7b56d936e0978d3b456a5b537b3'
count=0
for item in read(H/'preparation_verification.json')['sealed_receipts']:
    p=R/item['path'];assert sha(p)==item['sha256'];files=read(p);assert len(files)==item['count']
    for name,h in files.items():
        target=R/name if name.replace(chr(92),'/').startswith('docs/') else p.parent/name
        assert sha(target)==h;count+=1
assert count==3892
pres=o.preservation();assert not pres['failures']
checks=read(N/'native_checks.json');assert len(checks)==31 and all(x['passed'] for x in checks)
assert read(N/'native_package_admission.json')['passed'] and len(read(N/'native_package_admission.json')['checks'])==79
assert read(N/'exit.json')=={'code':0,'natural':True} and read(N/'quit.json')['code']==0 and read(N/'quit.json')['trials']==0
assert read(N/'supervisor_cleanup.json')['passed'] and read(N/'credentials_cleanup.json')['all_absent'] and read(N/'https_shutdown.json')['returned']
assert not read(N/'listeners_after.json') and not (R/'logs/xr-task7-private-enrollment/enrollment-proof.txt').exists()
identity=read(N/'ownership.json');processes=read(N/'processes_after.json');assert not any(p['ProcessId']==identity['ProcessId'] or p['ParentProcessId']==identity['ProcessId'] for p in processes)
assert [p for p in read(N/'processes_before.json') if p['Name'].lower()=='metaxrsimulator.exe']==[p for p in processes if p['Name'].lower()=='metaxrsimulator.exe']
stop=read(N/'observer_stop.json');assert stop['actions']==['connected'] and not stop['loss_executed'] and not (N/'action_2.json').exists()
samples=[json.loads(x) for x in (N/'native_samples.ndjson').read_text().splitlines()];quality=read(N/'observer_quality.json');assert quality['sample_count']==quality['written_samples']==len(samples)==632 and not quality['failed'] and not quality['sample_overflow']
assert all(x['runtime_state']=='empty' and x['event_sequence']==0 and not x['logger_active'] for x in samples)
journal=[json.loads(x) for x in (N/'command_journal.ndjson').read_text().splitlines()];assert len(journal)==1 and not any(x.get('phase') in ('intent','outcome') for x in journal)
assert sha(N/'command_journal.ndjson')==sha(N/'journal_connected_before.ndjson')
save('preservation.json',{'source54_exact':True,'static86_exact':True,'helper21_exact':True,'prior_sealed_files_exact':count,'protected':pres,'profile_before':before['profile'],'profile_after':after['profile'],'safe_settings_equal':before['profile']['settings']==after['profile']['settings'],'other_profile_drift':'UNKNOWN','restored_or_excluded':False})
save('current_scope.json',{'state':'OWNER_REDIRECTED_BEFORE_LOSS','fresh_connects':1,'fresh_entries':1,'actual_both_IWER_views_observed':True,'simulated_input_only':True,'world_commands':0,'trials':0,'profile_disable_acceptance_action':False,'loss_test':'NOT_EXECUTED','cause':'Owner clarified remaining checks meant installed Meta XR Simulator, not this browser tier','setup':'PASS_CURRENT','owned_cleanup':'PASS_CURRENT','reentry':'SKIPPED_OWNER_DEFERRED; previous FAIL preserved','full_task_pass':False})
meta=E/'qa_cycle_17_meta_text_audio_v5';census=E/'qa_cycle_17_native_renderer_census_v3'
assert sha(meta/'sealed_hashes.json')=='42b8a58c4874b4ee3491e3f8fc0d2567845bbd00a43a61191214de2761d90e38'
assert sha(census/'sealed_hashes.json')=='1f8c31566e99048967a76c3b22fa40fe92bbb3e8a45a6de7a6f39c6c03a73a72'
cc=read(census/'native_checks.json');assert len(cc)==50 and all(x['passed'] for x in cc)
references=[meta/'actual_warning_observation.json',meta/'visual_review.json',meta/'frame_10.jpg',meta/'frame_13.jpg',meta/'frame_18.jpg',meta/'audio_production_witness.json',meta/'native_samples.json',meta/'warning_callback_final.json',meta/'phase_checkpoint.json',census/'comparison.json',census/'native_checks.json',census/'phase_checkpoint.json',E/'orchestrator/owner_audio_production_acceptance_20261010.json',E/'orchestrator/renderer_container_decision_20261010.json',E/'research/native_meta_v5_completion_cleanup_review_20261010.md',E/'research/native_meta_task7_review_20261010.md']
inventory={'mode':'READ_ONLY_EXISTING_PROOF_RECONCILIATION','source54_exact':True,'additional_unexecuted_required_Meta_native_tests':[],
 'covered':[{'scope':'Actual native Meta connection/head/session/camera and sole-owner view','evidence':'v5 native/package checks and qualified actual native cockpit preview; later census current same public Meta setup/release'},
 {'scope':'Full TAKE OVER NOW and later clear','evidence':'v5 actual Left-eye frames10-14 and clear16-20; no right-eye claim'},
 {'scope':'Approved objective audio production','evidence':'v5 actual TOR3.0, pinned builtin winsound successful auditory_tone=True and valid nonzero cached WAV; Windows playback initiation, not acoustic output/volume/completed playback/Meta decoder'},
 {'scope':'Authoritative natural trial completion','evidence':'v5 COMPLETE11.133554, loggerfalse and actual events; immediate timeline conjunction classified QA observation timing, historical failed operand not fabricated'},
 {'scope':'Public Meta stop/shutdown, subscriptions/ownership/settings/core/stage/root and controlled renderer release','evidence':'census50 native checks/natural0 and exact owner bounded empty-structural-container decision; not retrospective original WarningView finish_close PASS'}],
 'preserved_uncertainty':'Original v5 WarningView.finish_close failed and exact private claim/captured-query cause is UNKNOWN. Owner accepted bounded direct-control empty structural base result without guard relaxation or speculative repair. No original release/global GPU proof invented.',
 'not_new_requirements':['right-eye capture','physical headset sensing/eye or hand tracking','acoustic listening/loudness','native Meta participant WebXR menus or WSS enrollment','native Meta reconnect substituted for deferred browser re-entry'],
 'remaining_task7_outside_Meta':['Browser re-entry/repeated generations explicitly owner-deferred; known failure not fixed','Stopped browser/native-profile-loss acceptance NOT_EXECUTED due current owner redirect','Overall release/security-confidence union cannot become full Task7 PASS while deferred/unexecuted browser requirements remain'],
 'no_new_Meta_launch_needed_for_defined_scope':True,'references':{str(p.relative_to(R)):sha(p) for p in references}}
save('meta_native_remaining_inventory.json',inventory)
save('verdict.json',{'verdict':'FAIL','scope':'Overall Task7 remains incomplete; this run interrupted by owner before loss test','classification':'UNKNOWN','new_product_failure':False,'loss':'NOT_EXECUTED_OWNER_REDIRECT','setup_and_cleanup':'PASS_CURRENT','remaining_defined_Meta_native_tests':0,'reentry':'DEFERRED_BY_OWNER; historical FAIL unchanged','regular_cycle':17,'new_cycle_charge':0,'full_task_pass':False})
cp=q.load_checkpoint(E/'qa_cycle_18_combined_reentry_v3/phase_checkpoint.json');deps={'source':after['source'],'static':after['static_pins'],'profile_before':before['profile'],'profile_after':after['profile'],'helper_freeze':sha(H/'freeze.json')};fp=q.fingerprint(R,[p for p in after['static_pins'] if not Path(p).is_absolute()],deps)
rows=[('T32-loss-only-setup','PASS_CURRENT','One decoded BOTH-view IWER EMPTY generation, zero world commands'),('T32-loss-only-profile-disable','NOT_EXECUTED','Owner redirected to Meta before action2; no profile-loss proof'),('T32-loss-only-owned-cleanup','PASS_CURRENT','31native checks/632 samples/naturalKit0 and parent0, strict owned cleanup')]
for cid,status,scope in rows:cp['checks'].append({'check_id':cid,'status':status,'origin':{'task':'TASK-0032','cycle':17,'commit':cp['checks'][0]['origin']['commit']},'candidate':after['source']['sha256'],'reference':None,'domains':['browser','media'],'dependencies':deps,'valid':True,'invalidation_reason':None,'fingerprint_facts':fp,'fingerprint_digest':fp['digest'],'dependency_facts':deps,'evidence':{n:sha(N/n) for n in ('current_scope.json','native_checks.json','exit.json','supervisor_cleanup.json','meta_native_remaining_inventory.json')},'scope':scope})
cp.update(state='OWNER_REDIRECTED_TO_META_EXISTING_PROOFS',verdict='FAIL',overall_qa_complete=False,owner_deferred=['reentry','repeated_generations'],remaining_native_Meta=[],loss_not_executed=True);assert not q.validate_checkpoint(cp);q.save_checkpoint(N/'phase_checkpoint.json',cp)
(N/'report.md').write_text('''# Owner-interrupted remaining-loss session

One fresh authenticated Connect/EnterXR showed actual native cockpit/highway in BOTH IWER views. Only action1 connected snapshot executed: service EMPTY, NOT_PREPARED, event0, logger/timeline inactive. Owner clarified that remaining checks meant Meta XR Simulator. QA stopped immediately before action2. No profile-loss action, selection, PREPARE, START, EXIT, trial or reconnect was performed. The loss check is NOT_EXECUTED, not a product failure or PASS.

Owned cleanup passed: Kit21188 natural0, parent14244 exit0,31/31 native assertions,632/632 full samples/no overflow/failedfalse, header-only command journal unchanged, same-context render/stage/media/claim/settings release, HTTPS returned, no owned process/listener, exact-match C credentials removed and D absent. Preexisting Meta frontend/persistent TLS preserved. Current profile before/after recorded with safe3 comparison; unknown other drift is not restored or excluded. Source54/static86/helper21/Gate118/both external anchors/protected files and3892 earlier sealed files remain exact.

Read-only Meta inventory finds no additional unexecuted required native Meta test within the approved scope after the owner decisions: actual Left-eye full warning/clear, original Windows audio playback initiation at real TOR, authoritative COMPLETE, and subsequent public native Meta release/empty structural renderer census are already evidenced. These are separate scoped proofs. Original v5 FAIL and WarningView.finish_close UNKNOWN remain intact; the accepted container uncertainty is not a private-guard/global-resource PASS. No right-eye/physical sensing/acoustic audibility/native participant WebXR UI claim is added. See meta_native_remaining_inventory.json for exact evidence hashes and limitations.

Overall Task7 still has no full PASS: browser re-entry/repeated generations are explicitly deferred with the historical failure preserved, and this stopped browser loss test was not executed. No new Meta launch, research, production repair, credential lease, cycle charge or Git action. Stop for Root/user review.
''',encoding='utf-8')
manifest=R/'docs/tasks/active/TASK-0032-xr-task-07-participant-interface.md';t=manifest.read_text(encoding='utf-8');mark='### QA owner redirect to Meta: loss action not executed';assert mark not in t
entry='\n'+mark+'\n\nCurrent qa_cycle_18_remaining_nonreconnect_v1 reached one actual BOTH-view IWER EMPTY session/action1 only. Owner clarified Meta-native intent; stopped before action2, zero trials/world commands/profile-loss request. Kit21188 natural0/parent14244 exit0;31native assertions/632written samples, exact header-only journal and owned cleanup PASS. Source54/static86/helper21/protected/prior3892 unchanged. Read-only meta_native_remaining_inventory finds no additional unexecuted required Meta-native check after explicit audio-production/container decisions; Left-eye text/clear/audio initiation/natural COMPLETE/public Meta cleanup proof remains narrowly scoped, original WarningView finish_close UNKNOWN preserved. Browser re-entry/generations owner-deferred and loss NOT_EXECUTED; no full Task7 PASS. No new runtime/repair/Git/cycle.\n'
pos=t.index('\n## 11.');manifest.write_text(t[:pos]+entry+t[pos:],encoding='utf-8')
save('sealed_hashes.json',{p.name:sha(p) for p in sorted(N.iterdir()) if p.is_file() and p.name!='sealed_hashes.json'})
print(json.dumps({'count':len(read(N/'sealed_hashes.json')),'seal':sha(N/'sealed_hashes.json'),'report':sha(N/'report.md'),'verdict':sha(N/'verdict.json'),'checkpoint':sha(N/'phase_checkpoint.json'),'meta_inventory':sha(N/'meta_native_remaining_inventory.json'),'profile_after':after['profile']['raw_sha256']}))
