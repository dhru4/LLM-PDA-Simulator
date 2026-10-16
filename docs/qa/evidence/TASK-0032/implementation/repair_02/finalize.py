import difflib
import hashlib
import json
from pathlib import Path
import re

ROOT=Path(__file__).resolve().parents[6]
OUT=Path(__file__).resolve().parent
comparison=json.loads((OUT/'comparison.json').read_text(encoding='utf-8'))
results=json.loads((OUT/'results.json').read_text(encoding='utf-8'))
assert comparison['all_exits_zero'] and comparison['before_after_unchanged'] and len(results)==6
checkpoint=json.loads((OUT/'checkpoint-after.json').read_text(encoding='utf-8'))
prior_path=OUT.parent/'repair_01/checkpoint-after.json'
assert hashlib.sha256(prior_path.read_bytes()).hexdigest()=='aaecc707effdce49c17b5eac2b327e4865fcc28e78e3a57c75ac3c141b59c1b2'
prior=json.loads(prior_path.read_text(encoding='utf-8'))
assert all(hashlib.sha256((ROOT/p).read_bytes()).hexdigest()==value['sha256'] for p,value in checkpoint['files'].items())
assert re.search(r'^Ran 484 tests ',(OUT/'unittest-final.log').read_text(encoding='utf-8'),re.M)
assert re.search(r'^# tests 33$',(OUT/'javascript-final.log').read_text(encoding='utf-8'),re.M)
bodies={'app_exts/llmpda.xr.gateway/llmpda_xr_gateway/wss.py':'wss-before.py','tests/test_xr_interface_protocol.py':'protocol-before.py'}
impact=[];diff=''
for path,name in bodies.items():
    data=(OUT/name).read_bytes()
    assert hashlib.sha256(data).hexdigest()==prior['files'][path]['sha256']
    diff+=''.join(difflib.unified_diff(data.decode('utf-8').replace('\r\n','\n').splitlines(keepends=True),(ROOT/path).read_text(encoding='utf-8').splitlines(keepends=True),fromfile='before/'+path,tofile='after/'+path))
    impact.append(dict(path=path,before=prior['files'][path],after=checkpoint['files'][path]))
(OUT/'repair.diff').write_text(diff,encoding='utf-8',newline='\n')
(OUT/'scoped-impact.json').write_text(json.dumps(dict(changed=impact,unaffected_count=49,unaffected_unchanged=True),indent=2)+'\n',encoding='utf-8')
rows='\n'.join(f"| {r['name']} | {r['exit']} | {r['seconds']} | `{r['log']}` |" for r in results)
sha=comparison['checkpoint_sha256']
report=f'''# TASK-0032 repair cycle 2 implementation

READY_FOR_PRE_QA: YES. Implementation does not issue a QA verdict.

Only the two approved paths changed:
- `app_exts/llmpda.xr.gateway/llmpda_xr_gateway/wss.py`
- `tests/test_xr_interface_protocol.py`

The two existing audited ingress version checks now cover versions 3 and 4. The
worker samples server monotonic/UTC nanoseconds immediately after the final socket
receive, before parsing, session validation and queue admission, then constructs the
existing ReceiveClock. V3 semantics and v1/v2 behavior remain unchanged. There is no
schema, simulator, media, copy, preparation-service or lifecycle behavior change.

The existing frozen test_v4_prepare_exact_payload_and_subprotocol_pin now drives
actual production WssServer over verified loopback TLS with the public pinned
websockets12 client, actual Dispatcher/Sessions, schema2 CommandAudit, and an existing
public-service fixture using repository RuntimeState. It enrolls, selects, then sends
PREPARE with an unrelated browser timestamp. Holding intent fsync proves the service
has not executed prematurely. Releasing it produces exactly one approved-context
preparation and a correlated accepted/durable receipt. Both intent/outcome receive
clock pairs are identical decimal values within server monotonic/UTC bounds. A real
replayed frame closes admission, durably records replay denial, and makes no second
service call. Browser compression offers still negotiate no extension. Existing strict
payload, legacy profile, malformed/bounds/replay and no-compression coverage is retained.

## Validation and source seal

| Command group | Exit | Seconds | Log |
|---|---:|---:|---|
{rows}

Focused protocol5/5, all JavaScript33/33 (17 accepted plus16 Task7), and full Python484/484
pass. All four required repository commands exit0. All final checks ran freshly after
the source freeze; no prior result is relabeled fresh. `protocol-01.log` preserves the
initial test failure: it incorrectly expected a replay receipt from a connection that
correctly closes on hostile replay. Only the new test expectation was corrected to
require closure plus durable rejection; `protocol-02.log` and the final run pass.

Before/after51-file checkpoint SHA256: `{sha}`. All51 hashes remain identical through
the final run. The49 unaffected files exactly match repair1 checkpoint
`aaecc707effdce49c17b5eac2b327e4865fcc28e78e3a57c75ac3c141b59c1b2`, including the repaired
public viewport/context barrier and its composition test. `scoped-impact.json` gives
the exact two-file before/after hashes; `repair.diff` is reconstructed from hash-verified
prior source bodies. Original implementation evidence and both prior QA cycles remain
untouched. No test names were added or removed: the frozen105 obligations remain
unchanged, including the original31 Python and16 JavaScript Task7 cases.

Root's repair_02_routing_approval.json and QA1 report/ingress_failure_analysis were read.
The source-supported diagnosis is consistent with the header-only native audit; this
repair does not claim an observed raw ingress trace or close code from that QA run.
The read-only trust-complete external anchor canonical digest remains
`5ba451b66c3a12edc94310dfafd8e1762fdef9147c81763c88b83a66d52c783a`.
No gate/native/browser QA, Git action, trust/install change, vendor patch, or unrelated
repair ran. These are offline implementation checks. No implementation blocker remains;
Root's fresh gate and independent native QA remain required.
'''
(OUT/'report.md').write_text(report,encoding='utf-8',newline='\n')
manifest=ROOT/'docs/tasks/active/TASK-0032-xr-task-07-participant-interface.md'
raw=manifest.read_bytes();start=raw.index(b'## 9. Implementation record');end=raw.index(b'## 10. QA record',start)
section=raw[start:end];newline='\r\n' if b'\r\n' in section else '\n'
entry=f'''### Automatic repair cycle2 - audited v4 receive clock

READY_FOR_PRE_QA: YES. Changed only gateway wss.py and the existing frozen named
interface protocol test per Root repair02 approval. The two receive-clock version
checks now include v4 alongside v3. Server monotonic/UTC sampling still precedes
parse/session/queue work; browser timestamps never supply authority. V1/v2 and v3
semantics remain unchanged. The repaired media/context barrier is untouched.

Real verified TLS regression passed in the existing protocol test: durable intent
precedes one approved-context PREPARE, accepted receipt follows durable outcome, both
audit clocks are server-generated, and replay closes admission with durable denial
without a second preparation. Focused5/5, fresh JS33/33 and full Python484/484 pass;
all four required commands exit0. Initial corrected replay-test expectation failure
is preserved. Exact results, logs, scoped diff and limitations are under
`implementation/repair_02/`.

New51-file before/after checkpoint SHA256 `{sha}` is unchanged across the final run.
All49 unaffected hashes match repair1 checkpoint aaecc707effdce49c17b5eac2b327e4865fcc28e78e3a57c75ac3c141b59c1b2.
Frozen105, anchor, prior QA and implementation evidence remain intact. No further
source changes. No native/browser/gate/Git/trust actions; independent QA is pending.

'''.replace('\n',newline).encode('utf-8')
assert b'### Automatic repair cycle2 - audited v4 receive clock' not in section
manifest.write_bytes(raw[:end]+entry+raw[end:])
print(json.dumps(comparison))
print(json.dumps(impact,indent=2))
