"""Completed-run evidence assessment only. Never starts or controls a runtime."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,re,runpy
ROOT=Path('D:/ov/LLM-PDA-Simulator');HERE=Path(__file__).resolve().parent
OUT=Path(json.loads((HERE/'current_native_run.json').read_text())['out'])
def read(path):return json.loads(Path(path).read_text(encoding='utf-8-sig'))
def write(name,value):(OUT/name).write_text(json.dumps(value,indent=2),encoding='utf-8')
g=runpy.run_path(str(ROOT/'docs/qa/evidence/TASK-0028/qa_repair_3/acceptance/run_tier1_profile1.py'))
g['scope'].__globals__['OUT']=OUT;g['scope']('source_preservation_after.json')
prior=read(ROOT/'docs/qa/evidence/TASK-0028/owner_override_1_20261003/prior_task3_snapshot.json')
rows=[{'path':r['path'],'expected':r['sha256'],'actual':hashlib.sha256(Path(r['path']).read_bytes()).hexdigest()} for r in prior['files']]
failed=[r['path'] for r in rows if r['expected']!=r['actual']]
write('prior787_after.json',{'count':len(rows),'failed':failed,'rows':rows});assert len(rows)==787 and not failed
e=read(OUT/'native_evidence.json');w=read(OUT/'wrapper.json');iv=e['initial_view']
media=read(OUT/'meta_evidence.json');eyes=read(OUT/'eye_image_review.json')
trace=read(OUT/'root_meta_ui_trace.json')['trace']
errors=[line for line in (OUT/'kit_run.log').read_text(encoding='utf-8',errors='replace').splitlines() if re.search(r'\[(?:Error|Fatal)\]',line)]
write('native_log_review.json',{'native_error_fatal_count':len(errors),'lines':errors,'GPU_exceptions_waived':False,'old_shutdown_exceptions_transferred':False})
native_pass=(iv['attempt_count']==1 and not iv['errors'] and iv['order']['verified']
    and iv['first_display_true']['pre_candidate_status']['calibration_count']==0
    and iv['candidate_adopted'] and iv['owned_receipt'] is False
    and len(iv['postcall_snapshots'])==3 and all(x['passed'] for x in e['checks'])
    and all(x['passed'] for x in e['cleanup']) and w['process_exit_code']==0
    and w['all_owned_absent_within_30s'] and w['owner_meta_preserved'] and not errors
    and not eyes['RGB_equal'] and len(e['capture_requests'])==2)
assert native_pass
record_command=next(x for x in media['commands'] if x['label']=='meta_record')
verdict={'signed_by':'Independent Omniverse QA Agent','utc':datetime.now(timezone.utc).isoformat(),
    'run_id':OUT.name,'diagnostic_verdict':'FAIL','classification':'ENVIRONMENT_ERROR',
    'scope':'One owner-approved controlled initial-view diagnostic, not repaired-candidate acceptance or final override verdict',
    'first_failing_obligation':'actual_Meta_compositor_or_frontend_scene_delivery',
    'expected':'Actual native two-eye scene plus correlated Meta scene delivery; strict source and clean shutdown',
    'observed':'Native view initialization/color and cleanup PASS. Public Meta recorder exit1 unsupported by selected runtime; no MP4. Fifteen contemporaneous frontend trees remain ready-screen; occluded screenshot is not scene proof.',
    'native_initial_view_and_color':'PASS','Meta_scene_delivery':'NOT_PROVEN',
    'original_candidate_acceptance':'NOT_EXECUTED: QA1 plus possible candidate1 cannot certify candidate once-only initial calibration',
    'QA_attempts':iv['attempt_count'],'candidate_calibration_count_observed':1,
    'native_control_order_verified':iv['order'],'configured_refresh_hz':90.0,
    'native_display_recovered_before_candidate_calibration':True,
    'native_eye_capture_scene_review':eyes,'Meta_record_exit':record_command['exit'],
    'Meta_record_stderr':record_command['stderr'],'Meta_compositor_MP4':'NOT_CREATED',
    'native_source_cleanup':'PASS','native_process_exit_code':w['process_exit_code'],
    'owned_identities':len(w['process_history']),'owned_absence_quit_elapsed_seconds':w['owned_shutdown_samples'][-1]['quit_elapsed_seconds'],
    'owner_meta_preserved':w['owner_meta_preserved'],'forced_cleanup':False,
    'preservation':{'protected':1273,'prior':230,'candidate':8,'Task3_history':787,'all_match':True},
    'limitations':['Exact candidate callback3-to-0 NOT_CAPTURED; public disabled/singletonNone observed separately',
        'Only first postcall physical-to-virtual matrix captured; two subsequent postcall matrix fields NOT_CAPTURED because inherited three-boundary cap was exhausted (QA collection gap, cost0)',
        'Runtime endpoint association is sole endpoint/time/session correlation; public info exposes no exact Kit PID/birth binding',
        'Eye rasters/pose attribution are genuine; calibrated stereoscopic disparity and Meta frontend delivery are not established',
        'Head movement/ego isolation/driver carry/full scientific baseline/desktop-after/edges NOT_EXECUTED'],
    'route_recommendation':'Research review of supported initial-view-before-display lifecycle correction; separately resolve actual selected Meta runtime compositor/frontend capability. No production edit or additional run authorized by this report.'}
write('diagnostic_verdict.json',verdict)
act=e['activation_request']['monotonic'];first=iv['first_display_true'];pre=iv['precall']
report=f'''# Independent controlled initial-view diagnostic: FAIL (partial positive result)

Run `{OUT.name}`, KitPID{w['kit_pid']}. This is an evidence-only diagnostic within owner override1/1; it is not a final Task3 QA verdict. Native initialization/color and safe cleanup passed. Actual Meta frontend/compositor scene delivery remains unproved; the selected runtime rejected public MP4 recording with exit1: `{record_command['stderr'].strip()}`. Classification recommendation: ENVIRONMENT_ERROR for that runtime capability boundary; the cause of the ready frontend remains unknown.

One QA-owned public `schedule_teleport_to_view` was admitted at {pre['monotonic']-act:.3f}s with stable positive int session65537, public head flags196623 (`XRPoseValidityFlags`, int subclass), rigid head/ego.camera matrices, native enabled/viewportTrue/displayFalse, candidate calibration0/owned_anchorFalse and empty public anchor. Exact hashed pure helper and public manifest resolved the existing DriverCamera. Receipt was written before the sole call. Actual public observer orders were -1 and candidate0. At {first['monotonic']-act:.3f}s the order-1 observer recorded displayTrue while candidate count remained0; candidate later made its own count1 calibration and adopted the shared anchor. QA1 and candidate1 remain separate. This supports the ordering hypothesis on this exact stack; it does not certify production once-per-connection or establish all native implementation causality.

Physical-to-virtual changed from actual None to a finite4x4 and public DriverCamera anchor after the QA request. The first postcall native sample at0.812s showed displayTrue/candidate0. Subsequent native samples at7.750/11.984s showed displayTrue/candidate1. All three postcall source snapshots and after-stop comparison preserve exact serialized source, ISO authored/composed100, edit target, paused timeline and ego/camera state. The inherited boundary cap left the latter two physical-transform fields NOT_CAPTURED; this is a QA collection gap, not fabricated repeated data or a new candidate defect.

Both public `hmdLeft` and `hmdRight` LdrColor PNGs are1680x1760 and independently show the cockpit, highway, traffic, trees and mirror. Native capture logs23:18:32Z record left/right world translations30.030/29.970. RGB rasters differ at1,560,628/2,956,800 pixels (see eye_image_review.json); this is content comparison, not a hash-only stereo assertion or calibrated disparity proof. They were captured after candidate1, so retain that attribution. XR reports stereo/opaque, render2x848x880 and output2x1680x1760. Configured Meta VR Glasses refresh90Hz is not achieved FPS; native measured samples are approximately0.26–0.29fps.

CLI sole endpoint[::1]:56124/runtimeid7353741105424947386, public info207.0.0.18.123 and connectedTrue, fresh device Meta VR Glasses90Hz. Correlation is provisional by sole endpoint/time/session; exact process binding is not exposed. No layer RPC was repeated. Meta MP4 was not created; recorder exit1/error preserved, collector explicitly joined. Root's15 frontend observations23:18:15.640–23:18:44.752Z overlap activation23:18:11.584Z through disable23:18:42.048Z and all show ready-screen. The23:19:08 screenshot is occluded and after stop; it is not Meta scene proof. No input/settings were changed by Root.

Ordinary disable request at {e['native_disable_request']['monotonic']-act:.3f}s (stop-by45/max50 respected). Native became inactive; candidate detached the adopted anchor, QA receipt cleared without a second QA detach. Nineteen exact original setting values/types restored, ownership clear, strict source/disk closure/stage close passed. QA update observer1-to-0 and lifecycle observers2-to-0 released. Public extension disabled and singletonNone; exact candidate callback3-to-0 is NOT_CAPTURED after destruction. Native Error/Fatal count0, Kit natural exit0, {len(w['process_history'])} genuinely owned identities/endpoints absent at {w['owned_shutdown_samples'][-1]['quit_elapsed_seconds']:.3f}s after quit, no Hub/force, ownerMeta3308 preserved. Shared-profile scope passed with original raw metadata distinctions retained.

Final hashes preserve1273 protected+230 prior+8 candidate and787 original Task3 evidence files, unchanged branch/HEAD/Task2 ref. Reused141/379 offline proof remains scoped to unchanged candidate. Head movement/ego isolation, genuine driver carry, full scientific baseline, desktop-after and adversarial acceptance are NOT_EXECUTED. No production/vendor/source/test/gate change occurred. Signed: Independent Omniverse QA Agent, {verdict['utc']}.
'''
(OUT/'diagnostic_report.md').write_text(report,encoding='utf-8')
manifest=ROOT/'docs/tasks/active/TASK-0028-xr-task-03-meta-xr-simulator.md'
text=manifest.read_text(encoding='utf-8')
note=f'''\n### QA override1 controlled initial view — {verdict['utc']}\n\nEvidence-only diagnostic `{OUT.relative_to(ROOT).as_posix()}/diagnostic_report.md`: FAIL for unproved Meta compositor/frontend delivery (public record exit1 unsupported runtime), with native initial-view/color and strict source/cleanup PASS. QA1 at13.282s led to actual displayTrue before candidate calibration0 under verified order-1, then candidate1; both genuine eye PNGs show the research scene. Stop30.469s, nineteen settings restored, QA1+2 callbacks released, sourceISO100 exact, naturalKit0/31owned absent7.875s, ownerMeta preserved. Exact candidate3-to-0 and two later transform fields NOT_CAPTURED. This is not candidate acceptance or terminal override QA; prior failures/counters stay intact. No further launch authorized by QA.\n\n'''
boundary='## 11. Orchestrator routing decision'
assert text.count(boundary)==1
text=text.replace(boundary,note+boundary,1);manifest.write_text(text,encoding='utf-8')
print(json.dumps({'diagnostic':'FAIL','native_initial_view_color':'PASS','report':str(OUT/'diagnostic_report.md'),'natural_exit':w['process_exit_code'],'owned_absent':w['all_owned_absent_within_30s'],'preservation':'PASS'}))
