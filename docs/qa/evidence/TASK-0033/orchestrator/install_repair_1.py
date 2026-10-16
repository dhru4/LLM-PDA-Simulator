from pathlib import Path
import hashlib
import json
import shutil

root = Path.cwd()
target = Path('D:/ov/XR Demo/LLM-PDA-XR-Demo.exe')
source = root / 'dist/xr-demo/LLM-PDA-XR-Demo.exe'
digest = lambda path: hashlib.sha256(Path(path).read_bytes()).hexdigest()
expected = '5872a4b597bdbbe82e7f403b14746d2754de2d8230ec9412addafafdb2200cb4'
previous = 'a14e73a843fb4ac86e42b937d384b562a4e5b68b60c983fb6688ae26229fadd1'
assert not target.is_symlink() and target.resolve() == target.absolute()
assert digest(target) == previous
receipt = json.loads((root / 'dist/xr-demo/build-receipt.json').read_text())
assert receipt['exe_sha256'] == expected and digest(source) == expected
for entry in receipt['bundled_launcher_sources'] + receipt['external_sources']:
    assert digest(root / entry['path']) == entry['sha256'], entry['path']
temporary = target.with_suffix('.candidate.tmp')
assert not temporary.exists()
shutil.copy2(source, temporary)
assert digest(temporary) == expected
temporary.replace(target)
record = dict(installed_exe=str(target), sha256=expected,
              updated_only_task8_candidate=True, repair_cycle=1, qa_pass=False)
with (root / 'docs/qa/evidence/TASK-0033/orchestrator/installed_repair_1.json').open('x') as stream:
    stream.write(json.dumps(record, indent=2) + '\n')
print(json.dumps(record))
