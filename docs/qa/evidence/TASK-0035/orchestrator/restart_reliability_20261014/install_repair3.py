from pathlib import Path
import hashlib,json,shutil,sys
import psutil
root=Path.cwd();expected=sys.argv[1]
digest=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
source=root/'dist/xr-demo/LLM-PDA-XR-Demo.exe';target=Path('D:/ov/XR Demo/LLM-PDA-XR-Demo.exe')
receipt=json.loads((source.parent/'build-receipt.json').read_text())
assert len(expected)==64 and digest(source)==receipt['exe_sha256']==expected
assert digest(target)=='992b2df5006919ea20db446e37595a1487ba2bfcf1286ffa0e343a60125fb447'
for row in receipt['bundled_launcher_sources']+receipt['external_sources']:assert digest(root/row['path'])==row['sha256']
for process in psutil.process_iter(['name']):assert (process.info['name'] or '').casefold() not in {'kit.exe','llm-pda-xr-demo.exe'}
private=Path('C:/Users/Dhru/AppData/Local/Packages/OpenAI.Codex_2p2nqsd0c76g0/LocalCache/Local/LLMPDA/XR-Task8')
runs=private/'runs';assert not (runs/'launcher.lease.json').exists()
snapshot=lambda:{p.relative_to(runs).as_posix():hashlib.sha256(p.read_bytes()).digest() for p in runs.rglob('*') if p.is_file()}
before=snapshot();profiles=[private/'launcher.profile.json',target.parent/'LLMPDA-XR-Demo.profile.json'];profile_before={p:p.read_bytes() for p in profiles}
preserved=target.with_name('LLM-PDA-XR-Demo.task35-before-restart-repair3.exe');assert not preserved.exists()
shutil.copy2(target,preserved);assert digest(preserved)==digest(target)
temporary=target.with_suffix('.task35-restart-repair3.tmp');assert not temporary.exists()
shutil.copy2(source,temporary);assert digest(temporary)==expected;temporary.replace(target)
assert snapshot()==before and all(p.read_bytes()==raw for p,raw in profile_before.items())
record=dict(installed_exe=str(target),sha256=digest(target),previous_exe_preserved=str(preserved),retained_runs_archives_unchanged=True,private_profiles_unchanged=True,qa_pass=False)
with (Path(__file__).resolve().parent/'installed_repair3.json').open('x',encoding='utf8') as stream:stream.write(json.dumps(record,indent=2)+'\n')
print(json.dumps(record))
