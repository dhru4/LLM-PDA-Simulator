"""Identity-only new QA copy plus independent observer-race/audit correction."""
import ast,difflib,hashlib,json
from pathlib import Path
QA=Path(__file__).resolve().parent;OLD=QA/'manual_head_observation_1';NEW=QA/'manual_normal_owner_1'
NEW.mkdir(exist_ok=False)
for name in ('meta_visible_probe.py','collector.py','graph_readonly.py','callback_snapshot.py','collect_layer.py','owner_process_path.py'):(NEW/name).write_bytes((OLD/name).read_bytes())
prior=(OLD/'run_meta_visible.py').read_text()
current=prior.replace('20940','27884').replace('2026-10-03T18:21:26.8961200-07:00','2026-10-03T18:34:44.0260680-07:00')
current=current.replace("            if result['path'] is None or not result['handle_closed']:raise RuntimeError('Owner image path unavailable: '+str(result))\n            row['ExecutablePath']=result['path']", "            # Process may disappear after CIM snapshot; retain UNKNOWN and continue cleanup.\n            # Initial launch still requires exact executable/birth below.\n            if result['path'] is not None and result['handle_closed']:row['ExecutablePath']=result['path']")
current=current.replace("'run_id':run,'argv':command,'root_readiness':", "'run_id':run,'argv':command,'owner_frontend_identity':owner[0],'root_readiness':")
(NEW/'run_meta_visible.py').write_text(current,encoding='utf-8')
oldcollector=(OLD/'collect_identity.py').read_text()
collector=oldcollector.replace("        if type(kit_pid)","        owner_pid=json.loads((out/'launch.json').read_text())['owner_frontend_identity']['ProcessId']\n        if type(owner_pid) is not int or owner_pid<=0:raise RuntimeError('Frozen owner PID unavailable')\n        if type(kit_pid)")
collector=collector.replace('str(kit_pid)+",3308); "','str(kit_pid)+","+str(owner_pid)+"); "').replace("'process_ids':[kit_pid,3308]","'process_ids':[kit_pid,owner_pid]")
(NEW/'collect_identity.py').write_text(collector,encoding='utf-8')
for label,old,new in [('wrapper',prior,current),('identity_collector',oldcollector,collector)]:
    ast.parse(new);(NEW/(label+'.diff')).write_text(''.join(difflib.unified_diff(old.splitlines(True),new.splitlines(True),fromfile='preserved_previous_'+label,tofile='normal_owner_'+label)),encoding='utf-8')
ast.parse((NEW/'meta_visible_probe.py').read_text())
assert '3308' not in collector
(NEW/'new_owner_identity.json').write_text(json.dumps({'pid':27884,'birth':'2026-10-03T18:34:44.0260680-07:00','parent_pid':12148,'exe':'D:/MetaXR/MetaXRSimulator.exe','proof':'read-only CIM actual executable and birth; owner states normal reopen; CUA fulltree no integrity warning','previous_owner_closed':'explicit owner action; preserved prior NULL/path-query and wrapper race'},indent=2))
result={'ast':'PASS','no_launch':True,'same_probe_sha':hashlib.sha256((NEW/'meta_visible_probe.py').read_bytes()).hexdigest(),'wrapper_sha':hashlib.sha256((NEW/'run_meta_visible.py').read_bytes()).hexdigest(),'collector_sha':hashlib.sha256((NEW/'collect_identity.py').read_bytes()).hexdigest(),'changes':['new exact ownerPID/birth; exe guard unchanged','path query race recordsUNKNOWN without aborting independent cleanup; startup exactguard remains','collector ownerPID from actual frozen launch owner receipt, no3308stalePID'],'budget_unchanged':300,'candidate_unchanged':True}
(NEW/'preparation_checkpoint.json').write_text(json.dumps(result,indent=2));print(json.dumps(result))
