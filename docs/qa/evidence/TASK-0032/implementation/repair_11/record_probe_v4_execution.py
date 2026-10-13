"""Seal finite native observations separately from owner-assisted process shutdown."""
import hashlib,importlib.util,json,sys
from pathlib import Path
OUT=Path(__file__).resolve().parent;ROOT=OUT.parents[5];RUN=OUT/'probe_v4'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
sys.path.insert(0,str(OUT))
import supervisor_v4 as supervisor
spec=importlib.util.spec_from_file_location('prior_receipts',OUT/'run_probe_v2.py')
prior=importlib.util.module_from_spec(spec);spec.loader.exec_module(prior)
frozen=json.loads((OUT/'probe-v4-freeze.json').read_text(encoding='utf-8'))
for name,digest in frozen['files'].items():assert sha(OUT/name)==digest,name
for name,expected in [('execution-sealed-hashes.json','1582adff2ac4c0a1bada8846e9333de55b56f6ba33e8792cb57792b606252757'),('probe-v3-execution-seal.json','4074c0a8c502bb8960711dd383f41885e2c8c3ceb5fd2a7daedcf6dba659654d')]:
    assert sha(OUT/name)==expected
    for path,digest in json.loads((OUT/name).read_text(encoding='utf-8')).items():assert sha(ROOT/path)==digest,path
assert sha(OUT/'probe-v3-execution-addendum.md')=='7b19703e69d7bb1cc5f5d4aad9d13e3656e8aed0a314ba91b3fa2b0b1960b311'
identities=[json.loads((RUN/'launch-identity.json').read_text(encoding='utf-8'))['identity']]
identities += [json.loads(p.read_text(encoding='utf-8'))['identity'] for p in RUN.glob('child-*.json')]
outcome=json.loads((RUN/'process-outcome.json').read_text(encoding='utf-8'))
unknown_pids=[row['pid'] for row in outcome['inventory']['events'] if row['pid'] is not None]
inventory=supervisor.Inventory()
observed=supervisor.query('ProcessId',sorted(set([row['pid'] for row in identities]+unknown_pids)),'final',inventory)
remaining=[row for row in observed.rows if supervisor.asdict(row) in identities]
assert observed.complete and not remaining
after=prior.runtime();before=json.loads((RUN/'before.json').read_text(encoding='utf-8'))['runtime'];assert after==before
preservation=prior.verify()
result=RUN/'native/result.json';assert result.stat().st_size<=32768
assert sha(result)=='ac3125897efdfe82a1ccd55b7b6c9d92aa8710aa7f04b6d8da3b0a8af01f7d66'
native=json.loads(result.read_text(encoding='utf-8'))
assert len(native['rows'])==22 and all(row['complete'] for row in native['rows'])
assert native['error_phase'] is None and native['error_name'] is None
assert native['cleanup_absent'] and native['fresh_render_before_quit'] and native['bounded_work_complete']
assert outcome['actual_exit_code']==0 and outcome['natural_exit'] and not outcome['timed_out']
receipt=dict(disposition='NATIVE_OBSERVATIONS_COMPLETE_OWNER_ASSISTED_SHUTDOWN',v4_launches=1,additional_launch=False,
    native_rows=22,native_error_phase=None,native_error_name=None,native_cleanup_absent=True,fresh_render_before_quit=True,
    native_result_sha256=sha(result),native_result_bytes=result.stat().st_size,
    actual_root_exit=0,raw_natural_exit=True,natural_exit_meaning='Popen root was not force-killed; this is not unattended shutdown success.',
    user_intervention=True,user_action='dont_save',user_intervention_source='Owner report relayed by Orchestrator: Save/Don\'t Save/Cancel dialog; owner chose Don\'t Save.',
    unattended_shutdown_validated=False,supervisor_exit=1,original_inventory_complete=False,
    original_inventory_gap_count=outcome['inventory']['gap_count'],original_inventory_events=outcome['inventory']['events'],
    owned_hub_cleanup_pid=26200,owned_hub_cleanup='Exact identity/hash/held-handle termination after helper cleanup failure.',
    retained_child_identities=len(identities)-1,remaining_matching_owned_identities=0,
    final_readonly_inventory_complete=observed.complete,final_observed_nonmatching_pids=[row.pid for row in observed.rows],
    historical_inventory_completeness_restored=False,runtime_unchanged=True,runtime_after=after,preservation=preservation,
    prior_seals_and_addendum_unchanged=True,frozen_v4_artifacts_unchanged=True)
with (RUN/'final-verification.json').open('x',encoding='utf-8') as f:json.dump(receipt,f,indent=2)
report='''# Cycle11 v4 finite observations complete; shutdown owner-assisted

Exactly one approved v4 launch completed22 of22 non-XR settings observations.
The9645byte native receipt has no error, bounded_work_complete=true,
cleanup_absent=true and fresh_render_before_quit=true. These are isolated binding
observations, not simulator/stream/headset acceptance or retrospective proof of
the exact historical QA10 failed operation.

| Cases | Observed generic read / Item | Additional facts |
|---|---|---|
| plan8, generic empty object, generic empty array | None / MISSING | Inspector/serializer facts unavailable; missing Item skipped as an observation |
| typed empty string array | empty dict / DICTIONARY | array length0, child count0, accessible-as-string-array false, JSON object_empty |
| generic/typed nonempty string arrays | list / DICTIONARY | length2, equalitytrue, child count2, accessibletrue, JSON object_nonempty |

The remaining16 plan scalar rows completed. Research should interpret these exact
facts before selecting any production repair; no production changes were made.

## Process outcome and explicit owner intervention

Actual root exit0; raw natural_exit=true means Popen was not force-killed. The owner
reported a Save/Don't Save/Cancel dialog and chose Don't Save. This was
owner-assisted shutdown, not unattended automation success. The raw outcome is
unchanged; final-verification.json adds user_intervention=true/action=dont_save.
Kit log lines6031/6033 record shutdown cancellation to close the stage first at
31s. No second quit, scene/profile action or extra launch was requested by this
agent. No source-save claim is made beyond the owner's reported choice and the
verified protected hashes. Automatic shutdown QA is not established.

Supervisor exit1 correctly retains incomplete inventory. Discovery PID25816 had
valid creation metadata but no executable; it remained UNKNOWN and never became
owned. A separate cleanup gap retained exact owned hub PID26200. Its identity,
parent, creation ticks, executable and hash were rechecked while holding its
process handle, then only that child was terminated.33 child identities were
retained. Final read-only query found no matching owned identities; historical
inventory incompleteness remains latched and is not relabeled complete. The
original process-outcome and cleanup failure receipts are preserved separately.

All51 candidate source hashes,77 QA10 artifacts,41 v2 and50 v3 sealed artifacts,
v3 log correction, frozen v4 artifacts and Meta runtime selection/manifest/DLL
hashes remain unchanged. No production/testsuite/vendor/security/Git changes.
Raw stdout/stderr/Kit logs and native result are sealed. Native facts are ready
for Research/Root design routing; no further native execution is authorized here.
'''
(OUT/'probe-v4-execution-report.md').write_text(report,encoding='utf-8',newline='\n')
manifest=ROOT/'docs/tasks/active/TASK-0032-xr-task-07-participant-interface.md'
before_text=manifest.read_bytes();start=before_text.index(b'## 9. Implementation record');end=before_text.index(b'## 10. QA record',start)
addition=b'''### Cycle11 v4 finite native observations complete; owner-assisted shutdown - 2026-10-08

One launch,22 complete rows/no native error; prefix cleanup absent/fresh public
render true. Exact finite facts in implementation/repair_11/probe_v4/native/result.json.
Root exit0/raw natural_exit=true means not killed. Owner reported Save/Don't Save/
Cancel and selected Don't Save: user_intervention=true/dont_save, no unattended
shutdown QA claim. Raw outcome unchanged. Supervisor exit1 retains incomplete
inventory (missing-executable discovery row and owned hub cleanup gap). Only exact
owned hub PID26200 terminated with held-handle/identity/hash checks; final query
shows no matching retained owned identities. Historical completeness remains false.
All51 sources/77 QA10/prior seals/frozen v4/Meta runtime hashes unchanged. Report:
implementation/repair_11/probe-v4-execution-report.md; separate truthful final receipt
probe_v4/final-verification.json. No extra launch or production repair; Root/Research
to interpret observations before further changes.

'''
after_text=before_text[:end]+addition+before_text[end:];manifest.write_bytes(after_text)
(RUN/'manifest-append.json').write_text(json.dumps(dict(only_section9_appended=True,prefix_unchanged=after_text[:start]==before_text[:start],suffix_unchanged=after_text[after_text.index(b'## 10. QA record',start):]==before_text[end:]),indent=2),encoding='utf-8')
paths=[p for p in RUN.rglob('*') if p.is_file()]
paths += [OUT/'probe-v4-execution-report.md',OUT/'probe-v4-supervisor-01.log',OUT/'record_probe_v4_execution.py',OUT/'probe-v4-freeze.json']
hashes={str(p.relative_to(ROOT)).replace('\\','/'):sha(p) for p in sorted(paths)}
with (OUT/'probe-v4-execution-seal.json').open('x',encoding='utf-8') as f:json.dump(hashes,f,indent=2)
print(json.dumps(receipt,indent=2));print('seal_artifacts='+str(len(hashes)));print('seal_sha256='+sha(OUT/'probe-v4-execution-seal.json'))
