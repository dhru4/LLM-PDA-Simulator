"""Root authority: freeze exact reviewed proposal before live application."""
import hashlib
import json
import re
import stat
import sys
from pathlib import Path

ROOT = Path('D:/ov/LLM-PDA-Simulator')
OUT = Path(__file__).resolve().parent
CYCLE = OUT.parent
EXTERNAL = Path('C:/Users/Dhru/.codex/visualizations/2026/10/02/01a0fe81-3c1c-7192-8a7f-863a0f2324f3')
MANIFEST = ROOT / 'docs/tasks/active/TASK-0028-xr-task-03-meta-xr-simulator.md'
sys.path.insert(0, str(ROOT))
from tools.qa.qa_harness import parse_pre_qa_manifest, pre_qa_obligation_digest, validate_pre_qa_record

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def canonical(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':'), ensure_ascii=False).encode()).hexdigest()

before = {
    'tools/launch_kit1103.py': 'c9961b8f1018756c6700ab8eed0102c2ac585ab66b1eb2e776fbb70a5f053ebb',
    'tests/test_kit1103_migration.py': '434aecbd0ff4419fb8314e9bc2d00991be18f6ebe3186fe11b8f4784f1003621',
    'docs/XR_META_SIMULATOR.md': 'd9af212dc62c9f3de3d25f489b70593d9b7e5fd3579165e82e4207313eeabb7c',
}
assert len(sys.argv) == 4, 'Supply three independently reviewed proposal hashes in declared order'
after = dict(zip(before, sys.argv[1:]))
proposal = CYCLE / 'implementation/desktop_routing_proposal/files'
for path, expected in before.items():
    assert sha(ROOT / path) == expected, path
    assert sha(CYCLE / 'before_source' / path) == expected, path
    assert re.fullmatch('[0-9a-f]{64}', after[path]), path
    assert sha(proposal / path) == after[path], path
design = CYCLE / 'research/desktop-render-routing-design-r1.md'
assert sha(design) == 'acc88f190c444a2491cd7d50b495bb003970ba3f7f0f38d81b8aa9656b9163d5'
old = json.loads((EXTERNAL / 'xr-task-03-moving-ego-anchor-override3-preqa-anchor.json').read_text(encoding='utf-8'))
assert canonical(old) == 'b07d7f492cc878f0e3be2561487d6cd3c6bbae3bee5ee32e3e96f6c669fc2de8'
assert len(old['obligations']) == 161
tests = [
    'test_desktop_migration_routes_render_opinions_at_startup',
    'test_desktop_routing_does_not_change_original_or_xr_launch',
    'test_desktop_routing_override_is_unique_and_nonpersistent',
]
revision = 'xr-task-03-desktop-routing-override4'
authority_path = OUT / 'desktop_routing_authority.json'
anchor_path = EXTERNAL / (revision + '-preqa-anchor.json')
assert not authority_path.exists() and not anchor_path.exists(), 'Preserve existing authorities'
authority = {
    'schema': 'task3_desktop_routing_override4_authority_v1', 'task_id': 'TASK-0028',
    'approval_reference': '2026-10-04-researcher-approved-xr-task3-extra-cycle-4',
    'owner_authorization_path': (OUT/'owner_authorization.md').relative_to(ROOT).as_posix(),
    'owner_authorization_sha256': sha(OUT/'owner_authorization.md'),
    'design_path': design.relative_to(ROOT).as_posix(), 'design_sha256': sha(design),
    'scope_before_sha256': before, 'scope_approved_sha256': after,
    'proposal_root': proposal.relative_to(ROOT).as_posix(),
    'approved_correction': 'Append exactly one --/app/hydra/renderSettings/saveUsdAttributes=false argument only to the explicit Kit1103 desktop launch. XR argv, apps, receipts, runtime packages, scientific source and old1102 launch stay unchanged.',
    'native_assertion_reconciliation': 'New explicit migration desktop process must read exact boolean False at startup and through existing guards. Old inherited True evidence remains historical. Direct app/schema defaults still True. No either-value exception. Authored source ISO default100, local camera/edit target, complete source and science checks remain mandatory.',
    'validation': 'Preserve all161 obligations. Rerun affected migration/unit validators and frozen gate, then independent failed desktop source boundary first and existing unfinished12cases. Reuse valid unchanged XR carry/stereo/head/cleanup proofs; no broad prior QA replay. Actual source preservation and ordinary usable desktop rendering required; argv alone is not proof.',
    'protected': 'Task2 and prior Task3 evidence/history; USD/camera ISO source values, physics/scenarios/TOR/HMI/logging semantics/governance/vendor/GPU/runtime baseline; no manual rewriting or private APIs. Manual keys require owner approval.',
    'cycles': 'Original3/3 TRIPPED, additional1/2/3 FAIL immutable. Exactly additional4 active; no next cycle or task.',
    'focused_tests': tests,
}
authority_path.write_text(json.dumps(authority, indent=2)+'\n', encoding='utf-8')
obligations = old['obligations'] + [dict(requirement_id='XR3-OVERRIDE4-DESKTOP-ROUTING-AUTHORITY', verification_type='value_equals', target=authority_path.relative_to(ROOT).as_posix(), expected=authority, required=True)]
for i, name in enumerate(tests,1):
    obligations.extend([
        dict(requirement_id=f'XR3-OVERRIDE4-TEST-EXISTS-{i}', verification_type='test_exists', target='tests/test_kit1103_migration.py#'+name, required=True),
        dict(requirement_id=f'XR3-OVERRIDE4-TEST-PASS-{i}', verification_type='test_passes', target='tests.test_kit1103_migration.Kit1103MigrationTests.'+name, required=True),
    ])
anchor = dict(old, task_revision=revision, trust_design_revision=revision, researcher_approval_reference=authority['approval_reference'], obligations=obligations)
anchor_path.write_text(json.dumps(anchor, indent=2)+'\n', encoding='utf-8')
text = MANIFEST.read_text(encoding='utf-8')
start = text.index('### Frozen Pre-QA obligations')
end = text.index('\n## 7.',start)
section = text[start:end].replace('xr-task-03-moving-ego-anchor-override3',revision).replace(old['researcher_approval_reference'],authority['approval_reference'])
section = re.sub(r'\*\*pre_qa_freeze_authority:\*\*[^\n]*','**pre_qa_freeze_authority:** Orchestrator; explicit researcher additional cycle4; all prior161 obligations preserved',section,count=1)
record = dict(schema='llm_pda_pre_qa_v1',task_id='TASK-0028',obligations=obligations)
section = re.sub(r'```json\s*\{.*?\}\s*```',lambda _: '```json\n'+json.dumps(record,indent=2)+'\n```',section,count=1,flags=re.S)
text = (text[:start]+section+text[end:]).replace('**Status:** RESEARCHING','**Status:** READY_FOR_IMPLEMENTATION',1)
MANIFEST.write_text(text,encoding='utf-8')
digest = pre_qa_obligation_digest(parse_pre_qa_manifest(MANIFEST))
text = re.sub(r'(\*\*pre_qa_obligation_digest:\*\*\s*`)[0-9a-f]{64}(`)',lambda m:m[1]+digest+m[2],text,count=1)
MANIFEST.write_text(text,encoding='utf-8')
assert not validate_pre_qa_record(parse_pre_qa_manifest(MANIFEST))
assert obligations[:161] == old['obligations'] and len(obligations) == 168
anchor_path.chmod(stat.S_IREAD)
receipt = dict(anchor_path=str(anchor_path), canonical_anchor_sha256=canonical(anchor), obligations=168, prior161_unchanged=True, authority_raw_sha256=sha(authority_path), approved_sha256=after, obligation_digest=digest, live_application='NOT_APPLIED; Root freeze precedes live implementation')
(OUT/'desktop_routing_freeze_receipt.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8')
print(json.dumps(receipt,indent=2))
