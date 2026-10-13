"""Seal the test-only timing correction without changing earlier sealed receipts."""
import hashlib
import json
from pathlib import Path
import re
ROOT=Path(__file__).resolve().parents[7]
OUT=Path(__file__).resolve().parent
results=json.loads((OUT/'results.json').read_text(encoding='utf-8'))
comparison=json.loads((OUT/'comparison.json').read_text(encoding='utf-8'))
assert len(results)==7 and all(item['exit']==0 for item in results) and comparison['before_after_unchanged']
checkpoint=json.loads((OUT/'checkpoint-after.json').read_text(encoding='utf-8'))
for name,expected in checkpoint['files'].items():
    data=(ROOT/name).read_bytes();assert expected==dict(bytes=len(data),sha256=hashlib.sha256(data).hexdigest()),name
logs={item['name']:(OUT/item['log']).read_text(encoding='utf-8') for item in results}
counts={name:re.search(r'Ran (\d+) tests',logs[name]).group(1) for name in ('focused','web_host','unittest')}
counts['javascript']=re.search(r'# tests (\d+)',logs['javascript']).group(1)
assert re.search(r'# fail 0\b',logs['javascript']) and re.search(r'# skipped 0\b',logs['javascript'])
host=next(record for record in results if record['name']=='web_host')
source=checkpoint['files']['tests/test_xr_interface_web_host.py']
seal_before=json.loads((OUT/'before-verification.json').read_text(encoding='utf-8'))['original_repair_seal_sha256']
assert hashlib.sha256((OUT.parent/'sealed_hashes.json').read_bytes()).hexdigest()==seal_before
report=f'''# Cumulative10 Pre-QA timing rework

READY_FOR_PRE_QA. Same cumulative10/readiness rework; no QA cycle or count increment.
Root's unchanged120s gate deadline rejected the prior123.562s host suite. The prior
successful implementation run and both gate failure receipts remain immutable.

Only tests/test_xr_interface_web_host.py changed. The shared HTTP fixture now opens
TCP explicitly to its bound127.0.0.1 listener, then wraps that socket using the same
CA-validating SSLContext and server_hostname=conn.host (localhost). HTTPSConnection
still names localhost; SNI/hostname verification, exact Host/Origin, HTTP requests,
all11 test cases and every existing assertion remain. No timeout was shortened or
mocked, and the real production5s upstream timeout test remains intact. Production,
immutable harness, frozen105 authority and anchor are untouched.

The measured original seven-request case took15.063s. Resolver order was ::1 then
127.0.0.1 while the listener bound IPv4; each localhost TCP connection took2.000–2.031s.
After selecting the listener's actual address, the same test took1.166s, with TCP
connects0–0.031s. This isolates address-family fallback delay in the fixture. It is
not a change or claim about actual participant network/runtime behavior. Safe timing
receipts and both raw probe logs are retained beside this report.

Final fresh checks on frozen source:

- Web-host: {counts['web_host']} PASS, {host['seconds']}s, exit0 (previous123.562s).
- Composition: {counts['focused']} PASS, exit0.
- JavaScript: {counts['javascript']} PASS, zero skipped, exit0.
- Project validator: PASS, exit0.
- USD path validator: PASS, exit0.
- Full Python unittest: {counts['unittest']} PASS, exit0.
- Extension build: PASS, exit0.

Actual commands/durations/exits/log hashes are in results.json. Pinned installed
websockets12 and authorized owned TLS fixtures used the existing runtime. No native/
browser/Git/gate execution or additional scope change. No blocker.

51-file checkpoint-before/after SHA256:
`{comparison['checkpoint_sha256']}`.
Changed test SHA256:`{source['sha256']}` ({source['bytes']}bytes).
Other50 source files match original repair10 checkpoint
a1bd51bfffd0a6103d140dca99fc4c38073aa98a2b310f97e435bd1c1fceb685.
All original repair10 sealed artifacts and all70 QA9 seal entries verified unchanged
before and after. Original repair10 evidence seal:`{seal_before}`.
Exact scoped.diff, original file/checkpoint and preservation receipts retained.
Section9 append only; Root runs the next unchanged gate. Original cumulative10
native/media/signaling/Meta QA obligations and historical cause limitations remain.
'''
(OUT/'report.md').write_text(report,encoding='utf-8',newline='\n')
manifest=ROOT/'docs/tasks/active/TASK-0032-xr-task-07-participant-interface.md'
before=manifest.read_bytes();start=before.index(b'## 9. Implementation record');end=before.index(b'## 10. QA record',start)
addition=f'''### Cumulative10 Pre-QA test timing rework — 2026-10-08

READY_FOR_PRE_QA. Same readiness rework, no repair/QA count increment. Root's gate
retained120s timeout is unchanged. Only tests/test_xr_interface_web_host.py changed:
explicit bound IPv4 TCP connection with unchanged localhost TLS SNI/hostname and CA
verification, exact Host/Origin and every test/assertion/real5s timeout. Before/after
probe15.063s→1.166s isolates localhost IPv6-first fallback delay. Full host11 suite
now{host['seconds']}s PASS versus123.562s. Final composition{counts['focused']}, JS{counts['javascript']} zero-skipped,
fullPython{counts['unittest']} PASS; all four required commands exit0. Source unchanged across
checks; other50 sources and original repair10/QA9 seals exact. Evidence appended only
under implementation/repair_10/timing_repair/. Checkpoint SHA
{comparison['checkpoint_sha256']}. No blocker, production/harness/authority/native/
browser/Git/gate change. Root reruns unchanged gate before independent QA.

'''.encode('utf-8')
assert b'### Cumulative10 Pre-QA test timing rework' not in before
after=before[:end]+addition+before[end:];manifest.write_bytes(after)
receipt=dict(before_sha256=hashlib.sha256(before).hexdigest(),after_sha256=hashlib.sha256(after).hexdigest(),only_section9_appended=True,
    previous_section9_preserved=True,prefix_before_section9_unchanged=after[:start]==before[:start],
    suffix_from_section10_unchanged=after[after.index(b'## 10. QA record',start):]==before[end:])
(OUT/'manifest-append-receipt.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8')
seal={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(OUT.iterdir()) if p.is_file() and p.name!='sealed_hashes.json'}
(OUT/'sealed_hashes.json').write_text(json.dumps(seal,indent=2)+'\n',encoding='utf-8')
print(json.dumps(dict(status='READY_FOR_PRE_QA',checkpoint_sha256=comparison['checkpoint_sha256'],source=source,counts=counts,host_seconds=host['seconds']),indent=2))
