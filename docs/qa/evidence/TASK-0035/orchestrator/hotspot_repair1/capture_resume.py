"""Preserve pre-repair Task8 source and all completed Task35 evidence, without secrets."""
from pathlib import Path
import hashlib,json,shutil,subprocess

root=Path.cwd()
out=root/'docs/qa/evidence/TASK-0035/orchestrator/hotspot_repair1'
external=Path('C:/Users/Dhru/.codex/visualizations/2026/10/13/01a1366c-9c03-7440-a7bb-c6c8a1fe5848')
old=external/'task35-hotspot-preservation-baseline.json'
assert hashlib.sha256(old.read_bytes()).hexdigest()=='d772bef9f23dfe684f0e341be6ea65cd1f5d1c90e94171067b982ef27844873f'
base=json.loads(old.read_text(encoding='utf-8'))
protected=dict(base['protected_files'])
for path in (root/'docs/qa/evidence/TASK-0035').rglob('*'):
    if not path.is_file() or '__pycache__' in path.parts:
        continue
    name=path.relative_to(root).as_posix()
    if '/hotspot_repair1/' in name or path.name=='hotspot_repair1_design.md':
        continue
    protected[name]=hashlib.sha256(path.read_bytes()).hexdigest()
sources={}
for name in ['tools/xr_demo_runtime.py','tools/xr_demo_launcher.py','tools/xr_demo_hotspot.py','tools/xr_demo_lan.py','tools/xr_demo_kit_bootstrap.py','tools/build_xr_demo_exe.py','tests/test_xr_demo_launcher.py','tests/test_xr_demo_hotspot.py','tests/test_xr_demo_lan.py','tests/test_xr_demo_packaging.py','docs/XR_DEMO_EXE.md','docs/tasks/active/TASK-0035-xr-task-08-quest-reachability.md']:
    raw=(root/name).read_bytes();sources[name]=hashlib.sha256(raw).hexdigest()
    destination=out/'before'/name;destination.parent.mkdir(parents=True,exist_ok=True)
    with destination.open('xb') as stream:stream.write(raw)
record=dict(protected_files=protected,before_sources=sources,
    head=subprocess.check_output(['git','rev-parse','HEAD']).decode().strip(),
    main=subprocess.check_output(['git','rev-parse','main']).decode().strip(),
    branch=subprocess.check_output(['git','branch','--show-current']).decode().strip(),
    previous_exe_sha256='9b8cf26b287e54d1d48432f46c0934f0587fe369f51f5a64236e8be810b7685b')
target=external/'task35-hotspot-repair1-preservation.json'
with target.open('x',encoding='utf-8') as stream:stream.write(json.dumps(record,indent=2)+'\n')
receipt=dict(path=str(target),raw_sha256=hashlib.sha256(target.read_bytes()).hexdigest(),protected_count=len(protected),source_count=len(sources),branch=record['branch'],head=record['head'],main=record['main'])
with (out/'preservation_authority.json').open('x',encoding='utf-8') as stream:stream.write(json.dumps(receipt,indent=2)+'\n')
print(json.dumps(receipt))
