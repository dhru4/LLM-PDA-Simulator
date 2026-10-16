"""Focused Task10 implementation checks only; no native launch or QA verdict."""
from pathlib import Path
import json
import os
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[5]
OUT = Path(__file__).resolve().parent
SCRATCH = 'C:/Users/Dhru/AppData/Local/Packages/OpenAI.Codex_2p2nqsd0c76g0/LocalCache/Local/LLMPDA/XR-Task8/test-temp'
env = dict(os.environ, TEMP=SCRATCH, TMP=SCRATCH)
checks = [
    (name, [sys.executable, '-m', 'unittest', 'discover', '-s', 'tests', '-p', name + '.py', '-v'])
    for name in ('test_xr_projection_reliability', 'test_xr_demo_close_recovery',
                 'test_xr_demo_launcher', 'test_xr_demo_packaging', 'test_xr_interface_web_host')
]
checks.extend([
    ('validate-project', [sys.executable, 'tools/validate_project.py']),
    ('dependencies', [sys.executable, 'tools/fetch_xr_participant_dependencies.py', '--verify']),
])
rows = []
label = sys.argv[1]
assert label.replace('_', '').isalnum()
if len(sys.argv) > 2:
    requested = set(sys.argv[2:])
    assert requested <= {name for name, _ in checks}
    checks = [(name, command) for name, command in checks if name in requested]
for name, command in checks:
    started = time.monotonic()
    with (OUT / (label + '-' + name + '.log')).open('x', encoding='utf8') as log:
        result = subprocess.run(command, cwd=ROOT, env=env, stdout=log, stderr=subprocess.STDOUT, timeout=240, check=False)
    row = dict(name=name, command=command, exit_code=result.returncode, seconds=round(time.monotonic()-started, 3))
    rows.append(row); print(json.dumps(row), flush=True)
with (OUT / (label + '-checks.json')).open('x', encoding='utf8') as stream:
    json.dump(dict(scratch=SCRATCH, checks=rows), stream, indent=2)
sys.exit(any(row['exit_code'] for row in rows))
