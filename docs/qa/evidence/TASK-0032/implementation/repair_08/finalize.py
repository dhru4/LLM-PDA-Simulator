"""Finalize offline receipts; append only the assigned implementation record."""
import hashlib
import json
from pathlib import Path
import re

ROOT=Path(__file__).resolve().parents[6]
OUT=Path(__file__).resolve().parent
results=json.loads((OUT/'results.json').read_text(encoding='utf-8'))
comparison=json.loads((OUT/'comparison.json').read_text(encoding='utf-8'))
assert len(results)==6 and all(item['exit']==0 for item in results)
assert comparison['all_exits_zero'] and comparison['before_after_unchanged']
checkpoint=json.loads((OUT/'checkpoint-after.json').read_text(encoding='utf-8'))
for name,expected in checkpoint['files'].items():
    data=(ROOT/name).read_bytes()
    assert expected==dict(bytes=len(data),sha256=hashlib.sha256(data).hexdigest()),name
logs={item['name']:(OUT/item['log']).read_text(encoding='utf-8') for item in results}
counts={name:re.search(r'# tests (\d+)',logs[name]).group(1) for name in ('focused','javascript')}
counts['python']=re.search(r'Ran (\d+) tests',logs['unittest']).group(1)
for name in ('focused','javascript'):
    assert re.search(r'# fail 0\b',logs[name]) and re.search(r'# skipped 0\b',logs[name])
changed='\n'.join(f"- `{name}`: `{checkpoint['files'][name]['sha256']}` ({checkpoint['files'][name]['bytes']} bytes)." for name in comparison['changed_paths'])
report=f'''# TASK-0032 cycle8 finite loss diagnostics

READY_FOR_PRE_QA. Same cumulative8 / latest1of1; no new repair count.
No implementation blocker. Actual loss cause remains UNKNOWN; this repairs the
diagnostic gap only and does not establish streaming, browser or native acceptance.

## Exact scope and implementation

Only media.js, app.js and their existing media/app/security test modules changed.
Other46 candidate sources remain exact against repair07 checkpoint
8426de8d5988adcf31762fede8557a77e95e1757fbd752c44e6ab67379a563f6,
including the working CSP correction, host tests, vendor bytes and participant copy.

XRView emits at most three new frozen scalar records per current entry attempt:
first stream-start, first loss synchronously before cleanup, and actual cleanup
settlement. SDK stop, WebGL context loss and frame exception have distinct fixed
triggers. First loss snapshots supported SDK state, stream/session facts, allowlisted
error names and public integer code/reasonCode in -2147483648..4294967295.
These numeric bounds are diagnostic validation, not a semantic vendor code map.
Guarded source-field reads retain no raw error/event/options/message/stack/pose.
The loss latch precedes source getters and callbacks, preventing recursive loss;
generation/session checks reject stale delegates, and superseded cleanup does not
publish into a newer attempt. Manual cleanup and ordinary session end emit no loss.
No diagnostic timer, retry, new SDK delegate, route, transport or lifecycle was added.

The sole app console site is still enabled only by development_enabled exactly true.
It accepts only the unchanged legacy five-field shape or the exact new scalar event
shape, rejecting accessors, extra/symbol keys, nested values, invalid enums/numbers
and oversized serialized output. It emits one inspectable string consisting of
the fixed XRView failure prefix and JSON, bounded to512 UTF-8 bytes. Console/sink
failure is contained. Existing entry/frame record shape, primary errors, participant
feedback, cleanup ordering and Connected/current-stream render gating remain.

## Verification

First focused implementation run:23 PASS, exit0; retained focused-01.log.
Final frozen-source checks:

- Focused media/app/security JavaScript: {counts['focused']} PASS, zero skipped, exit0.
- All existing gateway and Task7 JavaScript: {counts['javascript']} PASS, zero skipped, exit0.
- Project validator: PASS, exit0.
- USD path validator for scenes/highway_v4_physics.usda: PASS, exit0.
- Full Python unittest discovery: {counts['python']} PASS, exit0.
- Extension build: PASS, exit0.

Five new named cases exercise distinct triggers with deferred cleanup, truthful
complete/failed settlement, numeric boundaries, absent/primitives/throwing getters,
redaction and frozen output, throwing sinks, reentrant and stale callbacks, re-entry,
manual/session-end cleanup, once-per-attempt starts, preserved render gate, and strict
inspectable development-only serialization. Existing mount/security tests preserve
their primary-error identity, exact legacy content, all silent defaults, credential/
storage/message exclusions and sole-console assertion. The existing frame privacy
test checks its one unchanged legacy record alongside the two additive event records.

Results.json records actual commands/exits/durations and raw log hashes. Tests used
existing primary Node24/Python3.12 and installed pinned websockets12 via
XR_GATEWAY_WEBSOCKETS_PATH, with authorized narrow package/TLS test elevation.
No browser/native attempt, runtime/settings/trust/vendor/scientific change, Git
operation or readiness gate execution was performed by Implementation.

## Sealed checkpoint and preservation

51-file before/after validation checkpoint SHA256:
`{comparison['checkpoint_sha256']}`. All source bytes were stable during final checks.

{changed}

All86 QA7 seal entries and seal SHA7698673a303ad8e40dd1cac5720128af48b3cfb6ee1cdc4aa25917711b3276db
were verified before and after; no prior evidence overwritten. Original file bodies,
original checkpoint, scoped.diff, before-verification.json and comparison.json retain
the exact scope proof. Frozen105 obligations and external anchor remain untouched.
Root must run the unchanged frozen gate, then independently route QA within cycle8.
This diagnostic change does not authorize an automatic ninth cycle.
'''
(OUT/'report.md').write_text(report,encoding='utf-8',newline='\n')
manifest=ROOT/'docs/tasks/active/TASK-0032-xr-task-07-participant-interface.md'
before=manifest.read_bytes();start=before.index(b'## 9. Implementation record');end=before.index(b'## 10. QA record',start)
addition=f'''### Cycle8 finite loss-diagnostic implementation handoff — 2026-10-08

READY_FOR_PRE_QA. Same cumulative8 / latest1of1. Approved design
SHA30048054eea6bb43450f6ae58aa81d767e2293068ea5826ef6e55c38b9657460 implemented
in exactly clients/xr_participant/media.js, app.js, tests/media.test.mjs,
tests/app.test.mjs and tests/security.test.mjs. At most three finite event receipts
per current attempt distinguish start, immediate loss and actual cleanup settlement;
the sole strict-development sink emits one bounded validated JSON string. Existing
legacy record fields, primary errors, cleanup/render gating, copy and science remain.
Actual loss cause UNKNOWN; no causal media repair or runtime acceptance claimed.
Final focusedJS{counts['focused']}, allJS{counts['javascript']} (zero skipped), fullPython{counts['python']} PASS;
all four required repository commands exit0. Other46 source files and all86 QA7 sealed
artifacts preserved. Source stable across final validation; no native/browser/Git.
51-file checkpoint SHA{comparison['checkpoint_sha256']}.
Exact changes, logs, hashes and limitations: implementation/repair_08/report.md and
adjacent sealed receipts. No blocker; Root gate and independent QA remain required.

'''.encode('utf-8')
assert b'### Cycle8 finite loss-diagnostic implementation handoff' not in before
after=before[:end]+addition+before[end:];manifest.write_bytes(after)
receipt=dict(before_sha256=hashlib.sha256(before).hexdigest(),after_sha256=hashlib.sha256(after).hexdigest(),
             only_section9_appended=True,previous_section9_preserved=True,
             prefix_before_section9_unchanged=after[:start]==before[:start],
             suffix_from_section10_unchanged=after[after.index(b'## 10. QA record',start):]==before[end:])
(OUT/'manifest-append-receipt.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8')
seal={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(OUT.iterdir()) if p.is_file() and p.name!='sealed_hashes.json'}
(OUT/'sealed_hashes.json').write_text(json.dumps(seal,indent=2)+'\n',encoding='utf-8')
print(json.dumps(dict(status='READY_FOR_PRE_QA',checkpoint_sha256=comparison['checkpoint_sha256'],counts=counts,
                     source_hashes={p:checkpoint['files'][p] for p in comparison['changed_paths']},manifest=receipt),indent=2))
