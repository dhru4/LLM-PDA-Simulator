"""Minimal QA correction: preserve syntax error; pin verified public owner path."""
import ast,difflib,hashlib,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent/'manual_head_observation_1'
sys.path.insert(0,str(HERE));from owner_process_path import read_path
p=HERE/'run_meta_visible.py';old=p.read_text();(HERE/'run_meta_visible.pre_identity_r1.py').write_bytes(p.read_bytes())
new=old.replace("['CreationDate'].==", "['CreationDate']==")
new=new.replace('import threading','import threading\nfrom owner_process_path import read_path\nOWNER_PATH_READS=[]')
new=new.replace('    return json.loads(p.stdout)', '''    rows=json.loads(p.stdout)
    for row in rows:
        if row['ProcessId']==20940 and row['CreationDate']=='2026-10-03T18:21:26.8961200-07:00' and row['ExecutablePath'] is None:
            result=read_path(20940)
            OWNER_PATH_READS.append({'utc':datetime.now(timezone.utc).isoformat(),'cim_executable_path':None,'birth':row['CreationDate'],'public_path_read':result})
            if result['path'] is None or not result['handle_closed']:raise RuntimeError('Owner image path unavailable: '+str(result))
            row['ExecutablePath']=result['path']
    return rows''')
new=new.replace("wrapper['owner_meta_preserved']=wrapper['owner_meta_after']==owner", "wrapper['owner_meta_preserved']=wrapper['owner_meta_after']==owner\n        wrapper['owner_public_path_readbacks']=OWNER_PATH_READS")
ast.parse(new);ast.parse((HERE/'meta_visible_probe.py').read_text());p.write_text(new,encoding='utf-8')
oldbasis=(HERE.parent/'head_observation_1/run_meta_visible.py').read_text()
(HERE/'wrapper_final.diff').write_text(''.join(difflib.unified_diff(oldbasis.splitlines(True),new.splitlines(True),fromfile='preserved_auto_wrapper',tofile='manual_wrapper')),encoding='utf-8')
identity=read_path(20940);assert identity['path']=='D:\\MetaXR\\MetaXRSimulator.exe' and identity['handle_closed'] and identity['winerror'] is None
(HERE/'new_owner_identity.json').write_text(json.dumps({'pid':20940,'birth':'2026-10-03T18:21:26.8961200-07:00','parent_pid':12148,'exe':identity['path'],'public_query':identity,'raw_cim_path':None,'raw_getprocess_path':None,'root_cua_process_path':'process:D:\\MetaXR\\MetaXRSimulator.exe','root_window_id':4786062},indent=2))
result={'ast':'PASS','no_launch':True,'probe_sha256':hashlib.sha256((HERE/'meta_visible_probe.py').read_bytes()).hexdigest(),'wrapper_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'public_path_helper_sha256':hashlib.sha256((HERE/'owner_process_path.py').read_bytes()).hexdigest(),'qa_errors_cost0':'initial mechanical replace left stray dot; AST caught before native, exact predecessor preserved','observation_seconds':300,'phase_cutoff_seconds':270,'stop_seconds':280,'wrapper_seconds':420,'post_ack_wait_seconds':10,'samplecap':300}
(HERE/'preparation_final_r2.json').write_text(json.dumps(result,indent=2));print(json.dumps(result))
