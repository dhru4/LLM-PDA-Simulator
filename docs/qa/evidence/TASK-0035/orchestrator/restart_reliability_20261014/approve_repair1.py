from pathlib import Path
import hashlib,json,re,sys
sys.path.insert(0,str(Path.cwd()))
from tools.qa.qa_harness import sha256_json,pre_qa_obligation_digest
root=Path.cwd();out=Path(__file__).resolve().parent
external=Path('C:/Users/Dhru/.codex/visualizations/2026/10/13/01a1366c-9c03-7440-a7bb-c6c8a1fe5848')
original=external/'task35-restart-reliability-20261014-complete-preservation.json'
assert hashlib.sha256(original.read_bytes()).hexdigest()=='009a8e81dc63798f0925b76d3640e79bf913884892e085fd3650f2465e9e5183'
baseline=json.loads(original.read_text());protected=baseline['protected_files']
for name,expected in protected.items():assert hashlib.sha256((root/name).read_bytes()).hexdigest()==expected,name
scope=['tools/xr_demo_launcher.py','tools/xr_demo_runtime.py','tools/xr_demo_kit_bootstrap.py','tests/test_xr_demo_launcher.py','docs/XR_DEMO_EXE.md']
for name in scope:
    assert hashlib.sha256((out/'before'/name).read_bytes()).hexdigest()==protected.pop(name),name
evidence=root/'docs/qa/evidence/TASK-0035'
for area in ['research','implementation/restart_inspection_20261014','qa_restart_baseline_20261014','orchestrator/restart_reliability_20261014']:
    for path in (evidence/area).rglob('*'):
        if path.is_file() and '__pycache__' not in path.parts:
            protected[path.relative_to(root).as_posix()]=hashlib.sha256(path.read_bytes()).hexdigest()
preserve=external/'task35-restart-repair1-20261014-preservation.json'
with preserve.open('x',encoding='utf8') as stream:stream.write(json.dumps(dict(baseline,approved_scope=scope,protected_files=protected),indent=2)+'\n')
design=(evidence/'research/restart_reliability_20261014_repair_design.md').read_text()
names=re.findall(r'^- `(test_[a-z_]+)`',design,re.M);assert len(names)==15
old=json.loads((external/'task35-xr8-restart-baseline-20261014-anchor.json').read_text())
assert sha256_json(old)=='5132b7eeb1a7ce4ffd66d1283c6cd0a81a8a714fe57321f71002095fed378e8e'
obligations=old['obligations']+[dict(requirement_id=f'XR8-RESTART1-{i:03}',verification_type='test_exists',target='tests/test_xr_demo_launcher.py#'+name,required=True) for i,name in enumerate(names,1)]
revision='XR8-RESTART-REPAIR1-20261014';authority='Orchestrator /root approved section30 qualified five-file restart repair1'
anchor=dict(old,task_revision=revision,obligations=obligations)
target=external/'task35-xr8-restart-repair1-20261014-anchor.json'
with target.open('x',encoding='utf8') as stream:stream.write(json.dumps(anchor,indent=2)+'\n')
digest=sha256_json(anchor);record=dict(schema='llm_pda_pre_qa_v1',task_id='TASK-0035',freeze_authority=authority,obligations=obligations)
manifest=root/'docs/tasks/active/TASK-0035-xr-task-08-quest-reachability.md'
raw=manifest.read_bytes()
with (out/'manifest_before_repair1.md').open('xb') as stream:stream.write(raw)
content=raw.decode('utf8');start,end=content.index('### Frozen Pre-QA obligations'),content.index('## 7.')
content=content[:start]+f'''### Frozen Pre-QA obligations

Current authority is section30 qualified five-file repair1. Historical anchors remain immutable.

**pre_qa_schema:** `llm_pda_pre_qa_v1`
**pre_qa_obligations_frozen:** YES
**pre_qa_freeze_authority:** {authority}
**pre_qa_task_revision:** `{revision}`
**pre_qa_source_commit:** `{anchor['source_commit']}`
**pre_qa_researcher_approval_reference:** `{anchor['researcher_approval_reference']}`
**pre_qa_obligation_digest:** `{pre_qa_obligation_digest(record)}`

Approved anchor: {target.as_posix()}
Independently supplied expected canonical SHA256: {digest}.
Never derive this expected digest from candidate-controlled contents.

```json
{json.dumps(record,indent=2)}
```

'''+content[end:]
content=content.replace('**Status:** QA_RUNNING','**Status:** IMPLEMENTING',1)
content=content.replace('Current approved scope and acceptance are sections18-19.','Current approved scope and acceptance are sections28-30.',1)
content+='''
## 30. Approved restart repair1/3 — demonstrated I/O and GUI boundaries

Root approves research/restart_reliability_20261014_repair_design.md exactly.
Original publication/read collision and failed-diagnostic suppression are concrete
IMPLEMENTATION_ERROR boundaries reproduced on this host. GUI terminal-worker race,
stale queued display events and conditional cross-generation QA timer are proven
offline. None is yet established as the owner's physical-Quest delayed shutdown
cause; that remains UNKNOWN. Baseline QA's observer preflight FAIL/TEST_ERROR is
preserved, native NOT_EXECUTED, and consumes no repair cycle. Root now dispatches
actual defect repair1/3 under the researcher's new three-attempt authorization.

Exact five-file source scope: tools/xr_demo_launcher.py, tools/xr_demo_runtime.py,
tools/xr_demo_kit_bootstrap.py, tests/test_xr_demo_launcher.py, docs/XR_DEMO_EXE.md.
All before bytes and old evidence retained; no other production/Task7/CloudXR/USD/
science/protocol/hotspot-selection/security/network/profile/package-method change.

Use qualified paired Windows share7 status reader plus ReplaceFileW flags0 existing
snapshot writer. Initial publication uses no-overwrite rename; replacement failure
is terminal with no fallback/retry. Keep bootstrap standalone with the tiny native
primitive duplicated deliberately; GUI uses its existing runtime dependency.
Apply same atomic contract to optional GUI receipt. Diagnostic-first sticky failure
uses only existing fixed-code bootstrap file. Preserve exact 5s health and expiry.

Bind queue/timer callbacks to their generation/controller. Finalize Start/Choose
eligibility only when exact worker exits and lease is None; retained cleanup owner
blocks restart. Cancel timer on Stop/close/terminal and stale callback no-ops.
Preserve auto-start/no-timer behavior. Record bounded fixed cleanup reason and
generation only in existing optional receipt, without UI/default logger/new file.

Fifteen named tests frozen in the new106-obligation anchor. Implementation runs
focused tests and four normal checks, preserves prior EXE/build receipt before
rebuilding pinned executable, and returns frozen sources/results. No native launch,
private profile/install/Git mutation by Implementation. Root independently gates,
installs exact candidate, then delegates QA. QA must qualify paired observer against
actual producers and perform three SAME-window public authenticated connection/
Stop cycles (holds60/240/120s), final close, hotspot/SAN/HTTPS/WSS and owned cleanup.
No manual Quest/trial/stop-during-load or unrelated Task7 tests. Required gate FAIL
returns to Implementation without charging a cycle. No cycle2 without root routing.
Conditional commit/push only after full current QA PASS, then manual acceptance;
no merge/tag. Historical repair2/3 and all prior UNKNOWN limitations stay unchanged.
'''
manifest.write_text(content,encoding='utf8')
receipt=dict(anchor=str(target),expected_canonical_sha256=digest,obligations=len(obligations),preservation=str(preserve),preservation_sha256=hashlib.sha256(preserve.read_bytes()).hexdigest(),protected_files=len(protected),approved_scope=scope,repair_counter='1/3')
with (out/'repair1_approval.json').open('x',encoding='utf8') as stream:stream.write(json.dumps(receipt,indent=2)+'\n')
print(json.dumps(receipt))
