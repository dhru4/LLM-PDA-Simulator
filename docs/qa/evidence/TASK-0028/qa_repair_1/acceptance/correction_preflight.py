import hashlib,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
run=json.loads((HERE/'current_native_run.json').read_text())
out=Path(run['out'])
files=['meta_smoke_probe.py','collector.py','run_native_smoke.py','collect_meta.py']
for name in files:compile((HERE/name).read_text(),str(HERE/name),'exec')
record={'classification':'TEST_ERROR','candidate_verdict':'NOT_ISSUED','cycle_count_delta':0,'preserved_attempt':run,
        'attempt_hashes':{str(p.relative_to(HERE)):hashlib.sha256(p.read_bytes()).hexdigest() for p in out.rglob('*') if p.is_file()},
        'ownership_error':'Post-enable equality confused post-set stored ownership with later native setting changes; GUI None became original controllers/tooltips list.',
        'correction':'Bounded synchronous Python return observer records exactly19 _set raw typed readbacks and compares public get_status ownership at that instant. Post-enable differences are recorded, not assumed forbidden. Exact19 original restoration remains mandatory.',
        'write_error':'WinError5 on evidence atomic replacement while reader was open.',
        'write_correction':'At most20 attempts/10ms delay of only evidence replace on PermissionError; no native operations or assertions retried.',
        'status':'PASS_NO_NATIVE_CALLS','compiled':files,'preserved_candidate_and_all_bounds':True}
(HERE/'collector_correction_test_error.json').write_text(json.dumps(record,indent=2))
print(json.dumps({'status':record['status'],'original_attempt_files_preserved':len(record['attempt_hashes']),'no_native_calls':True}))
