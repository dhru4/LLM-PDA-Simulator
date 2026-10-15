"""Root-owned Task 9 admission. Expected anchor digest comes from root handoff."""
from pathlib import Path
import hashlib
import json
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[5]
sys.path.insert(0, str(ROOT))
from tools.qa.qa_harness import parse_pre_qa_manifest, run_pre_qa_gate

ANCHOR = Path('C:/Users/Dhru/.codex/visualizations/2026/10/15/01a13dbc-ee04-79f1-b1a3-e36e882f4fce/task36-r3-anchor.json')
EXPECTED = 'b58a6b709828508e9730d9fcef02a5e38075d5e4079b07d7c663ae20f0e9b121'
OUT = Path(__file__).resolve().parent
MANIFEST = ROOT / 'docs/tasks/active/TASK-0036-xr-task-09-simulation-only-xr.md'

# These three files were already untracked at Task9 admission and are byte-pinned
# by accepted Task8 evidence. They are preserved, not committed or ignored.
ACCEPTED_PRESERVATION = Path('C:/Users/Dhru/.codex/visualizations/2026/10/13/01a1366c-9c03-7440-a7bb-c6c8a1fe5848/task35-restart-repair4-20261014-preservation.json')
ACCEPTED_DIGEST = 'c06a0d29ae5ef4d605fb63469bedc4fec564244083f999420dd6ac60199be246'
PREEXISTING = {
    'app_exts/llmpda.xr.streaming/config/extension.toml',
    'app_exts/llmpda.xr.streaming/llmpda_xr_streaming/__init__.py',
    'app_exts/llmpda.xr.streaming/llmpda_xr_streaming/extension.py',
}


def path_unchanged(target, reference):
    diff = subprocess.run(['git', 'diff', '--quiet', reference, '--', target], cwd=ROOT)
    status = subprocess.run(['git', 'status', '--porcelain', '--untracked-files=all', '--', target],
                            cwd=ROOT, capture_output=True, text=True)
    if target != 'app_exts':
        passed = diff.returncode == 0 and status.returncode == 0 and not status.stdout.strip()
        return passed, 'unchanged' if passed else 'path differs from reference or working tree'
    rows = status.stdout.splitlines()
    if diff.returncode or status.returncode or set(rows) != {'?? ' + p for p in PREEXISTING}:
        return False, 'tracked change or unexpected untracked app_exts inventory'
    raw = ACCEPTED_PRESERVATION.read_bytes()
    if hashlib.sha256(raw).hexdigest() != ACCEPTED_DIGEST:
        return False, 'accepted Task8 preservation anchor mismatch'
    baseline = json.loads(raw)['protected_files']
    admission = json.loads((OUT / 'initial_checkout.json').read_text(encoding='utf8'))['status']
    admitted_paths = [row[3:] for row in admission.splitlines() if row.startswith('?? ')]
    for name in PREEXISTING:
        admitted = any(name == p or (p.endswith('/') and name.startswith(p)) for p in admitted_paths)
        if not admitted or hashlib.sha256((ROOT / name).read_bytes()).hexdigest() != baseline[name]:
            return False, 'preexisting untracked baseline mismatch: ' + name
    return True, 'Git baseline unchanged; all three preexisting untracked files match authenticated accepted Task8 hashes'

if __name__ == '__main__':
    label = sys.argv[1]
    assert label.replace('_', '').isalnum()
    result = run_pre_qa_gate(ROOT, parse_pre_qa_manifest(MANIFEST),
                             approved_anchor=ANCHOR, expected_anchor_digest=EXPECTED,
                             path_unchanged_checker=path_unchanged)
    target = OUT / ('pre_qa_r3_' + label + '.json')
    with target.open('x', encoding='utf8') as stream:
        stream.write(json.dumps(result, indent=2) + '\n')
    print(json.dumps({'result': result['result'],
                      'failed_required_ids': result['failed_required_ids'],
                      'obligations': len(result['evidence']), 'receipt': str(target)}))
    raise SystemExit(0 if result['result'] == 'PRE_QA_READY' else 1)
