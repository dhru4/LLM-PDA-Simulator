"""Post-exit signed scoped evidence. No native execution/source repair."""
from pathlib import Path
import datetime,difflib,hashlib,json,re
B=Path(__file__).parent/'carry_reconnect_7'
out=Path(json.loads((B/'current_native_run.json').read_text())['out'])
s=json.loads((out/'native_evidence.json').read_text());w=json.loads((out/'wrapper.json').read_text())
records={}
for row in s['public_control_records']:
    p=out/row['artifact']
    assert hashlib.sha256(p.read_bytes()).hexdigest()==row['sha256']
    records.setdefault(row['label'],[]).append(json.loads(p.read_text()))
for label,first,last in [('reference','reference_source_prepared','reference_source_running_end'),('xr','xr_source_prepared','xr_source_running_end')]:
    a=records[first][0];b=records[last][0];lines=[]
    for layer in sorted(set(a['texts'])|set(b['texts'])):
        lines.extend(difflib.unified_diff(a['texts'].get(layer,'').splitlines(True),b['texts'].get(layer,'').splitlines(True),fromfile=label+'_prepared/'+layer,tofile=label+'_running_end/'+layer))
    (out/('exact_'+label+'_moving_source.diff')).write_text(''.join(lines),encoding='utf-8')
x=records['running_samples'][1];a,b=x[0],x[-1]
absent=[r for r in w['owned_shutdown_samples'] if not r['remaining_owned'] and not r['owned_endpoints'] and not r['ambiguous_endpoints']]
log=(out/'kit_run.log').read_text(encoding='utf-8',errors='replace')
capture_lines=[{'line':i+1,'text':line} for i,line in enumerate(log.splitlines()) if any(t in line for t in ('Schedule display capture:','Schedule capture display device pose:','Schedule capture left eye pose:','Schedule capture right eye pose:'))]
(out/'capture_pose_log_excerpt.json').write_text(json.dumps(capture_lines,indent=2),encoding='utf-8')
images=[{'path':str(out/(label+'_'+eye+'.png')),'sha256':hashlib.sha256((out/(label+'_'+eye+'.png')).read_bytes()).hexdigest()} for label in ('carry_before','carry_after') for eye in ('hmdLeft','hmdRight')]
result={'verdict':'FAIL','scope':'AC5 vehicle-carried driver view on unchanged metric-scale candidate; scoped independent Tier3 finding, no final release approval',
    'signed_by':'Independent Omniverse QA Agent /root/qa','utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
    'run_id':w['run_id'],'classification_recommendation':'API_ASSUMPTION_ERROR',
    'first_failure':'actual_virtual_eye_travel','actual_physics_first':a['actual_physx'],'actual_physics_last':b['actual_physx'],
    'public_driver_world_first':a['driver_xr_public_world'],'public_driver_world_last':b['driver_xr_public_world'],
    'virtual_left_first':a['scale']['left_eye']['virtual_world'],'virtual_left_last':b['scale']['left_eye']['virtual_world'],
    'physical_head_stationary':all(r['scale']['head']['physical']['matrix']==a['scale']['head']['physical']['matrix'] for r in x),
    'driver_local_unchanged':all(r['driver_local']==a['driver_local'] for r in x),
    'iso_authored100_unchanged':all(r['iso']==a['iso'] for r in x),
    'actual_sim_first':a['actual_simulation_time'],'actual_sim_last':b['actual_simulation_time'],'samples':len(x),
    'images':images,'independent_visual_review':'Both AFTER eyes show cockpit beams, dashboard and mirrors displaced relative to the fixed view; road visible in rearview before is absent after. Public driver-world/PhysX motion and unchanged head/capture poses corroborate failure to preserve driver placement. Image captures occur after last running sample, not simultaneously.',
    'capture_requests':s['capture_requests'],
    'native_log_error_rows':[{'line':i+1,'text':line} for i,line in enumerate(log.splitlines()) if re.search(r'\[(Error|Fatal)\]',line)],
    'natural_exit':w['process_exit_code'],'forced':w['forced_termination'],'remaining_owned':w['remaining_owned'],
    'first_owned_endpoint_absence':None if not absent else {k:absent[0].get(k) for k in ('quit_elapsed_seconds','post_endpoint_query_monotonic','actual_poll')},
    'raw_combined_exit0_flag':w['all_owned_absent_within_30s'],'raw_shutdown_timeout_flag':w['shutdown_timeout'],
    'process_interpretation':'Natural assertion exit1 retains failed exit0 predicate; actual owned/endpoint disappearance is recorded independently, not called exit0 PASS.',
    'owner_preserved':w['owner_meta_preserved'],'profile_scope_valid':w['shared_profile_rows_match'],
    'cleanup':[{'name':r['name'],'passed':r['passed']} for r in s['cleanup']],
    'cleanup_limits':'Early assertion left ordinary trial playing until public teardown. Paused-source comparison failed on legitimate moving phase and logger snapshot precedes teardown abort; retained observation faults, not inferred new source/production defects.',
    'moving_source_attribution':'PENDING independent exact authored-value/writer review from complete reference/XR raw texts/diffs. Same keys/file existence never source PASS.',
    'not_executed':['Explicit reconnect after failure','Remaining applicable saved-case runtime baseline','Current final desktop-after'],
    'route':'Root/Research supported driver-anchor follow contract review; QA performs no production fix or new launch without dispatch.'}
(out/'scoped_carry_verdict.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
(out/'qa_carry_report.md').write_text(f'''FAIL — AC5 vehicle-carried driver view.

Real running PhysX and the public XR driver-world matrix moved during seven samples ({a['actual_simulation_time']:.3f}–{b['actual_simulation_time']:.3f}s), but the virtual eye and native capture pose stayed at the initial location with the physical head unchanged. Independently reviewed both genuine eye pairs: cockpit/mirrors/dashboard move relative to the fixed view, rather than preserving the driver placement. AFTER captures are later than the last sample. Recommended classification: API_ASSUMPTION_ERROR; exact implementation/native cause requires Root/Research review.

Natural assertion exit {w['process_exit_code']}, no forced termination; owned processes/endpoints eventually absent and owner Meta/profile preserved. See scoped_carry_verdict.json for exact bounded observations and raw failed combined exit0 flags. Native inactive, settings restoration, named subscriptions and disk closure are recorded independently. Paused-source and pre-abort logger collection faults remain explicit; no source-authoring defect inferred from a playing trial.

Complete source texts and exact reference/XR diffs are retained for blocking value/writer attribution. Reconnect, remaining applicable runtime baseline and final desktop-after are NOT_EXECUTED after this failure. Prior scoped stereo/head/scale successes and all failed QA attempts remain preserved. No further native launch or production edit by QA.

Signed: Independent Omniverse QA Agent /root/qa, {result['utc']}.
''',encoding='utf-8')
print(json.dumps({k:result[k] for k in ('verdict','run_id','natural_exit','first_owned_endpoint_absence','owner_preserved')},indent=2))
