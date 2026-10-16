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
original=json.loads((OUT.parent/'checkpoint-after-final.json').read_text(encoding='utf-8'))
assert all(hashlib.sha256((ROOT/p).read_bytes()).hexdigest()==value['sha256'] for p,value in checkpoint['files'].items())
assert re.search(r'^Ran 484 tests ',(OUT/'unittest-final.log').read_text(encoding='utf-8'),re.M)
patch_lines=(OUT.parent/'candidate.diff').read_text(encoding='utf-8').splitlines(keepends=True)
baselines={};current=None
for line in patch_lines:
    if line.startswith('diff --git ') or line.startswith('--- '):current=None
    elif line.startswith('+++ '):
        path=line[4:].strip();current=path if path in comparison['changed_paths'] else None
        if current:baselines[current]=[]
    elif current and line.startswith('+'):baselines[current].append(line[1:])
diff='';impact=[]
for path in comparison['changed_paths']:
    text=''.join(baselines[path]);data=text.encode('utf-8')
    if hashlib.sha256(data).hexdigest()!=original['files'][path]['sha256']:data=text.replace('\n','\r\n').encode('utf-8')
    assert hashlib.sha256(data).hexdigest()==original['files'][path]['sha256']
    diff+=''.join(difflib.unified_diff(text.splitlines(keepends=True),(ROOT/path).read_text(encoding='utf-8').splitlines(keepends=True),fromfile='before/'+path,tofile='after/'+path))
    impact.append(dict(path=path,before=original['files'][path],after=checkpoint['files'][path]))
(OUT/'repair.diff').write_text(diff,encoding='utf-8',newline='\n')
(OUT/'scoped-impact.json').write_text(json.dumps(dict(changed=impact,unaffected_count=49,unaffected_unchanged=True),indent=2)+'\n',encoding='utf-8')
rows='\n'.join(f"| {r['name']} | {r['exit']} | {r['seconds']} | `{r['log']}` |" for r in results)
sha=comparison['checkpoint_sha256']
report=f'''# TASK-0032 repair cycle1 implementation

READY_FOR_PRE_QA: YES. No QA verdict is issued by Implementation.

Only the approved two paths changed:
- `app_exts/llmpda.xr.participant/llmpda_xr_participant/media.py`
- `tests/test_xr_interface_composition.py`

The production default captures the default-context active public viewport, its USD
context, viewport ID, context name, current stage ID and nonmissing frame handle. It
validates that target before and after awaiting the captured context's supported
`next_frame_async(viewport, n_frames=2)`. The unchanged five-second wait follows
native inactivity, owned anchor detach and conditional settings restoration. XR must
still be inactive after the receipt. Stage ID0 or replacement before admission is
allowed; midwait stage/target/context/handle loss or change fails cleanup. No alternate
renderer, cached-frame/update fallback, private API or new subscription is introduced.

The existing named media composition test now exercises the actual production default
with a public-API-shaped Viewport lacking next_frame_async. Its context waits for two
independently delivered matching frame receipts. It checks ordering, no early success,
foreign frames, original stage replacement/close, missing/expired viewport/context,
midwait stage/context/viewport/id/name/handle changes, render errors, real wait_for
timeout cancellation, explicit cancellation, complete child unwind and re-enabled XR.
The original external-setting preservation and single-anchor assertions remain.

## Validation and seal

| Command group | Exit | Seconds | Log |
|---|---:|---:|---|
{rows}

Composition4/4, JavaScript33/33 (17 accepted+16 new), full Python484/484. Required
project/USD/full-unittest/build commands all exit0. JavaScript was unchanged and also
rerun freshly. Every frozen new method name remains unchanged. Initial composition-01
was interrupted with exit1 after a test-only AsyncMock side-effect incorrectly returned
an unawaited coroutine; corrected async test scheduling passed composition-02 and final.
Both original logs are retained. Production changes did not expand during that correction.

Before/after51-file checkpoint SHA256: `{sha}`. All51 hashes are identical across
the final run;49 unaffected paths match original checkpoint
`5d500ea9f0dd074baea39f9a4c264914303f26196b95816e5090280a68e68262`.
`scoped-impact.json` gives exact two-path before/after hashes; `repair.diff` is the
minimal delta reconstructed against the hash-verified prior candidate text. The original
checkpoint, full01/full02/final implementation, QA0 and accepted evidence remain intact.

Research approval SHA f17de9442c882f709412d1d8257963d2b2dbb8a7a2ad4d6293a87d8068ad6c85
and API receipt SHA72de2ec91f1f85e9035769f9f44118b0b223abd71e142fe674d61a7e7e98a9df were
read; no authority artifact changed. Frozen105 and Root-held trust-complete anchor digest
`5ba451b66c3a12edc94310dfafd8e1762fdef9147c81763c88b83a66d52c783a` remain read-only.
No gate, native/browser QA, install/trust changes, Git mutation or unrelated repair ran.

No implementation blocker remains. These are offline contract tests, not native frame
evidence. The public coroutine owns its vendor observer through local lifetime; this
repair does not claim an explicit native unsubscribe guarantee, all GPU/vendor task
drain, or immunity to external changes after receipt. Fresh native cancellation/repeated
shutdown, actual render delivery and natural exit remain independent QA requirements.
'''
(OUT/'report.md').write_text(report,encoding='utf-8',newline='\n')
manifest=ROOT/'docs/tasks/active/TASK-0032-xr-task-07-participant-interface.md'
raw=manifest.read_bytes();start=raw.index(b'## 9. Implementation record');end=raw.index(b'## 10. QA record',start)
section=raw[start:end];newline='\r\n' if b'\r\n' in section else '\n'
entry=f'''### Automatic repair cycle1 — supported viewport receipt

READY_FOR_PRE_QA: YES. Changed only new participant media.py and the existing named
composition test, per Root repair01 approval. Production now awaits captured public
context.next_frame_async(viewport,n_frames=2), validates same public target/context/current
stage ID before/after and rechecks native XR inactive. Original-stage replacement/close
before admission is allowed; midwait change/loss/cancel/timeout fails. Five-second bound
and prior cleanup ownership behavior remain unchanged.

Expanded production-default composition coverage passed4/4; fresh JS33/33 and full
Python484/484 passed. All four required commands exited0. Exact paths, raw command exits,
timings, initial corrected test-fixture failure and lifetime limitations are in
`implementation/repair_01/report.md` and `results.json`. Original QA0/evidence preserved.

New51-file before/after checkpoint SHA256 `{sha}`; identical across checks.49 unaffected
hashes match the original candidate. Exact two-file delta and hashes are retained in
`implementation/repair_01/repair.diff` and `scoped-impact.json`. No further source edits.
No native/browser/gate/Git actions; independent QA and researcher readiness remain pending.

'''.replace('\n',newline).encode('utf-8')
assert b'### Automatic repair cycle1' not in section
manifest.write_bytes(raw[:end]+entry+raw[end:])
print(json.dumps(comparison))
