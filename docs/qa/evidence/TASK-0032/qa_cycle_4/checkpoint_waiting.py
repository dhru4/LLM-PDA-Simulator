import json,sys,time
from pathlib import Path
sys.dont_write_bytecode=True
import offline as o
q=o.q
cp=q.load_checkpoint(o.OUT/'phase_checkpoint_smoke.json')
run=o.OUT/'meta'
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
cp.update(overall_qa_complete=False,human_dependency='Owner manual production enrollment; do not import proof or consume another cycle for waiting',pending_run={'utc_epoch':time.time(),'ownership':read(run/'ownership.json'),'native_ready':read(run/'native_ready.json'),'observed_current':read(run/'native_current.json'),'default_tls':read(run/'default_tls_ready.json'),'route':'normal /participant/, no IWER','browser_tab':'882453085'},scope='Partial checkpoint: completed offline/smoke only; live browser/Meta trial not executed')
assert not q.validate_checkpoint(cp)
q.save_checkpoint(o.OUT/'phase_checkpoint_manual_enrollment_pending.json',cp)
print(o.sha(o.OUT/'phase_checkpoint_manual_enrollment_pending.json'))
