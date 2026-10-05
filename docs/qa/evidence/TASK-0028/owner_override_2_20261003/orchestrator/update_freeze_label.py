"""Correct human-readable freeze provenance; anchor and obligations unchanged."""
import json
import re
import sys
from pathlib import Path
ROOT = Path('D:/ov/LLM-PDA-Simulator')
sys.path.insert(0, str(ROOT))
from tools.qa.qa_harness import parse_pre_qa_manifest, pre_qa_obligation_digest, validate_pre_qa_record
out = Path(__file__).resolve().parent
m = ROOT / 'docs/tasks/active/TASK-0028-xr-task-03-meta-xr-simulator.md'
before = m.read_bytes()
snapshot = out / 'manifest_before_freeze_label.md'
assert not snapshot.exists()
snapshot.write_bytes(before)
old = parse_pre_qa_manifest(m)
text = m.read_text(encoding='utf-8').replace('**pre_qa_freeze_authority:** Orchestrator; explicit researcher Task3 extra cycle1 approval; all prior141 obligations preserved', '**pre_qa_freeze_authority:** Orchestrator; explicit researcher Task3 additional cycle2 approval; all prior151 obligations preserved', 1)
m.write_text(text, encoding='utf-8')
digest = pre_qa_obligation_digest(parse_pre_qa_manifest(m))
text = re.sub(r'(\*\*pre_qa_obligation_digest:\*\*\s*`)[0-9a-f]{64}(`)', lambda v: v[1]+digest+v[2], text, count=1)
m.write_text(text, encoding='utf-8')
new = parse_pre_qa_manifest(m)
assert old['obligations'] == new['obligations']
assert validate_pre_qa_record(new) == []
receipt = {'reason':'Update carried-forward human-readable freeze authority label to current cycle2; no anchor/obligation/source change', 'obligation_digest':digest, 'anchor_digest_unchanged':'91ca90c1b20b2b3e69569e022e0de908edf3742c228fec33bf0531bbaf350bf5'}
(out/'freeze_label_receipt.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8')
print(json.dumps(receipt))
