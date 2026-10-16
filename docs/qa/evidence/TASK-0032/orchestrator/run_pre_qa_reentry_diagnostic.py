"""Root gate for the approved diagnostic delta; anchors remain read-only."""
import hashlib
import importlib.util
import json
import os
import re
import subprocess
import sys
from pathlib import Path

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[5]
E = ROOT / 'docs/qa/evidence/TASK-0032'
sys.path.insert(0, str(ROOT))
from tools.qa import qa_harness as q

ANCHOR = Path('C:/Users/Dhru/.codex/visualizations/2026/10/07/01a11432-1596-7fc2-a2e5-e6fe562ebbaa/task32-xr7-preqa-anchor-trust-complete.json')
EXPECTED = '5ba451b66c3a12edc94310dfafd8e1762fdef9147c81763c88b83a66d52c783a'
WARNING_EXPECTED = '62563f71765e1433688ecac19ad1194f1518b3636ceafe7be2ea860514f9ae18'
ALLOWED = {'clients/xr_participant/' + p for p in ('media.js', 'app.js', 'tests/media.test.mjs', 'tests/app.test.mjs', 'tests/security.test.mjs')}
ALLOWED.add('tests/test_xr_interface_composition.py')
NODE = Path('C:/Users/Dhru/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/bin/node.exe')

def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8-sig'))

checkpoint = Path(sys.argv[1]).resolve()
expected_checkpoint = sys.argv[2]
output = Path(sys.argv[3]).resolve()
assert checkpoint.is_relative_to(E / 'implementation')
assert output.parent == E / 'orchestrator' and not output.exists()
assert sha(checkpoint) == expected_checkpoint
prior_path = E / 'implementation/repair_17/placement_batch/checkpoint-after.json'
assert sha(prior_path) == 'a51163da293fae7847bfefaacd70412c87d21327eaab9e970eecdc031e407c80'
prior = read(prior_path)['files']
current = read(checkpoint)['files']
assert set(current) == set(prior) and len(current) == 54
changed = []
for p, facts in current.items():
    assert sha(ROOT / p) == facts['sha256'], p
    if facts['sha256'] != prior[p]['sha256']:
        changed.append(p)
assert set(changed) <= ALLOWED and {'clients/xr_participant/media.js', 'clients/xr_participant/app.js'} <= set(changed)
spec = importlib.util.spec_from_file_location('root_reentry_gate_protection', E / 'qa_cycle_17/source_expectations_v17.py')
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
protected = module.preservation()
assert not protected['failures']
assert q.sha256_json(read(ANCHOR)) == EXPECTED
warning_anchor = ANCHOR.with_name('task32-cycle15-warning-anchor.json')
assert q.sha256_json(read(warning_anchor)) == WARNING_EXPECTED
assert sha(E / 'orchestrator/warning_pre_qa_obligations.json') == '40d195000b2c8fc0591e83f43f62f50aede95a147c8eef7be810a5ea77ebda2d'
os.environ['XR_GATEWAY_WEBSOCKETS_PATH'] = 'C:/Users/Dhru/AppData/Local/ov/data/exts/v2/omni.kit.pip_archive-02f133f0ec657f1a/pip_prebundle'
original = q.run_pre_qa_gate(ROOT, q.parse_pre_qa_manifest(ROOT / 'docs/tasks/active/TASK-0032-xr-task-07-participant-interface.md'), approved_anchor=ANCHOR, expected_anchor_digest=EXPECTED)
warning = q.run_pre_qa_gate(ROOT, read(E / 'orchestrator/warning_pre_qa_obligations.json'), approved_anchor=warning_anchor, expected_anchor_digest=WARNING_EXPECTED)
assert len(original['evidence']) == 105 and len(warning['evidence']) == 13
cases = [str(ROOT / 'clients/xr_participant/tests' / (name + '.test.mjs')) for name in ('app', 'input', 'media', 'security')]
completed = subprocess.run([str(NODE), '--test', '--test-reporter=tap', *cases], cwd=ROOT, capture_output=True, text=True, timeout=120, check=False)
output.with_suffix('.node.log').write_text(completed.stdout + completed.stderr, encoding='utf-8')
design = (E / 'research/design-r1.md').read_text(encoding='utf-8')
required = [name for group in re.findall(r'^\| (?:app|input|media|security)\.test\.mjs \| (.*?) \|$', design, re.M) for name in group.split('; ')]
observed = re.findall(r'^\s*# Subtest: (.+)$', completed.stdout, re.M)
missing = sorted(set(required) - set(observed))
skipped = re.findall(r'^# skipped ([0-9]+)$', completed.stdout, re.M)
ready = original['result'] == warning['result'] == 'PRE_QA_READY' and completed.returncode == 0 and len(required) == 16 and not missing and skipped == ['0']
result = {'result': 'PRE_QA_READY' if ready else 'PRE_QA_NOT_READY', 'original': original, 'warning': warning,
          'evidence': original['evidence'] + warning['evidence'],
          'failed_required_ids': original['failed_required_ids'] + warning['failed_required_ids'] + ([] if completed.returncode == 0 and not missing and skipped == ['0'] else ['TASK32_NODE_FOCUSED']),
          'checkpoint_sha256': expected_checkpoint, 'approved_changed_paths': sorted(changed),
          'preservation': protected, 'node_exit': completed.returncode, 'node_missing_frozen_cases': missing,
          'node_observed_count': len(observed), 'node_skipped': skipped,
          'scope': 'Frozen118 readiness plus affected browser diagnostics checks; not runtime or full Task7 PASS'}
for p, facts in current.items():
    assert sha(ROOT / p) == facts['sha256'], p
output.write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
print(json.dumps({'result': result['result'], 'output': str(output), 'sha256': sha(output), 'obligations': 118, 'node_tests': len(observed)}))
raise SystemExit(0 if ready else 1)
