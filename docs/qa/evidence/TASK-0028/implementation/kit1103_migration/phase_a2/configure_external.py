"""Apply only frozen phase-A2 inputs to the new external checkout."""
from pathlib import Path
import hashlib
import json
import tomllib

ROOT = Path(__file__).resolve().parents[7]
NEW = Path('D:/ov/kit-app-template-llmpda-1103')
OUT = Path(__file__).resolve().parent

def sha(data):
    return hashlib.sha256(data).hexdigest()

records = []
for name in ('llmpda.sim.kit', 'llmpda.sim.xr.kit'):
    source = ROOT / 'apps' / name
    before = source.read_bytes()
    after = before.replace(b'version = "0.1.0"', b'version = "0.1.1"', 1)
    if name.endswith('.xr.kit'):
        after = after.replace(b'version = "=0.1.0"', b'version = "=0.1.1"', 1)
    a, b = tomllib.loads(before.decode()), tomllib.loads(after.decode())
    a['package']['version'] = '0.1.1'
    if name.endswith('.xr.kit'):
        a['dependencies']['llmpda.sim']['version'] = '=0.1.1'
    assert a == b
    target = NEW / 'source/apps' / name
    assert not target.exists(), target
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(after)
    records.append({'source': str(source), 'target': str(target),
                    'source_sha256': sha(before), 'pre_resolution_sha256': sha(after),
                    'semantic_comparison': 'exact approved version changes only'})

premake = NEW / 'premake5.lua'
before = premake.read_bytes()
assert b'define_app("llmpda.sim' not in before
premake.write_bytes(before + b'\r\ndefine_app("llmpda.sim.kit")\r\ndefine_app("llmpda.sim.xr.kit")\r\n')
repo = NEW / 'repo.toml'
before = repo.read_bytes()
old = b'apps = [\r\n]\r\n'
new = b'apps = [\r\n    "${root}/source/apps/llmpda.sim.kit",\r\n    "${root}/source/apps/llmpda.sim.xr.kit",\r\n]\r\n'
assert before.count(old) == 1
after = before.replace(old, new)
old = b'generated_app_path = "${root}/_build/apps/exts.deps.generated.kit"'
new = b'generated_app_path = ""\r\nkit_extra_args."++" = ["--/exts/omni.kit.registry.nucleus/cachePrune/enabled=false"]\r\nkit_env_vars.OMNICLIENT_HUB_MODE = "disabled"'
assert after.count(old) == 1
after = after.replace(old, new)
repo.write_bytes(after)
(OUT / 'configuration_receipt.json').write_text(json.dumps({'apps': records,
    'premake_sha256': sha(premake.read_bytes()), 'repo_sha256': sha(after),
    'parsed_precache_config': tomllib.loads(after.decode())['repo_precache_exts']}, indent=2) + '\n')
print('Configured only frozen external phase A2 inputs.')
