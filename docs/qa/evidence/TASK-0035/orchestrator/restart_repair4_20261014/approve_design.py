from pathlib import Path
import hashlib,json,re,subprocess,sys
sys.path.insert(0,str(Path.cwd()))
from tools.qa.qa_harness import sha256_json,pre_qa_obligation_digest
root=Path.cwd();out=Path(__file__).resolve().parent
external=Path('C:/Users/Dhru/.codex/visualizations/2026/10/13/01a1366c-9c03-7440-a7bb-c6c8a1fe5848')
digest=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
oldpreserve=external/'task35-restart-repair1-20261014-preservation.json'
assert digest(oldpreserve)=='927b25f19f345d6d9d7868c982477831dd5bff17ba5efd944c1097ff4c01dbf9'
protected=json.loads(oldpreserve.read_text(encoding='utf8'))['protected_files']
for name,expected in protected.items():assert digest(root/name)==expected,name
before=json.loads((out/'authorization.json').read_text(encoding='utf8'))
for name,expected in before['source_sha256'].items():assert digest(root/name)==digest(out/'before'/name)==expected,name
scope=['tools/xr_demo_runtime.py','tools/xr_demo_launcher.py','tests/test_xr_demo_launcher.py','docs/XR_DEMO_EXE.md']
manifest_name='docs/tasks/active/TASK-0035-xr-task-08-quest-reachability.md'
for name in subprocess.check_output(['git','ls-files','-z']).decode().split('\0'):
    if name and name!=manifest_name and name not in scope:protected[name]=digest(root/name)
evidence=root/'docs/qa/evidence/TASK-0035'
for path in evidence.rglob('*'):
    if path.is_file() and '__pycache__' not in path.parts and path.suffix not in {'.pyc','.pyo'}:
        protected[path.relative_to(root).as_posix()]=digest(path)
for name in scope:protected.pop(name,None)
preserve=external/'task35-restart-repair4-20261014-preservation.json'
with preserve.open('x',encoding='utf8') as stream:stream.write(json.dumps(dict(protected_files=protected,approved_scope=scope,source_before=before['source_sha256']),indent=2)+'\n')
design=(evidence/'research/restart_repair4_20261014/design.md').read_text(encoding='utf8')
names=re.findall(r'^\d+\. `(test_[a-z_]+)`',design,re.M);assert len(names)==10
old=json.loads((external/'task35-xr8-restart-repair3-20261014-anchor.json').read_text(encoding='utf8'))
assert sha256_json(old)=='d08945aeccfb479260c35bdb2ba754ad33b9f528bdeab350a914c74baaa715ea'
obligations=old['obligations']+[dict(requirement_id=f'XR8-RESTART4-{i:03}',verification_type='test_exists',target='tests/test_xr_demo_launcher.py#'+name,required=True) for i,name in enumerate(names,1)]
anchor=dict(old,task_revision='XR8-RESTART-REPAIR4-20261014',researcher_approval_reference='XR8-EXPLICIT-ONE-EXTRA-CYCLE4-20261014',obligations=obligations)
target=external/'task35-xr8-restart-repair4-20261014-anchor.json'
with target.open('x',encoding='utf8') as stream:stream.write(json.dumps(anchor,indent=2)+'\n')
expected=sha256_json(anchor);authority='Orchestrator /root section36 approved one expressly authorized additional cycle4'
record=dict(schema='llm_pda_pre_qa_v1',task_id='TASK-0035',freeze_authority=authority,obligations=obligations)
manifest=root/manifest_name
with (out/'manifest_before_design.md').open('xb') as stream:stream.write(manifest.read_bytes())
text=manifest.read_text(encoding='utf8');start,end=text.index('### Frozen Pre-QA obligations'),text.index('## 7.')
text=text[:start]+f'''### Frozen Pre-QA obligations

Current authority is section36 explicit extra cycle4, four-file scope. Historical
repair3 FAIL and all earlier anchors remain preserved.

**pre_qa_schema:** `llm_pda_pre_qa_v1`
**pre_qa_obligations_frozen:** YES
**pre_qa_freeze_authority:** {authority}
**pre_qa_task_revision:** `{anchor['task_revision']}`
**pre_qa_source_commit:** `{anchor['source_commit']}`
**pre_qa_researcher_approval_reference:** `{anchor['researcher_approval_reference']}`
**pre_qa_obligation_digest:** `{pre_qa_obligation_digest(record)}`

Approved anchor: {target.as_posix()}
Independently supplied expected canonical SHA256: {expected}.
Never derive expected digest from candidate-controlled contents.

```json
{json.dumps(record,indent=2)}
```

'''+text[end:]
text=text.replace('**Status:** RESEARCHING','**Status:** IMPLEMENTING',1)
text+='''
## 36. Approved cycle4 remedy — measured status-open collision

Root approves research/restart_repair4_20261014/design.md including its high-resolution
clock addendum. Source-faithful controlled probes reproduce CreateFileW read-open
errors2/32 during successful ReplaceFileW publications, reaching the same
read_status->None->status_invalid shutdown path. Native exact2vs32 was not recorded;
that incident-level distinction remains UNKNOWN. Schema/time/identity were not
reached in the controlled failures. No unrelated media/health inference is made.

Only tools/xr_demo_runtime.py, tools/xr_demo_launcher.py (finite diagnostic allowlist),
tests/test_xr_demo_launcher.py and docs/XR_DEMO_EXE.md may change. Bootstrap/publisher,
GUI controls/timers, lease, hotspot/LAN, TLS/auth/expiry, protocol/media/science/Task7
remain protected. Scope does not authorize another transport or lifecycle system.

Only CreateFileW errors2/32 may reacquire within25ms total QPC/perf_counter deadline,
max8 attempts, waits up to2ms. Check every additional attempt/wait and reject/close
late successful acquisition. No retry of other errors or post-open/read/parse/
validation; no cached healthy fallback. Fresh complete bounded status must still
pass unchanged exact identity/schema/types and0..5s wall-age policy. Persistent
missing/sharing conflict exhausts and fails closed. Worker latency stays bounded
by this acquisition allowance plus OS scheduling; ordinary Stop semantics stay.

Existing optional stopping receipt gets only finite exact-read rejection facts,
before cleanup, with original first reason/generation retained. No default logger,
UI or new output file. Ten named obligations added to prior106, total116. Prototype
QPC qualification1294writes/12649reads/872collisions had0invalid and max3.6041ms.
This supports remedy selection but does not substitute for independent nativeQA.

Implementation preserves old candidate/build, runs focused/full four required
checks, frozen gate and unchanged pinned build, then freezes exact sources/EXE.
No native/install/private/network/Git action by Implementation. Root gates/installs
then delegates QA. QA qualifies actual concurrent acquisition and exact rejection
receipt/observer, performs same-window three connected holds60/240/120s with actual
Start/Stop controls, validates current hotspot/SAN/HTTPS/WSS and normal cleanup,
preserves prior files with correctly compared in-memory hashes, no trial/Quest
manual retest. Initial capture/harness errors remain uncounted. This is the ONE
additional cumulative cycle4; actual implementation FAIL stops again for human
review, no cycle5 inferred. Commit/push only after currentQA PASS; no merge/tag.
'''
manifest.write_text(text,encoding='utf8')
receipt=dict(anchor=str(target),expected_canonical_sha256=expected,obligations=len(obligations),preservation=str(preserve),preservation_sha256=digest(preserve),protected_files=len(protected),approved_scope=scope,cumulative_cycle=4,additional_cycles_authorized=1)
with (out/'design_approval.json').open('x',encoding='utf8') as stream:stream.write(json.dumps(receipt,indent=2)+'\n')
print(json.dumps(receipt))
