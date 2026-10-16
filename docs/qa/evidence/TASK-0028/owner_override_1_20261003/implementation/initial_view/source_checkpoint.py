"""Read-only scope/preservation receipt for the approved initial-view correction."""
from pathlib import Path
from datetime import datetime, timezone
import ast
import hashlib
import json

ROOT = Path('D:/ov/LLM-PDA-Simulator')
OUT = Path(__file__).resolve().parent
AUTH = ROOT / 'docs/qa/evidence/TASK-0028/owner_override_1_20261003/orchestrator'
def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def read(path): return json.loads(Path(path).read_text())
assert sha(AUTH / 'initial_view_authority.json') == '3332bfbdcfc6bf0e796a286de73983b8888b5352dba77d7bf9eebd4a305664e4'
a = read(AUTH / 'initial_view_authority.json')
assert sha(ROOT / a['design_path']) == '0d8908bddb0945589d256821081df1c22a9fae32862faf098f3eef2659cc5ec1'
rows = []
for path, expected in a['scope_before_sha256'].items():
    before, after = AUTH / 'before_initial_view' / path, ROOT / path
    assert sha(before) == expected, path
    rows.append({'path': path, 'before_sha256': expected, 'sha256': sha(after), 'bytes': after.stat().st_size})
    if after.suffix == '.py': compile(after.read_text(), str(after), 'exec')
def functions(path):
    return {n.name: ast.dump(n, include_attributes=False) for n in ast.walk(ast.parse(Path(path).read_text()))
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))}
test = 'tests/test_meta_xr_simulator.py'
before, after = functions(AUTH / 'before_initial_view' / test), functions(ROOT / test)
old_names = {n for n in before if n.startswith('test_')}
assert len(old_names) == 9 and old_names <= set(after)
assert {n for n in after if n.startswith('test_')} - old_names == set(a['test_names'])
unchanged_test_methods = sorted(old_names - {'test_native_calibration_and_driver_isolation'})
for name in unchanged_test_methods: assert before[name] == after[name], name
adapter = 'app_exts/llmpda.xr.meta_simulator/llmpda_xr_meta_simulator/extension.py'
before_adapter, after_adapter = functions(AUTH / 'before_initial_view' / adapter), functions(ROOT / adapter)
approved_methods = {'get_status', 'on_startup', 'start_viewing', '_anchor', '_on_update', 'stop_viewing'}
unchanged_adapter_methods = sorted(set(before_adapter) - approved_methods)
for name in unchanged_adapter_methods: assert before_adapter[name] == after_adapter[name], name
old = read(ROOT / 'docs/qa/evidence/TASK-0028/implementation/kit1103_migration/profile_registry_correction/source_checkpoint.json')
unchanged = []
for row in old['source_files'] + old['unchanged_other_candidate_files']:
    if row['path'] in a['scope_before_sha256']: continue
    assert sha(ROOT / row['path']) == row['sha256'], row['path']
    unchanged.append({'path': row['path'], 'sha256': row['sha256']})
assert len(unchanged) == 6
helper = ROOT / 'app_exts/llmpda.xr.streaming/llmpda_xr_streaming/driver_view.py'
assert sha(helper) == '421ae0d60077a9a31895831b52bc981df6c25e3364bf2947f3e6791942b5203d'
protected = read(ROOT / 'docs/qa/evidence/TASK-0028/orchestrator/final_preservation_owner_block.json')['rows']
for row in protected: assert sha(ROOT / row['path']) == row['expected_sha256'], row['path']
prior = read(ROOT / 'docs/qa/evidence/TASK-0028/orchestrator/kit1103_owner_approval_20261003/prior_evidence_snapshot.json')['prior_evidence']
for row in prior: assert sha(row['path']) == row['sha256'], row['path']
task2 = ROOT / 'docs/qa/evidence/TASK-0028/orchestrator/task2_preservation_entry.json'
assert sha(task2) == '8bb3302b851fdd2362ba0b4b4afa755eb740d868663179236d2a2e024dfd5a02'
for row in read(task2): assert sha(ROOT / row['path']) == row['sha256'], row['path']
legacy = read(ROOT / 'docs/qa/evidence/TASK-0028/implementation/kit1103_migration/phase_a2/preservation_before.json')['old_rows']
for row in legacy: assert sha(row['path']) == row['sha256'], row['path']
record = {'captured_utc': datetime.now(timezone.utc).isoformat(), 'source_files': rows,
          'unchanged_other_candidate_files': unchanged,
          'unchanged_original_test_methods': unchanged_test_methods,
          'only_reconciled_existing_test': 'test_native_calibration_and_driver_isolation',
          'only_new_test_methods': a['test_names'], 'unchanged_adapter_methods': unchanged_adapter_methods,
          'task2_helper_sha256': sha(helper), 'protected_rows_matched': len(protected),
          'task2_files_matched': len(read(task2)), 'prior_task3_evidence_matched': len(prior),
          'old_critical_files_matched': len(legacy), 'native_acceptance': 'NOT_EXECUTED',
          'owner_extra_cycle': '1/1', 'historical_automatic_cycles': '3/3 unchanged'}
(OUT / 'source_checkpoint.json').write_text(json.dumps(record, indent=2) + '\n')
print(json.dumps({'source_files': len(rows), 'unchanged_other_candidates': len(unchanged),
                  'original_tests': len(old_names), 'protected_rows': len(protected)}))
