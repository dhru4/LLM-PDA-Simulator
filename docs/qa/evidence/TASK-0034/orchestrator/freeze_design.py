from pathlib import Path
import json
import sys
sys.path.insert(0, str(Path.cwd()))
from tools.qa.qa_harness import sha256_json, pre_qa_obligation_digest

root = Path.cwd()
manifest = root / 'docs/tasks/active/TASK-0034-xr-task-08-dynamic-lan.md'
source = 'd7d791fe50f9b467a613b9a10db7fc0705ad678c'
scope = ['tools/xr_demo_lan.py', 'tools/xr_demo_runtime.py', 'tools/build_xr_demo_exe.py',
         'tests/test_xr_demo_lan.py', 'tests/test_xr_demo_launcher.py', 'tests/test_xr_demo_packaging.py', 'docs/XR_DEMO_EXE.md']
obligations = []
def add(kind, target, **extra):
    obligations.append(dict(requirement_id='XR8-LAN-%03d' % (len(obligations)+1), verification_type=kind, target=target, required=True, **extra))
for target in scope:
    add('file_exists', target)
for target in ['discover:tests/test_xr_demo_lan.py', 'discover:tests/test_xr_demo_launcher.py', 'discover:tests/test_xr_demo_packaging.py']:
    add('test_passes', target)
old_anchor = json.loads(Path('C:/Users/Dhru/.codex/visualizations/2026/10/13/01a1366c-9c03-7440-a7bb-c6c8a1fe5848/task33-xr8-preqa-anchor.json').read_text(encoding='utf-8'))
assert sha256_json(old_anchor) == 'ebc49a3cc74424446941acc7d8cc945da83fa484a1d4ecc99a79e5636552bcde'
for obligation in old_anchor['obligations']:
    if obligation['verification_type'] == 'path_unchanged':
        add('path_unchanged', obligation['target'], reference=source)
authority = 'Orchestrator /root approved XR8-LAN-R1 2026-10-13; researcher additional-cycle LAN-only scope'
record = dict(schema='llm_pda_pre_qa_v1', task_id='TASK-0034', freeze_authority=authority, obligations=obligations)
anchor = dict(schema='llm_pda_pre_qa_anchor_v1', task_id='TASK-0034', task_revision='XR8-LAN-R1',
              trust_design_revision='PRE_QA_TRUST_V1', source_commit=source,
              researcher_approval_reference='XR8-ADDITIONAL-CYCLE-20261013-LAN-ONLY', obligations=obligations)
anchorpath = Path('C:/Users/Dhru/.codex/visualizations/2026/10/13/01a1366c-9c03-7440-a7bb-c6c8a1fe5848/task34-xr8-lan-preqa-anchor.json')
with anchorpath.open('x', encoding='utf-8') as stream:
    stream.write(json.dumps(anchor, indent=2) + '\n')
digest = sha256_json(anchor)
text = manifest.read_text(encoding='utf-8')
start, end = text.index('### Frozen Pre-QA obligations'), text.index('## 7.')
text = text[:start] + f'''### Frozen Pre-QA obligations

**pre_qa_schema:** `llm_pda_pre_qa_v1`
**pre_qa_obligations_frozen:** YES
**pre_qa_freeze_authority:** {authority}
**pre_qa_task_revision:** `XR8-LAN-R1`
**pre_qa_source_commit:** `{source}`
**pre_qa_researcher_approval_reference:** `XR8-ADDITIONAL-CYCLE-20261013-LAN-ONLY`
**pre_qa_obligation_digest:** `{pre_qa_obligation_digest(record)}`

Approved read-only anchor: {anchorpath.as_posix()}
Canonical SHA256 supplied independently by root handoff: {digest}.
Implementation must not edit/regenerate anchor or weaken obligations.

```json
{json.dumps(record, indent=2)}
```

''' + text[end:]
text = text.replace('**Status:** RESEARCHING', '**Status:** READY_FOR_IMPLEMENTATION')
text = text.replace('**Decision:** PENDING', '**Decision:** APPROVED').replace('**Approved design revision:** N/A', '**Approved design revision:** XR8-LAN-R1').replace('**Acceptance criteria frozen:** NO', '**Acceptance criteria frozen:** YES')
text = text.replace('**expected_file_scope:** Task8 runtime/build/docs, focused tests, optional new Task8 network helper; exact list frozen before Implementation. TASK0034 manifest/evidence administrative.', '**expected_file_scope:** ' + ', '.join(scope) + '. TASK0034 manifest/evidence and ignored build/dist administrative. GUI/bootstrap and all original Task33 history protected.')
text = text.replace('## 9. Implementation record', 'Approved Research dynamic_lan_design_r1.md: ctypes native physical adapter selection, RFC1918 only; explicit v2 dynamic profile with pinned external mkcert and preexisting private CA; fresh per-run leaf and coherent copies, unchanged v1 static semantics. No GUI/bootstrap/lifecycle/reopening changes. No trust install/download. Freeze scope and validate real IP/TLS/authenticated zero-trial connection, with changed-IP behavior tested without modifying host network.\n\n## 9. Implementation record')
manifest.write_text(text, encoding='utf-8')
with (root / 'docs/qa/evidence/TASK-0034/orchestrator/design_approval.json').open('x', encoding='utf-8') as stream:
    stream.write(json.dumps(dict(source_commit=source, scope=scope, anchor=str(anchorpath), expected_anchor_digest=digest), indent=2)+'\n')
print(json.dumps(dict(obligations=len(obligations), expected_anchor_digest=digest)))
