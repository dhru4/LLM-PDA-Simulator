"""Preparation-only proposal hashes/diffs; AST parse and read-only source checks."""
from pathlib import Path
from datetime import datetime, timezone
import ast
import difflib
import hashlib
import json

ROOT = Path('D:/ov/LLM-PDA-Simulator')
BASE = ROOT / 'docs/qa/evidence/TASK-0028/owner_override_3_20261003'
OUT = Path(__file__).resolve().parent
def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()
before = json.loads((BASE / 'source_before.json').read_text())
assert len(before) == 9
for row in before: assert sha(ROOT / row['path']) == row['sha256'], row['path']
design = BASE / 'research/moving-ego-anchor-proposal-r1.md'
assert sha(design) == '46f9c42a0b65b2e7a7d746a2522265c925eb662d6f6b5d46b2d0ad962407b2f8'
adapter = 'app_exts/llmpda.xr.meta_simulator/llmpda_xr_meta_simulator/extension.py'
proposed_adapter_sha = sha(OUT / 'files' / adapter)
migration = 'tests/test_kit1103_migration.py'
old_text = (ROOT / migration).read_text()
old_predicate = "        self.assertEqual(sha(meta_helpers.SOURCE), 'efd8e11834e93d19658be6a6b168ca483923af9e95a30b6bd492e8ec0dffdbc5')"
assert old_text.count(old_predicate) == 1
replacement = (
    "        # Owner additional cycle3: preserve the scale candidate and pin the moving ego anchor.\n"
    "        prior_anchor_adapter = ROOT / 'docs/qa/evidence/TASK-0028/owner_override_3_20261003/before_source/app_exts/llmpda.xr.meta_simulator/llmpda_xr_meta_simulator/extension.py'\n"
    "        self.assertEqual(sha(prior_anchor_adapter), 'efd8e11834e93d19658be6a6b168ca483923af9e95a30b6bd492e8ec0dffdbc5')\n"
    f"        self.assertEqual(sha(meta_helpers.SOURCE), '{proposed_adapter_sha}')")
(OUT / 'files' / migration).write_text(old_text.replace(old_predicate, replacement))
rows, deltas = [], []
for row in before[:4]:
    path = row['path']; proposed = OUT / 'files' / path
    if proposed.suffix == '.py': ast.parse(proposed.read_text(), filename=path)
    delta = ''.join(difflib.unified_diff((ROOT / path).read_text().splitlines(keepends=True),
        proposed.read_text().splitlines(keepends=True), fromfile='before/' + path, tofile='proposed/' + path))
    delta_path = OUT / (Path(path).name + '.diff')
    delta_path.write_text(delta); deltas.append(delta)
    rows.append({'path': path, 'proposal_path': str(proposed.relative_to(ROOT)).replace('\\', '/'),
                 'before_sha256': row['sha256'], 'proposal_sha256': sha(proposed),
                 'proposal_bytes': proposed.stat().st_size, 'diff_sha256': sha(delta_path)})
def methods(path):
    tree = ast.parse(Path(path).read_text())
    cls = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == 'MetaXRSimulatorTests')
    return {n.name: n for n in cls.body if isinstance(n, ast.FunctionDef) and n.name.startswith('test_')}
meta = 'tests/test_meta_xr_simulator.py'
old_methods, proposed_methods = methods(ROOT / meta), methods(OUT / 'files' / meta)
assert len(old_methods) == 14
new_names = set(proposed_methods) - set(old_methods)
assert new_names == {'test_moving_ego_anchor_retains_driver_camera_initial_view',
                     'test_moving_ego_anchor_rejects_invalid_role_or_hierarchy',
                     'test_late_stop_done_ignores_untracked_task_preserves_owned_failure'}
assert set(old_methods) <= set(proposed_methods)
changed_old = []
for name, node in old_methods.items():
    if ast.dump(node) != ast.dump(proposed_methods[name]): changed_old.append(name)
assert set(changed_old) == {'test_native_calibration_and_driver_isolation',
                           'test_initial_driver_view_precedes_output_readiness_once'}
for name in changed_old:
    old_source = ast.unparse(old_methods[name])
    expected = old_source.replace('[(h.driver_path, IDENTITY)]', '[(h.ego_path, IDENTITY)]')
    assert expected == ast.unparse(proposed_methods[name]), name
helper = ROOT / 'app_exts/llmpda.xr.streaming/llmpda_xr_streaming/driver_view.py'
assert sha(helper) == '421ae0d60077a9a31895831b52bc981df6c25e3364bf2947f3e6791942b5203d'
for row in before: assert sha(ROOT / row['path']) == row['sha256'], row['path']
(OUT / 'exact_four_file_delta.diff').write_text(''.join(deltas))
record = {'captured_utc': datetime.now(timezone.utc).isoformat(), 'status': 'PROPOSAL_READY_NOT_APPLIED',
          'design_sha256': sha(design), 'source_files': rows, 'all9_live_hashes_unchanged': True,
          'all14_existing_test_names_retained': True, 'only_existing_assertion_reconciliation': changed_old,
          'new_test_names': sorted(new_names), 'task2_helper_sha256': sha(helper),
          'ast_parse': 'PASS', 'tests': 'NOT_EXECUTED', 'build': 'NOT_EXECUTED',
          'native': 'NOT_EXECUTED', 'authority_owner': 'Root freezes exact proposed hashes before live application'}
(OUT / 'proposal_receipt.json').write_text(json.dumps(record, indent=2) + '\n')
print(json.dumps({'status': record['status'], 'source_files': rows, 'live_sources_unchanged': True}))
