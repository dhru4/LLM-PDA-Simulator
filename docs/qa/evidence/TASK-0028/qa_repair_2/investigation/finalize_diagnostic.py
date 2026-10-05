from datetime import datetime,timezone
import hashlib,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=Path('D:/ov/LLM-PDA-Simulator')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(name,obj):(HERE/name).write_text(json.dumps(obj,indent=2),encoding='utf-8')
run=json.loads((HERE/'current_native_run.json').read_text());out=Path(run['out'])
native=json.loads((out/'native_evidence.json').read_text())
wrapper=json.loads((out/'wrapper.json').read_text())
cleanup=json.loads((out/'delayed_cleanup.json').read_text(encoding='utf-8-sig'))
scope=json.loads((HERE/'protected_scope_before.json').read_text())
scope['mismatches']=[]
for row in scope['rows']:
    row['after']=sha(ROOT/row['path'])
    if row['after']!=row['sha256']:scope['mismatches'].append(row['path'])
write('protected_scope_after.json',scope)
history=json.loads((HERE/'prior_qa_immutable_before.json').read_text())
history_rows=[{**r,'after':sha(ROOT/r['path'])} for r in history]
write('prior_qa_immutable_after.json',{'count':len(history_rows),'rows':history_rows,'mismatches':[r['path'] for r in history_rows if r['after']!=r['sha256']]})
assert not scope['mismatches'] and all(r['after']==r['sha256'] for r in history_rows)
assert not cleanup['remaining_owned'] and not cleanup['owned_endpoints'] and wrapper['owner_meta_preserved']
used=HERE/'cleanup_collector_used_run.py';corrected=HERE/'cleanup_collector.py'
compile(corrected.read_text(),str(corrected),'exec')
error=next(r for r in native['cleanup_observations'] if r['name']=='source_after_disable_request')
write('pending_task_serialization_test_error.json',{'classification':'TEST_ERROR','project_cycle_count_delta':0,'runtime_rerun':False,
 'preserved_error':error,'used_helper':str(used),'used_sha256':sha(used),'corrected_helper':str(corrected),'corrected_sha256':sha(corrected),
 'cause':'Cleanup read stored pending asyncio Task in evidence. Primitive plain serializer attempted iteration/__await__, raising RuntimeError before repeated source assertion completed.',
 'correction':'Record only detached type/awaitable_returned metadata for coordination objects; return original awaitable to bounded shielded wait. No native method or production setting changed.',
 'validation':'Syntax compilation only; no runtime execution of corrected helper. Source phase files and subsequent independent cleanup fields remain exact original-run evidence.'})
events=native['iso_events']
notices=events['usd_notices'];film=events['film_iso_events']
timing=film[0]['monotonic']-notices[0]['monotonic'] if notices and film else None
write('iso_public_observations.json',{'run_id':run['run_id'],'before':native['iso_before'],'first_loss':native['first_iso_loss'],
 'after_inactive':native['iso_after_inactive'],'events':events,'first_film_event_delivery_after_first_iso_notice_seconds':timing,
 'timing_interpretation':'Callback delivery ordering only; not mutation time or causal evidence.',
 'exposed_writer':'NOT_IDENTIFIED; both stacks contain observer delivery frames only',
 'source_phases':{label:{'json':str(out/f'source_failure_{label}.json'),'diff':str(out/f'source_failure_{label}.diff'),'json_sha256':sha(out/f'source_failure_{label}.json')} for label in ('iso_loss','after_disable_request','after_native_stop')}})
receipts=json.loads((out/'evidence_write_receipts.json').read_text())
summary={'signed_role':'Independent Omniverse QA Agent /root/qa','signed_utc':datetime.now(timezone.utc).isoformat(),
 'task_id':'TASK-0028','purpose':'Approved passive repair2 investigation, not repaired acceptance/new cycle',
 'diagnostic_collection_result':'PASS','collection_qualification':'Required raw data captured; source-after-disable check serialization TEST_ERROR retained, no rerun','task_acceptance':'FAIL remains from repair1; no repaired verdict issued',
 'run_id':run['run_id'],'kit_pid':wrapper['kit_pid'],'loaded_source_canonical':'FAIL authored ISO100 default cleared; composed ISO100 remains',
 'raw_log':str(out/'kit_run.log'),'raw_log_sha256':sha(out/'kit_run.log'),
 'usd_notices':len(notices),'film_events':len(film),'callback_errors':events['callback_errors'],'overflow':events['overflow'],
 'writer':'UNRESOLVED','source_after_disable_check':'TEST_ERROR retained; exact source serialized facts and diff are captured in independent phase files',
 'actual_native_inactive_after_stop':native['actual_native_inactive'],
 'nineteen_actual_settings_restored':next(r for r in native['cleanup_observations'] if r['name']=='nineteen_actual_targets_restored'),
 'candidate_release':native['candidate_release'],'set_return_observer':native['set_return_observer'],
 'diagnostic_release':native['diagnostic_release'],'qa_release':native['qa_release'],
 'stage_closed':next(r for r in native['cleanup_observations'] if r['name']=='stage_actually_closed'),
 'disk_closure':next(r for r in native['cleanup_observations'] if r['name']=='frozen_disk_closure'),
 'usdutils_closure':next(r for r in native['cleanup_observations'] if r['name']=='loaded_source_usdutils'),
 'natural_exit':wrapper['termination_kind'],'kit_exit_code':wrapper['process_exit_code'],'forced_cleanup':False,
 'owned_identities_absent':cleanup['examined_count'],'remaining_owned':[],'owned_endpoints':[],
 'owner_meta_preserved':True,'active_runtime':cleanup['active_runtime'],'previous_active_runtime':cleanup['previous_active_runtime'],
 'protected_candidate_rows':len(scope['rows']),'previous_qa_files':len(history_rows),'all_hashes_match':True,
 'write_receipt_rows':len(receipts),'write_denials':sum(len(r['denied']) for r in receipts),'maximum_recorded_write_duration_seconds':max(r['elapsed_seconds'] for r in receipts),
 'captures':0,'meta_live_queries':'NOT_EXECUTED','media_head_driver_desktop_edges':'NOT_EXECUTED',
 'new_waivers':False,'project_cycle_increment':0,'next_action':'Research supported public prevention design; no speculative toggle or further launch authorized.'}
write('diagnostic_summary.json',summary)
report=f'''# Signed passive ISO diagnostic — collection complete

Independent Omniverse QA Agent `/root/qa`, {summary['signed_utc']}. Approved repair2 diagnostic only,
not acceptance/new project cycle. **Task acceptance remains FAIL.** Narrow required public ISO/event/control data
were collected; one task-local cleanup serialization TEST_ERROR is retained and corrected without rerun.

Run `{run['run_id']}` / Kit{wrapper['kit_pid']}. Before: root spec present, authored default100.0/float,
composed100.0/float. At first loss and after native stop: spec present, **no authored default**, composed100.0/float.
Raw filmIso stays100.0/float at all three main-update snapshots. Controls remain ignoreSyncFalse/bool,
clearSamplesTrue/bool, restoreFromMetadataFalse/bool, saveUsdAttributesTrue/bool, useUsdAttributesTrue/bool,
useFabricAttributesTrue/bool. These values do not prove a prevention control or authorize toggling one.

Two USD records: first exact exposure:iso changed-info/default, then camera ancestor resync/kind during teardown.
One filmIso CHANGED event is delivered {timing:.3f}s after the first notice. Both Python stacks contain only
`iso_observer.py` callback/stamp frames, on thread{notices[0]['thread']}; no exposed writer. Delivery ordering is
not causal/mutation ordering. No callback errors/truncation/overflow. `iso_public_observations.json` retains
complete typed snapshots, bounded primitive records and per-phase exact serialized source/diff provenance.

First source loss preserved; ordinary stop on next main update. Loaded source residue persists after disable
and stop; no restoration/source save performed. One cleanup row has `RuntimeError: await wasn't used with future`
because the collector stored a pending Task in JSON evidence. Its exact used helper/error are retained in
`pending_task_serialization_test_error.json`; the corrected helper records primitive awaitable metadata instead.
Source-after-disable JSON/diff were written before that error and remain available, while its failed check stays
TEST_ERROR. Other teardown observations continued independently; no missing-field PASS substitution.

Actual native inactive after stop, all19 actual settings restored, ownership clean, candidate3→0/singleton release
and prior-profiler restoration observed; nineteen-return observer restored prior profiler before teardown.
Diagnostic public listeners2→0 and QA2→0 observed; stage close returnedTrue and stage absent. Frozen source disk
closure and loaded/UsdUtils membership agree, while loaded canonical source remains FAIL. Natural Kit code1
preserves the source failure. All31 exact owned identities/endpoints absent, no force; owner Meta3308 and registry
unchanged. All1,279 protected/candidate rows and133 prior QA files match. Evidence-write receipts{len(receipts)},
WinError5 denials{summary['write_denials']}; final lifecycle writes follow the main ledger flush and remain in
native evidence/log. No captures, Meta CLI queries, head/driver/desktop/edges or renderer PASS claim.

Raw log SHA256 `{summary['raw_log_sha256']}`. Return unresolved public/native synchronization boundary to Research.
No further native launch, toggle, patch or exception is approved by this diagnostic; current root counter2/3.
'''
(HERE/'diagnostic_report.md').write_text(report,encoding='utf-8')
print(json.dumps({'collection':'complete','task_acceptance':'FAIL unchanged','owned_remaining':0,'protected_rows':len(scope['rows']),'prior_qa':len(history_rows),'report':str(HERE/'diagnostic_report.md')}))
