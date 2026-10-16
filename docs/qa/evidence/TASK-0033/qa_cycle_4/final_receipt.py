import hashlib,json,shutil
from datetime import datetime
from pathlib import Path
import native_checks as qa
rows=[]
for label in ('generation1a','generation2','generation3'):
    item=json.loads((qa.OUT/(label+'_result.json')).read_text(encoding='utf8'))
    events=json.loads((qa.OUT/(label+'_gui.json')).read_text(encoding='utf8'))['events']
    item['cleanup_seconds']=next(e['observed_at'] for e in events if e['state']=='stopped')-next(e['observed_at'] for e in events if e['state']=='stopping')
    assert item['passed'] and item['owned_cleanup'] and not item['native_log_flags']['has_start_trial'] and not item['native_log_flags']['shutdown_cancelled']
    assert len(item['http'])==6 and all(r['status']==200 for r in item['http'])
    rows.append({k:item[k] for k in ('label','mode','kit_pid','run_id','ready_seconds','cleanup_seconds','participant_url','native_status','native_log_flags','owned_cleanup','human_dialog_actions','sentinel_alive_final')})
negatives={}
for label in ('missing','occupied','cancel'):
    item=json.loads((qa.OUT/('negative_'+label+'_result.json')).read_text(encoding='utf8'));assert item['passed']
    negatives[label]={k:item[k] for k in ('passed','actual_error','seconds_to_error','owned_cleanup','sentinel_alive_final')}
for path in qa.LOGS.rglob('kit_20261013_124240.log'):
    shutil.copyfile(path,qa.OUT/'retained_recovery_complete_kit.log')
cutoff=datetime.fromisoformat('2026-10-13T12:30:00').timestamp()
data=Path('C:/Users/Dhru/LLM_PDA_Simulator_Data');audit=[]
for p in (data/'diagnostics/xr_control').glob('*.ndjson'):
    if p.stat().st_mtime>cutoff:
        lines=p.read_text(encoding='utf8').splitlines()
        assert len(lines)==1 and json.loads(lines[0])['schema']=='llmpda_xr_command_audit_v2'
        audit.append({'filename':p.name,'rows':len(lines),'command_rows':0,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
new_participant_logs=[str(p.relative_to(data)) for p in (data/'logs').rglob('*') if p.is_file() and p.stat().st_mtime>cutoff]
assert not new_participant_logs
record={'verdict':'PASS','task':'TASK-0033','cycle':4,'repair_counter':'3/3','scope':'owner-reduced; no stop while scene loading, enrollment, START or headset action','exe_sha256':qa.EXPECTED,'required_ready_generations':rows,'required_negatives':negatives,'second_instance':'PASS existing retained lease refuses new launch without adoption','excluded_observation':{'status':'NOT_REQUIRED_OWNER_SCOPE','case':'early owned stop before scene readiness','observed_result':'drain failure; exact subcondition unknown; native retained','evidence':'negative_early_exit_result.json','recovery':'ordinary exact Kit close plus explicit authorized Dont Save, then exact run/lease cleanup; NOT automatic cleanup PASS'},'new_audit_metadata_only_files':audit,'new_or_modified_participant_log_paths_since_1230':new_participant_logs,'owned_listeners_now':qa.listeners(),'launcher_lease_now_absent':not (qa.RUNS/'launcher.lease.json').exists(),'preservation':json.loads((qa.OUT/'preservation_final.json').read_text(encoding='utf8')),'limitations':['same-host trusted LAN URL only; no remote Quest reachability or enrollment claim','no direct logger object getter; paused EMPTY, logger OFF screenshots, no START log, metadata-only audit and no new participant logs corroborate inactivity','normal core checks PASS_REUSED by eligible unchanged fingerprints; current affected49 independently rerun, full566 supplied implementation provenance','unrelated ordinary process sentinel verified; no extra unrelated Kit instance launched']}
assert record['launcher_lease_now_absent'] and not record['owned_listeners_now'] and record['preservation']['passed']
(qa.OUT/'final_verdict.json').write_text(json.dumps(record,indent=2)+'\n',encoding='utf8')
print(json.dumps({'verdict':record['verdict'],'generations':len(rows),'audits':len(audit),'new_participant_logs':new_participant_logs,'lease_absent':record['launcher_lease_now_absent']}))
