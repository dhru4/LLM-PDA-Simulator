"""Read completed evidence only; no native launch/control or prior replacement."""
from pathlib import Path
import json,difflib,hashlib
BASE=Path('D:/ov/LLM-PDA-Simulator/docs/qa/evidence/TASK-0028/owner_override_2_20261003/qa')
run=BASE/'carry_reconnect_2/runs/20261004T031648652801Z-8151e776b29f4bf8b6b80397c8171688'
data=json.loads((run/'native_evidence.json').read_text())
failure=json.loads((run/'source_failure.json').read_text())
rows=[]
for c in data['checks']:
    if c['name'] in ('source_immutable_after_public_factory','source_immutable_after_stop','source_immutable_after_service_shutdown'):
        rows.append({'name':c['name'],'passed':c['passed'],'utc':c['utc'],'facts':c['observed']})
hashes=[r['facts']['source_serializations'] for r in rows]
assert len(rows)==3 and all(h==hashes[0] for h in hashes)
assert failure['current']['source_serializations']==hashes[0]
diffs={}
for row in rows:
    label=row['facts']['label'];pieces=[]
    for path in sorted(set(failure['before_texts'])|set(failure['current_texts'])):
        a=failure['before_texts'].get(path,'');b=failure['current_texts'].get(path,'')
        assert hashlib.sha256(b.encode()).hexdigest()==row['facts']['source_serializations'][path]
        pieces.extend(difflib.unified_diff(a.splitlines(True),b.splitlines(True),fromfile='before/'+path,tofile=label+'/'+path))
    target=run/('reconstructed_'+label+'.diff')
    target.write_text(''.join(pieces))
    diffs[label]={'path':str(target),'sha256':hashlib.sha256(target.read_bytes()).hexdigest(),'provenance':'Reconstructed using final retained full serialization; all three independently recorded phase hashes identical. Original first diff file overwritten, not falsely claimed separately retained.'}
wrapper=json.loads((run/'wrapper.json').read_text())
absence=next(r for r in wrapper['owned_shutdown_samples'] if not r['remaining_owned'] and not r['owned_endpoints'] and not r['ambiguous_endpoints'])
(run/'phase_source_failure_preservation.json').write_text(json.dumps({'phase_rows':rows,'same_serialized_hash_all_three':True,'reconstructed_diffs':diffs,'original_first_diff':'NOT_RETAINED as separate file; primitive phase receipt/hash retained','natural_exit':wrapper['process_exit_code'],'forced':wrapper['forced_termination'],'exact_owned_absence_seconds':absence['quit_elapsed_seconds'],'combined_acceptance_flag':wrapper['all_owned_absent_within_30s'],'combined_flag_reason':'Natural QA assertion exit1 fails required exit0; genuine absence within30 separately observed','owner_preserved':wrapper['owner_meta_preserved'],'classification':'Pending source-backed QA-method attribution; no candidate verdict'},indent=2))
print(json.dumps({'phases':len(rows),'identical_hash':hashes[0],'natural_exit':wrapper['process_exit_code'],'absence_seconds':absence['quit_elapsed_seconds']}))
