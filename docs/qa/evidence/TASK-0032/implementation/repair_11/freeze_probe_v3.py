"""Freeze diagnostic preparation only; do not launch Kit or query runtime APIs."""
import difflib
import hashlib
import json
from pathlib import Path
OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[5]
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
prior=OUT/'execution-sealed-hashes.json'
assert sha(prior)=='1582adff2ac4c0a1bada8846e9333de55b56f6ba33e8792cb57792b606252757'
prior_entries=json.loads(prior.read_text(encoding='utf-8'))
for name,digest in prior_entries.items():assert sha(ROOT/name)==digest,name
cp=OUT.parent/'repair_10/timing_repair/checkpoint-after.json'
assert sha(cp)=='9c6217cdc002b29187a74ba6180ca7e013843540a14319af2b39bf28c1d86f3c'
sources=json.loads(cp.read_text(encoding='utf-8'))['files']
for name,record in sources.items():assert sha(ROOT/name)==record['sha256'],name
qa=ROOT/'docs/qa/evidence/TASK-0032/qa_cycle_10'
assert sha(qa/'sealed_hashes.json')=='d5d9b280b1e582a93ae88a5cad045439a5ca749343dac31498c6da6cf50f197c'
qa_entries=json.loads((qa/'sealed_hashes.json').read_text(encoding='utf-8'))
for name,digest in qa_entries.items():assert sha(qa/name)==digest,name
assert not (OUT/'probe_v3').exists()
assert not (ROOT/'logs/xr-task7-repair11-settings-probe-v3/portable').exists()
recipe=json.loads((OUT/'probe-v2-launch-recipe.json').read_text(encoding='utf-8'))
recipe.update(disposition='ROOT_REVIEW_REQUIRED_NOT_EXECUTED',native_probe_launches_so_far=0,
              probe_sha256=sha(OUT/'settings-contract-probe-v3.py'),
              result_path=str(OUT/'probe_v3/native/result.json').replace('\\','/'))
argv=recipe['argv']
argv[argv.index('--portable-root')+1]=str(ROOT/'logs/xr-task7-repair11-settings-probe-v3/portable').replace('\\','/')
argv[argv.index('--exec')+1]=str(OUT/'settings-contract-probe-v3.py').replace('\\','/')
for index,value in enumerate(argv):
    if value.startswith('--/log/file='):argv[index]='--/log/file='+str(OUT/'probe_v3/native/kit.log').replace('\\','/')
with (OUT/'probe-v3-launch-recipe.json').open('x',encoding='utf-8') as f:json.dump(recipe,f,indent=2)
old=(OUT/'settings-contract-probe-v2.py').read_text(encoding='utf-8');new=(OUT/'settings-contract-probe-v3.py').read_text(encoding='utf-8')
(OUT/'probe-v3.diff').write_text(''.join(difflib.unified_diff(old.splitlines(True),new.splitlines(True),fromfile='settings-contract-probe-v2.py',tofile='settings-contract-probe-v3.py')),encoding='utf-8')
names=('settings-contract-probe-v3.py','test_probe_v3.py','supervisor_v3.py','test_supervisor_v3.py','probe-v3-launch-recipe.json','probe-v3.diff','probe-v3-offline-01.log','probe-v3-offline-02.log')
frozen=dict(disposition='READY_FOR_ROOT_PROBE_REVIEW',v3_native_launches=0,offline_tests=13,offline_exit=0,
            source51_unchanged=True,qa10_77_unchanged=True,prior_sealed_artifacts_unchanged=len(prior_entries),
            files={name:sha(OUT/name) for name in names})
with (OUT/'probe-v3-freeze.json').open('x',encoding='utf-8') as f:json.dump(frozen,f,indent=2)
report='''# Cycle11 v3 preparation — Root review required before launch

No v3 native execution. Same cycle11. Original/v2 probes, failed receipts and all
41 sealed v2 artifacts remain exact, including the corrected owned hub termination
and unknown Kit exit status. All51 candidate sources and77 QA10 artifacts unchanged.

V3 retains a finite partial row before each operation. Fixed subphases distinguish
write/get/get_item/item_type/enum/array_length/child_count/array_access/serialize/
parse_shape. Exceptions record only allowlisted names or Other. Missing borrowed
Items produce MISSING with null inspector facts and skip inspectors/serialization;
unexpected exceptions still fail. Borrowed Items are released in per-row finally.
Same22 cases, fixed non-XR prefix, checked absence/owned cleanup,10s work,30s public
render,4096byte serializer and32768byte receipt bounds. No values/errors/stacks.

Supervisor uses exact decimal UTC creation ticks and typed identities without
PowerShell date round trips. Singleton/array/empty JSON is explicitly normalized.
PID/argv/executable hash is saved immediately after Popen, then exact creation/
executable identity. Direct Popen ownership and exit status survive monitor errors;
retained child cleanup verifies exact identity and executable hash while holding
its process handle. Timeout and errors cannot cause another launch.

Fresh offline validation:13 methods PASS, exit0,0.160s. Coverage includes22 successful
rows, explicit MISSING observations, each inspector failure, partial write, unknown
exception redaction, serializer size/parse failures, borrowed-Item release ordering,
preexisting prefix/prior receipt preservation, singleton/list identities, creation
tick mismatch/PID reuse, natural root exit with live child, timeout and query error.
Initial command selected *_v3.py and imported the preparation utility; its existing
no-overwrite guard rejected regeneration safely. All13 actual tests passed then;
corrected test_*_v3.py discovery passes cleanly. Both logs preserved.

Unique output: implementation/repair_11/probe_v3/native; unique portable root:
logs/xr-task7-repair11-settings-probe-v3/portable. Both absent. Exact recipe uses
the same accepted app/executable/extension folders, only versioned exec/log/output/
portable locations. Child-only activation environment removal unchanged. Root must
review frozen script/tests/supervisor/recipe before one bounded native observation.

No production/testsuite/vendor/security/governance/Git changes or full app reruns.

## SHA-256

'''+ '\n'.join(f'- `{name}`: `{digest}`' for name,digest in frozen['files'].items())+'\n'
(OUT/'probe-v3-review.md').write_text(report,encoding='utf-8',newline='\n')
manifest=ROOT/'docs/tasks/active/TASK-0032-xr-task-07-participant-interface.md'
before=manifest.read_bytes();start=before.index(b'## 9. Implementation record');end=before.index(b'## 10. QA record',start)
addition=b'''### Cycle11 v3 diagnostic preparation ready for Root review - 2026-10-08

No v3 launch. Versioned probe retains partial finite rows/fixed subphase/allowlisted
exception name, explicit MISSING Item observation and per-row finally release.
Versioned supervisor normalizes singleton/list output, uses exact creation ticks,
saves PID before conversion and retains direct Popen exit/owned cleanup. Same22/
10s/30s/240s/32768byte bounds and public non-XR scope. Unique v3 output/portable
paths remain absent.13 offline tests PASS, exit0,0.160s; overly broad first discovery
pattern safely hit preparation no-overwrite guard, both logs preserved. All51
sources/77 QA10 artifacts/41 sealed v2 artifacts unchanged. Exact script/tests/
supervisor/recipe hashes: implementation/repair_11/probe-v3-freeze.json and
probe-v3-review.md. READY_FOR_ROOT_PROBE_REVIEW; no further native launch before
Root review/approval. No application/testsuite/vendor/security/authority changes.

'''
after=before[:end]+addition+before[end:];manifest.write_bytes(after)
(OUT/'manifest-append-v3-preparation.json').write_text(json.dumps(dict(only_section9_appended=True,prefix_unchanged=after[:start]==before[:start],suffix_unchanged=after[after.index(b'## 10. QA record',start):]==before[end:]),indent=2),encoding='utf-8')
print(json.dumps(frozen,indent=2));print('freeze_sha256='+sha(OUT/'probe-v3-freeze.json'))
