"""Complete acquired graph/deltas and bounded preservation; no runtime imports."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import re
import subprocess
import tomllib

ROOT = Path(__file__).resolve().parents[7]
OUT = Path(__file__).resolve().parent
NEW = Path('D:/ov/kit-app-template-llmpda-1103')
def sha(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b''): h.update(chunk)
    return h.hexdigest()
def read(path): return json.loads(Path(path).read_text())
def git(path, *args):
    return subprocess.run(['git', '-C', str(path), *args], check=True, capture_output=True, text=True).stdout.strip()

before = read(OUT / 'before.json')
ancestor = read(before['ancestor_receipt']['path'])
assert sha(before['ancestor_receipt']['path']) == before['ancestor_receipt']['sha256']
packages = []
for folder in sorted((NEW / '_build/windows-x86_64/release/extscache').iterdir()):
    config = folder / 'config/extension.toml'
    assert config.is_file(), folder
    cfg = tomllib.loads(config.read_text())
    files = [{'path': str(p.relative_to(folder)).replace('\\', '/'), 'bytes': p.stat().st_size, 'sha256': sha(p)}
             for p in sorted(folder.rglob('*')) if p.is_file()]
    packages.append({'id': folder.name, 'path': str(folder), 'target': str(folder.resolve()),
        'is_link': folder.is_symlink(), 'windows_attributes': folder.stat().st_file_attributes,
        'package': cfg.get('package', {}), 'dependencies': cfg.get('dependencies', {}),
        'native': cfg.get('native', {}), 'python': cfg.get('python', {}),
        'config_sha256': sha(config), 'hash_scope': 'all installed files including generated cache extras',
        'installed_files_sha256': hashlib.sha256(json.dumps(files, sort_keys=True, separators=(',', ':')).encode()).hexdigest(),
        'files': files})
old = {p['id']: p for p in ancestor['new_complete_resolved_cache']}
new = {p['id']: p for p in packages}
file_deltas = []
for name in sorted(set(old) & set(new)):
    om = {p['path']: p for p in old[name]['files']}; nm = {p['path']: p for p in new[name]['files']}
    changed = [{'path': path, 'old': om.get(path), 'new': nm.get(path)}
               for path in sorted(set(om) | set(nm)) if om.get(path) != nm.get(path)]
    if changed: file_deltas.append({'id': name, 'changes': changed})
added = sorted(set(new) - set(old)); removed = sorted(set(old) - set(new))
replaced = []
def name_of(identity): return re.split(r'-\d', identity, 1)[0]
old_names = {name_of(p): p for p in old}; new_names = {name_of(p): p for p in new}
for name in sorted(set(old_names) & set(new_names)):
    if old_names[name] != new_names[name]: replaced.append({'name': name, 'old_id': old_names[name], 'new_id': new_names[name]})
apps = []
for name in ('llmpda.sim.kit', 'llmpda.sim.xr.kit'):
    project = ROOT / 'apps/kit1103' / name; external = NEW / 'source/apps' / name
    expected = tomllib.loads(project.read_text()); actual = tomllib.loads(external.read_text())
    old_lock = expected['settings']['app']['exts']['enabled']; new_lock = actual['settings']['app']['exts']['enabled']
    expected['settings']['app']['exts']['enabled'] = new_lock
    if name == 'llmpda.sim.kit': expected['dependencies']['omni.physx.vehicle'] = {'version': '110.3.2', 'exact': True}
    assert expected == actual, external
    apps.append({'project': str(project), 'project_frozen_sha256': sha(project), 'target': str(external),
        'post_resolution_sha256': sha(external), 'generated_lock': new_lock,
        'lock_added': sorted(set(new_lock) - set(old_lock)), 'lock_removed': sorted(set(old_lock) - set(new_lock)),
        'semantic_delta': 'exact desktop vehicle dependency plus generated lock only' if name == 'llmpda.sim.kit' else 'generated lock only; routingFalse retained'})
for item in before['frozen_candidate']: assert sha(ROOT / item['path']) == item['sha256'], item['path']
for item in before['critical_inputs']: assert sha(item['path']) == item['sha256'], item['path']
for item in before['profiles']:
    path = Path(item['path']); assert path.exists() == item['exists'], path
    if item['sha256']: assert sha(path) == item['sha256'], path
assert sha(NEW / 'repo.toml') == before['repo_config']['sha256']
assert str((NEW / '_build/windows-x86_64/release/kit').resolve()) == before['kernel_target']
provenance = read(ROOT / 'apps/kit1103/application_provenance.json')
for member in provenance['kernel_members']:
    assert sha(Path(before['kernel_target']) / member['path']) == member['sha256'], member['path']
protected = read(ROOT / 'docs/qa/evidence/TASK-0028/orchestrator/final_preservation_owner_block.json')
for item in protected['rows']: assert sha(ROOT / item['path']) == item['expected_sha256'], item['path']
prior = read(ROOT / 'docs/qa/evidence/TASK-0028/orchestrator/kit1103_owner_approval_20261003/prior_evidence_snapshot.json')['prior_evidence']
for item in prior: assert sha(item['path']) == item['sha256'], item['path']
old_state = read(OUT.parent / 'phase_a2/preservation_before.json')
for item in old_state['old_rows']: assert sha(item['path']) == item['sha256'], item['path']
old_root = Path(old_state['old_checkout'])
assert git(old_root, 'rev-parse', 'HEAD') == old_state['old_head']
assert git(old_root, 'status', '--short') == old_state['old_status']
assert str((old_root / '_build/windows-x86_64/release/kit').resolve()) == old_state['old_runtime_target']
links = [{'path': str(p), 'target': str(p.readlink())} for p in (old_root / '_build').rglob('*') if p.is_symlink()]
assert links == old_state['old_links']
process_before = read(OUT / 'processes_before.json'); process_after = read(OUT / 'processes_after.json')
assert process_before == process_after
log = (OUT / 'official_precache.log').read_text()
commands = [line for line in log.splitlines() if line.startswith('running kit for app precache, cmd:')]
assert len(commands) == 2 and all('--ext-precache-mode' in c and 'cachePrune/enabled=false' in c for c in commands)
assert read(OUT / 'official_command.json')['exit_code'] == 0
assert not any('llmpda.xr.meta_simulator' in line or 'llm_pda.simulator' in line for line in log.splitlines())
vehicle = next(p for p in packages if p['id'].startswith('omni.physx.vehicle-'))
assert vehicle['id'] == 'omni.physx.vehicle-110.3.2+110.3.0.wx64.r.cp312.u7f4'
for peer in ('omni.physx', 'omni.kit.property.physics', 'omni.physx.demos', 'omni.physx.ui'):
    assert vehicle['dependencies'][peer] == {'version': '110.3.2', 'exact': True}
    assert new_names[peer].startswith(peer + '-110.3.2+')
public_files = [Path(vehicle['target']) / path for path in ('config/extension.toml', 'omni/physxvehicle/__init__.py',
    'omni/physxvehicle/scripts/extension.py', 'docs/index.rst', 'docs/api/python.rst', 'docs/CHANGELOG.md')]
receipt = {'captured_utc': datetime.now(timezone.utc).isoformat(), 'stage': 'A3 environment/static only',
    'design_sha256': before['design_sha256'], 'ancestor_resolution_receipt_sha256': before['ancestor_receipt']['sha256'],
    'prior_package_count': len(old), 'new_package_count': len(new), 'new_file_count': sum(len(p['files']) for p in packages),
    'new_complete_resolved_cache': packages, 'added_ids': added, 'removed_ids': removed,
    'replaced_ids': replaced, 'common_package_file_deltas': file_deltas,
    'apps': apps, 'actual_kit_commands': commands,
    'observed_official_https_origins': sorted(set(re.findall(r'https://[^\s\'"<>]+', log))),
    'vehicle_public_files': [{'path': str(p), 'sha256': sha(p)} for p in public_files],
    'preservation': {'candidate_files': 9, 'shared_profile_paths': len(before['profiles']), 'shared_profile_current_bytes_unchanged': True,
        'prior_failure_before_profile': 'UNKNOWN / NOT_CAPTURED', 'kernel_members_matched': len(provenance['kernel_members']),
        'kernel_target_unchanged': True, 'protected_rows_matched': len(protected['rows']), 'prior_evidence_matched': len(prior),
        'old_critical_files_matched': len(old_state['old_rows']), 'old_links_matched': len(links),
        'old_head_status_target_unchanged': True, 'owner_meta_identity_unchanged': True,
        'post_processes': process_after, 'process_birth_endpoint_limit': 'Resolver births/endpoints not sampled; sequential official zero exits and post absence recorded.'},
    'windows_link_limit': 'is_link is Python symlink result; Windows reparse attributes and resolved target separately retained.',
    'integrity_limit': 'Installed SHA256 identity is not a publisher signature or published archive checksum.',
    'native_acceptance': 'NOT_EXECUTED; no scientific/vehicle input/Meta behavior tested', 'production_edit': 'NONE; B3 requires root graph review/new frozen authority'}
(OUT / 'resolution_receipt.json').write_text(json.dumps(receipt, indent=2) + '\n')
print(json.dumps({'receipt_sha256': sha(OUT / 'resolution_receipt.json'), 'packages': len(new),
    'files': receipt['new_file_count'], 'added': added, 'removed': removed, 'replaced': replaced,
    'common_packages_with_file_deltas': len(file_deltas), 'kernel_members_matched': len(provenance['kernel_members'])}))
