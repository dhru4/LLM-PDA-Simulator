"""Read-only scoped smoke assessment. No tests, native launch or control."""
import hashlib,json,re
from pathlib import Path
from datetime import datetime,timezone
HERE=Path(__file__).resolve().parent
RUN=HERE/'scale_shutdown_smoke_1/runs/20261004T022954989169Z-3713f364816d47adbd9e21a1a3482631'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
n=read(RUN/'native_evidence.json');w=read(RUN/'wrapper.json');scale=[read(RUN/('scale_observation_'+str(i)+'.json')) for i in range(3)]
q=read(RUN/'qa_release_receipt.json');quit_receipt=read(RUN/'app_quit_call_return.json')
assert not n['exceptions'] and all(c['passed'] for c in n['checks']) and all(c['passed'] for c in n['cleanup'])
assert n['active_end_elapsed']<=50
assert w['process_exit_code']==0 and w['termination_kind']=='NATURAL' and not w['forced_termination']
assert w['all_owned_absent_within_30s'] and not w['remaining_owned'] and w['owner_meta_preserved'] and w['shared_profile_rows_match']
assert q['before']==2 and q['after']==0
assert all(not s['errors'] for s in scale)
log_rows=[]
for name in ('kit_run.log','kit_console.log'):
    text=(RUN/name).read_text(encoding='utf-8',errors='replace')
    actual_errors=[{'line':i,'text':line} for i,line in enumerate(text.splitlines(),1) if re.search(r'\[Error\]|\[Fatal\]|Traceback \(most recent call last\)',line)]
    log_rows.append({'path':str(RUN/name),'sha256':sha(RUN/name),'actual_error_fatal_traceback':actual_errors})
    assert not actual_errors,actual_errors
images=[{'eye':eye,'path':str(RUN/('baseline_'+eye+'.png')),'sha256':sha(RUN/('baseline_'+eye+'.png'))} for eye in ('hmdLeft','hmdRight')]
frontend=RUN/'root_meta_visible_scene.png'
assert frontend.is_file()
scope=read(HERE/'scope_before_scale_native.json');history=read(HERE/'prior1259_and_exact_adapter_admission.json')
assert not scope['failed'] and not history['failed']
last=w['owned_shutdown_samples'][-1]
result={'signed_by':'Independent Omniverse QA Agent /root/qa','signed_utc':datetime.now(timezone.utc).isoformat(),
 'scoped_result':'PASS','scope':'Minimal automated scale/output smoke and current-run cleanup only',
 'overall_Task3':'IN_PROGRESS_NOT_APPROVED; waiting for owner keyboard approval before next input-dependent validation',
 'run_id':RUN.name,'run_path':str(RUN),'active_stop_seconds':n['active_end_elapsed'],'stop_target_seconds':45,'hard_bound_seconds':50,
 'target_note':'Stop observed45.031s, a0.031s scheduling overshoot of target; hard50s guard passed. Original bounds/results are unchanged.',
 'native_checks':len(n['checks']),'light_samples':len(n['samples']),'scale_snapshots':3,'helper_errors':[],
 'scale':{'native_relative':True,'native_factor':1.0,'source_stage_xr_mpu':[scale[0][k]['value'] for k in ('source_mpu','stage_coordinate_mpu','xr_coordinate_mpu')],
 'linear_gain':scale[0]['linear_gain'],'head_physical':scale[0]['head']['physical']['translation'],'head_virtual':scale[0]['head']['virtual_world']['translation'],
 'left_eye_physical':scale[0]['left_eye']['physical']['translation'],'left_eye_virtual':scale[0]['left_eye']['virtual_world']['translation'],
 'right_eye_physical':scale[0]['right_eye']['physical']['translation'],'right_eye_virtual':scale[0]['right_eye']['virtual_world']['translation'],
 'limitation':'Current static coordinate mapping and real scene output established. Dynamic translation-only rendered gain and head/PhysX isolation remain unexecuted; metadata is not a substitute.'},
 'eye_review':{'images':images,'finding':'QA directly inspected both1680x1760 genuine color rasters: cockpit/windscreen, highway, lane traffic, roadside trees and rearview mirror; distinct camera viewpoints. Public eye descriptors/capture names, not hash differences alone, supply eye attribution.'},
 'frontend_review':{'path':str(frontend),'sha256':sha(frontend),'finding':'QA directly inspected Root supported contemporaneous Meta screenshot: active colored scene, Meta VR Glasses, Left eye,90fps configured. Actual output continuity/measured90fps not claimed; earlier startup no-frame warning preserved separately.'},
 'cleanup':[{k:c[k] for k in ('name','passed','utc')} for c in n['cleanup']],
 'qa_release':q,'actual_quit_interval':quit_receipt,'process':{'natural_exit':0,'forced':False,'owned_history_count':len(w['process_history']),
 'all_owned_absent_seconds':last['quit_elapsed_seconds'],'owned_endpoints':last['owned_endpoints'],'ambiguous_endpoints':last['ambiguous_endpoints'],
 'owner_meta_preserved':True,'shared_profile_rows_match':True,'identity_collector_joined':w['identity_collector_joined']},
 'logs':log_rows,'preservation':{'protected':1273,'prior':230,'current_candidate':9,'historical_Task3':1259,'mismatches':0},
 'not_executed':['Corrected dynamic translation-only rendered metric gain','Head-only actual PhysX body isolation','Vehicle-carried driver view','Reconnect/tracking-loss edges','Remaining already-required scientific/config/provider/lifecycle baseline','Final current-candidate desktop-after'],
 'manual_approval_required':'One monitored translation-only check: on genuine frontend scene cue, focus scene, hold W about2 seconds, release and keep orientation/position unchanged while observations/captures complete. No arrow/mouse rotation, device/rate/movement-speed changes. Await explicit owner approval and Root dispatch before launch or prompt.',
 'history':'Original3/3 TRIPPED and extra1 FAIL preserved. Same additional cycle2 active; no new cycle, final PASS or commit.'}
(RUN/'scoped_smoke_result.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
(RUN/'qa_smoke_report.md').write_text('''# Scoped automated smoke: PASS

Independent Omniverse QA Agent /root/qa. Task3 overall remains IN_PROGRESS, not accepted. Current owner additional cycle2 only.

Run20261004T022954989169Z-3713f364816d47adbd9e21a1a3482631 passed180 checks, three supported public scale snapshots and strict source/ISO/settings/callback cleanup. Native relativeTrue/factor1.0; source, stage and XR MPU all0.01. Physical-to-virtual row gains are100.0000000000001/100/100.0000000000001, retaining raw floating residuals. Physical eye±0.03 maps to virtual eye33/27 at the30-unit anchor; public head/virtual descriptors are finite/valid. These facts and actual native/Meta scene establish current scale mapping, not dynamic translation gain acceptance.

QA directly reviewed both genuine1680x1760 color images and Root's actual Meta frontend scene screenshot: cockpit/highway/traffic/trees/rearview scene. Earlier startup no-frame warning remains preserved;90Hz is configured, not measured FPS. No keyboard input or QA setter/teleport occurred.

Native stop was45.031s (target45, hard50 passed). Native inactive, original19 settings restored, named candidate callbacks3→0, QA2→0, source/disk closure and stage-close passed. Kit exited naturally0,33 exact owned birth identities/endpoints were absent5.016s from the conservative tiny pre-call marker; owner Meta27884 and shared profile rows preserved. No native Error/Fatal/actual exception traceback; deprecation source-code lines containing traceback.format_stack are not exception traceback evidence. No new exceptions/waivers or forced cleanup.

Independent154 gate/full384 units/validators/builds/eight dry-runs PASS. Final independent file admission matches1273 protected+230 prior+9 candidate and1259 historical Task3 rows. Earlier failures remain unchanged; this observation does not rewrite their causes/verdicts.

STOP at owner keyboard approval boundary. The next needed input is a separately approved monitored translation-only W hold/release with orientation unchanged. No launch or prompt until explicit approval. Dynamic translation/head-PhysX isolation, carry/reconnect/remaining existing full runtime baseline/final desktop-after are NOT_EXECUTED. No overall PASS/commit or new cycle.
''',encoding='utf-8')
print(json.dumps({'scoped_result':'PASS','report':str(RUN/'qa_smoke_report.md'),'overall':'IN_PROGRESS_AWAIT_OWNER_KEYBOARD_APPROVAL','shutdown_seconds':last['quit_elapsed_seconds']}))
