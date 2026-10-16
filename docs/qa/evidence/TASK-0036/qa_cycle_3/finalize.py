from pathlib import Path
import json,hashlib,time,math
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[4];OUT=HERE/'feature'
read=lambda p:json.loads(p.read_text())
actions=[read(p) for p in sorted(OUT.glob('action-*-result.json'))]
summary=[]
for r in actions:
    summary.append({'sequence':r['sequence'],'action':r['action'],'label':r['label'],'before_state':r['before']['state'],'after_state':r['after']['state'],'event_sequence':r['after']['event_sequence'],'simulation_time':r['after']['trial']['time_s'],'ego_position':r['after']['positions']['/World/WizardVehicle1/Vehicle'],'control_connected':r['after']['control_connected'],'xr_display':r['after']['xr_display'],'passed_execution':r['passed']})
supervisor=read(OUT/'supervisor.json')
private=Path('C:/Users/Dhru/AppData/Local/Packages/OpenAI.Codex_2p2nqsd0c76g0/LocalCache/Local/LLMPDA/XR-Task8')
import psutil
cleanup={'native_exit':supervisor['child_exit_code'],'gui_normal_closed':supervisor['gui_normal_closed'],'kit_absent':not psutil.pid_exists(supervisor['kit_pid']),'lease_absent':not (private/'runs/launcher.lease.json').exists(),'run_absent':not (private/'runs'/supervisor['run_id']).exists(),'listeners':[{'port':c.laddr.port,'pid':c.pid} for c in psutil.net_connections('tcp') if c.status=='LISTEN' and c.laddr.port in (19443,19444,49100)]}
candidate=read(HERE/'candidate-identity.json')
identity=[{'path':r['path'],'match':hashlib.sha256((ROOT/r['path']).read_bytes()).hexdigest()==r['sha256']} for r in candidate]
logs=read(OUT/'scientific-logs.json')
preserved=all(hashlib.sha256(Path(r['source']).read_bytes()).hexdigest()==r['sha256'] for r in logs)
result={'verdict':'FAIL','classification_recommendation':'ENVIRONMENT_ERROR','failure':'explicit_media_reentry_after_native_profile_disable','cycle':3,'retry':2,'at':time.time(),'source_changed':False,'candidate_identities':identity,'actions':summary,'cleanup':cleanup,'archived_scientific_files':len(logs),'scientific_original_hashes_preserved':preserved,'prior_offline_and_smoke':'PASS_REUSED','native_observer_finished_without_internal_assertion_failure':read(OUT/'native-result.json'),'remaining':['successful repeated media reentry','planned control renewal','native warning visual/audio execution','natural trial completion','remaining affected runtime regression']}
assert cleanup['native_exit']==0 and cleanup['gui_normal_closed'] and cleanup['kit_absent'] and cleanup['lease_absent'] and cleanup['run_absent'] and not cleanup['listeners']
assert all(r['match'] for r in identity) and preserved
result['classification_recommendation']='TEST_ERROR: media-loss fixture lacked native restore before positive reentry'
(HERE/'verdict.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({'verdict':result['verdict'],'cleanup':cleanup,'logs_preserved':preserved,'action_summary':summary},indent=2))
