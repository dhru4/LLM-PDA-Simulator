"""Read-only immutable snapshot checks; no native/test imports."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,subprocess
ROOT=Path('D:/ov/LLM-PDA-Simulator');HERE=Path(__file__).resolve().parent
base=ROOT/'docs/qa/evidence/TASK-0028'
prior=json.loads((base/'owner_override_3_20261003/prior_task3_snapshot.json').read_text())
protected=json.loads((base/'orchestrator/kit1103_owner_approval_20261003/preservation_before_migration_preqa.json').read_text())
rows=[]
for group,values in (('prior1932',prior['files']),('protected1273',protected['protected'])):
    for row in values:
        p=Path(row['path']);p=p if p.is_absolute() else ROOT/p
        expected=row.get('sha256',row.get('expected_sha256'))
        actual=hashlib.sha256(p.read_bytes()).hexdigest() if p.is_file() else None
        rows.append({'group':group,'path':str(p),'expected':expected,'actual':actual,'match':actual==expected})
git={name:subprocess.check_output(args,cwd=ROOT,text=True).strip() for name,args in (
('branch',['git','branch','--show-current']),('head',['git','rev-parse','HEAD']),('task2',['git','rev-parse','xr/task-02-webxr-streaming']))}
result={'utc':datetime.now(timezone.utc).isoformat(),'rows':rows,'counts':{g:sum(r['group']==g for r in rows) for g in ('prior1932','protected1273')},'mismatches':[r for r in rows if not r['match']],'git':git}
(HERE/'fresh_preservation_admission.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
assert result['counts']=={'prior1932':1932,'protected1273':1273},result['counts']
assert not result['mismatches'],result['mismatches']
assert git=={'branch':'codex/xr-task-03-meta-xr-simulator','head':'663bc46017d6ddff83acb283a8615e2e9c90b546','task2':'663bc46017d6ddff83acb283a8615e2e9c90b546'},git
print(json.dumps({'result':'PASS','counts':result['counts'],'git':git}))
