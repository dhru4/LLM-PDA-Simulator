"""Detached completed-run review; does not import native APIs or launch apps."""
import difflib
import hashlib
import json
from pathlib import Path

BASE = Path(__file__).resolve().parent
RUN = BASE / 'runs/20261004T052806332839Z-aedf1b58d2f140dd8cd5b88af62127e0'
OUT = RUN / 'independent_review'
OUT.mkdir(exist_ok=True)
def read(name):
    return json.loads((RUN / name).read_text(encoding='utf-8-sig'))
def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

a=read('public_016_xr_source_prepared.json')
b=read('public_024_xr_source_running_end.json')
assert a['root']==b['root'] and a['edit_target']==b['edit_target']
assert set(a['texts'])==set(b['texts'])
diffs=[]
for key in a['texts']:
    text=''.join(difflib.unified_diff(a['texts'][key].splitlines(True),b['texts'][key].splitlines(True),fromfile='prepared:'+key,tofile='running:'+key))
    path=OUT/'xr_motion.diff'
    path.write_text(text,encoding='utf-8',newline='')
    diffs.append({'path':str(path),'sha256':digest(path),'changed_lines':[v for v in text.splitlines() if v.startswith(('+','-')) and not v.startswith(('+++','---'))]})
s=read('native_evidence.json'); w=read('wrapper.json')
running=read('public_023_running_samples.json')
motion={'samples':len(running),'simulation_time_range':[running[0]['actual_simulation_time'],running[-1]['actual_simulation_time']],
        'physical_head_exact':all(v['scale']['head']['physical']['matrix']==running[0]['scale']['head']['physical']['matrix'] for v in running),
        'physx_first_last':[running[0]['actual_physx'],running[-1]['actual_physx']],
        'virtual_left_first_last':[running[0]['scale']['left_eye']['virtual_world']['translation'],running[-1]['scale']['left_eye']['virtual_world']['translation']]}
checks=[{'name':v['name'],'passed':v['passed']} for v in s['checks']]
clean=[{'name':v['name'],'passed':v['passed']} for v in s['cleanup']]
log=(RUN/'kit_run.log').read_text(encoding='utf-8',errors='replace')
errors=[line for line in log.splitlines() if '[Error]' in line or 'Traceback (most recent' in line or '[Fatal]' in line]
summary={'checks':checks,'failed':[v for v in checks if not v['passed']], 'cleanup':clean,'exceptions':s['exceptions'],
         'candidate_release':s['candidate_release'],'motion':motion,'source_diffs':diffs,'native_errors':errors,
         'wrapper':{k:w[k] for k in ('kit_pid','termination_kind','forced_termination','process_exit_code','all_owned_absent_within_30s','remaining_owned','owner_meta_preserved','shared_profile_rows_match')},
         'last_owned_sample':w['owned_shutdown_samples'][-1]}
(OUT/'detached_review.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
print(json.dumps({'checks':len(checks),'failed':summary['failed'],'cleanup':clean,'motion':motion,'native_errors':errors,'wrapper':summary['wrapper'],'changed_lines':diffs[0]['changed_lines']},indent=2))
