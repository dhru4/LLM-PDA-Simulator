"""Completed first phase attempt only; no native/candidate/release verdict."""
from pathlib import Path
import datetime,hashlib,json,re
B=Path(__file__).parent/'idle_navigation_diagnostic_1'
O=Path(json.loads((B/'current_native_run.json').read_text())['out'])
s=json.loads((O/'native_evidence.json').read_text());w=json.loads((O/'wrapper.json').read_text())
assert s['controlled_navigation']['deliveries']==s['controlled_navigation']['calls']==0
absence=[r for r in w['owned_shutdown_samples'] if not r['remaining_owned'] and not r['owned_endpoints'] and not r['ambiguous_endpoints']]
records={r['label']:r for r in s['public_control_records']}
envelope=(datetime.datetime.fromisoformat(records['paused_refresh_delivery']['utc'])-datetime.datetime.fromisoformat(records['pre_refresh_scale']['utc'])).total_seconds()
log=(O/'kit_run.log').read_text(encoding='utf-8',errors='replace')
rows=json.loads((B.parent.parent/'source_before.json').read_text(encoding='utf-8-sig'))
root=Path('D:/ov/LLM-PDA-Simulator')
source=[dict(r,actual=hashlib.sha256((root/r['path']).read_bytes()).hexdigest()) for r in rows]
assert len(source)==9 and all(r['actual']==r['sha256'] for r in source)
result={'signed_by':'Independent Omniverse QA Agent /root/qa','utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
 'scope':'One unchanged-candidate controlled diagnostic; not downstream Task3 QA acceptance',
 'diagnostic_collection':'FAIL_INCONCLUSIVE','mechanism_trial':'NOT_EXECUTED_NO_ELIGIBLE_DELIVERY','project_defect_from_this_run':'NOT_ESTABLISHED',
 'raw_status':s['status'],'run_id':w['run_id'],'subscription':s['controlled_navigation'],
 'observed_paused_updates':3,'surrounding_record_envelope_seconds':envelope,
 'timing_limit':'Record envelope includes observation/IO; not exact subscription start or three rendered frames.',
 'initial_color_review':'Both genuine BEFORE eyes independently viewed: colored road/cockpit/mirror scene with stereo eye attribution. No controlled AFTER carry images or driving interval occurred.',
 'images':[{'path':str(O/('carry_before_'+eye+'.png')),'sha256':hashlib.sha256((O/('carry_before_'+eye+'.png')).read_bytes()).hexdigest()} for eye in ('hmdLeft','hmdRight')],
 'cleanup':[{'name':r['name'],'passed':r['passed']} for r in s['cleanup']],
 'natural_exit':w['process_exit_code'],'forced':w['forced_termination'],'remaining_owned':w['remaining_owned'],
 'first_absence':None if not absence else {k:absence[0].get(k) for k in ('quit_elapsed_seconds','post_endpoint_query_monotonic','actual_poll')},
 'combined_exit0_flag':w['all_owned_absent_within_30s'],'raw_shutdown_timeout_flag':w['shutdown_timeout'],
 'owner_preserved':w['owner_meta_preserved'],'profile_scope_valid':w['shared_profile_rows_match'],
 'native_error_rows':[{'line':i+1,'text':line} for i,line in enumerate(log.splitlines()) if re.search(r'\[(Error|Fatal)\]',line)],
 'source_rows':source,'source_result':'Nine hashes/disk/complete paused source/ISO/edit-target guards retained; zero calls means no navigation-source-safety conclusion.',
 'reuse':'Prior r7 XR-off reference data reused with verified hashes; no reference/static/smoke/manual rerun.',
 'not_executed':['Actual zero-navigation calls/effect','XR-on driving carry interval','AFTER eye pair','Reconnect','Desktop-after','Remaining applicable runtime baseline'],
 'next':'Root/Research direct current public event member contract review; no spontaneous fallback or launch. Same additional3, no production changes.'}
(O/'signed_diagnostic_result.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
(O/'qa_diagnostic_report.md').write_text(f'''Controlled diagnostic1 — INCONCLUSIVE / mechanism NOT_EXECUTED.

The current literal-hash/order0 subscription existed, but delivered zero events in three ordinary paused updates. No navigation call, error or loss occurred; its named subscription was released1→0 before candidate stop. Surrounding evidence-record envelope {envelope:.6f}s is not a count of rendered frames or exact subscription duration. This does not disprove zero navigation or establish a project defect. Raw FAIL_DIAGNOSTIC and natural assertion exit1 are preserved.

Both genuine initial eye images show colored cockpit/highway; no XR-on driving or AFTER capture occurred. Every independent cleanup check passed: actual post-ABORT logger, native inactive,19settings, named candidate3→0/service1→0, whole paused source/ISO, disk closure/stage-close, owner Meta/profile. Actual process/endpoint disappearance is recorded separately from the raw failed exit0 predicate in signed_diagnostic_result.json. Nine candidate hashes match; old154 authority/reference remain explicitly historical reuse, not successor acceptance.

No reference rerun, manual keys, reconnect or later acceptance. Hold further native/production work for Root review. Signed Independent Omniverse QA Agent /root/qa, {result['utc']}.
''',encoding='utf-8')
print(json.dumps({k:result[k] for k in ('diagnostic_collection','mechanism_trial','natural_exit','first_absence','owner_preserved','surrounding_record_envelope_seconds')},indent=2))
