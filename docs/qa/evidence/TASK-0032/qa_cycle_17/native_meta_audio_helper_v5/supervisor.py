"""Prepared native-only supervisor. Do not execute before Root recipe admission."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time
import uuid

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[5]
KIT = Path('D:/ov/kit-app-template-llmpda-1103/_build/windows-x86_64/release')
META = Path('D:/MetaXR/meta_openxr_simulator.json')
PROFILE = Path('D:/ov/kit-app-template-llmpda-1103/_profiles/task3-1103/data/Kit/llmpda.sim.xr/0.1/user.config.json')
CHECKPOINT = ROOT / 'docs/qa/evidence/TASK-0032/implementation/repair_17/placement_batch/checkpoint-after.json'
CHECKPOINT_SHA = 'a51163da293fae7847bfefaacd70412c87d21327eaab9e970eecdc031e407c80'
sys.path.insert(0, str(ROOT))
from tools import launch_meta_xr_simulator as launcher, launch_kit1103


def read(p):
    return json.loads(p.read_text(encoding='utf-8-sig'))


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def safe_profile_snapshot():
    raw = PROFILE.read_bytes()
    if len(raw) > 4 * 1024 * 1024:
        raise ValueError('profile bound')
    parsed = json.loads(raw)
    values = {}
    for key in ('/app/hydra/renderSettings/saveUsdAttributes', '/xr/persistence/enabled',
                '/xr/system/openxr/runtime'):
        value = parsed
        for part in key.strip('/').split('/'):
            value = value.get(part) if isinstance(value, dict) else None
        safe = value if type(value) is bool or value in ('openxr', 'cloudxr', 'cloudxr-webrtc') else None
        values[key] = {'present': value is not None, 'value': safe,
                       'valid_type': value is None or safe is not None}
    return {'raw_sha256': hashlib.sha256(raw).hexdigest(), 'allowlisted_settings': values,
            'unrecorded_semantic_drift': 'UNKNOWN', 'profile_exclusions': []}


def inventory():
    code = "Get-CimInstance Win32_Process | Select-Object ProcessId,ParentProcessId,Name,ExecutablePath,@{Name='CreationUtc';Expression={$_.CreationDate.ToUniversalTime().ToString('o')}} | ConvertTo-Json -Depth 3"
    value = json.loads(subprocess.check_output(['powershell', '-NoProfile', '-Command', code], text=True))
    return value if isinstance(value, list) else [value]


def listeners():
    code = "@(Get-NetTCPConnection -State Listen -ErrorAction SilentlyContinue | Where-Object {$_.LocalPort -in @(19443,19444,49100)} | Select-Object LocalAddress,LocalPort,OwningProcess) | ConvertTo-Json -Depth 3"
    raw = subprocess.check_output(['powershell', '-NoProfile', '-Command', code], text=True).strip()
    value = json.loads(raw) if raw else []
    return value if isinstance(value, list) else [value]


def source_facts():
    if sha(CHECKPOINT) != CHECKPOINT_SHA:
        raise AssertionError('candidate checkpoint changed')
    expected = read(CHECKPOINT)['files']
    facts = {p: sha(ROOT / p) for p in expected}
    if any(facts[p] != value['sha256'] for p, value in expected.items()):
        raise AssertionError('candidate source changed')
    return facts


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--admission', type=Path, required=True,
                        help='Root-issued run authorization, matching helper freeze and current profile hash')
    args = parser.parse_args()
    out = args.out.resolve()
    if not out.is_relative_to(ROOT / 'docs/qa/evidence/TASK-0032') or out.exists():
        raise ValueError('unique current-task evidence directory required')
    freeze = read(HERE / 'freeze.json')
    if any(sha(HERE / name) != value for name, value in freeze['files'].items()):
        raise AssertionError('helper freeze changed')
    admission = read(args.admission)
    if (admission.get('helper_freeze_sha256') != sha(HERE / 'freeze.json')
            or admission.get('runtime_authorized') is not True
            or admission.get('profile_sha256') != sha(PROFILE)):
        raise AssertionError('exact helper/profile admission absent')
    recipe = read(HERE / 'recipe.json')
    for name, digest in recipe['static_read_pins'].items():
        p = Path(name)
        if sha(p if p.is_absolute() else ROOT / p) != digest:
            raise AssertionError('static dependency changed: ' + name)
    before = inventory()
    if any(p['Name'].lower() == 'kit.exe' for p in before) or listeners():
        raise RuntimeError('CloudXR/Kit/test listeners must be fully stopped before separate Meta launch')
    initial_source = source_facts()
    launcher.validate_inputs(KIT, META, ROOT / 'scenes/highway_v4_interface.json')
    command = launcher.build_command(KIT, ROOT / 'scenes/highway_v4_interface.json',
                 start_viewing=False, migration_receipt=launch_kit1103.DEFAULT_RECEIPT)
    renderer = read(HERE / 'package_manifest.json')
    if len(renderer['files']) != 42 or any(sha(Path(renderer['path']) / p) != h for p,h in renderer['files'].items()):
        raise AssertionError('isolated renderer file identity')
    command += ['--ext-folder', renderer['folder'], '--enable', 'omni.kit.scene_view.xr-1.0.4',
                '--/log/file=' + str(out / 'kit.log'), '--exec', str(HERE / 'bootstrap.py')]
    # No grant, TLS endpoint, gateway or browser is needed for this native-only check.
    parent = {k: v for k, v in os.environ.items()
              if not k.startswith(('XR_GATEWAY_', 'LLMPDA_XR_', 'TASK31_', 'TASK32_'))}
    env = launcher.build_child_environment(META, parent)
    env.update(TASK32_META_AUDIO_OUT=str(out), TASK32_META_AUDIO_ROOT=str(ROOT), PYTHONDONTWRITEBYTECODE='1')
    out.mkdir(parents=True, exist_ok=False)

    def save(name, value):
        (out / name).write_text(json.dumps(value, indent=2) + '\n', encoding='utf-8')

    run_id = 'meta_audio_' + uuid.uuid4().hex
    save('run_input.json', {'run_id': run_id,
         'scenario': 'docs/qa/evidence/TASK-0028/owner_override_5_20261004/qa/early_tor_1/early_tor_fixture.json',
         'condition': 'conditions/fixed_visual_audio.json',
         'context': {'participant_id': 'QA32_' + run_id, 'session_id': run_id,
                     'trial_number': 1, 'condition_id': 'fixed_visual_audio'}})
    save('source_before.json', initial_source)
    save('processes_before.json', before)
    save('admission_copy.json', admission)
    save('launch.json', {'argv': command, 'parent_pid': os.getpid(), 'run_id': run_id,
         'helper_freeze_sha256': sha(HERE / 'freeze.json'), 'deadline_seconds': 600,
         'child_environment_only': {'XR_RUNTIME_JSON': env['XR_RUNTIME_JSON'], 'OMNICLIENT_HUB_MODE': 'disabled'},
         'credentials_used': False})
    # Hash the full profile, but persist only reviewed allowlisted setting values.
    save('profile_before.json', safe_profile_snapshot())
    save('runtime_before.json', {'kit_exe': sha(KIT / 'kit/kit.exe'),
         'runtime_manifest': sha(META), 'runtime_dll': sha(META.parent / read(META)['runtime']['library_path']),
         'profile': sha(PROFILE)})
    launch_kit1103.prepare_profile()
    process = None
    natural = True
    code = 1
    identity = None
    try:
        with (out / 'console.log').open('xb') as log:
            process = subprocess.Popen(command, cwd=ROOT, env=env, stdout=log, stderr=subprocess.STDOUT)
            identity = next(p for p in inventory() if p['ProcessId'] == process.pid)
            save('ownership.json', {'identity': identity, 'direct_child': True, 'parent_pid': os.getpid()})
            print(json.dumps({'run_id': run_id, 'kit_pid': process.pid, 'output': str(out)}), flush=True)
            try:
                code = process.wait(timeout=600)
            except subprocess.TimeoutExpired:
                natural = False
                current = next((p for p in inventory() if p['ProcessId'] == process.pid), None)
                if not current or any(current[k] != identity[k] for k in ('ProcessId', 'ParentProcessId', 'CreationUtc', 'ExecutablePath')):
                    raise RuntimeError('owned process identity changed; no termination attempted')
                save('forced_exit_failure.json', {'utc': time.time(), 'identity': current,
                     'natural_exit_PASS': False, 'reason': 'bounded native QA shutdown exceeded deadline'})
                process.terminate()
                code = process.wait(timeout=15)
    finally:
        save('exit.json', {'code': code, 'natural': natural, 'utc': time.time()})
        save('profile_after.json', safe_profile_snapshot())
        save('source_after.json', source_facts())
        save('processes_after.json', inventory())
        save('listeners_after.json', listeners())
        save('runtime_after.json', {'kit_exe': sha(KIT / 'kit/kit.exe'),
             'runtime_manifest': sha(META), 'runtime_dll': sha(META.parent / read(META)['runtime']['library_path']),
             'profile': sha(PROFILE)})
    return code if natural else 1


if __name__ == '__main__':
    raise SystemExit(main())
