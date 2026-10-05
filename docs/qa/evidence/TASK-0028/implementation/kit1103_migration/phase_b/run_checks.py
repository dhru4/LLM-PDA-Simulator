"""Required source-only packaging and explicit dry runs; no native launch."""
from pathlib import Path
import hashlib
import json
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[7]
OUT = Path(__file__).resolve().parent
OLD = 'D:/ov/kit-app-template/_build/windows-x86_64/release'
NEW = 'D:/ov/kit-app-template-llmpda-1103/_build/windows-x86_64/release'
RECEIPT = 'apps/kit1103/application_provenance.json'

def run(name, arguments):
    command = [sys.executable, *arguments]
    with (OUT / (name + '.log')).open('w', encoding='utf-8') as stream:
        result = subprocess.run(command, cwd=ROOT, stdout=stream, stderr=subprocess.STDOUT)
    assert result.returncode == 0, (name, result.returncode)
    return {'name': name, 'argv': command, 'exit_code': result.returncode}

# First required build already returned zero before the original collector
# incorrectly assumed dist contained just one historical archive. Preserve its
# log and use the documented current VERSION target; never remove old archives.
records = [{'name': 'build_extension_1', 'argv': [sys.executable, 'tools/build_extension.py'],
            'exit_code': 0, 'completed_before_collector_correction': True}]
assert (OUT / 'build_extension_1.log').is_file()
archive = ROOT / 'dist' / ('llm_pda.simulator-' + (ROOT / 'VERSION').read_text().strip() + '.zip')
first = hashlib.sha256(archive.read_bytes()).hexdigest()
assert first == '584fc605a3ff8e77fe98e9bedef57fc2f8d98426f88c3eaa184377a6a4f281c4'
records.append(run('build_extension_2', ['tools/build_extension.py']))
second = hashlib.sha256(archive.read_bytes()).hexdigest()
assert first == second
cases = [
    ('foundation_desktop', ['tools/launch_simulator.py', '--kit-root', OLD, '--mode', 'desktop', '--dry-run']),
    ('foundation_xr', ['tools/launch_simulator.py', '--kit-root', OLD, '--mode', 'xr', '--dry-run']),
    ('legacy_meta_default', ['tools/launch_meta_xr_simulator.py', '--kit-root', OLD, '--dry-run']),
    ('legacy_meta_opt_in', ['tools/launch_meta_xr_simulator.py', '--kit-root', OLD, '--start-viewing', '--dry-run']),
    ('migration_desktop', ['tools/launch_kit1103.py', '--kit-root', NEW, '--mode', 'desktop', '--dry-run']),
    ('migration_xr', ['tools/launch_kit1103.py', '--kit-root', NEW, '--mode', 'xr', '--dry-run']),
    ('migration_meta_default', ['tools/launch_meta_xr_simulator.py', '--kit-root', NEW, '--migration-receipt', RECEIPT, '--dry-run']),
    ('migration_meta_opt_in', ['tools/launch_meta_xr_simulator.py', '--kit-root', NEW, '--migration-receipt', RECEIPT, '--start-viewing', '--dry-run']),
]
for name, arguments in cases:
    records.append(run(name, arguments))
    data = json.loads((OUT / (name + '.log')).read_text())
    command = data if isinstance(data, list) else data['argv']
    assert command[0].endswith('kit.exe')
    if name.startswith('migration_'):
        assert str(ROOT / 'apps') not in command
        assert str(ROOT / 'apps/kit1103') in command
(OUT / 'checks_receipt.json').write_text(json.dumps({'commands': records,
    'repeated_baseline_zip_sha256': first, 'deterministic_match': first == second,
    'dry_run_count': len(cases), 'native_simulation_execution': 'NOT_EXECUTED'}, indent=2) + '\n')
print(json.dumps({'commands_passed': len(records), 'dry_runs': len(cases), 'zip_sha256': first}))
