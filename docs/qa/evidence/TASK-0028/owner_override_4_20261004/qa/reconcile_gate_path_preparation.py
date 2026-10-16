"""Root-directed successor receipt path only; no readiness/test/native execution."""
import ast,difflib,hashlib,json,shutil
from pathlib import Path
HERE=Path(__file__).resolve().parent/'saved_migration_cases_1';path=HERE/'run_saved_cases.py'
old=path.read_text();backup=HERE/'admission_predecessor_3';backup.mkdir(exist_ok=False)
shutil.copyfile(path,backup/path.name);shutil.copyfile(HERE/'prepared_checkpoint.json',backup/'prepared_checkpoint.json')
new=old.replace('orchestrator/pre_qa_desktop_routing_1.json','orchestrator/pre_qa_desktop_routing_2.json')
assert old!=new;ast.parse(new);path.write_text(new,encoding='utf-8')
(HERE/'gate_path_successor.diff').write_text(''.join(difflib.unified_diff(old.splitlines(True),new.splitlines(True),fromfile='preserved_receipt1_admission',tofile='Root_pending_receipt2_admission')),encoding='utf-8')
record=json.loads((HERE/'prepared_checkpoint.json').read_text());record['files']['run_saved_cases.py']=hashlib.sha256(path.read_bytes()).hexdigest()
record['successor_root_authority']['receipt']='owner_override_4_20261004/orchestrator/pre_qa_desktop_routing_2.json'
record['successor_root_authority']['status']='ACTUAL_READY_AND_ROOT_DISPATCH_PENDING; prior Root NOT_READY retained; no independent tests/native'
(HERE/'prepared_checkpoint.json').write_text(json.dumps(record,indent=2),encoding='utf-8');print(record['files']['run_saved_cases.py'])
