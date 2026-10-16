"""One approved isolated Kit diagnostic; explicit identity-scoped supervision."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import time
import winreg

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[5]
RUN = OUT / 'execution_v2'
def sha(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as f:
        for part in iter(lambda: f.read(1024 * 1024), b''): h.update(part)
    return h.hexdigest()
def save(name, value):
    with (RUN / name).open('x', encoding='utf-8') as f: json.dump(value, f, indent=2)
def runtime():
    with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r'SOFTWARE\Khronos\OpenXR\1', 0, winreg.KEY_READ | winreg.KEY_WOW64_64KEY) as key:
        value = winreg.QueryValueEx(key, 'ActiveRuntime')[0]
    manifest = Path(value)
    lib = Path(json.loads(manifest.read_text(encoding='utf-8-sig'))['runtime']['library_path'])
    if not lib.is_absolute(): lib = manifest.parent / lib
    return dict(active_runtime=value, manifest_sha256=sha(manifest), dll=str(lib.resolve()), dll_sha256=sha(lib))
def verify():
    cp = OUT.parent / 'repair_10/timing_repair/checkpoint-after.json'
    assert sha(cp) == '9c6217cdc002b29187a74ba6180ca7e013843540a14319af2b39bf28c1d86f3c'
    files = json.loads(cp.read_text(encoding='utf-8'))['files']
    for name, expected in files.items():
        p = ROOT / name
        assert dict(bytes=p.stat().st_size, sha256=sha(p)) == expected, name
    qa = ROOT / 'docs/qa/evidence/TASK-0032/qa_cycle_10'
    assert sha(qa / 'sealed_hashes.json') == 'd5d9b280b1e582a93ae88a5cad045439a5ca749343dac31498c6da6cf50f197c'
    entries = json.loads((qa / 'sealed_hashes.json').read_text(encoding='utf-8'))
    for name, expected in entries.items(): assert sha(qa / name) == expected, name
    pins = {'settings-contract-probe-v2.py':'4e0704deb2600d7bd051e1a1fa65b4e85017cfcc0b3094a951d7358f93a74f59',
            'probe-v2-launch-recipe.json':'33f1ba49e709b9313f60a3137401080749f0ffb7f1764350e2a8d2add21b630f',
            'test_probe_v2.py':'36f5431de1834570cd0f54857e27e650df40ea9358bc6035db0c36f1be6a5be7'}
    for name, expected in pins.items(): assert sha(OUT / name) == expected, name
    assert sha(ROOT / 'docs/qa/evidence/TASK-0032/research/repair_11/settings-contract-probe.py') == '5248ac972382d71f2187b89f01d2527048ad3b04228430b800be5fbf8ddfd8d8'
    return dict(source51_unchanged=len(files)==51, qa10_77_unchanged=len(entries)==77, pins=pins)
def processes(filter_text):
    # Filter consists solely of numeric owned PIDs and fixed WMI field names.
    command = "@(Get-CimInstance Win32_Process -Filter '" + filter_text + "' | ForEach-Object { [pscustomobject]@{ pid=$_.ProcessId; parent=$_.ParentProcessId; created=$_.CreationDate.ToUniversalTime().ToString('o'); exe=$_.ExecutablePath } }) | ConvertTo-Json -Compress"
    r = subprocess.run(['powershell.exe', '-NoProfile', '-NonInteractive', '-Command', command], capture_output=True, text=True, timeout=15, creationflags=subprocess.CREATE_NO_WINDOW)
    assert r.returncode == 0, 'identity query failed'
    return json.loads(r.stdout) if r.stdout.strip() else []
def identity(pid):
    rows = processes('ProcessId=' + str(int(pid)))
    return rows[0] if rows else None
def same(a, b):
    return b is not None and a == b
def main():
    assert not RUN.exists(), 'single execution receipt already present'
    checked = verify()
    recipe = json.loads((OUT / 'probe-v2-launch-recipe.json').read_text(encoding='utf-8'))
    result = Path(recipe['result_path'])
    portable = ROOT / 'logs/xr-task7-repair11-settings-probe/portable'
    assert not result.exists() and not portable.exists()
    before = runtime()
    exe = Path(recipe['argv'][0]); exe_hash = sha(exe)
    protected = {str(p):sha(p) for p in (ROOT / 'apps/kit1103/llmpda.sim.xr.kit', ROOT / 'apps/kit1103/llmpda.sim.kit')}
    RUN.mkdir()
    result.parent.mkdir(parents=True, exist_ok=True)
    save('before.json', dict(verification=checked, runtime=before, protected=protected, executable_sha256=exe_hash, supervisor_sha256=sha(__file__)))
    env = os.environ.copy()
    for name in recipe['child_environment_remove_names']: env.pop(name, None)
    startup = subprocess.STARTUPINFO(); startup.dwFlags |= subprocess.STARTF_USESHOWWINDOW; startup.wShowWindow = 0
    began = time.monotonic(); owned = {}; cleanup = []; timed_out = False; failure = None; proc = None
    try:
        with (RUN / 'stdout.log').open('xb') as stdout, (RUN / 'stderr.log').open('xb') as stderr:
            proc = subprocess.Popen(recipe['argv'], cwd=ROOT, env=env, stdin=subprocess.DEVNULL, stdout=stdout, stderr=stderr, startupinfo=startup)
            current = identity(proc.pid)
            assert current and Path(current['exe']).resolve() == exe.resolve()
            assert sha(current['exe']) == exe_hash
            owned[proc.pid] = current
            save('launch.json', dict(identity=current, executable_sha256=exe_hash, argv=recipe['argv'], child_environment_removed=recipe['child_environment_remove_names'], maximum_seconds=240))
            print('LAUNCHED one owned Kit PID ' + str(proc.pid), flush=True)
            while proc.poll() is None:
                if time.monotonic() - began >= 240:
                    timed_out = True; break
                active = [row for row in owned.values() if same(row, identity(row['pid']))]
                if active:
                    found = processes(' OR '.join('ParentProcessId='+str(row['pid']) for row in active))
                    for child in found:
                        parent = owned.get(child['parent'])
                        if parent and child['exe'] and child['created'] >= parent['created'] and child['pid'] not in owned:
                            child['exe_sha256'] = sha(child['exe'])
                            # Identity comparisons contain only the public process fields.
                            digest = child.pop('exe_sha256')
                            owned[child['pid']] = child
                            with (RUN / 'children.jsonl').open('a', encoding='utf-8') as f: f.write(json.dumps(dict(identity=child, executable_sha256=digest))+'\n')
                time.sleep(1)
            if not timed_out: proc.wait(timeout=1)
    except BaseException as error:
        failure = type(error).__name__
    finally:
        # Never target a reused PID or a process outside the proven ownership table.
        for pid, row in reversed(list(owned.items())):
            now = identity(pid)
            if not same(row, now):
                cleanup.append(dict(pid=pid, action='already_absent_or_identity_changed')); continue
            expected_created = row['created'].replace("'", "''")
            expected_exe = row['exe'].replace("'", "''")
            command = ("$p=Get-Process -Id " + str(pid) + " -ErrorAction Stop; $null=$p.Handle; "
                       "$i=Get-CimInstance Win32_Process -Filter 'ProcessId=" + str(pid) + "'; "
                       "if ($i.CreationDate.ToUniversalTime().ToString('o') -ne '" + expected_created + "' -or "
                       "$i.ExecutablePath -ne '" + expected_exe + "') { throw 'identity_changed' }; $p.Kill(); $p.WaitForExit(10000) | Out-Null")
            r = subprocess.run(['powershell.exe','-NoProfile','-NonInteractive','-Command',command], capture_output=True, timeout=15, creationflags=subprocess.CREATE_NO_WINDOW)
            cleanup.append(dict(pid=pid, action='owned_stop', exit=r.returncode))
        if proc is not None:
            try: proc.wait(timeout=15)
            except subprocess.TimeoutExpired: failure = failure or 'OwnedProcessStillRunning'
        after = runtime(); preservation = verify()
        assert all(sha(Path(p)) == h for p,h in protected.items())
        remaining = [row['pid'] for row in owned.values() if same(row, identity(row['pid']))]
        observation = None
        if result.exists():
            assert result.stat().st_size <= 32768
            observation = json.loads(result.read_text(encoding='utf-8'))
        receipt = dict(exit_code=None if proc is None else proc.returncode, timed_out=timed_out, supervisor_error=failure,
                       elapsed_seconds=round(time.monotonic()-began,3), owned=list(owned.values()), cleanup=cleanup,
                       remaining_owned=remaining, result_present=observation is not None,
                       result_sha256=sha(result) if result.exists() else None,
                       runtime_unchanged=after==before, runtime_after=after, preservation=preservation,
                       protected_unchanged=True, native_launches=0 if proc is None else 1)
        save('execution.json', receipt)
        print(json.dumps(receipt), flush=True)
        if observation is not None: print(json.dumps(observation), flush=True)
    return 0 if proc is not None and proc.returncode==0 and not failure and not timed_out and not remaining and after==before else 1

if __name__ == '__main__': raise SystemExit(main())
