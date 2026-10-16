"""Root read-only verification of sealed QA4 evidence; never executes tests."""
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[5]
BASE = ROOT / 'docs/qa/evidence/TASK-0031'
sys.path.insert(0, str(ROOT))
from tools.qa import qa_harness as q

HELD = {
    'qa_cycle_4/report.md': 'f34669b37bbac7ccf323e3b0a5985a990488d0b20873a456990b6b02f0ca15a1',
    'qa_cycle_4/verdict.json': 'e73459eafed7c6cb09d6c94b1611eade178bb2a7d0ade39d31736e9357215d92',
    'qa_cycle_4/phase_checkpoint_final.json': '539554fbf59d57d97f73717d98a95c9d999339b63abb85e247538342eb4e8253',
    'qa_cycle_4/pass_reused_evidence.json': 'f5b6d7224edc6af6116d414a0f9c73bbba6d56aa64e4a24c6ddd6f96cd93c6aa',
    'implementation/repair_3/checkpoint-after-01.json': 'ef4b0cf0f4e58599a496965d95c63d88687e27a153971fd47f2c5ccc7801a9c9',
    'orchestrator/owner_qa4_20261007/prior_evidence_checkpoint.json': '09a279b62e0f760d7ac34f9da22b309d7cdc21663b6a4058bdca75f4046b5117',
    'orchestrator/owner_qa4_20261007/runtime_compatibility_decision.json': 'c9dfae7b63cb4c170b8142a49bf504c5885d3929094c41187c130deb8cf2de10',
}

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

for rel, expected in HELD.items():
    assert sha(BASE / rel) == expected, rel
prior = json.loads((HERE / 'prior_evidence_checkpoint.json').read_text())
assert len(prior['files']) == 1291
for rel, expected in prior['files'].items():
    assert sha(ROOT / rel) == expected, rel
source = json.loads((BASE / 'implementation/repair_3/checkpoint-after-01.json').read_text())
assert len(source['files']) == 21
for rel, record in source['files'].items():
    data = (ROOT / rel).read_bytes()
    assert hashlib.sha256(data).hexdigest() == record['sha256'] and len(data) == record['bytes'], rel

checkpoint = q.load_checkpoint(BASE / 'qa_cycle_4/phase_checkpoint_final.json')
assert checkpoint['overall_verdict'] == 'PASS' and checkpoint['required_not_executed'] == []
evidence, helpers, references = set(), set(), set()
statuses = []
for check in checkpoint['checks']:
    assert check['valid'] and check['status'] in ('PASS_CURRENT', 'PASS_REUSED')
    statuses.append(check['status'])
    for rel, expected in check['evidence_sha256'].items():
        path = (ROOT / rel).resolve()
        assert path.is_relative_to(ROOT) and sha(path) == expected, rel
        evidence.add(rel)
    cycle = 'qa_cycle_3' if check['status'] == 'PASS_REUSED' else 'qa_cycle_4'
    for rel, expected in check['helper_sha256'].items():
        path = (BASE / cycle / rel).resolve()
        assert path.is_relative_to(ROOT) and sha(path) == expected, (cycle, rel)
        helpers.add(str(path.relative_to(ROOT)))
    for entry in check['reference']['files']:
        path = (ROOT / entry['path']).resolve()
        assert path.is_relative_to(ROOT) and sha(path) == entry['sha256'], entry['path']
        references.add(entry['path'])
    if check['status'] == 'PASS_REUSED':
        assert check['reuse_constraint'] and check['reuse_evidence_digest']
assert statuses.count('PASS_CURRENT') == 2 and statuses.count('PASS_REUSED') == 7

anchor = json.loads(Path('C:/Users/Dhru/.codex/visualizations/2026/10/07/01a11432-1596-7fc2-a2e5-e6fe562ebbaa/task31-xr6-preqa-anchor.json').read_text())
assert q.sha256_json(anchor) == '2608d3d2daabd92a26563b3fa4a666d3a92702903b89cf1df76725f4b647304f'
record = q.parse_pre_qa_manifest(ROOT / 'docs/tasks/active/TASK-0031-xr-task-06-lifecycle-controls.md')
assert not q.validate_pre_qa_record(record)
for field in ('task_id', 'task_revision', 'source_commit', 'researcher_approval_reference', 'obligations'):
    assert record[field] == anchor[field], field
verdict = json.loads((BASE / 'qa_cycle_4/verdict.json').read_text())
assert verdict['verdict'] == 'PASS' and verdict['source21_unchanged'] and verdict['required_not_executed'] == []
cleanup = json.loads((BASE / 'qa_cycle_4/final_cleanup.json').read_text())
assert cleanup['result'] == 'PASS' and cleanup['natural_exit'] == 0 and cleanup['no_forced_exit']
result = {'passed': True, 'read_only_no_tests_executed': True, 'held_sha256': HELD,
          'source_files_verified': 21, 'prior_evidence_files_verified': 1291,
          'evidence_files_verified': len(evidence), 'helpers_verified': len(helpers),
          'references_verified': len(references), 'frozen_obligations': len(record['obligations']),
          'phase_counts': {'PASS_CURRENT': 2, 'PASS_REUSED': 7}, 'cleanup': 'PASS',
          'raw_profile_equality_claimed': False, 'owner_extra_cycle_used': '1/1',
          'manual_acceptance': 'PENDING', 'production_changed_this_cycle': False}
output = HERE / 'final_verification.json'
assert not output.exists()
output.write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
print(json.dumps(result))
