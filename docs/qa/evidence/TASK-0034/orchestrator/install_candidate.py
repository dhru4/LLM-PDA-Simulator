"""Install hash-admitted candidate and explicit LAN profile; no launch or trust changes."""
from pathlib import Path
import hashlib
import json
import shutil
import sys
sys.path.insert(0, str(Path.cwd() / 'tools'))
from xr_demo_runtime import physical_path, private_acl, load_profile

root = Path.cwd()
private = Path('C:/Users/Dhru/AppData/Local/Packages/OpenAI.Codex_2p2nqsd0c76g0/LocalCache/Local/LLMPDA/XR-Task8')
target = Path('D:/ov/XR Demo/LLM-PDA-XR-Demo.exe')
source = root / 'dist/xr-demo/LLM-PDA-XR-Demo.exe'
receipt = json.loads((source.parent / 'build-receipt.json').read_text(encoding='utf-8'))
digest = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
expected = sys.argv[1]
assert len(expected) == 64 and receipt['exe_sha256'] == expected and digest(source) == expected
assert digest(target) == '148f840cffd7929962c192c3d71c19253328e5ae25a25b21af9c2c659adb98cb'
for entry in receipt['bundled_launcher_sources'] + receipt['external_sources']:
    assert digest(root / entry['path']) == entry['sha256'], entry['path']
tool = private.parent / 'XR-Task7/mkcert-v1.4.4-windows-amd64.exe'
assert digest(tool) == 'd2660b50a9ed59eada480750561c96abc2ed4c9a38c6a24d93e30e0977631398'
profiles = [private / 'launcher.profile.json', target.parent / 'LLMPDA-XR-Demo.profile.json']
updates = []
for profile in profiles:
    physical_path(profile, root)
    private_acl(profile)
    value = load_profile(profile)
    assert value['schema'] == 'llmpda_xr_demo_launcher_v1'
    before = digest(profile)
    backup = profile.with_name(profile.name + '.task34-before.json')
    with backup.open('xb') as stream:
        stream.write(profile.read_bytes())
    private_acl(backup)
    value.update(schema='llmpda_xr_demo_launcher_v2', network_mode='dynamic_lan_ipv4', mkcert_executable=str(tool))
    staged = profile.with_name(profile.name + '.task34-candidate.json')
    with staged.open('x', encoding='utf-8') as stream:
        stream.write(json.dumps(value, indent=2) + '\n')
    assert load_profile(staged) == value
    updates.append((profile, staged, before, backup))
old = target.with_name('LLM-PDA-XR-Demo.task33-preserved.exe')
assert not old.exists()
shutil.copy2(target, old)
assert digest(old) == digest(target)
temporary = target.with_suffix('.task34-candidate.tmp')
assert not temporary.exists()
shutil.copy2(source, temporary)
assert digest(temporary) == expected
temporary.replace(target)
facts = []
for profile, staged, before, backup in updates:
    staged.replace(profile)
    private_acl(profile)
    facts.append(dict(path=str(profile), before_sha256=before, after_sha256=digest(profile), backup=str(backup)))
out = root / 'docs/qa/evidence/TASK-0034/orchestrator/installed_candidate.json'
with out.open('x', encoding='utf-8') as stream:
    stream.write(json.dumps(dict(installed_exe=str(target), sha256=expected, previous_exe_preserved=str(old), profiles=facts, qa_pass=False, trust_changed=False), indent=2) + '\n')
print(json.dumps(dict(installed_exe=str(target), sha256=digest(target), profiles_migrated=len(facts), trust_changed=False)))
