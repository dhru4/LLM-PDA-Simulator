"""Evidence-only cleanup-log supplement; preserve original signed collection."""
from pathlib import Path
from datetime import datetime, timezone
import json

base=Path(__file__).resolve().parent
out=Path(json.loads((base/'idle_navigation_diagnostic_3/current_native_run.json').read_text(encoding='utf-8'))['out'])
log=(out/'kit_run.log').read_text(encoding='utf-8',errors='replace').splitlines()
index=next(i for i,line in enumerate(log) if '[Error] [asyncio] Exception in callback MetaSimulatorExtension._stop_done' in line)
trace='\n'.join(log[index:index+9])+'\n'
(out/'native_stop_done_error.txt').write_text(trace,encoding='utf-8')
path=out/'signed_diagnostic_result.json'
(out/'signed_diagnostic_result.collection_predecessor.json').write_bytes(path.read_bytes())
data=json.loads(path.read_text(encoding='utf-8'))
data['native_clean_log_gate']='FAIL_UNWAIVED'
data['native_callback_error']={'line':index+1,'path':str(out/'native_stop_done_error.txt'),
    'method':'MetaSimulatorExtension._stop_done','source_line':330,
    'exception':"AttributeError: 'MetaSimulatorExtension' object has no attribute '_stop_task'",
    'attribution':'Production callback after public disable; exact trigger/lifetime causality needs Root/Research review. No QA waiver.'}
data['cleanup_interpretation']='All recorded state-restoration/release/process predicates passed narrowly; actual production callback error independently FAILS clean native log gate. Diagnostic collection PASS describes obtained data, not runtime acceptance.'
path.write_text(json.dumps(data,indent=2),encoding='utf-8')
report=out/'qa_diagnostic_report.md'
with report.open('a',encoding='utf-8') as stream:
    stream.write('\nNative log supplement: clean-log gate FAIL (unwaived). At kit_run.log6495, '
        '`MetaSimulatorExtension._stop_done`, extension.py330, raised '
        "`AttributeError: 'MetaSimulatorExtension' object has no attribute '_stop_task'` after public disable. "
        'Exact traceback is retained in native_stop_done_error.txt. The narrow state cleanup checks do not waive this error; '
        'collection PASS refers only to obtained diagnostic evidence, never runtime acceptance.\n')
manifest=Path('D:/ov/LLM-PDA-Simulator/docs/tasks/active/TASK-0028-xr-task-03-meta-xr-simulator.md')
text=manifest.read_text(encoding='utf-8')
heading='## 11. Orchestrator routing decision'
assert text.count(heading)==1
entry=f'''### Owner additional3 controlled diagnostics — QA evidence-only closeout {datetime.now(timezone.utc).isoformat()}

Preserved diagnostic1 no-event result (mechanism NOT_EXECUTED) and diagnostic2 pre-activation missing-sidecar QA_TEST_ERROR, zero cycle cost. Diagnostic3 copied the exact missing approved receipt; direct installed public pre-sync member/order-1 delivered54 matching events and54 completed all-zero navigation calls. The original AC5 view-follow criterion remains FAIL, supported by real PhysX movement, stationary virtual eye/head and independently reviewed displaced cockpit in both AFTER eyes. No production correction or repaired-candidate verdict is issued.

Signed diagnostic3 report/result: `docs/qa/evidence/TASK-0028/owner_override_3_20261003/qa/idle_navigation_diagnostic_3/runs/20261004T045557639395Z-cfb746352e384e5fbffe29e18813807d/qa_diagnostic_report.md`. Narrow native inactive/19settings/candidate3->0/service/QA subscription release/source-disk/paused ISO and stage-close checks passed; natural assertion exit1, exact owned processes/endpoints absent5.078s, owner preserved. Clean native log independently FAILS on production `_stop_done` AttributeError after disable (exact trace preserved); no waiver. Nine candidate and1932 prior evidence hashes match. Driving authored-value/writer attribution remains PENDING_REVIEW, not PASS from key sets. Reconnect/current desktop/applicable migration cases remain NOT_EXECUTED. Hold further launches/production for Root review, same additional3; no counter/state changes by QA.

'''
assert 'Owner additional3 controlled diagnostics — QA evidence-only closeout' not in text
manifest.write_text(text.replace(heading,entry+heading),encoding='utf-8')
print(json.dumps({'report':str(report),'native_clean_log':'FAIL_UNWAIVED','section10':'APPENDED_ONLY'}))
