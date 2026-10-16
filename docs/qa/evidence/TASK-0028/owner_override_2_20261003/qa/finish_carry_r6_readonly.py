"""Compact post-exit evidence and full-text diffs; no runtime calls/verdict."""
from pathlib import Path
import datetime,difflib,json
B=Path(__file__).parent/'carry_reconnect_6'
out=Path(json.loads((B/'current_native_run.json').read_text())['out'])
s=json.loads((out/'native_evidence.json').read_text()); w=json.loads((out/'wrapper.json').read_text())
records={}
for row in s['public_control_records']:
    records.setdefault(row['label'],[]).append(json.loads((out/row['artifact']).read_text()))
for label,first,last in [('reference','reference_source_prepared','reference_source_running_end'),('xr','xr_source_prepared','xr_source_running_end')]:
    a=records[first][0];b=records[last][0]
    lines=[]
    for layer in sorted(set(a['texts'])|set(b['texts'])):
        lines.extend(difflib.unified_diff(a['texts'].get(layer,'').splitlines(True),b['texts'].get(layer,'').splitlines(True),fromfile=label+'_prepared/'+layer,tofile=label+'_running_end/'+layer))
    (out/('exact_'+label+'_moving_source.diff')).write_text(''.join(lines),encoding='utf-8')
absence=[r for r in w['owned_shutdown_samples'] if not r['remaining_owned'] and not r['owned_endpoints'] and not r['ambiguous_endpoints']]
sampled=[]
for rows in records['running_samples']:
    a,b=rows[0],rows[-1]
    sampled.append({'sample_count':len(rows),'first_sim':a['actual_simulation_time'],'last_sim':b['actual_simulation_time'],
        'first_physx':a['actual_physx'],'last_physx':b['actual_physx'],
        'first_driver_usd_world':a['driver_usd_world'],'last_driver_usd_world':b['driver_usd_world'],
        'first_virtual_left':a.get('scale',{}).get('left_eye',{}).get('virtual_world'),
        'last_virtual_left':b.get('scale',{}).get('left_eye',{}).get('virtual_world')})
summary={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'run_id':w['run_id'],
    'classification':'PENDING_PUBLIC_POSE_SEMANTICS_REVIEW; no candidate verdict from static getter alone',
    'first_runtime_assertion':s['exceptions'][0], 'running_intervals':sampled,
    'natural_exit':w['process_exit_code'],'forced':w['forced_termination'],
    'remaining_owned':w['remaining_owned'],'first_absence_sample':None if not absence else {k:absence[0].get(k) for k in ('quit_elapsed_seconds','post_endpoint_query_monotonic','actual_poll')},
    'raw_combined_exit0_flag':w['all_owned_absent_within_30s'],'raw_shutdown_timeout_flag':w['shutdown_timeout'],
    'owner_preserved':w['owner_meta_preserved'],'profile_scope_valid':w['shared_profile_rows_match'],
    'cleanup_records':[{k:r[k] for k in ('name','passed')} for r in s['cleanup']],
    'source_review':'Full reference/XR diffs saved. PENDING independent authored-value/writer attribution; cleanup paused-source checks encountered playing timeline after assertion, not inferred XR authoring.',
    'reconnect':'NOT_EXECUTED after first assertion','carry_after_image':'NOT_CAPTURED after first assertion',
    'next_native_launch':'HOLD_ROOT_REVIEW'}
(out/'post_exit_summary.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
print(json.dumps({k:summary[k] for k in ('run_id','natural_exit','remaining_owned','first_absence_sample','owner_preserved','profile_scope_valid')},indent=2))
