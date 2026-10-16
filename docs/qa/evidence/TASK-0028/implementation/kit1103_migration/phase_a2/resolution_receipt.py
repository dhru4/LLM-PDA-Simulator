"""Read-only complete resolved graph and scoped migration identity receipt."""
from pathlib import Path
import hashlib
import json
import re
import subprocess
import tomllib
from datetime import datetime, timezone

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[6]
NEW = Path('D:/ov/kit-app-template-llmpda-1103')
OLD = Path('D:/ov/kit-app-template')
SUFFIX = '_build/windows-x86_64/release/extscache'

def sha(path):
    digest = hashlib.sha256()
    with path.open('rb') as f:
        for data in iter(lambda: f.read(1024 * 1024), b''):
            digest.update(data)
    return digest.hexdigest()

def graph(base, full):
    result = []
    for package in sorted((base / SUFFIX).iterdir()):
        cfg = package / 'config/extension.toml'
        if not cfg.is_file():
            continue
        config = tomllib.loads(cfg.read_text(encoding='utf-8'))
        files = sorted(p for p in package.rglob('*') if p.is_file()) if full else [cfg]
        rows = [{'path': str(p.relative_to(package)).replace('\\', '/'),
                 'bytes': p.stat().st_size, 'sha256': sha(p)} for p in files]
        aggregate = hashlib.sha256(json.dumps(rows, sort_keys=True, separators=(',', ':')).encode()).hexdigest()
        result.append({'id': package.name, 'path': str(package), 'target': str(package.resolve()),
            'is_link': package.is_symlink(), 'package': config.get('package', {}),
            'dependencies': config.get('dependencies', {}), 'native': config.get('native', {}),
            'python': config.get('python', {}), 'config_sha256': sha(cfg),
            'hash_scope': 'all installed files' if full else 'config only',
            'installed_files_sha256': aggregate, 'files': rows})
    return result

before_inputs = json.loads((OUT / 'configuration_receipt.json').read_text())
apps = []
for entry in before_inputs['apps']:
    target = Path(entry['target'])
    source = Path(entry['source'])
    before = tomllib.loads(source.read_text())
    after = tomllib.loads(target.read_text())
    before['package']['version'] = '0.1.1'
    if target.name.endswith('.xr.kit'):
        before['dependencies']['llmpda.sim']['version'] = '=0.1.1'
    lock = after.get('settings', {}).get('app', {}).get('exts', {}).get('enabled', [])
    for value in (before, after):
        table = value.get('settings', {}).get('app', {}).get('exts')
        if table is not None:
            table.pop('enabled', None)
            if not table:
                value['settings']['app'].pop('exts')
    assert before == after, target
    apps.append({**entry, 'post_resolution_sha256': sha(target),
        'generated_lock': lock, 'semantic_comparison_after_resolution':
        'only approved package/dependency versions and generated lock changes'})

new = graph(NEW, True)
old = graph(OLD, False)
def by_name(rows):
    # IDs are name-version+target; names contain no numeric version delimiter.
    return {re.split(r'-\d', r['id'], 1)[0]: r for r in rows}
oldmap, newmap = by_name(old), by_name(new)
differences = [{'name': name, 'old_id': oldmap.get(name, {}).get('id'),
    'new_id': newmap.get(name, {}).get('id'),
    'old_config_sha256': oldmap.get(name, {}).get('config_sha256'),
    'new_config_sha256': newmap.get(name, {}).get('config_sha256')}
    for name in sorted(set(oldmap) | set(newmap))
    if oldmap.get(name, {}).get('id') != newmap.get(name, {}).get('id')
    or oldmap.get(name, {}).get('config_sha256') != newmap.get(name, {}).get('config_sha256')]
log = (OUT / 'isolated_precache.log').read_text()
commands = [line for line in log.splitlines() if line.startswith('running kit for app precache, cmd:')]
assert len(commands) == 2
assert all('--ext-precache-mode' in cmd and '--/exts/omni.kit.registry.nucleus/cachePrune/enabled=false' in cmd for cmd in commands)
assert not any('llmpda.xr.meta_simulator' in line or 'llm_pda.simulator' in line for line in log.splitlines())
urls = sorted(set(re.findall(r'https://[^\s\'"<>]+', log)))
changes = subprocess.run(['git', '-C', str(NEW), 'diff', '--', 'premake5.lua', 'repo.toml'],
                         capture_output=True, text=True, check=True).stdout
(OUT / 'external_checkout.diff').write_text(changes)
status = subprocess.run(['git', '-C', str(NEW), 'status', '--short'],
                        capture_output=True, text=True, check=True).stdout
record = {'captured_utc': datetime.now(timezone.utc).isoformat(), 'apps': apps,
    'new_complete_resolved_cache': new, 'old_graph_metadata_only': old,
    'graph_difference': differences, 'actual_kit_commands': commands,
    'observed_official_https_origins': urls, 'new_checkout_status': status,
    'native_process_birth_limits': 'XR resolver birth captured during; desktop birth not sampled. Both sequential official tool invocations returned zero. Post-state checked separately.',
    'integrity_limit': 'Installed file hashes are reproducible local identity, not independently verified publisher signatures or registry ZIP checksums.',
    'acceptance': 'NOT_EXECUTED: dependency preparation only; physics/scientific/render/Meta equivalence requires independent baseline-first QA.'}
(OUT / 'resolution_receipt.json').write_text(json.dumps(record, indent=2) + '\n')
print(json.dumps({'new_packages': len(new), 'new_installed_files_hashed': sum(len(r['files']) for r in new),
    'old_graph_packages_metadata': len(old), 'graph_changes': len(differences), 'kit_commands': len(commands)}))
