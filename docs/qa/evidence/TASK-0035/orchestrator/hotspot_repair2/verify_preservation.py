from pathlib import Path
import hashlib,json,subprocess,sys
root=Path.cwd();out=Path(__file__).resolve().parent
baseline=Path('C:/Users/Dhru/.codex/visualizations/2026/10/13/01a1366c-9c03-7440-a7bb-c6c8a1fe5848/task35-hotspot-repair2-preservation.json')
assert hashlib.sha256(baseline.read_bytes()).hexdigest()=='f462a53ebc958afd38a8229399662b0c62af013d3e4f75d10c58456f56900ceb'
record=json.loads(baseline.read_text())
allowed={'tools/xr_demo_kit_bootstrap.py','tests/test_xr_demo_launcher.py','docs/XR_DEMO_EXE.md','docs/tasks/active/TASK-0035-xr-task-08-quest-reachability.md'}
protected=dict(record['protected_files'])
protected.update({k:v for k,v in record['before_sources'].items() if k not in allowed})
for name,digest in record['before_sources'].items():assert hashlib.sha256((out/'before'/name).read_bytes()).hexdigest()==digest
changed=[name for name,digest in protected.items() if not (root/name).is_file() or hashlib.sha256((root/name).read_bytes()).hexdigest()!=digest]
head=subprocess.check_output(['git','rev-parse','HEAD']).decode().strip();main=subprocess.check_output(['git','rev-parse','main']).decode().strip()
result=dict(protected_files=len(protected),changed=changed,before_sources_preserved=True,head=head,main=main,passed=not changed and head==record['head'] and main==record['main'])
label=sys.argv[1];assert label.replace('_','').isalnum()
with (out/('preservation_'+label+'.json')).open('x',encoding='utf8') as stream:stream.write(json.dumps(result,indent=2)+'\n')
print(json.dumps(result));raise SystemExit(0 if result['passed'] else 1)
