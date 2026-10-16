"""Seal the authorized offline fixture correction; never launch the native probe."""
import hashlib
import json
from pathlib import Path

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[5]
def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

prior = OUT.parent / 'repair_10/timing_repair/checkpoint-after.json'
assert sha(prior) == '9c6217cdc002b29187a74ba6180ca7e013843540a14319af2b39bf28c1d86f3c'
files = json.loads(prior.read_text(encoding='utf-8'))['files']
for name, expected in files.items():
    path = ROOT / name
    assert expected == dict(bytes=path.stat().st_size, sha256=sha(path)), name
qa = ROOT / 'docs/qa/evidence/TASK-0032/qa_cycle_10'
assert sha(qa / 'sealed_hashes.json') == 'd5d9b280b1e582a93ae88a5cad045439a5ca749343dac31498c6da6cf50f197c'
entries = json.loads((qa / 'sealed_hashes.json').read_text(encoding='utf-8'))
for name, expected in entries.items():
    assert sha(qa / name) == expected, name
original = ROOT / 'docs/qa/evidence/TASK-0032/research/repair_11/settings-contract-probe.py'
assert sha(original) == '5248ac972382d71f2187b89f01d2527048ad3b04228430b800be5fbf8ddfd8d8'
old = json.loads((OUT / 'probe-v2-review-01.json').read_text(encoding='utf-8'))
for name in ('settings-contract-probe-v2.py', 'probe-v2.diff', 'probe-v2-tests-01.log', 'probe-v2-launch-recipe.json'):
    assert sha(OUT / name) == old['hashes'][name], name
assert not (ROOT / 'docs/qa/evidence/TASK-0032/research/repair_11/probe/result.json').exists()
assert not (ROOT / 'logs/xr-task7-repair11-settings-probe/portable').exists()
names = ('settings-contract-probe-v2.py', 'test_probe_v2.py', 'probe-v2.diff', 'probe-v2-tests-01.log', 'probe-v2-tests-02.log', 'probe-v2-launch-recipe.json')
hashes = {name: sha(OUT / name) for name in names}
receipt = dict(disposition='READY_FOR_ROOT_PROBE_REVIEW', native_launches=0,
               offline_runs=2, latest_offline_exit=0, test_methods=5, failures=0,
               seconds=0.115, source_files_unchanged=len(files), qa10_artifacts_unchanged=len(entries),
               source_checkpoint_sha256=sha(prior), original_probe_sha256=sha(original), hashes=hashes,
               correction="Only inject the offline read failure when path.startswith(PREFIX+'/'); prerequisite getters and absence checks remain unchanged.",
               scope='Diagnostic evidence only; no production/testsuite/vendor/security/native changes.')
report = '''# Cycle11 v2 offline fixture correction — ready for Root review

The owner superseded the earlier stop and authorized correcting this cycle's known
fixture error while continuing the task. Same cycle11, no increment or reset.

Only the offline Settings.get read injection changed: it now targets PREFIX child
paths. Prerequisite getters and prefix absence checks are untouched. The original
failed log and historical stop report remain preserved. V2 probe, its per-row
try/finally lifetime correction, diff, and proposed launch recipe are unchanged.

Fresh offline run: five methods PASS, exit 0, 0.115 seconds. The read-injection
subtest now reaches and verifies error_phase=read. Existing inspection/type,
array/serializer release-before-destroy, all22 successful rows, preexisting-prefix
preservation, and prior-receipt no-overwrite assertions also pass. These are public
API-shaped Python doubles; this establishes no native Carb representation facts.

All51 source hashes and all77 QA10 sealed artifacts verified unchanged. Zero native
launches; real result and fresh portable root remain absent. No full application
checks repeated because application sources are unchanged. The fixed proposed
recipe retains22 cases,10s work,30s render,240s process and32768byte output limits;
child-only environment removal, fixed non-XR prefix, and identity-scoped cleanup.

Ready for Root review of exact probe/test/recipe before any native execution.

## Artifact SHA-256

'''
report += '\n'.join(f'- `{name}`: `{digest}`' for name, digest in hashes.items()) + '\n'
for name in ('probe-v2-review-02.json', 'probe-v2-review-02.md', 'source-checkpoint-v2-review-02.json', 'manifest-append-receipt-v2-02.json'):
    assert not (OUT / name).exists(), name
(OUT / 'probe-v2-review-02.json').write_text(json.dumps(receipt, indent=2)+'\n', encoding='utf-8')
(OUT / 'probe-v2-review-02.md').write_text(report, encoding='utf-8', newline='\n')
(OUT / 'source-checkpoint-v2-review-02.json').write_bytes(prior.read_bytes())
manifest = ROOT / 'docs/tasks/active/TASK-0032-xr-task-07-participant-interface.md'
before = manifest.read_bytes()
start = before.index(b'## 9. Implementation record')
end = before.index(b'## 10. QA record', start)
addition = '''### Cycle11 authorized offline fixture correction PASS - 2026-10-08

Owner continuation supersedes the preceding historical stop. Same cycle11 unchanged.
Restricted only the offline read injection to PREFIX child paths; preserved all
prerequisite/absence/release-order assertions. Fresh five methods PASS, exit0,
0.115s; intended read-phase assertion passes. Original failed log retained.
V2 probe and proposed launch recipe unchanged; no native execution. All51 sources
and77 QA10 artifacts verified unchanged. Exact hashes and review evidence:
implementation/repair_11/probe-v2-review-02.md/json. READY_FOR_ROOT_PROBE_REVIEW;
native launch awaits Root review of frozen probe/test/recipe. No application,
vendor, security, authority or Git changes.

'''.encode('utf-8')
after = before[:end] + addition + before[end:]
manifest.write_bytes(after)
(OUT / 'manifest-append-receipt-v2-02.json').write_text(json.dumps(dict(
    before_sha256=hashlib.sha256(before).hexdigest(), after_sha256=hashlib.sha256(after).hexdigest(),
    only_section9_appended=True, prefix_before_section9_unchanged=after[:start]==before[:start],
    suffix_from_section10_unchanged=after[after.index(b'## 10. QA record', start):]==before[end:]), indent=2)+'\n', encoding='utf-8')
print(json.dumps(receipt, indent=2))
