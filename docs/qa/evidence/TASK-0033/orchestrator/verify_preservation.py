from pathlib import Path
import hashlib
import json
import subprocess

root = Path.cwd()
external = Path('C:/Users/Dhru/.codex/visualizations/2026/10/13/01a1366c-9c03-7440-a7bb-c6c8a1fe5848/task7_preservation_baseline.json')
assert hashlib.sha256(external.read_text().encode()).hexdigest() == '6d0a64c4465875d597fb9f2c9ad339b11e4f9ab617a342499e4b69b0e548345a'
baseline = json.loads(external.read_text())
changed = []
for name, expected in baseline['files'].items():
    path = root / name
    if not path.is_file():
        changed.append(name)
        continue
    digest = hashlib.sha256()
    with path.open('rb') as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b''):
            digest.update(chunk)
    if digest.hexdigest() != expected:
        changed.append(name)
main = subprocess.check_output(['git','rev-parse','main']).decode().strip()
record = dict(protected_files=len(baseline['files']), changed=changed, main_commit=main,
              passed=not changed and main == 'ed505ed37ea917c95188d1f9576020e803150406')
(root/'docs/qa/evidence/TASK-0033/orchestrator/preservation_current.json').write_text(json.dumps(record,indent=2)+'\n')
print(json.dumps(record))
raise SystemExit(0 if record['passed'] else 1)
