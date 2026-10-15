"""One-time Orchestrator authority for the researcher-approved shutdown repair."""
import hashlib
import json
import re
import stat
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
sys.path.insert(0, str(ROOT))
from tools.qa.qa_harness import parse_pre_qa_manifest, pre_qa_obligation_digest, sha256_json

EXTERNAL = Path('C:/Users/Dhru/.codex/visualizations/2026/10/15/01a13dbc-ee04-79f1-b1a3-e36e882f4fce')
old = json.loads((EXTERNAL / 'task36-r1-anchor.json').read_text())
assert sha256_json(old) == '89798223fb80845d7fce86ed7eda0afb5b2fea6bf6499c264887a821d3830a89'
target = EXTERNAL / 'task36-r2-anchor.json'
assert not target.exists()
manifest = ROOT / 'docs/tasks/active/TASK-0036-xr-task-09-simulation-only-xr.md'
raw = manifest.read_bytes()
with (HERE / 'manifest_before_repair4_r2.md').open('xb') as file:
    file.write(raw)
record = parse_pre_qa_manifest(manifest)
assert record['obligations'] == old['obligations']
obligations = json.loads(json.dumps(old['obligations']))
scope = next(item for item in obligations if item['requirement_id'] == 'XR9-011')
scope.clear()
scope.update(requirement_id='XR9-011', verification_type='test_passes',
             target='discover:docs/qa/evidence/TASK-0036/orchestrator/test_repair4_scope.py', required=True)
def add(kind, destination):
    obligations.append(dict(requirement_id=f'XR9-{len(obligations)+1:03}',
                            verification_type=kind, target=destination, required=True))
add('test_passes', 'discover:tests/test_xr_warning_view.py')
warning_tests = [
    'test_owned_empty_session_and_fabric_roots_removed_after_final_barrier',
    'test_owned_release_drops_vendor_refs_before_final_namespace_verification',
    'test_cleanup_queries_never_prefetch_usd_into_fabric',
    'test_residual_cleanup_rejects_any_property_child_or_system_resource',
    'test_residual_cleanup_rejects_foreign_layer_stage_or_claim',
    'test_partial_or_false_removal_keeps_quarantine_and_original_absence_requirement',
    'test_duplicate_close_and_finish_do_not_repeat_removal_or_touch_foreign_namespace',
]
for name in warning_tests:
    add('test_exists', 'tests/test_xr_warning_view.py#' + name)
for name in ('test_empty_warning_root_retires_original_owner_after_clean_media_completion',
             'test_warning_root_cleanup_failure_keeps_original_owner_quarantined'):
    add('test_exists', 'tests/test_xr_interface_composition.py#' + name)
add('test_passes', 'discover:docs/qa/evidence/TASK-0036/research/repair4_probe/test_probe_contract.py')
anchor = dict(old, task_revision='TASK-0036-r2',
              researcher_approval_reference='researcher-task09-repair4-20261015', obligations=obligations)
scope_path = 'docs/qa/evidence/TASK-0036/orchestrator/test_repair4_scope.py'
anchor['root_admission_hashes'] = {scope_path: hashlib.sha256((ROOT / scope_path).read_bytes()).hexdigest()}
anchor['approved_native_delta'] = ['app_exts/llmpda.xr.participant/llmpda_xr_participant/warning_view.py']
anchor['supersedes_anchor_digest'] = sha256_json(old)
authority = 'Orchestrator under researcher-task09-repair4-20261015'
digest_record = dict(record, obligations=obligations, freeze_authority=authority)
obligation_digest = pre_qa_obligation_digest(digest_record)
text = raw.decode('utf-8')
section = text.index('### Frozen Pre-QA obligations')
start = text.index('```json', section) + len('```json')
end = text.index('```', start)
text = text[:start] + '\n' + json.dumps({'schema':'llm_pda_pre_qa_v1', 'task_id':'TASK-0036', 'obligations':obligations}, indent=2) + '\n' + text[end:]
values = {'pre_qa_freeze_authority':authority, 'pre_qa_task_revision':'`TASK-0036-r2`',
          'pre_qa_researcher_approval_reference':'`researcher-task09-repair4-20261015`',
          'pre_qa_obligation_digest':'`'+obligation_digest+'`'}
for key, value in values.items():
    text, count = re.subn(r'(\*\*'+key+r':\*\* )[^\r\n]+', lambda match:match[1]+value, text, count=1)
    assert count == 1
text = text.replace('task36-r1-anchor.json`. Expected canonical', 'task36-r2-anchor.json`. Expected canonical', 1)
manifest.write_text(text, encoding='utf-8', newline='')
assert parse_pre_qa_manifest(manifest)['obligations'] == obligations
with target.open('x', encoding='utf-8') as file:
    json.dump(anchor, file, indent=2)
target.chmod(stat.S_IREAD)
receipt = {'anchor':str(target), 'canonical_sha256':sha256_json(anchor),
           'obligation_digest':obligation_digest, 'obligations':len(obligations),
           'revision':'TASK-0036-r2', 'original_anchor_preserved':True,
           'scope_change':'XR9-011 replaces whole-app_exts immutability with authenticated exact inventory and all original hashes except the one approved warning_view.py repair; all other original obligations retained.'}
(HERE / 'repair4-r2-freeze.json').write_text(json.dumps(receipt, indent=2)+'\n')
print(json.dumps(receipt))
