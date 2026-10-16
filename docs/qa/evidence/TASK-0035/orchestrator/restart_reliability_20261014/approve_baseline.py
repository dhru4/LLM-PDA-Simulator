from pathlib import Path
import hashlib,json,sys
sys.path.insert(0,str(Path.cwd()))
from tools.qa.qa_harness import sha256_json,pre_qa_obligation_digest
root=Path.cwd();out=Path(__file__).resolve().parent
external=Path('C:/Users/Dhru/.codex/visualizations/2026/10/13/01a1366c-9c03-7440-a7bb-c6c8a1fe5848')
old=external/'task35-hotspot-repair2-preservation.json'
assert hashlib.sha256(old.read_bytes()).hexdigest()=='f462a53ebc958afd38a8229399662b0c62af013d3e4f75d10c58456f56900ceb'
basepath=external/'task35-restart-reliability-20261014-preservation.json'
assert hashlib.sha256(basepath.read_bytes()).hexdigest()=='02f42c7713448e91c22226fbfe15e62541dfe3ce7bac51d2fdd576834d1f4eca'
base=json.loads(basepath.read_text());historic=json.loads(old.read_text())['protected_files']
for name,expected in historic.items():assert hashlib.sha256((root/name).read_bytes()).hexdigest()==expected,name
protected=dict(historic);protected.update(base['protected_files']);base['protected_files']=protected
complete=external/'task35-restart-reliability-20261014-complete-preservation.json'
with complete.open('x',encoding='utf8') as stream:stream.write(json.dumps(base,indent=2)+'\n')
oldanchor=json.loads((external/'task35-xr8-hotspot-repair2-preqa-anchor.json').read_text())
assert sha256_json(oldanchor)=='2586639e426a86cc08571150e3e34ac62169d310426e194adef3d414799e13f4'
source='e3a8cf46954c83e4850311e64327fd55605ca451'
authority='Orchestrator /root approved XR8-RESTART-BASELINE-20261014 read-only same-window diagnostic'
record=dict(schema='llm_pda_pre_qa_v1',task_id='TASK-0035',freeze_authority=authority,obligations=oldanchor['obligations'])
anchor=dict(oldanchor,task_revision='XR8-RESTART-BASELINE-20261014',source_commit=source,researcher_approval_reference='XR8-RESTART-RELIABILITY-20261014')
target=external/'task35-xr8-restart-baseline-20261014-anchor.json'
with target.open('x',encoding='utf8') as stream:stream.write(json.dumps(anchor,indent=2)+'\n')
digest=sha256_json(anchor)
manifest=root/'docs/tasks/active/TASK-0035-xr-task-08-quest-reachability.md'
text=manifest.read_text(encoding='utf8');start,end=text.index('### Frozen Pre-QA obligations'),text.index('## 7.')
block=f'''### Frozen Pre-QA obligations

Current authority permits section29 unchanged-candidate baseline diagnostic only.
All prior anchors, verdicts and before-manifest bytes remain preserved.

**pre_qa_schema:** `llm_pda_pre_qa_v1`
**pre_qa_obligations_frozen:** YES
**pre_qa_freeze_authority:** {authority}
**pre_qa_task_revision:** `XR8-RESTART-BASELINE-20261014`
**pre_qa_source_commit:** `{source}`
**pre_qa_researcher_approval_reference:** `XR8-RESTART-RELIABILITY-20261014`
**pre_qa_obligation_digest:** `{pre_qa_obligation_digest(record)}`

Approved anchor: {target.as_posix()}
Independently supplied expected canonical SHA256: {digest}.
Never default this digest from candidate-controlled contents.

```json
{json.dumps(record,indent=2)}
```

'''
text=text[:start]+block+text[end:]
text+='''
## 29. Approved unchanged baseline same-window diagnostic

Research restart_reliability_20261014.md inspected source and recent logs. Real QA
timer cross-generation defect is demonstrated, but timer absent from known manual
launch; reported untimed cause remains UNKNOWN. No production change approved yet.
Researcher's exact clarification: open EXE, everything loads, connect Quest, Stop
from EXE, click Start again in same window, works some time then closes itself.

Approve independent diagnostic against unchanged installed992b2df5 candidate after
root renewed91-obligation gate. Same GUI, no QA stop timer. Three Start/public
authenticated connect/hold/Stop cycles, first60s, second240s, third120s below each
current credential deadline. Use actual EXE Start/Stop controls through qualified
Computer Use; no trial/Kit menu actions. Fresh run/credential/IP/SAN each cycle,
external read-only native status/phase/ownership watcher before cleanup, finite
redacted diagnostics only. Stop at first product failure, preserve exact trigger.
Normal finalclose and owned-cleanup/sentinel/oldarchive checks. This diagnostic is
not a claim to reproduce Quest media streaming or to fix an UNKNOWN failure.

Reuse independently verified unchanged630-suite/build/source checkpoint for
unrelated offline work; execute renewed focused gate and exact harness qualification.
Do not repeat manual Quest/browser tests unless this targeted result directly makes
one necessary; researcher authorizes exact sequence if needed. Do not widen status
freshness, expiry, protocols or core shutdown based on suspicion. New QA evidence
only qa_restart_baseline_20261014. No private setup/network/trust/source changes.
Actual implementation repair count remains0/3; this is inspection/diagnostic only.
Previous historical repair counts/verdicts retained. Root will route concrete
findings and freeze implementation obligations before any production edit.
'''
manifest.write_text(text,encoding='utf8')
receipt=dict(anchor=str(target),expected_canonical_sha256=digest,obligations=len(anchor['obligations']),complete_preservation=str(complete),complete_preservation_sha256=hashlib.sha256(complete.read_bytes()).hexdigest(),protected_files=len(protected),source_commit=source)
with (out/'baseline_approval.json').open('x',encoding='utf8') as stream:stream.write(json.dumps(receipt,indent=2)+'\n')
print(json.dumps(receipt))
