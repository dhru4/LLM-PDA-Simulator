"""Seal offline results and append only the assigned implementation section."""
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
counts={name:re.search(r'Ran (\d+) tests',logs[name]).group(1) for name in ('focused','unittest')}
counts['javascript']=re.search(r'# tests (\d+)',logs['javascript']).group(1)
assert re.search(r'# fail 0\b',logs['javascript']) and re.search(r'# skipped 0\b',logs['javascript'])
changed='\n'.join(f"- `{name}`: `{checkpoint['files'][name]['sha256']}` ({checkpoint['files'][name]['bytes']} bytes)." for name in comparison['changed_paths'])
report=f'''# TASK-0032 cycle9 WebRTC factory correction

READY_FOR_PRE_QA. Same cumulative9/latest1of1; no new repair count. No implementation
blocker. Historical signaling failure's rejected hop remains unproven. Offline tests
do not establish factory startup, signaling listener, decoded media or Meta acceptance.

## Exact approved change

MediaOwner.plan selects cloudxr-webrtc in the existing resolved transient runtime
setting. A byte assertion proves this literal is the sole media.py change. Existing
setting readback, public profile enable, ownership/restoration and frame barrier are
unchanged. Participant startup requires that exact registered runtime type; a native
cloudxr-only registry does not satisfy it.

extension.get_media_status() exposes only a fresh copied fixed six-scalar status:
profile_owned, anchor_owned, stopping, failed, setting_count and calibrations.
It returns None without the current published media owner, on status-read failure,
unexpected keys/types or invalid negative counts. It exposes no owner, settings,
SDK/service, credential, path or simulator object, and adds no network or log channel.
During owned shutdown the current status remains observable; clean completed shutdown
removes publication, while failed retained ownership remains observable as failure.

Only these three approved paths changed; all other48 candidate sources match repair08
checkpoint98047595f3dba994e713fd576547c74d9717c2982fff49791d59025821b1d48d.
JS, CSP, diagnostics, proxy, transport/auth, SDK/vendor pins, copy and science remain exact.

## Tests and actual results

The existing named composition tests now prove absent, native-only, wrong-name,
malformed and throwing registries fail before media/gateway construction, settings
access or subscription. Exact WebRTC and mixed registries admit one owner across
three re-enable cycles. Status-copy mutation cannot reach ownership state; unavailable,
read-error, malformed, failed and shutdown states are covered. No automatic service
mutation occurs. Media tests prove runtime write/readback before the single profile
enable, fail-closed ignored readback, prior native restoration, and preservation of
external runtime changes. All pre-existing render-target, stage replacement/close,
timeout/cancellation, resource and lifetime/barrier assertions remain.

- First focused run:4 PASS, exit0 (focused-01.log retained).
- Final focused composition:{counts['focused']} PASS, exit0.
- All JavaScript:{counts['javascript']} PASS, zero skipped, exit0.
- python tools/validate_project.py:PASS, exit0.
- python tools/validate_usd_paths.py scenes/highway_v4_physics.usda:PASS, exit0.
- python -m unittest discover -s tests -v:{counts['unittest']} PASS, exit0.
- python tools/build_extension.py:PASS, exit0.

Actual commands/durations/log hashes are in results.json. Existing primary Python3.12,
Node24 and pinned installed websockets12 were used, with authorized narrow package
read/owned-loopback TLS test elevation. No native/browser attempt, global runtime,
persistent profile/.kit, vendor, environment/trust, science or Git modification occurred.

## Checkpoint and QA handoff

51-file before/after validation checkpoint SHA256:
`{comparison['checkpoint_sha256']}`. Source bytes stayed fixed through all final checks.

{changed}

All83 retained QA8 artifacts and seal0dcd1b7452af16021cc598ec9bf826f500199efb25fc78bb78960c445869c4e3
were verified unchanged before and after. Original source bodies/checkpoint, scoped.diff,
before-verification.json and comparison.json preserve exact scope provenance. Previous
QA evidence and frozen105/external anchor were neither edited nor executed.

Root runs the unchanged deterministic gate. Independent QA must freshly establish
WebRTC factory/readback, nonfailed owned profile, PID-owned49100 listener, actual
decoded IWER stereo and participant controls, separate installed Meta OpenXR Simulator
native validation and all remaining cleanup/security/confidence gates. IWER success
cannot substitute for Meta. No physical headset/real hand/eye claim. Old native
composition/media receipts cannot validate the changed runtime selection. A new formal
failure ends this cycle with Root review; no automatic cycle10 is authorized.
'''
(OUT/'report.md').write_text(report,encoding='utf-8',newline='\n')
manifest=ROOT/'docs/tasks/active/TASK-0032-xr-task-07-participant-interface.md'
before=manifest.read_bytes();start=before.index(b'## 9. Implementation record');end=before.index(b'## 10. QA record',start)
addition=f'''### Cycle9 WebRTC factory implementation handoff — 2026-10-08

READY_FOR_PRE_QA. Same cumulative9/latest1of1. Approved Research
SHAf83a73169ad1939cd9a2da5adc5645bb5ba81cd45c3f8fe871b53a0cf303aac5 implemented
in exactly participant media.py, extension.py and tests/test_xr_interface_composition.py.
Owned runtime literal and exact registry admission now select cloudxr-webrtc;
public local get_media_status returns only a fresh six-scalar copy or None. Existing
readback/restoration, public profile ownership and all render barriers are retained.
Focused{counts['focused']}, JavaScript{counts['javascript']} (zero skipped), fullPython{counts['unittest']} PASS;
all four required commands exit0. Other48 sources and all83 sealed QA8 artifacts exact.
51-file validation checkpoint SHA{comparison['checkpoint_sha256']}.
Exact source hashes, scoped diff, raw logs and limitations retained under
implementation/repair_09/. No blocker or native/browser/Git attempt. Source frozen.
Historical rejected hop unproven; fresh native WebRTC/listener/media and separate
installed Meta validation remain mandatory after Root's unchanged frozen gate.

'''.encode('utf-8')
assert b'### Cycle9 WebRTC factory implementation handoff' not in before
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
