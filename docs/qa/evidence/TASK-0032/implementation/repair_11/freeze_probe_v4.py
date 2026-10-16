"""Freeze the approved bounded metadata correction; do not execute native code."""
import hashlib,json,difflib
from pathlib import Path
OUT=Path(__file__).resolve().parent;ROOT=OUT.parents[5]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
seals={'execution-sealed-hashes.json':'1582adff2ac4c0a1bada8846e9333de55b56f6ba33e8792cb57792b606252757',
       'probe-v3-execution-seal.json':'4074c0a8c502bb8960711dd383f41885e2c8c3ceb5fd2a7daedcf6dba659654d'}
for name,expected in seals.items():
    assert sha(OUT/name)==expected
    for path,digest in json.loads((OUT/name).read_text(encoding='utf-8')).items():assert sha(ROOT/path)==digest,path
assert sha(OUT/'probe-v3-execution-addendum.md')=='7b19703e69d7bb1cc5f5d4aad9d13e3656e8aed0a314ba91b3fa2b0b1960b311'
cp=OUT.parent/'repair_10/timing_repair/checkpoint-after.json'
assert sha(cp)=='9c6217cdc002b29187a74ba6180ca7e013843540a14319af2b39bf28c1d86f3c'
for name,info in json.loads(cp.read_text(encoding='utf-8'))['files'].items():assert sha(ROOT/name)==info['sha256']
qa=ROOT/'docs/qa/evidence/TASK-0032/qa_cycle_10'
assert sha(qa/'sealed_hashes.json')=='d5d9b280b1e582a93ae88a5cad045439a5ca749343dac31498c6da6cf50f197c'
for name,digest in json.loads((qa/'sealed_hashes.json').read_text(encoding='utf-8')).items():assert sha(qa/name)==digest
old=(OUT/'settings-contract-probe-v3.py').read_text(encoding='utf-8')
new=(OUT/'settings-contract-probe-v4.py').read_text(encoding='utf-8')
assert new==old.replace('implementation/repair_11/probe_v3/native','implementation/repair_11/probe_v4/native')
assert not (OUT/'probe_v4').exists() and not (ROOT/'logs/xr-task7-repair11-settings-probe-v4/portable').exists()
recipe=json.loads((OUT/'probe-v3-launch-recipe.json').read_text(encoding='utf-8'))
recipe['probe_sha256']=sha(OUT/'settings-contract-probe-v4.py')
recipe['result_path']=recipe['result_path'].replace('probe_v3/','probe_v4/')
recipe['argv']=[value.replace('probe-v3/','probe-v4/').replace('probe_v3/','probe_v4/').replace('settings-contract-probe-v3.py','settings-contract-probe-v4.py') for value in recipe['argv']]
with (OUT/'probe-v4-launch-recipe.json').open('x',encoding='utf-8') as f:json.dump(recipe,f,indent=2)
for base in ('settings-contract-probe','supervisor'):
    a=(OUT/(base+'-v3.py' if base=='settings-contract-probe' else base+'_v3.py')).read_text(encoding='utf-8')
    b=(OUT/(base+'-v4.py' if base=='settings-contract-probe' else base+'_v4.py')).read_text(encoding='utf-8')
    (OUT/(base+'-v4.diff')).write_text(''.join(difflib.unified_diff(a.splitlines(True),b.splitlines(True),fromfile=base+' v3',tofile=base+' v4')),encoding='utf-8')
names=('settings-contract-probe-v4.py','test_probe_v4.py','supervisor_v4.py','test_supervisor_v4.py','probe-v4-launch-recipe.json','probe-v4-offline-01.log','settings-contract-probe-v4.diff','supervisor-v4.diff')
receipt=dict(disposition='READY_FOR_ROOT_PROBE_REVIEW',v4_native_launches=0,offline_tests=19,offline_exit=0,seconds=0.195,
             source51_unchanged=True,qa10_77_unchanged=True,v2_seal41_unchanged=True,v3_seal50_and_addendum_unchanged=True,
             probe_change='Unique output directory only; exact v3 behavior preserved.',files={name:sha(OUT/name) for name in names})
with (OUT/'probe-v4-freeze.json').open('x',encoding='utf-8') as f:json.dump(receipt,f,indent=2)
report='''# V4 helper preparation — READY_FOR_ROOT_PROBE_REVIEW

Same cycle11, no v4 native execution. Scope is the approved metadata-monitoring
correction. V4 probe is byte-equivalent to v3 except its unique output directory;
same22 cases,10s work/30s render/240s process,4096byte serializer/32768byte receipt.

Supervisor records bounded schema reason/query role and sanitized PID, creation-
present/valid and executable-present flags.16 records maximum; gap count saturates
65535. Observations retain valid identities beside UNKNOWN rows; incomplete
inventory latches. Unknown rows never become owned. Query/schema/hash gaps do not
terminate directly owned Popen before its original deadline or natural exit.
Final known-live count and inventory completeness are separate; unknown final
inventory is null. Child cleanup still requires exact PID/creation/executable,
matching SHA and a held Process handle. Direct root exit/natural_exit and partial
cleanup errors remain durably recorded. Metadata logs contain no raw payload,
exception message, returned command line or executable value.

Fresh19 offline methods PASS, exit0,0.195s. Includes mixed known/unknown rows,
singleton/list/empty normalization, exact creation identity, reason/privacy bounds,
saturation, query/hash gaps while root exits naturally, unknown final inventory,
PID reuse, original timeout and strict owned cleanup, cleanup failure preserving
root exit; seven probe contract tests remain. This proves no native behavior.

Both prior execution seals and the log-correction addendum are unchanged, as are
all51 candidate sources/77 QA10 artifacts. V3's exact ValueError field remains
unknown; the helper correction addresses the proven monitoring design deficiency
without claiming the transient-metadata candidate was its established cause.

Unique paths: implementation/repair_11/probe_v4/native and
logs/xr-task7-repair11-settings-probe-v4/portable; both absent. Recipe uses the same
accepted Kit/app/extensions, child-only activation environment removal and hidden
owned process. No production/testsuite/vendor/security/Git changes. Await Root
review of exact hashes before any further launch.

'''+ '\n'.join(f'- `{name}`: `{digest}`' for name,digest in receipt['files'].items())+'\n'
(OUT/'probe-v4-review.md').write_text(report,encoding='utf-8',newline='\n')
manifest=ROOT/'docs/tasks/active/TASK-0032-xr-task-07-participant-interface.md'
before=manifest.read_bytes();start=before.index(b'## 9. Implementation record');end=before.index(b'## 10. QA record',start)
addition=b'''### Cycle11 bounded metadata helper preparation v4 - 2026-10-08

No v4 launch. Approved versioned supervisor keeps valid rows beside UNKNOWN,
records bounded reason/query-role/sanitized facts, latches incomplete inventory,
and lets direct Popen reach natural exit/original deadline despite metadata gaps.
Unknown never becomes owned; strict identity/hash/held-handle cleanup preserved.
Probe v4 differs from v3 only by output path.19 offline tests PASS, exit0,0.195s.
All51 source/77 QA10/v2 seal41/v3 seal50/addendum bytes unchanged. Unique output/
portable paths absent. Exact pins: implementation/repair_11/probe-v4-freeze.json;
report probe-v4-review.md. READY_FOR_ROOT_PROBE_REVIEW before any further launch.
No production/testsuite/vendor/security/authority/Git changes.

'''
after=before[:end]+addition+before[end:];manifest.write_bytes(after)
(OUT/'manifest-append-v4-preparation.json').write_text(json.dumps(dict(only_section9_appended=True,prefix_unchanged=after[:start]==before[:start],suffix_unchanged=after[after.index(b'## 10. QA record',start):]==before[end:]),indent=2),encoding='utf-8')
print(json.dumps(receipt,indent=2));print('freeze_sha256='+sha(OUT/'probe-v4-freeze.json'))
