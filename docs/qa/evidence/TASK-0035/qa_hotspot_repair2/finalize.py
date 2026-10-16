import hashlib,json,subprocess,sys
from pathlib import Path
import psutil
ROOT=Path.cwd();OUT=Path(__file__).resolve().parent;sys.path.insert(0,str(OUT))
import native_helpers as qa
baseline=Path('C:/Users/Dhru/.codex/visualizations/2026/10/13/01a1366c-9c03-7440-a7bb-c6c8a1fe5848/task35-hotspot-repair2-preservation.json')
assert hashlib.sha256(baseline.read_bytes()).hexdigest()=='f462a53ebc958afd38a8229399662b0c62af013d3e4f75d10c58456f56900ceb'
b=json.loads(baseline.read_text(encoding='utf8'));protected=dict(b['protected_files'])
allowed={'tools/xr_demo_kit_bootstrap.py','tests/test_xr_demo_launcher.py','docs/XR_DEMO_EXE.md','docs/tasks/active/TASK-0035-xr-task-08-quest-reachability.md'}
protected.update({n:h for n,h in b['before_sources'].items() if n not in allowed})
changed=[n for n,h in protected.items() if not (ROOT/n).is_file() or hashlib.sha256((ROOT/n).read_bytes()).hexdigest()!=h]
for n,h in b['before_sources'].items():assert hashlib.sha256((ROOT/'docs/qa/evidence/TASK-0035/orchestrator/hotspot_repair2/before'/n).read_bytes()).hexdigest()==h
source=json.loads((ROOT/'docs/qa/evidence/TASK-0035/implementation/hotspot_repair2/source-receipt.json').read_text(encoding='utf8'))
assert all(hashlib.sha256((ROOT/r['path']).read_bytes()).hexdigest()==r['sha256'] for r in source['files'])
main=subprocess.check_output(['git','rev-parse','main'],text=True).strip();head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
exe=hashlib.sha256(qa.EXE.read_bytes()).hexdigest();assert exe=='992b2df5006919ea20db446e37595a1487ba2bfcf1286ffa0e343a60125fb447'
assert not changed and main==b['main'] and head==b['head'] and not qa.listeners() and not (qa.RUNS/'launcher.lease.json').exists()
rows=[]
for label in ('generation1','generation2'):
    n=json.loads((OUT/label/'native_result.json').read_text(encoding='utf8'));assert n['passed'] and n['owned_cleanup'] and n['new_lease_identity_verified']
    assert n['live_v2_identity_before_ready']['launcher_creation_matches'] and n['live_v2_identity_before_ready']['child_creation_matches']
    assert not psutil.pid_exists(n['kit_pid']) and not psutil.pid_exists(n['bootstrap_pid']) and not psutil.pid_exists(n['live_v2_identity_before_ready']['launcher_pid'])
    assert n['legacy_run_byte_identical_final'] and n['archives_prior_unchanged'] and n['ca_key_and_templates_unchanged'] and not n['secret_scan_matches']
    assert n['authenticated_public_connection']['commands_sent']==['hello','status','catalog']
    assert n['native_status_connected']['service_state']=='EMPTY' and not n['native_status_connected']['timeline_playing'] and n['gui_connected_event']['state']=='connected'
    assert all(n['native_flags'].values()) and len(n['http'])==6 and all(r['status']==200 for r in n['http'])
    rows.append({k:n[k] for k in ('ready_seconds','cleanup_seconds','kit_pid','run_id','participant_url','selected','live_v2_identity_before_ready','render_startup_diagnostics','authenticated_public_connection','native_status_connected','gui_connected_event','owned_cleanup','human_dialog_actions','native_window_actions','legacy_run_byte_identical_final','archives_prior_unchanged','sentinel_alive_final','owned_state_final','secret_scan_matches')})
facts={'protected_files':len(protected),'changed':changed,'before_sources_preserved':True,'current_three_sources_match':True,'head':head,'main':main,'exe_sha256':exe,'scene_sha256':rows[0]['native_status_connected']['run_id'] and json.loads((OUT/'generation1/native_result.json').read_text(encoding='utf8'))['scene_sha256_after'],'passed':True}
(OUT/'preservation_final.json').write_text(json.dumps(facts,indent=2)+'\n',encoding='utf8')
prior=ROOT/'docs/qa/evidence/TASK-0035/qa_hotspot_repair1/final_verdict.json';p=json.loads(prior.read_text(encoding='utf8'))
assert p['actual_legacy_recovery']['old_run_byte_identical'] and p['actual_legacy_recovery']['archive_exact_and_retained']
admission=json.loads((OUT/'admission.json').read_text(encoding='utf8'));assert all(x['exit_code']==0 for x in admission['commands'])
verdict={'verdict':'PASS','exe_sha256':exe,'task_id':'TASK-0035','qa_cycle':3,'repair_counter':'2/3','scope':'manifest sections24-26; host-side hotspot startup/render/readiness/public authentication/normal cleanup/two fresh launches','independent_offline':admission['commands'],'pre_qa':'independent91 PRE_QA_READY/focused113','generations':rows,'preservation':facts,'legacy_recovery':{'state':'PASS_REUSED','source_task':'TASK-0035','source_qa_cycle':2,'source_exe_sha256':p['exe_sha256'],'source_receipt_sha256':hashlib.sha256(prior.read_bytes()).hexdigest(),'runtime_source_fingerprint_unchanged':hashlib.sha256((ROOT/'tools/xr_demo_runtime.py').read_bytes()).hexdigest()==b['before_sources']['tools/xr_demo_runtime.py'],'reason':'Only startup viewport bootstrap/test/docs changed; actual prior dead-lease recovery proved, archived lease not recreated; current old run/archive byte comparisons pass both fresh generations'},'old_private_run_archives_preserved_current':True,'no_current_owned_PIDs_listeners_runs_lease':True,'public_flow_qualification':'actual helper happy/empty catalog +8 negative cases freshly qualified; finite stage/traceback and credential redaction','limitations':['normal public enrollment/cookie/bootstrap plus original authenticated v4 hello/status/catalog tested through route/protocol; no browser Connect UI claim','physical second-device/Quest/EnterXR/stereo unexecuted and not required for host gate','prior r2 bare assertion/drain and repair1 exact target cause remain UNKNOWN; no retroactive diagnosis','Task7 Confirm/look-focus UNKNOWN/unfixed, no select/PREPARE/START/RESET/ABORT or scientific behavior retest','no manual save-prompt actions, forcedkill, lease recreation, network/profile/trust/firewall/core timeout changes, production QA repair or Git mutation','No third launch; manual acceptance and conditional commit/push remain root-owned, no merge/tag']}
(OUT/'final_verdict.json').write_text(json.dumps(verdict,indent=2)+'\n',encoding='utf8')
print(json.dumps({'verdict':'PASS','exe_sha256':exe,'protected':len(protected),'changed':changed,'generations':len(rows),'ready':[r['ready_seconds'] for r in rows],'cleanup':[r['cleanup_seconds'] for r in rows]}))
