"""Bounded read-only source/preservation checkpoint; no simulator launch."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import subprocess
import tomllib

ROOT = Path(__file__).resolve().parents[7]
OUT = Path(__file__).resolve().parent
A2 = OUT.parent / 'phase_a2'

def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def read(path):
    return json.loads(Path(path).read_text())

def git(root, *args):
    return subprocess.run(['git', '-C', str(root), *args], check=True, capture_output=True, text=True).stdout.strip()

authority_path = ROOT / 'docs/qa/evidence/TASK-0028/orchestrator/kit1103_owner_approval_20261003/migration_authority.json'
assert sha(authority_path) == '8afe1ad9f3dab771bb0277db3e9596575f3ef82b0803ccda0234deff84c78d5d'
authority = read(authority_path)
files = authority['added_files'] + authority['modified_files']
rows = []
for name in files:
    path = ROOT / name
    if path.suffix == '.py': compile(path.read_text(), str(path), 'exec')
    elif path.suffix == '.kit': tomllib.loads(path.read_text())
    elif path.suffix == '.json': read(path)
    rows.append({'path': name, 'sha256': sha(path), 'bytes': path.stat().st_size})

protected = read(ROOT / 'docs/qa/evidence/TASK-0028/orchestrator/final_preservation_owner_block.json')
for row in protected['rows']:
    assert sha(ROOT / row['path']) == row['expected_sha256'], row['path']
unchanged_candidate = []
modified_candidate = []
for row in protected['candidate']:
    actual = sha(ROOT / row['path'])
    item = {'path': row['path'], 'entry_sha256': row['expected_sha256'], 'final_sha256': actual}
    if row['path'] in authority['modified_files']:
        modified_candidate.append(item)
    else:
        assert actual == row['expected_sha256'], row['path']
        unchanged_candidate.append(item)
assert len(unchanged_candidate) == 2 and len(modified_candidate) == 4

prior_path = ROOT / authority['prior_evidence_snapshot_path']
assert sha(prior_path) == 'c0b7b9af24212ab9b628b7c9cc53496523c8f44ee1f7bc979214041a54ab75fb'
prior = read(prior_path)['prior_evidence']
assert len(prior) == 230
for row in prior: assert sha(row['path']) == row['sha256'], row['path']
snapshot = ROOT / 'docs/qa/evidence/TASK-0028/orchestrator/task2_preservation_entry.json'
assert sha(snapshot) == '8bb3302b851fdd2362ba0b4b4afa755eb740d868663179236d2a2e024dfd5a02'
task2 = read(snapshot)
assert len(task2) == 896
for row in task2: assert sha(ROOT / row['path']) == row['sha256'], row['path']

old = read(A2 / 'preservation_before.json')
for row in old['old_rows']: assert sha(row['path']) == row['sha256'], row['path']
old_root = Path(old['old_checkout'])
assert git(old_root, 'rev-parse', 'HEAD') == old['old_head']
assert git(old_root, 'status', '--short') == old['old_status']
assert str((old_root / '_build/windows-x86_64/release/kit').resolve()) == old['old_runtime_target']
links = [{'path': str(p), 'target': str(p.readlink())}
         for p in (old_root / '_build').rglob('*') if p.is_symlink()]
assert links == old['old_links']

receipt = read(ROOT / 'apps/kit1103/application_provenance.json')
for row in receipt['meta_files']: assert sha(row['path']) == row['sha256']
assert sha(ROOT / authority['resolution_receipt_path']) == '8067267038a8a992d3839a1ed63e6a4a06f7447aeed8f11a9770a3db5b40eef0'
record = {'captured_utc': datetime.now(timezone.utc).isoformat(),
          'branch': git(ROOT, 'branch', '--show-current'), 'head': git(ROOT, 'rev-parse', 'HEAD'),
          'source_files': rows, 'python_syntax_files': 5, 'toml_files': 2, 'json_files': 1,
          'protected_rows_matched': len(protected['rows']), 'task2_files_matched': len(task2),
          'prior_task3_evidence_matched': len(prior), 'unchanged_candidate': unchanged_candidate,
          'approved_modified_candidate': modified_candidate, 'old_critical_files_matched': len(old['old_rows']),
          'old_recorded_links_matched': len(links), 'old_head_status_target_unchanged': True,
          'old_hash_scope': old['old_hash_scope'], 'meta_file_hashes_matched': len(receipt['meta_files']),
          'final_provenance_sha256': sha(ROOT / 'apps/kit1103/application_provenance.json'),
          'resolution_receipt_unchanged': True, 'native_acceptance': 'NOT_EXECUTED', 'mismatches': []}
(OUT / 'source_checkpoint.json').write_text(json.dumps(record, indent=2) + '\n')
print(json.dumps({key: record[key] for key in ('protected_rows_matched', 'task2_files_matched',
    'prior_task3_evidence_matched', 'old_critical_files_matched', 'old_recorded_links_matched', 'mismatches')}))
