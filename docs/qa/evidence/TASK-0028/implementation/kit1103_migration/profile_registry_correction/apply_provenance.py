"""Copy only the independently approved exact supplemental profile policy bytes."""
from pathlib import Path
import hashlib
import json
import shutil
ROOT = Path(__file__).resolve().parents[7]
OUT = Path(__file__).resolve().parent
def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()
directory = ROOT / 'docs/qa/evidence/TASK-0028/orchestrator/repair3_runtime_correction_20261003'
authority = directory / 'profile_admission_authority.json'
approved = directory / 'approved_profile_application_provenance.json'
candidate = ROOT / 'apps/kit1103/application_provenance.json'
assert sha(authority) == 'c565b3048f06b9a355129b53d4f14ca7fdbed72dbc20078971a0f255dff5bd57'
assert sha(approved) == '2ff26dbe769d44e7c04fcac47ad6dcd42b4cf3a5a3de8847b9f7dbf969e46151'
assert sha(candidate) == 'd72b249c243179a78d0d0740e3b480f96cab7a8aaf1345392b6cf05bb358c1a4'
old = json.loads(candidate.read_text()); new = json.loads(approved.read_text())
policy = new.pop('profile_registry_packages')
assert new == old and policy == [json.loads(authority.read_text())['supplemental_package_policy']]
shutil.copyfile(candidate, OUT / 'before_application_provenance.json')
shutil.copyfile(ROOT / 'tests/test_kit1103_migration.py', OUT / 'before_test_kit1103_migration.py')
assert sha(OUT / 'before_test_kit1103_migration.py') == '45b460adec399d310fe66c78c9d29a168ecaeb09bff3f1a653545571f721e111'
shutil.copyfile(approved, candidate)
print(sha(candidate))
