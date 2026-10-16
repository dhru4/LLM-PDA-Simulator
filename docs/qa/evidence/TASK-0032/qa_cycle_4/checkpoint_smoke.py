import sys,json
from pathlib import Path
sys.dont_write_bytecode=True
import offline as o
q=o.q;OUT=o.OUT;ROOT=o.ROOT;RUN=OUT/'smoke'
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
cp=q.load_checkpoint(OUT/'phase_checkpoint_offline.json')
checks=read(RUN/'native_checks.json');assert len(checks)==15 and all(x['passed'] for x in checks)
ex=read(RUN/'exit.json');clean=read(RUN/'final_owned_cleanup.json');assert ex['code']==0 and ex['natural'] and not clean['remaining_owned'] and not clean['relevant_listeners']
assert not read(RUN/'source_after.json')['mismatches'] and not read(RUN/'preservation_after.json')['failures']
log=(RUN/'kit.log').read_text(errors='replace');assert not any(x in log for x in ('[Error]','AssertionError','Traceback (most recent call last)'))
meta={'runtime_before':read(RUN/'dependency_before_launch.json'),'runtime_after':read(RUN/'dependency_after.json'),'config_hashes':read(RUN/'private_config_fingerprints.json'),'helpers_before':read(RUN/'helper_freeze.json'),'launch':read(RUN/'launch.json'),'parent_preflight':read(RUN/'parent_dependency_preflight.json'),'profile_exclusions':[],'scope':'Corrected narrow parent dependency/import, trustedTLS, stage/public-frame/same-service health and natural cleanup; no trial/media acceptance claim'}
paths=list(read(RUN/'source_before_launch.json')['sha256'])+[str((RUN/p).relative_to(ROOT)).replace('\\','/') for p in ('prepare.py','native_observer.py','launch.py')]
fp=q.fingerprint(ROOT,paths,meta)
row=next(r for r in cp['checks'] if r['check_id']=='T32-native_smoke')
row.update(status='PASS_CURRENT',valid=True,invalidation_reason=None,origin={'task':'TASK-0032','cycle':4,'commit':'a5d47674615134e88d353cd743f41386b336b79d'},candidate=o.snapshot(),fingerprint_facts=fp,fingerprint_digest=fp['digest'],dependency_facts=meta,evidence={str(p.relative_to(OUT)).replace('\\','/'):o.sha(p) for p in RUN.rglob('*') if p.is_file()})
assert not q.validate_checkpoint(cp);q.save_checkpoint(OUT/'phase_checkpoint_smoke.json',cp)
o.save('checkpoint_smoke_validation.json',{'errors':q.validate_checkpoint(cp),'native_assertions':15,'offline_reused':5,'sha256':o.sha(OUT/'phase_checkpoint_smoke.json')})
print(json.dumps({'native_assertions':15,'natural_exit':0,'sha256':o.sha(OUT/'phase_checkpoint_smoke.json')}))
