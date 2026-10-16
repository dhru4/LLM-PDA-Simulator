"""Owner-authorized unaccepted checkpoints, isolated indexes; no merge or push."""
import os
import json
from pathlib import Path
import subprocess

root = Path.cwd()
out = root / 'docs/qa/evidence/TASK-0033/orchestrator'
all_paths = set(subprocess.check_output(['git', 'ls-files', '-c', '-o', '--exclude-standard', '-z']).decode().split('\0')) - {''}
scope7 = json.loads((root / 'docs/qa/evidence/TASK-0032/orchestrator/approved_scope_cycle15_warning.json').read_text())
source7 = set(scope7['modified'] + scope7['added'])
task2_prefixes = ('app_exts/llmpda.xr.streaming/', 'clients/meta_webxr/', 'docs/qa/evidence/TASK-0027/')
task2_exact = {'.gitignore', 'tools/launch_xr_streaming.py', 'tools/webxr_client.py', 'tests/test_xr_streaming.py', 'docs/XR_WEBXR_STREAMING.md', 'docs/tasks/active/TASK-0027-xr-task-02-webxr-streaming.md'}
paths2 = sorted(p for p in all_paths if p in task2_exact or p.startswith(task2_prefixes))
paths7 = sorted(p for p in all_paths if p in source7 or p.startswith('docs/qa/evidence/TASK-0032/') or p == 'docs/tasks/active/TASK-0032-xr-task-07-participant-interface.md')
# Reject actual deployable secrets in candidate JSON. Synthetic tests are source,
# but evidence must not contain real grant/proof/key values or PEM private keys.
for p in paths2 + paths7:
    path = root / p
    if path.suffix.lower() in {'.pem', '.key', '.pfx', '.p12'}:
        raise RuntimeError('Private material extension in checkpoint: ' + p)
    if path.suffix.lower() == '.json' and path.stat().st_size < 20 * 1024 * 1024:
        try:
            value = json.loads(path.read_text(encoding='utf-8'))
        except (UnicodeError, ValueError):
            continue
        def inspect(item):
            if isinstance(item, dict):
                for key, val in item.items():
                    if key in {'grant', 'enrollment_proof'} and isinstance(val, str) and len(val) == 43:
                        raise RuntimeError('Potential credential value in checkpoint: ' + p)
                    inspect(val)
            elif isinstance(item, list):
                for val in item:
                    inspect(val)
        inspect(value)

receipts = []
for branch, paths, label in [('xr/task-02-webxr-streaming', paths2, 'XR Task 2'), ('xr/task-07-participant-interface', paths7, 'XR Task 7')]:
    previous = subprocess.check_output(['git', 'rev-parse', branch]).decode().strip()
    env = dict(os.environ, GIT_INDEX_FILE=str(out / (branch.rsplit('/', 1)[1] + '.index')))
    subprocess.run(['git', 'read-tree', previous], env=env, check=True)
    pathfile = out / (branch.rsplit('/', 1)[1] + '.paths.nul')
    pathfile.write_bytes(b'\0'.join(p.encode() for p in paths) + b'\0')
    subprocess.run(['git', 'add', '--pathspec-from-file=' + str(pathfile), '--pathspec-file-nul'], env=env, check=True)
    tree = subprocess.check_output(['git', 'write-tree'], env=env).decode().strip()
    message = label + ' unaccepted working checkpoint; preserve QA history and unresolved limitations\n\nOwner requested checkpoint commits on 2026-10-13. This is not QA approval, researcher acceptance, a merge or a validated release.\n'
    commit = subprocess.check_output(['git', 'commit-tree', tree, '-p', previous], input=message.encode(), env=env).decode().strip()
    subprocess.run(['git', 'update-ref', 'refs/heads/' + branch, commit, previous], check=True)
    receipts.append({'branch': branch, 'parent': previous, 'commit': commit, 'files_scoped': len(paths), 'accepted': False})
# Task8 is still an empty branch from the old Task7 parent. Move only its ref and
# reset its index to the new Task7 checkpoint; no working file is rewritten.
old = subprocess.check_output(['git', 'rev-parse', 'HEAD']).decode().strip()
subprocess.run(['git', 'update-ref', 'refs/heads/codex/xr-task-08-demo-exe', receipts[-1]['commit'], old], check=True)
subprocess.run(['git', 'read-tree', 'HEAD'], check=True)
(out / 'checkpoint_commits.json').write_text(json.dumps(receipts, indent=2) + '\n')
print(json.dumps(receipts))
