"""Seal offline validation and append only the assigned implementation section."""
import hashlib
import json
from pathlib import Path
import re
ROOT=Path(__file__).resolve().parents[6]
OUT=Path(__file__).resolve().parent
results=json.loads((OUT/'results.json').read_text(encoding='utf-8'))
comparison=json.loads((OUT/'comparison.json').read_text(encoding='utf-8'))
assert len(results)==7 and all(item['exit']==0 for item in results)
assert comparison['all_exits_zero'] and comparison['before_after_unchanged']
checkpoint=json.loads((OUT/'checkpoint-after.json').read_text(encoding='utf-8'))
for name,expected in checkpoint['files'].items():
    data=(ROOT/name).read_bytes()
    assert expected==dict(bytes=len(data),sha256=hashlib.sha256(data).hexdigest()),name
logs={item['name']:(OUT/item['log']).read_text(encoding='utf-8') for item in results}
counts={name:re.search(r'Ran (\d+) tests',logs[name]).group(1) for name in ('focused','web_host','unittest')}
counts['javascript']=re.search(r'# tests (\d+)',logs['javascript']).group(1)
assert re.search(r'# fail 0\b',logs['javascript']) and re.search(r'# skipped 0\b',logs['javascript'])
changed='\n'.join(f"- `{name}`: `{checkpoint['files'][name]['sha256']}` ({checkpoint['files'][name]['bytes']} bytes)." for name in comparison['changed_paths'])
report=f'''# TASK-0032 cumulative10 startup and signaling implementation

READY_FOR_PRE_QA. Same cumulative10/latest1of1; no new repair count or automatic11.
No implementation blocker. Historical QA9 caught branch and QA8 signaling failure's
rejected hop remain unproven. Offline checks do not establish native startup/listener,
SDK negotiation, decoded stereo, participant runtime flow or installed Meta acceptance.

## Exact approved scope

Five existing paths changed: participant media.py/extension.py, composition tests,
serve_xr_participant.py and web-host tests. Other46 candidate sources remain exact to
repair09 checkpointcf2f0b234f3ce5729a970f0203c3149c3713a5cea0fb1f437f66d4aa6f950511.
Browser diagnostics/copy, vendor, control, accepted tasks and scientific sources stay
exact. The existing CSP directives, TLS/auth, proxy destination, HTTP/WebSocket offer,
frame/queue/connection/deadline bounds and acceptance behavior were not changed.

## Startup admission and local diagnostics

Before acquisition, missing, anonymous and non-approved roots wait with zero owned
setting/profile/anchor mutation. Exact resolved contract root alone proceeds into all
original strict units, roles, prim types/parent and rigid transform checks. The actual
extension captures the public default UsdContext and explicitly checks public
get_stage_state()==StageState.OPENED, supplying no usable stage during OPENING/CLOSING/
CLOSED. The constructor's opened predicate default serves offline composition only;
native startup always supplies the explicit public predicate. Waiting is not readiness.
After acquisition, stage closure/replacement/API/setting/validation failure remains
terminal; no reopening, runtime retry, new lifecycle/subscription or auto trial action.
Existing WebRTC selection, plan guards, ownership restoration and targeted frame barriers
remain intact.

Separate get_media_diagnostics returns a validated fresh five-scalar copy or None:
phase, first failure_phase/reason, scene_admitted and cleanup_failed. Only approved
constant enums/booleans are retained. Cleanup never overwrites the first failure;
cleanup_failed remains truthful. The existing six-field get_media_status is unchanged.
No exception/text/path/setting value/stage/service/SDK/pose or network/log sink is exposed.

## Bounded signaling observations

ParticipantServer.get_media_outcomes is local and strict development_enabled is True
only. Disabled instances retain no diagnostic attempts/counters. Enabled instances keep
the first8 authenticated admitted-origin attempt records, fixed saturated31-bit counters
and copied scalar snapshots capped4096 UTF-8 bytes. Origin/auth rejections increment
fixed counters; unauthenticated traffic cannot occupy records. Overflow increments
dropped and preserves normal acceptance. Records contain only ordinal, finite phase/
result, actual upstream connection/parsed status and downstream acceptance milestones.
Downstream acceptance is recorded only after the existing actual101 send completes;
HTTP rejection/EOF/timeout/refusal/protocol/limit/expiry/stop remain distinct finite
outcomes at the originating phase. Normal close keeps prior milestones. No arbitrary
exception strings, request identities, URLs/query/headers/cookies/grants/bodies/frames
are retained. Diagnostic updates are guarded under the existing lock; failures do not
change authorization, socket closure or relay behavior. No remote diagnostic route.

## Actual validation

Initial retained focused runs:composition10 PASS; web-host11 PASS (123.330s), exits0.
Final frozen-source run:

- Composition:{counts['focused']} PASS, exit0.
- Actual verified-loopback TLS/Sans-I/O web-host:{counts['web_host']} PASS, exit0.
- All JavaScript:{counts['javascript']} PASS, zero skipped, exit0.
- python tools/validate_project.py:PASS, exit0.
- python tools/validate_usd_paths.py scenes/highway_v4_physics.usda:PASS, exit0.
- python -m unittest discover -s tests -v:{counts['unittest']} PASS, exit0.
- python tools/build_extension.py:PASS, exit0.

All ten approved named cases were added. Native fixtures exercise the production
strict resolver/public-shaped USD and actual extension OPENED closure, zero mutation
waiting, malformed approved scenes, terminal acquired loss, persistence/path/duplicate/
readback/partial-write guards, first-failure retention, copied schemas and cleanup errors.
All pre-existing lifecycle and targeted render-barrier assertions remain. Host fixtures
exercise real TLS admission and public Sans-I/O upstream101, refusal, HTTP rejection,
malformed response, EOF, actual bounded timeout, eight-record overflow, copied/redacted
snapshots, silent non-True configs, diagnostic failure injection and ordinary shutdown.
Bounds/auth/CSP/proxy tests remain. No injected browser success or native QA claim.

Results.json records every final command, duration, exit and raw log hash. Existing
primary Python3.12/Node24 and pinned websockets12 were used, with authorized narrow
installed-package reads and owned-loopback TLS test elevation. No browser/native launch,
credential/production config, runtime/trust/vendor/scientific or Git modification.

## Sealed checkpoint and remaining QA

51-file before/after validation checkpoint SHA256:
`{comparison['checkpoint_sha256']}`. Source stable throughout final validation.

{changed}

All70 QA9 sealed artifacts and seal415a9a5370dc2130d5cf3a7ae3c2e8624f9add19ed368cc1a5f53d2099cf598d
verified unchanged before and after; all prior evidence preserved. Original source
bodies/checkpoint, scoped.diff and preservation receipts retain exact scope proof.
Frozen105 obligations/external anchor and Root gate were neither edited nor executed.

Root runs the unchanged deterministic gate, then independent QA must freshly prove
zero-owned pre-scene waiting, exact opened-scene WebRTC/profile/listener readiness and
the actual authenticated signaling milestones. Listener/101 alone is not SDK or media
success. Decoded cockpit/highway in both IWER views, participant flow and separate
installed Meta native validation plus all remaining gates remain mandatory. Any new
failed tier ends this cycle for owner review; no automatic11 or acceptance claim.
'''
(OUT/'report.md').write_text(report,encoding='utf-8',newline='\n')
manifest=ROOT/'docs/tasks/active/TASK-0032-xr-task-07-participant-interface.md'
before=manifest.read_bytes();start=before.index(b'## 9. Implementation record');end=before.index(b'## 10. QA record',start)
addition=f'''### Cumulative10 startup and signaling implementation handoff — 2026-10-08

READY_FOR_PRE_QA. Approved design
SHA067e0af4bd07183f4024cc77f179d8f9cf1dbd701ccf4e15c998b65f9f4d1214 implemented
in exactly participant media.py/extension.py, composition tests, serve_xr_participant.py
and web-host tests. Initial missing/anonymous/nonapproved/unopened stage now waits
without acquisition; exact opened root retains all strict validation and acquired-stage
loss remains terminal. Separate copied native five-scalar diagnostics retain first
failure; unchanged six-field status. Strict-development host snapshots retain at most8
authenticated attempts, fixed saturated counters and genuine bounded signaling outcomes.
No raw data or new route/log sink; policy/handshake/bounds unchanged.
Ten new approved cases added; final composition{counts['focused']}, web-host{counts['web_host']},
JS{counts['javascript']} zero-skipped, fullPython{counts['unittest']} PASS. All four required commands exit0.
Other46 sources and all70 QA9 sealed artifacts unchanged. Source frozen; checkpoint
SHA{comparison['checkpoint_sha256']}. Evidence implementation/repair_10/report.md
and adjacent exact diff/log/hash/seal receipts. No blocker or native/browser/Git/gate.
Same cumulative10/latest1of1. Historical causes unproven; fresh native/signaling/decoded
media and separate installed Meta QA remain after Root gate. No automatic11.

'''.encode('utf-8')
assert b'### Cumulative10 startup and signaling implementation handoff' not in before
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
