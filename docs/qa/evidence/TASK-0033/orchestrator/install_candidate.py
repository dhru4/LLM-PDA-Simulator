from pathlib import Path
import hashlib
import json
import shutil

root=Path.cwd()
destination=Path('D:/ov/XR Demo')
assert destination.is_dir() and destination.resolve()==destination.absolute()
receipt=json.loads((root/'dist/xr-demo/build-receipt.json').read_text())
source=root/'dist/xr-demo/LLM-PDA-XR-Demo.exe'
digest=lambda path:hashlib.sha256(Path(path).read_bytes()).hexdigest()
assert digest(source)==receipt['exe_sha256']
for entry in receipt['bundled_launcher_sources']+receipt['external_sources']:
    assert digest(root/entry['path'])==entry['sha256'],entry['path']
exe=destination/source.name
assert not exe.exists()
shutil.copy2(source,exe)
private=Path('C:/Users/Dhru/AppData/Local/LLMPDA/XR-Task8').resolve()
profile=destination/'LLMPDA-XR-Demo.profile.json'
assert not profile.exists()
shutil.copy2(private/'launcher.profile.json',profile)
assert digest(exe)==receipt['exe_sha256']
result=dict(installed_exe=str(exe),build_exe=str(source),sha256=receipt['exe_sha256'],external_profile=str(profile),
            profile_contains_secrets=False,qa_pass=False,manual_acceptance=False)
(root/'docs/qa/evidence/TASK-0033/orchestrator/installed_candidate.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result))
