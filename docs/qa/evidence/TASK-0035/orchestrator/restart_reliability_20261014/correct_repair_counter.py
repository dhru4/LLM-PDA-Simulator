from pathlib import Path
import json,sys
sys.path.insert(0,str(Path.cwd()))
from tools.qa.qa_harness import sha256_json,pre_qa_obligation_digest
root=Path.cwd();out=Path(__file__).resolve().parent
external=Path('C:/Users/Dhru/.codex/visualizations/2026/10/13/01a1366c-9c03-7440-a7bb-c6c8a1fe5848')
prior=json.loads((external/'task35-xr8-restart-repair1-20261014-anchor.json').read_text(encoding='utf8'))
assert sha256_json(prior)=='585601abd98faf45266d779d0adc2dda23d08cd5ff5c4ca86ddf2f107eeacf86'
anchor=dict(prior,task_revision='XR8-RESTART-REPAIR3-20261014')
target=external/'task35-xr8-restart-repair3-20261014-anchor.json'
assert json.loads(target.read_text(encoding='utf8'))==anchor
expected=sha256_json(anchor)
authority='Orchestrator /root section31 researcher correction: cumulative original repair3 of3'
record=dict(schema='llm_pda_pre_qa_v1',task_id='TASK-0035',freeze_authority=authority,obligations=anchor['obligations'])
manifest=root/'docs/tasks/active/TASK-0035-xr-task-08-quest-reachability.md'
assert (out/'manifest_before_counter_correction.md').read_bytes()==manifest.read_bytes()
text=manifest.read_text(encoding='utf8');start,end=text.index('### Frozen Pre-QA obligations'),text.index('## 7.')
text=text[:start]+f'''### Frozen Pre-QA obligations

Section31 corrects the original cumulative counter to repair3/3. Section30 scope
and all106 obligations are unchanged; older authority records remain immutable.

**pre_qa_schema:** `llm_pda_pre_qa_v1`
**pre_qa_obligations_frozen:** YES
**pre_qa_freeze_authority:** {authority}
**pre_qa_task_revision:** `{anchor['task_revision']}`
**pre_qa_source_commit:** `{anchor['source_commit']}`
**pre_qa_researcher_approval_reference:** `{anchor['researcher_approval_reference']}`
**pre_qa_obligation_digest:** `{pre_qa_obligation_digest(record)}`

Approved anchor: {target.as_posix()}
Independently supplied expected canonical SHA256: {expected}.
Never derive the expected digest from candidate-controlled contents.

```json
{json.dumps(record,indent=2)}
```

'''+text[end:]
text=text.replace('Current approved scope and acceptance are sections28-30.','Current approved scope and acceptance are sections28-31.',1)
text+='''
## 31. Researcher counter correction — cumulative repair3/3

Researcher explicitly corrects root's interpretation: this is the original Task8
counter, with repair2 already completed. There is no reset/new three-repair budget.
The initial QA to capture logs/data is excluded from the repair cycle. Its observer
TEST_ERROR also consumes no repair. Thus TWO actual repairs were completed before
this work, and the current five-file implementation is cumulative repair THREE/THREE.

This correction supersedes fresh0/3 and repair1/3 counting in sections28-30 and the
new investigation/design/handoff records. Those historical records/folder names
are preserved as written, not erased. Existing restart_repair1_20261014 paths refer
to this same current repair3; they do not authorize a separate counter or attempt.
Scope, design, exact106 frozen obligations and protections remain unchanged.
The new external anchor changes only authority revision/counter correlation.

Initial capture QA, QA harness errors and PRE_QA_NOT_READY are uncounted. After
current repair3 actual implementation QA FAIL, set HUMAN_REVIEW_REQUIRED and stop
automatic rework. No fourth repair/new cycle without explicit new approval. Full
QA PASS still permits exact-scope commit/push and then manual acceptance; no merge.
Counter administration: initial script stopped on Windows default text decoding
before editing this manifest. Its created anchor/before-copy are verified and
retained; explicit UTF8 resume completes the same correction without a repair count.
'''
manifest.write_text(text,encoding='utf8')
receipt=dict(anchor=str(target),expected_canonical_sha256=expected,obligations=len(anchor['obligations']),counter='3/3 cumulative',initial_capture_qa_excluded=True,scope_unchanged=True,old_records_preserved=True)
with (out/'counter_correction.json').open('x',encoding='utf8') as stream:stream.write(json.dumps(receipt,indent=2)+'\n')
source=(out/'run_repair1_pre_qa.py').read_text().replace('task35-xr8-restart-repair1-20261014-anchor.json','task35-xr8-restart-repair3-20261014-anchor.json').replace('585601abd98faf45266d779d0adc2dda23d08cd5ff5c4ca86ddf2f107eeacf86',expected).replace("'pre_qa_repair1_'","'pre_qa_repair3_'")
with (out/'run_repair3_pre_qa.py').open('x',encoding='utf8') as stream:stream.write(source)
install=(out/'install_repair1.py').read_text().replace('before-restart-repair1','before-restart-repair3').replace('task35-restart-repair1.tmp','task35-restart-repair3.tmp').replace('installed_repair1.json','installed_repair3.json')
with (out/'install_repair3.py').open('x',encoding='utf8') as stream:stream.write(install)
print(json.dumps(receipt))
