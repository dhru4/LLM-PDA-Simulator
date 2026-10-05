"""Root-owned successor freeze, preserving every previous obligation and anchor."""
import hashlib
import json
from pathlib import Path
import re
import sys

ROOT = Path('D:/ov/LLM-PDA-Simulator')
OUT = Path(__file__).resolve().parent
EXTERNAL = Path('C:/Users/Dhru/.codex/visualizations/2026/10/02/01a0fe81-3c1c-7192-8a7f-863a0f2324f3')
MANIFEST = ROOT / 'docs/tasks/active/TASK-0028-xr-task-03-meta-xr-simulator.md'
sys.path.insert(0, str(ROOT))
from tools.qa.qa_harness import parse_pre_qa_manifest, pre_qa_obligation_digest, validate_pre_qa_record

def raw(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def canonical(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':'), ensure_ascii=False).encode()).hexdigest()

old_path = EXTERNAL / 'xr-task-03-kit1103-r1-preqa-anchor.json'
new_path = EXTERNAL / 'xr-task-03-kit1103-r2-preqa-anchor.json'
old = json.loads(old_path.read_text(encoding='utf-8'))
assert canonical(old) == 'd60c753418f1fac95fd103c78d9400633aab7c4601d0482bb6744a067000213d'
assert len(old['obligations']) == 127 and not new_path.exists()
design_path = ROOT / 'docs/qa/evidence/TASK-0028/research/kit1103_migration/repair3-isolation-and-vehicle-design-r1.md'
receipt_path = ROOT / 'docs/qa/evidence/TASK-0028/implementation/kit1103_migration/phase_a3/resolution_receipt.json'
assert raw(design_path) == '10733ab26645aeceb1be4f71fb3b3c2a0eb17f809768736e6274030b4c22cf00'
assert raw(receipt_path) == '58c2eb230be7fc53750cdaa27a4412222a4869899db159964b76d7812ad6f13f'
receipt = json.loads(receipt_path.read_text(encoding='utf-8'))
assert receipt['new_package_count'] == 214 and not receipt['removed_ids'] and not receipt['replaced_ids']
assert len(receipt['added_ids']) == 10
for entry in receipt['common_package_file_deltas']:
    for change in entry['changes']:
        assert change['old'] is None and change['new'] is not None
        assert '__pycache__/' in change['path'] and change['path'].endswith('.pyc')
checkpoint_path = ROOT / 'docs/qa/evidence/TASK-0028/implementation/kit1103_migration/phase_b/source_checkpoint.json'
checkpoint = json.loads(checkpoint_path.read_text())
assert all(raw(ROOT / row['path']) == row['sha256'] for row in checkpoint['source_files'])
authority = {
    'schema': 'task3_kit1103_repair3_authority_v1', 'task_id': 'TASK-0028',
    'researcher_approval_reference': '2026-10-03-researcher-approved-kit1103-runtime-migration',
    'design_path': design_path.relative_to(ROOT).as_posix(), 'design_sha256': raw(design_path),
    'prior_anchor_canonical_sha256': canonical(old), 'preserved_obligation_count': 127,
    'ancestor_resolution_receipt_sha256': receipt['ancestor_resolution_receipt_sha256'],
    'resolution_receipt_path': receipt_path.relative_to(ROOT).as_posix(), 'resolution_receipt_sha256': raw(receipt_path),
    'resolved_package_count': 214, 'added_package_ids': receipt['added_ids'],
    'common_frozen_files_modified_or_removed': 0, 'added_generated_bytecode_files': 1635,
    'template_commit': '0a1c5e8d9b87decf77c59e5d3c8b79d2b56ec1de',
    'kit_build': '110.3.0+feature.371399.00c488ae.gl',
    'kernel_archive_sha256': '68f57d041a913069b87e7aefe2e8c47f3bf67fac66ec280940f3a67fc5855127',
    'runtime_root': 'D:/ov/kit-app-template-llmpda-1103/_build/windows-x86_64/release',
    'portable_root': 'D:/ov/kit-app-template-llmpda-1103/_profiles/task3-1103',
    'profile_ownership': 'absent or exact task-owned marker; no reparse escape, no copied old config; dry-run creates nothing',
    'child_environment_overrides': {'OMNICLIENT_HUB_MODE': 'disabled'},
    'argv_contract': 'original foundation prefix with exactly two reviewed app path substitutions, then exact --portable-root and pinned canonical path',
    'persistence_and_load_defaults': 'unchanged; no reset or suppression flags',
    'vehicle_package_id': 'omni.physx.vehicle-110.3.2+110.3.0.wx64.r.cp312.u7f4',
    'vehicle_dependency': {'version': '110.3.2', 'exact': True},
    'xr_routing_value': False, 'desktop_routing_value': True,
    'resolved_apps': receipt['apps'],
    'modified_files': ['apps/kit1103/llmpda.sim.kit', 'apps/kit1103/llmpda.sim.xr.kit',
        'apps/kit1103/application_provenance.json', 'tools/launch_kit1103.py',
        'tests/test_kit1103_migration.py', 'docs/XR_META_SIMULATOR.md'],
    'optional_fixture_only': 'tests/test_meta_xr_simulator.py: literal added peer fixture only; preserve original nine test assertions',
    'unchanged_adapter_sha256': '6c6c93c85fb357a1a06e913e36d155af4cba992e100620cf9af148d908a2b4d0',
    'prior_candidate_checkpoint_sha256': raw(checkpoint_path),
    'repair_cycle': 3, 'repair_cycle_limit': 3,
}
authority_path = OUT / 'migration_authority.json'
assert not authority_path.exists()
authority_path.write_text(json.dumps(authority, indent=2)+'\n', encoding='utf-8')
obligations = list(old['obligations'])
names = ['test_portable_profile_identity_and_child_environment_isolation',
         'test_vehicle_dependency_and_enabled_graph_are_coherent']
for i, name in enumerate(names, 1):
    obligations.append(dict(requirement_id=f'XR3-R3-TEST-EXISTS-{i}', verification_type='test_exists', target=f'tests/test_kit1103_migration.py#{name}', required=True))
    obligations.append(dict(requirement_id=f'XR3-R3-TEST-PASS-{i}', verification_type='test_passes', target=f'tests.test_kit1103_migration.Kit1103MigrationTests.{name}', required=True))
obligations.append(dict(requirement_id='XR3-R3-AUTHORITY', verification_type='value_equals', target=authority_path.relative_to(ROOT).as_posix(), expected=authority, required=True))
anchor = dict(old, task_revision='xr-task-03-kit1103-r2', trust_design_revision='xr-task-03-kit1103-r2', obligations=obligations)
new_path.write_text(json.dumps(anchor, indent=2)+'\n', encoding='utf-8')
text = MANIFEST.read_text(encoding='utf-8')
start = text.index('### Frozen Pre-QA obligations')
end = text.index('\n## 7.', start)
section = text[start:end].replace('xr-task-03-kit1103-r1', 'xr-task-03-kit1103-r2')
record = dict(schema='llm_pda_pre_qa_v1', task_id='TASK-0028', obligations=obligations)
section = re.sub(r'```json\s*\{.*?\}\s*```', lambda _: '```json\n'+json.dumps(record, indent=2)+'\n```', section, count=1, flags=re.S)
MANIFEST.write_text(text[:start]+section+text[end:], encoding='utf-8')
parsed = parse_pre_qa_manifest(MANIFEST)
obligation_digest = pre_qa_obligation_digest(parsed)
updated = re.sub(r'(\*\*pre_qa_obligation_digest:\*\*\s*`)[0-9a-f]{64}(`)', lambda m:m[1]+obligation_digest+m[2], MANIFEST.read_text(encoding='utf-8'), count=1)
MANIFEST.write_text(updated, encoding='utf-8')
parsed = parse_pre_qa_manifest(MANIFEST)
assert validate_pre_qa_record(parsed) == [] and parsed['obligations'] == anchor['obligations']
assert anchor['obligations'][:127] == old['obligations']
summary = {'anchor_path': new_path.as_posix(), 'canonical_anchor_sha256': canonical(anchor),
    'obligations': len(obligations), 'prior127_unchanged': True, 'validation_errors': [],
    'obligation_digest': obligation_digest, 'authority_raw_sha256': raw(authority_path)}
(OUT / 'freeze_receipt.json').write_text(json.dumps(summary, indent=2)+'\n', encoding='utf-8')
print(json.dumps(summary, indent=2))
