"""Exact four-file scope and approved metadata-guard preservation; read-only receipt."""
from pathlib import Path
from datetime import datetime, timezone
import ast
import hashlib
import importlib.util
import json

ROOT = Path(__file__).resolve().parents[7]
OUT = Path(__file__).resolve().parent
def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def read(path): return json.loads(Path(path).read_text())
authority = ROOT / 'docs/qa/evidence/TASK-0028/orchestrator/repair3_runtime_correction_20261003/profile_admission_authority.json'
assert sha(authority) == 'c565b3048f06b9a355129b53d4f14ca7fdbed72dbc20078971a0f255dff5bd57'
a = read(authority)
current_test = ROOT / 'tests/test_kit1103_migration.py'
before_test = OUT / 'before_test_kit1103_migration.py'
assert sha(before_test) == '45b460adec399d310fe66c78c9d29a168ecaeb09bff3f1a653545571f721e111'
before_ast, after_ast = ast.parse(before_test.read_text()), ast.parse(current_test.read_text())
def functions(tree):
    return {n.name: ast.dump(n, include_attributes=False) for n in ast.walk(tree) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))}
before_funcs, after_funcs = functions(before_ast), functions(after_ast)
exact_metadata_sections = ['_generated_uiapp_preserved', 'test_meta_and_old_baseline_preservation',
                           'test_shared_uiapp_generated_metadata_exact_variants_fail_closed']
for name in exact_metadata_sections: assert before_funcs[name] == after_funcs[name], name
def constants(tree):
    return {n.targets[0].id: ast.dump(n.value) for n in tree.body if isinstance(n, ast.Assign)
            and isinstance(n.targets[0], ast.Name) and n.targets[0].id.startswith('UIAPP_GENERATED_')}
assert constants(before_ast) == constants(after_ast)
assert {n for n in before_funcs if n.startswith('test_')} <= set(after_funcs)
assert set(n for n in after_funcs if n.startswith('test_')) - set(before_funcs) == set(a['test_names'])
old = read(OUT.parent / 'phase_b3/source_checkpoint.json')
rows, unchanged = [], []
for entry in old['source_files']:
    p = ROOT / entry['path']
    if entry['path'] in a['scope']:
        previous = sha(before_test) if entry['path'] == 'tests/test_kit1103_migration.py' else entry['sha256']
        rows.append({'path': entry['path'], 'before_sha256': previous, 'sha256': sha(p), 'bytes': p.stat().st_size})
        if p.suffix == '.py': compile(p.read_text(), str(p), 'exec')
    else:
        assert sha(p) == entry['sha256'], entry['path']; unchanged.append(entry)
assert len(rows) == 4 and len(unchanged) == 4
assert sha(ROOT / 'apps/kit1103/application_provenance.json') == '2ff26dbe769d44e7c04fcac47ad6dcd42b4cf3a5a3de8847b9f7dbf969e46151'
old_provenance = read(OUT / 'before_application_provenance.json')
assert sha(OUT / 'before_application_provenance.json') == 'd72b249c243179a78d0d0740e3b480f96cab7a8aaf1345392b6cf05bb358c1a4'
provenance = read(ROOT / 'apps/kit1103/application_provenance.json')
policy = provenance.pop('profile_registry_packages')
assert policy == [a['supplemental_package_policy']] and provenance == old_provenance
adapter = ROOT / 'app_exts/llmpda.xr.meta_simulator/llmpda_xr_meta_simulator/extension.py'
assert sha(adapter) == old['adapter_unchanged_sha256']
protected = read(ROOT / 'docs/qa/evidence/TASK-0028/orchestrator/final_preservation_owner_block.json')
for p in protected['rows']: assert sha(ROOT / p['path']) == p['expected_sha256'], p['path']
prior = read(ROOT / 'docs/qa/evidence/TASK-0028/orchestrator/kit1103_owner_approval_20261003/prior_evidence_snapshot.json')['prior_evidence']
for p in prior: assert sha(p['path']) == p['sha256'], p['path']
snapshot = ROOT / 'docs/qa/evidence/TASK-0028/orchestrator/task2_preservation_entry.json'
assert sha(snapshot) == '8bb3302b851fdd2362ba0b4b4afa755eb740d868663179236d2a2e024dfd5a02'
for p in read(snapshot): assert sha(ROOT / p['path']) == p['sha256'], p['path']
legacy = read(OUT.parent / 'phase_a2/preservation_before.json')
for p in legacy['old_rows']: assert sha(p['path']) == p['sha256'], p['path']
spec = importlib.util.spec_from_file_location('_profile_admission_checkpoint', ROOT / 'tools/launch_kit1103.py')
launcher = importlib.util.module_from_spec(spec); spec.loader.exec_module(launcher)
facts = launcher.inspect_profile()
assert facts == launcher.inspect_profile()  # Repeat actual owned-profile read-only admission.
assert (launcher.PORTABLE_ROOT / launcher.PROFILE_MARKER).read_bytes() == launcher.PROFILE_MARKER_BYTES
profile_rows = read(OUT.parent / 'phase_a3/before.json')['profiles']
shared = []
for p in profile_rows:
    path = Path(p['path']); assert path.exists() == p['exists'], p['path']
    actual = sha(path) if p['sha256'] else None
    raw_match = actual == p['sha256']
    scoped = raw_match
    if not scoped:
        assert path.absolute().as_posix() == 'C:/Users/Dhru/AppData/Local/ov/data/Kit/llmpda.sim/0.1/exts/3/omni.kit.uiapp-0.0.0+00c488ae/config/extension.gen.toml'
        assert p['sha256'] == '1698ffa59ce3e89cef447b29d43fe6ecc1fdcd62e1f57c80e5fa8cfbf6f65618'
        assert path.resolve().as_posix() == policy[0]['canonical_target'] + '/config/extension.gen.toml'
        assert actual == '49d0c63ec1f2e30a4a39f2a2fde3f4263c56e1ae8610f3f4248c826acbeaff2f'
        assert path.parent.parent.lstat().st_file_attributes & 0x400
        scoped = True
    shared.append({'path': p['path'], 'expected_raw_sha256': p['sha256'], 'actual_raw_sha256': actual,
                   'raw_matches': raw_match, 'approved_scope_valid': scoped})
record = {'captured_utc': datetime.now(timezone.utc).isoformat(), 'source_files': rows,
    'unchanged_other_candidate_files': unchanged, 'adapter_unchanged_sha256': sha(adapter),
    'owner_approved_metadata_sections_exact': exact_metadata_sections, 'metadata_constants_exact': True,
    'all_original_test_names_retained': True, 'only_two_authorized_new_tests': a['test_names'],
    'exact_supplemental_provenance_delta': True, 'original214graph_4959kernel_unchanged': True,
    'protected_rows_matched': len(protected['rows']), 'task2_files_matched': len(read(snapshot)),
    'prior_task3_evidence_matched': len(prior), 'old_critical_files_matched': len(legacy['old_rows']),
    'profile_marker_unchanged': True, 'repeat_profile_admission': facts, 'shared_profile_rows': shared,
    'raw_shared_mismatch_preserved': [p for p in shared if not p['raw_matches']],
    'native_acceptance': 'NOT_EXECUTED', 'additional_repair_cycles': 0}
(OUT / 'source_checkpoint.json').write_text(json.dumps(record, indent=2) + '\n')
print(json.dumps({'changed': len(rows), 'unchanged_candidates': len(unchanged), 'protected': len(protected['rows']),
                  'metadata_sections_exact': True, 'repeat_admission': facts['mode']}))
