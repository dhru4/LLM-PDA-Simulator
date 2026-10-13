"""Read-only artifact verification; no runtime or test replay."""
import hashlib
import importlib.util
import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[5]
E = ROOT / 'docs/qa/evidence/TASK-0032'
OUT = E / 'qa_cycle_18_remaining_nonreconnect_v1'

def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8-sig'))

expected = {
    'sealed_hashes.json': 'a9c3a0e83d4767c76b3d6f767055ea78d7f99192585a2cdf9ce3c04b76528947',
    'report.md': 'f9b899942def2503aa7ebc1e2ecbd2af717b9468b255e9db238e30274eec5be5',
    'verdict.json': 'ac606374cff01961fdc1c348d3f41af97039d9fc2a876d2a83bf42b2ad954b74',
    'phase_checkpoint.json': '0fd9ba7836691da98328f976f2ddebcd7ad4fe5b66115e5aa72047ab49fee76e',
    'meta_native_remaining_inventory.json': '9389fc07f1a74f155834d5a514a0f51944a9c1e77c036079b8c790b64300f3d9',
}
for p, h in expected.items():
    assert sha(OUT / p) == h, p
sealed = read(OUT / 'sealed_hashes.json')
assert len(sealed) == 78
for p, h in sealed.items():
    assert sha(OUT / p) == h, p
inventory = read(OUT / 'meta_native_remaining_inventory.json')
for p, h in inventory['references'].items():
    assert sha(ROOT / p) == h, p
assert inventory['additional_unexecuted_required_Meta_native_tests'] == []
before = read(OUT / 'dependency_before.json')
after = read(OUT / 'dependency_after.json')
assert before['source'] == after['source'] and after['source']['count'] == 54
assert not after['source']['mismatches']
for p, h in after['source']['sha256'].items():
    assert sha(ROOT / p) == h, p
assert before['static_pins'] == after['static_pins'] and len(after['static_pins']) == 86
for p, h in after['static_pins'].items():
    path = Path(p)
    assert sha(path if path.is_absolute() else ROOT / path) == h, p
assert before['profile']['settings'] == after['profile']['settings']
profile = Path('D:/ov/kit-app-template-llmpda-1103/_profiles/task3-1103/data/Kit/llmpda.sim.xr/0.1/user.config.json')
assert sha(profile) == after['profile']['raw_sha256'] == '712ef701b5c64968c6a3f4dd400a5875b8ebc63b5a8eb9462702cde307583f77'
assert sha(profile.parents[2] / 'llmpda.sim/0.1/user.config.json') == '7673c04d7f7eaadd8e288c749868dd2f600a69da30fe8bb77a122d71bb643cac'
history = 0
for seal in E.rglob('*sealed_hashes.json'):
    if seal.parent == OUT:
        continue
    for p, h in read(seal).items():
        path = ROOT / p if p.replace('\\', '/').startswith('docs/qa/evidence/') else seal.parent / p
        assert sha(path) == h, str(path)
        history += 1
assert history == 3892
spec = importlib.util.spec_from_file_location('root_meta_stop_sources', E / 'qa_cycle_17/source_expectations_v17.py')
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
protected = module.preservation()
assert not protected['failures']
verdict = read(OUT / 'verdict.json')
assert verdict['verdict'] == 'FAIL' and not verdict['full_task_pass'] and not verdict['new_product_failure']
assert verdict['loss'] == 'NOT_EXECUTED_OWNER_REDIRECT' and verdict['regular_cycle'] == 17
assert read(OUT / 'exit.json') == {'code': 0, 'natural': True}
assert read(OUT / 'supervisor_cleanup.json')['passed']
assert read(OUT / 'credentials_cleanup.json')['all_absent']
assert not read(OUT / 'listeners_after.json')
assert not (ROOT / 'logs/xr-task7-private-enrollment/enrollment-proof.txt').exists()
assert not (OUT / 'action_2.json').exists()
checks = read(OUT / 'native_checks.json')
assert len(checks) == 31 and all(c['passed'] for c in checks)
receipt = {
    'status': 'HUMAN_REVIEW_REQUIRED', 'full_task_pass': False,
    'regular_cycle': 17, 'increment': 0,
    'owner_scope': 'Remaining installed Meta OpenXR Simulator obligations only; browser continuation stopped',
    'current_sealed_verified': 78, 'prior_sealed_verified': history,
    'source_files_verified': 54, 'static_pins_verified': 86,
    'meta_references_verified': len(inventory['references']), 'protected': protected,
    'remaining_defined_Meta_native_tests': [],
    'preserved_Meta_uncertainty': inventory['preserved_uncertainty'],
    'remaining_outside_Meta': inventory['remaining_task7_outside_Meta'],
    'loss_executed': False, 'new_product_failure': False,
    'native_checks': 31, 'native_natural_exit': 0, 'owned_cleanup_passed': True,
    'profile_after': sha(profile), 'safe_settings_unchanged': True,
    'other_profile_drift': 'UNKNOWN',
    'production_edits': False, 'new_runtime_or_research': False, 'git_actions': False,
    'expected_hashes': expected,
}
dest = E / 'orchestrator/qa18_meta_scope_final_checkpoint_20261011.json'
assert not dest.exists()
dest.write_text(json.dumps(receipt, indent=2) + '\n', encoding='utf-8')
print(json.dumps({'verified': True, 'receipt': str(dest), 'sha256': sha(dest), 'sealed': 78, 'prior': history}))
