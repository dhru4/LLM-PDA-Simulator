import hashlib,json,shutil,sys
from pathlib import Path
OUT=Path(__file__).resolve().parent
label=sys.argv[1];assert label in ('generation1','generation2')
admission=json.loads((OUT/'admission.json').read_text(encoding='utf8'))
assert admission['gate']=='PRE_QA_READY' and len(admission['commands'])==4 and all(c['exit_code']==0 for c in admission['commands'])
audit=json.loads((OUT/'harness_contract_audit.json').read_text(encoding='utf8'))
assert audit['passed'] and audit['harness_sha256']==hashlib.sha256((OUT/'native_one.py').read_bytes()).hexdigest()
if label=='generation2':
    previous=json.loads((OUT/'generation1/native_result.json').read_text(encoding='utf8'))
    assert previous['passed'] and previous['owned_cleanup']
target=OUT/label;target.mkdir(exist_ok=False)
for name in ('native_one.py','native_helpers.py'):shutil.copyfile(OUT/name,target/name)
print(label,'prepared; all offline commands and exact harness audit PASS')
