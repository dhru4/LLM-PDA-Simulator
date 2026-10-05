"""Exact live proposal/preservation checkpoint and unchanged reuse inputs only."""
from pathlib import Path
from datetime import datetime, timezone
import hashlib
import json
import zipfile

ROOT = Path('D:/ov/LLM-PDA-Simulator')
BASE = ROOT / 'docs/qa/evidence/TASK-0028/owner_override_4_20261004'
OUT = Path(__file__).resolve().parent
def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def read(path): return json.loads(Path(path).read_text())
auth = BASE / 'orchestrator/desktop_routing_authority.json'
assert sha(auth) == '9c4c0eaed230dbf81cc07d3b5bb9561d1a0468d495d836a79bbb49018f81adf2'
a = read(auth)
assert sha(ROOT / a['design_path']) == 'acc88f190c444a2491cd7d50b495bb003970ba3f7f0f38d81b8aa9656b9163d5'
rows, unchanged = [], []
for row in read(BASE / 'source_before.json'):
    current = ROOT / row['path']
    assert sha(BASE / 'before_source' / row['path']) == row['sha256'], row['path']
    if row['path'] in a['scope_approved_sha256']:
        assert sha(current) == a['scope_approved_sha256'][row['path']], row['path']
        assert current.read_bytes() == (ROOT / a['proposal_root'] / row['path']).read_bytes()
        rows.append({'path': row['path'], 'before_sha256': row['sha256'], 'sha256': sha(current), 'bytes': current.stat().st_size})
    else:
        assert sha(current) == row['sha256'], row['path']
        unchanged.append(row)
assert len(rows) == 3 and len(unchanged) == 6
prior = read(BASE / 'prior_task3_snapshot.json')
assert len(prior['files']) == prior['count'] == 2556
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
archive = ROOT / 'dist' / ('llm_pda.simulator-' + (ROOT / 'VERSION').read_text().strip() + '.zip')
assert sha(archive) == '584fc605a3ff8e77fe98e9bedef57fc2f8d98426f88c3eaa184377a6a4f281c4'
# Compare the current effective stage_tree inputs to the prior deterministic ZIP
# without executing the build, staging source files or changing the archive.
ext = ROOT / 'extension/llm_pda.simulator'
inputs = {}
for path in ext.rglob('*'):
    if not path.is_file(): continue
    relative = path.relative_to(ext)
    if '__pycache__' in relative.parts or path.suffix in ('.pyc', '.pyo') or relative.parts[0] in ('examples', 'conditions'): continue
    inputs[relative.as_posix()] = path
for folder, arc_root in (('scenarios', 'examples'), ('conditions', 'conditions')):
    for path in (ROOT / folder).rglob('*'):
        if path.is_file(): inputs[arc_root + '/' + path.relative_to(ROOT / folder).as_posix()] = path
inputs['scenes/highway_v4_interface.json'] = ROOT / 'scenes/highway_v4_interface.json'
with zipfile.ZipFile(archive) as zf:
    assert set(zf.namelist()) == set(inputs)
    for arc, path in inputs.items(): assert zf.read(arc) == path.read_bytes(), arc
provenance_path = ROOT / 'apps/kit1103/application_provenance.json'
assert sha(provenance_path) == '2ff26dbe769d44e7c04fcac47ad6dcd42b4cf3a5a3de8847b9f7dbf969e46151'
p = read(provenance_path)
prior_receipt = ROOT / 'docs/qa/evidence/TASK-0028/owner_override_2_20261003/implementation/metric_scale/checks_receipt.json'
previous = read(prior_receipt)
assert all(c['exit_code'] == 0 for c in previous['commands'])
assert previous['deterministic_zip_sha256'] == sha(archive)
record = {'captured_utc': datetime.now(timezone.utc).isoformat(), 'source_files': rows,
          'exact_frozen_proposal_application': True, 'unchanged_other_candidates': unchanged,
          'prior_task3_evidence_matched': len(prior['files']), 'protected_rows_matched': len(protected),
          'task2_files_matched': len(read(task2)), 'old_critical_files_matched': len(legacy),
          'task2_helper_sha256': sha(helper), 'baseline_zip_sha256': sha(archive),
          'effective_packaging_inputs_match_prior_zip': len(inputs),
          'runtime_app_provenance_sha256': sha(provenance_path),
          'unchanged_runtime_identity': {key: p[key] for key in ('runtime_root', 'kernel_target', 'kit_build', 'kit_hash', 'python_abi', 'kernel_archive_sha256')},
          'resolved_package_count': len(p['resolved_packages']),
          'runtime_byte_validation_this_revision': 'Affected migration module validates the unchanged pinned receipt; see targeted_migration_1.log',
          'prior_offline_checks_reference': str(prior_receipt.relative_to(ROOT)).replace('\\', '/'),
          'prior_offline_checks_reference_sha256': sha(prior_receipt),
          'reuse_authority': 'Root/independent QA evaluates reuse; Implementation supplies unchanged inputs only',
          'full_units_build_usd_dryruns_this_revision': 'NOT_REPLAYED per Root-approved delta validation',
          'native_acceptance': 'NOT_EXECUTED', 'owner_additional_cycle': '4 ACTIVE; original3/3 and additional1/2/3 FAIL preserved'}
(OUT / 'source_checkpoint.json').write_text(json.dumps(record, indent=2) + '\n')
print(json.dumps({'changed': len(rows), 'prior_evidence': len(prior['files']), 'packaging_inputs': len(inputs), 'protected': len(protected)}))
