from pathlib import Path
import hashlib
import json
import subprocess
import sys

root = Path.cwd()
baseline = Path('C:/Users/Dhru/.codex/visualizations/2026/10/13/01a1366c-9c03-7440-a7bb-c6c8a1fe5848/task34-preservation-baseline.json')
assert hashlib.sha256(baseline.read_bytes()).hexdigest() == '94dc1daaa626dd19776d12293390676cdddff6d4864eec26bfd54f651c21744e'
record = json.loads(baseline.read_text(encoding='utf-8'))
changed = []
for name in ['tools/xr_demo_launcher.py', 'tools/xr_demo_kit_bootstrap.py']:
    if hashlib.sha256((root / name).read_bytes()).hexdigest() != record['previous_candidate'][name]:
        changed.append(name)
for name, expected in record['protected_files'].items():
    path = root / name
    h = hashlib.sha256()
    if not path.is_file():
        changed.append(name)
        continue
    with path.open('rb') as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b''):
            h.update(chunk)
    if h.hexdigest() != expected:
        changed.append(name)
main = subprocess.check_output(['git', 'rev-parse', 'main']).decode().strip()
result = dict(protected_files=len(record['protected_files']), changed=changed, main=main,
              passed=not changed and main == record['main'])
label = sys.argv[1]
assert label.replace('_', '').isalnum()
with (root / f'docs/qa/evidence/TASK-0034/orchestrator/preservation_{label}.json').open('x', encoding='utf-8') as stream:
    stream.write(json.dumps(result, indent=2) + '\n')
print(json.dumps(result))
raise SystemExit(0 if result['passed'] else 1)
