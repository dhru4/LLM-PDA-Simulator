"""Root authority for the single approved existing XR scale-setting correction."""
import hashlib
import json
import re
import stat
import sys
from pathlib import Path

ROOT = Path('D:/ov/LLM-PDA-Simulator')
OUT = Path(__file__).resolve().parent
CYCLE = OUT.parent
EXT = Path('C:/Users/Dhru/.codex/visualizations/2026/10/02/01a0fe81-3c1c-7192-8a7f-863a0f2324f3')
M = ROOT / 'docs/tasks/active/TASK-0028-xr-task-03-meta-xr-simulator.md'
sys.path.insert(0, str(ROOT))
from tools.qa.qa_harness import parse_pre_qa_manifest, pre_qa_obligation_digest, validate_pre_qa_record

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def canonical(v):
    return hashlib.sha256(json.dumps(v, sort_keys=True, separators=(',', ':'), ensure_ascii=False).encode()).hexdigest()

old = json.loads((EXT / 'xr-task-03-initial-view-pin1-preqa-anchor.json').read_text())
assert canonical(old) == 'c202882adeec130ad6b02f6e88067199b8dd1846884281a9156be2d8146068aa'
assert len(old['obligations']) == 151
design = CYCLE / 'research/metric-scale-correction-design-r1.md'
assert sha(design) == '260f039ef1dc3a55f571d8b4cc2266e8240a760f9e4548d8b2c64007216546ba'
scope = {
    'app_exts/llmpda.xr.meta_simulator/llmpda_xr_meta_simulator/extension.py': 'c10633ece83077f3c8034a6ebdb1695ff27668b9997771ac138f22f0e929d0ea',
    'tests/test_meta_xr_simulator.py': '65e8d531561c770113926a89e493e7e3e2ec7472cee321309cffdd326e41c88c',
    'docs/XR_META_SIMULATOR.md': 'a5662110f15cc9622c4f7c1536e7a28792efba5de34de53877ff6a672960da3e',
    'tests/test_kit1103_migration.py': 'a3c429e460eb6e76448547ce2d81ec7d6baae471d5a9ca550791306568a59fc7',
}
for p, expected in scope.items():
    assert sha(ROOT / p) == expected, p
    assert sha(CYCLE / 'before_source' / p) == expected, p
adapter_rel = next(iter(scope))
before = (ROOT / adapter_rel).read_bytes()
needle = b'"scale/value": 1.0, "scale/factor": 1.0, "scale/relative": False,'
assert before.count(needle) == 1
proposed = before.replace(needle, needle.replace(b'False', b'True'))
adapter_proposal = OUT / 'extension.proposed.py'
test_proposal = OUT / 'test_kit1103_migration.proposed.py'
authority_path = OUT / 'scale_authority.json'
anchor_path = EXT / 'xr-task-03-scale-override2-preqa-anchor.json'
for p in (adapter_proposal, test_proposal, authority_path, anchor_path):
    assert not p.exists(), p
adapter_proposal.write_bytes(proposed)
new_sha = sha(adapter_proposal)
test_before = (ROOT / 'tests/test_kit1103_migration.py').read_bytes()
old_assert = ("        self.assertEqual(sha(meta_helpers.SOURCE), '" + scope[adapter_rel] + "')").encode()
snapshot = (CYCLE / 'before_source' / adapter_rel).relative_to(ROOT).as_posix()
replacement = ("        # Owner additional cycle2: preserve prior adapter and pin the approved scale correction.\n"
               "        prior_scale_adapter = ROOT / '" + snapshot + "'\n"
               "        self.assertEqual(sha(prior_scale_adapter), '" + scope[adapter_rel] + "')\n"
               "        self.assertEqual(sha(meta_helpers.SOURCE), '" + new_sha + "')").encode()
if b'\r\n' in test_before:
    replacement = replacement.replace(b'\n', b'\r\n')
assert test_before.count(old_assert) == 1
test_proposal.write_bytes(test_before.replace(old_assert, replacement))
test_name = 'test_metric_stage_relative_scale_and_restoration'
authority = dict(
    schema='task3_scale_override2_authority_v1', task_id='TASK-0028',
    approval_reference='2026-10-03-researcher-approved-xr-task3-extra-cycle-2',
    owner_authorization_path=(OUT / 'owner_authorization.md').relative_to(ROOT).as_posix(),
    owner_authorization_sha256=sha(OUT / 'owner_authorization.md'),
    design_path=design.relative_to(ROOT).as_posix(), design_sha256=sha(design),
    scope_before_sha256=scope,
    approved_adapter_sha256=new_sha,
    adapter_proposal_path=adapter_proposal.relative_to(ROOT).as_posix(),
    approved_migration_test_sha256=sha(test_proposal),
    migration_test_proposal_path=test_proposal.relative_to(ROOT).as_posix(),
    approved_correction='Only existing VR_VALUES scale/relative False to True. Factor/value 1.0, source units, initial-view/lifecycle/19-setting ownership and all other production bytes unchanged.',
    test_reconciliation='Preserve historical B3 and previous c106 adapter checks against frozen historical copies; current source must equal the exact new Root-approved hash. No dual-hash whitelist or exception.',
    focused_test=test_name,
    focused_test_contract='Independent True/bool and 1.0/float expectations for both allowed native mappings, scale writes before enable, exactly 19 owned settings, exact original restoration and preservation of externally changed scale values; do not derive expected values from VR_VALUES.',
    protected='Task2, prior evidence/anchors, source USD/ISO/physics/scenarios/TOR/HMI/logger/governance, runtime/vendor/GPU baseline, all other existing contracts and existing acceptance scope.',
    validation='Existing required validators, full units/build/application checks, successor frozen readiness and independent existing Task3 runtime acceptance. Mock values never prove rendering or metric gain. No new feature or acceptance requirement.',
    cycles='Original3/3 TRIPPED and extra1 FAIL preserved; exactly one newly owner-authorized additional cycle2 ACTIVE. No further cycle.',
)
authority_path.write_text(json.dumps(authority, indent=2) + '\n', encoding='utf-8')
obligations = old['obligations'] + [
    dict(requirement_id='XR3-OVERRIDE2-SCALE-AUTHORITY', verification_type='value_equals', target=authority_path.relative_to(ROOT).as_posix(), expected=authority, required=True),
    dict(requirement_id='XR3-OVERRIDE2-SCALE-TEST-EXISTS', verification_type='test_exists', target='tests/test_meta_xr_simulator.py#' + test_name, required=True),
    dict(requirement_id='XR3-OVERRIDE2-SCALE-TEST-PASS', verification_type='test_passes', target='tests.test_meta_xr_simulator.MetaXRSimulatorTests.' + test_name, required=True),
]
revision = 'xr-task-03-scale-override2'
anchor = dict(old, task_revision=revision, trust_design_revision=revision,
              researcher_approval_reference=authority['approval_reference'], obligations=obligations)
anchor_path.write_text(json.dumps(anchor, indent=2) + '\n', encoding='utf-8')
text = M.read_text(encoding='utf-8')
start = text.index('### Frozen Pre-QA obligations')
end = text.index('\n## 7.', start)
section = text[start:end].replace('xr-task-03-initial-view-pin1', revision)
section = section.replace(old['researcher_approval_reference'], authority['approval_reference'])
record = dict(schema='llm_pda_pre_qa_v1', task_id='TASK-0028', obligations=obligations)
section = re.sub(r'```json\s*\{.*?\}\s*```', lambda _: '```json\n' + json.dumps(record, indent=2) + '\n```', section, count=1, flags=re.S)
text = text[:start] + section + text[end:]
text = text.replace('**Status:** RESEARCHING', '**Status:** IMPLEMENTING', 1)
M.write_text(text, encoding='utf-8')
digest = pre_qa_obligation_digest(parse_pre_qa_manifest(M))
text = re.sub(r'(\*\*pre_qa_obligation_digest:\*\*\s*`)[0-9a-f]{64}(`)', lambda m: m[1] + digest + m[2], M.read_text(encoding='utf-8'), count=1)
M.write_text(text, encoding='utf-8')
assert validate_pre_qa_record(parse_pre_qa_manifest(M)) == []
assert obligations[:151] == old['obligations']
anchor_path.chmod(stat.S_IREAD)
receipt = dict(anchor_path=str(anchor_path), canonical_anchor_sha256=canonical(anchor),
               obligations=len(obligations), prior151_unchanged=True,
               authority_raw_sha256=sha(authority_path), approved_adapter_sha256=new_sha,
               approved_migration_test_sha256=sha(test_proposal), obligation_digest=digest)
(OUT / 'scale_freeze_receipt.json').write_text(json.dumps(receipt, indent=2) + '\n', encoding='utf-8')
print(json.dumps(receipt, indent=2))
