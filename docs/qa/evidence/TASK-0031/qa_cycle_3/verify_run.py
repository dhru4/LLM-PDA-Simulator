"""Independent run completion review; never turn an unsuccessful exit into PASS."""
import json,hashlib,re,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[5];HERE=Path(__file__).resolve().parent
name=sys.argv[1];d=HERE/name
read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
n=read(d/'native.json');e=read(d/'exit.json');checks=n['checks']
assert e['exit_code']==0,e
assert not [x for x in checks if not x['passed']]
assert not any((d/p).exists() for p in ['timeout.json','failure.txt','cleanup_failure.txt','stage_cleanup_failure.txt'])
assert read(d/'credentials_cleanup.json')['removed']
owned=read(d/'ownership.json')['identity'];after=read(d/'processes_after.json')
assert not any(all(x[k]==owned[k] for k in ['ProcessId','CreationDate','ExecutablePath']) for x in after)
log=(d/'kit.log').read_text(errors='replace');assert not [x for x in log.splitlines() if '[Error]' in x or 'AssertionError' in x or 'Assertion failed' in x]
cp=read(HERE.parent/'implementation/repair_3/checkpoint-after-01.json')['files'];assert all(hashlib.sha256((ROOT/p).read_bytes()).hexdigest()==v['sha256'] for p,v in cp.items())
assert e['source_sha256_after']=='22ec6c5951943de46c3c1cacf11971486def1b31194f1ee241dc12b9d20a1266'
prior=read(HERE/'prior_evidence_checkpoint.json')['files'];assert all(hashlib.sha256((ROOT/p).read_bytes()).hexdigest()==v for p,v in prior.items())
result={'result':'PASS','run':name,'native_checks':len(checks),'natural_exit':0,'owned_process_absent':True,'credentials_removed':True,'source21_unchanged':True,'prior_evidence_unchanged':len(prior),'error_assertion_free':True}
p=d/'independent_review.json';assert not p.exists();p.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
