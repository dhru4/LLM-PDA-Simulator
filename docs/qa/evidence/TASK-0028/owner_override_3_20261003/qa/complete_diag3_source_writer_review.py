"""Complete detached saved-value attribution, without native/scientific execution."""
from datetime import datetime, timezone
import hashlib
import json
import math
from pathlib import Path
import re

BASE=Path(__file__).resolve().parent
OUT=BASE/'diag3_source_value_review'
ROOT=Path('D:/ov/LLM-PDA-Simulator')
RUN=BASE/'idle_navigation_diagnostic_3/runs/20261004T045557639395Z-cfb746352e384e5fbffe29e18813807d'
receipt=json.loads((OUT/'detached_diff_receipt.json').read_text(encoding='utf-8'))
for row in receipt.values():assert hashlib.sha256(Path(row['path']).read_bytes()).hexdigest()==row['sha256']
controller=ROOT/'extension/llm_pda.simulator/llm_pda_simulator/ego_controller.py'
adapter=ROOT/'app_exts/llmpda.xr.meta_simulator/llmpda_xr_meta_simulator/extension.py'
physx=Path('D:/ov/kit-app-template-llmpda-1103/_build/windows-x86_64/release/extscache/omni.physx-110.3.2+110.3.0.wx64.r.cp312.u7f4/docs/index.rst')
source=controller.read_text(encoding='utf-8');native_docs=physx.read_text(encoding='utf-8')
assert 'self.accel_attr.Set(float(accelerator))' in source
assert 'writing the results back to the USD stage' in native_docs
adapter_text=adapter.read_text(encoding='utf-8')
assert '.Set(' not in adapter_text and '.Save(' not in adapter_text and 'ExportToString' not in adapter_text
config=json.loads((ROOT/'scenarios/ego_automation_test.json').read_text(encoding='utf-8'))['ego']
values={}
for label in ('reference_motion','xr_motion'):
    added=[line[1:] for line in receipt[label]['changed_values'] if line.startswith('+')]
    velocity=next(line for line in added if 'vector3f physics:velocity =' in line)
    components=[float(v) for v in re.search(r'\(([^)]+)\)',velocity).group(1).split(',')]
    accelerator=float(next(line for line in added if 'float physxVehicleController:accelerator =' in line).split('=')[1])
    speed=math.hypot(components[0],components[2])*.01
    expected=min(config['max_throttle'],max(0.,config['speed_feedforward']+config['speed_kp_throttle']*(config['target_speed_mps']-speed)))
    values[label]={'authored_velocity':components,'stage_mpu':.01,'velocity_branch_speed_mps':speed,
        'authored_accelerator':accelerator,'existing_config_control_formula_value':expected,
        'observed_formula_residual':accelerator-expected,
        'interpretation':'Raw numerical corroboration of existing writer/config; no tolerance, exact synchronization or numerical-equivalence acceptance is invented.'}
state=json.loads((RUN/'native_evidence.json').read_text(encoding='utf-8'))
result={'signed_by':'Independent Omniverse QA Agent /root/qa','utc':datetime.now(timezone.utc).isoformat(),
    'status':'REVIEW_COMPLETE_SCOPED_NORMAL_WRITER_ATTRIBUTION',
    'scope':'Existing diagnostic3 saved driving interval only; not full migration/scientific trajectory equivalence',
    'exact_diffs':receipt,'prepared_reference_xr_texts_identical':receipt['prepared_identity']['bytes']==0,
    'writer_mapping':[
        {'block':'Ego physxVehicleController:accelerator','authority':str(controller),'lines':'257-280,322-334',
         'actual_values_and_existing_formula':values,'finding':'Existing normal automated control writes the field. Values corroborate its saved target6/feedforward.12/kp.06 and measured velocity branch; no arbitrary-value permission.'},
        {'block':'Ego physics:velocity/angularVelocity, ego orient/translate, four declared PhysX wheel-attachment orient/translate',
         'authority':str(physx),'lines':'12-14',
         'finding':'Documented PhysX simulation writes results back to USD. Actual playing timeline/valid public PhysX ego movement and source declared rigidbody/wheel attachments corroborate these normal runtime outputs; exact post-run numeric source blocks retained in diff receipt.'},
        {'block':'All other authored opinions, driver-local Camera/ISO/edit target, paused XR boundaries and source disk',
         'finding':'Exact prepared whole text equal; no unrelated authored change in either whole driving diff. Actual recorded paused XR/afterstop/service comparisons and frozen disk closure passed. Candidate has no USD attr.Set/save/export path; its settings/native-view calls are separate surfaces, not an authored scientific-source writer.'}],
    'authority_hashes':[{'path':str(p),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in (controller,physx,adapter,ROOT/'scenarios/ego_automation_test.json')],
    'limitations':[
        'No per-write stack trace or simultaneous source/public PhysX sample was captured; PhysX attribution is source/schema-backed inference, not a recorded writer stack.',
        'Reference and XR boundary times/frames differ. Their actual physical/control values are retained, not declared equal merely because properties match.',
        'No bit-identical real-time PhysX trajectory, new tolerance, future arbitrary-value whitelist or full scientific-baseline PASS.',
        'Future changed candidate requires its actual paused and driving source values reviewed independently; this is not a reusable broad source exception.'],
    'cleanup_source_checks':[{'name':r['name'],'passed':r['passed']} for r in state['checks'] if r['name'] in ('source_immutable_after_stop','source_immutable_after_service_shutdown','paused_abort_protected_camera_ISO_edit')],
    'candidate_defect':'AC5 rendered following still FAIL; source review does not repair/waive carry or native clean-log failure.'}
(OUT/'signed_writer_review.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
(OUT/'source_writer_review.md').write_text('''Diagnostic3 moving source review complete — narrow normal-writer attribution.

The complete reference/XR prepared source texts are identical. Exact driving diffs are retained with every actual value. They change only ego velocity/angular velocity, accelerator, ego pose and four declared PhysX wheel poses. Existing EgoController257–280/322–334 authors accelerator using the unchanged saved target/config; authored values corroborate its velocity-based formula (raw residuals recorded, no invented tolerance). Installed PhysX110.3.2 documentation12–14 states that simulation writes results to USD; real playing/valid PhysX movement and declared rigidbody/wheel schemas support attribution of those pose/velocity blocks. This is source-backed attribution, not a recorded per-write stack.

No unrelated authored property, driver-local Camera/ISO/edit-target or paused XR source change was found in these full captures; disk and correctly timed paused stop/service comparisons passed. The adapter has no USD attr.Set/save/export authoring surface. All actual numeric differences remain: sampled reference and XR timings differ, so neither value equality nor a scientific-trajectory PASS follows from property-key matches. No new tolerance, general mutation whitelist or future source exception is introduced. Future corrected candidate observations still need actual-value review.

This resolves the diagnostic3 PENDING review into the above limited finding; it does not waive AC5, the native stop callback error, or required applicable migration baseline. See signed_writer_review.json for exact diff hashes, writer source hashes, actual values and limitations.
''',encoding='utf-8')
print(json.dumps({'status':result['status'],'path':str(OUT/'source_writer_review.md'),'formula_observations':values}))
