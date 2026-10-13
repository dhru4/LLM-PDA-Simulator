"""Seal three-file implementation handoff; never runs a readiness gate or native QA."""
import hashlib,json,re
from pathlib import Path
OUT=Path(__file__).resolve().parent;ROOT=OUT.parents[6]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
results=json.loads((OUT/'results.json').read_text(encoding='utf-8'))
comparison=json.loads((OUT/'comparison.json').read_text(encoding='utf-8'))
assert len(results)==6 and all(row['exit']==0 for row in results)
assert comparison['validation_bytes_unchanged'] and comparison['unaffected48_unchanged']
checkpoint=json.loads((OUT/'checkpoint-after.json').read_text(encoding='utf-8'))
for name,info in checkpoint['files'].items():assert sha(ROOT/name)==info['sha256'],name
counts={name:int(re.search(r'Ran (\d+) tests',(OUT/(name+'-final.log')).read_text(encoding='utf-8')).group(1)) for name in ('focused','unittest')}
js=(OUT/'javascript-final.log').read_text(encoding='utf-8')
counts['javascript']=int(re.search(r'# tests (\d+)',js).group(1))
assert '# fail 0' in js and '# skipped 0' in js
paths=comparison['changed_paths'];hashes={name:checkpoint['files'][name]['sha256'] for name in paths}
report=f'''# Cycle11 approved gui/layers contract correction

READY_FOR_PRE_QA. Exactly three source/test files changed; the other48 source hashes
are byte-exact against prior checkpoint9c6217cdc002b29187a74ba6180ca7e013843540a14319af2b39bf28c1d86f3c.
No native/browser execution, gate, Git, authority, vendor or scientific change.

The trusted gui/layers path alone uses public typed string-array clearing and a
bounded semantic snapshot: missing, existing empty DICTIONARY, or exact copied
string entries. Missing readback never becomes owned empty. Prior arrays accept
only exact list/tuple strings within64 entries/256 UTF8 bytes each/16KiB aggregate.
Other settings keep their existing writes/comparisons and trusted paths. Public
carb.dictionary is explicitly supplied by normal extension composition.

Ownership is marked before typed write and verified only on existing empty
fingerprint. A partial or failed write without a verified fingerprint retains
failure/ownership evidence. Cleanup restores missing/empty/nonempty snapshots
with destroy or typed writes only while the exact owned fingerprint remains.
Valid foreign missing/nonempty state is preserved; malformed foreign inspection
fails closed without destroying the unknown tree. A same-effective-empty foreign
write is indistinguishable from unchanged effective state; no writer attribution.

Added separate copied exact10-field failure_details/get_media_failure_details.
It latches the first setting ordinal/operation and safe type/count facts separately
from the first cleanup phase/restore ordinal/allowlisted exception name. No paths,
values/messages/stacks escape. Existing six-field status and five-field diagnostics
remain unchanged. Render barrier remains the same public method and5second bound;
no lifecycle retry, extra service, profile fallback or shutdown redesign.

Added all eight approved named tests in the existing composition module, with a
faithful adapter for generic empty writes missing versus typed empty DICTIONARY.
Coverage includes foreign/malformed/mixed/oversized state, failed typed write and
restore, primary/cleanup separation, cancellation/timeout at all cleanup phases,
bounded fresh-copy accessors and prior frozen render/lifecycle behavior. Existing
tests changed only to supply public dictionary dependencies and the truthful GUI
representation; scalar/ownership assertions remain.

Final frozen-byte verification:

- Composition: {counts['focused']} tests PASS (all8 new names).
- JavaScript: {counts['javascript']} PASS, no failures/skips.
- Full Python: {counts['unittest']} tests PASS.
- Project validator, USD validator, extension build: PASS.
- All six command exits0; exact commands/timings/log hashes in results.json.

Source checkpoint validation-start/after is identical:
`{comparison['checkpoint_sha256']}`.
The exact scoped diff and hash-verified prior bytes are retained. Prior bytes were
reconstructed from immutable repair10 before-files plus its archived unified diff,
then checked against the already-saved original51 checkpoint. One evidence-parser
newline preflight error occurred before checks; corrected without source changes,
recorded in validation-preflight-01.log. Raw focused/final logs are preserved.

QA10's77 sealed artifacts and prior diagnostic seals41/50/51 remain unchanged.
The22 native diagnostic observations were already sealed before this production
repair; they are not fresh verification of this code. Their owner-assisted Don't
Save shutdown and incomplete process inventory remain explicitly recorded.

Root must run the unchanged105-obligation gate using its independent authority,
then independent native QA. Fresh settings/profile/restore and cleanup diagnosis,
QA8 authenticated signaling/decoded both-eye participant flow, and separate Meta
validation remain open. No implementation/native QA approval is claimed.

## Exact changed file SHA-256

'''+ '\n'.join(f'- `{name}`: `{digest}`' for name,digest in hashes.items())+'\n'
(OUT/'report.md').write_text(report,encoding='utf-8',newline='\n')
manifest=ROOT/'docs/tasks/active/TASK-0032-xr-task-07-participant-interface.md'
before=manifest.read_bytes();start=before.index(b'## 9. Implementation record');end=before.index(b'## 10. QA record',start)
addition=f'''### Cycle11 gui/layers production correction ready for Pre-QA - 2026-10-08

READY_FOR_PRE_QA. Exactly media.py, adjacent extension.py and composition tests
changed; other48 source hashes unchanged. Trusted GUI collection uses typed clear,
bounded public Item snapshots/verified owned fingerprint/conditional typed restore.
Missing never means owned empty; foreign/malformed state preserved failclosed.
Separate copied exact10-field native failure accessor latches primary and cleanup
facts independently; status6/diagnostics5/scalars/5s barrier unchanged. All8 approved
new named cases added. Final composition{counts['focused']}, JS{counts['javascript']} zero-skipped, fullPython{counts['unittest']}
PASS; all four required commands exit0. Source unchanged throughout validation.
Checkpoint SHA{comparison['checkpoint_sha256']}.
Raw logs/scoped diff/exact prior bytes/hashes/report under implementation/repair_11/
production/. QA77 and diagnostic seals41/50/51 preserved. No native/browser/gate/Git
execution. Root gate and independent full native/signaling/Meta QA remain required;
the prior22-row diagnostic does not validate repaired runtime code or shutdown.

'''.encode('utf-8')
after=before[:end]+addition+before[end:];manifest.write_bytes(after)
(OUT/'manifest-append.json').write_text(json.dumps(dict(only_section9_appended=True,prefix_unchanged=after[:start]==before[:start],suffix_unchanged=after[after.index(b'## 10. QA record',start):]==before[end:]),indent=2),encoding='utf-8')
seal={p.name:sha(p) for p in sorted(OUT.iterdir()) if p.is_file() and p.name!='sealed_hashes.json'}
(OUT/'sealed_hashes.json').write_text(json.dumps(seal,indent=2)+'\n',encoding='utf-8')
print(json.dumps(dict(status='READY_FOR_PRE_QA',checkpoint_sha256=comparison['checkpoint_sha256'],counts=counts,changed=hashes,seal_sha256=sha(OUT/'sealed_hashes.json')),indent=2))
