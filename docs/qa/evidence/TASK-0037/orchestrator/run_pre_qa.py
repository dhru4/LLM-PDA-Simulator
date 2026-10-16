"""Root-owned Task10 admission; authority is supplied independently of candidate files."""
from pathlib import Path
import hashlib
import json
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[5]
sys.path.insert(0, str(ROOT))
from tools.qa.qa_harness import parse_pre_qa_manifest, run_pre_qa_gate

EXTERNAL = Path('C:/Users/Dhru/.codex/visualizations/2026/10/16/01a142eb-7cbe-7f81-9c14-0584068b2811')
ANCHOR = EXTERNAL / 'task37-r1-anchor.json'
EXPECTED = '97acfdb8a10f2de4f605e6b819b9b4bff2727577a749fb8a44cc50013ac5cb76'
SNAPSHOT = EXTERNAL / 'task37-initial-checkout.json'
SNAPSHOT_SHA = '80d533fe60650e8df47ef167c7ac6fed01371c956ee0a02bfa219e1f0fff7f92'
BASE = '71136991f7b30c70162c1819bf1faf988a3ecc78'
OUT = Path(__file__).resolve().parent
MANIFEST = ROOT / 'docs/tasks/active/TASK-0037-xr-task-10-projection-reliability.md'
ALLOWED = {
    'clients/xr_participant/app.js', 'clients/xr_participant/media.js',
    'clients/xr_participant/index.html', 'clients/xr_participant/copy.js',
    'clients/xr_participant/tests/app.test.mjs', 'clients/xr_participant/tests/media.test.mjs',
    'clients/xr_participant/tests/security.test.mjs', 'clients/xr_participant/tests/simulation_only.test.mjs',
    'clients/xr_participant/tests/input.test.mjs', 'clients/xr_participant/tests/projection_reliability.test.mjs',
    'tests/test_xr_projection_reliability.py', 'tests/test_xr_demo_close_recovery.py',
    'tools/xr_demo_launcher.py', 'tools/xr_demo_runtime.py',
    'docs/XR_PARTICIPANT_INTERFACE.md', 'docs/XR_DEMO_EXE.md',
    'clients/xr_participant/README.md',
    'docs/tasks/active/TASK-0037-xr-task-10-projection-reliability.md',
}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def allowed(path):
    return path in ALLOWED or path.startswith('docs/qa/evidence/TASK-0037/')


def protected_scope(target, reference):
    if target != 'task37_protected_inventory' or reference != BASE:
        return False, 'unexpected protection target/reference'
    if sha(SNAPSHOT) != SNAPSHOT_SHA:
        return False, 'external baseline snapshot authentication failed'
    baseline = json.loads(SNAPSHOT.read_text(encoding='utf8'))
    initial = {row[3:] for row in baseline['status'].splitlines()}
    changed = subprocess.check_output(['git', 'diff', '--name-only', BASE, '--'], cwd=ROOT, text=True).splitlines()
    for path in changed:
        if not allowed(path):
            expected = baseline['files'].get(path)
            if path not in initial or not expected or not (ROOT / path).is_file() or sha(ROOT / path) != expected:
                return False, 'protected tracked path changed: ' + path
    current = subprocess.check_output(['git', 'status', '--porcelain=v1', '--untracked-files=all'], cwd=ROOT, text=True)
    for row in current.splitlines():
        path = row[3:]
        if not allowed(path) and path not in initial:
            return False, 'new path outside approved scope: ' + path
    for path in initial:
        if not (ROOT / path).exists():
            return False, 'preexisting path removed: ' + path
    for path, expected in baseline['files'].items():
        if path.startswith('app_exts/') and path in initial:
            if not (ROOT / path).is_file() or sha(ROOT / path) != expected:
                return False, 'preexisting native source changed: ' + path
    for name in ('LLM-PDA-XR-Demo.exe', 'llm_pda.simulator-0.8.0.zip'):
        original = 'dist/xr-demo/' + name if name.endswith('.exe') else 'dist/' + name
        if sha(OUT / 'task9-artifacts' / name) != baseline['files'][original]:
            return False, 'accepted Task9 artifact backup changed: ' + name
    if sha(OUT / 'task9-artifacts/build-receipt.json') != '05fdc9168a1802b920c5d8dcd98450f04f618cb2c2a1844719dfbf6f3edba3a5':
        return False, 'accepted Task9 build receipt changed'
    if sha(ROOT / 'dist/llm_pda.simulator-0.8.0.zip') != baseline['files']['dist/llm_pda.simulator-0.8.0.zip']:
        return False, 'unaffected simulator ZIP changed'
    return True, 'approved exact Git delta; initial dirty/untracked paths retained; native source and Task9 artifacts preserved'


if __name__ == '__main__':
    label = sys.argv[1]
    assert label.replace('_', '').isalnum()
    result = run_pre_qa_gate(ROOT, parse_pre_qa_manifest(MANIFEST), approved_anchor=ANCHOR,
                             expected_anchor_digest=EXPECTED, path_unchanged_checker=protected_scope)
    receipt = OUT / ('pre_qa_' + label + '.json')
    with receipt.open('x', encoding='utf8') as stream:
        stream.write(json.dumps(result, indent=2) + '\n')
    print(json.dumps({'result': result['result'], 'failed_required_ids': result['failed_required_ids'],
                      'obligations': len(result['evidence']), 'receipt': str(receipt)}))
    raise SystemExit(0 if result['result'] == 'PRE_QA_READY' else 1)
