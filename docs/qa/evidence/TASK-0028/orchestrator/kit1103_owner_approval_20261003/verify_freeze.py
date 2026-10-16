"""Preserve initial freeze receipt and correct its manifest-only digest calculation."""
import hashlib
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[6]
sys.path.insert(0, str(ROOT))
from tools.qa.qa_harness import parse_pre_qa_manifest, pre_qa_obligation_digest, validate_pre_qa_record

OUT = Path(__file__).resolve().parent
manifest = ROOT / 'docs/tasks/active/TASK-0028-xr-task-03-meta-xr-simulator.md'
record = parse_pre_qa_manifest(manifest)
before_errors = validate_pre_qa_record(record)
assert before_errors == ['frozen obligation digest mismatch']
correct = pre_qa_obligation_digest(record)
text = manifest.read_text(encoding='utf-8')
text = re.sub(r'(\*\*pre_qa_obligation_digest:\*\*\s*`)[0-9a-f]{64}(`)', lambda m:m[1]+correct+m[2], text, count=1)
manifest.write_text(text, encoding='utf-8')
after = parse_pre_qa_manifest(manifest)
assert validate_pre_qa_record(after) == []
receipt = json.loads((OUT/'freeze_receipt.json').read_text(encoding='utf-8'))
anchor_path = Path(receipt['anchor_path'])
anchor = json.loads(anchor_path.read_text(encoding='utf-8'))
canonical = hashlib.sha256(json.dumps(anchor, sort_keys=True, separators=(',', ':'), ensure_ascii=False).encode()).hexdigest()
assert canonical == 'd60c753418f1fac95fd103c78d9400633aab7c4601d0482bb6744a067000213d'
assert after['obligations'] == anchor['obligations']
receipt.update(obligation_digest=correct, validation_errors=[], initial_metadata_error=before_errors, correction='Initial orchestration digest omitted freeze_authority; corrected manifest digest using parsed record. No anchor, obligation, scope or cycle changed. Original helper and receipt retained.')
(OUT/'freeze_verified.json').write_text(json.dumps(receipt, indent=2)+'\n', encoding='utf-8')
print(json.dumps(receipt, indent=2))
