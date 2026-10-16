from pathlib import Path
import subprocess
import hashlib
import json

root = Path.cwd()
out = root / 'docs/qa/evidence/TASK-0033/orchestrator'
paths = set(subprocess.check_output(['git', 'ls-files', '-c', '-o', '--exclude-standard', '-z']).decode().split('\0')) - {''}
paths.update(p.relative_to(root).as_posix() for p in (root / 'docs/qa/evidence/TASK-0032').rglob('*') if p.is_file())
files = {}
for name in sorted(paths):
    path = root / name
    if not path.is_file() or name.startswith('docs/qa/evidence/TASK-0033/'):
        continue
    digest = hashlib.sha256()
    with path.open('rb') as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b''):
            digest.update(chunk)
    files[name] = digest.hexdigest()
record = {'branch': subprocess.check_output(['git', 'branch', '--show-current']).decode().strip(),
          'commit': subprocess.check_output(['git', 'rev-parse', 'HEAD']).decode().strip(), 'files': files}
encoded = json.dumps(record, indent=2) + '\n'
(out / 'task7_preservation_baseline.json').write_text(encoded)
external = Path('C:/Users/Dhru/.codex/visualizations/2026/10/13/01a1366c-9c03-7440-a7bb-c6c8a1fe5848')
(external / 'task7_preservation_baseline.json').write_text(encoded)
(out / 'git_status_before.txt').write_bytes(subprocess.check_output(['git', 'status', '--porcelain=v1']))
print(json.dumps({'protected_files': len(files), 'baseline_sha256': hashlib.sha256(encoded.encode()).hexdigest()}), flush=True)
