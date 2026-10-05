"""Preserve unused wrapper and correct its receipt-field assumption only."""
import ast,difflib,hashlib,json,shutil
from pathlib import Path
HERE=Path(__file__).resolve().parent/'saved_migration_cases_1'
path=HERE/'run_saved_cases.py';old=path.read_text()
backup=HERE/'admission_predecessor_2';backup.mkdir(exist_ok=False)
shutil.copyfile(path,backup/path.name);shutil.copyfile(HERE/'prepared_checkpoint.json',backup/'prepared_checkpoint.json')
new=old.replace("assert root_gate['execution']['exit_code']==0","assert root_gate['execution']['actual_harness_execution'] is True")
assert new!=old
ast.parse(new);path.write_text(new,encoding='utf-8')
(HERE/'admission_receipt_field_correction.diff').write_text(''.join(difflib.unified_diff(old.splitlines(True),new.splitlines(True),fromfile='unused_preflight_wrapper',tofile='actual_receipt_contract_wrapper')),encoding='utf-8')
result=json.loads((HERE/'prepared_checkpoint.json').read_text())
result['files']['run_saved_cases.py']=hashlib.sha256(path.read_bytes()).hexdigest()
result['preflight_correction']='Unused wrapper referenced unestablished execution.exit_code; existing Root receipt contract records actual_harness_execution. Root process exit0 remains independently required by handoff/affected QA, not fabricated as a missing JSON field. No runtime attempt/test/gate.'
(HERE/'prepared_checkpoint.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
print(result['files']['run_saved_cases.py'])
