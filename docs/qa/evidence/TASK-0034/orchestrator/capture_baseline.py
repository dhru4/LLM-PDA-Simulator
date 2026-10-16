from pathlib import Path
import hashlib
import json
import shutil
import subprocess

root = Path.cwd()
out = root / 'docs/qa/evidence/TASK-0034/orchestrator'
external = Path('C:/Users/Dhru/.codex/visualizations/2026/10/13/01a1366c-9c03-7440-a7bb-c6c8a1fe5848')
scope = ['tools/xr_demo_launcher.py', 'tools/xr_demo_runtime.py', 'tools/xr_demo_kit_bootstrap.py', 'tools/build_xr_demo_exe.py', 'tests/test_xr_demo_launcher.py', 'tests/test_xr_demo_packaging.py', 'docs/XR_DEMO_EXE.md']
def digest(path):
    h = hashlib.sha256()
    with path.open('rb') as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b''):
            h.update(chunk)
    return h.hexdigest()

old = json.loads((external / 'task7_preservation_baseline.json').read_text(encoding='utf-8'))
protected = dict(old['files'])
for path in (root / 'docs/qa/evidence/TASK-0033').rglob('*'):
    if path.is_file() and '__pycache__' not in path.parts:
        protected[path.relative_to(root).as_posix()] = digest(path)
name = 'docs/tasks/active/TASK-0033-xr-task-08-demo-exe.md'
protected[name] = digest(root / name)
snapshots = {}
for name in scope:
    target = out / 'previous_candidate' / name
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open('xb') as stream:
        stream.write((root / name).read_bytes())
    snapshots[name] = digest(target)
exe = Path('D:/ov/XR Demo/LLM-PDA-XR-Demo.exe')
record = dict(protected_files=protected, previous_candidate=snapshots,
              installed_exe_sha256=digest(exe),
              head=subprocess.check_output(['git', 'rev-parse', 'HEAD']).decode().strip(),
              main=subprocess.check_output(['git', 'rev-parse', 'main']).decode().strip())
for path in [out / 'preservation_baseline.json', external / 'task34-preservation-baseline.json']:
    with path.open('x', encoding='utf-8') as stream:
        stream.write(json.dumps(record, indent=2) + '\n')
print(json.dumps(dict(protected_count=len(protected), snapshots=len(snapshots), installed_sha256=record['installed_exe_sha256'], baseline_sha256=digest(external / 'task34-preservation-baseline.json'))))
