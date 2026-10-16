"""Admit exact repair candidate; do not clear the legacy lease or alter profiles."""
from pathlib import Path
import hashlib,json,shutil,sys
import psutil
root=Path.cwd();expected=sys.argv[1]
digest=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
source=root/'dist/xr-demo/LLM-PDA-XR-Demo.exe'
target=Path('D:/ov/XR Demo/LLM-PDA-XR-Demo.exe')
receipt=json.loads((source.parent/'build-receipt.json').read_text(encoding='utf-8'))
assert len(expected)==64 and digest(source)==receipt['exe_sha256']==expected
assert digest(target)=='9b8cf26b287e54d1d48432f46c0934f0587fe369f51f5a64236e8be810b7685b'
for entry in receipt['bundled_launcher_sources']+receipt['external_sources']:
    assert digest(root/entry['path'])==entry['sha256'],entry['path']
for process in psutil.process_iter(['name']):
    assert (process.info['name'] or '').casefold() not in {'kit.exe','llm-pda-xr-demo.exe'},'Close owned demo normally before installation'
private=Path('C:/Users/Dhru/AppData/Local/Packages/OpenAI.Codex_2p2nqsd0c76g0/LocalCache/Local/LLMPDA/XR-Task8')
lease=private/'runs/launcher.lease.json'
assert json.loads(lease.read_text(encoding='utf-8'))==dict(launcher_pid=28052,run_id='85709d7d0a95b6f856b248afdabe2fa2')
lease_before=lease.read_bytes()
profiles=[private/'launcher.profile.json',target.parent/'LLMPDA-XR-Demo.profile.json']
profile_before={p:p.read_bytes() for p in profiles}
assert all(json.loads(raw)['network_mode']=='windows_mobile_hotspot' for raw in profile_before.values())
preserved=target.with_name('LLM-PDA-XR-Demo.task35-r2-preserved.exe')
assert not preserved.exists();shutil.copy2(target,preserved)
assert digest(preserved)==digest(target)
temporary=target.with_suffix('.task35-repair1.tmp')
assert not temporary.exists();shutil.copy2(source,temporary)
assert digest(temporary)==expected;temporary.replace(target)
assert lease.read_bytes()==lease_before and all(p.read_bytes()==raw for p,raw in profile_before.items())
record=dict(installed_exe=str(target),sha256=digest(target),previous_exe_preserved=str(preserved),legacy_lease_untouched=True,private_profiles_unchanged=True,qa_pass=False)
out=Path(__file__).resolve().parent/'installed_candidate.json'
with out.open('x',encoding='utf-8') as stream:stream.write(json.dumps(record,indent=2)+'\n')
print(json.dumps(record))
