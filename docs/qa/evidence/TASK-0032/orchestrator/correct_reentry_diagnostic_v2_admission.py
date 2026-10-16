"""Add the two exact public supervisor admission fields; preserve prior receipt."""
import hashlib, json
from pathlib import Path
E=Path(__file__).resolve().parents[1]; ROOT=E.parents[3]
H=E/'qa_cycle_18/reentry_diagnostic_v2'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
old=E/'orchestrator/qa18_reentry_diagnostic_v2_admission.json'
assert sha(old)=='c30e7c6c3e4abb371bda70d22078bf83f6e1cd494495746c2b9b54d571220a96'
value=read(old)
for p,h in value['pins'].items():assert sha(ROOT/p)==h,p
assert not (ROOT/value['output']).exists()
value['helper_freeze_sha256']='025813e340cc655426866190c640939aefe4a5a8efd4cba4c52c48299b199445'
value['recipe_sha256']='e414751ce4b1eadd1a9cab91030aa6e03498186a234957a0d6239884f18a19ea'
assert sha(H/'freeze.json')==value['helper_freeze_sha256'] and sha(H/'recipe.json')==value['recipe_sha256']
value['admission_schema_correction']={'previous_sha256':sha(old),'reason':'Add supervisor-required exact freeze/recipe fields previously present only inside pins. Initial attempt stopped at admission read before inventory/output/credentials/runtime. All scope, guards, pins and authorization unchanged.','test_replay':False,'cycle_increment':0}
dest=E/'orchestrator/qa18_reentry_diagnostic_v2_admission_r2.json';assert not dest.exists()
dest.write_text(json.dumps(value,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'path':str(dest),'sha256':sha(dest)}))
