"""Version only the authorized borrowed-Item release correction; do not execute it."""
import difflib
import hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[6]
OUT=Path(__file__).resolve().parent
original=ROOT/'docs/qa/evidence/TASK-0032/research/repair_11/settings-contract-probe.py'
assert hashlib.sha256(original.read_bytes()).hexdigest()=='5248ac972382d71f2187b89f01d2527048ad3b04228430b800be5fbf8ddfd8d8'
text=original.read_text(encoding='utf-8')
start=text.index("            phase='read';observed=settings.get(path)")
end=text.index("            receipt['rows'].append(row)",start)
body=text[start:end]
assert body.endswith('            item=None\n')
body=body[:-len('            item=None\n')]
replacement='            item=None\n            try:\n'+''.join('    '+line for line in body.splitlines(keepends=True))+'            finally:\n                item=None\n'
updated=text[:start]+replacement+text[end:]
target=OUT/'settings-contract-probe-v2.py'
assert not target.exists()
target.write_text(updated,encoding='utf-8',newline='\n')
(OUT/'probe-v2.diff').write_text(''.join(difflib.unified_diff(text.splitlines(keepends=True),updated.splitlines(keepends=True),
    fromfile='research/repair_11/settings-contract-probe.py',tofile='implementation/repair_11/settings-contract-probe-v2.py')),encoding='utf-8',newline='\n')
print(hashlib.sha256(target.read_bytes()).hexdigest())
