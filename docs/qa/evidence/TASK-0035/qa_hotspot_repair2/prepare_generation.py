import hashlib,json,shutil,sys
from pathlib import Path
OUT=Path(__file__).resolve().parent;label=sys.argv[1];assert label in ('generation1','generation2')
admission=json.loads((OUT/'admission.json').read_text(encoding='utf8'))
assert admission['gate']=='PRE_QA_READY' and len(admission['commands'])==4 and all(r['exit_code']==0 for r in admission['commands'])
audit=json.loads((OUT/'public_flow_qualification.json').read_text(encoding='utf8'))
assert audit['passed'] and audit['public_helper_sha256']==hashlib.sha256((OUT/'public_flow.py').read_bytes()).hexdigest()
if label=='generation2':
    prior=json.loads((OUT/'generation1/native_result.json').read_text(encoding='utf8'))
    assert prior['passed'] and prior['owned_cleanup'] and prior['legacy_run_byte_identical_final'] and prior['archives_prior_unchanged']
target=OUT/label;target.mkdir(exist_ok=False)
for name in ('native_helpers.py','native_one.py','public_flow.py'):shutil.copyfile(OUT/name,target/name)
print(label,'prepared with independently passing admission and qualified instrumented public helper')
