"""Fail closed on actual public resolved precacher configuration and paths."""
from pathlib import Path
import json
import tomllib
import hashlib
from string import Template

OUT = Path(__file__).resolve().parent
NEW = Path('D:/ov/kit-app-template-llmpda-1103')
config = tomllib.loads((OUT / 'isolated_config.log').read_text())['repo_precache_exts']
expected_apps = [str(NEW / 'source/apps' / n).replace('\\', '/')
                 for n in ('llmpda.sim.kit', 'llmpda.sim.xr.kit')]
assert config['apps'] == expected_apps, config['apps']
assert config['generated_app_path'] == ''
expected_args = ['--portable-root', str(NEW / '_build/windows-x86_64/${config}').replace('\\', '/'),
                 '--/app/extensions/generateVersionLockSkipLocalExts=1',
                 '--/exts/omni.kit.registry.nucleus/cachePrune/enabled=false']
assert config['kit_extra_args'] == expected_args, config['kit_extra_args']
assert config['kit_env_vars']['OMNICLIENT_HUB_MODE'] == 'disabled'
def resolve(value):
    # Same public string.Template substitution used by precache_exts.py:29–33.
    return Template(value).substitute(config='release', platform='windows-x86_64')
assert resolve(config['kit_path']).replace('\\', '/') == str(NEW / '_build/windows-x86_64/release/kit/kit.exe').replace('\\', '/')
cache = Path(resolve(config['cache_path']))
expected_cache = NEW / '_build/windows-x86_64/release/extscache'
assert cache == expected_cache, cache
assert cache.resolve() == expected_cache.absolute(), cache.resolve()
checks = []
for p in (cache, *cache.parents):
    if p == NEW.parent:
        break
    assert not p.is_symlink(), p
    checks.append({'path': str(p), 'exists': p.exists(), 'is_symlink': p.is_symlink(), 'resolved': str(p.resolve())})
assert not (NEW / 'source/extensions').exists()
tools = []
for name in ('repo_man', 'repo_kit_tools'):
    target = (NEW / '_repo/deps' / name).resolve()
    assert str(target).startswith(str(NEW / '_verification/packman-isolated'))
    files = sorted(p for p in target.rglob('*') if p.is_file() and p.suffix in ('.toml', '.py', '.txt'))
    tools.append({'name': name, 'target': str(target), 'files': [
        {'relative_path': str(p.relative_to(target)), 'sha256': hashlib.sha256(p.read_bytes()).hexdigest()}
        for p in files]})
(OUT / 'resolver_preflight.json').write_text(json.dumps({'config': config,
    'cache_path_checks': checks, 'tool_identity': tools,
    'status': 'PASS', 'native_execution': 'NOT_EXECUTED_AT_PREFLIGHT'}, indent=2) + '\n')
print('PASS exact new apps, kernel, inherited argv, isolated tool targets and non-linked new cache.')
