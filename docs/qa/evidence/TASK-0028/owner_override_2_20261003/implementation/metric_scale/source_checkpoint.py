"""Read-only exact scale delta and prior-source/evidence preservation receipt."""
from pathlib import Path
from datetime import datetime, timezone
import ast
import difflib
import hashlib
import json

ROOT = Path('D:/ov/LLM-PDA-Simulator')
BASE = ROOT / 'docs/qa/evidence/TASK-0028/owner_override_2_20261003'
OUT = Path(__file__).resolve().parent
def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def read(path): return json.loads(Path(path).read_text())
a = read(BASE / 'orchestrator/scale_authority.json')
assert sha(ROOT / a['design_path']) == '260f039ef1dc3a55f571d8b4cc2266e8240a760f9e4548d8b2c64007216546ba'
assert sha(ROOT / a['owner_authorization_path']) == 'c593e39b2a28e3d073bf0a0b852bf1a8b5a2f25f29a633a17bfcb5124035c5c7'
adapter = 'app_exts/llmpda.xr.meta_simulator/llmpda_xr_meta_simulator/extension.py'
migration = 'tests/test_kit1103_migration.py'
meta = 'tests/test_meta_xr_simulator.py'
before_adapter = (BASE / 'before_source' / adapter).read_bytes()
after_adapter = (ROOT / adapter).read_bytes()
assert before_adapter.count(b'"scale/relative": False') == 1
assert before_adapter.replace(b'"scale/relative": False', b'"scale/relative": True') == after_adapter
assert sha(ROOT / adapter) == sha(ROOT / a['adapter_proposal_path']) == 'efd8e11834e93d19658be6a6b168ca483923af9e95a30b6bd492e8ec0dffdbc5'
assert sha(ROOT / migration) == sha(ROOT / a['migration_test_proposal_path']) == '785251e3c74a5bbfe5d8ee16ad65d23d90ddbad515e7f85550e106be41acc262'
rows, unchanged, delta = [], [], []
for path in sorted((BASE / 'before_source').rglob('*')):
    if not path.is_file(): continue
    relative = path.relative_to(BASE / 'before_source').as_posix()
    current = ROOT / relative
    if relative in a['scope_before_sha256']:
        assert sha(path) == a['scope_before_sha256'][relative], relative
        rows.append({'path': relative, 'before_sha256': sha(path), 'sha256': sha(current), 'bytes': current.stat().st_size})
        delta.extend(difflib.unified_diff(path.read_text().splitlines(keepends=True),
            current.read_text().splitlines(keepends=True), fromfile='before/' + relative, tofile='after/' + relative))
        if current.suffix == '.py': compile(current.read_text(), str(current), 'exec')
    else:
        assert sha(path) == sha(current), relative
        unchanged.append({'path': relative, 'sha256': sha(current)})
assert len(rows) == 4 and len(unchanged) == 5
def functions(path):
    result = {}
    def visit(node, prefix=''):
        for child in ast.iter_child_nodes(node):
            if isinstance(child, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
                name = prefix + '.' + child.name if prefix else child.name
                if not isinstance(child, ast.ClassDef):
                    result[name] = ast.dump(child, include_attributes=False)
                visit(child, name)
            else:
                visit(child, prefix)
    visit(ast.parse(Path(path).read_text()))
    return result
old_meta, new_meta = functions(BASE / 'before_source' / meta), functions(ROOT / meta)
for name, body in old_meta.items(): assert new_meta[name] == body, name
assert set(new_meta) - set(old_meta) == {'MetaXRSimulatorTests.test_metric_stage_relative_scale_and_restoration',
                                      'MetaXRSimulatorTests.test_metric_stage_relative_scale_and_restoration.run'}
old_names = {n for n in old_meta if n.rsplit('.', 1)[-1].startswith('test_')}
assert len(old_names) == 13
assert {n for n in new_meta if n.rsplit('.', 1)[-1].startswith('test_')} - old_names == {'MetaXRSimulatorTests.test_metric_stage_relative_scale_and_restoration'}
old_migration, new_migration = functions(BASE / 'before_source' / migration), functions(ROOT / migration)
assert set(old_migration) == set(new_migration)
assert [n for n in old_migration if old_migration[n] != new_migration[n]] == ['Kit1103MigrationTests.test_meta_and_old_baseline_preservation']
prior = read(BASE / 'prior_task3_snapshot.json')
assert prior['count'] == len(prior['files']) == 1259
for row in prior['files']: assert sha(row['path']) == row['sha256'], row['path']
protected = read(ROOT / 'docs/qa/evidence/TASK-0028/orchestrator/final_preservation_owner_block.json')['rows']
for row in protected: assert sha(ROOT / row['path']) == row['expected_sha256'], row['path']
task2 = ROOT / 'docs/qa/evidence/TASK-0028/orchestrator/task2_preservation_entry.json'
assert sha(task2) == '8bb3302b851fdd2362ba0b4b4afa755eb740d868663179236d2a2e024dfd5a02'
for row in read(task2): assert sha(ROOT / row['path']) == row['sha256'], row['path']
legacy = read(ROOT / 'docs/qa/evidence/TASK-0028/implementation/kit1103_migration/phase_a2/preservation_before.json')['old_rows']
for row in legacy: assert sha(row['path']) == row['sha256'], row['path']
helper = ROOT / 'app_exts/llmpda.xr.streaming/llmpda_xr_streaming/driver_view.py'
assert sha(helper) == '421ae0d60077a9a31895831b52bc981df6c25e3364bf2947f3e6791942b5203d'
(OUT / 'exact_source_delta.diff').write_text(''.join(delta))
record = {'captured_utc': datetime.now(timezone.utc).isoformat(), 'source_files': rows,
          'unchanged_other_candidate_files': unchanged, 'exact_production_one_boolean_change': True,
          'exact_migration_proposed_copy': True, 'all13_original_meta_methods_exact': True,
          'all_meta_harness_functions_exact': True, 'only_new_test': 'test_metric_stage_relative_scale_and_restoration',
          'migration_metadata_guard_and_other_methods_exact': True, 'prior_task3_evidence_matched': len(prior['files']),
          'protected_rows_matched': len(protected), 'task2_files_matched': len(read(task2)),
          'old_critical_files_matched': len(legacy), 'task2_helper_sha256': sha(helper),
          'native_acceptance': 'NOT_EXECUTED', 'owner_additional_cycle': '2 ACTIVE; one cycle only',
          'historical_cycles': '3/3 TRIPPED; extra1 FAIL preserved', 'gate_owner': 'Orchestrator independent154'}
(OUT / 'source_checkpoint.json').write_text(json.dumps(record, indent=2) + '\n')
print(json.dumps({'changed': len(rows), 'prior_evidence': len(prior['files']), 'protected': len(protected)}))
