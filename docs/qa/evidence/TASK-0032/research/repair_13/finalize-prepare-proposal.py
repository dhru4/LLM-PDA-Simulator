"""Read-only source/evidence projection; append only Research section7."""
import hashlib, json
from pathlib import Path
ROOT=Path('D:/ov/LLM-PDA-Simulator')
OUT=ROOT/'docs/qa/evidence/TASK-0032/research/repair_13'
RUN=ROOT/'docs/qa/evidence/TASK-0032/qa_cycle_13_resume_20261009/browser_run'
def sha(data):return hashlib.sha256(data).hexdigest()
def hash_file(p):return sha(p.read_bytes())
cp_path=ROOT/'docs/qa/evidence/TASK-0032/implementation/repair_12/browser_observation/checkpoint-after.json'
cp=json.loads(cp_path.read_text(encoding='utf-8'))
differences=[p for p,x in cp['files'].items() if hash_file(ROOT/p)!=x['sha256']]
rows=[json.loads(line) for line in (RUN/'command_journal.ndjson').read_text(encoding='utf-8').splitlines()]
safe_rows=[{key:row.get(key) for key in ('phase','command','accepted','resulting_state','reason','server_receive_utc_ns')} for row in rows[1:]]
sources=[ROOT/'clients/xr_participant/app.js',ROOT/'clients/xr_participant/client.js',
         ROOT/'clients/xr_gateway/wss_transport.js',ROOT/'clients/xr_participant/tests/app.test.mjs',
         RUN/'browser/prepare_release.json',RUN/'browser/first_failure.json',
         RUN/'browser/prepare_target.json',RUN/'native_at_failure.json',RUN/'command_journal.ndjson',
         RUN/'source_after.json',ROOT/'docs/qa/evidence/TASK-0032/qa_cycle_13_resume_20261009/report.md']
report=OUT/'prepare_failure_proposal.md'
observations={
    'task_id':'TASK-0032','cumulative_cycle':13,'role':'Research proposal only',
    'production_edit':False,'test_or_prototype_execution':False,'browser_or_runtime_action':False,
    'source_checkpoint_sha256':hash_file(cp_path),'source_count':len(cp['files']),'source_differences':differences,
    'sources':{str(p.relative_to(ROOT)).replace('\\','/'):hash_file(p) for p in sources},
    'journal_safe_projection':safe_rows,
    'source_proven_defect':'Successful planned polling renewal can set persistent disconnected feedback and stop polling',
    'exact_live_trigger':'UNKNOWN; triggering sequence/pending state not retained',
    'prepare_rejection_established':False,'proposal_scope':['clients/xr_participant/app.js','clients/xr_participant/tests/app.test.mjs'],
    'report_sha256':hash_file(report),'next_execution_authorized':False,
}
obs=OUT/'prepare-failure-observations.json'
obs.write_text(json.dumps(observations,indent=2)+'\n',encoding='utf-8')
manifest=ROOT/'docs/tasks/active/TASK-0032-xr-task-07-participant-interface.md'
before=manifest.read_bytes();start=before.index(b'## 7. Research / Solution Design');end=before.index(b'## 8. Orchestrator design decision',start)
addition=(
    '### Cycle13 new Prepare presentation boundary: report/proposal only\n\n'
    'QA retained Connection lost/disabled controls16:50:42.988UTC after simulated Prepare release, '
    'then Ready/START enabled16:50:55.243 without retry. Authoritative journal has PREPARE intent/outcome '
    'accepted=true/resultingREADY/reasonnone; native armed/READY event1 time0, no START. Therefore no '
    'PREPARE rejection or terminal connection failure is established. Source proves that successful '
    'automatic polling renewal calls connect->_disconnect->onStatus at busy=false, writes persistent '
    'lost feedback and stops polling; success does not clear it. Exact live trigger/sequence remains '
    'UNKNOWN despite the earlier second socket/hello34.5UTC being consistent with renewal.\n\n'
    'RECOMMEND_DESIGN_REVIEW, no execution authorization: proposed app.js + app.test.mjs only, owned '
    'in-flight polling presentation token before refresh, provisional disconnected flags still disable '
    'controls, successful renewal retains polling, genuine terminal refresh failure keeps approved lost '
    'copy/stop, stale continuations invalidated on reconnect/dispose. Four focused actual-client tests '
    'specified for renewal, true loss, PREPARE outcomes, stale revision/cleanup/noautoSTART. No wording, '
    'transport/deadline/security/lifecycle mutation or added logging. Report research/repair_13/'
    'prepare_failure_proposal.md SHA256'+hash_file(report)+'; prepare-failure-observations.json SHA256'+hash_file(obs)+
    '. Current51 source pin83fcda0e14784b4018a3f3578d7338aef182474ac7746adf577e4de587db8861 '
    'checked, differences='+str(differences)+'. All old findings/QA preserved. New-error stop remains '
    'mandatory, no automatic14; Root owns final classification/owner approval.\n\n'
).encode('utf-8')
if manifest.read_bytes()!=before:raise RuntimeError('Manifest changed; reread section7 before append')
after=before[:end]+addition+before[end:];manifest.write_bytes(after)
receipt={'report_sha256':hash_file(report),'observations_sha256':hash_file(obs),
         'manifest_before_sha256':sha(before),'manifest_after_sha256':sha(after),
         'prefix_before_section7_unchanged':after[:start]==before[:start],
         'sections8_onward_unchanged':after[after.index(b'## 8. Orchestrator design decision',start):]==before[end:],
         'source_count':len(cp['files']),'source_differences':differences}
(OUT/'prepare-failure-section7-receipt.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8')
print(json.dumps(receipt))
