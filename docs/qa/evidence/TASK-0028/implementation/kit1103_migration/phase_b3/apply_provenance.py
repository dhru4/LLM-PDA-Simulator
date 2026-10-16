"""Approved B3 app/complete graph copy and self-contained candidate provenance."""
from pathlib import Path
import hashlib
import json
import shutil

ROOT = Path(__file__).resolve().parents[7]
OUT = Path(__file__).resolve().parent
def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()
authority = ROOT / 'docs/qa/evidence/TASK-0028/orchestrator/repair3_runtime_correction_20261003/migration_authority.json'
assert sha(authority) == '8f46e6a433aacae3cceef2adc234a0034a64356fd7bcc8a016953b8850ecd03c'
a = json.loads(authority.read_text())
extra = authority.parent / 'meta_profile_entry_authority.json'
assert sha(extra) == 'f80744e1f4b0fe3475b4a3d6d3db087c894fc7a2311e3a0359c4756c19a60eb9'
resolved = ROOT / a['resolution_receipt_path']
assert sha(resolved) == '58c2eb230be7fc53750cdaa27a4412222a4869899db159964b76d7812ad6f13f'
r = json.loads(resolved.read_text())
path = ROOT / 'apps/kit1103/application_provenance.json'
assert sha(path) == '0b5af1af0f31a78b671e1682af0ebf64a9226424a706aca3e4d3ccb0778e115e'
shutil.copyfile(path, OUT / 'ancestor_application_provenance.json')
p = json.loads(path.read_text())
p['ancestor_provenance_sha256'] = sha(path)
p['ancestor_resolution_receipt_sha256'] = p['resolution_receipt_sha256']
p['resolution_receipt_sha256'] = sha(resolved)
p['resolved_packages'] = r['new_complete_resolved_cache']
p['official_origins'] = sorted(set(p['official_origins']) | set(r['observed_official_https_origins']))
p['portable_root'] = a['portable_root']
p['child_environment_overrides'] = a['child_environment_overrides']
p['profile_ownership'] = 'Absent or exclusive exact task-owned marker; no copied old preferences, no reparse escape'
p['vehicle_dependency'] = a['vehicle_dependency']
p['runtime_peers'].append('omni.physx.vehicle')
for item, approved in zip(p['apps'], a['resolved_apps']):
    source = Path(approved['target'])
    assert sha(source) == approved['post_resolution_sha256']
    target = ROOT / item['path']
    shutil.copyfile(source, target)
    item['sha256'] = sha(target)
    item['resolved_copy_sha256'] = sha(source)
    item['generated_lock'] = approved['generated_lock']
path.write_text(json.dumps(p, indent=2) + '\n', encoding='utf-8')
launcher = ROOT / 'tools/launch_kit1103.py'
source = launcher.read_text()
old = "PROVENANCE_SHA256 = '0b5af1af0f31a78b671e1682af0ebf64a9226424a706aca3e4d3ccb0778e115e'"
assert source.count(old) == 1
launcher.write_text(source.replace(old, "PROVENANCE_SHA256 = '" + sha(path) + "'"), encoding='utf-8')
print(json.dumps({'provenance_sha256': sha(path), 'packages': len(p['resolved_packages']),
                  'profile': p['portable_root'], 'app_hashes': [item['sha256'] for item in p['apps']]}))
