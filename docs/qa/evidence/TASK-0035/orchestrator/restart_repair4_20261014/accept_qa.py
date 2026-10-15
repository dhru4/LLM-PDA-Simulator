"""Record root acceptance of frozen independent QA; no production/Git mutation."""
from pathlib import Path
import hashlib
import json

root = Path.cwd()
folder = root / 'docs/qa/evidence/TASK-0035/orchestrator/restart_repair4_20261014'
qa_path = root / 'docs/qa/evidence/TASK-0035/qa_restart_repair4_20261014/final_verdict.json'
qa_raw = qa_path.read_bytes()
qa = json.loads(qa_raw)
expected = '32406038a75a310a73383c3549871e63d38c7e3dfb28c55a63cee9d1d45cf7e4'
assert qa['verdict'] == 'PASS' and qa['exe_sha256'] == expected
assert qa['cumulative_repair_cycle'] == 4 and len(qa['cycles']) == 3
for index, (cycle, minimum) in enumerate(zip(qa['cycles'], [60, 240, 120]), 1):
    assert cycle['hold_seconds'] >= minimum
    assert cycle['generation'] == index and cycle['reason'] == 'operator_stop'
    assert cycle['owned_cleanup'] and cycle['trusted_TLS_six_assets']
assert len({cycle['same_window_id'] for cycle in qa['cycles']}) == 1
assert qa['preservation']['passed'] and qa['preservation']['protected_files'] == 15118
assert qa['old_private_run_archive_bytes_and_inventory_preserved']
assert qa['private_profiles_CA_key_templates_bytes_preserved']
assert qa['owned_process_listener_run_lease_cleanup']
assert not qa['credential_literal_scan']['matches']
assert hashlib.sha256(Path('D:/ov/XR Demo/LLM-PDA-XR-Demo.exe').read_bytes()).hexdigest() == expected
manifest = root / 'docs/tasks/active/TASK-0035-xr-task-08-quest-reachability.md'
before = manifest.read_bytes()
assert before.count(b'**Status:** QA_RUNNING') == 1
with (folder / 'manifest_before_qa_acceptance.md').open('xb') as stream:
    stream.write(before)
after = before.replace(b'**Status:** QA_RUNNING', b'**Status:** READY_FOR_USER', 1)
after = after.replace(b'Current approved scope and acceptance are sections28-31.',
                      b'Current approved scope and acceptance are sections35-38; sections28-31 remain historical.', 1)
addition = '''

## 38. Root acceptance of additional cycle4 QA and manual handoff

Independent QA PASS accepted for the exact installed 32406038a75a310a73383c3549871e63d38c7e3dfb28c55a63cee9d1d45cf7e4
candidate. See qa_restart_repair4_20261014/report.md and final_verdict.json.
All three actual same-window Start/connect/Stop sessions passed connected holds
60.110/240.016/120.219 seconds, with cleanup1.693/1.677/1.577 seconds. Every stop
was operator_stop for its own generation. Normal final Close passed; no owned
processes/listeners/run/lease remain. Current detected hotspot192.168.137.1/24,
trusted IP-SAN HTTPS/WSS and fresh authentication passed on every session.

Full655/focused138, four normal checks and116-obligation anchored Pre-QA passed.
15,118 protected files and private profiles/CA/key/retained run/archive bytes and
inventory remained intact. Prior failures and historical private-comparison caveat
remain preserved. Only the measured Windows open2/32 collision is accommodated;
strict validation, freshness, authentication, TLS, trial and media behavior remain.
Exact2versus32 in prior native failure remains unrecorded, not retrospectively known.

One expressly additional cumulative cycle4 is complete with PASS; no new repair
budget or future cycle is inferred. Root authorizes exact Task8 source/manifest/
evidence commit and push under the researcher's conditional instruction. Unrelated
dirty files stay unstaged. No merge/tag. READY_FOR_USER means manual acceptance
pending, not USER_ACCEPTED. Use orchestrator/restart_repair4_20261014/manual_acceptance_handoff.md.
Physical Quest/EnterXR/stereo was not rerun. Task7 post-ABORT/reconnect Confirm/look-focus
remains UNKNOWN/unfixed and second pinch/START blocked or unexecuted.
'''
manifest.write_bytes(after + addition.replace('\n', '\r\n').encode())
receipt = dict(verdict='PASS_ACCEPTED', qa_verdict_sha256=hashlib.sha256(qa_raw).hexdigest(),
               exe_sha256=expected, cumulative_cycle=4, status='READY_FOR_USER',
               exact_scope_commit_push_authorized=True, merge_tag_authorized=False,
               manual_acceptance='PENDING', additional_repair_authorized=False)
with (folder / 'qa_accepted.json').open('x', encoding='utf8') as stream:
    stream.write(json.dumps(receipt, indent=2) + '\n')
print(json.dumps(receipt))
