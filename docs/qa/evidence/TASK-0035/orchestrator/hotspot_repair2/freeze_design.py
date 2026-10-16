from pathlib import Path
import json,sys
sys.path.insert(0,str(Path.cwd()))
from tools.qa.qa_harness import sha256_json,pre_qa_obligation_digest
root=Path.cwd();out=Path(__file__).resolve().parent
external=Path('C:/Users/Dhru/.codex/visualizations/2026/10/13/01a1366c-9c03-7440-a7bb-c6c8a1fe5848')
old=json.loads((external/'task35-xr8-hotspot-repair1-preqa-anchor.json').read_text())
assert sha256_json(old)=='30a106352e80af4a28b01681112e38af1612e22b5cd59e400e17e3b686a9036d'
obligations=list(old['obligations'])
names=['test_render_initial_missing_target_waits_without_starting_task','test_render_initial_handle_zero_is_valid','test_render_initial_target_becomes_available_starts_once','test_render_initial_target_timeout_remains_not_ready','test_render_foreign_context_or_stage_is_terminal','test_render_target_change_after_admission_is_terminal_without_retry','test_render_coroutine_failure_records_finite_target_diagnostic','test_render_stop_during_initial_wait_creates_no_task']
for name in names:
    obligations.append(dict(requirement_id='XR8-REPAIR2-%03d'%len(obligations),verification_type='test_exists',target='tests/test_xr_demo_launcher.py#'+name,required=True))
authority='Orchestrator /root approved XR8-HOTSPOT-REPAIR2 2026-10-14; researcher startup/QA three-cycle resume'
source='d7d791fe50f9b467a613b9a10db7fc0705ad678c'
record=dict(schema='llm_pda_pre_qa_v1',task_id='TASK-0035',freeze_authority=authority,obligations=obligations)
anchor=dict(schema='llm_pda_pre_qa_anchor_v1',task_id='TASK-0035',task_revision='XR8-HOTSPOT-REPAIR2',trust_design_revision='PRE_QA_TRUST_V1',source_commit=source,researcher_approval_reference='XR8-HOTSPOT-REPAIR-20261014',obligations=obligations)
target=external/'task35-xr8-hotspot-repair2-preqa-anchor.json'
with target.open('x',encoding='utf8') as stream:stream.write(json.dumps(anchor,indent=2)+'\n')
digest=sha256_json(anchor)
manifest=root/'docs/tasks/active/TASK-0035-xr-task-08-quest-reachability.md'
text=manifest.read_text(encoding='utf8');start,end=text.index('### Frozen Pre-QA obligations'),text.index('## 7.')
block=f'''### Frozen Pre-QA obligations

Current repair scope is sections24-25. Prior anchors and before-manifest bytes
remain preserved; this renewed authority erases no prior evidence.

**pre_qa_schema:** `llm_pda_pre_qa_v1`
**pre_qa_obligations_frozen:** YES
**pre_qa_freeze_authority:** {authority}
**pre_qa_task_revision:** `XR8-HOTSPOT-REPAIR2`
**pre_qa_source_commit:** `{source}`
**pre_qa_researcher_approval_reference:** `XR8-HOTSPOT-REPAIR-20261014`
**pre_qa_obligation_digest:** `{pre_qa_obligation_digest(record)}`

Approved read-only anchor: {target.as_posix()}
Expected canonical SHA256 independently supplied by Orchestrator: {digest}.
Never regenerate the anchor or obtain the expected digest from candidate contents.

```json
{json.dumps(record,indent=2)}
```

'''
text=text[:start]+block+text[end:]
text=text.replace('**Status:** RESEARCHING','**Status:** IMPLEMENTING',1)
text+='''
## 25. Approved repair2/3: initial native viewport qualification

APPROVED research/hotspot_repair2_design.md. Exact three-file production scope:
tools/xr_demo_kit_bootstrap.py; tests/test_xr_demo_launcher.py; docs/XR_DEMO_EXE.md.
Protect all other sources, especially runtime lease recovery/hotspot/LAN/GUI/build
and original participant/media/gateway/science; preserve all completed evidence.

Wait only for genuinely absent initial viewport/context/id/handle before the one
original targeted-frame task, under existing startup deadline. Handle zero is valid.
Require coherent default context and owned stage/object/root, then retain target
and recheck at task entry. Getter/malformed/foreign/admitted-target-change/task
failure remains terminal; never retry or relatch after task admission. Readiness
still requires actual two targeted NEW_FRAME events and fresh native facts.
Finite presence/equality/phase/allowlisted exception diagnostics only; no raw
objects/IDs/handles/paths/exception text/settings/secrets. Keep sticky failure and
strict original cleanup, timeout and quarantine semantics unchanged.

Add eight named frozen original-coroutine tests plus faithful late-initialization,
handle-zero, getter failure and redaction coverage. Run normal four checks/focused
tests, preserve48b231 candidate before rebuilding, return exact receipts and frozen
sources. Implementation may not launch native, mutate profiles or install the EXE.
Root independently gates91 obligations and admits candidate for independent QA.

QA reuses eligible proven legacy recovery from repair1 (actual old lease now
archived) and verifies old run/archive preservation; do not recreate a stale lease.
Required fresh native target/readiness/IP-SAN/HTTPS/WSS/public auth/EMPTY/paused,
normal cleanup and second launch remain live obligations. No trial or Task7 retest,
stop-during-load, manual intervention, forced shutdown or architecture change.
Repair counter2/3. QA harness errors uncounted; no third repair without a new FAIL
and root routing. Commit/push conditional on full current QA PASS; no merge/tag.
'''
manifest.write_text(text,encoding='utf8')
approval=dict(design='XR8-HOTSPOT-REPAIR2',anchor=str(target),expected_canonical_sha256=digest,obligations=len(obligations),repair_counter='2/3',source_commit=source)
with (out/'design_approval.json').open('x',encoding='utf8') as stream:stream.write(json.dumps(approval,indent=2)+'\n')
print(json.dumps(approval))
