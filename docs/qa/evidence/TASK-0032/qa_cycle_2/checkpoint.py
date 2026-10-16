import copy,json,sys
from offline import ROOT,OUT,q,sha,save,snapshot
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
name=sys.argv[1];assert not (OUT/name).exists()
source=snapshot();assert not source['mismatches']
old=q.load_checkpoint(ROOT/'docs/qa/evidence/TASK-0032/qa_cycle_1/phase_checkpoint_final.json')
runtime=read(OUT/'runtime_after_offline.json');rows=[]
for command in read(OUT/'offline_results.json'):
    prior=next(x for x in old['checks'] if x['check_id']=='T32-'+command['name'])
    metadata=copy.deepcopy(prior['fingerprint_facts']['metadata']);metadata.update(cycle=2,runtime=runtime)
    paths=[r['path'] for r in prior['fingerprint_facts']['files']]
    paths=[p.replace('qa_cycle_1/offline.py','qa_cycle_2/offline.py') for p in paths]
    fp=q.fingerprint(ROOT,paths,metadata)
    rows.append(dict(check_id=prior['check_id'],status='PASS_CURRENT' if command['exit']==0 else 'FAIL',origin={'task':'TASK-0032','cycle':2,'commit':metadata['commit']},candidate=source,reference=None,domains=prior['domains'],dependencies=prior['dependencies'],valid=command['exit']==0,invalidation_reason=None,fingerprint_digest=fp['digest'],fingerprint_facts=fp,dependency_facts=metadata,evidence={command['log']:sha(OUT/command['log']),'offline_results.json':sha(OUT/'offline_results.json')}))
reuse=read(OUT/'javascript_pass_reused.json');js=copy.deepcopy(next(x for x in old['checks'] if x['check_id']=='T32-javascript'))
js.update(status='PASS_REUSED',candidate=source,reference={'checkpoint':'docs/qa/evidence/TASK-0032/qa_cycle_1/phase_checkpoint_final.json','sha256':sha(ROOT/'docs/qa/evidence/TASK-0032/qa_cycle_1/phase_checkpoint_final.json')},provenance={k:reuse[k] for k in ['source_task','source_cycle','source_commit','reason','fingerprint_facts','dependency_facts']})
rows.append(js)
for phase in ['native_smoke','native_feature_regression','browser_xr_media','edge_security','final_confidence_gate']:
    rows.append(dict(check_id='T32-'+phase,status='NOT_EXECUTED',origin={'task':'TASK-0032','cycle':2},candidate=source,reference=None,domains=['authority','task32_native','task32_browser'],dependencies=['python','node','installed_websockets','kit','viewport','cloudxr','profile','browser','credentials_recipe','fixtures','helpers'],valid=False,invalidation_reason='Required current result pending'))
value={'schema_version':1,'task_id':'TASK-0032','cycle':2,'checks':rows,'map':old['map'],'profile_exclusions':[]}
q.save_checkpoint(OUT/name,value)
save(name+'.validation.json',{'errors':q.validate_checkpoint(q.load_checkpoint(OUT/name)),'sha256':sha(OUT/name)})
if not (OUT/'checkpoint_dependency_map.json').exists():save('checkpoint_dependency_map.json',old['map'])
print(json.dumps({'checkpoint':name,'fresh':4,'reused':1}))
