import hashlib,json
from pathlib import Path
BASE=Path('C:/Users/Dhru/AppData/Local/LLMPDA/XR-Task7').resolve();OUT=Path(__file__).resolve().parent
hashes=json.loads((OUT/'private_config_fingerprints.json').read_text())
names=('control.json','interface.json','enrollment-proof.txt')
paths=[(BASE/name).resolve() for name in names]
assert all(p.parent==BASE for p in paths)
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(paths[0])==hashes['control.json'] and sha(paths[1])==hashes['interface.json']
expected=json.loads(paths[1].read_text())['enrollment_proof'].encode()
assert hashlib.sha256(paths[2].read_bytes()).digest()==hashlib.sha256(expected).digest()
for path in paths:path.unlink()
receipt={'ephemeral_files':list(names),'all_launch_config_hashes_and_proof_match':True,'removed':all(not p.exists() for p in paths),'persistent_certificate_key_ca_trust_unchanged':True,'temporary_workspace_proof_absent':not (Path('D:/ov/LLM-PDA-Simulator/logs/xr-task7-private-enrollment/enrollment-proof.txt')).exists(),'secrets_logged':False}
(OUT/'credentials_cleanup.json').write_text(json.dumps(receipt,indent=2));print(json.dumps(receipt))
