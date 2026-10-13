import json, hashlib, sys
from pathlib import Path
R=Path(__file__).resolve().parent; E=R.parent; B=R/'browser_run'; ROOT=R.parents[4]
sys.path.insert(0,str(ROOT)); sys.dont_write_bytecode=True
from tools.qa import qa_harness as q
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def save(n,v): (R/n).write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8')
count=0
for d,v in read(R/'history_before.json').items():
    candidates=[E/d/'sealed_hashes.json', E/d/'operator_wait_sealed_hashes.json']
    found=[p for p in candidates if p.exists() and sha(p)==v['seal_sha256']]
    assert len(found)==1,(d,'seal')
    seal=read(found[0]); assert all(sha(E/d/p)==h for p,h in seal.items()),d
    count+=len(seal)
assert count==2317,count
source=read(B/'source_after.json'); assert not source['mismatches']
assert all(sha(ROOT/p)==h for p,h in source['sha256'].items())
pres=read(B/'preservation_after.json'); assert not pres['failures']
checks=read(B/'native_checks.json'); assert len(checks)==27 and all(x['passed'] for x in checks)
exitinfo=read(B/'exit.json'); assert exitinfo['natural'] and exitinfo['code']==0
assert read(B/'credentials_cleanup.json')['removed'] and read(B/'https_shutdown.json')['returned']
clean=read(R/'final_owned_cleanup.json'); assert not clean['owned_processes'] and not clean['listeners'] and not clean['forced_kill']
samples=[json.loads(x) for x in (B/'native_samples.ndjson').read_text().splitlines()]
vis=[x for x in samples if x['warning_source_visible'] and x['media']['warning_view']['visible']]
assert vis and all(not x['media']['warning_view']['failed'] for x in samples)
profile=read(B/'control_profile.json'); assert profile['evidence_quality']=='usable' and profile['restored']; profile.pop('records',None)
receipts=[json.loads(x) for x in (B/'command_journal.ndjson').read_text().splitlines() if x.strip()]
receipts=[{k:r[k] for k in ('phase','command','accepted','resulting_state','reason','server_receive_monotonic_ns','server_receive_utc_ns') if k in r} for r in receipts if 'command' in r]
ledger=read(R/'browser/warning_paced_ledger.json'); assert ledger['frames']==21 and ledger['stopped'] is None and ledger['elapsedMs']<=12000
images=list((R/'browser').glob('*.jpg')); assert len(images)==24 and max(p.stat().st_size for p in images)<=4*1024**2 and sum(p.stat().st_size for p in images)<=64*1024**2
trial={'one_trial':True,'receipts':receipts,'visible_samples':len(vis),'native_visible_first':vis[0]['utc'],'native_visible_last':vis[-1]['utc'],'native_time_first':vis[0]['time_s'],'native_time_last':vis[-1]['time_s'],'complete_samples':sum(x['trial_state']=='COMPLETE' for x in samples),'post_reset':read(R/'browser/post_reset_native.json'),'capture':ledger,'approved_message':'TAKE OVER NOW','tested_simulated_pose':{'yaw_degrees':5,'pitch_degrees':-5},'pixel_delivery':'PASS: bright warning text in BOTH decoded views','readability':'FAIL: rear-view mirror occludes right end; full approved text not readable in inspected warning-bearing frames08 through14','inspected_frames':[6,7,8,9,10,11,12,13,14,15,16,20],'timing_limit':'Host capture brackets overlap native sampled visibility; no optical timestamp, latency or pixel identity claim','image_count':len(images),'image_bytes':sum(p.stat().st_size for p in images)}
save('trial_summary.json',trial)
before=read(B/'dependency_before_launch.json'); after=read(B/'dependency_after.json')
save('runtime_final_comparison.json',{'before_profile':before['profile'],'after_profile':after['profile'],'exclusions':[],'other_profile_drift':'UNKNOWN; no restoration or reuse waiver','native_reuse_requires_independent_dependency_review':True})
v={'verdict':'FAIL','scope':'Focused warning readability; overall Task7 incomplete','classification_recommendation':'IMPLEMENTATION_ERROR','regular_cycle':15,'qa_unblock_attempt':16,'attempt':'resume6','first_failed_tier':3,'failure':'Approved TAKE OVER NOW warning is delivered in both decoded XR views, but rear-view mirror obscures its right end at tested simulated pose. Full readability fails.','exact_projection_cause':'Not established by QA; Research placement proposal is unimplemented','delivery_subset':'PASS','native27_pass':True,'package79_pass':True,'quality':profile,'samples':len(samples),'one_START':True,'one_RESET':True,'natural_exit0':True,'owned_cleanup':True,'source54_exact':True,'prior2317_exact':True,'offline':'7 Python-dependent phases PASS_CURRENT after executable drift; JS53 PASS_REUSED; helper14 fresh PASS. Initial wrong-interpreter helper16 invocation preserved TEST_ERROR, corrected pinned Kit run PASS.','next':'STOP for owner review of placement proposal and remaining inventory; no further runtime or repair authorized'}
save('verdict.json',v); save('preservation_final.json',{'source54_exact':True,'prior2317_exact':True,'protected':pres})
planning=read(E/'qa_cycle_16_planning/remaining_gates.json')
updates={
'R01':('PASS_CURRENT','Both anchors, source54 and preservation independently verified; Gate27 current.'),
'R02':('PASS_CURRENT_AND_PASS_REUSED','Seven Python phases fresh; 517 full Python, visual8/composition24/helper16, four commands. JS53 exact PASS_REUSED; helper14 fresh. No repeat needed absent invalidation.'),
'R03':('PASS_CURRENT','79 strict package checks.'),'R04':('PASS_CURRENT','17 admission checks plus actual clean teardown:27 checks, natural exit0, service/settings/listener/TLS.'),
'R05':('PASS_CURRENT','Actual BOTH-view native imagery; active stereo30.048s quality0.7583percent/max1.6618ms, clean monitor release.'),
'R06':('PASS_CURRENT','Ordinary simulated head-look/pinch selection and PREPARE/Ready; current journal.'),
'R07':('FAIL','One START/TOR/completion and delivery/expiry pass; complete warning text occluded. Placement repair remains proposed only.'),
'R08':('PARTIAL_PASS_REMAINDER_NOT_EXECUTED','Current confirmed RESET time0/events/source/viewclear and cleanup pass. Exact three-update prepared-transform/perception/input-transient residual checks remain unproved; no redundant whole happy-path trial.'),
'R11':('HISTORICAL_PASS_REUSE_REVIEW_PENDING','QA14 ordinary236s renewal passed; unchanged client. Exact dependency mapping must be accepted before PASS_REUSED; do not repeat long wait by default.'),
'R13':('HISTORICAL_PARTIAL_INVALIDATED','Old native partial baseline differs in HMI/service/renderer/runtime provenance; only affected desktop baseline residuals require current checks.'),
'R25':('PARTIAL_PASS_REMAINDER_NOT_EXECUTED','Expiry, post-expiry RESET hide and owned cleanup pass. Mid-warning reset, transientXR loss/reuse, stage/terminal failure and deferred release edges remain.'),
'R27':('BLOCKED','No overall QA PASS or release readiness; owner review first, no Git actions.')}
for row in planning['rows']:
    status,note=updates.get(row['id'],('NOT_EXECUTED','Required live/native acceptance not completed; offline or prior-task passes do not substitute. No implementation defect inferred.'))
    row.update(current_status=status,current_evidence_note=note)
planning.update(schema='task32_remaining_reconciled_v1',mode='CLOSEOUT_NO_TEST_EXECUTION',source_checkpoint='db88bfcd967d2302438a14ccfe97e87563c7824ca39063a15fd05fff09d27c60',known_implementation_needed=['Warning placement/readability correction, subject to owner review'],untested_is_not_defective=True,source_inventory_sha256=sha(E/'qa_cycle_16_planning/remaining_gates.json'),next_order=['Owner reviews placement proposal; no implementation yet','If approved, focused warning readability repair verification with indispensable setup/cleanup only','Remaining participant cancel/EXIT/ABORT/reset residuals and selection failures; reuse exact passed happy paths','Separate installed Meta native display plus host auditory operator-listening receipt; no CloudXR audio/tactile requirement','Affected desktop baseline/native protocol compatibility and stage/service replacement','Remaining input/loss/reconnect/security/audit/quarantine/warning edge cases','Minimal final confidence and complete evidence reconciliation, then owner manual acceptance'])
save('remaining_gates_reconciled.json',planning)
evidence={str(p.relative_to(R)):sha(p) for p in list(B.glob('*.json'))+[B/'native_samples.ndjson',B/'command_journal.ndjson']+list((R/'browser').glob('*')) if p.is_file()}
facts=q.fingerprint(ROOT,list(source['sha256'])+[(B/p).relative_to(ROOT).as_posix() for p in read(R/'runtime_recipe_frozen.json')['files']],{'source_checkpoint':'db88bfcd967d2302438a14ccfe97e87563c7824ca39063a15fd05fff09d27c60','recipe_sha256':sha(R/'runtime_recipe_frozen.json'),'runtime_before':before,'runtime_after':after,'scene_sha256':exitinfo['scene_sha256'],'evidence':evidence,'input':'Unchanged earlyTOR3s fixed_visual_only; unique synthetic context; no threshold change'})
cp=read(R/'phase_checkpoint_offline.json')
passed={'T32-native_media_admission','T32-browser_connect','T32-browser_decoded_stereo_subset','T32-control_timing_quality','T32-native_teardown_subset','T32-simulated_head_pinch_selection','T32-browser_prepare_ui','T32-browser_start_completion_subset','T32-native_observer_quality','T32-warning_native_package_admission','T32-warning_capture_qualification'}
for row in cp['checks']:
    if row['check_id'] in passed:
        row.update(status='PASS_CURRENT',valid=True,candidate=source,origin={'task':'TASK-0032','cycle':16,'commit':row['origin']['commit'],'attempt':'resume6'},fingerprint_facts=facts,dependency_facts={'before':before,'after':after},evidence=evidence,scope='Current focused subset only; warning readability FAIL, remaining Task7 gates incomplete',invalidation_reason=None); row.pop('provenance',None)
    if row['check_id']=='T32-streamed_HMI_visibility':row.update(status='FAIL',valid=False,reason='Positive delivery BOTH views, but mirror occludes complete approved message; readability FAIL')
cp.update(state='SCOPED_FAIL',verdict='FAIL',classification='IMPLEMENTATION_ERROR',first_failed_tier=3,overall_qa_complete=False,executed_subsets=v)
assert not q.validate_checkpoint(cp); q.save_checkpoint(R/'phase_checkpoint_final.json',cp)
text='''# Focused warning readability — FAIL

Bright yellow warning text is visibly delivered into BOTH decoded native cockpit/highway XR views. At the tested simulated yaw+5/pitch−5 pose, the rear-view mirror obscures the right end of approved “TAKE OVER NOW”. Inspected warning-bearing paced frames08–14 show partial text; none of those shows the whole message unobscured. This is a presentation/readability failure, not absence of warning delivery. Exact projection/depth cause remains unproved. Research proposes only changing warning Y from+0.15m to−0.10m; this is unimplemented and awaits owner review.

One ordinary confirmed START was followed by the actual scheduled3s TOR,4s warning expiry and natural completion/logging. Twenty-one paced captures span10.053s;24 total images satisfy all caps. trial_summary.json gives native visibility and host capture brackets; neither proves optical timing. One confirmed RESET cleared time/events/source/view. No second trial or further acceptance tests ran.

Current passes: package79; native admission17 and all27 native/cleanup checks; trusted TLS/control; actual decoded stereo; simulated head-look/pinch selection and PREPARE/Ready; active-stereo30.048s quality0.7583% measured cost/max1.6618ms with clean monitor release;1269 written observations without failure/overflow. Seven Python-dependent phases were refreshed after actual binary drift (517 full Python, four commands, visual8/composition24/helper16); JS53 was validly reused. An initial helper16 wrong-interpreter invocation is retained as TEST_ERROR; pinned Kit3.12.13 rerun passed unchanged assertions. New helper14 also passed.

Kit4280 exited naturally0; HTTPS parent25184 returned. All owned processes/listeners are absent; exact matching ephemeral credentials and temporary D proof are gone. No forced kill, user-process termination or USD save. Native exit.json cleanup_pass=null is not itself a cleanup assertion: the27 checks and final_owned_cleanup.json supply cleanup evidence. Source54 and2317 prior sealed files remain exact. Profile20afcce… changed to a10b14f…; three safe records remain unchanged, other drift UNKNOWN, with no exclusion/restoration or future native reuse waiver.

Remaining testing (not proven implementation defects): RESET deterministic residuals; cancellation/completed EXIT/running EXIT→ABORT; incomplete native selection/PREPARE rejection matrix; separate installed Meta native display and operator-heard host audio; affected desktop baseline and native legacy protocol compatibility; stage/service replacement; input/tracking/media/control loss; three ownership/reconnect cycles; live enrollment/proxy/WSS security, event sentinel, audit faults/bounds/quarantine; warning loss/mid-event reset edges; final confidence. QA14 planned-renewal PASS is retained for exact dependency-based reuse review, not automatically repeated. See all27 reconciled rows in remaining_gates_reconciled.json. No CloudXR audio, tactile or physical-headset requirement is invented.

Only known implementation work is warning placement/readability, subject to owner approval. No full Task7 PASS, commit or release readiness is claimed. Regular count15 is unchanged. All testing is stopped for owner review.
'''
(R/'report.md').write_text(text,encoding='utf-8')
manifest=ROOT/'docs/tasks/active/TASK-0032-xr-task-07-participant-interface.md'
body=manifest.read_text(encoding='utf-8'); marker='## 11. Orchestrator routing decision'
append='''### QA-unblock16 resume6 closeout — 2026-10-10

Scoped **FAIL / IMPLEMENTATION_ERROR (warning readability)**. Positive bright warning pixels reached both decoded views, but the rear-view mirror obscures the end of “TAKE OVER NOW” at simulated yaw+5/pitch−5. One trial only; source/view expiry, completion, confirmed RESET and all27 owned cleanup checks passed, natural exit0. Package79/native17, active-stereo30.048s quality and1269 observations passed. Python-dependent checks refreshed for executable drift;517 Python and pinned helper16 passed;53JS reused. Source54 and2317 prior sealed files preserved. Profile drift remains recorded without waiver. See `qa_cycle_16_resume6/report.md`, `phase_checkpoint_final.json`, `remaining_gates_reconciled.json`, and `sealed_hashes.json`. Remaining live gates are explicitly incomplete; no Task7 PASS. Placement proposal awaits owner review; no further tests or source changes, regular count15 unchanged.

'''
assert marker in body and '### QA-unblock16 resume6 closeout' not in body
manifest.write_text(body.replace(marker,append+marker,1),encoding='utf-8')
seal={p.relative_to(R).as_posix():sha(p) for p in R.rglob('*') if p.is_file() and '__pycache__' not in p.parts and p.name!='sealed_hashes.json'}
save('sealed_hashes.json',seal)
print(json.dumps({'files':len(seal),'seal':sha(R/'sealed_hashes.json'),'report':sha(R/'report.md'),'verdict':sha(R/'verdict.json'),'checkpoint':sha(R/'phase_checkpoint_final.json'),'remaining':sha(R/'remaining_gates_reconciled.json'),'native_visible':[vis[0]['utc'],vis[-1]['utc']]}))
