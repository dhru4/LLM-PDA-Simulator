from pathlib import Path
import json,sys
sys.path.insert(0,str(Path.cwd()))
from tools.qa.qa_harness import sha256_json,pre_qa_obligation_digest
root=Path.cwd();out=Path(__file__).resolve().parent
external=Path('C:/Users/Dhru/.codex/visualizations/2026/10/13/01a1366c-9c03-7440-a7bb-c6c8a1fe5848')
old=json.loads((external/'task35-xr8-hotspot-preqa-anchor.json').read_text(encoding='utf-8'))
assert sha256_json(old)=='fc077647bd4fa3dbc7cfbf79756350541e07679a761e0427e6ec1eba1406158a'
obligations=list(old['obligations'])
def add(kind,target):
    obligations.append(dict(requirement_id='XR8-REPAIR1-%03d'%len(obligations),verification_type=kind,target=target,required=True))
add('file_exists','tools/xr_demo_kit_bootstrap.py')
names=['test_dead_legacy_lease_archived_without_changing_run','test_live_reused_or_unqueryable_owner_blocks_recovery','test_ambiguous_child_or_listener_blocks_recovery','test_recovery_rechecks_lease_under_os_mutex','test_abandoned_mutex_does_not_prove_stale_lease','test_new_lease_records_process_creation_and_child_identity','test_cleanup_never_deletes_archived_lease_or_prior_run','test_native_readiness_waits_original_render_completion','test_render_wait_timeout_or_target_change_blocks_ready','test_stop_cancels_only_wrapper_render_wait','test_drain_failure_records_bounded_original_public_facts']
for name in names:add('test_exists','tests/test_xr_demo_launcher.py#'+name)
authority='Orchestrator /root approved XR8-HOTSPOT-REPAIR1 2026-10-14; researcher startup/QA three-cycle resume'
source='d7d791fe50f9b467a613b9a10db7fc0705ad678c'
record=dict(schema='llm_pda_pre_qa_v1',task_id='TASK-0035',freeze_authority=authority,obligations=obligations)
anchor=dict(schema='llm_pda_pre_qa_anchor_v1',task_id='TASK-0035',task_revision='XR8-HOTSPOT-REPAIR1',trust_design_revision='PRE_QA_TRUST_V1',source_commit=source,researcher_approval_reference='XR8-HOTSPOT-REPAIR-20261014',obligations=obligations)
target=external/'task35-xr8-hotspot-repair1-preqa-anchor.json'
with target.open('x',encoding='utf-8') as stream:stream.write(json.dumps(anchor,indent=2)+'\n')
digest=sha256_json(anchor)
manifest=root/'docs/tasks/active/TASK-0035-xr-task-08-quest-reachability.md'
text=manifest.read_text(encoding='utf-8');start,end=text.index('### Frozen Pre-QA obligations'),text.index('## 7.')
block=f'''### Frozen Pre-QA obligations

Current repair scope is sections21-22. Prior anchors and pre-repair manifest bytes
remain preserved; no prior QA claim is erased by this renewed authority.

**pre_qa_schema:** `llm_pda_pre_qa_v1`
**pre_qa_obligations_frozen:** YES
**pre_qa_freeze_authority:** {authority}
**pre_qa_task_revision:** `XR8-HOTSPOT-REPAIR1`
**pre_qa_source_commit:** `{source}`
**pre_qa_researcher_approval_reference:** `XR8-HOTSPOT-REPAIR-20261014`
**pre_qa_obligation_digest:** `{pre_qa_obligation_digest(record)}`

Approved read-only anchor: {target.as_posix()}
Expected canonical SHA256 independently supplied by Orchestrator: {digest}.
Never regenerate this anchor or obtain the expected hash from candidate contents.

```json
{json.dumps(record,indent=2)}
```

'''
text=text[:start]+block+text[end:]
text=text.replace('**Status:** RESEARCHING','**Status:** IMPLEMENTING',1)
text+='''
## 22. Approved repair1/3 and exact implementation handoff

APPROVED research/hotspot_repair1_design.md. Five-file production/test/doc scope:
tools/xr_demo_runtime.py; tools/xr_demo_kit_bootstrap.py;
tests/test_xr_demo_launcher.py; tests/test_xr_demo_packaging.py; docs/XR_DEMO_EXE.md.
This explicitly authorizes narrow launcher bootstrap changes previously protected
by the r2 boundary; no original participant/media/gateway/core lifecycle changes.
Hotspot/LAN selectors/tests, build tool, launcher GUI and all prior evidence stay
unchanged. Parent owns current manifest/evidence, immutable new anchor and install.

Implement OS process-owned acquisition mutex keyed by canonical private run root;
no stale lockfile or new lifecycle system. Strict dead-ownership checks permit
archival of only an exact stale lease; retain the previous private run byte-for-byte.
Live/reused/unqueryable PID, contradictory/missing child identity, access denial,
listener/conflicting pinned process or changed lease remains blocked. Atomically
record new launcher/child creation identities. No forced termination or adoption.
Do not manually clear the current old lease: the repaired EXE must exercise actual
safe recovery during independent QA. No private setup/profile mutation by Implementation.

Reuse original participant.media.render_completion() before readiness through one
bounded wrapper-owned task, preserving its exact target validation and rechecking
current scene/service/gateway/native facts. Cancel only the wrapper task on stop.
Original shutdown ordering, core timeout limits, quarantine/ownership checks and
owned-stage-only discard remain strict. Add bounded original public diagnostic facts
and distinct failure predicate codes; never raw exceptions, settings or secrets.
The prior drain/assertion root causes stay UNKNOWN until new evidence establishes them.

Implementation adds all11 named frozen cases, preserves existing focused regressions,
runs four normal required checks, rebuilds pinned EXE and returns exact hashes and
READY_FOR_PRE_QA. Preserve current9b8cf26b EXE/build/source receipts before rebuilding.
No native launch, Git or installed artifact mutation by Implementation. Root checks
83 renewed obligations and admits candidate before independent QA. QA uses a NEW
instrumented harness with finite phase/line and allowlisted response diagnostics;
old failed harness/evidence stay immutable. Test harness errors remain uncounted.

Independent QA must demonstrate actual retained legacy recovery without altering old
run, normal-token dynamic hotspot/render/HTTPS/WSS readiness, original authenticated
public route with no trial, normal cleanup without save dialog, and second fresh
launch/cleanup. Unrelated sentinel/protected evidence remain unchanged. No deliberate
load-stop or Task7 retest. Only after host QA PASS offer current URL for the researcher's
other-device browser acceptance. Three-cycle budget: repair1/3 active, no other repair
dispatched. No successful-commit claim/merge/tag without applicable gates.
'''
manifest.write_text(text,encoding='utf-8')
approval=dict(design='XR8-HOTSPOT-REPAIR1',anchor=str(target),expected_canonical_sha256=digest,obligations=len(obligations),repair_counter='1/3',source_commit=source)
with (out/'design_approval.json').open('x',encoding='utf-8') as stream:stream.write(json.dumps(approval,indent=2)+'\n')
print(json.dumps(approval))
