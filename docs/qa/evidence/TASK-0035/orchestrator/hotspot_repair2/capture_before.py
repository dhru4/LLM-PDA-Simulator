from pathlib import Path
import hashlib,json,subprocess
root=Path.cwd();out=Path(__file__).resolve().parent
external=Path('C:/Users/Dhru/.codex/visualizations/2026/10/13/01a1366c-9c03-7440-a7bb-c6c8a1fe5848')
old=external/'task35-hotspot-repair1-preservation.json'
assert hashlib.sha256(old.read_bytes()).hexdigest()=='a05f0f85482372a3a3551c9cd8b3b16a3d6b9d7b35888b35fa503191001522b7'
base=json.loads(old.read_text());protected=dict(base['protected_files'])
# Repair1 explicitly changed this Task8 wrapper. Preserve its current candidate
# separately below; old bytes remain in independently pinned before evidence.
protected.pop('tools/xr_demo_kit_bootstrap.py')
for path in (root/'docs/qa/evidence/TASK-0035').rglob('*'):
    if not path.is_file() or '__pycache__' in path.parts:continue
    name=path.relative_to(root).as_posix()
    if '/hotspot_repair2/' in name or path.name=='hotspot_repair2_design.md':continue
    protected[name]=hashlib.sha256(path.read_bytes()).hexdigest()
sources={}
for name in base['before_sources']:
    raw=(root/name).read_bytes();sources[name]=hashlib.sha256(raw).hexdigest()
    dest=out/'before'/name;dest.parent.mkdir(parents=True,exist_ok=True)
    with dest.open('xb') as stream:stream.write(raw)
record=dict(protected_files=protected,before_sources=sources,
 head=subprocess.check_output(['git','rev-parse','HEAD']).decode().strip(),
 main=subprocess.check_output(['git','rev-parse','main']).decode().strip(),
 previous_exe_sha256='48b231a085a3db59a855f0f7ee4921e10465de9e890a534588be79bb682a1136')
target=external/'task35-hotspot-repair2-preservation.json'
with target.open('x',encoding='utf8') as stream:stream.write(json.dumps(record,indent=2)+'\n')
receipt=dict(path=str(target),raw_sha256=hashlib.sha256(target.read_bytes()).hexdigest(),protected_files=len(protected),before_sources=len(sources))
with (out/'preservation_authority.json').open('x',encoding='utf8') as stream:stream.write(json.dumps(receipt,indent=2)+'\n')
print(json.dumps(receipt))
