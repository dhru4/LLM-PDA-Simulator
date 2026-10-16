"""Stage only a reviewed Task8 audit inventory, preserving every raw file byte."""
from pathlib import Path
import hashlib
import json
import subprocess
import sys

root = Path.cwd()
expected_exe = '992b2df5006919ea20db446e37595a1487ba2bfcf1286ffa0e343a60125fb447'
expected_parent = 'd7d791fe50f9b467a613b9a10db7fc0705ad678c'
git = lambda *args: subprocess.check_output(['git', *args])
assert git('branch', '--show-current').decode().strip() == 'codex/xr-task-08-demo-exe'
assert git('rev-parse', 'HEAD').decode().strip() == expected_parent
assert git('rev-parse', 'main').decode().strip() == 'ed505ed37ea917c95188d1f9576020e803150406'
# Root supplies the exact independent final QA receipt after inspecting its schema.
qa_path = Path(sys.argv[1]).resolve()
assert qa_path.is_relative_to(root / 'docs/qa/evidence/TASK-0035/qa_hotspot_repair2')
qa = json.loads(qa_path.read_text(encoding='utf-8'))
assert qa.get('verdict') == 'PASS'
assert qa.get('exe_sha256') == expected_exe
audit = json.loads((root / 'build/xr-demo/task35-commit-audit.json').read_text(encoding='utf-8'))
assert not audit['alerts']
inventory = {entry['path']: entry for entry in audit['inventory']}
before = set(filter(None, git('diff', '--cached', '--name-only', '-z').decode().split('\0')))
assert before <= set(inventory), sorted(before - set(inventory))
blobs = {}
for name, entry in inventory.items():
    path = (root / name).resolve()
    assert path.is_relative_to(root)
    raw = path.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == entry['sha256'], name
    blobs[name] = hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest()
pathspec = root / 'build/xr-demo/task35-stage-paths.nul'
pathspec.write_bytes(b'\0'.join(name.encode('utf-8') for name in sorted(inventory)) + b'\0')
subprocess.run(['git', 'add', '--force', '--pathspec-from-file=' + str(pathspec), '--pathspec-file-nul'], check=True)
# Reapply the approved -text attributes to previously staged Task33/34 files.
# Git may otherwise retain cached normalized blobs without re-reading raw bytes.
subprocess.run(['git', 'add', '--renormalize', '--force', '--pathspec-from-file=' + str(pathspec), '--pathspec-file-nul'], check=True)
after = set(filter(None, git('diff', '--cached', '--name-only', '-z').decode().split('\0')))
assert after == set(inventory), sorted(after ^ set(inventory))
indexed = {}
for raw_entry in git('ls-files', '--stage', '-z').split(b'\0'):
    if not raw_entry:
        continue
    metadata, raw_name = raw_entry.split(b'\t', 1)
    mode, oid, stage = metadata.decode().split()
    name = raw_name.decode('utf-8')
    if name in inventory:
        assert stage == '0'
        indexed[name] = oid
assert indexed == blobs, [name for name in blobs if indexed.get(name) != blobs[name]]
receipt = dict(staged_files=len(inventory), raw_bytes_verified=True,
    expected_parent=expected_parent, qa_receipt=str(qa_path), exe_sha256=expected_exe,
    unrelated_staged_paths=[], total_bytes=audit['total_bytes'])
(root / 'build/xr-demo/task35-staged-receipt.json').write_text(json.dumps(receipt, indent=2)+'\n', encoding='utf-8')
print(json.dumps(receipt))
