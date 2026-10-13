"""Seal the one v3 diagnostic launch without inferring an unrecorded cause."""
import hashlib,importlib.util,json,sys
from pathlib import Path
OUT=Path(__file__).resolve().parent;ROOT=OUT.parents[5];RUN=OUT/'probe_v3'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
sys.path.insert(0,str(OUT))
import supervisor_v3 as supervisor
spec=importlib.util.spec_from_file_location('prior_receipts',OUT/'run_probe_v2.py')
prior=importlib.util.module_from_spec(spec);spec.loader.exec_module(prior)
frozen=json.loads((OUT/'probe-v3-freeze-02.json').read_text(encoding='utf-8'))
for name,digest in frozen['files'].items():assert sha(OUT/name)==digest,name
seal=OUT/'execution-sealed-hashes.json'
assert sha(seal)=='1582adff2ac4c0a1bada8846e9333de55b56f6ba33e8792cb57792b606252757'
for name,digest in json.loads(seal.read_text(encoding='utf-8')).items():assert sha(ROOT/name)==digest,name
identities=[json.loads((RUN/'launch-identity.json').read_text(encoding='utf-8'))['identity']]
identities += [json.loads(p.read_text(encoding='utf-8'))['identity'] for p in RUN.glob('child-*.json')]
observed=supervisor.query('ProcessId',[row['pid'] for row in identities])
remaining=[row for row in observed if supervisor.asdict(row) in identities]
assert not remaining
after=prior.runtime();before=json.loads((RUN/'before.json').read_text(encoding='utf-8'))['runtime'];assert after==before
preservation=prior.verify()
outcome=json.loads((RUN/'process-outcome.json').read_text(encoding='utf-8'))
assert outcome['actual_exit_code']==1 and outcome['natural_exit'] is False
assert not (RUN/'native/result.json').exists()
receipt=dict(disposition='SUPERVISOR_TEST_ERROR_NO_NATIVE_RESULT',v3_native_launches=1,no_second_v3_launch=True,
    actual_root_exit=1,natural_exit=False,timed_out=False,supervisor_error='ValueError',
    exact_validation_reason='Not captured; cannot identify which metadata schema check failed.',
    descendant_identities=len(identities)-1,remaining_matching_owned_identities=0,
    final_inventory_observed_rows=len(observed),hub_cleanup_pid=13384,
    native_result_present=False,kit_log_bytes=(RUN/'native/kit.log').stat().st_size,
    runtime_unchanged=True,runtime_after=after,preservation=preservation,prior_v2_seal41_unchanged=True,
    original_frozen_v3_artifacts_unchanged=True)
with (RUN/'final-verification.json').open('x',encoding='utf-8') as f:json.dump(receipt,f,indent=2)
report='''# Cycle11 v3 diagnostic — supervisor TEST_ERROR, no native result

Exactly one v3 launch ran. Root PID27356 had immediate argv/executable/creation
receipts. The supervisor captured actual root exit1, natural_exit=false,
timed_out=false and supervisor_error=ValueError. It terminated its directly owned
Popen root while handling the monitor error. No native result exists; Kit log and
stdout/stderr are empty. No Carb/settings-container observation can be inferred.

The ValueError message/reason and offending query row were not retained. The
supervisor's strict normalization rejects any row with invalid schema/PID/ticks/
executable; transient metadata disappearance is a static candidate, not established
as the observed cause. Exact failing field and query role are unknown. Recording
ValueError alone was insufficient diagnostic detail.33 descendant identities were
retained, including transient processes; this does not prove they were all alive
at the error. Cleanup retained10 RuntimeErrors without exact reasons. Most
descendants had exited. One exact owned hub child PID13384 remained; separate
held-handle verification of creation ticks,parent,executable and SHA terminated it.
Its receipt is hub-cleanup-final.json; this is separate from root exit1. Final
query confirms no retained matching owned identities. No unrelated process killed.

All frozen v3 script/tests/supervisor/recipe bytes remain exact. All51 candidate
sources,77 QA10 artifacts,41 sealed v2 artifacts and Meta runtime selection/
manifest/DLL hashes are unchanged. No second v3 launch, production/vendor/security
or Git change. Original failed monitor and cleanup outcomes remain preserved.

## Narrow helper correction proposal for Root approval

Version only the diagnostic supervisor/tests; keep the v3 probe frozen. Record
bounded fixed schema-validation reasons (object/schema/pid/creation/exe), query role
(root/owned/discovery/cleanup), PID when a valid integer, creation-present/valid
booleans, and executable-present boolean. Do not retain command lines, exception
text or arbitrary returned metadata. Saturate event counts, cap records and output.
Normalize empty/singleton/list responses. Keep valid rows when another ephemeral
row lacks metadata; treat invalid/inaccessible rows as UNKNOWN and never as owned.
An incomplete discovery latches incomplete inventory, not a false zero. Metadata
observation failure must leave the directly owned Popen root running to its
original deadline/natural exit; no immediate root kill for such a monitoring gap.

Termination still requires an exact retained PID+creation+executable identity and
matching executable hash with a held process handle. Persist direct natural/forced
root exit before child cleanup, partial child outcomes despite errors, and final
inventory completeness separately from known-live owned count. Add offline tests
for disappearing/unknown metadata, mixed valid/invalid rows, query failure, schema
reason redaction/bounds, retained child cleanup/PID reuse, direct natural/timeout
root exit and cleanup failure receipts. No subsequent native execution until Root
reviews the corrected helper and explicitly authorizes a new bounded observation.
'''
(OUT/'probe-v3-execution-report.md').write_text(report,encoding='utf-8',newline='\n')
manifest=ROOT/'docs/tasks/active/TASK-0032-xr-task-07-participant-interface.md'
before_text=manifest.read_bytes();start=before_text.index(b'## 9. Implementation record');end=before_text.index(b'## 10. QA record',start)
addition=b'''### Cycle11 v3 supervisor failure, no native result - 2026-10-08

One v3 launch; actual root exit1/natural_exit=false captured. Supervisor ValueError
caused owned root termination; exact schema reason/query role unrecorded.33 child
identities retained; cleanup errors preserved. Final exact-identity/held-handle
cleanup terminated surviving owned hub PID13384; no matching owned identities
remain. No native result or Carb conclusion; no second v3 launch. Frozen v3 bytes,
all51 source/77 QA10/41 v2 sealed artifacts and Meta runtime hashes unchanged.
Evidence/proposal: implementation/repair_11/probe-v3-execution-report.md and
probe_v3/final-verification.json. Proposed versioned helper observes bounded
unknown metadata without killing root early; unknown never becomes owned or false
zero. Await Root scope review before correction or any subsequent native run.

'''
after_text=before_text[:end]+addition+before_text[end:];manifest.write_bytes(after_text)
(RUN/'manifest-append.json').write_text(json.dumps(dict(only_section9_appended=True,prefix_unchanged=after_text[:start]==before_text[:start],suffix_unchanged=after_text[after_text.index(b'## 10. QA record',start):]==before_text[end:]),indent=2),encoding='utf-8')
paths=[p for p in RUN.rglob('*') if p.is_file()]
paths += [OUT/'probe-v3-execution-report.md',OUT/'probe-v3-supervisor-01.log',OUT/'record_probe_v3_execution.py',OUT/'probe-v3-freeze-02.json']
hashes={str(p.relative_to(ROOT)).replace('\\','/'):sha(p) for p in sorted(paths)}
with (OUT/'probe-v3-execution-seal.json').open('x',encoding='utf-8') as f:json.dump(hashes,f,indent=2)
print(json.dumps(receipt,indent=2));print('seal_sha256='+sha(OUT/'probe-v3-execution-seal.json'))
