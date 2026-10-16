"""Record the offline fixture failure and provenance; no retry or native execution."""
import hashlib
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[6]
OUT=Path(__file__).resolve().parent
prior=OUT.parent/'repair_10/timing_repair/checkpoint-after.json'
assert hashlib.sha256(prior.read_bytes()).hexdigest()=='9c6217cdc002b29187a74ba6180ca7e013843540a14319af2b39bf28c1d86f3c'
files=json.loads(prior.read_text(encoding='utf-8'))['files']
for name,expected in files.items():
    data=(ROOT/name).read_bytes();assert expected==dict(bytes=len(data),sha256=hashlib.sha256(data).hexdigest()),name
qa=ROOT/'docs/qa/evidence/TASK-0032/qa_cycle_10'
seal=qa/'sealed_hashes.json'
assert hashlib.sha256(seal.read_bytes()).hexdigest()=='d5d9b280b1e582a93ae88a5cad045439a5ca749343dac31498c6da6cf50f197c'
entries=json.loads(seal.read_text(encoding='utf-8'))
for name,expected in entries.items():assert hashlib.sha256((qa/name).read_bytes()).hexdigest()==expected,name
original=ROOT/'docs/qa/evidence/TASK-0032/research/repair_11/settings-contract-probe.py'
assert hashlib.sha256(original.read_bytes()).hexdigest()=='5248ac972382d71f2187b89f01d2527048ad3b04228430b800be5fbf8ddfd8d8'
assert not (ROOT/'docs/qa/evidence/TASK-0032/research/repair_11/probe/result.json').exists()
names=['settings-contract-probe-v2.py','test_probe_v2.py','probe-v2.diff','probe-v2-tests-01.log','probe-v2-launch-recipe.json']
hashes={name:hashlib.sha256((OUT/name).read_bytes()).hexdigest() for name in names}
receipt=dict(disposition='TEST_ERROR_STOP_FOR_OWNER_REVIEW',native_launches=0,offline_runs=1,offline_exit=1,
             test_methods=5,failed_subtests=1,source_files_unchanged=len(files),qa10_artifacts_unchanged=len(entries),hashes=hashes,
             original_probe_sha256=hashlib.sha256(original.read_bytes()).hexdigest(),
             exact_cause="Fake Settings.get calls inject('read') for every path except the prefix itself, including prerequisite /xr/profile/vr/enabled; the intended row fault fires in preconditions.",
             proposal="Target the offline read fault only when path.startswith(PREFIX+'/'), then rerun offline coverage after owner approval. No probe change or native launch proposed before Root review.")
(OUT/'probe-v2-review-01.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8')
(OUT/'source-checkpoint-v2-review.json').write_bytes(prior.read_bytes())
lines='\n'.join(f'- `{name}`: `{value}`' for name,value in hashes.items())
report=f'''# Cycle11 v2 preparation — stopped on offline fixture TEST_ERROR

STOP_FOR_OWNER_REVIEW. Same cycle11/count unchanged. Zero native probe/Kit/browser
launches. No simulator/Carb/native failure or unsafe access was observed.

Versioned settings-contract-probe-v2.py contains only the approved per-row Item
initialization and try/finally release. The original frozen script and prior preflight
report remain exact. OUT stays at the approved research/repair_11/probe directory;
no real result exists. Same22 cases, prefix/public APIs,10s work/30s render,32768byte
output and proposed240s process ceiling remain. The proposed launch recipe is saved
for Root review and was not executed.

One offline run executed5 methods with one failed subtest. The new fixture's
Settings.get applies inject('read') to any path other than PREFIX, so the probe's
prerequisite /xr/profile/vr/enabled getter triggers the injected exception before
row processing. The actual receipt correctly says error_phase=preconditions; the
test incorrectly expected read. This is an offline fault-injection scope error.

Successful offline coverage: all22 rows release before owned-prefix destruction;
inspection/type/array-length/child-count/array-access/serializer failure release;
retained error phases for those boundaries; preexisting prefix untouched; prior
receipt preserved with no reexecution. These are Python public-shaped doubles and
do not establish real Carb representation or native behavior.

Proposed narrow repair: restrict only the fixture's read injection to PREFIX child
paths, preserve this failed log, rerun offline tests and submit hashes for Root
review. No repair/retry was made after the failure. Root explicitly confirmed the
owner-required stop; no automatic new cycle or native attempt is authorized.

All51 production/test source hashes remain timingcheckpoint9c6217cdc002b29187a74ba6180ca7e013843540a14319af2b39bf28c1d86f3c.
All77 QA10 sealed artifacts and original probe5248ac972382d71f2187b89f01d2527048ad3b04228430b800be5fbf8ddfd8d8 remain exact.
No production/testsuite/vendor/governance/authority/Git changes. An earlier tool
approval-review timeout wrote no test file; its single permitted retry completed.
That operational timeout was separate from the retained offline assertion failure.

## Exact review artifacts

{lines}
'''
(OUT/'probe-v2-review-01.md').write_text(report,encoding='utf-8',newline='\n')
manifest=ROOT/'docs/tasks/active/TASK-0032-xr-task-07-participant-interface.md'
before=manifest.read_bytes();start=before.index(b'## 9. Implementation record');end=before.index(b'## 10. QA record',start)
addition=f'''### Cycle11 v2 preparation stopped on offline fixture error - 2026-10-08

TEST_ERROR / STOP_FOR_OWNER_REVIEW, same cycle11 unchanged. Versioned probe
SHA{hashes['settings-contract-probe-v2.py']} adds only approved per-row
try/finally borrowed-Item release; original frozen probe preserved. Offline5 methods,
one failing read-injection subtest: fake Settings.get injects into the prerequisite
XR-profile-enabled getter before row processing, so preconditions correctly precedes
the expected read boundary. Type/array/serializer release,22-row success, preexisting
prefix and prior-receipt cases pass. No actual Carb/native failure; zero Kit/probe
launches. Proposed fix targets only PREFIX children in the offline fixture, followed
by fresh owner approval/tests and Root recipe review. No fix/retry after failure.
All51 sources and77 QA10 artifacts unchanged. Exact v2/test/diff/log/recipe hashes,
source checkpoint and limitations: implementation/repair_11/probe-v2-review-01.md/json.
No production/testsuite/vendor/authority/Git changes. Stopped per Root/owner instruction.

'''.encode('utf-8')
assert b'### Cycle11 v2 preparation stopped on offline fixture error' not in before
after=before[:end]+addition+before[end:];manifest.write_bytes(after)
(OUT/'manifest-append-receipt-v2-01.json').write_text(json.dumps(dict(before_sha256=hashlib.sha256(before).hexdigest(),
    after_sha256=hashlib.sha256(after).hexdigest(),only_section9_appended=True,prefix_before_section9_unchanged=after[:start]==before[:start],
    suffix_from_section10_unchanged=after[after.index(b'## 10. QA record',start):]==before[end:]),indent=2)+'\n',encoding='utf-8')
print(json.dumps(receipt,indent=2))
