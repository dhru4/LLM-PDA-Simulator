"""Seal the one completed read-only diagnostic; never launch or change sources."""
import hashlib
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[5]
sys.path.insert(0,str(HERE))
import control_supervisor as helper

def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def save(path,value):
    with path.open('x',encoding='utf-8',newline='\n') as stream:
        stream.write(value if isinstance(value,str) else json.dumps(value,sort_keys=True,indent=2)+'\n')

helper.preservation()
assert sha(HERE/'control-freeze.json')=='c71ffe1ecbde2356de38755a2e892a3a09cec93c976d18742e094b41cb53319d'
for name,digest in json.loads((HERE/'control-freeze.json').read_text(encoding='utf-8'))['files'].items():assert sha(ROOT/name)==digest
for name,digest in json.loads((HERE/'sealed_hashes.json').read_text(encoding='utf-8')).items():assert sha(ROOT/name)==digest
run=HERE/'control_observation_01'
native=json.loads((run/'native-result.json').read_text(encoding='utf-8'))
client=json.loads((run/'client-result.json').read_text(encoding='utf-8'))
outcome=json.loads((run/'process-outcome.json').read_text(encoding='utf-8'))
after=json.loads((run/'after.json').read_text(encoding='utf-8'))
assert not helper.OWN_PRIVATE.exists() and all(after.values())
records=native['timing']['records'];timing={}
for label in ('gateway','dispatcher','observe','lifecycle'):
    rows=[row for row in records if row['label']==label]
    timing[label]=dict(records=len(rows),maximum_gap_ms=max(row['gap_ms'] for row in rows),maximum_duration_ms=max(row['duration_ms'] for row in rows),last_start_ms=rows[-1]['start_ms'])
receipt=dict(supervisor_exit=0,kit_exit=outcome['actual_exit_code'],kit_natural_exit=outcome['natural_exit'],
             node=json.loads((run/'node-done.json').read_text(encoding='utf-8')),client=client,
             native_passed=native['passed'],native_cleanup=native['cleanup'],
             service_unchanged=native['service_before']==native['service_after'],journal=native['journal'],
             timing_records=len(records),timing=timing,instrumentation_ms=native['timing']['instrumentation_ms'],
             profiler_restored=native['timing']['restored'],inventory_complete=outcome['inventory']['inventory_complete'],
             cleanup_actions=len(outcome['cleanup']),remaining_owned=outcome['remaining_owned'],preservation=after,
             source_checkpoint_sha256=sha(HERE/'production/checkpoint-after.json'),
             source_changed=False,second_launch=False,runtime_acceptance=False,
             limitations=['Native plus Node observation only; no browser or Meta/headset acceptance.',
              'Timing retains at most128 records; this is an initial sampled window, not complete control-phase coverage.',
              'Recorded zero durations are limited by the native monotonic clock resolution; instrumentation has measured overhead.',
              'Close code1005 followed client disposal; no historical close-cause claim.',
              'Earlier browser control failure cause remains UNKNOWN.'])
save(HERE/'control-execution-summary.json',receipt)
report='''# Cycle12 one read-only native + Node observation

The Root-approved frozen recipe executed exactly once. Supervisor, Kit and Node exited0. Native and client diagnostic outcomes passed independently; this is not formal QA or browser/headset acceptance. No source changes or second launch occurred.

Production v4 verified TLS results: hello35ms, status102ms, catalog102ms. Catalog contained1 entry. Both validated hello/status projections were reason=invalid_state, connected=true, ready=false, scenarioLoaded=false, consistent with the required EMPTY/IDLE admission. No identifiers/labels/raw response or credential was retained. Close1005 was observed after client disposal; it is not evidence for the historical browser close. Earlier browser control cause remains UNKNOWN.

Native admission observed17 healthy owned settings, cloudxr-webrtc, owned49100 listener and the same service/stage. Service before/after event_sequence0,time_s0,logger_active=false,sample_count0. The operational journal was header-only (1 line). All three native cleanup phases—disable, resources, stage_close—passed. The profiler was restored before cleanup. It retained128 records (32 per target), initial starts16–844ms; maximum retained gateway/dispatcher/observe gap94ms and lifecycle gap94ms, maximum duration16ms. Instrumentation cost94ms was measured. The record cap and clock quantization prevent claims about complete control-phase cadence or true zero-cost calls.

Kit Popen reported natural_exit=true (not force-killed), exit0; Node also exited0 without timeout. All33 retained child identities were already exited; inventory complete, zero gaps, zero cleanup errors, remaining_owned empty. The recorded shutdown used stage_close and normal quit; no owner assistance was requested by this helper. This is a bounded diagnostic shutdown observation, not full runtime acceptance.

After receipts confirm unchanged source51, global runtime manifest/DLL and persistent credential fingerprints; exact ephemeral private directory removed. Parent and child private ACLs validated without modification. Prior QA11 and v2/v3/v4 seals and the preparation seal remain byte-exact. No whole-app checks rerun because sources remain the validated d134d42947c2782d881ef50b371fc5b1d195b831c4f4517ae9e1e620ed8f4318 checkpoint.

Raw receipts are under control_observation_01/. Finite computed facts are in control-execution-summary.json. Root interprets the next step; this handoff makes no causal browser-failure or researcher-readiness claim.
'''
# Use measured aggregates, not an assumed maximum from visually inspected rows.
maxgap=max(row['maximum_gap_ms'] for row in timing.values())
report=report.replace('maximum retained gateway/dispatcher/observe gap94ms and lifecycle gap94ms',f'maximum gap among retained target records{maxgap:g}ms')
save(HERE/'control-execution-report.md',report)
manifest=next((ROOT/'docs/tasks/active').glob('TASK-0032*'))
raw=manifest.read_bytes();marker=b'## 10. QA record';assert raw.count(marker)==1
addition=('\n### Cycle12 approved one-shot native control observation\n\n'
 'Executed frozen recipe3ab7e45e... exactly once; supervisor/Kit/Node exit0. Hello35ms/status102ms/catalog102ms all production v4 results, catalog1; validated reason=invalid_state/connected=true/ready=false/scenarioLoaded=false at EMPTY/IDLE. '
 'Native admitted17 healthy settings/WebRTC/owned49100; sequence0/time0/logger inactive/sample0 unchanged and audit header-only. '
 'Profiler restored,128 bounded timing records; all3 native cleanup phases passed. Kit and Node exited without force/timeout, complete process inventory and remaining_owned empty; ephemeral private directory removed. '
 'Source51 d134d429... and prior seals/runtime/persistent credentials unchanged. No second launch, source edit, browser/Meta acceptance or historical control cause claim. '
 'Evidence implementation/repair_12/control-execution-{summary.json,report.md}, control_observation_01/. Root interpretation/next design remains required.\n\n').encode()
assert b'### Cycle12 approved one-shot native control observation' not in raw
manifest.write_bytes(raw.replace(marker,addition+marker,1))
save(HERE/'control-execution-manifest-append.json',dict(before_sha256=hashlib.sha256(raw).hexdigest(),after_sha256=sha(manifest),only_section9_append=True))
seal={str(path.relative_to(ROOT)).replace('\\','/'):sha(path) for path in HERE.rglob('*') if path.is_file() and '__pycache__' not in path.parts and path.name!='control-execution-seal.json'}
save(HERE/'control-execution-seal.json',seal)
print(json.dumps(dict(sealed_files=len(seal),seal_sha256=sha(HERE/'control-execution-seal.json'),summary_sha256=sha(HERE/'control-execution-summary.json'),timing=timing),indent=2))
