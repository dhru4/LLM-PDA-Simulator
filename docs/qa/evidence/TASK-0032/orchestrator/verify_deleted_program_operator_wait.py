"""Verify closed-session evidence only; no tests, runtime, or image comparison."""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
E = ROOT / 'docs/qa/evidence/TASK-0032'
O = E / 'qa_cycle_18_deleted_program_reentry_v1'
H = E / 'qa_cycle_18/deleted_program_reentry_v1'

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))

pins = {
    'sealed_hashes.json': 'c7a8835c123ed8d58fc85cf10daa738e2178af63762c0cf167a8124e70fb850c',
    'report.md': '7057f186884a6bf37860898280a7e5000ba7361ca13015c0c0cb27fe9b7fa251',
    'verdict.json': '6aa4e485f138dce4861459cc18192000299e8844ef409f24d65b500072b5f65f',
    'phase_checkpoint_final.json': '24760d996eb09b5872b24407671c2754b06162f6daf07443e3b3da4fcdb632f8',
    'operator_wait_checkpoint.json': '732076baffe0f7c5956d012b10de0ebbca758057ded7353cc204300e0cf456e3',
}
for name, expected in pins.items():
    assert sha(O / name) == expected, name
assert len(read(O / 'sealed_hashes.json')) == 63
sealed_entries = 0
for seal in E.rglob('*sealed_hashes.json'):
    for name, expected in read(seal).items():
        target = ROOT / name if name.replace('\\', '/').startswith('docs/qa/evidence/') else seal.parent / name
        assert sha(target) == expected, str(target)
        sealed_entries += 1
assert sealed_entries == 4139, sealed_entries
source = E / 'implementation/repair_17/deleted_program_restore/checkpoint-after.json'
assert sha(source) == 'a0417150e0983d2f30ee21818a2bedec20ea23b06d2025a456045bf99f15b10e'
files = read(source)['files']
assert len(files) == 54
for name, facts in files.items():
    assert sha(ROOT / name) == facts['sha256'], name
assert sha(H / 'freeze.json') == '893fa7357d16dfe090bec185880bfa0a2a734f20972a339a74394e6f009b23e3'
helpers = read(H / 'freeze.json')['files']
assert len(helpers) == 42
for name, expected in helpers.items():
    assert sha(H / name) == expected, name
after = read(O / 'dependency_after.json')
before = read(O / 'dependency_before.json')
assert before['source'] == after['source']
assert before['static_pins'] == after['static_pins']
assert len(after['static_pins']) == 93
for name, expected in after['static_pins'].items():
    target = Path(name) if Path(name).is_absolute() else ROOT / name
    assert sha(target) == expected, name
assert after['profile']['raw_sha256'] == '8d342ff45abd28e418315706a67978abcfadd8689707a21255560f74955aa5f9'
assert all(not facts['present'] for facts in after['profile']['settings'].values())
verdict = read(O / 'verdict.json')
assert verdict['verdict'] == 'FAIL'
assert verdict['classification'] == 'NOT_EXECUTED_MANUAL_ENROLLMENT'
assert not verdict['product_defect_observed']
assert all(verdict[name] == 0 for name in ('connects', 'xr_entries', 'trials', 'commands'))
assert verdict['native_exit'] == verdict['parent_exit'] == 0
assert read(O / 'supervisor_cleanup.json')['passed']
assert not read(O / 'supervisor_cleanup.json')['errors']
assert read(O / 'credentials_cleanup.json')['all_absent']
assert read(O / 'credentials_cleanup.json')['persistent_TLS_untouched']
native = read(O / 'native_checks.json')
assert len(native) == 27 and all(item['passed'] for item in native)
quality = read(O / 'observer_quality.json')
assert quality['sample_count'] == quality['written_samples'] == 1954
assert not quality['failed'] and not quality['sample_overflow']
private = Path('C:/Users/Dhru/AppData/Local/LLMPDA/XR-Task7')
assert all(not (private / name).exists() for name in ('interface.json', 'control.json', 'enrollment-proof.txt'))
assert not (ROOT / 'logs/xr-task7-private-enrollment/enrollment-proof.txt').exists()
receipt = {
    'schema': 'task32_root_deleted_program_operator_wait_final',
    'date': '2026-10-11', 'status': 'BLOCKED', 'pins': pins,
    'verified': {'sealed_entries': sealed_entries, 'current_sealed': 63, 'prior_sealed': 4076,
                 'source_files': 54, 'static_pins': 93, 'helpers': 42,
                 'native_assertions': 27, 'samples': 1954, 'cleanup': 'PASS',
                 'credentials_absent': True, 'zero_participant_actions_trials_commands': True},
    'verdict': verdict, 'profile_after': after['profile'],
    'cycle': 17, 'increment': 0, 'full_task_pass': False, 'git_actions': False,
    'remaining': ['actual repaired ABORTED and COMPLETE XR re-entry',
                  'final stopped view-loss/input disposal', 'frozen final confidence reconciliation'],
    'next_step': 'Coordinated fresh bounded runtime admission and manual enrollment. Reuse eligible offline/prior evidence; no speculative edits, broad QA, lease extension, or automatic relaunch.',
}
destination = E / 'orchestrator/qa18_deleted_program_operator_wait_final_checkpoint.json'
assert not destination.exists()
destination.write_text(json.dumps(receipt, indent=2) + '\n', encoding='utf-8')
print(json.dumps({'path': str(destination), 'sha256': sha(destination), 'sealed_entries': sealed_entries}))
