"""Seal the single diagnostic's partial native result and separate orchestration error."""
import importlib.util
import json
from pathlib import Path

OUT=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('probe_supervisor_receipts',OUT/'run_probe_v2.py')
module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
before=json.loads((module.RUN/'before.json').read_text(encoding='utf-8'))
after=module.runtime();preserved=module.verify()
assert after==before['runtime']
assert all(module.sha(Path(path))==expected for path,expected in before['protected'].items())
rows=module.processes('ProcessId=8792 OR ProcessId=16504 OR ProcessId=31412 OR ProcessId=13732')
assert not rows, 'previously observed owned process still present'
probe_dir=module.ROOT/'docs/qa/evidence/TASK-0032/research/repair_11/probe'
result=probe_dir/'result.json';assert result.stat().st_size<=32768
native=json.loads(result.read_text(encoding='utf-8'))
assert len(native['rows'])==7 and native['error_phase']=='read'
receipt=dict(disposition='PARTIAL_NATIVE_PROBE_FAILURE_AWAIT_RESEARCH',native_launches=1,second_launch=False,
    completed_rows=7,expected_rows=22,error_phase=native['error_phase'],cleanup_absent=native['cleanup_absent'],
    fresh_render_before_quit=native['fresh_render_before_quit'],actual_process_exit_code=None,
    process_exit_code_unavailable_reason='Initial supervisor failed before preserving its Popen identity; recovered process had already exited.',
    process_termination_performed=True,terminated_owned_child_pid=16504,remaining_observed_owned_processes=0,
    separate_supervisor_failure='TEST_ERROR: singleton CIM JSON object indexed as a list, causing KeyError.',
    runtime_unchanged=True,runtime_after=after,preservation=preserved,protected_unchanged=True,
    native_result_sha256=module.sha(result),native_log_sha256=module.sha(probe_dir/'kit.log'),
    native_failure_operation='Unresolved within first unrecorded row read/inspection phase; no exact API exception or historical simulator cause established.')
module.save('final-preservation.json',receipt)
report='''# Cycle11 one isolated probe — partial native result

Exactly one approved v2 Kit process launched. The frozen script, test and recipe
remain exact. Seven scalar rows completed; the first unrecorded row failed in the
finite `read` phase. The receipt does not identify the exact getter/inspection call
or exception. It does not establish which operation caused the earlier production
failure. Research is auditing the public signature; no production repair selected.

Native receipt: cleanup_absent=true and fresh_render_before_quit=true. All22 cases
did not complete. The partial receipt is2889bytes. Raw stdout/stderr and Kit log are
preserved. No second probe, browser, XR session, scene operation or application
repair was performed. Ordinary app startup spawned three observed child processes.

Separate orchestration TEST_ERROR: the CIM identity query returned a single JSON
object; the supervisor indexed it as a list and raised KeyError after launch.
Its original execution.json and output are retained, including their incomplete
exit/ownership fields. A recovery inspection identified PID8792 by exact frozen
argv, creation2026-10-09T00:14:12.3947370Z and executable hash. A proposed cleanup
command stopped at its child-review guard BEFORE any termination. Root then
directed continued observation against the original240second deadline. The new
recovery helper used PowerShell arrays for singleton/multiple results and performed
no launch. Kit and two children had exited, but the helper's date-coercion comparison
omitted the surviving hub child and incorrectly reported zero remaining. Final
verification caught this before sealing. The original incorrect receipt remains
preserved; a separate exact-literal identity check then terminated only owned hub
PID16504, with its held handle, exact creation/parent/executable and no descendants.
Actual native Kit exit code was not captured and remains unknown. The owned child's
termination exit is separately recorded and is not the Kit exit code.

The observed child identities were PID16504 hub.exe, PID31412 telemetry transmitter
and PID13732 Kit Python, all parent8792 and created after it. Their original public
identity snapshot is preserved in execution_v2/owned-children-recovery.json. Final
read-only query confirms all four PIDs absent. No unrelated processes were touched.

All51 candidate source hashes,77 QA10 artifacts, frozen probe artifacts, accepted
app files and Meta runtime selection/manifest/DLL hashes verified unchanged after
the original process exited. No global environment/registry/profile/security or
Git changes. Application checks were not rerun because all application sources
remain unchanged. This diagnostic is not native acceptance or QA approval.

Evidence: execution_v2/final-preservation.json, original execution.json, recovery-
receipt.json, stdout.log/stderr.log, probe-v2-supervisor-01.log and recovery log;
research/repair_11/probe/result.json and kit.log. Await Research/Root routing.
'''
(OUT/'probe-v2-execution-report.md').write_text(report,encoding='utf-8',newline='\n')
manifest=module.ROOT/'docs/tasks/active/TASK-0032-xr-task-07-participant-interface.md'
before_manifest=manifest.read_bytes();start=before_manifest.index(b'## 9. Implementation record');end=before_manifest.index(b'## 10. QA record',start)
addition=b'''### Cycle11 one approved v2 native diagnostic partial result - 2026-10-08

Exactly one launch. Seven scalar rows completed; error_phase=read before row8
receipt, exact native operation unresolved. cleanup_absent=true and fresh public
render receipt=true. Separate supervisor TEST_ERROR: singleton CIM JSON indexed
as a list after launch. Original failed receipt preserved; recovery identified
the exact process and observed children. Recovery's child date-coercion check
incorrectly omitted surviving hub PID16504; final verification caught this before
sealing. Exact identity/held-handle cleanup terminated only that owned child; final
query proves all four PIDs absent. No second launch; actual Kit exit code unknown.
All51 sources/77 QA10 artifacts/frozen probe/app/runtime hashes remain unchanged.
No production repair or acceptance claim. Report and sealed evidence under
implementation/repair_11/probe-v2-execution-report.md and execution_v2; original
finite native result/raw Kit log under research/repair_11/probe. Await Root/Research.

'''
assert addition.splitlines()[0] not in before_manifest
after_manifest=before_manifest[:end]+addition+before_manifest[end:];manifest.write_bytes(after_manifest)
module.save('manifest-append.json',dict(only_section9_appended=True,
    prefix_unchanged=after_manifest[:start]==before_manifest[:start],
    suffix_unchanged=after_manifest[after_manifest.index(b'## 10. QA record',start):]==before_manifest[end:]))
hashes={str(path.relative_to(module.ROOT)).replace('\\','/'):module.sha(path) for path in sorted(OUT.rglob('*')) if path.is_file() and '__pycache__' not in path.parts and path.name!='execution-sealed-hashes.json'}
for path in (result,probe_dir/'kit.log'):hashes[str(path.relative_to(module.ROOT)).replace('\\','/')]=module.sha(path)
(OUT/'execution-sealed-hashes.json').write_text(json.dumps(hashes,indent=2)+'\n',encoding='utf-8')
print(json.dumps(receipt,indent=2));print('seal_sha256='+module.sha(OUT/'execution-sealed-hashes.json'))
