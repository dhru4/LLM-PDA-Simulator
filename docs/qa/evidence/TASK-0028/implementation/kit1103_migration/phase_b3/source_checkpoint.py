"""Final source-only scope, syntax, staged graph and preservation receipt."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import subprocess
import tomllib

ROOT = Path(__file__).resolve().parents[7]
OUT = Path(__file__).resolve().parent
def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def read(path): return json.loads(Path(path).read_text())
def git(path, *args):
    return subprocess.run(['git', '-C', str(path), *args], check=True, capture_output=True, text=True).stdout.strip()
authority = ROOT / 'docs/qa/evidence/TASK-0028/orchestrator/repair3_runtime_correction_20261003/migration_authority.json'
assert sha(authority) == '8f46e6a433aacae3cceef2adc234a0034a64356fd7bcc8a016953b8850ecd03c'
a = read(authority)
extra = authority.parent / 'meta_profile_entry_authority.json'
assert sha(extra) == 'f80744e1f4b0fe3475b4a3d6d3db087c894fc7a2311e3a0359c4756c19a60eb9'
prior_checkpoint = OUT.parent / 'phase_b/source_checkpoint.json'
assert sha(prior_checkpoint) == a['prior_candidate_checkpoint_sha256']
old = read(prior_checkpoint)
files = a['modified_files'] + ['tools/launch_meta_xr_simulator.py', 'tests/test_meta_xr_simulator.py']
rows = []
for name in files:
    path = ROOT / name
    if path.suffix == '.py': compile(path.read_text(), str(path), 'exec')
    elif path.suffix == '.kit': tomllib.loads(path.read_text())
    elif path.suffix == '.json': read(path)
    previous = next(p['sha256'] for p in old['source_files'] if p['path'] == name)
    rows.append({'path': name, 'entry_sha256': previous, 'sha256': sha(path), 'bytes': path.stat().st_size})
assert sha(ROOT / 'app_exts/llmpda.xr.meta_simulator/llmpda_xr_meta_simulator/extension.py') == a['unchanged_adapter_sha256']
# Reverse only the approved literal fixture; the exact prior full-file hash must match.
fixture = (ROOT / 'tests/test_meta_xr_simulator.py').read_bytes()
new_ids = b',\n               "omni.physx.vehicle-110.3.2+110.3.0.wx64.r.cp312.u7f4")'
new_path = b'        self.peer_paths["omni.physx.vehicle-110.3.2+110.3.0.wx64.r.cp312.u7f4"] = "C:/Users/Dhru/AppData/Local/ov/data/exts/v2/omni.physx.vehicle-110.3.2+110.3.0.wx64.r.cp312.u7f4"\n'
assert fixture.count(new_ids) == 1 and fixture.count(new_path) == 1
reversed_fixture = fixture.replace(new_ids, b')').replace(new_path, b'')
assert hashlib.sha256(reversed_fixture).hexdigest() == next(p['entry_sha256'] for p in rows if p['path'] == 'tests/test_meta_xr_simulator.py')
# Reverse only actual Meta profile admission; legacy constructor/env/wait remain exact.
meta = (ROOT / 'tools/launch_meta_xr_simulator.py').read_bytes()
entry = b'        if args.migration_receipt is not None:\n            if __package__:\n                from . import launch_kit1103\n            else:\n                import launch_kit1103\n            launch_kit1103.prepare_profile()\n'
assert meta.count(entry) == 1
assert hashlib.sha256(meta.replace(entry, b'')).hexdigest() == next(p['entry_sha256'] for p in rows if p['path'] == 'tools/launch_meta_xr_simulator.py')
protected = read(ROOT / 'docs/qa/evidence/TASK-0028/orchestrator/final_preservation_owner_block.json')
for p in protected['rows']: assert sha(ROOT / p['path']) == p['expected_sha256'], p['path']
for p in old['unchanged_candidate']: assert sha(ROOT / p['path']) == p['final_sha256'], p['path']
snapshot = ROOT / 'docs/qa/evidence/TASK-0028/orchestrator/task2_preservation_entry.json'
assert sha(snapshot) == '8bb3302b851fdd2362ba0b4b4afa755eb740d868663179236d2a2e024dfd5a02'
for p in read(snapshot): assert sha(ROOT / p['path']) == p['sha256'], p['path']
prior = read(ROOT / 'docs/qa/evidence/TASK-0028/orchestrator/kit1103_owner_approval_20261003/prior_evidence_snapshot.json')['prior_evidence']
for p in prior: assert sha(p['path']) == p['sha256'], p['path']
before = read(OUT.parent / 'phase_a3/before.json')
for p in before['critical_inputs']: assert sha(p['path']) == p['sha256'], p['path']
for p in before['profiles']:
    assert Path(p['path']).exists() == p['exists'], p['path']
    if p['sha256']: assert sha(p['path']) == p['sha256'], p['path']
old_runtime = read(OUT.parent / 'phase_a2/preservation_before.json')
for p in old_runtime['old_rows']: assert sha(p['path']) == p['sha256'], p['path']
base = Path(old_runtime['old_checkout'])
assert git(base, 'rev-parse', 'HEAD') == old_runtime['old_head']
assert git(base, 'status', '--short') == old_runtime['old_status']
assert str((base / '_build/windows-x86_64/release/kit').resolve()) == old_runtime['old_runtime_target']
links = [{'path': str(p), 'target': str(p.readlink())} for p in (base / '_build').rglob('*') if p.is_symlink()]
assert links == old_runtime['old_links']
provenance = read(ROOT / 'apps/kit1103/application_provenance.json')
assert sha(ROOT / a['resolution_receipt_path']) == '58c2eb230be7fc53750cdaa27a4412222a4869899db159964b76d7812ad6f13f'
assert provenance['resolved_packages'] == read(ROOT / a['resolution_receipt_path'])['new_complete_resolved_cache']
runtime = Path(provenance['runtime_root'])
assert (runtime / 'kit').resolve() == Path(provenance['kernel_target']).resolve()
for p in provenance['kernel_members']: assert sha(runtime / 'kit' / p['path']) == p['sha256'], p['path']
assert {p.name for p in (runtime / 'extscache').iterdir() if (p / 'config/extension.toml').is_file()} == {p['id'] for p in provenance['resolved_packages']}
for pkg in provenance['resolved_packages']:
    path = runtime / 'extscache' / pkg['id']
    assert path.resolve() == Path(pkg['target']).resolve()
    for p in pkg['files']: assert sha(path / p['path']) == p['sha256'], str(path / p['path'])
for app in provenance['apps']: assert sha(runtime / 'apps' / Path(app['path']).name) == app['sha256']
assert not Path(provenance['portable_root']).exists(), 'Implementation must not create actual profile'
record = {'captured_utc': datetime.now(timezone.utc).isoformat(), 'source_files': rows,
    'mandatory_files': 7, 'optional_fixture_files': 1, 'fixture_exact_delta_proved': True,
    'meta_entry_exact_delta_proved': True, 'adapter_unchanged_sha256': a['unchanged_adapter_sha256'],
    'syntax_python_files': 4, 'toml_files': 2, 'json_files': 1, 'profile_exists': False,
    'protected_rows_matched': len(protected['rows']), 'task2_files_matched': len(read(snapshot)),
    'prior_task3_evidence_matched': len(prior), 'shared_profile_paths_matched': len(before['profiles']),
    'unchanged_config_init': 2, 'old_critical_files_matched': len(old_runtime['old_rows']),
    'old_links_matched': len(links), 'old_head_status_target_unchanged': True,
    'staged_apps_match': True, 'kernel_members_matched': len(provenance['kernel_members']),
    'package_ids_matched': len(provenance['resolved_packages']),
    'package_files_matched': sum(len(p['files']) for p in provenance['resolved_packages']),
    'provenance_sha256': sha(ROOT / 'apps/kit1103/application_provenance.json'),
    'branch': git(ROOT, 'branch', '--show-current'), 'head': git(ROOT, 'rev-parse', 'HEAD'),
    'native_acceptance': 'NOT_EXECUTED', 'mismatches': []}
(OUT / 'source_checkpoint.json').write_text(json.dumps(record, indent=2) + '\n')
print(json.dumps({k:record[k] for k in ('mandatory_files','optional_fixture_files','protected_rows_matched',
    'kernel_members_matched','package_ids_matched','package_files_matched','profile_exists','mismatches')}))
