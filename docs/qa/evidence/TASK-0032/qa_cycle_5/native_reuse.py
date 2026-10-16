import sys,json
from pathlib import Path
sys.dont_write_bytecode=True
import offline as o
q=o.q
old=o.OUT.parent/'qa_cycle_4';cp=q.load_checkpoint(old/'phase_checkpoint_smoke.json');row=next(r for r in cp['checks'] if r['check_id']=='T32-native_smoke')
fp=row['fingerprint_facts'];current=q.fingerprint(o.ROOT,[r['path'] for r in fp['files']],fp['metadata']);comparison=q.compare_fingerprints(fp,current)
drift=[]
for phase in ('runtime_before','runtime_after'):
    for p,h in row['dependency_facts'][phase]['files'].items():
        actual=o.sha(p)
        if actual!=h:drift.append({'phase':phase,'path':p,'then':h,'now':actual})
value={'repository_fingerprint':comparison,'runtime_drift':drift,'profile_exclusions':[],'decision':'PASS_REUSED' if comparison['result']=='REUSE' and not drift else 'PASSED_OBSERVATIONS_RETAINED; new browser launch performs fresh prerequisite readiness; no unrelated trial rerun','reference_sha256':o.sha(old/'phase_checkpoint_smoke.json'),'fresh_observation_required':'Normal new browser run current same-context render/service health and owned cleanup'}
o.save('native_reuse_decision.json',value);print(json.dumps(value,indent=2))
