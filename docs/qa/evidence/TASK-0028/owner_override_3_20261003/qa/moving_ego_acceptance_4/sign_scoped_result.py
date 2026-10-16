"""Detached independent QA signing; no runtime control."""
from datetime import datetime,timezone
import hashlib,json,math,re
from pathlib import Path
ROOT=Path('D:/ov/LLM-PDA-Simulator')
BASE=Path(__file__).resolve().parent
RUN=BASE/'runs/20261004T052806332839Z-aedf1b58d2f140dd8cd5b88af62127e0'
OUT=RUN/'independent_review'
def load(path):return json.loads(Path(path).read_text(encoding='utf-8-sig'))
def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
review=load(OUT/'detached_review.json');state=load(RUN/'native_evidence.json');wrapper=load(RUN/'wrapper.json')
assert not review['failed'] and not review['exceptions'] and not review['native_errors']
assert all(v['passed'] for v in review['cleanup'])
assert wrapper['process_exit_code']==0 and wrapper['termination_kind']=='NATURAL' and not wrapper['forced_termination']
assert wrapper['all_owned_absent_within_30s'] and not wrapper['remaining_owned'] and wrapper['owner_meta_preserved']
diff=(OUT/'xr_motion.diff').read_text(encoding='utf-8')
added=[v[1:] for v in diff.splitlines() if v.startswith('+') and not v.startswith('+++')]
velocity=[float(v) for v in re.search(r'physics:velocity = \(([^)]+)\)',diff).group(1).split(',')]
# Read the added boundary velocity, never the removed zero baseline.
velocity=[float(v) for v in re.search(r'\(([^)]+)\)',next(v for v in added if 'physics:velocity =' in v)).group(1).split(',')]
accelerator=float(next(v for v in added if 'physxVehicleController:accelerator =' in v).split('=')[1])
cfg=load(ROOT/'scenarios/ego_automation_test.json')['ego']
speed=math.hypot(velocity[0],velocity[2])*.01
formula=min(cfg['max_throttle'],max(0.,cfg['speed_feedforward']+cfg['speed_kp_throttle']*(cfg['target_speed_mps']-speed)))
controller=ROOT/'extension/llm_pda.simulator/llm_pda_simulator/ego_controller.py'
physx=Path('D:/ov/kit-app-template-llmpda-1103/_build/windows-x86_64/release/extscache/omni.physx-110.3.2+110.3.0.wx64.r.cp312.u7f4/docs/index.rst')
adapter=ROOT/'app_exts/llmpda.xr.meta_simulator/llmpda_xr_meta_simulator/extension.py'
assert 'self.accel_attr.Set(float(accelerator))' in controller.read_text(encoding='utf-8')
assert 'writing the results back to the USD stage' in physx.read_text(encoding='utf-8')
adapter_text=adapter.read_text(encoding='utf-8')
assert all(v not in adapter_text for v in ('.Set(','.Save(','ExportToString'))
writer={'signed_by':'Independent Omniverse QA Agent /root/qa','utc':datetime.now(timezone.utc).isoformat(),
 'status':'REVIEW_COMPLETE_SCOPED_NORMAL_WRITER_ATTRIBUTION','diff':review['source_diffs'],
 'actual_value_review':'Full diff changes only ego velocity/angularVelocity, accelerator, ego pose and four declared wheel poses. Actual values and schema context independently reviewed; no other authored opinion changed.',
 'controller':{'path':str(controller),'sha256':sha(controller),'lines':'257-280,322-334','velocity':velocity,'authored_accelerator':accelerator,'saved_formula_value':formula,'raw_residual':accelerator-formula},
 'physx':{'path':str(physx),'sha256':sha(physx),'lines':'12-14','interpretation':'Documented simulation USD writeback plus actual playing/valid PhysX samples and declared wheel schemas corroborate these normal outputs.'},
 'adapter':{'path':str(adapter),'sha256':sha(adapter),'no_USD_Set_Save_Export_path':True},
 'limitations':['Source/schema-backed attribution, no per-write stack or simultaneous boundary sample.','Different real-time samples do not establish equal trajectories. Raw residual is diagnostic, no tolerance or key-based arbitrary mutation acceptance.','Full applicable migration baseline remains outstanding.']}
(OUT/'signed_source_writer_review.json').write_text(json.dumps(writer,indent=2),encoding='utf-8')
tier=load(BASE.parent/'tier1_moving_anchor_summary.json')
snapshot=load(BASE.parent.parent/'prior_task3_snapshot.json')
rows=[{'path':v['path'],'expected':v['sha256'],'actual':sha(v['path'])} for v in snapshot['files']]
candidate=[{'path':v['path'],'expected':v['expected'],'actual':sha(ROOT/v['path'])} for v in tier['source_rows']]
assert len(rows)==1932 and all(v['expected']==v['actual'] for v in rows+candidate)
preserve={'utc':datetime.now(timezone.utc).isoformat(),'prior_rows':len(rows),'candidate_rows':len(candidate),'mismatches':[],'prior':rows,'candidate':candidate}
(OUT/'preservation_after_run.json').write_text(json.dumps(preserve,indent=2),encoding='utf-8')
images=[RUN/(label+'_'+eye+'.png') for label in ('carry_before','carry_after','reconnect') for eye in ('hmdLeft','hmdRight')]
result={'status':'PASS','scope':'Candidate-only AC5 carry + explicit reconnect/native/source/cleanup. Not overall Task3 PASS.',
 'signed_by':'Independent Omniverse QA Agent /root/qa','utc':datetime.now(timezone.utc).isoformat(),'run_id':state['run_id'],
 'anchor_digest':tier['expected_anchor_digest'],'root_readiness':tier['root_gate_path'],'independent_offline':str(BASE.parent/'tier1_moving_anchor_summary.json'),
 'assertion_count':len(state['checks']),'failed_assertions':[],'exceptions':[],'native_error_count':0,
 'image_review':'Independently viewed all six genuine captures. Distinct left/right perspectives show colored cockpit/road. Header/pillar/mirror/dashboard remain attached before/after while road markings and trees advance. Reconnect renders the scene again. Capture timestamps are retained; not simultaneous with last pose sample.',
 'images':[{'path':str(p),'sha256':sha(p)} for p in images],
 'motion':review['motion'],'native_anchor':'/World/WizardVehicle1/Vehicle','initial_driver_view':'/World/WizardVehicle1/Vehicle/DriverCamera',
 'candidate_initialization':'Exactly one attempt/view/calibration first connection, cumulative2 after reconnect. No QA setter/navigation/teleport.',
 'source_writer_review':str(OUT/'signed_source_writer_review.json'),
 'source_guards':'Correctly timed XR-only paused/stop/service snapshots exact; authored ISO default/composed100, driver-local camera and edit target exact; frozen disk closure unchanged.',
 'cleanup':review['cleanup'],'candidate_callback_release':state['candidate_release'],'QA_callbacks':'2 to0 per qa_release_receipt.json',
 'shutdown':review['wrapper'],'owned_absence_elapsed_seconds':wrapper['owned_shutdown_samples'][-1]['quit_elapsed_seconds'],
 'preservation':{'prior1932_unchanged':True,'current9_unchanged':True,'path':str(OUT/'preservation_after_run.json')},
 'frontend':'No contemporaneous frontend screenshot in this run; older genuine frontend/manual delivery proof retained separately, not inferred from PNGs.',
 'remaining_NOT_EXECUTED':['Current candidate normal desktop-after','Previously admitted11 saved semantic migration cases + corrected m7 selectedCondition-retention rawNone case'],
 'no_expansion':'No provider/config/adversarial C/P/L campaign, no previous full-suite/manual/reference replay.'}
(RUN/'scoped_carry_reconnect_result.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
(RUN/'qa_report.md').write_text('''PASS — scoped candidate carry/reconnect QA; overall Task3 remains incomplete.

The real PhysX vehicle moved with a fixed public physical head; the native virtual eye moved, and independent BEFORE/AFTER stereo image review shows the cockpit frame/mirror remaining attached while the roadway advances. The candidate alone initialized once, anchored to the exact ego Xform using DriverCamera as initial view. Explicit reconnect rendered both eyes with cumulative initialization/calibration2 and the same three callbacks.

All239 collected assertions and independent cleanup checks passed. Exact paused XR/source/ISO/edit-target/local-camera/disk guards passed. Full moving-source diff values were reviewed against the existing EgoController and documented PhysX USD writeback; this is narrow writer attribution, not numerical trajectory equivalence. No native Error or traceback appeared. Nineteen settings restored; candidate named callbacks3→0, service callback1→0, QA2→0, native inactive, stage closed; natural exit0 and exact owned processes/endpoints absent within30s, owner Meta preserved. Prior1932 evidence/current9 candidates unchanged.

No current frontend pixels were captured in this run; previous actual frontend/manual proof remains separate. Current desktop-after and the already-admitted11 saved migration cases plus corrected m7 rawNone retention case remain NOT_EXECUTED. No broader provider campaign or prior QA replay is authorized by this result. See scoped_carry_reconnect_result.json and independent_review for exact hashes, values, timings and limitations.
''',encoding='utf-8')
print(json.dumps({'status':result['status'],'scope':result['scope'],'path':str(RUN/'qa_report.md'),'owned_absence_s':result['owned_absence_elapsed_seconds'],'preservation':result['preservation'],'formula_raw_residual':accelerator-formula},indent=2))
