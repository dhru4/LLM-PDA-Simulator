"""Sign completed controlled diagnostic; no native activity or candidate edits."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re

BASE=Path(__file__).resolve().parent
DIR=BASE/'idle_navigation_diagnostic_3'
OUT=Path(json.loads((DIR/'current_native_run.json').read_text(encoding='utf-8'))['out'])
ROOT=Path('D:/ov/LLM-PDA-Simulator')
state=json.loads((OUT/'native_evidence.json').read_text(encoding='utf-8'))
wrapper=json.loads((OUT/'wrapper.json').read_text(encoding='utf-8'))
records={r['label']:r for r in state['public_control_records']}
def read_record(label):
    r=records[label];path=OUT/r['artifact']
    assert hashlib.sha256(path.read_bytes()).hexdigest()==r['sha256']
    return json.loads(path.read_text(encoding='utf-8'))
samples=read_record('running_samples')
timing=read_record('current_public_timing_members')
paused=read_record('paused_refresh_delivery')
failed=[r for r in state['checks'] if not r['passed']]
assert failed[0]['name']=='actual_virtual_eye_travel'
nav=state['controlled_navigation']
assert nav['deliveries']==nav['attempts']==nav['calls']==54 and nav['owned_handle_count']==0
assert nav['loss'] is None and nav['error'] is None and nav['unsubscribe_error'] is None
absence=next(r for r in wrapper['owned_shutdown_samples'] if not r['remaining_owned'] and not r['owned_endpoints'] and not r['ambiguous_endpoints'])
assert wrapper['has_exited'] and not wrapper['forced_termination'] and not wrapper['remaining_owned'] and wrapper['owner_meta_preserved']
assert all(r['passed'] for r in state['cleanup'])
source_rows=json.loads((BASE.parent/'source_before.json').read_text(encoding='utf-8-sig'))
source_result=[dict(row,actual=hashlib.sha256((ROOT/row['path']).read_bytes()).hexdigest()) for row in source_rows]
assert len(source_result)==9 and all(r['actual']==r['sha256'] for r in source_result)
snapshot=json.loads((BASE.parent/'prior_task3_snapshot.json').read_text(encoding='utf-8-sig'))
prior_mismatches=[]
for row in snapshot['files']:
    path=Path(row['path'])
    actual=hashlib.sha256(path.read_bytes()).hexdigest() if path.is_file() else None
    if actual!=row['sha256']:prior_mismatches.append({'path':str(path),'expected':row['sha256'],'actual':actual})
assert snapshot['count']==len(snapshot['files'])==1932 and not prior_mismatches
images=[{'path':str(OUT/(phase+'_'+eye+'.png')),'sha256':hashlib.sha256((OUT/(phase+'_'+eye+'.png')).read_bytes()).hexdigest(),
    'phase':phase,'eye':eye} for phase in ('carry_before','carry_after') for eye in ('hmdLeft','hmdRight')]
log=(OUT/'kit_run.log').read_text(encoding='utf-8',errors='replace')
errors=[{'line':i+1,'text':line} for i,line in enumerate(log.splitlines()) if re.search(r'\[(Error|Fatal)\]',line)]
result={'signed_by':'Independent Omniverse QA Agent /root/qa','utc':datetime.now(timezone.utc).isoformat(),
    'scope':'One unchanged-candidate controlled diagnostic; not repaired-candidate acceptance',
    'diagnostic_collection':'PASS','zero_navigation_carry_hypothesis':'FAIL','persisting_original_criterion':'AC5 FAIL',
    'classification':'API_ASSUMPTION_ERROR_ZERO_NAVIGATION_HYPOTHESIS_NOT_EFFECTIVE',
    'raw_status':state['status'],'run_id':wrapper['run_id'],'first_failure':failed[0],
    'timing_members':timing,'paused_delivery':paused,'final_subscription':nav,
    'running_summary':[{'utc':sample['utc'],'time_s':sample['actual_simulation_time'],
        'actual_physx':sample['actual_physx'],'driver_usd_world':sample['driver_usd_world'],
        'driver_xr_public_world':sample['driver_xr_public_world']} for sample in (samples[0],samples[-1])],
    'sample_count':len(samples),
    'images':images,'capture_requests':state['capture_requests'],
    'image_review':'All four genuine images independently viewed. Colored stereo cockpit/highway initially. AFTER both eyes show large cockpit/dashboard/pillar/mirror displacement while physical head and driver-local camera stayed unchanged; driver-follow remains unproven/failed. Image capture occurs after last running sample; no simultaneous-pose claim.',
    'guards':'Existing exact physical head, driver-local camera, ISO/edit target, one initial view, whole paused source and source disk guards passed.',
    'moving_source_writer_attribution':state['moving_source_review'],
    'moving_source_limit':'PENDING_REVIEW_AFTER_NATIVE_EXIT is blocking for scientific/source acceptance; matching mutation keys is not value/writer equivalence. Raw full records retained; no source/scientific PASS inferred.',
    'cleanup':[{'name':r['name'],'passed':r['passed']} for r in state['cleanup']],
    'natural_exit':wrapper['process_exit_code'],'forced':wrapper['forced_termination'],
    'first_actual_owned_absence':{k:absence[k] for k in ('quit_elapsed_seconds','post_endpoint_query_monotonic','actual_poll')},
    'raw_exit0_combined_flag':wrapper['all_owned_absent_within_30s'],'raw_shutdown_timeout':wrapper['shutdown_timeout'],
    'shutdown_interpretation':'Natural assertion exit1; exact owned processes/endpoints absent within30s. Raw combined exit0 predicate FAIL retained; not a natural0 PASS or process leak.',
    'owner_meta_preserved':wrapper['owner_meta_preserved'],'profile_scope_valid':wrapper['shared_profile_rows_match'],
    'native_error_rows':errors,'source9':source_result,
    'prior_task3_preservation':{'count':1932,'mismatches':prior_mismatches},
    'reuse':'Old154 explicit trusted91ca90 digest and existing r7 complete partial XR-off reference; no gate/reference/prior-QA rerun.',
    'not_executed':['Reconnect','Current final desktop-after','Remaining applicable migration baseline'],
    'full_task_acceptance':'NOT_ISSUED; prior AC5 failure remains',
    'next':'Hold further native and production activity for Root/Research result review. No new cycle or production correction inferred.'}
(OUT/'signed_diagnostic_result.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
(OUT/'qa_diagnostic_report.md').write_text(f'''Diagnostic3 evidence collection PASS; controlled zero-navigation carry hypothesis FAIL.

Direct installed `XRCoreEventType.pre_sync_update`, order−1, delivered54 matching typed events and54 successful all-zero navigation calls without callback loss/error. Three initial paused calls preserved exact source/head/one-initial-view guards. During genuine saved-case PhysX movement, the public virtual left eye stayed [33,182,−64]; both independently reviewed AFTER images show displaced cockpit/dashboard/pillars/mirror relative to BEFORE. This supported phase/call experiment did not recover original AC5 driver-view following. No production correction or final acceptance is implied.

All independent cleanup checks passed: diagnostic subscription1→0 before stop, actual post-ABORT logger, native inactive,19settings restoration, candidate named3→0/public disable, service cleanup, paused source/ISO, disk closure and stage close. Natural assertion exit1; genuine owned processes/endpoints first absent at{absence['quit_elapsed_seconds']:.3f}s, owner Meta preserved, no forced termination. Raw combined exit0/shutdown flags remain failed. Nine candidate hashes and1932 prior evidence hashes match. Native Error/Fatal rows: {len(errors)}.

Driving source-value/writer attribution remains PENDING_REVIEW; no equivalence PASS from mutation-key matching. AFTER captures occur later than the last driving sample. No reference/gate/prior-QA rerun, reconnect, final desktop or remaining applicable baseline was executed. Hold further launches/production for Root review, same owner additional3.

Signed Independent Omniverse QA Agent /root/qa, {result['utc']}.
''',encoding='utf-8')
print(json.dumps({'report':str(OUT/'qa_diagnostic_report.md'),'collection':result['diagnostic_collection'],
    'hypothesis':result['zero_navigation_carry_hypothesis'],'first_absence_seconds':absence['quit_elapsed_seconds'],
    'native_error_rows':len(errors),'candidate_match':9,'prior_match':1932}))
