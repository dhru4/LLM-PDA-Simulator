"""Root-owned r2 admission; expected authority digest is independent of candidate."""
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
sys.path.insert(0, str(ROOT))
from tools.qa.qa_harness import parse_pre_qa_manifest, run_pre_qa_gate, sha256_json, _run_pre_qa_test_target

ANCHOR = Path('C:/Users/Dhru/.codex/visualizations/2026/10/15/01a13dbc-ee04-79f1-b1a3-e36e882f4fce/task36-r2-anchor.json')
EXPECTED = '1fa85e9190575dcc55f868490f8ee3e1694ac3082ed4c5bbca698660312d63fe'
MANIFEST = ROOT / 'docs/tasks/active/TASK-0036-xr-task-09-simulation-only-xr.md'

# The frozen root-owned checks live with their evidence, outside tests/. Execute
# these exact targets through the existing runner seam; all others use the
# unchanged repository runner. No obligation is skipped or reinterpreted.
EVIDENCE_TESTS = {
    'discover:docs/qa/evidence/TASK-0036/orchestrator/test_repair4_scope.py': 1,
    'discover:docs/qa/evidence/TASK-0036/research/repair4_probe/test_probe_contract.py': 10,
}


def run_test(target):
    if target not in EVIDENCE_TESTS:
        return _run_pre_qa_test_target(ROOT, target)
    path = (ROOT / target.removeprefix('discover:')).resolve()
    path.relative_to(ROOT)
    completed = subprocess.run(
        [sys.executable, '-m', 'unittest', 'discover', '-s', str(path.parent),
         '-p', path.name, '-v'], cwd=ROOT, capture_output=True, text=True,
        timeout=120, check=False)
    output = completed.stdout + '\n' + completed.stderr
    counts = re.findall(r'^Ran ([0-9]+) tests? in ', output, flags=re.MULTILINE)
    passed = completed.returncode == 0 and counts == [str(EVIDENCE_TESTS[target])]
    return passed, ('evidence discovery passed: Ran ' + counts[0] + ' tests'
                    if passed else 'evidence discovery failed: ' + output[-3000:])


if __name__ == '__main__':
    label = sys.argv[1]
    assert label.replace('_', '').isalnum()
    anchor = json.loads(ANCHOR.read_text())
    errors = []
    if sha256_json(anchor) != EXPECTED:
        errors.append('approved anchor canonical digest mismatch')
    else:
        for name, expected in anchor['root_admission_hashes'].items():
            path = ROOT / name
            if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest() != expected:
                errors.append('root-owned scope admission hash mismatch: ' + name)
    if errors:
        result = {'result':'PRE_QA_NOT_READY', 'failed_required_ids':['XR9-011'],
                  'errors':errors, 'evidence':[]}
    else:
        result = run_pre_qa_gate(ROOT, parse_pre_qa_manifest(MANIFEST),
                                 approved_anchor=ANCHOR, expected_anchor_digest=EXPECTED,
                                 test_runner=run_test)
    target = HERE / ('pre_qa_r2_' + label + '.json')
    with target.open('x', encoding='utf-8') as file:
        json.dump(result, file, indent=2)
    print(json.dumps({'result':result['result'], 'failed_required_ids':result['failed_required_ids'],
                      'obligations':len(result['evidence']), 'receipt':str(target)}))
    raise SystemExit(0 if result['result'] == 'PRE_QA_READY' else 1)
