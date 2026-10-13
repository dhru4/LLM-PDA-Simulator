import json,sys,os
from pathlib import Path
sys.dont_write_bytecode=True
import offline as o
q=o.q
rows=[]
cp=q.load_checkpoint(o.ROOT/'docs/qa/evidence/TASK-0032/qa_cycle_2/phase_checkpoint_final.json')
for row in cp['checks']:
    if row['status'] not in ('PASS_CURRENT','PASS_REUSED'):continue
    fp=row['fingerprint_facts']; current=q.fingerprint(o.ROOT,[x['path'] for x in fp['files']],fp['metadata'])
    before={x['path']:x['sha256'] for x in fp['files']}
    changed=[x['path'] for x in current['files'] if x['sha256']!=before[x['path']]]
    rows.append({'check_id':row['check_id'],'comparison':q.compare_fingerprints(fp,current),'changed':changed,'native_provenance_limitation':'Historical profile drift and missing ws-before hash retained' if 'native' in row['check_id'] else None})
o.save('checkpoint_reuse_decision.json',{'checks':rows,'decision':'Fresh invalidated JS and four offline commands; no unrelated whole native repeat planned. Existing native observations retained without invented reuse; fresh integration readiness required during browser run.','profile_exclusions':[]})
history={}
for directory in ('qa_cycle_0','qa_cycle_1','qa_cycle_2','qa_environment_resume_20261007'):
    base=o.OUT.parent/directory;seal=o.read(base/'sealed_hashes.json')
    failures=[p for p,h in seal.items() if o.sha(base/p)!=h]
    history[directory]={'count':len(seal),'failures':failures};assert not failures
o.save('history_before.json',history)
assert not o.snapshot()['mismatches']
print(json.dumps({'history':history,'reuse':rows},indent=2))
