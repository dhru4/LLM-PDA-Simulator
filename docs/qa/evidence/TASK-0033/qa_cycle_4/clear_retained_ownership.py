import hashlib,json,subprocess
from pathlib import Path
import psutil
import native_checks as qa
run_id='9ee3d375b5fd55bb553839d275cff8c8'
run=qa.RUNS/run_id;lease=qa.RUNS/'launcher.lease.json'
assert not psutil.pid_exists(30764) and not qa.listeners()
scene=hashlib.sha256((qa.ROOT/'scenes/highway_v4_physics.usda').read_bytes()).hexdigest()
assert scene=='22ec6c5951943de46c3c1cacf11971486def1b31194f1ee241dc12b9d20a1266'
owner=json.loads(lease.read_text(encoding='utf8'))
assert owner['run_id']==run_id and not psutil.pid_exists(owner['launcher_pid'])
assert run.resolve()==(qa.PRIVATE/'runs'/run_id).resolve() and run.is_dir() and not run.is_symlink()
allowed={'interface.json','control.json','status.json','status.tmp','stop.json','bootstrap-diagnostic.json'}
files=list(run.iterdir());assert {p.name for p in files}<=allowed
assert all(p.is_file() and not p.is_symlink() for p in files)
record={'manual_owned_recovery':True,'run_id':run_id,'kit_pid_absent':True,'original_launcher_pid_absent':True,'scene_sha256':scene,'listeners_after':[],'exact_deleted_filenames':[p.name for p in files]}
for p in files:p.unlink()
run.rmdir();lease.unlink()
record.update(run_absent=not run.exists(),lease_absent=not lease.exists())
anchor=Path('C:/Users/Dhru/.codex/visualizations/2026/10/13/01a1366c-9c03-7440-a7bb-c6c8a1fe5848/task7_preservation_baseline.json')
b=json.loads(anchor.read_text());changed=[n for n,h in b['files'].items() if not (qa.ROOT/n).is_file() or hashlib.sha256((qa.ROOT/n).read_bytes()).hexdigest()!=h]
main=subprocess.check_output(['git','rev-parse','main'],cwd=qa.ROOT,text=True).strip()
facts={'protected_files':len(b['files']),'changed':changed,'main':main,'scene_sha256':scene,'exe_sha256':hashlib.sha256(qa.EXE.read_bytes()).hexdigest(),'passed':not changed and main=='ed505ed37ea917c95188d1f9576020e803150406'}
(qa.OUT/'retained_recovery_final.json').write_text(json.dumps(record,indent=2)+'\n',encoding='utf8')
(qa.OUT/'preservation_final.json').write_text(json.dumps(facts,indent=2)+'\n',encoding='utf8')
print(json.dumps(record));print(json.dumps(facts));assert facts['passed'] and facts['exe_sha256']==qa.EXPECTED
