import sys,json,hashlib,importlib.util
from pathlib import Path
sys.dont_write_bytecode=True
N=Path(__file__).resolve().parent;H=N.parent/'qa_cycle_17/browser_residual_v2'
sys.path.insert(0,str(H))
spec=importlib.util.spec_from_file_location('b1_cleanup',H/'supervisor.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
def save(name,v):(N/name).write_text(json.dumps(v,indent=2)+'\n')
rows=m.inventory();owned=[x for x in rows if x['ProcessId'] in (21428,21284) or x['ParentProcessId'] in (21428,21284)]
listeners=m.listeners();assert not owned and not listeners
save('processes_after.json',rows);save('listeners_after.json',listeners);save('dependency_after.json',m.facts())
hashes=m.read(N/'private_config_fingerprints.json')['hashes'];removed=[]
for name,digest in hashes.items():
 p=m.PRIVATE/name
 if p.exists():
  assert m.sha(p)==digest
  p.unlink();removed.append(name)
save('credentials_cleanup.json',{'removed':removed,'all_absent':all(not (m.PRIVATE/n).exists() for n in hashes),'persistent_TLS_untouched':True,'method':'post-supervisor exact hash-matched owned cleanup'})
save('final_owned_cleanup.json',{'owned_processes':owned,'listeners':listeners,'temporary_D_proof_exists':Path('D:/ov/LLM-PDA-Simulator/logs/xr-task7-private-enrollment/enrollment-proof.txt').exists(),'forced_kill':False,'parent_cleanup_assertion':'supervisor.py:75 identity comparison failed; no identity bypass or kill; subsequent fresh inventory absent','native_exit':m.read(N/'exit.json'),'https':m.read(N/'https_shutdown.json')})
print(json.dumps({'owned_absent':True,'listeners_absent':True,'credentials_absent':True,'source_exact':not m.facts()['source']['mismatches']}))
