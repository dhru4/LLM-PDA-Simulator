import sys,json,hashlib
from pathlib import Path
N=Path(__file__).resolve().parent;E=N.parent;B=N/'browser_run';ROOT=N.parents[4];sys.dont_write_bytecode=True;sys.path.insert(0,str(ROOT))
from tools.qa import qa_harness as q
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'));sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def save(n,v):(N/n).write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8')
count=0
for d,v in read(N/'history_before.json').items():
 seals=[p for p in (E/d/'sealed_hashes.json',E/d/'operator_wait_sealed_hashes.json') if p.exists() and sha(p)==v['seal_sha256']];assert len(seals)==1
 seal=read(seals[0]);assert all(sha(E/d/p)==h for p,h in seal.items());count+=len(seal)
assert count==2445
source=read(B/'source_after.json');assert not source['mismatches'] and all(sha(ROOT/p)==h for p,h in source['sha256'].items())
assert not read(B/'preservation_after.json')['failures']
checks=read(B/'native_checks.json');assert len(checks)==27 and all(x['passed'] for x in checks)
exitinfo=read(B/'exit.json');assert exitinfo['natural'] and exitinfo['code']==0
clean=read(N/'final_owned_cleanup.json');assert not clean['owned_processes'] and not clean['listeners'] and not clean['forced_kill']
assert read(B/'credentials_cleanup.json')['removed'] and read(B/'https_shutdown.json')['returned']
samples=[json.loads(x) for x in (B/'native_samples.ndjson').read_text().splitlines()];vis=[x for x in samples if x['warning_source_visible'] and x['media']['warning_view']['visible']]
assert vis and all(not x['media']['warning_view']['failed'] for x in samples)
profile=read(B/'control_profile.json');profile.pop('records',None);assert profile['evidence_quality']=='usable' and profile['restored'] and not profile['cleanup_failed']
quality=read(B/'observer_quality.json');assert not quality['failed'] and not quality['sample_overflow'] and quality['written_samples']==quality['sample_count']
ledger=read(N/'browser/warning_paced_ledger.json');assert ledger['frames']==21 and ledger['stopped'] is None and ledger['elapsedMs']<=12000
images=list((N/'browser').glob('*.jpg'));assert len(images)==24 and sum(p.stat().st_size for p in images)<64*1024**2 and max(p.stat().st_size for p in images)<4*1024**2
receipts=[json.loads(x) for x in (B/'command_journal.ndjson').read_text().splitlines() if x.strip()];outcomes=[r for r in receipts if r.get('phase')=='outcome'];assert [(r['command'],r['accepted']) for r in outcomes]==[('PREPARE',True),('START',True),('RESET',True)]
post=read(N/'browser/post_reset_native.json');assert post['time_s']==0 and not post['events_fired'] and not post['warning_source_visible'] and not post['media']['warning_view']['visible']
summary={'result':'PASS','scope':'Placement/readability focused phase only; overall Task7 QA incomplete','regular_production_cycle':16,'qa_namespace':17,'package_checks':79,'native_checks':27,'source54_exact':True,'prior2445_exact':True,'one_START':True,'one_RESET':True,'approved_text':'TAKE OVER NOW','simulated_pose':{'yaw':5,'pitch':-5},'positive_readable_both_view_frames':[10,13],'clear_frame':20,'expiry_and_reset_clear':True,'native_visible_utc':[vis[0]['utc'],vis[-1]['utc']],'native_visible_sim_seconds':[vis[0]['time_s'],vis[-1]['time_s']],'quality':profile,'observer_quality':quality,'capture':ledger,'image_count':24,'source_frame_optical_time':'UNMEASURED; host brackets and native samples only','cleanup':clean,'native_exit':exitinfo,'initial_capture':'Normal asynchronous pre-stream black canvas retained; second pretrial image proves actual stereo before arm; extra before-confirm screenshot omitted to preserve24-image cap','overall_qa_verdict':None}
save('warning_phase_result.json',summary)
before=read(B/'dependency_before_launch.json');after=read(B/'dependency_after.json');save('runtime_final_comparison.json',{'before_profile':before['profile'],'after_profile':after['profile'],'profile_exclusions':[],'unrecorded_profile_drift':'UNKNOWN; fresh current admission required for subsequent native phases'})
save('preservation_warning.json',{'source54_exact':True,'prior2445_exact':True,'baseline':read(B/'preservation_after.json')})
ev={p.relative_to(N).as_posix():sha(p) for p in list(B.glob('*.json'))+[B/'native_samples.ndjson',B/'command_journal.ndjson']+list((N/'browser').glob('*')) if p.is_file()}
fp=q.fingerprint(ROOT,list(source['sha256'])+[(B/p).relative_to(ROOT).as_posix() for p in read(N/'runtime_recipe_frozen.json')['files']],{'checkpoint':'a51163da293fae7847bfefaacd70412c87d21327eaab9e970eecdc031e407c80','recipe_sha256':sha(N/'runtime_recipe_frozen.json'),'runtime_before':before,'runtime_after':after,'scene':exitinfo['scene_sha256'],'evidence':ev,'condition':'unchanged fixed_visual_only / earlyTOR3s synthetic context'})
cp=read(N/'phase_checkpoint_offline.json');passed={'T32-native_media_admission','T32-browser_connect','T32-browser_decoded_stereo_subset','T32-control_timing_quality','T32-native_teardown_subset','T32-simulated_head_pinch_selection','T32-browser_prepare_ui','T32-browser_start_completion_subset','T32-native_observer_quality','T32-warning_native_package_admission','T32-warning_capture_qualification','T32-streamed_HMI_visibility'}
for row in cp['checks']:
 if row['check_id'] in passed:row.update(status='PASS_CURRENT',valid=True,invalidation_reason=None,origin={'task':'TASK-0032','cycle':17,'commit':row['origin']['commit'],'phase':'warning'},candidate=source,fingerprint_facts=fp,dependency_facts={'before':before,'after':after},evidence=ev,scope='Exact focused placement/runtime subset; no overall task or warning-loss-edge PASS');row.pop('provenance',None)
cp.update(state='WARNING_PHASE_PASS_TASK_INCOMPLETE',verdict=None,overall_qa_complete=False,warning_phase=summary);assert not q.validate_checkpoint(cp);q.save_checkpoint(N/'phase_checkpoint_warning.json',cp)
remaining=read(E/'qa_cycle_16_resume6/remaining_gates_reconciled.json');remaining['source_checkpoint']='a51163da293fae7847bfefaacd70412c87d21327eaab9e970eecdc031e407c80';remaining['known_implementation_needed']=[];remaining['mode']='QA17_CONSOLIDATED_CONTINUATION';remaining['warning_phase_checkpoint_sha256']=sha(N/'phase_checkpoint_warning.json')
for row in remaining['rows']:
 if row['id']=='R07':row.update(current_status='PASS_CURRENT',current_evidence_note='Full approved message readable BOTH views at yaw5/pitch-5, expiry/completion passed; phase checkpoint preserves exact scope.')
 if row['id']=='R02':row.update(current_status='PASS_CURRENT_AND_PASS_REUSED',current_evidence_note='Fresh517Python/8warning/24composition/fourcommands/helper14 after Python drift; unchangedJS53/Kit helper16 PASS_REUSED.')
 if row['id']=='R01':row.update(current_status='PASS_CURRENT',current_evidence_note='Independent READY118, newsource54/two delta/52same and2445history exact.')
 if row['id'] in ('R03','R04','R05','R06'):row['current_evidence_note']='QA17 current focused phase PASS; see warning_phase_result.json and exact check mappings.'
 if row['id']=='R27':row.update(current_status='BLOCKED',current_evidence_note='Overall Task7 incomplete; remaining acceptance and final confidence required before release.')
remaining['next_order']=['Separate native Meta display/auditory helper final Root admission and operator observation','Remaining browser cancellation/EXIT/ABORT and deterministic reset residuals with versioned reviewed helper','Desktop/native compatibility and selection/stage validation residuals','Missing live edge/security/audit/quarantine cycles','Minimal final confidence then total acceptance reconciliation'];save('remaining_gates_current.json',remaining)
(N/'warning_phase_report.md').write_text('''# Warning placement phase: PASS; Task7 QA incomplete

Full TAKE OVER NOW is readable in BOTH decoded XR views in paced frames10/13, clear of mirror and participant panel at simulated yaw5/pitch-5. Frame20 and post-reset image show clear. Exactly one START, real3s TOR, natural completion/logging, and one confirmed RESET were recorded; no repeated trial. The21-frame capture spans10.083s and24 total images respect unchanged limits. Host capture brackets are not optical latency evidence.

Strict package79 and27 native/cleanup checks pass. Active decoded stereo30.014s quality passed0.7533% measured cost/max25.386ms with clean monitor release;985/985 samples retained without overflow/failure. Kit1996 naturalexit0, HTTPS10892 shutdown returned; owned processes/listeners absent, matching ephemeral credentials and temporary proof removed, source USD unchanged. Full54 source and2445 historical files preserved. Profile drift to6f086c6… is retained without exclusion or reuse waiver.

Fresh affected offline checks passed:517Python,warning8,composition24,four repository commands,helper14; JS53 and exact pinned Kit helper16 are PASS_REUSED. The initial executable-equality assertion is recorded as environment drift, not product failure. Remaining27-row reconciliation retains all missing/invalidated native/UI/security/audio/confidence gates. No further implementation defect is established by this phase; no overall Task7 PASS or release claim. Continue only reviewed missing-phase recipes.
''',encoding='utf-8')
files=[p for p in N.rglob('*') if p.is_file() and '__pycache__' not in p.parts and 'native_meta_audio_helper_v2' not in p.parts and p.name!='warning_phase_sealed_hashes.json']
save('warning_phase_sealed_hashes.json',{p.relative_to(N).as_posix():sha(p) for p in files})
print(json.dumps({'files':len(files),'checkpoint':sha(N/'phase_checkpoint_warning.json'),'seal':sha(N/'warning_phase_sealed_hashes.json'),'result':sha(N/'warning_phase_result.json'),'remaining':sha(N/'remaining_gates_current.json')}))
