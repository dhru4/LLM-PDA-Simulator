"""Exact reviewed fourth-file copy and unchanged production preservation."""
from pathlib import Path
from datetime import datetime, timezone
import ast
import difflib
import hashlib
import json

ROOT = Path('D:/ov/LLM-PDA-Simulator')
OUT = Path(__file__).resolve().parent
AUTH = ROOT / 'docs/qa/evidence/TASK-0028/owner_override_1_20261003/orchestrator'
def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def read(path): return json.loads(Path(path).read_text())
authority_path = AUTH / 'pin_reconciliation_authority.json'
assert sha(authority_path) == 'b205d88abc135dcbe0aa921ed85a71bd4c20631fee33ad16b1020ec2d43243e8'
a = read(authority_path)
before, after = OUT / 'before_test_kit1103_migration.py', ROOT / 'tests/test_kit1103_migration.py'
assert sha(before) == '32dc7c94ca04379f9ccd1a6992bce603e3e9297f0696c80e887ae3abdd3c7fcb'
assert sha(after) == sha(ROOT / a['proposal_path']) == 'a3c429e460eb6e76448547ce2d81ec7d6baae471d5a9ca550791306568a59fc7'
compile(after.read_text(), str(after), 'exec')
diff = ''.join(difflib.unified_diff(before.read_text().splitlines(keepends=True),
    after.read_text().splitlines(keepends=True), fromfile='before/tests/test_kit1103_migration.py',
    tofile='after/tests/test_kit1103_migration.py'))
(OUT / 'exact_delta.diff').write_text(diff)
def functions(path):
    return {n.name: ast.dump(n, include_attributes=False) for n in ast.walk(ast.parse(Path(path).read_text()))
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))}
before_functions, after_functions = functions(before), functions(after)
assert set(before_functions) == set(after_functions)
changed = [name for name in before_functions if before_functions[name] != after_functions[name]]
assert changed == ['test_meta_and_old_baseline_preservation']
old = read(OUT.parent / 'source_checkpoint.json')
for row in old['source_files']: assert sha(ROOT / row['path']) == row['sha256'], row['path']
unchanged = []
for row in old['unchanged_other_candidate_files']:
    if row['path'] == 'tests/test_kit1103_migration.py': continue
    assert sha(ROOT / row['path']) == row['sha256'], row['path']
    unchanged.append(row)
assert len(unchanged) == 5
protected = read(ROOT / 'docs/qa/evidence/TASK-0028/orchestrator/final_preservation_owner_block.json')['rows']
for row in protected: assert sha(ROOT / row['path']) == row['expected_sha256'], row['path']
prior = read(ROOT / 'docs/qa/evidence/TASK-0028/orchestrator/kit1103_owner_approval_20261003/prior_evidence_snapshot.json')['prior_evidence']
for row in prior: assert sha(row['path']) == row['sha256'], row['path']
task2 = ROOT / 'docs/qa/evidence/TASK-0028/orchestrator/task2_preservation_entry.json'
assert sha(task2) == '8bb3302b851fdd2362ba0b4b4afa755eb740d868663179236d2a2e024dfd5a02'
for row in read(task2): assert sha(ROOT / row['path']) == row['sha256'], row['path']
legacy = read(ROOT / 'docs/qa/evidence/TASK-0028/implementation/kit1103_migration/phase_a2/preservation_before.json')['old_rows']
for row in legacy: assert sha(row['path']) == row['sha256'], row['path']
rows = old['source_files'] + [{'path': 'tests/test_kit1103_migration.py', 'before_sha256': sha(before),
                             'sha256': sha(after), 'bytes': after.stat().st_size}]
record = {'captured_utc': datetime.now(timezone.utc).isoformat(), 'source_files': rows,
          'three_lifecycle_sources_frozen_unchanged': True, 'exact_proposed_copy': True,
          'unchanged_other_candidates': unchanged, 'only_changed_migration_method': changed,
          'all_migration_method_names_retained': True, 'metadata_helper_negative_guard_unchanged': True,
          'protected_rows_matched': len(protected), 'task2_files_matched': len(read(task2)),
          'prior_task3_evidence_matched': len(prior), 'old_critical_files_matched': len(legacy),
          'historical_failure_preserved': '../full_units.log', 'native_acceptance': 'NOT_EXECUTED',
          'owner_extra_cycle': '1/1', 'historical_automatic_cycles': '3/3 unchanged'}
(OUT / 'source_checkpoint.json').write_text(json.dumps(record, indent=2) + '\n')
print(json.dumps({'changed_files': len(rows), 'exact_proposed_copy': True, 'protected_rows': len(protected)}))
