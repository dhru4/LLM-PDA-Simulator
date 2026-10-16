from pathlib import Path
import hashlib
import json
import shutil

root=Path.cwd()
target=Path('D:/ov/XR Demo/LLM-PDA-XR-Demo.exe')
source=root/'dist/xr-demo/LLM-PDA-XR-Demo.exe'
digest=lambda path:hashlib.sha256(Path(path).read_bytes()).hexdigest()
expected='c3832e1c71416c9f82633617074c85c89dcbb2b5360f89583c61b9f2b146707d'
assert not target.is_symlink() and target.resolve()==target.absolute()
assert digest(target)=='72b6045a3a2b038f3e9bfa2bd72857346829df4cf6beb839dfcfadcb86ac9f75'
receipt=json.loads((root/'dist/xr-demo/build-receipt.json').read_text())
assert receipt['exe_sha256']==expected and digest(source)==expected
for entry in receipt['bundled_launcher_sources']+receipt['external_sources']:
    assert digest(root/entry['path'])==entry['sha256'],entry['path']
temporary=target.with_suffix('.candidate.tmp')
assert not temporary.exists()
shutil.copy2(source,temporary)
assert digest(temporary)==expected
temporary.replace(target)
record=dict(installed_exe=str(target),sha256=expected,updated_only_task8_candidate=True,qa_pass=False)
(root/'docs/qa/evidence/TASK-0033/orchestrator/installed_candidate_final.json').write_text(json.dumps(record,indent=2)+'\n')
print(json.dumps(record))
