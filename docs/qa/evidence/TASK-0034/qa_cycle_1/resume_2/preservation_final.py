import hashlib,json,subprocess
from pathlib import Path
import psutil
import native_helpers as qa
baseline=Path('C:/Users/Dhru/.codex/visualizations/2026/10/13/01a1366c-9c03-7440-a7bb-c6c8a1fe5848/task34-preservation-baseline.json')
assert hashlib.sha256(baseline.read_bytes()).hexdigest()=='94dc1daaa626dd19776d12293390676cdddff6d4864eec26bfd54f651c21744e'
b=json.loads(baseline.read_text(encoding='utf8'))
changed=[n for n,h in b['protected_files'].items() if not (qa.ROOT/n).is_file() or hashlib.sha256((qa.ROOT/n).read_bytes()).hexdigest()!=h]
for n in ('tools/xr_demo_launcher.py','tools/xr_demo_kit_bootstrap.py'):
    assert hashlib.sha256((qa.ROOT/n).read_bytes()).hexdigest()==b['previous_candidate'][n]
source=json.loads((qa.ROOT/'docs/qa/evidence/TASK-0034/implementation/source-receipt.json').read_text(encoding='utf8'))
assert all(hashlib.sha256((qa.ROOT/r['path']).read_bytes()).hexdigest()==r['sha256'] for r in source['files'])
main=subprocess.check_output(['git','rev-parse','main'],cwd=qa.ROOT,text=True).strip()
result=json.loads((qa.OUT/'native_result.json').read_text(encoding='utf8'))
assert result['passed'] and not psutil.pid_exists(result['kit_pid']) and not psutil.pid_exists(result['bootstrap_pid'])
assert not qa.listeners() and not (qa.RUNS/result['run_id']).exists() and not (qa.RUNS/'launcher.lease.json').exists()
facts={'protected_files':len(b['protected_files']),'changed':changed,'main':main,'source_receipts_match':True,'GUI_and_bootstrap_unchanged':True,'candidate_sha256':hashlib.sha256(qa.EXE.read_bytes()).hexdigest(),'scene_sha256':hashlib.sha256((qa.ROOT/'scenes/highway_v4_physics.usda').read_bytes()).hexdigest(),'owned_PIDs_listeners_run_lease_absent':True,'leaf_key_config_absent_with_run':True,'passed':not changed and main==b['main']}
assert facts['passed'] and facts['candidate_sha256']==qa.EXPECTED
(qa.OUT/'preservation_final.json').write_text(json.dumps(facts,indent=2)+'\n',encoding='utf8');print(json.dumps(facts))
