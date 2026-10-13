"""Seal repair receipts and append only the assigned implementation section."""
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
focused=re.search(r'Ran (\d+) tests',logs['focused']).group(1)
total=re.search(r'Ran (\d+) tests',logs['unittest']).group(1)
javascript=re.search(r'# tests (\d+)',logs['javascript']).group(1)
assert re.search(r'# fail 0\b',logs['javascript']) and re.search(r'# skipped 0\b',logs['javascript'])
changed='\n'.join(f"- `{name}`: `{checkpoint['files'][name]['sha256']}` ({checkpoint['files'][name]['bytes']} bytes)." for name in comparison['changed_paths'])
report=f'''# TASK-0032 cycle7 implementation — CSP compatibility

READY_FOR_PRE_QA. Same final cumulative cycle7 / conditional1of1; no new repair allocation.

## Exact approved change

Only `tools/serve_xr_participant.py` and `tests/test_xr_interface_web_host.py` changed.
The production byte comparison proves the sole change is adding ` data:` to the
existing connect-src directive. Every other production byte, security header,
network destination, route, authentication and proxy bound is unchanged.
The other49 candidate sources, including the pinned vendor, remain identical to
repair05 checkpoint `2e11b4133570e9c1d9fdfe665ef60e44bb5c0b43d626f3a993544ebe70df5ab1`.

This explicitly approved scheme-wide local Fetch allowance cannot constrain MIME,
payload length or literal hash. It adds no remote network destination or script
permission. The pinned SDK's embedded AVIF Fetch requires connect-src data:.
The prior observed failure is consistent with this source/standards mismatch;
an explicit browser CSP violation event was not captured. No browser/native attempt
was made here, and these results do not establish SDK streaming or decoded media.

## Regression and fresh validation

The existing enrollment/cookie/bootstrap test retains its original auth, one-use,
origin, bound and privacy assertions and now checks the complete actual TLS CSP,
duplicate directives, every security header and cookie attributes for both normal
and development configurations. Enrollment, page and bootstrap policies match.
The added pinned-probe test uses actual verified-TLS served SDK bytes and policy,
checks the SDK hash, literal hash/length, ASCII data scheme, AVIF MIME, no authority,
and valid embedded base64. It does not simulate browser Fetch or decoding.

Before the production edit, the strengthened suite ran7 tests and failed4 subtests
(both security cases in both profiles), all for the missing data: token. The raw
`focused-before.log` and original two file bodies are retained. After the fix:

- Focused web-host suite: {focused} tests PASS, exit0.
- Existing and Task7 JavaScript: {javascript} tests PASS, zero skipped, exit0.
- `python tools/validate_project.py`: PASS, exit0.
- `python tools/validate_usd_paths.py scenes/highway_v4_physics.usda`: PASS, exit0.
- `python -m unittest discover -s tests -v`: {total} tests PASS, exit0.
- `python tools/build_extension.py`: PASS, exit0.

All fresh commands, durations and raw log hashes are in results.json. The Python
runtime was the existing primary Python3.12; tests set XR_GATEWAY_WEBSOCKETS_PATH
to the installed pinned websockets12 pip_prebundle before construction. Narrow
execution elevation permitted that dependency and owned loopback TLS fixtures.
No tests, authority, vendor, settings, runtime, trust or scientific semantics changed
outside the two approved paths. No Git operation or native/browser QA was performed.

## Sealed source and preservation

51-file before/after validation checkpoint SHA256:
`{comparison['checkpoint_sha256']}`. Checkpoint bytes match across all final checks.

{changed}

All71 QA resume artifacts and their existing seal were independently hash-verified
before and after this repair. Seal remains
`fc974a433b870982bd676b51dd52732d8dff6d52dd2b8a221d26d87a47e2e8af`.
No previous evidence was overwritten. `scoped.diff`, original checkpoint/file
bodies, comparison.json and before-verification.json retain exact scope provenance.
The frozen105 obligations and external anchor were neither edited nor executed.
Root alone runs the unchanged deterministic gate, then independently routes QA.
'''
(OUT/'report.md').write_text(report,encoding='utf-8',newline='\n')
manifest=ROOT/'docs/tasks/active/TASK-0032-xr-task-07-participant-interface.md'
before=manifest.read_bytes();start=before.index(b'## 9. Implementation record');end=before.index(b'## 10. QA record',start)
addition=f'''### Final cycle7 scoped CSP implementation handoff — 2026-10-08

READY_FOR_PRE_QA. Same cumulative7 / conditional1of1, no new count. Root-approved
Research design SHA1ea1d7975cf880dbafd7d76f2c54c3d8bc7d207b62700443b100f4abe22fc62f
implemented in exactly tools/serve_xr_participant.py and tests/test_xr_interface_web_host.py.
Production bytes differ only by adding data: to the existing connect-src; the other49
candidate files and all71 sealed QA resume artifacts remain exact. This is the approved
scheme-wide local Fetch allowance, not a browser/streaming acceptance claim.
Both normal/development configurations have live verified-TLS exact-policy, cookie,
auth/privacy and pinned SDK/probe coverage. Before-fix missing-token regression retained;
final focused{focused}, JavaScript{javascript} (zero skipped), fullPython{total} PASS. All four
required repository commands exit0; raw logs and exact scoped diff are retained in
docs/qa/evidence/TASK-0032/implementation/repair_07/. No native/browser execution or Git.
51-file before/after validation checkpoint SHA{comparison['checkpoint_sha256']}.
Source frozen; no blocker. Root frozen gate and independent QA remain required.

'''.encode('utf-8')
assert b'### Final cycle7 scoped CSP implementation handoff' not in before
after=before[:end]+addition+before[end:]
manifest.write_bytes(after)
receipt=dict(before_sha256=hashlib.sha256(before).hexdigest(),after_sha256=hashlib.sha256(after).hexdigest(),
             only_section9_appended=True,previous_section9_preserved=True,
             prefix_before_section9_unchanged=after[:start]==before[:start],
             suffix_from_section10_unchanged=after[after.index(b'## 10. QA record',start):]==before[end:])
(OUT/'manifest-append-receipt.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8')
seal={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(OUT.iterdir()) if p.is_file() and p.name!='sealed_hashes.json'}
(OUT/'sealed_hashes.json').write_text(json.dumps(seal,indent=2)+'\n',encoding='utf-8')
print(json.dumps(dict(status='READY_FOR_PRE_QA',checkpoint_sha256=comparison['checkpoint_sha256'],focused=focused,javascript=javascript,python=total,source_hashes={p:checkpoint['files'][p] for p in comparison['changed_paths']},manifest=receipt),indent=2))
