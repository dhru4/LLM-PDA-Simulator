"""Continue after preserved preparation line-ending assertion; no scope change."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import os
import subprocess
import tomllib

ROOT = Path(__file__).resolve().parents[7]
OUT = Path(__file__).resolve().parent
NEW = Path('D:/ov/kit-app-template-llmpda-1103')
def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()
before = json.loads((OUT / 'before.json').read_text())
for item in before['frozen_candidate']:
    assert sha(ROOT / item['path']) == item['sha256']
for item in before['critical_inputs']:
    assert sha(item['path']) == item['sha256']
for name in ('llmpda.sim.kit', 'llmpda.sim.xr.kit'):
    assert sha(NEW / 'source/apps' / name) == sha(ROOT / 'apps/kit1103' / name)
assert sha(NEW / 'repo.toml') == before['repo_config']['sha256']
cache = NEW / '_build/windows-x86_64/release/extscache'
for item in before['cache_boundary']:
    path = Path(item['path'])
    assert path.resolve() == path.absolute() and not (path.stat().st_file_attributes & 0x400)
assert len(list(cache.iterdir())) == 204
desktop = NEW / 'source/apps/llmpda.sim.kit'
raw = desktop.read_bytes()
newline = b'\r\n' if b'[dependencies]\r\n' in raw else b'\n'
header = b'[dependencies]' + newline
assert raw.count(header) == 1 and b'"omni.physx.vehicle"' not in raw
insertion = b'"omni.physx.vehicle" = { version = "110.3.2", exact = true }' + newline
desktop.write_bytes(raw.replace(header, header + insertion))
expected = tomllib.loads((ROOT / 'apps/kit1103/llmpda.sim.kit').read_text())
expected['dependencies']['omni.physx.vehicle'] = {'version': '110.3.2', 'exact': True}
assert tomllib.loads(desktop.read_text()) == expected
(OUT / 'external_pre_resolution.json').write_text(json.dumps([
    {'path': str(NEW / 'source/apps' / name), 'sha256': sha(NEW / 'source/apps' / name)}
    for name in ('llmpda.sim.kit', 'llmpda.sim.xr.kit')], indent=2) + '\n')
env = os.environ.copy(); env['PM_PACKAGES_ROOT'] = str(NEW / '_verification/packman-isolated')
args = ['cmd.exe', '/d', '/c', str(NEW / 'repo.bat'), 'precache_exts', '-c', 'release', '-u']
record = {'started_utc': datetime.now(timezone.utc).isoformat(), 'argv': args,
          'cwd': str(NEW), 'env_overrides': {'PM_PACKAGES_ROOT': env['PM_PACKAGES_ROOT']},
          'native_scope': 'Official extension-precache only; no simulator/scene/Meta activation'}
with (OUT / 'official_precache.log').open('w', encoding='utf-8') as log:
    child = subprocess.Popen(args, cwd=NEW, env=env, stdout=log, stderr=subprocess.STDOUT)
    record['tool_child_pid'] = child.pid
    (OUT / 'official_command.json').write_text(json.dumps(record, indent=2) + '\n')
    record['exit_code'] = child.wait()
record['ended_utc'] = datetime.now(timezone.utc).isoformat()
(OUT / 'official_command.json').write_text(json.dumps(record, indent=2) + '\n')
print(json.dumps(record))
raise SystemExit(record['exit_code'])
