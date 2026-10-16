import json,sys,hashlib
from pathlib import Path
sys.dont_write_bytecode=True
ROOT=Path('D:/ov/LLM-PDA-Simulator');OUT=Path(__file__).resolve().parent;RUN=OUT/'live_01'
sys.path.insert(0,str(ROOT));from tools.qa import qa_harness as q
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
assert not (OUT/'phase_checkpoint_trusted_smoke.json').exists()
cp=q.load_checkpoint(ROOT/'docs/qa/evidence/TASK-0032/qa_cycle_2/phase_checkpoint_final.json')
rows=[]
for reuse in read(RUN/'offline_reuse.json'):
    original=next(r for r in cp['checks'] if r['check_id']==reuse['check_id']);row=dict(original)
    row.update(status='PASS_REUSED',reference={'checkpoint':'qa_cycle_2/phase_checkpoint_final.json','sha256':'4dbb18bfca269feac020195edb09e37bb963f4ca4203a01e3860c7f327f52ae3'},provenance={k:reuse[k] for k in ('source_task','source_cycle','source_commit','reason','fingerprint_facts','dependency_facts')});rows.append(row)
checks=read(RUN/'native_checks.json');assert all(r['passed'] for r in checks)
ex=read(RUN/'exit.json');clean=read(RUN/'final_owned_cleanup.json');assert ex['code']==0 and ex['natural'] and not clean['remaining_owned'] and not clean['relevant_listeners']
assert read(RUN/'default_tls_ready.json')['default_certificate_and_hostname_verification'];assert not read(RUN/'source_after.json')['mismatches']
assert not read(RUN/'preservation_after.json')['failures']
log=(RUN/'kit.log').read_text(errors='replace');assert not any(x in log for x in ('[Error]','AssertionError','Traceback (most recent call last)'))
meta={'runtime_before':read(RUN/'dependency_before_launch.json'),'runtime_after':read(RUN/'dependency_after.json'),'config_hashes':read(RUN/'private_config_fingerprints.json'),'helpers_before':read(RUN/'helper_freeze.json'),'launch':read(RUN/'launch.json'),'profile_exclusions':[],'scope':'Fresh narrow new trusted deployment startup/public stage-frame/same-service health and natural cleanup; no scientific trials or authenticated browser/media proof'}
paths=list(read(RUN/'source_before_launch.json')['sha256'])+[str((RUN/p).relative_to(ROOT)).replace('\\','/') for p in ('prepare.py','native_observer.py','launch.py')]
fp=q.fingerprint(ROOT,paths,meta)
rows.append(dict(check_id='T32-new_trusted_deployment_smoke',status='PASS_CURRENT',origin={'task':'TASK-0032','cycle':2,'continuation':'owner environment resume','commit':'a5d47674615134e88d353cd743f41386b336b79d'},candidate=read(RUN/'source_after.json'),reference=None,domains=['authority','task32_native','task32_browser'],dependencies=list(meta),valid=True,invalidation_reason=None,fingerprint_facts=fp,fingerprint_digest=fp['digest'],dependency_facts=meta,evidence={str(p.relative_to(OUT)):sha(p) for p in RUN.rglob('*') if p.is_file() and '__pycache__' not in p.parts}))
value={'schema_version':1,'task_id':'TASK-0032','cycle':2,'continuation':'owner environment resume, not repair3','checks':rows,'map':cp['map'],'prior_checkpoint_sha256':'4dbb18bfca269feac020195edb09e37bb963f4ca4203a01e3860c7f327f52ae3','overall_qa_complete':False,'remaining':'Original R1 browser/fullnative/edge/confidence remains required'}
q.save_checkpoint(OUT/'phase_checkpoint_trusted_smoke.json',value)
(OUT/'checkpoint_trusted_smoke_validation.json').write_text(json.dumps({'errors':q.validate_checkpoint(value),'native_assertions':len(checks),'reused_phases':5,'sha256':sha(OUT/'phase_checkpoint_trusted_smoke.json')},indent=2))
print(json.dumps({'sha256':sha(OUT/'phase_checkpoint_trusted_smoke.json'),'native_assertions':len(checks)}))
