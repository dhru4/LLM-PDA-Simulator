"""Verify current source checkpoint and retain exact repair input receipts."""
import hashlib
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[6]
OUT=Path(__file__).resolve().parent
prior=OUT.parent/'repair_08/checkpoint-after.json'
assert hashlib.sha256(prior.read_bytes()).hexdigest()=='98047595f3dba994e713fd576547c74d9717c2982fff49791d59025821b1d48d'
checkpoint=json.loads(prior.read_text(encoding='utf-8'))
for name,expected in checkpoint['files'].items():
    data=(ROOT/name).read_bytes()
    assert expected==dict(bytes=len(data),sha256=hashlib.sha256(data).hexdigest()),name
qa=ROOT/'docs/qa/evidence/TASK-0032/qa_cycle_8'
seal=qa/'sealed_hashes.json'
entries=json.loads(seal.read_text(encoding='utf-8'))
for name,expected in entries.items():assert hashlib.sha256((qa/name).read_bytes()).hexdigest()==expected,name
design=ROOT/'docs/qa/evidence/TASK-0032/research/repair_09/signaling-runtime-design.md'
assert hashlib.sha256(design.read_bytes()).hexdigest()=='f83a73169ad1939cd9a2da5adc5645bb5ba81cd45c3f8fe871b53a0cf303aac5'
(OUT/'checkpoint-original.json').write_bytes(prior.read_bytes())
for name in ('app_exts/llmpda.xr.participant/llmpda_xr_participant/media.py','app_exts/llmpda.xr.participant/llmpda_xr_participant/extension.py','tests/test_xr_interface_composition.py'):
    (OUT/(Path(name).name+'.before')).write_bytes((ROOT/name).read_bytes())
receipt=dict(source_files_verified=len(checkpoint['files']),qa_files_verified=len(entries),
             prior_checkpoint_sha256=hashlib.sha256(prior.read_bytes()).hexdigest(),qa_seal_sha256=hashlib.sha256(seal.read_bytes()).hexdigest(),
             design_sha256=hashlib.sha256(design.read_bytes()).hexdigest())
(OUT/'before-verification.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8')
print(json.dumps(receipt))
