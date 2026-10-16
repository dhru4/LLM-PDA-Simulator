import hashlib
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[7]
OUT=Path(__file__).resolve().parent
prior=OUT.parent/'checkpoint-after.json'
assert hashlib.sha256(prior.read_bytes()).hexdigest()=='a1bd51bfffd0a6103d140dca99fc4c38073aa98a2b310f97e435bd1c1fceb685'
checkpoint=json.loads(prior.read_text(encoding='utf-8'))
for name,expected in checkpoint['files'].items():
    data=(ROOT/name).read_bytes()
    assert expected==dict(bytes=len(data),sha256=hashlib.sha256(data).hexdigest()),name
seal=OUT.parent/'sealed_hashes.json'
for name,expected in json.loads(seal.read_text(encoding='utf-8')).items():
    assert hashlib.sha256((OUT.parent/name).read_bytes()).hexdigest()==expected,name
(OUT/'checkpoint-original.json').write_bytes(prior.read_bytes())
(OUT/'test_xr_interface_web_host.py.before').write_bytes((ROOT/'tests/test_xr_interface_web_host.py').read_bytes())
(OUT/'before-verification.json').write_text(json.dumps(dict(files_verified=51,original_repair_seal_sha256=hashlib.sha256(seal.read_bytes()).hexdigest(),
    checkpoint_sha256=hashlib.sha256(prior.read_bytes()).hexdigest()),indent=2)+'\n',encoding='utf-8')
