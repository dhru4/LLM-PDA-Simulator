"""Final immutable-evidence check only; no native/test imports or launch."""
import ast,hashlib,json
from pathlib import Path
from datetime import datetime,timezone
ROOT=Path('D:/ov/LLM-PDA-Simulator');HERE=Path(__file__).resolve().parent
base=ROOT/'docs/qa/evidence/TASK-0028'
prior=json.loads((base/'owner_override_3_20261003/prior_task3_snapshot.json').read_text())
protected=json.loads((base/'orchestrator/kit1103_owner_approval_20261003/preservation_before_migration_preqa.json').read_text())
tree=ast.parse((HERE.parent/'saved_migration_cases_1/run_saved_cases.py').read_text())
pin=next(node for node in ast.walk(tree) if isinstance(node,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='expected_sources' for t in node.targets))
candidate=ast.literal_eval(pin.value)
rows=[]
for group,values in (('prior1932',prior['files']),('protected1273',protected['protected']),('candidate9',[{'path':p,'sha256':v} for p,v in candidate.items()])):
    for row in values:
        p=Path(row['path']);p=p if p.is_absolute() else ROOT/p
        expected=row.get('sha256',row.get('expected_sha256'));actual=hashlib.sha256(p.read_bytes()).hexdigest() if p.is_file() else None
        rows.append({'group':group,'path':str(p),'expected':expected,'actual':actual,'match':actual==expected})
result={'utc':datetime.now(timezone.utc).isoformat(),'scope':'Final preservation only after signed FAIL; no testing/investigation','counts':{g:sum(r['group']==g for r in rows) for g in ('prior1932','protected1273','candidate9')},'mismatches':[r for r in rows if not r['match']],'rows':rows}
(HERE/'preservation_after_failure.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
assert result['counts']=={'prior1932':1932,'protected1273':1273,'candidate9':9}
assert not result['mismatches'],result['mismatches']
with (HERE/'qa_report.md').open('a',encoding='utf-8') as f:f.write('\nFinal preservation supplement: all1932 prior Task3,1273 protected and9 current candidate rows match their immutable expected hashes. [Machine receipt](preservation_after_failure.json). No further test or native action.\n')
print(json.dumps({'result':'PASS_PRESERVATION_ONLY','counts':result['counts'],'mismatches':0}))
