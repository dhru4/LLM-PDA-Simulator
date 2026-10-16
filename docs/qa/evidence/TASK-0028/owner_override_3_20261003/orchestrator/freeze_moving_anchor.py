"""Root-only exact proposal freeze before live implementation; no source edits."""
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
    'app_exts/llmpda.xr.meta_simulator/llmpda_xr_meta_simulator/extension.py': 'efd8e11834e93d19658be6a6b168ca483923af9e95a30b6bd492e8ec0dffdbc5',
    'tests/test_meta_xr_simulator.py': 'b84424465c7c135e157abb252f726200f2336c9450e94d627aa58852328084b0',
    'tests/test_kit1103_migration.py': '785251e3c74a5bbfe5d8ee16ad65d23d90ddbad515e7f85550e106be41acc262',
    'docs/XR_META_SIMULATOR.md': '23f60a67c8ac55d741cfd45a300903b15b14d0c404fd483313b843e9153f2662',
}
assert len(sys.argv) == 5, 'Root must supply four independently reviewed proposal SHA256 values in declared scope order'
after = dict(zip(before, sys.argv[1:]))
for path, expected in before.items():
    assert sha(ROOT / path) == expected, path
    assert sha(CYCLE / 'before_source' / path) == expected, path
    assert re.fullmatch('[0-9a-f]{64}', after[path]), path
    assert sha(CYCLE / 'implementation/moving_anchor_proposal/files' / path) == after[path], path

design = CYCLE / 'research/moving-ego-anchor-proposal-r1.md'
assert sha(design) == '46f9c42a0b65b2e7a7d746a2522265c925eb662d6f6b5d46b2d0ad962407b2f8'
old = json.loads((EXTERNAL / 'xr-task-03-scale-override2-preqa-anchor.json').read_text(encoding='utf-8'))
assert canonical(old) == '91ca90c1b20b2b3e69569e022e0de908edf3742c228fec33bf0531bbaf350bf5'
assert len(old['obligations']) == 154
tests = [
    'test_moving_ego_anchor_retains_driver_camera_initial_view',
    'test_moving_ego_anchor_rejects_invalid_role_or_hierarchy',
    'test_late_stop_done_ignores_untracked_task_preserves_owned_failure',
]
revision = 'xr-task-03-moving-ego-anchor-override3'
authority_path = OUT / 'moving_anchor_authority.json'
anchor_path = EXTERNAL / (revision + '-preqa-anchor.json')
assert not authority_path.exists() and not anchor_path.exists(), 'Never replace an existing authority'
authority = {
    'schema': 'task3_moving_ego_anchor_override3_authority_v1',
    'task_id': 'TASK-0028',
    'approval_reference': '2026-10-03-researcher-approved-xr-task3-extra-cycle-3',
    'owner_authorization_path': (OUT / 'owner_authorization.md').relative_to(ROOT).as_posix(),
    'owner_authorization_sha256': sha(OUT / 'owner_authorization.md'),
    'design_path': design.relative_to(ROOT).as_posix(), 'design_sha256': sha(design),
    'scope_before_sha256': before, 'scope_approved_sha256': after,
    'proposal_root': (CYCLE / 'implementation/moving_anchor_proposal/files').relative_to(ROOT).as_posix(),
    'approved_correction': 'One initial public teleport: separately validated manifest ego Xform native anchor with unchanged validated ego.camera initial world view. No zero-navigation callback, new settings or per-frame pose setter. Minimal getattr task-identity guard for already-untracked late done callback; still-owned failures unchanged.',
    'native_assertion_reconciliation': 'Native anchor must equal the single validated ego role; driver_path, initial camera view and camera-local offset remain the existing ego.camera role. No either-path allowance. Real moving-driver/eye composition and rendered cockpit-follow remain required.',
    'pin_reconciliation': 'Preserve historical source snapshots and assertions; retain the predecessor efd8 adapter against the immutable additional3 before_source copy and pin the live candidate to the exact Root-reviewed successor SHA. No dual-hash whitelist or exception.',
    'focused_tests': tests,
    'validation': 'Retain all prior154 obligations; run required frozen readiness and affected adapter/migration validation. Reuse provenance-valid unrelated prior PASS; independent QA begins at failed XR-on carry, then affected lifecycle/reconnect and existing NOT_EXECUTED Task3 checks only. No prior full QA replay by default. Actual visible carry required; mocks/metadata are insufficient.',
    'protected': 'Task2 and all previous evidence/anchors; source USD/ISO/physics/scenarios/TOR/HMI/logging/scientific behavior/governance; runtime/vendor/GPU/dependency baseline; all unchanged lifecycle/settings/one-initial-view contracts.',
    'cycles': 'Original3/3 TRIPPED, additional1 FAIL and additional2 FAIL preserved. Exactly owner additional3 active; no additional cycle/task. Manual input requires owner approval.',
}
authority_path.write_text(json.dumps(authority, indent=2) + '\n', encoding='utf-8')
obligations = old['obligations'] + [dict(
    requirement_id='XR3-OVERRIDE3-MOVING-ANCHOR-AUTHORITY', verification_type='value_equals',
    target=authority_path.relative_to(ROOT).as_posix(), expected=authority, required=True)]
for index, name in enumerate(tests, 1):
    obligations.extend([
        dict(requirement_id=f'XR3-OVERRIDE3-TEST-EXISTS-{index}', verification_type='test_exists', target='tests/test_meta_xr_simulator.py#' + name, required=True),
        dict(requirement_id=f'XR3-OVERRIDE3-TEST-PASS-{index}', verification_type='test_passes', target='tests.test_meta_xr_simulator.MetaXRSimulatorTests.' + name, required=True),
    ])
anchor = dict(old, task_revision=revision, trust_design_revision=revision,
              researcher_approval_reference=authority['approval_reference'], obligations=obligations)
anchor_path.write_text(json.dumps(anchor, indent=2) + '\n', encoding='utf-8')
text = MANIFEST.read_text(encoding='utf-8')
start = text.index('### Frozen Pre-QA obligations')
end = text.index('\n## 7.', start)
section = text[start:end].replace('xr-task-03-scale-override2', revision)
section = section.replace(old['researcher_approval_reference'], authority['approval_reference'])
section = re.sub(r'\*\*pre_qa_freeze_authority:\*\*[^\n]*', '**pre_qa_freeze_authority:** Orchestrator; explicit researcher Task3 additional cycle3 approval; all prior154 obligations preserved', section, count=1)
record = dict(schema='llm_pda_pre_qa_v1', task_id='TASK-0028', obligations=obligations)
section = re.sub(r'```json\s*\{.*?\}\s*```', lambda _: '```json\n' + json.dumps(record, indent=2) + '\n```', section, count=1, flags=re.S)
text = (text[:start] + section + text[end:]).replace('**Status:** DESIGN_REVIEW', '**Status:** READY_FOR_IMPLEMENTATION', 1)
MANIFEST.write_text(text, encoding='utf-8')
digest = pre_qa_obligation_digest(parse_pre_qa_manifest(MANIFEST))
text = re.sub(r'(\*\*pre_qa_obligation_digest:\*\*\s*`)[0-9a-f]{64}(`)', lambda m: m[1] + digest + m[2], text, count=1)
MANIFEST.write_text(text, encoding='utf-8')
assert not validate_pre_qa_record(parse_pre_qa_manifest(MANIFEST))
assert obligations[:154] == old['obligations'] and len(obligations) == 161
anchor_path.chmod(stat.S_IREAD)
receipt = dict(anchor_path=str(anchor_path), canonical_anchor_sha256=canonical(anchor), obligations=161,
               prior154_unchanged=True, authority_raw_sha256=sha(authority_path), approved_sha256=after,
               obligation_digest=digest, live_application='NOT_APPLIED; freeze precedes live implementation')
(OUT / 'moving_anchor_freeze_receipt.json').write_text(json.dumps(receipt, indent=2) + '\n', encoding='utf-8')
print(json.dumps(receipt, indent=2))
