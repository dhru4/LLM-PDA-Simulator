"""Install admitted hotspot candidate; preserve prior EXE and private profile bytes."""
from pathlib import Path
import hashlib
import json
import shutil
import sys
sys.path.insert(0,str(Path.cwd()/'tools'))
from xr_demo_runtime import physical_path,private_acl,load_profile

root=Path.cwd()
private=Path('C:/Users/Dhru/AppData/Local/Packages/OpenAI.Codex_2p2nqsd0c76g0/LocalCache/Local/LLMPDA/XR-Task8')
target=Path('D:/ov/XR Demo/LLM-PDA-XR-Demo.exe')
source=root/'dist/xr-demo/LLM-PDA-XR-Demo.exe'
digest=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
expected=sys.argv[1]
receipt=json.loads((source.parent/'build-receipt.json').read_text(encoding='utf-8'))
assert len(expected)==64 and receipt['exe_sha256']==expected and digest(source)==expected
assert digest(target)=='b57a2cf4dfb8f202c2f72be85ef245cd9c427dc5bbf52451b3d430b021dadf63'
for entry in receipt['bundled_launcher_sources']+receipt['external_sources']:
    assert digest(root/entry['path'])==entry['sha256'],entry['path']
updates=[]
for profile in [private/'launcher.profile.json',target.parent/'LLMPDA-XR-Demo.profile.json']:
    physical_path(profile,root);private_acl(profile)
    value=load_profile(profile)
    assert value['schema']=='llmpda_xr_demo_launcher_v2' and value['network_mode']=='dynamic_lan_ipv4'
    before=digest(profile)
    backup=profile.with_name(profile.name+'.task35-before-hotspot.json')
    with backup.open('xb') as stream:stream.write(profile.read_bytes())
    private_acl(backup)
    value['network_mode']='windows_mobile_hotspot'
    staged=profile.with_name(profile.name+'.task35-hotspot-candidate.json')
    with staged.open('x',encoding='utf-8') as stream:stream.write(json.dumps(value,indent=2)+'\n')
    assert load_profile(staged)==value
    updates.append((profile,staged,before,backup))
old=target.with_name('LLM-PDA-XR-Demo.task34-preserved.exe')
assert not old.exists()
shutil.copy2(target,old)
assert digest(old)==digest(target)
temporary=target.with_suffix('.task35-hotspot-candidate.tmp')
assert not temporary.exists()
shutil.copy2(source,temporary)
assert digest(temporary)==expected
temporary.replace(target)
facts=[]
for profile,staged,before,backup in updates:
    staged.replace(profile);private_acl(profile)
    facts.append(dict(path=str(profile),before_sha256=before,after_sha256=digest(profile),backup=str(backup)))
out=root/'docs/qa/evidence/TASK-0035/orchestrator/hotspot/installed_candidate.json'
with out.open('x',encoding='utf-8') as stream:
    stream.write(json.dumps(dict(installed_exe=str(target),sha256=expected,previous_exe_preserved=str(old),profiles=facts,qa_pass=False,trust_changed=False,hotspot_settings_changed=False),indent=2)+'\n')
print(json.dumps(dict(installed_exe=str(target),sha256=digest(target),profile_mode='windows_mobile_hotspot',trust_changed=False)))
