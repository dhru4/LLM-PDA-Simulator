"""Complete authorized tests and preservation after a reported launcher admission blocker."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[7]
OUT = Path(__file__).resolve().parent
def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def read(path): return json.loads(Path(path).read_text())
test = ROOT / 'tests/test_kit1103_migration.py'
assert sha(test) == '45b460adec399d310fe66c78c9d29a168ecaeb09bff3f1a653545571f721e111'
command = [sys.executable, '-m', 'unittest', 'discover', '-s', 'tests', '-v']
with (OUT / 'full_units.log').open('w', encoding='utf-8') as log:
    result = subprocess.run(command, cwd=ROOT, stdout=log, stderr=subprocess.STDOUT)
old = ROOT / 'docs/qa/evidence/TASK-0028/implementation/kit1103_migration/phase_b3/source_checkpoint.json'
checkpoint = read(old)
unchanged = [p for p in checkpoint['source_files'] if p['path'] != 'tests/test_kit1103_migration.py']
assert len(unchanged) == 7
for p in unchanged: assert sha(ROOT / p['path']) == p['sha256'], p['path']
assert sha(ROOT / 'app_exts/llmpda.xr.meta_simulator/llmpda_xr_meta_simulator/extension.py') == checkpoint['adapter_unchanged_sha256']
protected = read(ROOT / 'docs/qa/evidence/TASK-0028/orchestrator/final_preservation_owner_block.json')
for p in protected['rows']: assert sha(ROOT / p['path']) == p['expected_sha256'], p['path']
prior = read(ROOT / 'docs/qa/evidence/TASK-0028/orchestrator/kit1103_owner_approval_20261003/prior_evidence_snapshot.json')['prior_evidence']
for p in prior: assert sha(p['path']) == p['sha256'], p['path']
snapshot = ROOT / 'docs/qa/evidence/TASK-0028/orchestrator/task2_preservation_entry.json'
assert sha(snapshot) == '8bb3302b851fdd2362ba0b4b4afa755eb740d868663179236d2a2e024dfd5a02'
for p in read(snapshot): assert sha(ROOT / p['path']) == p['sha256'], p['path']
junction = Path('D:/ov/kit-app-template-llmpda-1103/_profiles/task3-1103/data/Kit/llmpda.sim/0.1/exts/3/omni.kit.uiapp-0.0.0+00c488ae')
record = {'captured_utc': datetime.now(timezone.utc).isoformat(), 'changed_file': 'tests/test_kit1103_migration.py',
    'before_sha256': sha(OUT / 'before_test_kit1103_migration.py'), 'approved_after_sha256': sha(test),
    'approved_diff_sha256': '4e7f14d3bdac095d8455c1fb2b1158a7c659968608568b10badf8ea2243c266a',
    'independent_authority_sha256': '11ce7862a4b5dea808f3cea7df0957533304c6684d98b230db4fee180c08bc31',
    'prior_checkpoint_sha256': sha(old), 'other_seven_candidate_files_unchanged': unchanged,
    'adapter_unchanged_sha256': checkpoint['adapter_unchanged_sha256'],
    'migration_tests': {'exit_code': 1, 'log': 'migration_tests.log'},
    'full_units': {'argv': command, 'exit_code': result.returncode, 'log': 'full_units.log'},
    'reported_blocker': {'file': 'tools/launch_kit1103.py', 'line': 118,
        'fact': 'Unchanged recursive profile admission rejects the existing native registry-created package junction',
        'junction_path': str(junction), 'resolved_target': str(junction.resolve()),
        'windows_attributes': junction.lstat().st_file_attributes},
    'protected_rows_matched': len(protected['rows']), 'prior_task3_evidence_matched': len(prior),
    'task2_files_matched': len(read(snapshot)), 'ready_for_pre_qa': False,
    'native_acceptance': 'NOT_EXECUTED', 'rebuild_dryrun_repeat': 'NOT_REQUIRED: exact test-only change',
    'additional_repair_cycles': 0, 'production_changes': 0}
(OUT / 'implementation_receipt.json').write_text(json.dumps(record, indent=2) + '\n')
print(json.dumps({'full_unit_exit_code': result.returncode, 'ready_for_pre_qa': False,
                  'protected': len(protected['rows']), 'prior': len(prior), 'unchanged_other_files': 7}))
