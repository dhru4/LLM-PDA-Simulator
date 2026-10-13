"""Evidence-only per-phase checkpoints using the repository's supported harness."""
import json,sys
from pathlib import Path
from offline import ROOT,OUT,q,sha,save,snapshot
name=sys.argv[1]
assert not (OUT/name).exists()
source=snapshot();assert not source['mismatches']
runtime=json.loads((OUT/'runtime_after_offline.json').read_text())
scope=json.loads((ROOT/'docs/qa/evidence/TASK-0032/orchestrator/approved_scope_r1.json').read_text())
common=['PROJECT_RULES.md','docs/qa/QA_PROTOCOL.md','docs/XR_WEBXR_GOVERNANCE.md','docs/qa/evidence/TASK-0032/orchestrator/qa_scope_r1.md','docs/qa/evidence/TASK-0032/orchestrator/approved_scope_r1.json','docs/qa/evidence/TASK-0032/orchestrator/baseline_before_task7.json']
js=[p.relative_to(ROOT).as_posix() for base in ['clients/xr_gateway','clients/xr_participant'] for p in (ROOT/base).rglob('*') if p.is_file() and p.suffix in {'.js','.mjs','.json'}]
allsource=list(source['sha256'])
mapping={
 'domain_paths':{'task32_native':['app_exts/**','extension/**','tools/**','tests/**','apps/**','scenes/**','conditions/**','scenarios/**'],'task32_browser':['clients/**'],'authority':['docs/**','PROJECT_RULES.md','AGENTS.md']},
 'protected_domains':[],
 'scope_limit':'Task32 evidence-only map. Does not change global harness or authorize reuse without exact fingerprint/dependency and original full-regression checks.'
}
rows=[]
commands=json.loads((OUT/'offline_results.json').read_text())
for c in commands:
    check_id='T32-'+c['name'];paths=common+(js if c['name']=='javascript' else allsource)+['docs/qa/evidence/TASK-0032/qa_cycle_1/offline.py']
    facts={'runtime':runtime,'source_task':'TASK-0032','cycle':1,'commit':'a5d47674615134e88d353cd743f41386b336b79d','private_config':'not applicable offline'}
    fp=q.fingerprint(ROOT,paths,facts)
    rows.append(dict(check_id=check_id,status='PASS_CURRENT' if c['exit']==0 else 'FAIL',origin={'task':'TASK-0032','cycle':1,'commit':facts['commit']},candidate=source,reference=None,domains=['authority','task32_browser'] if c['name']=='javascript' else ['authority','task32_native','task32_browser'],dependencies=['node'] if c['name']=='javascript' else ['python','installed_websockets'],valid=c['exit']==0,invalidation_reason=None,fingerprint_digest=fp['digest'],fingerprint_facts=fp,dependency_facts=facts,evidence={c['log']:sha(OUT/c['log']),'offline_results.json':sha(OUT/'offline_results.json')}))
for phase in ['native_smoke','native_feature_regression','browser_xr_media','edge_security','final_confidence_gate']:
    rows.append(dict(check_id='T32-'+phase,status='NOT_EXECUTED',origin={'task':'TASK-0032','cycle':1},candidate=source,reference=None,domains=['authority','task32_native','task32_browser'],dependencies=['python','node','installed_websockets','kit','viewport','cloudxr','profile','browser','credentials_recipe','fixtures','helpers'],valid=False,invalidation_reason='No completed current phase result yet'))
checkpoint={'schema_version':1,'task_id':'TASK-0032','cycle':1,'checks':rows,'map':mapping,'map_caveat':'Native phases must include complete before/after runtime/profile/helper/fixture and service observations; missing facts fail closed. No Task31 profile exclusions.'}
q.save_checkpoint(OUT/name,checkpoint)
save(name+'.validation.json',{'errors':q.validate_checkpoint(q.load_checkpoint(OUT/name)),'checkpoint_sha256':sha(OUT/name)})
if not (OUT/'checkpoint_dependency_map.json').exists():save('checkpoint_dependency_map.json',mapping)
print(json.dumps({'saved':name,'PASS_CURRENT':sum(r['status']=='PASS_CURRENT' for r in rows)}))
