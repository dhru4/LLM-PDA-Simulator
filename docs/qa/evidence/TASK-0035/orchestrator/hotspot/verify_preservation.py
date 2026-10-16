from pathlib import Path
import hashlib
import json
import subprocess
import sys

root=Path.cwd()
baseline=Path('C:/Users/Dhru/.codex/visualizations/2026/10/13/01a1366c-9c03-7440-a7bb-c6c8a1fe5848/task35-hotspot-preservation-baseline.json')
assert hashlib.sha256(baseline.read_bytes()).hexdigest()=='d772bef9f23dfe684f0e341be6ea65cd1f5d1c90e94171067b982ef27844873f'
record=json.loads(baseline.read_text(encoding='utf-8'))
changed=[]
for name in ['tools/xr_demo_lan.py','tests/test_xr_demo_lan.py']:
    path=root/name
    if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest()!=record['previous_candidate'][name]:
        changed.append(name)
for name,expected in record['protected_files'].items():
    path=root/name
    if not path.is_file():
        changed.append(name);continue
    h=hashlib.sha256()
    with path.open('rb') as stream:
        for chunk in iter(lambda:stream.read(1048576),b''):h.update(chunk)
    if h.hexdigest()!=expected:changed.append(name)
main=subprocess.check_output(['git','rev-parse','main']).decode().strip()
head=subprocess.check_output(['git','rev-parse','HEAD']).decode().strip()
result=dict(protected_files=len(record['protected_files']),changed=changed,main=main,head=head,passed=not changed and main==record['main'] and head==record['head'])
label=sys.argv[1]
assert label.replace('_','').isalnum()
with (root/f'docs/qa/evidence/TASK-0035/orchestrator/hotspot/preservation_{label}.json').open('x',encoding='utf-8') as stream:
    stream.write(json.dumps(result,indent=2)+'\n')
print(json.dumps(result))
raise SystemExit(0 if result['passed'] else 1)
