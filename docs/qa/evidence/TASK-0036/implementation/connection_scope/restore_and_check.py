"""Exact approved rollback plus offline checks/builds; no native or gate launch."""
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
REPAIR = HERE.parent / 'repair4'
SCRATCH = 'C:/Users/Dhru/AppData/Local/Packages/OpenAI.Codex_2p2nqsd0c76g0/LocalCache/Local/LLMPDA/XR-Task8/test-temp'
os.environ['TEMP'] = os.environ['TMP'] = SCRATCH
EXPECTED = {
    'app_exts/llmpda.xr.participant/llmpda_xr_participant/warning_view.py':
        (6971, 'cb279edc46807da82f7acf84469ccda1730d53115668f95ed8fd592940635782'),
    'tests/test_xr_warning_view.py':
        (11408, '16f3eb2cd44edb11fb2b3b6815ecf3203e11e4ee461d57f9e179525ce6cbf7c8'),
    'tests/test_xr_interface_composition.py':
        (60295, 'ff02fb7cd7a6c6b419d7bc0d03354386688537d73307233be094be46a001faf8'),
}


def fact(path):
    raw = path.read_bytes()
    return {'path': path.relative_to(ROOT).as_posix() if path.is_relative_to(ROOT) else path.as_posix(),
            'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()}


def save(name, value):
    (HERE / name).write_text(json.dumps(value, indent=2) + '\n', encoding='utf-8')


def main():
    approved = json.loads((REPAIR / 'before.json').read_text(encoding='utf-8-sig'))
    assert {row['path']: (row['bytes'], row['sha256']) for row in approved} == EXPECTED
    # Authenticate every restoration input before any candidate file is changed.
    for name, expected in EXPECTED.items():
        row = fact(REPAIR / 'before' / Path(name).name)
        assert (row['bytes'], row['sha256']) == expected, name
    original_candidate = json.loads((HERE.parent / 'candidate-build.json').read_text(encoding='utf-8'))
    asset_names = sorted({row['path'] for row in original_candidate['external_participant_assets']} |
                         {row['path'] for row in original_candidate['source_files'] if row['path'].startswith('clients/')})
    frontend_before = [fact(ROOT / path) for path in asset_names]
    installed = Path('D:/ov/XR Demo/LLM-PDA-XR-Demo.exe')
    installed_before = fact(installed)
    excluded = HERE / 'excluded_shutdown_before'
    excluded.mkdir(exist_ok=False)
    preserved = []
    generated = ('dist/llm_pda.simulator-0.8.0.zip', 'dist/xr-demo/LLM-PDA-XR-Demo.exe',
                 'dist/xr-demo/build-receipt.json')
    snapshots = (*EXPECTED, *generated, 'docs/tasks/active/TASK-0036-xr-task-09-simulation-only-xr.md',
                 'docs/qa/evidence/TASK-0036/implementation/candidate-build.json')
    for name in snapshots:
        path = ROOT / name
        target = excluded / name
        target.parent.mkdir(parents=True, exist_ok=True)
        row = fact(path)
        shutil.copyfile(path, target)
        assert fact(target)['sha256'] == row['sha256']
        preserved.append(row)
    # Keep the complete original repair receipts, logs, bytes and build archives.
    shutil.copytree(REPAIR, excluded / 'repair4_record')
    for path in REPAIR.rglob('*'):
        if path.is_file():
            assert fact(path)['sha256'] == fact(excluded / 'repair4_record' / path.relative_to(REPAIR))['sha256']
    save('preservation-before.json', {'preserved': preserved, 'frontend': frontend_before,
                                     'installed_accepted_exe': installed_before,
                                     'repair4_record_copied_and_hash_verified': True})
    restored = []
    for name, expected in EXPECTED.items():
        shutil.copyfile(REPAIR / 'before' / Path(name).name, ROOT / name)
        row = fact(ROOT / name)
        assert (row['bytes'], row['sha256']) == expected, name
        restored.append(row)
    assert [fact(ROOT / path) for path in asset_names] == frontend_before
    save('restoration.json', {'schema': 'task36_connection_scope_restoration_v1',
                              'authority': 'researcher-connection-only-qa-20261015',
                              'restored': restored, 'frontend_unchanged': True,
                              'prior_qa_verdicts_unchanged': True})
    print('Exact three-file restoration and frontend preservation verified.', flush=True)
    commands = [
        ('focused-task9', [sys.executable, '-m', 'unittest', 'discover', '-s', 'tests', '-p', 'test_xr_simulation_only.py', '-v']),
        ('focused-composition', [sys.executable, '-m', 'unittest', 'discover', '-s', 'tests', '-p', 'test_xr_interface_composition.py', '-v']),
        ('focused-warning-baseline', [sys.executable, '-m', 'unittest', 'discover', '-s', 'tests', '-p', 'test_xr_warning_view.py', '-v']),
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
    assert [fact(ROOT / path) for path in asset_names] == frontend_before
    for name, expected in EXPECTED.items():
        row = fact(ROOT / name)
        assert (row['bytes'], row['sha256']) == expected
    receipt = json.loads((ROOT / 'dist/xr-demo/build-receipt.json').read_text(encoding='utf-8'))
    for row in receipt['bundled_launcher_sources'] + receipt['external_sources']:
        assert fact(ROOT / row['path'])['sha256'] == row['sha256']
    assert fact(ROOT / 'dist/xr-demo/LLM-PDA-XR-Demo.exe')['sha256'] == receipt['exe_sha256']
    sources = list(dict.fromkeys([row['path'] for row in original_candidate['source_files']] + list(EXPECTED)))
    candidate = {**original_candidate,
                 'source_files': [fact(ROOT / path) for path in sources],
                 'artifacts': [fact(ROOT / path) for path in generated],
                 'external_participant_assets': [{**row, **fact(ROOT / row['path'])}
                     for row in original_candidate['external_participant_assets']],
                 'build_python': receipt['python'], 'pyinstaller': receipt['pyinstaller'],
                 'native_launched': False, 'final_checks': 'checks.json',
                 'post_check_changes': 'None to production/test files; exactly restored baseline validated before builds.',
                 'scope_revision': 'TASK-0036-r3', 'restoration_receipt': 'restoration.json',
                 'excluded_shutdown_known_issue': 'QA5 FAIL preserved; no shutdown repair or whole-runtime QA claim.',
                 'installed_accepted_exe': installed_before,
                 'launcher_and_external_receipt_hashes_verified': True}
    save('candidate-build.json', candidate)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
