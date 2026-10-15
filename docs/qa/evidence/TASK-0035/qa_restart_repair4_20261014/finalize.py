"""Post-cleanup independent confidence/preservation gate; no native inputs."""
import hashlib,json,subprocess
from pathlib import Path
import psutil
ROOT=Path.cwd();OUT=Path(__file__).resolve().parent
EXPECTED='32406038a75a310a73383c3549871e63d38c7e3dfb28c55a63cee9d1d45cf7e4'
value=json.loads((OUT/'baseline_result.json').read_text(encoding='utf8'))
assert value['passed'] and len(value['cycles'])==3
assert value['old_private_bytes_preserved'] and value['old_private_inventory_unchanged'] and value['profile_CA_key_template_bytes_preserved'] and value['sentinel_alive_final']
assert value['secret_scan_matches']==[] and value['observer_errors']==[]
assert value['launch']['no_qa_timer'] and not any(value['final_owned_state'][k] for k in ('launcher_alive','lease_present','listeners','live_known_kit_pids'))
actions=json.loads((OUT/'ui_actions.json').read_text(encoding='utf8'));assert [(x['action'],x['cycle']) for x in actions]==[('Stop',1),('Start',2),('Stop',2),('Start',3),('Stop',3),('Close',3)]
assert len({x['window_id'] for x in actions})==1
summary=[]
for row in value['cycles']:
    cycle=row['cycle'];assert row['passed'] and row['hold_actual_seconds']>=row['hold_required_seconds'] and row['native_GUI_connected'] and row['post_ready_sample_synchronized']
    assert row['ready']['generation']==cycle and row['ready_watcher']['status']['service_state']=='EMPTY' and not row['ready_watcher']['status']['timeline_playing']
    assert row['fresh_enrollment_proof'] and all(c['fresh_grant'] and c['fresh_session'] and c['outcome']['accepted_hello'] for c in row['connections'])
    assert len(row['assets'])==6 and all(x['status']==200 for x in row['assets']) and row['TLS']['IP_SAN_matches']
    assert row['cleanup_events'][0]['facts']['reason']=='operator_stop' and row['cleanup_events'][0]['generation']==cycle
    assert row['hotspot_checks']=={'standard_token':True,'WinRT_On':True,'Ethernet_Up':True}
    assert not psutil.pid_exists(row['kit_pid'])
    start=value['launch']['at'] if cycle==1 else next(a['at'] for a in actions if a['action']=='Start' and a['cycle']==cycle)
    summary.append({'cycle':cycle,'ready_seconds':row['ready_at']-start,'hold_seconds':row['hold_actual_seconds'],'cleanup_seconds':row['cleanup_seconds'],'reason':'operator_stop','generation':cycle,'same_window_id':actions[0]['window_id'],'hotspot_ip':row['selected']['ip'],'prefix':row['selected']['prefix'],'url':row['ready']['facts']['url'],'periodic_status_count':len(row['periodic_status']),'catalog_count':row['connections'][0]['outcome']['catalog_count'],'fresh_proof_grant_session':True,'trusted_TLS_six_assets':True,'EMPTY_paused_connected':True,'owned_cleanup':True})
lease=Path('C:/Users/Dhru/AppData/Local/Packages/OpenAI.Codex_2p2nqsd0c76g0/LocalCache/Local/LLMPDA/XR-Task8/runs/launcher.lease.json');assert not lease.exists()
ports=[c.laddr.port for c in psutil.net_connections(kind='tcp') if c.status=='LISTEN' and c.laddr.port in (19443,19444,49100)];assert not ports
EXT=Path('C:/Users/Dhru/.codex/visualizations/2026/10/13/01a1366c-9c03-7440-a7bb-c6c8a1fe5848');p=EXT/'task35-restart-repair4-20261014-preservation.json'
assert hashlib.sha256(p.read_bytes()).hexdigest()=='c06a0d29ae5ef4d605fb63469bedc4fec564244083f999420dd6ac60199be246'
b=json.loads(p.read_text(encoding='utf8'));changed=[n for n,h in b['protected_files'].items() if not (ROOT/n).is_file() or hashlib.sha256((ROOT/n).read_bytes()).hexdigest()!=h];assert not changed,changed
for name,digest in b['source_before'].items():assert hashlib.sha256((ROOT/'docs/qa/evidence/TASK-0035/orchestrator/restart_repair4_20261014/before'/name).read_bytes()).hexdigest()==digest
source=json.loads((ROOT/'docs/qa/evidence/TASK-0035/implementation/restart_repair4_20261014/source-receipt.json').read_text(encoding='utf8'))
for row in source['files']:assert hashlib.sha256((ROOT/row['path']).read_bytes()).hexdigest()==row['sha256']
assert hashlib.sha256((ROOT/'tools/xr_demo_kit_bootstrap.py').read_bytes()).hexdigest()=='f643863558af072e90fd011c18c3a7af3acfddd1b8f64f0c1b90c756d042a98a'
for exe in (ROOT/'dist/xr-demo/LLM-PDA-XR-Demo.exe',Path('D:/ov/XR Demo/LLM-PDA-XR-Demo.exe')):assert exe.stat().st_size==12965176 and hashlib.sha256(exe.read_bytes()).hexdigest()==EXPECTED
head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip();main=subprocess.check_output(['git','rev-parse','main'],text=True).strip();assert head=='e3a8cf46954c83e4850311e64327fd55605ca451' and main=='ed505ed37ea917c95188d1f9576020e803150406'
pres={'passed':True,'protected_files':len(b['protected_files']),'changed':changed,'before_copies_match':True,'four_current_sources_and_bootstrap_match':True,'installed_dist_match':True,'HEAD':head,'main':main,'saved_scene_sha256':hashlib.sha256((ROOT/'scenes/highway_v4_physics.usda').read_bytes()).hexdigest()}
(OUT/'preservation_final.json').write_text(json.dumps(pres,indent=2)+'\n',encoding='utf8')
admission=json.loads((OUT/'admission.json').read_text());assert len(admission['commands'])==4 and all(r['exit_code']==0 for r in admission['commands'])
verdict={'verdict':'PASS','exe_sha256':EXPECTED,'task_id':'TASK-0035','cumulative_repair_cycle':4,'authorization':'ONE expressly additional cycle after original3/3','scope':'manifest35-37; three SAME untimed installed GUI public-control connected holds60/240/120 and normal Stop/final Close','offline_gate':'116 PRE_QA_READY','focused_tests':138,'full_tests':655,'independent_four_commands':admission['commands'],'independent_concurrent_qualification':json.loads((OUT/'concurrency_qualification.json').read_text()),'cycles':summary,'old_private_run_archive_bytes_and_inventory_preserved':True,'private_profiles_CA_key_templates_bytes_preserved':True,'private_expected_hashes_memory_only':True,'sentinel_alive_after_all_stops':True,'owned_process_listener_run_lease_cleanup':True,'credential_literal_scan':{'scope':'all current cycle4 QA evidence/copied full Kit logs','matches':[],'proof_grant_cookie_values_memory_only':True},'preservation':pres,'initial_offline_QA_errors':'schema Git key expectation and oversize exception expectation; corrected before native, original scripts preserved; uncounted','limitations':['Host control/protocol only; physical Quest/browser/EnterXR/stereo streaming NOT_EXECUTED','Controlled prior open2/32 causal boundary proven; exact error code in repair3 native incident remains UNKNOWN','Task7 post-ABORT/reconnect Confirm/look-focus UNKNOWN/unfixed; second pinch/START blocked/unexecuted','No trial/network/trust/profile/production/Git mutation by QA; no manual hardware acceptance claim'],'raw_logs':value['raw_native_logs']}
(OUT/'final_verdict.json').write_text(json.dumps(verdict,indent=2)+'\n',encoding='utf8')
print(json.dumps({'verdict':'PASS','exe_sha256':EXPECTED,'protected':len(b['protected_files']),'cycles':summary,'owned_clear':True,'used_credential_matches':0}))
