"""Root-reviewed additive authority; preserves every predecessor obligation."""
import hashlib, json, re, stat, sys
from pathlib import Path
ROOT = Path('D:/ov/LLM-PDA-Simulator')
sys.path.insert(0, str(ROOT))
from tools.qa.qa_harness import parse_pre_qa_manifest, pre_qa_obligation_digest, validate_pre_qa_record
OUT = Path(__file__).resolve().parent
EXT = Path('C:/Users/Dhru/.codex/visualizations/2026/10/02/01a0fe81-3c1c-7192-8a7f-863a0f2324f3')
M = ROOT/'docs/tasks/active/TASK-0028-xr-task-03-meta-xr-simulator.md'
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def canonical(v): return hashlib.sha256(json.dumps(v, sort_keys=True, separators=(',', ':'), ensure_ascii=False).encode()).hexdigest()
old = json.loads((EXT/'xr-task-03-initial-view-override1-preqa-anchor.json').read_text())
assert canonical(old) == 'e67249dec1d4165bdd1decd58a48540d07321b71de1ef91b2a154fe0017fbb01'
assert len(old['obligations']) == 150
target = ROOT/'tests/test_kit1103_migration.py'
assert sha(target) == '32dc7c94ca04379f9ccd1a6992bce603e3e9297f0696c80e887ae3abdd3c7fcb'
adapter = ROOT/'app_exts/llmpda.xr.meta_simulator/llmpda_xr_meta_simulator/extension.py'
pin = 'c10633ece83077f3c8034a6ebdb1695ff27668b9997771ac138f22f0e929d0ea'
assert sha(adapter) == pin
historical = OUT/'before_initial_view/app_exts/llmpda.xr.meta_simulator/llmpda_xr_meta_simulator/extension.py'
assert sha(historical) == '6c6c93c85fb357a1a06e913e36d155af4cba992e100620cf9af148d908a2b4d0'
needle = b"        self.assertEqual(sha(meta_helpers.SOURCE), self.authority['unchanged_adapter_sha256'])"
replacement = ('        # Owner override1 initial-view correction: preserve B3 history and pin current source.\n'
    "        historical_adapter = ROOT / '" + historical.relative_to(ROOT).as_posix() + "'\n"
    "        self.assertEqual(sha(historical_adapter), self.authority['unchanged_adapter_sha256'])\n"
    "        self.assertEqual(sha(meta_helpers.SOURCE), '" + pin + "')").encode()
before = target.read_bytes()
assert before.count(needle) == 1
if b'\r\n' in before: replacement = replacement.replace(b'\n', b'\r\n')
proposed = before.replace(needle, replacement)
proposal = OUT/'test_kit1103_migration.proposed.py'
ap = OUT/'pin_reconciliation_authority.json'
anchor_path = EXT/'xr-task-03-initial-view-pin1-preqa-anchor.json'
assert not proposal.exists() and not ap.exists() and not anchor_path.exists()
(OUT/'migration_test_before_pin_reconciliation.py').write_bytes(before)
proposal.write_bytes(proposed)
authority = dict(schema='task3_initial_view_pin_reconciliation_v1', task_id='TASK-0028',
    approval_reference=old['researcher_approval_reference'], scope='Only tests/test_kit1103_migration.py single obsolete live-adapter predicate; all other bytes unchanged.',
    before_sha256=sha(target), approved_file_sha256=sha(proposal), approved_adapter_sha256=pin,
    historical_adapter_sha256=sha(historical), proposal_path=proposal.relative_to(ROOT).as_posix(),
    rationale='Explicitly approved lifecycle correction supersedes only the B3 live unchanged-adapter predicate. Historical adapter remains independently checked against unchanged B3 authority; exact new live pin fails closed. No dual-hash acceptance, QA exception, skip, historical rewrite or other scope change.',
    cycles='Original3/3 preserved; owner extra1/1 remains active; readiness reconciliation consumes no further cycle.')
ap.write_text(json.dumps(authority, indent=2)+'\n', encoding='utf-8')
obligations = old['obligations'] + [dict(requirement_id='XR3-OVERRIDE1-PIN-AUTHORITY', verification_type='value_equals', target=ap.relative_to(ROOT).as_posix(), expected=authority, required=True)]
revision='xr-task-03-initial-view-pin1'
anchor=dict(old, task_revision=revision, trust_design_revision=revision, obligations=obligations)
anchor_path.write_text(json.dumps(anchor, indent=2)+'\n', encoding='utf-8')
(OUT/'manifest_before_pin_reconciliation.md').write_bytes(M.read_bytes())
text=M.read_text(encoding='utf-8'); start=text.index('### Frozen Pre-QA obligations'); end=text.index('\n## 7.',start)
section=text[start:end].replace('xr-task-03-initial-view-override1', revision)
record=dict(schema='llm_pda_pre_qa_v1', task_id='TASK-0028', obligations=obligations)
section=re.sub(r'```json\s*\{.*?\}\s*```', lambda _: '```json\n'+json.dumps(record,indent=2)+'\n```',section,count=1,flags=re.S)
text=text[:start]+section+text[end:]
text+='\n\n## 51. Orchestrator: exact migration pin reconciliation (same owner override1)\n\nFresh150 Pre-QA was NOT_READY solely on XR3-1103-TEST-PASS-5; original failure preserved. Research proposal reviewed. Root approves the exact fourth-file proposal and additive authority at owner_override_1_20261003/orchestrator/pin_reconciliation_authority.json. It retains the historical adapter/B3 predicate against the frozen original snapshot and pins the explicitly approved current adapter to c10633ece83077f3c8034a6ebdb1695ff27668b9997771ac138f22f0e929d0ea. No historical authority or other assertion changes; no QA exception. All150 predecessor obligations remain verbatim; successor151 gates independent QA. Original3/3 and active owner extra1/1 unchanged. Implementation applies only frozen proposed bytes, reruns full tests; Root runs fresh gate before QA.\n'
M.write_text(text,encoding='utf-8')
digest=pre_qa_obligation_digest(parse_pre_qa_manifest(M))
text=re.sub(r'(\*\*pre_qa_obligation_digest:\*\*\s*`)[0-9a-f]{64}(`)',lambda m:m[1]+digest+m[2],M.read_text(encoding='utf-8'),count=1)
M.write_text(text,encoding='utf-8')
assert validate_pre_qa_record(parse_pre_qa_manifest(M)) == []
assert obligations[:150] == old['obligations']
anchor_path.chmod(stat.S_IREAD)
receipt=dict(anchor_path=str(anchor_path),canonical_anchor_sha256=canonical(anchor),obligations=151,prior150_unchanged=True,authority_raw_sha256=sha(ap),approved_test_sha256=sha(proposal),obligation_digest=digest)
(OUT/'pin_reconciliation_freeze_receipt.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8')
print(json.dumps(receipt,indent=2))
