"""Summarize completed repair1 diagnostic; no new runtime or test action."""
from datetime import datetime,timezone
import hashlib
import json
from pathlib import Path
import re

ROOT=Path('D:/ov/LLM-PDA-Simulator');HERE=Path(__file__).resolve().parent
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def write(name,value):(HERE/name).write_text(json.dumps(value,indent=2),encoding='utf-8')
run=read(HERE/'current_native_run.json');OUT=Path(run['out'])
data=read(OUT/'native_evidence.json');wrapper=read(OUT/'wrapper.json');cleanup=read(OUT/'delayed_cleanup.json')
scope=read(HERE/'scope_before.json');history=read(HERE/'qa0_immutable_before.json')
for row in scope['rows']:
    row['final_sha256']=sha(ROOT/row['path']);row['final_match']=row['final_sha256']==row['expected']
for row in history:
    row['final_sha256']=sha(ROOT/row['path']);row['match']=row['final_sha256']==row['sha256']
write('scope_after.json',scope);write('qa0_immutable_after.json',history)
checks=[]
def check(name,result):checks.append({'name':name,'passed':bool(result)})
check('scope1273_candidate6_preserved',len(scope['rows'])==1279 and all(r['final_match'] for r in scope['rows']))
check('all37_qa0_files_immutable',len(history)==37 and all(r['match'] for r in history))
snapshots=data['resolution_snapshots']
check('exactly_five_tokens_two_snapshots',len(snapshots)==2 and all(len(s['tokens'])==5 for s in snapshots))
check('public_values_locations_types_collected',all(v['status']=='EXECUTED' for s in snapshots for t in s['tokens'] for v in [t['actual'],t['default'],t['location'],t['default_location'],*t['raw_carb'].values()]))
check('source_and_settings_callback_cleanup_checks',all(c['passed'] for c in data['checks']))
check('nineteen_actual_prior_settings_restored',len(data['settings_before'])==19 and data['settings_before']==data['settings_after'])
check('candidate3_to0',data['candidate_release']['before_count']==3 and data['candidate_release']['after_count']==0 and data['candidate_release']['singleton_released'])
check('qa2_to0',data['qa_release']['before']==2 and data['qa_release']['after']==0)
check('natural_exit_observed',wrapper['termination_kind']=='NATURAL' and wrapper['has_exited'])
check('exact_owned_absence',not cleanup['remaining_owned'] and not cleanup['owned_endpoints'])
check('owner_meta_preserved',wrapper['owner_meta_preserved'])
check('registry_unchanged',cleanup['active_runtime']=='D:\\MetaXR\\meta_openxr_simulator.json' and cleanup['previous_active_runtime'] is None)
check('no_capture_or_media',data['capture_requests']==[])
error_lines=[{'line':i+1,'text':s} for i,s in enumerate((OUT/'kit_run.log').read_text(encoding='utf-8-sig',errors='replace').splitlines()) if re.search(r'\[(Error|Fatal)\]',s,re.I)]
write('raw_error_lines.json',error_lines)
summary={'task_id':'TASK-0028','purpose':'Read-only settings evidence within already-counted repair1, not independent acceptance QA','signed_role':'Independent Omniverse QA Agent /root/qa','signed_utc':datetime.now(timezone.utc).isoformat(),'field_collection_result':'PASS' if all(c['passed'] for c in checks) else 'FAIL','task2_history':'IMMUTABLE','current_task3_acceptance':'FAIL initial QA0 remains; no repaired candidate acceptance executed','new_acceptance_verdict_issued':False,'repair_counter_delta':0,'run':run,'checks':checks,'candidate_start_exception':data['candidate_start_exception'],'public_getter_methods':['get_setting','get_default_setting','get_setting_location','get_default_setting_location'],'snapshots':snapshots,'snapshot_timing':'Same synchronous production try/catch stack, before any await/async restoration','before_profile_prefix':'NOT_EXECUTED by approved observer-order amendment','kit_exit_code':wrapper['process_exit_code'],'natural_exit':wrapper['termination_kind'],'observed_owned_identities':cleanup['examined_count'],'remaining_owned':cleanup['remaining_owned'],'owned_endpoints':cleanup['owned_endpoints'],'forced_cleanup':False,'raw_error_line_count':len(error_lines),'raw_log_sha256':sha(OUT/'kit_run.log'),'rejected_return_inside_production':'Not intercepted; AFTER catch public re-read True/bool with exact location/raw evidence retained. No monkeypatch.','native_enable_requested':False,'capture_input_media_later_acceptance':'NOT_EXECUTED','interpretation':'Observed resolved native paths and values differ from candidate transient write paths after late persistenceFalse. No native cache algorithm or startupFalse repair success inferred.'}
write('diagnostic_summary.json',summary)
print(json.dumps({k:summary[k] for k in ('field_collection_result','current_task3_acceptance','kit_exit_code','natural_exit','observed_owned_identities','remaining_owned','owned_endpoints','raw_error_line_count')},indent=2))
