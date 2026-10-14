from pathlib import Path
import hashlib,json,subprocess,sys
root=Path.cwd()
baseline=Path('C:/Users/Dhru/.codex/visualizations/2026/10/13/01a1366c-9c03-7440-a7bb-c6c8a1fe5848/task35-hotspot-repair1-preservation.json')
assert hashlib.sha256(baseline.read_bytes()).hexdigest()=='a05f0f85482372a3a3551c9cd8b3b16a3d6b9d7b35888b35fa503191001522b7'
record=json.loads(baseline.read_text(encoding='utf-8'))
allowed={'tools/xr_demo_runtime.py','tools/xr_demo_kit_bootstrap.py','tests/test_xr_demo_launcher.py','tests/test_xr_demo_packaging.py','docs/XR_DEMO_EXE.md','docs/tasks/active/TASK-0035-xr-task-08-quest-reachability.md'}
protected=dict(record['protected_files'])
# Section22 explicitly approves this Task8-owned bootstrap change; the prior
# bytes remain independently pinned in the before snapshot and old baseline.
approved_bootstrap_before=protected.pop('tools/xr_demo_kit_bootstrap.py')
before=Path(__file__).resolve().parent/'before/tools/xr_demo_kit_bootstrap.py'
assert hashlib.sha256(before.read_bytes()).hexdigest()==approved_bootstrap_before
protected.update({k:v for k,v in record['before_sources'].items() if k not in allowed})
changed=[]
for name,expected in protected.items():
    path=root/name
    if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest()!=expected:changed.append(name)
head=subprocess.check_output(['git','rev-parse','HEAD']).decode().strip()
main=subprocess.check_output(['git','rev-parse','main']).decode().strip()
result=dict(protected_files=len(protected),changed=changed,head=head,main=main,approved_task8_bootstrap_change=True,bootstrap_before_preserved=True,passed=not changed and head==record['head'] and main==record['main'])
label=sys.argv[1];assert label.replace('_','').isalnum()
target=Path(__file__).resolve().parent/('preservation_'+label+'.json')
with target.open('x',encoding='utf-8') as stream:stream.write(json.dumps(result,indent=2)+'\n')
print(json.dumps(result));raise SystemExit(0 if result['passed'] else 1)
