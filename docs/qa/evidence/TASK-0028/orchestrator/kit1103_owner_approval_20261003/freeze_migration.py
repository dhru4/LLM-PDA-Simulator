"""Orchestrator-owned one-time additive approval freeze; never candidate tooling."""
import hashlib
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[6]
sys.path.insert(0, str(ROOT))
from tools.qa.qa_harness import pre_qa_obligation_digest

OUT = Path(__file__).resolve().parent
EXTERNAL = Path('C:/Users/Dhru/.codex/visualizations/2026/10/02/01a0fe81-3c1c-7192-8a7f-863a0f2324f3')
OLD = EXTERNAL / 'xr-task-03-r1-preqa-anchor.json'
NEW = EXTERNAL / 'xr-task-03-kit1103-r1-preqa-anchor.json'
MANIFEST = ROOT / 'docs/tasks/active/TASK-0028-xr-task-03-meta-xr-simulator.md'

def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':'), ensure_ascii=False).encode()).hexdigest()

def raw(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

old = json.loads(OLD.read_text(encoding='utf-8'))
assert digest(old) == '31c304d94d52246ef13abed05c86aa142b6760e3ce6b8ed70b8515ee383b0cc7'
assert len(old['obligations']) == 105
assert not NEW.exists()
phase_b = ROOT / 'docs/qa/evidence/TASK-0028/research/kit1103_migration/phase-b-production-design-r1.md'
receipt = ROOT / 'docs/qa/evidence/TASK-0028/implementation/kit1103_migration/phase_a2/resolution_receipt.json'
assert raw(phase_b) == 'd220afa051dc892aa4db4d6060a5961a90e1177cf32f47858b0bb68d075db734'
assert raw(receipt) == '8067267038a8a992d3839a1ed63e6a4a06f7447aeed8f11a9770a3db5b40eef0'
resolved = json.loads(receipt.read_text(encoding='utf-8'))
assert len(resolved['new_complete_resolved_cache']) == 204

added = [
    'apps/kit1103/llmpda.sim.kit',
    'apps/kit1103/llmpda.sim.xr.kit',
    'apps/kit1103/application_provenance.json',
    'tools/launch_kit1103.py',
    'tests/test_kit1103_migration.py',
]
modified = [
    'tools/launch_meta_xr_simulator.py',
    'app_exts/llmpda.xr.meta_simulator/llmpda_xr_meta_simulator/extension.py',
    'tests/test_meta_xr_simulator.py',
    'docs/XR_META_SIMULATOR.md',
]
tests = [
    'test_receipt_pins_target_commit_kernel_and_dependency_set',
    'test_migration_app_only_allowed_identity_and_lock_delta',
    'test_migration_command_only_two_approved_path_substitutions',
    'test_wrong_runtime_or_incomplete_receipt_fails_closed',
    'test_meta_and_old_baseline_preservation',
    'test_routing_contract_startup_and_exact_readback',
    'test_routing_process_scope_disable_and_desktop_after',
    'test_adapter_rejects_wrong_runtime_schema_or_routing_before_native_acquisition',
]
authority = {
    'schema': 'task3_kit1103_migration_authority_v1',
    'task_id': 'TASK-0028',
    'researcher_approval_reference': '2026-10-03-researcher-approved-kit1103-runtime-migration',
    'design_path': phase_b.relative_to(ROOT).as_posix(),
    'design_sha256': raw(phase_b),
    'prior_anchor_canonical_sha256': digest(old),
    'preserved_obligation_count': 105,
    'resolution_receipt_path': receipt.relative_to(ROOT).as_posix(),
    'resolution_receipt_sha256': raw(receipt),
    'resolved_package_count': 204,
    'template_commit': '0a1c5e8d9b87decf77c59e5d3c8b79d2b56ec1de',
    'kit_build': '110.3.0+feature.371399.00c488ae.gl',
    'kernel_archive_sha256': '68f57d041a913069b87e7aefe2e8c47f3bf67fac66ec280940f3a67fc5855127',
    'python_version': '3.12.13',
    'platform': 'windows-x86_64',
    'python_abi': 'cp312',
    'runtime_root': 'D:/ov/kit-app-template-llmpda-1103/_build/windows-x86_64/release',
    'routing_setting': '/app/hydra/renderSettings/saveUsdAttributes',
    'xr_routing_value': False,
    'desktop_routing_value': True,
    'routing_lifetime': 'explicit XR process; no per-view mutation or restore to True',
    'app_version': '0.1.1',
    'xr_desktop_dependency_version': '=0.1.1',
    'added_files': added,
    'modified_files': modified,
    'resolved_apps': resolved['apps'],
    'prior_evidence_snapshot_path': (OUT / 'prior_evidence_snapshot.json').relative_to(ROOT).as_posix(),
    'prior_evidence_snapshot_sha256': raw(OUT / 'prior_evidence_snapshot.json'),
    'baseline_qa_binding_sha256': '081f4cfbbb8a6ecf2d1740d3eefe8b0d9627a5430261507c8a374b784d28e274',
    'baseline_first_plan_sha256': '6a66c5c476e06ede5906c2d09d9a6bcd2a80867ee169cc262d77a29b72b803d8',
    'repair_cycle': 2,
    'repair_cycle_limit': 3,
}
authority_path = OUT / 'migration_authority.json'
assert not authority_path.exists()
authority_path.write_text(json.dumps(authority, indent=2) + '\n', encoding='utf-8')
obligations = list(old['obligations'])
for index, name in enumerate(added, 1):
    obligations.append(dict(requirement_id=f'XR3-1103-FILE-{index}', verification_type='file_exists', target=name, required=True))
for index, name in enumerate(tests, 1):
    obligations.append(dict(requirement_id=f'XR3-1103-TEST-EXISTS-{index}', verification_type='test_exists', target=f'tests/test_kit1103_migration.py#{name}', required=True))
    obligations.append(dict(requirement_id=f'XR3-1103-TEST-PASS-{index}', verification_type='test_passes', target=f'tests.test_kit1103_migration.Kit1103MigrationTests.{name}', required=True))
obligations.append(dict(requirement_id='XR3-1103-AUTHORITY', verification_type='value_equals', target=authority_path.relative_to(ROOT).as_posix(), expected=authority, required=True))
anchor = dict(old)
anchor.update(task_revision='xr-task-03-kit1103-r1', trust_design_revision='xr-task-03-kit1103-r1', researcher_approval_reference=authority['researcher_approval_reference'], obligations=obligations)
record = dict(schema='llm_pda_pre_qa_v1', task_id='TASK-0028', obligations=obligations)
obligation_digest = pre_qa_obligation_digest(record)
NEW.write_text(json.dumps(anchor, indent=2) + '\n', encoding='utf-8')
text = MANIFEST.read_text(encoding='utf-8')
start = text.index('### Frozen Pre-QA obligations')
end = text.index('\n## 7.', start)
section = text[start:end]
section = section.replace('xr-task-03-r1-meta-system-openxr', 'xr-task-03-kit1103-r1')
section = section.replace('2026-10-02-researcher-start-xr-task3-meta-simulator', authority['researcher_approval_reference'])
section = section.replace('Orchestrator; researcher Task3 request 2026-10-02', 'Orchestrator; explicit researcher Kit110.3 runtime migration approval 2026-10-03; original105 preserved')
section = re.sub(r'(\*\*pre_qa_obligation_digest:\*\*\s*`)[0-9a-f]{64}(`)', lambda m:m[1]+obligation_digest+m[2], section)
section = section.replace(OLD.as_posix(), NEW.as_posix())
section = re.sub(r'```json\s*\{.*?\}\s*```', lambda _: '```json\n' + json.dumps(record, indent=2) + '\n```', section, count=1, flags=re.S)
MANIFEST.write_text(text[:start] + section + text[end:], encoding='utf-8')
summary = dict(anchor_path=NEW.as_posix(), canonical_anchor_sha256=digest(anchor), obligations=len(obligations), original_obligations_unchanged=anchor['obligations'][:105] == old['obligations'], obligation_digest=obligation_digest, authority_raw_sha256=raw(authority_path), source_commit=anchor['source_commit'])
(OUT / 'freeze_receipt.json').write_text(json.dumps(summary, indent=2) + '\n', encoding='utf-8')
print(json.dumps(summary, indent=2))
