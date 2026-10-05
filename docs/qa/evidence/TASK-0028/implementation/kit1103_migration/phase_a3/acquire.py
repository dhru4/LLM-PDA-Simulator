"""Approved external-only vehicle dependency resolution; frozen production unchanged."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import os
import shutil
import subprocess
import tomllib

ROOT = Path(__file__).resolve().parents[7]
OUT = Path(__file__).resolve().parent
NEW = Path('D:/ov/kit-app-template-llmpda-1103')
BACKUP = NEW / '_verification/repair3/before'
PROFILES = Path('C:/Users/Dhru/AppData/Local/ov/data/Kit')

def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def row(path):
    path = Path(path)
    return {'path': str(path), 'exists': path.exists(),
            'sha256': sha(path) if path.is_file() else None,
            'bytes': path.stat().st_size if path.is_file() else None}
def profile_rows():
    result = []
    for name in ('llmpda.sim', 'llmpda.sim.xr'):
        base = PROFILES / name / '0.1'
        result.append(row(base / 'user.config.json'))
        if base.exists():
            result.extend(row(p) for p in sorted(base.rglob('*')) if p.is_file()
                          and p.name != 'user.config.json' and p.suffix in ('.json', '.toml', '.kit', '.cfg'))
    return result
def read(path): return json.loads(Path(path).read_text())

design = ROOT / 'docs/qa/evidence/TASK-0028/research/kit1103_migration/repair3-isolation-and-vehicle-design-r1.md'
assert sha(design) == '10733ab26645aeceb1be4f71fb3b3c2a0eb17f809768736e6274030b4c22cf00'
checkpoint = read(OUT.parent / 'phase_b/source_checkpoint.json')
for item in checkpoint['source_files']:
    assert sha(ROOT / item['path']) == item['sha256'], item['path']
ancestor = OUT.parent / 'phase_a2/resolution_receipt.json'
assert sha(ancestor) == '8067267038a8a992d3839a1ed63e6a4a06f7447aeed8f11a9770a3db5b40eef0'
cache = NEW / '_build/windows-x86_64/release/extscache'
assert cache.resolve() == cache.absolute()
boundaries = []
for path in (cache, *cache.parents):
    if path == NEW.parent: break
    assert path.resolve() == path.absolute(), path
    assert not (path.stat().st_file_attributes & 0x400), path
    boundaries.append({'path': str(path), 'resolved': str(path.resolve()), 'attributes': path.stat().st_file_attributes})
assert len(list(cache.iterdir())) == 204
config = tomllib.loads((NEW / 'repo.toml').read_text())['repo_precache_exts']
assert config['apps'] == ['${root}/source/apps/llmpda.sim.kit', '${root}/source/apps/llmpda.sim.xr.kit']
assert config['generated_app_path'] == ''
assert config['kit_env_vars'] == {'OMNICLIENT_HUB_MODE': 'disabled'}
assert config['kit_extra_args']['++'] == ['--/exts/omni.kit.registry.nucleus/cachePrune/enabled=false']
assert not BACKUP.exists(), 'Do not overwrite previous acquisition snapshots'
BACKUP.mkdir(parents=True)
apps = []
for name in ('llmpda.sim.kit', 'llmpda.sim.xr.kit'):
    source = ROOT / 'apps/kit1103' / name
    target = NEW / 'source/apps' / name
    shutil.copyfile(target, BACKUP / (name + '.external-before'))
    shutil.copyfile(source, BACKUP / (name + '.project-before'))
    apps.append({'project': row(source), 'external': row(target),
                 'external_lock': tomllib.loads(target.read_text()).get('settings', {}).get('app', {}).get('exts', {}).get('enabled', [])})
profiles = profile_rows()
for item in profiles:
    path = Path(item['path'])
    if path.is_file():
        copy = BACKUP / 'shared_profiles' / path.relative_to(PROFILES)
        copy.parent.mkdir(parents=True, exist_ok=True); shutil.copyfile(path, copy)
receipt = read(ROOT / 'apps/kit1103/application_provenance.json')
critical = [row(Path(item['path']) if Path(item['path']).is_absolute() else ROOT / item['path'])
            for item in receipt['source_inputs'] + receipt['meta_files']]
before = {'captured_utc': datetime.now(timezone.utc).isoformat(), 'design_sha256': sha(design),
          'frozen_candidate': checkpoint['source_files'], 'apps': apps, 'profiles': profiles,
          'prior_failure_before_profile': 'UNKNOWN / NOT_CAPTURED; this is current pre-A3 state only',
          'critical_inputs': critical, 'ancestor_receipt': row(ancestor),
          'repo_config': row(NEW / 'repo.toml'), 'kernel_target': str((NEW / '_build/windows-x86_64/release/kit').resolve()),
          'kernel_marker': row(NEW / '_build/windows-x86_64/release/kit/.packman.sha1'),
          'cache_boundary': boundaries, 'new_cache_package_count': 204, 'backup': str(BACKUP)}
(OUT / 'before.json').write_text(json.dumps(before, indent=2) + '\n')
for name in ('llmpda.sim.kit', 'llmpda.sim.xr.kit'):
    shutil.copyfile(ROOT / 'apps/kit1103' / name, NEW / 'source/apps' / name)
desktop = NEW / 'source/apps/llmpda.sim.kit'
raw = desktop.read_bytes()
assert b'"omni.physx.vehicle"' not in raw
insertion = b'"omni.physx.vehicle" = { version = "110.3.2", exact = true }\n'
assert raw.count(b'[dependencies]\n') == 1
desktop.write_bytes(raw.replace(b'[dependencies]\n', b'[dependencies]\n' + insertion))
expected = tomllib.loads((ROOT / 'apps/kit1103/llmpda.sim.kit').read_text())
expected['dependencies']['omni.physx.vehicle'] = {'version': '110.3.2', 'exact': True}
assert tomllib.loads(desktop.read_text()) == expected
assert sha(NEW / 'source/apps/llmpda.sim.xr.kit') == sha(ROOT / 'apps/kit1103/llmpda.sim.xr.kit')
(OUT / 'external_pre_resolution.json').write_text(json.dumps([row(desktop), row(NEW / 'source/apps/llmpda.sim.xr.kit')], indent=2) + '\n')
env = os.environ.copy(); env['PM_PACKAGES_ROOT'] = str(NEW / '_verification/packman-isolated')
args = ['cmd.exe', '/d', '/c', str(NEW / 'repo.bat'), 'precache_exts', '-c', 'release', '-u']
command = {'started_utc': datetime.now(timezone.utc).isoformat(), 'argv': args, 'cwd': str(NEW),
           'env_overrides': {'PM_PACKAGES_ROOT': env['PM_PACKAGES_ROOT']},
           'native_scope': 'Official extension-precache only; no simulator, scene or Meta activation'}
with (OUT / 'official_precache.log').open('w', encoding='utf-8') as log:
    child = subprocess.Popen(args, cwd=NEW, env=env, stdout=log, stderr=subprocess.STDOUT)
    command['tool_child_pid'] = child.pid
    (OUT / 'official_command.json').write_text(json.dumps(command, indent=2) + '\n')
    command['exit_code'] = child.wait()
command['ended_utc'] = datetime.now(timezone.utc).isoformat()
(OUT / 'official_command.json').write_text(json.dumps(command, indent=2) + '\n')
print(json.dumps(command))
raise SystemExit(command['exit_code'])
