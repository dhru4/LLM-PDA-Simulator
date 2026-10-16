"""Hash-only Research receipt and section7 append; no production imports."""
import hashlib, json
from datetime import datetime, timezone
from pathlib import Path
ROOT=Path('D:/ov/LLM-PDA-Simulator')
OUT=ROOT/'docs/qa/evidence/TASK-0032/research/repair_13'
def digest(data):return hashlib.sha256(data).hexdigest()
def file_hash(path):return digest(Path(path).read_bytes())
checkpoint=ROOT/'docs/qa/evidence/TASK-0032/implementation/repair_12/browser_observation/checkpoint-after.json'
cp=json.loads(checkpoint.read_text(encoding='utf-8'))
differences=[path for path,expected in cp['files'].items() if file_hash(ROOT/path)!=expected['sha256']]
sources=[
    ROOT/'docs/qa/evidence/TASK-0032/implementation/repair_12/browser_helper_v2/observation.py',
    ROOT/'docs/qa/evidence/TASK-0032/implementation/repair_12/browser_helper_v2/native_observer.py',
    ROOT/'docs/qa/evidence/TASK-0032/implementation/repair_12/browser_helper_v2/test_observation.py',
    ROOT/'docs/qa/evidence/TASK-0032/orchestrator/cycle12_outcome_and_next_repair_plan.md',
    ROOT/'docs/qa/evidence/TASK-0032/qa_cycle_12/browser_run/control_profile.json',
    Path('D:/ov/kit-app-template-llmpda-1103/_build/windows-x86_64/release/kit/python/python.exe'),
    Path('D:/ov/kit-app-template-llmpda-1103/_build/windows-x86_64/release/kit/python/python312.dll'),
    OUT/'installed-monitoring-capability.py',OUT/'installed-monitoring-capability.json',
]
profile=json.loads(sources[4].read_text(encoding='utf-8'))
report=OUT/'local-monitoring-design.md'
record={
    'task_id':'TASK-0032','cumulative_cycle':13,'classification':'TEST_ERROR helper overhead',
    'generated_utc':datetime.now(timezone.utc).isoformat(),
    'report_sha256':file_hash(report),
    'sources':{str(path).replace('\\','/'):file_hash(path) for path in sources},
    'source_checkpoint_sha256':file_hash(checkpoint),'source_count':len(cp['files']),
    'source_differences':differences,
    'qa12_quality':{key:profile[key] for key in ('window_ms','instrumentation_ms','maximum_handler_ms','overhead_fraction','counts','restored','evidence_quality')},
    'official_source':'https://docs.python.org/3.12/library/sys.monitoring.html',
    'official_retrieved_date':'2026-10-08',
    'installed_module':'sys.monitoring builtin public namespace, no Python source-file binding claimed',
    'execution':'One standalone exact Kit Python capability-only synthetic check; no app/runtime/browser/production imports',
    'runtime_overhead_check':'NOT_EXECUTED',
    'production_changed':False,'frozen_obligations':105,
    'external_canonical_sha256':'5ba451b66c3a12edc94310dfafd8e1762fdef9147c81763c88b83a66d52c783a',
}
observations=OUT/'observations.json'
observations.write_text(json.dumps(record,indent=2)+'\n',encoding='utf-8')
manifest=ROOT/'docs/tasks/active/TASK-0032-xr-task-07-participant-interface.md'
before=manifest.read_bytes()
start=before.index(b'## 7. Research / Solution Design')
end=before.index(b'## 8. Orchestrator design decision',start)
addition=(
    '### Cycle13 final helper monitoring clarification\n\n'
    'Root clarified that any paired synthetic benchmark is descriptive only, with no new acceptance '
    'threshold. Original5%/50ms actual-stream quality remains mandatory; callback stopwatch cost excludes '
    'VM delivery and must not be called total perturbation. The prior draft report SHA256'
    '89dab2ef7f38c77aedb8d217624755cb35bc05788e8ebe68d232447c7c454b3b is preserved byte-exact '
    'as research/repair_13/local-monitoring-design-draft.md, with draft observations/section7 receipt. '
    'Final report supersedes only that additional benchmark-gate proposal.\n\n'
    'RECOMMEND_DESIGN_REVIEW. Exact standalone installed Kit Python3.12.13 public sys.monitoring '
    'capability check passed: synthetic target one PY_START/PY_RETURN, unrelated code no callback, '
    'global mask0, local mask5, owned callbacks/events cleaned and tool freed, foreign tools unchanged. '
    'No Kit app/OpenXR/browser/production imports or native acceptance launch; streaming overhead remains '
    'unverified. QA12 global profiler overhead16.927876% exceeds unchanged5%; no simulator defect inferred.\n\n'
    'Proposal: new implementation/repair_13/browser_helper_v3 observation.py/native_observer.py/'
    'test_observation.py plus frozen recipe/provenance only. Four exact code identities, local START/RETURN '
    'on one acquired clean tool3/4, global events disabled; no foreign slot stealing, restart_events or '
    'global unwind monitoring. Exceptional unmatched/partial calls, ownership conflicts and cleanup errors '
    'fail quality. Finally disables all owned local events, unregisters same callbacks, verifies state '
    'before free. Retain30s/780s/depth8/ring512/worker bounds,5%/50ms, explicit actual-stream overhead '
    'verification; named helper tests in report. No production changes or threshold reduction.\n\n'
    'Report research/repair_13/local-monitoring-design.md SHA256'+file_hash(report)+
    '; observations.json SHA256'+file_hash(observations)+'. Source51 checkpoint SHA256'+file_hash(checkpoint)+
    ' all files checked, differences='+str(differences)+'. Frozen105/external canonical and prior seals '
    'unchanged. Cumulative13/latest1of1; new error report/proposal/stop, no automatic14. IWER remaining '
    'flow and separate installed Meta native remain required. Public source '
    'https://docs.python.org/3.12/library/sys.monitoring.html.\n\n'
).encode('utf-8')
if manifest.read_bytes()!=before:raise RuntimeError('Manifest changed; reread before section7 append')
after=before[:end]+addition+before[end:]
manifest.write_bytes(after)
receipt={
    'report_sha256':file_hash(report),'observations_sha256':file_hash(observations),
    'capability_result_sha256':file_hash(OUT/'installed-monitoring-capability.json'),
    'manifest_before_sha256':digest(before),'manifest_after_sha256':digest(after),
    'prefix_before_section7_unchanged':after[:start]==before[:start],
    'sections8_onward_unchanged':after[after.index(b'## 8. Orchestrator design decision',start):]==before[end:],
    'source_checkpoint_sha256':file_hash(checkpoint),'source_count':len(cp['files']),
    'source_differences':differences,
}
(OUT/'section7-receipt.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8')
print(json.dumps(receipt))
