"""Read-only fingerprints used by the versioned parent; no automatic preparation."""
import sys
sys.dont_write_bytecode=True
import os,json,hashlib,importlib.util
from pathlib import Path
ROOT=Path('D:/ov/LLM-PDA-Simulator');OUT=Path(os.environ['TASK32_QA_OUT']);sys.path.insert(0,str(ROOT))
E=ROOT/'docs/qa/evidence/TASK-0032'
spec=importlib.util.spec_from_file_location('qa_warning_offline',E/'qa_cycle_17/source_expectations_v17.py')
old=importlib.util.module_from_spec(spec);spec.loader.exec_module(old)
from preflight import profile_snapshot
PROFILE=Path('D:/ov/kit-app-template-llmpda-1103/_profiles/task3-1103/data/Kit/llmpda.sim.xr/0.1/user.config.json')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def save(n,v):(OUT/n).write_text(json.dumps(v,indent=2)+'\n',encoding='utf-8')
def current_dependencies():
    before=json.loads((E/'qa_cycle_15_warning/browser_run/dependency_after.json').read_text())
    files={p:sha(p) for p in before['files']}
    receipt=json.loads((OUT/'package_manifest.json').read_text());base=Path(receipt['path'])
    for p,h in receipt['files'].items():
        if sha(base/p)!=h:raise ValueError('package_changed')
        files[str(base/p)]=h
    return {'files':files,'python_node':old.facts(),'profile_exclusions':[],'renderer_package':receipt['id'],
            'profile':profile_snapshot(PROFILE),'historical_profile_drift':'UNKNOWN','native_reuse_valid':False}
