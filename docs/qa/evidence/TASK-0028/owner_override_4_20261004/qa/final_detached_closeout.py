"""Final detached evidence/preservation review; no native imports or controls."""
import ast
import hashlib
import json
from pathlib import Path
import re
import subprocess
from types import SimpleNamespace
from datetime import datetime, timezone

ROOT = Path('D:/ov/LLM-PDA-Simulator')
BASE = ROOT/'docs/qa/evidence/TASK-0028/owner_override_4_20261004'
RUN = BASE/'qa/saved_migration_cases_2/runs/20261004T194533037591Z-66c6ab82629448dbbe70d31356136079'
OUT = BASE/'qa/final_extra4_handoff'
OUT.mkdir(exist_ok=False)
def read(p): return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def put(name, value): (OUT/name).write_text(json.dumps(value, indent=2), encoding='utf-8')

prior = read(BASE/'prior_task3_snapshot.json')['files']
protected = read(ROOT/'docs/qa/evidence/TASK-0028/orchestrator/kit1103_owner_approval_20261003/preservation_before_migration_preqa.json')['protected']
candidate = read(BASE/'qa/tier1_desktop_routing_summary.json')['source_rows']
groups = {'prior': [(Path(x['path']),x['sha256']) for x in prior],
          'protected': [(ROOT/x['path'],x['expected_sha256']) for x in protected],
          'candidate': [(ROOT/x['path'],x['expected']) for x in candidate]}
preservation = {'utc':datetime.now(timezone.utc).isoformat(), 'groups':{}}
for name, rows in groups.items():
    preservation['groups'][name] = {'count':len(rows),'mismatches':[{'path':str(p),'expected':h,'actual':sha(p) if p.exists() else None} for p,h in rows if not p.exists() or sha(p)!=h]}
for name,args in [('branch',['branch','--show-current']),('head',['rev-parse','HEAD']),('task2_ref',['rev-parse','xr/task-02-webxr-streaming'])]:
    preservation[name] = subprocess.check_output(['git',*args],cwd=ROOT,text=True).strip()
preservation['source_usd_sha256']=sha(ROOT/'scenes/highway_v4_physics.usda')
put('independent_preservation.json',preservation)

# Extract only the protected, pure motion_at function for detached arithmetic.
writer = ROOT/'extension/llm_pda.simulator/llm_pda_simulator/traffic_provider.py'
node = next(n for n in ast.walk(ast.parse(writer.read_text())) if isinstance(n,ast.FunctionDef) and n.name=='motion_at')
scope={};exec(compile(ast.Module(body=[node],type_ignores=[]),str(writer),'exec'),scope)
motion = scope['motion_at']; owner = SimpleNamespace(meters_per_unit=.01)
def pos(text,role):
    tail=text[text.index('def Xform "'+role+'"'):]
    match=re.search(r'double3 xformOp:translate = \(([^)]+)\)',tail)
    return [float(x.strip()) for x in match.group(1).split(',')]
review={'scope':'Normal protected kinematic writer attribution, not cross-version PhysX trajectory equivalence.',
        'writer_hashes':{str(writer.relative_to(ROOT)):sha(writer), 'extension/llm_pda.simulator/llm_pda_simulator/omniverse_world_adapter.py':sha(ROOT/'extension/llm_pda.simulator/llm_pda_simulator/omniverse_world_adapter.py')},'cases':[]}
for c in read(RUN/'native_evidence.json')['completed_cases']:
    prefix=c['case'].split('_',1)[0]+'_'
    prep=read(next(RUN.glob('public_*_'+prefix+'*saved_preparation.json')))
    before=read(next(RUN.glob('raw_source_*_'+prefix+'*prepared.json')))
    after=read(next(RUN.glob('raw_source_*_'+prefix+'*finished_before_reset.json')))
    log=read(c['logs']['last_saved_events']['path'])
    scenario=prep['public_sources']['scenario']; bt=next(iter(before['texts'].values()));at=next(iter(after['texts'].values()))
    fired=[e for e in log['events'] if e.get('event_type')=='scheduler_event']
    values=[]
    for role,cfg in scenario['traffic'].items():
        p0,p1=pos(bt,role),pos(at,role)
        if not cfg['enabled']:
            values.append({'role':role,'disabled_exact':p0==p1});continue
        v={'motion_origin_time_s':0.,'motion_origin_z_units':p0[2], 'motion_initial_speed_mps':float(cfg['speed_mps']), 'motion_target_speed_mps':float(cfg['speed_mps']), 'motion_rate_mps2':0.}
        for event in fired:
            spec=next(x for x in scenario['events'] if x['id']==event['details']['event_id']);action=spec['action']
            if action['type']=='traffic_speed_change' and action['target']==role:
                t=event['trial_time_s'];z,speed=motion(owner,v,t)
                v.update(motion_origin_time_s=t,motion_origin_z_units=z,motion_initial_speed_mps=speed,motion_target_speed_mps=float(action['target_speed_mps']),motion_rate_mps2=abs(float(action['rate_mps2'])))
        expected,_=motion(owner,v,c['last_simulation_time'])
        values.append({'role':role,'before':p0,'after':p1,'expected_z_from_pinned_motion_and_logged_event':expected,'raw_z_residual':p1[2]-expected,'xy_exact':p0[:2]==p1[:2]})
    review['cases'].append({'case':c['case'],'time_s':c['last_simulation_time'],'scheduler_events':fired,'HMI_execution':c.get('HMI_execution'),'values':values})
put('final_source_value_writer_review.json',review)
print(json.dumps({'preservation':preservation,'case_count':len(review['cases']),'z_residuals':[v['raw_z_residual'] for c in review['cases'] for v in c['values'] if 'raw_z_residual' in v]}))
