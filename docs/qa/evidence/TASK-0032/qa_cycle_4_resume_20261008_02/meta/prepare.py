import sys,json,hashlib,importlib.util
from pathlib import Path
sys.dont_write_bytecode=True
ROOT=Path('D:/ov/LLM-PDA-Simulator');OUT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT));from tools.qa import qa_harness as q
spec=importlib.util.spec_from_file_location('old_qa_util',ROOT/'docs/qa/evidence/TASK-0032/qa_cycle_4_resume_20261008_02/offline.py');old=importlib.util.module_from_spec(spec);spec.loader.exec_module(old)
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def save(name,value):(OUT/name).write_text(json.dumps(value,indent=2)+'\n')
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def current_dependencies():
    before=read(ROOT/'docs/qa/evidence/TASK-0032/qa_cycle_2/feature_613dbf8b7e5949568135c2506faf3f96/runtime_dependencies_after.json')
    paths=list(before['files'])+['C:/Users/Dhru/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright-core/lib/utilsBundle.js','C:/Program Files/Google/Chrome/Application/chrome.exe']
    return {'files':{p:sha(p) for p in paths},'python_node':old.facts(),'profile_exclusions':[]}




