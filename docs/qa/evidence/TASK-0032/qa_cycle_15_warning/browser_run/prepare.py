import sys,json,hashlib,importlib.util
from pathlib import Path
sys.dont_write_bytecode=True
OUT=Path(__file__).resolve().parent;ROOT=OUT.parents[5];sys.path.insert(0,str(ROOT))
from tools.qa import qa_harness as q
spec=importlib.util.spec_from_file_location('qa_warning_offline',OUT.parent/'offline.py');old=importlib.util.module_from_spec(spec);spec.loader.exec_module(old)
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def save(n,v):(OUT/n).write_text(json.dumps(v,indent=2)+'\n')
def current_dependencies():
 before=json.loads((OUT.parent.parent/'qa_cycle_15/browser_run/dependency_after.json').read_text());files={p:sha(p) for p in before['files']}
 receipt=json.loads((OUT/'package_manifest.json').read_text());base=Path(receipt['path'])
 for p,h in receipt['files'].items():assert sha(base/p)==h;files[str(base/p)]=h
 return {'files':files,'python_node':old.facts(),'profile_exclusions':[],'renderer_package':receipt['id']}
