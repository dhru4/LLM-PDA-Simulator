from pathlib import Path
import hashlib
import json

root = Path.cwd()
path = root / 'docs/tasks/active/TASK-0033-xr-task-08-demo-exe.md'
raw = path.read_bytes()
backup = root / 'docs/qa/evidence/TASK-0033/orchestrator/manifest_before_encoding_repair.bin'
with backup.open('xb') as stream:
    stream.write(raw)
text = raw.decode('utf-8', errors='surrogateescape')
invalid = sorted({ord(ch) - 0xdc00 for ch in text if 0xdc80 <= ord(ch) <= 0xdcff})
assert invalid and set(invalid) <= {0x85, 0x91, 0x92, 0x93, 0x94, 0x96, 0x97}, invalid
fixed = ''.join(bytes([ord(ch) - 0xdc00]).decode('cp1252') if 0xdc80 <= ord(ch) <= 0xdcff else ch for ch in text)
path.write_bytes(fixed.encode('utf-8'))
record = dict(before_sha256=hashlib.sha256(raw).hexdigest(),
              after_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
              corrected_invalid_windows_punctuation_bytes=invalid,
              production_or_obligations_changed=False)
with (root / 'docs/qa/evidence/TASK-0033/orchestrator/manifest_encoding_repair.json').open('x', encoding='utf-8') as stream:
    stream.write(json.dumps(record, indent=2) + '\n')
print(json.dumps(record))
