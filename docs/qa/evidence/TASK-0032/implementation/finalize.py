"""Seal implementation receipts only; no authority/gate/native operations."""
import difflib
import hashlib
import json
from pathlib import Path
import re
import subprocess

ROOT=Path(__file__).resolve().parents[5]
OUT=Path(__file__).resolve().parent
before_path=OUT/'checkpoint-before-final.json'
before=json.loads(before_path.read_text(encoding='utf-8'))
actual={p:{'bytes':(ROOT/p).stat().st_size,'sha256':hashlib.sha256((ROOT/p).read_bytes()).hexdigest()} for p in before['files']}
assert actual==before['files'],'Candidate source changed after final seal'
results=json.loads((OUT/'results-final.json').read_text(encoding='utf-8'))
assert len(results)==6 and all(x['exit']==0 for x in results),'Required checks incomplete or failed'
focused=(OUT/'focused-final.log').read_text(encoding='utf-8')
full=(OUT/'unittest-final.log').read_text(encoding='utf-8')
javascript=(OUT/'javascript-final.log').read_text(encoding='utf-8')
assert re.search(r'^Ran 31 tests ',focused,re.M) and re.search(r'^Ran 484 tests ',full,re.M)
assert '# tests 33' in javascript and '# pass 33' in javascript and '# skipped 0' in javascript
(OUT/'checkpoint-after-final.json').write_bytes(before_path.read_bytes())
checkpoint_sha=hashlib.sha256(before_path.read_bytes()).hexdigest()
scope=json.loads((ROOT/'docs/qa/evidence/TASK-0032/orchestrator/approved_scope_r1.json').read_text(encoding='utf-8'))
initial=json.loads((OUT/'source-before.json').read_text(encoding='utf-8'))
changed=[dict(path=p,kind='modified' if p in scope['modified'] else 'added',before=initial[p],after=actual[p]) for p in actual]
(OUT/'changed-files.json').write_text(json.dumps(changed,indent=2)+'\n',encoding='utf-8')
patch=subprocess.run(['git','diff','--no-ext-diff','--',*scope['modified']],cwd=ROOT,capture_output=True,check=True).stdout.decode('utf-8')
for path in scope['added']:
    if '/vendor/' in path:continue
    patch+=''.join(difflib.unified_diff([], (ROOT/path).read_text(encoding='utf-8').splitlines(keepends=True),fromfile='/dev/null',tofile=path))
(OUT/'candidate.diff').write_text(patch,encoding='utf-8',newline='\n')
comparison={'files':51,'before_sha256':checkpoint_sha,'after_sha256':checkpoint_sha,'unchanged':True,
            'modified':15,'added':36,'check_results':'results-final.json','focused_python':31,'javascript':33,'full_python':484,
            'native_qa_executed':False,'pre_qa_gate_executed':False}
(OUT/'checkpoint-comparison.json').write_text(json.dumps(comparison,indent=2)+'\n',encoding='utf-8')
rows='\n'.join(f"| {r['name']} | 0 | {r['seconds']} | `{Path(r['log']).name}` |" for r in results)
files='\n'.join(f"- `{item['path']}` ({item['kind']})" for item in changed)
report=f'''# TASK-0032 implementation handoff

READY_FOR_PRE_QA: YES. This is implementation evidence, not QA approval or researcher readiness.

Approved R1 scope is complete: 15 modified and 36 new paths. Same-editor public ensure,
explicit v4 PREPARE with exact server context and schema2 audit, legacy defaults/codecs,
bounded authenticated HTTPS/bootstrap/fixed signaling proxy, view-only public native
composition, fresh pinned vendor bytes, approved copy42, local head/hand panel and
truthful confirmation/EXIT/unknown-outcome behavior are implemented. No second service,
scientific lifecycle, vendor patch, generic media command channel or Task2 dependency.

## Exact final checkpoint

Both `checkpoint-before-final.json` and `checkpoint-after-final.json` SHA256:
`{checkpoint_sha}`. All 51 source/test/docs/vendor files are identical before/after
the final six-command run. `changed-files.json` records exact before/after hashes and
`candidate.diff` records all modified/new nonvendor text; unmodified upstream vendor
bytes are recorded in the checkpoint and dependency manifest. No source changed after
the final seal. Original full01/full02 receipts and intermediate focused logs remain.
Full02 also has matching before/after checkpoint35499c99611878ca38607c2b46f75610f487b746f9f5c2aafde8e8bfd8de5de3.

## Validation

| Command group | Exit | Seconds | Raw log |
|---|---:|---:|---|
{rows}

Focused Python:31/31; JavaScript:33/33 (17 accepted +16 exact new cases), zero skips;
full unittest:484/484. Project/USD/build all pass. Runtime: bundled Python at
`C:/Users/Dhru/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe`,
Node24, installed public websockets12 via XR_GATEWAY_WEBSOCKETS_PATH. Offline TLS
fixtures verify their owned CA and clean their owned temporary directories. New tests
cover real TLS enrollment/proxy/coalesced101 data, bounds, audit faults, preparation,
legacy rejection, local interaction loss/release, partial GL cleanup, EXIT unavailable
reconciliation, stale confirmations and disposal generation races. Mocked/native API
seams are offline composition tests, not native rendering evidence.

## Preserved boundaries and pending independent facts

No gate, native/browser QA, Git commit/push/merge, anchor or frozen authority mutation
was performed. The 105 obligations and Root-held expected canonical anchor digest
`b6245003b791a6508a9ff58d718c0816cd146cd3afe55323df9b698e398f14a3` remain read-only.
Old accepted tests/source/evidence and unrelated preexisting files were not edited.
Root independently verifies its protected baseline. The initial automatic review
rejection and evidence-based authorized retry are retained in `approval-review-01.md`:
v4 accepts only the exact benign browser offer while negotiation remains extensions=[];
compressed/fragmented frames remain rejected. No approval bypass occurred.

No known implementation design blocker remains. Actual browser CA trust, fresh SDK
execution under CSP, decoded native stereo, synthetic versus physical input provenance,
real same-editor empty selection/preparation/lifecycle/audit, native quiescence/render
completion and natural exit are pending independent QA. Static callbacks do not prove
decoded frames. Physical optical sensing/stereo, headset comfort and latency are not
claimed. Deployment trust remains an operator provision, with no bypass implemented.

## Exact files

{files}
'''
(OUT/'report.md').write_text(report,encoding='utf-8',newline='\n')
manifest=ROOT/'docs/tasks/active/TASK-0032-xr-task-07-participant-interface.md'
raw=manifest.read_bytes();start=raw.index(b'## 9. Implementation record');end=raw.index(b'## 10. QA record',start)
section=raw[start:end].replace(b'**Implementation Agent status:** IMPLEMENTING',b'**Implementation Agent status:** READY_FOR_PRE_QA',1)
newline=b'\r\n' if b'\r\n' in section else b'\n'
entry=f'''### Final approved-R1 implementation handoff

Implemented exactly15 modified/36 new files; complete file/hash list and summary:
`docs/qa/evidence/TASK-0032/implementation/report.md` and `changed-files.json`.
Final before/after51-file checkpoint SHA256 `{checkpoint_sha}`; unchanged comparison
in `checkpoint-comparison.json`. Exact nonvendor patch is `candidate.diff`; original
vendor/license bytes are pinned independently in the dependency manifest/checkpoint.

Final focused31 Python and33 JS (17 legacy+16 new) cases passed; full unittest484
passed. All four required commands exited0. Raw commands/exits/timings/log hashes:
`implementation/results-final.json`. Earlier full01/full02 and initial intermediate
logs remain preserved. Final corrections covered unavailable EXIT reconciliation,
stale confirmations/disposal generations and visible bounded XR canvas ownership.

Initial combined WSS patch automatic-review rejection and successful authorized
minimal retry are retained in `implementation/approval-review-01.md`. The exact browser
offer is admitted only in v4, with extensions=[] and no compression negotiation.

No native/browser QA, readiness gate, source commit/push/merge or authority changes.
Actual browser trust/media/native rendering/clean-exit evidence remains independentQA.
No implementation design blocker. `READY_FOR_PRE_QA: YES`; researcher readiness NO.

'''.replace('\n',newline.decode()).encode('utf-8')
assert b'### Final approved-R1 implementation handoff' not in section
manifest.write_bytes(raw[:start]+section+entry+raw[end:])
print(json.dumps(comparison))
