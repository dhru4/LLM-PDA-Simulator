"""Read-only source/seal verification before the two-file repair."""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]
OUT = Path(__file__).resolve().parent
prior = OUT.parent / 'repair_07/checkpoint-after.json'
assert hashlib.sha256(prior.read_bytes()).hexdigest() == '8426de8d5988adcf31762fede8557a77e95e1757fbd752c44e6ab67379a563f6'
checkpoint = json.loads(prior.read_text(encoding='utf-8'))
for name, expected in checkpoint['files'].items():
    data = (ROOT / name).read_bytes()
    assert expected == dict(bytes=len(data), sha256=hashlib.sha256(data).hexdigest()), name
qa = ROOT / 'docs/qa/evidence/TASK-0032/qa_cycle_7'
seal = qa / 'sealed_hashes.json'
assert hashlib.sha256(seal.read_bytes()).hexdigest() == '7698673a303ad8e40dd1cac5720128af48b3cfb6ee1cdc4aa25917711b3276db'
entries = json.loads(seal.read_text(encoding='utf-8'))
for name, expected in entries.items():
    assert hashlib.sha256((qa / name).read_bytes()).hexdigest() == expected, name
design = ROOT / 'docs/qa/evidence/TASK-0032/research/repair_08/loss-diagnostic-design.md'
assert hashlib.sha256(design.read_bytes()).hexdigest() == '30048054eea6bb43450f6ae58aa81d767e2293068ea5826ef6e55c38b9657460'
(OUT / 'checkpoint-original.json').write_bytes(prior.read_bytes())
for name in ('clients/xr_participant/media.js', 'clients/xr_participant/app.js', 'clients/xr_participant/tests/media.test.mjs', 'clients/xr_participant/tests/app.test.mjs', 'clients/xr_participant/tests/security.test.mjs'):
    (OUT / (Path(name).name + '.before')).write_bytes((ROOT / name).read_bytes())
receipt = dict(source_files_verified=len(checkpoint['files']), qa_files_verified=len(entries),
               prior_checkpoint_sha256=hashlib.sha256(prior.read_bytes()).hexdigest(),
               qa_seal_sha256=hashlib.sha256(seal.read_bytes()).hexdigest(),
               design_sha256=hashlib.sha256(design.read_bytes()).hexdigest())
(OUT / 'before-verification.json').write_text(json.dumps(receipt, indent=2)+'\n', encoding='utf-8')
print(json.dumps(receipt))
