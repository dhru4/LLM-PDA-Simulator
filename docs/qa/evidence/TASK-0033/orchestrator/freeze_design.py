from pathlib import Path
import json
import sys
sys.path.insert(0, str(Path.cwd()))
from tools.qa.qa_harness import sha256_json, pre_qa_obligation_digest

root = Path.cwd()
manifest = root / 'docs/tasks/active/TASK-0033-xr-task-08-demo-exe.md'
source = 'd7d791fe50f9b467a613b9a10db7fc0705ad678c'
scope = ['tools/xr_demo_launcher.py', 'tools/xr_demo_runtime.py', 'tools/xr_demo_kit_bootstrap.py',
         'tools/build_xr_demo_exe.py', 'tests/test_xr_demo_launcher.py', 'tests/test_xr_demo_packaging.py', 'docs/XR_DEMO_EXE.md']
obligations = []
def add(kind, target, **extra):
    obligations.append(dict(requirement_id='XR8-%03d' % (len(obligations)+1), verification_type=kind, target=target, required=True, **extra))
for target in scope:
    add('file_exists', target)
for target in ['discover:tests/test_xr_demo_launcher.py', 'discover:tests/test_xr_demo_packaging.py']:
    add('test_passes', target)
protected = json.loads((root/'docs/qa/evidence/TASK-0032/orchestrator/approved_scope_cycle15_warning.json').read_text())
for target in protected['modified'] + protected['added'] + ['docs/tasks/active/TASK-0032-xr-task-07-participant-interface.md', 'docs/XR_WEBXR_GOVERNANCE.md', 'scenes/highway_v4_physics.usda', 'tools/launch_kit1103.py', 'tools/qa/qa_harness.py']:
    add('path_unchanged', target, reference=source)
authority = 'Orchestrator /root approved XR8-R1 2026-10-13'
record = dict(schema='llm_pda_pre_qa_v1', task_id='TASK-0033', freeze_authority=authority, obligations=obligations)
anchor = dict(schema='llm_pda_pre_qa_anchor_v1', task_id='TASK-0033', task_revision='XR8-R1',
              trust_design_revision='PRE_QA_TRUST_V1', source_commit=source,
              researcher_approval_reference='XR8-REQUEST-20261013', obligations=obligations)
external = Path('C:/Users/Dhru/.codex/visualizations/2026/10/13/01a1366c-9c03-7440-a7bb-c6c8a1fe5848')
anchorpath = external/'task33-xr8-preqa-anchor.json'
anchorpath.write_text(json.dumps(anchor,indent=2)+'\n')
digest = sha256_json(anchor)
text = manifest.read_text()
text = text.replace('**Status:** RESEARCHING','**Status:** READY_FOR_IMPLEMENTATION')
start = text.index('### Frozen Pre-QA obligations')
end = text.index('## 7.', start)
text = text[:start]+f'''### Frozen Pre-QA obligations

**pre_qa_schema:** `llm_pda_pre_qa_v1`
**pre_qa_obligations_frozen:** YES
**pre_qa_freeze_authority:** {authority}
**pre_qa_task_revision:** `XR8-R1`
**pre_qa_source_commit:** `{source}`
**pre_qa_researcher_approval_reference:** `XR8-REQUEST-20261013`
**pre_qa_obligation_digest:** `{pre_qa_obligation_digest(record)}`

Approved read-only anchor: {anchorpath.as_posix()}
Canonical SHA256 is independently supplied by root handoff: {digest}. Implementation must not edit/regenerate the anchor.

```json
{json.dumps(record,indent=2)}
```

'''+text[end:]
text=text.replace('**Decision:** PENDING','**Decision:** APPROVED').replace('**Approved design revision:** N/A','**Approved design revision:** XR8-R1').replace('**Acceptance criteria frozen:** NO','**Acceptance criteria frozen:** YES')
text=text.replace('**expected_file_scope:** New files only, exact scope frozen after Research. TASK-0033 manifest/evidence administrative.', '**expected_file_scope:** '+', '.join(scope)+'. TASK-0033 manifest/evidence and ignored dist/build outputs administrative. No existing production/source changes.')
text=text.replace('## 9. Implementation record', '''Research design windows_demo_launcher_design_r1.md approved. Omit optional QR to avoid dependency. Use external source-root dynamic imports, original strict TLS/server/launch validators, fresh private config copies without original template overwrite, no default catalog/context, scalar local read-only bootstrap and owned post_quit. Package allowlist only new launcher/runtime code; Kit bootstrap external new source. New external profile example may be documented inline in XR_DEMO_EXE.md. Preserve all baseline files. Native acceptance is launcher-focused zero-trial; eligible unchanged Task7 successes may be reused; Task7 unresolved Confirm remains unresolved and out of scope. No Quest hardware claim.

## 9. Implementation record''')
manifest.write_text(text)
(root/'docs/qa/evidence/TASK-0033/orchestrator/design_approval.json').write_text(json.dumps(dict(source_commit=source, scope=scope, anchor=str(anchorpath), expected_anchor_digest=digest),indent=2)+'\n')
print(json.dumps(dict(obligations=len(obligations), expected_anchor_digest=digest)))
