"""Required approved offline checks; no native simulation/Meta acceptance."""
from pathlib import Path
import hashlib
import json
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[7]
OUT = Path(__file__).resolve().parent
OLD = 'D:/ov/kit-app-template/_build/windows-x86_64/release'
NEW = 'D:/ov/kit-app-template-llmpda-1103/_build/windows-x86_64/release'
PROFILE = Path('D:/ov/kit-app-template-llmpda-1103/_profiles/task3-1103')
records = []
profile_existed = PROFILE.exists()
def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def run(name, arguments):
    command = [sys.executable, *arguments]
    with (OUT / (name + '.log')).open('w', encoding='utf-8') as log:
        result = subprocess.run(command, cwd=ROOT, stdout=log, stderr=subprocess.STDOUT)
    records.append({'name': name, 'argv': command, 'exit_code': result.returncode})
    print(json.dumps(records[-1]), flush=True)
    assert result.returncode == 0, name

for name, args in [
    ('validate_project', ['tools/validate_project.py']),
    ('validate_usd', ['tools/validate_usd_paths.py', 'scenes/highway_v4_physics.usda']),
    ('validate_applications', ['tools/validate_applications.py']),
    ('targeted_meta', ['-m', 'unittest', 'discover', '-s', 'tests', '-p', 'test_meta_xr_simulator.py', '-v']),
    ('full_units', ['-m', 'unittest', 'discover', '-s', 'tests', '-v']),
    ('build_extension_1', ['tools/build_extension.py']),
]: run(name, args)
archive = ROOT / 'dist' / ('llm_pda.simulator-' + (ROOT / 'VERSION').read_text().strip() + '.zip')
first = sha(archive)
assert first == '584fc605a3ff8e77fe98e9bedef57fc2f8d98426f88c3eaa184377a6a4f281c4'
run('build_extension_2', ['tools/build_extension.py'])
assert sha(archive) == first
for name, args in [
    ('foundation_desktop', ['tools/launch_simulator.py', '--kit-root', OLD, '--mode', 'desktop', '--dry-run']),
    ('foundation_xr', ['tools/launch_simulator.py', '--kit-root', OLD, '--mode', 'xr', '--dry-run']),
    ('legacy_meta_default', ['tools/launch_meta_xr_simulator.py', '--kit-root', OLD, '--dry-run']),
    ('legacy_meta_opt_in', ['tools/launch_meta_xr_simulator.py', '--kit-root', OLD, '--start-viewing', '--dry-run']),
    ('migration_desktop', ['tools/launch_kit1103.py', '--kit-root', NEW, '--mode', 'desktop', '--dry-run']),
    ('migration_xr', ['tools/launch_kit1103.py', '--kit-root', NEW, '--mode', 'xr', '--dry-run']),
    ('migration_meta_default', ['tools/launch_meta_xr_simulator.py', '--kit-root', NEW, '--migration-receipt', 'apps/kit1103/application_provenance.json', '--dry-run']),
    ('migration_meta_opt_in', ['tools/launch_meta_xr_simulator.py', '--kit-root', NEW, '--migration-receipt', 'apps/kit1103/application_provenance.json', '--start-viewing', '--dry-run']),
]:
    run(name, args)
    data = json.loads((OUT / (name + '.log')).read_text())
    if name.startswith('migration_'):
        command = data['argv']; index = command.index('--portable-root')
        assert command[index + 1] == str(PROFILE)
        assert data['environment_overrides']['OMNICLIENT_HUB_MODE'] == 'disabled'
        assert str(ROOT / 'apps') not in command
    assert PROFILE.exists() == profile_existed, 'Dry-run profile mutation'
(OUT / 'checks_receipt.json').write_text(json.dumps({'commands': records, 'dry_runs': 8,
    'deterministic_zip_sha256': first, 'deterministic_match': True,
    'profile_existed_before': profile_existed, 'profile_exists_after': PROFILE.exists(),
    'native_acceptance': 'NOT_EXECUTED'}, indent=2) + '\n')
