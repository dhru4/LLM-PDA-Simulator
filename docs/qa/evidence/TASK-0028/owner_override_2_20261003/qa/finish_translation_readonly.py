"""Read-only phase assessment. No runtime controls or tests."""
import json,math,re,hashlib
from pathlib import Path
from datetime import datetime,timezone
HERE=Path(__file__).resolve().parent
RUN=HERE/'translation_observation_1/runs/20261004T025009834885Z-4d75b98230214121a20b33105125bea2'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
n=read(RUN/'native_evidence.json');w=read(RUN/'wrapper.json');before=read(RUN/'baseline_phase.json');after=read(RUN/'translation_phase.json')
assert not n['exceptions'] and all(r['passed'] for r in n['checks']) and all(r['passed'] for r in n['cleanup'])
assert w['process_exit_code']==0 and w['all_owned_absent_within_30s'] and w['owner_meta_preserved'] and w['shared_profile_rows_match'] and not w['forced_termination']
physical=[after['scale']['head']['physical']['translation'][i]-before['scale']['head']['physical']['translation'][i] for i in range(3)]
virtual=[after['scale']['head']['virtual_world']['translation'][i]-before['scale']['head']['virtual_world']['translation'][i] for i in range(3)]
matrix=before['scale']['physical_to_virtual']
predicted=[sum(physical[i]*matrix[i][j] for i in range(3)) for j in range(3)]
assert before['world']==after['world'] and [r[:3] for r in before['native']['head']['matrix'][:3]]==[r[:3] for r in after['native']['head']['matrix'][:3]]
rows=[]
for name in ('kit_run.log','kit_console.log'):
    errors=[{'line':i,'text':line} for i,line in enumerate((RUN/name).read_text(encoding='utf-8',errors='replace').splitlines(),1) if re.search(r'\[Error\]|\[Fatal\]|Traceback \(most recent call last\)',line)]
    rows.append({'path':str(RUN/name),'sha256':sha(RUN/name),'raw_errors':errors})
    assert len(errors)==4 and all('[omni.physx.plugin]' in r['text'] and ('did not locate any objects' in r['text'] or 'getRigidBodyTransformation' in r['text']) for r in errors)
images=[{'phase':p,'eye':eye,'path':str(RUN/(p+'_'+eye+'.png')),'sha256':sha(RUN/(p+'_'+eye+'.png'))} for p in ('baseline','translation') for eye in ('hmdLeft','hmdRight')]
ack=read(RUN/'translation_completed.json');last=w['owned_shutdown_samples'][-1]
result={'signed_by':'Independent Omniverse QA Agent /root/qa','signed_utc':datetime.now(timezone.utc).isoformat(),
 'scoped_observable_result':'PASS','scope':'Unconfounded ordinary head translation, visible both-eye scene response, coordinate metric mapping and independent cleanup; not full Task3 acceptance',
 'overall':'IN_PROGRESS; no new cycle/overall PASS/commit','run_path':str(RUN),'owner_acknowledgement':ack,
 'physical_delta':physical,'virtual_delta_stage_units':virtual,'matrix_predicted_delta_stage_units':predicted,
 'raw_mapping_residual':[virtual[i]-predicted[i] for i in range(3)],'norm_gain':math.sqrt(sum(x*x for x in virtual))/math.sqrt(sum(x*x for x in physical)),
 'metric_interpretation':'Recorded physical descriptors under documented metre contract, virtual descriptors in sourceMPU.01 stage units: corrected metric1:1 relationship. Raw representation residuals retained, no fabricated precision/tolerance or measured keyduration.',
 'orientation_unchanged':True,'source_iso_ego_camera_world_paused_unchanged':True,
 'native_eye_review':{'images':images,'finding':'QA directly inspected before/after both1680x1760 eye rasters. Before cockpit frame/mirror/highway; after forward roadway with larger nearby traffic and cockpit frame absent, corresponding to forward head movement, not vehicle control.'},
 'actual_physx_isolation':'NOT_CAPTURED: both optional paused get_rigidbody_transformation queries returned ret_valFalse; no physics initialized/stepped',
 'qa_collection_gap':{'classification':'TEST_ERROR','raw_logs':rows,'attribution':'Two exact paired native PhysX Error events align with the only two synchronous QA body_read calls at baseline02:50:44 and translation02:52:56 returning ret_valFalse. Reader unavailable in paused state; no candidate/physics behavior defect inferred.',
 'strict_log_gate':'Not relabeled zero-errors/PASS and no waiver/pattern change. Raw errors remain preserved; future dynamic-reader use only after normal simulation starts in the already-required carry fixture.'},
 'active_elapsed':n['active_end_elapsed'],'cleanup':[{k:r[k] for k in ('name','passed','utc')} for r in n['cleanup']],
 'qa_release':read(RUN/'qa_release_receipt.json'),'process':{'natural_exit':0,'all_owned_absent_seconds':last['quit_elapsed_seconds'],'owned_birth_count':len(w['process_history']),'remaining':w['remaining_owned'],'owned_endpoints':last['owned_endpoints'],'owner_preserved':True,'forced':False},
 'remaining':['Actual dynamic PhysX/carry','Explicit reconnect/tracking-loss edges','Remaining already-required affected baseline runtime cases','Final desktop-after'],
 'scope_clarification':'Owner states viewpoint moved while vehicle stayed; this is expected view isolation in paused test. No vehicle-control fix/new feature authorized.'}
(RUN/'scoped_translation_result.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
(RUN/'qa_translation_report.md').write_text('''# Scoped translation observations: PASS; paused PhysX collection gap retained

Signed Independent Omniverse QA Agent /root/qa. Same additional cycle2, Task3 overall IN_PROGRESS, not release/manual readiness.

Owner acknowledged W moved the viewpoint while the vehicle stayed. This is paused head-view isolation, not a vehicle-control defect/request. Physical head delta z=-5.211097717285156 maps to virtual stage delta z=+521.1097717285156, norm gain100, at source/stage/XR MPU.01. Orientation is unchanged; raw matrix prediction residuals are recorded. QA directly reviewed all four before/after genuine1680x1760 eye images: cockpit/highway before, advanced roadway viewpoint after. Root actual frontend observations and owner input acknowledgement are preserved, with no fabricated key duration. Source/ISO100/authored ego-camera/world and paused timeline stayed exact.

**Four actual native Error rows** (also duplicated in console) are preserved. They form two pairs at02:50:44 and02:52:56, corresponding to the ONLY two optional QA public paused-body queries; both returned ret_valFalse. This is TEST_ERROR/NOT_CAPTURED observation methodology, not proven production defect or a waived/zero-error log gate. No physics initialization, step or fallback was performed. Independent actual PhysX isolation is not claimed; the existing later normal-motion fixture must supply it.

Active150.796s within180. Native inactive,19setting restoration, candidate named3→0/QA2→0, source disk closure and stage-close passed. Kit exited naturally0;31 exact owned birth identities/endpoints absent3.344s from conservative actual-call marker, owner Meta/shared profiles retained. No forced cleanup. Existing154/full384 proof is reusable on unchanged source; no full scientific or final desktop-after inference. Remaining carry/reconnect/affected runtime baseline checks are NOT_EXECUTED, pending reviewed existing fixture. No new repair/cycle/feature or further manual input authority.
''',encoding='utf-8')
print(json.dumps({'scoped_observable':'PASS','collection_gap':'TEST_ERROR_PAUSED_PHYSX_NOT_CAPTURED','report':str(RUN/'qa_translation_report.md'),'shutdown_seconds':last['quit_elapsed_seconds']}))
