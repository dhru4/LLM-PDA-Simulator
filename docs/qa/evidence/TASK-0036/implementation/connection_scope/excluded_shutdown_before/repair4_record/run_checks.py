"""Implementation-only offline/build evidence; no native app or gate execution."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[5]
SCRATCH = 'C:/Users/Dhru/AppData/Local/Packages/OpenAI.Codex_2p2nqsd0c76g0/LocalCache/Local/LLMPDA/XR-Task8/test-temp'
os.environ['TEMP'] = os.environ['TMP'] = SCRATCH


def fact(path):
    raw = path.read_bytes()
    return {'path': path.relative_to(ROOT).as_posix() if path.is_relative_to(ROOT) else path.as_posix(),
            'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()}


def save(name, value):
    (HERE / name).write_text(json.dumps(value, indent=2) + '\n', encoding='utf-8')


def main():
    preservation = HERE / 'artifacts-before'
    preservation.mkdir(exist_ok=False)
    paths = ('dist/llm_pda.simulator-0.8.0.zip', 'dist/xr-demo/LLM-PDA-XR-Demo.exe',
             'dist/xr-demo/build-receipt.json', 'docs/qa/evidence/TASK-0036/implementation/candidate-build.json')
    prior = []
    for relative in paths:
        path = ROOT / relative
        row = fact(path)
        copy = preservation / path.name
        shutil.copyfile(path, copy)
        assert fact(copy)['sha256'] == row['sha256']
        prior.append(row)
    installed = Path('D:/ov/XR Demo/LLM-PDA-XR-Demo.exe')
    installed_before = fact(installed)
    save('artifacts-before.json', {'preserved': prior, 'installed_accepted_exe': installed_before})
    commands = [
        ('validate-project', [sys.executable, 'tools/validate_project.py']),
        ('validate-usd', [sys.executable, 'tools/validate_usd_paths.py', 'scenes/highway_v4_physics.usda']),
        ('unittest-full', [sys.executable, '-m', 'unittest', 'discover', '-s', 'tests', '-v']),
        ('build-extension', [sys.executable, 'tools/build_extension.py']),
        ('build-exe', [str(ROOT / 'build/xr-demo-build-env/Scripts/python.exe'), 'tools/build_xr_demo_exe.py']),
    ]
    checks = []
    for name, command in commands:
        start = time.monotonic()
        with (HERE / (name + '.log')).open('w', encoding='utf-8') as output:
            result = subprocess.run(command, cwd=ROOT, stdout=output, stderr=subprocess.STDOUT, check=False)
        row = {'name': name, 'command': command, 'exit_code': result.returncode,
               'seconds': round(time.monotonic() - start, 3), 'log': fact(HERE / (name + '.log'))}
        checks.append(row)
        save('checks.json', {'scratch': SCRATCH, 'checks': checks})
        print(json.dumps({key: value for key, value in row.items() if key != 'command'}), flush=True)
        if result.returncode:
            return result.returncode
    assert fact(installed) == installed_before, 'Accepted installed Task8 EXE changed'
    old = json.loads((preservation / 'candidate-build.json').read_text(encoding='utf-8'))
    sources = [row['path'] for row in old['source_files']]
    for name in ('app_exts/llmpda.xr.participant/llmpda_xr_participant/warning_view.py',
                 'tests/test_xr_warning_view.py', 'tests/test_xr_interface_composition.py'):
        if name not in sources:
            sources.append(name)
    receipt = json.loads((ROOT / 'dist/xr-demo/build-receipt.json').read_text(encoding='utf-8'))
    for row in receipt['bundled_launcher_sources'] + receipt['external_sources']:
        assert fact(ROOT / row['path'])['sha256'] == row['sha256']
    assert fact(ROOT / 'dist/xr-demo/LLM-PDA-XR-Demo.exe')['sha256'] == receipt['exe_sha256']
    assets = []
    for row in old['external_participant_assets']:
        assets.append({**row, **fact(ROOT / row['path'])})
    candidate = {**old, 'source_files': [fact(ROOT / path) for path in sources],
                 'artifacts': [fact(ROOT / path) for path in paths[:3]],
                 'external_participant_assets': assets,
                 'build_python': receipt['python'], 'pyinstaller': receipt['pyinstaller'],
                 'native_launched': False, 'final_checks': 'checks.json',
                 'post_check_changes': 'None; repair4 production/test bytes validated before both builds.',
                 'repair': 4, 'installed_accepted_exe': installed_before,
                 'launcher_and_external_receipt_hashes_verified': True}
    save('candidate-build.json', candidate)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
