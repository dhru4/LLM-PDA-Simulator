"""Append the reviewed supervisor outcome correction; preserve the first review."""
from pathlib import Path
import hashlib,json
OUT=Path(__file__).resolve().parent;ROOT=OUT.parents[5]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
old=json.loads((OUT/'probe-v3-freeze.json').read_text(encoding='utf-8'))
assert sha(OUT/'supervisor_v3_review01.py')==old['files']['supervisor_v3.py']
assert sha(OUT/'supervisor_v3_tests_review01.py')==old['files']['test_supervisor_v3.py']
for name in ('settings-contract-probe-v3.py','test_probe_v3.py','probe-v3-launch-recipe.json'):
    assert sha(OUT/name)==old['files'][name]
sealed=json.loads((OUT/'execution-sealed-hashes.json').read_text(encoding='utf-8'))
for name,digest in sealed.items():assert sha(ROOT/name)==digest,name
cp=OUT.parent/'repair_10/timing_repair/checkpoint-after.json'
assert sha(cp)=='9c6217cdc002b29187a74ba6180ca7e013843540a14319af2b39bf28c1d86f3c'
for name,info in json.loads(cp.read_text(encoding='utf-8'))['files'].items():assert sha(ROOT/name)==info['sha256']
qa=ROOT/'docs/qa/evidence/TASK-0032/qa_cycle_10'
for name,digest in json.loads((qa/'sealed_hashes.json').read_text(encoding='utf-8')).items():assert sha(qa/name)==digest
assert not (OUT/'probe_v3').exists() and not (ROOT/'logs/xr-task7-repair11-settings-probe-v3/portable').exists()
names=list(old['files'])+['probe-v3-offline-03.log']
receipt=dict(disposition='READY_FOR_ROOT_PROBE_REVIEW',supersedes='probe-v3-freeze.json',v3_native_launches=0,offline_tests=15,offline_exit=0,seconds=0.167,
             source51_unchanged=True,qa10_77_unchanged=True,prior_sealed41_unchanged=True,
             files={name:sha(OUT/name) for name in names})
with (OUT/'probe-v3-freeze-02.json').open('x',encoding='utf-8') as f:json.dump(receipt,f,indent=2)
text='''# V3 review revision2 — READY_FOR_ROOT_PROBE_REVIEW

Root requested explicit natural_exit and durable partial outcome if child cleanup
query/termination fails. Added natural_exit separately from actual exit_code and
persist root-exit.json immediately before descendant cleanup. Each child cleanup
error is retained; failed final inventory reports remaining_owned=null, never a
false zero. Failed cleanup cannot produce supervisor success. Early pre-monitor
failure also retains direct Popen exit and natural_exit. No native launch.

Fresh15 offline tests PASS, exit0,0.167s, including new cleanup query/stop exceptions
with actual root exit preserved. Root cleanup and no PID-reuse termination coverage
remain. First review snapshots and logs preserved. Probe/test-probe/recipe unchanged;
all51 sources,77 QA10 files and41 sealed v2 artifacts preserved. The definitive
review pin set is probe-v3-freeze-02.json; supervisor explicitly reads that file.
The initial freeze is superseded, not replaced. Native/portable v3 paths absent.

'''+ '\n'.join(f'- `{name}`: `{digest}`' for name,digest in receipt['files'].items())+'\n'
(OUT/'probe-v3-review-02.md').write_text(text,encoding='utf-8',newline='\n')
manifest=ROOT/'docs/tasks/active/TASK-0032-xr-task-07-participant-interface.md'
before=manifest.read_bytes();start=before.index(b'## 9. Implementation record');end=before.index(b'## 10. QA record',start)
addition=b'''### Cycle11 v3 supervisor review revision2 - 2026-10-08

Root requested explicit natural_exit and preservation of actual root exit if child
cleanup fails. Root exit now has an immediate separate receipt; query/stop errors
retain partial outcomes and unknown remaining ownership is null, never false zero.
Fresh15 offline tests PASS, exit0,0.167s. No v3 native launch. Probe/recipe unchanged;
first review snapshots/logs retained. Definitive pins: implementation/repair_11/
probe-v3-freeze-02.json; report probe-v3-review-02.md. All51 sources/77 QA10/41 v2
sealed artifacts unchanged. READY_FOR_ROOT_PROBE_REVIEW before native execution.

'''
after=before[:end]+addition+before[end:];manifest.write_bytes(after)
(OUT/'manifest-append-v3-review02.json').write_text(json.dumps(dict(only_section9_appended=True,prefix_unchanged=after[:start]==before[:start],suffix_unchanged=after[after.index(b'## 10. QA record',start):]==before[end:]),indent=2),encoding='utf-8')
print(json.dumps(receipt,indent=2));print('freeze_sha256='+sha(OUT/'probe-v3-freeze-02.json'))
