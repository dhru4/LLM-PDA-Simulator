"""Read-only source/seal verification before the two-file repair."""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[6]
OUT = Path(__file__).resolve().parent
prior = OUT.parent / 'repair_05/checkpoint-after.json'
assert hashlib.sha256(prior.read_bytes()).hexdigest() == '2e11b4133570e9c1d9fdfe665ef60e44bb5c0b43d626f3a993544ebe70df5ab1'
checkpoint = json.loads(prior.read_text(encoding='utf-8'))
for name, expected in checkpoint['files'].items():
    data = (ROOT / name).read_bytes()
    assert expected == dict(bytes=len(data), sha256=hashlib.sha256(data).hexdigest()), name
qa = ROOT / 'docs/qa/evidence/TASK-0032/qa_iwer_resume_20261008_02'
seal = qa / 'sealed_hashes.json'
assert hashlib.sha256(seal.read_bytes()).hexdigest() == 'fc974a433b870982bd676b51dd52732d8dff6d52dd2b8a221d26d87a47e2e8af'
entries = json.loads(seal.read_text(encoding='utf-8'))
for name, expected in entries.items():
    assert hashlib.sha256((qa / name).read_bytes()).hexdigest() == expected, name
design = ROOT / 'docs/qa/evidence/TASK-0032/research/repair_07/csp-sdk-design.md'
assert hashlib.sha256(design.read_bytes()).hexdigest() == '1ea1d7975cf880dbafd7d76f2c54c3d8bc7d207b62700443b100f4abe22fc62f'
(OUT / 'checkpoint-original.json').write_bytes(prior.read_bytes())
for name in ('tools/serve_xr_participant.py', 'tests/test_xr_interface_web_host.py'):
    (OUT / (Path(name).name + '.before')).write_bytes((ROOT / name).read_bytes())
receipt = dict(source_files_verified=len(checkpoint['files']), qa_files_verified=len(entries),
               prior_checkpoint_sha256=hashlib.sha256(prior.read_bytes()).hexdigest(),
               qa_seal_sha256=hashlib.sha256(seal.read_bytes()).hexdigest(),
               design_sha256=hashlib.sha256(design.read_bytes()).hexdigest())
(OUT / 'before-verification.json').write_text(json.dumps(receipt, indent=2)+'\n', encoding='utf-8')
print(json.dumps(receipt))
