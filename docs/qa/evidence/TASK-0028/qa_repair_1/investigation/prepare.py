"""Prepare bounded public settings diagnostic; preserve QA0 and candidate."""
import difflib
import hashlib
import json
from pathlib import Path
import subprocess
import sys

ROOT=Path('D:/ov/LLM-PDA-Simulator');HERE=Path(__file__).resolve().parent
QA0=ROOT/'docs/qa/evidence/TASK-0028/qa_cycle_0'
sys.path.insert(0,str(ROOT))
from tools.qa import qa_harness as q
EXPECTED_ANCHOR='31c304d94d52246ef13abed05c86aa142b6760e3ce6b8ed70b8515ee383b0cc7'
ANCHOR=Path('C:/Users/Dhru/.codex/visualizations/2026/10/02/01a0fe81-3c1c-7192-8a7f-863a0f2324f3/xr-task-03-r1-preqa-anchor.json')
PLAN_SHA='e9196e308bf9c4a96feec358a24dae0330d9e955430f2970d3dd73acd34f4a5c'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def write(name,value):(HERE/name).write_text(json.dumps(value,indent=2),encoding='utf-8')

plan=ROOT/'docs/qa/evidence/TASK-0028/research/repair1-settings-resolution-plan.md'
raw=plan.read_bytes();assert hashlib.sha256(raw).hexdigest()==PLAN_SHA
(HERE/'approved_plan_exact.md').write_bytes(raw)
write('preparation_coordination.json',{'first_observed_plan_sha256':'b7d7f50abf18672b439fd272246d4a9621a0f71b16de994a9a040e3fd2afa0a5','approved_and_reverified_sha256':PLAN_SHA,'classification':'TEST_ERROR coordination/preflight, no native call','root_explanation':'Concurrent Research draft appendix restored to approved bytes before diagnostic; plan then held read-only.','observer_order_amendment':'Manifest17: BEFORE get_profile/get_persistent_path NOT_EXECUTED to avoid constructing a cached profile prefix; AFTER permitted following production access.','preserve_original_qa0':True,'cycle_count_delta':0})
record=q.parse_pre_qa_manifest(ROOT/'docs/tasks/active/TASK-0028-xr-task-03-meta-xr-simulator.md')
gate=q.run_pre_qa_gate(ROOT,record,approved_anchor=ANCHOR,expected_anchor_digest=EXPECTED_ANCHOR)
write('independent_pre_qa.json',gate)
assert gate['result']=='PRE_QA_READY' and len(gate['evidence'])==105 and not gate['failed_required_ids']
prior=json.loads((QA0/'scope_final.json').read_text())
rows=[]
for row in prior['rows']:
    actual=sha(ROOT/row['path'])
    rows.append({'path':row['path'],'group':row['group'],'expected':row['sha256'],'actual':actual,'match':actual==row['sha256']})
history=[{'path':str(p.relative_to(ROOT)),'sha256':sha(p)} for p in sorted(QA0.rglob('*')) if p.is_file()]
write('qa0_immutable_before.json',history)
branch=subprocess.check_output(['git','branch','--show-current'],cwd=ROOT,text=True).strip()
head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
write('scope_before.json',{'branch':branch,'head':head,'preserved':1273,'candidate':6,'rows':rows})
assert branch=='codex/xr-task-03-meta-xr-simulator' and head=='663bc46017d6ddff83acb283a8615e2e9c90b546'
assert len(rows)==1279 and all(r['match'] for r in rows)
prior_tier=json.loads((QA0/'tier1_summary.json').read_text());assert prior_tier['status']=='PASS'
write('tier1_summary.json',{'status':'PASS','scope':'Evidence-only diagnostic on unchanged candidate; exact-input Tier1 reuse, not fresh acceptance','original':str(QA0/'tier1_summary.json'),'original_sha256':sha(QA0/'tier1_summary.json')})

addition='''
def typed(value):
    if value is None or isinstance(value,(str,bool,int,float,list,tuple,dict)):
        return {'value':plain(value),'type':type(value).__name__,'status':'EXECUTED'}
    return {'status':'NOT_EXECUTED','type':type(value).__name__,'error':'Unsupported public value type','repr':str(value)[:256]}

def bounded_read(method,arg):
    try: return typed(method(arg))
    except Exception as exc: return {'status':'NOT_EXECUTED','error_type':type(exc).__name__,'error':str(exc)[:512]}

def resolution_snapshot(phase,core,xrs):
    entries=[
      (('profile/persistent/matteObject/overrideStage','vr'),'/xr/profile/vr/matteObject/overrideStage'),
      (('profile/persistent/alphaBlend/overrideStage','vr'),'/xr/profile/vr/alphaBlend/overrideStage'),
      (('profile/persistent/alphaBlend/translucencyAsOpacityOverride','vr'),'/xr/profile/vr/alphaBlend/translucencyAsOpacityOverride'),
      ('persistent/system/openxr/runtime','/xr/system/openxr/runtime'),
      (('profile/persistent/system/display','vr'),'/xr/profile/vr/system/display')]
    result={'phase':phase,'utc':utc(),'native_enabled':core.is_xr_enabled(),'persistence':typed(SETTINGS.get('/xr/persistence/enabled')),'tokens':[]}
    if phase=='before':
        result['python_profile_prefix']={'status':'NOT_EXECUTED','reason':'Approved observer-order amendment: get_profile constructor can cache persistence prefix; do not instantiate before production.'}
    else:
        try: result['python_profile_prefix']=typed(core.get_profile('vr').get_persistent_path())
        except Exception as exc: result['python_profile_prefix']={'status':'NOT_EXECUTED','error_type':type(exc).__name__,'error':str(exc)}
    for token,fixed in entries:
        item={'token':plain(token),'fixed_candidate_write_path':fixed}
        for key,method in [('actual',xrs.get_setting),('default',xrs.get_default_setting),('location',xrs.get_setting_location),('default_location',xrs.get_default_setting_location)]:
            item[key]=bounded_read(method,token)
        paths={fixed}
        for key in ('location','default_location'):
            location=item[key].get('value')
            if isinstance(location,str) and location.startswith('/') and len(location)<=256:
                paths.add(location)
            else:
                item[key+'_raw_read']={'status':'NOT_EXECUTED','reason':'No bounded absolute Carb location was returned'}
        assert len(paths)<=3
        item['raw_carb']={path:bounded_read(SETTINGS.get,path) for path in sorted(paths)}
        result['tokens'].append(item)
    assert len(result['tokens'])==5
    return result

'''
source=(QA0/'meta_smoke_probe.py').read_text()
source=source.replace('async def updates(n):',addition+'async def updates(n):',1)
assert source.count("STATE['native_before']=native(owner,core,xrs,openxr)")==1
source=source.replace("STATE['native_before']=native(owner,core,xrs,openxr)","STATE['resolution_snapshots']=[resolution_snapshot('before',core,xrs)]",1)
start=source.index('        accepted=owner.start_viewing()')
end=source.index('    except Exception as exc:',start)
source=source[:start]+'''        try:
            accepted=owner.start_viewing()
        except Exception as exc:
            STATE['candidate_start_exception']={'type':type(exc).__name__,'message':str(exc),'utc':utc()}
            STATE['resolution_snapshots'].append(resolution_snapshot('after_or_catch',core,xrs))
            STATE['immediate_owned_settings']=owner.get_status()
            save()
            raise
        STATE['resolution_snapshots'].append(resolution_snapshot('after_or_catch',core,xrs))
        STATE['immediate_owned_settings']=owner.get_status()
        STATE['unexpected_start_return']=plain(accepted)
        save()
        # No await between production return/catch and the after snapshot.
        # Stop immediately in finally; no render capture or later acceptance.
''' +source[end:]
# Remove the unused normal smoke observation/capture helper from diagnostic.
a=source.index('def native(owner,core,xrs,openxr):');b=source.index('def typed(value):',a)
source=source[:a]+source[b:]
compile(source,str(HERE/'settings_probe.py'),'exec')
(HERE/'settings_probe.py').write_text(source,encoding='utf-8')
original=(QA0/'meta_smoke_probe.py').read_text()
(HERE/'settings_probe_delta.diff').write_text(''.join(difflib.unified_diff(original.splitlines(True),source.splitlines(True),fromfile='immutable_qa0/meta_smoke_probe.py',tofile='investigation/settings_probe.py')),encoding='utf-8')
wrapper=(QA0/'run_native_smoke.py').read_text().replace("HERE/'meta_smoke_probe.py'","HERE/'settings_probe.py'")
wrapper=wrapper.replace("print(json.dumps(wrapper),flush=True)","print(json.dumps({k:wrapper[k] for k in ('run_id','kit_pid','has_exited','process_exit_code','termination_kind','owner_meta_preserved')}),flush=True)")
compile(wrapper,str(HERE/'run_diagnostic.py'),'exec')
(HERE/'run_diagnostic.py').write_text(wrapper,encoding='utf-8')
cleanup=(QA0/'check_cleanup.ps1').read_text().replace('qa_cycle_0/native_smoke','qa_repair_1/investigation/native_smoke')
(HERE/'check_cleanup.ps1').write_text(cleanup,encoding='utf-8')
write('helper_preflight.json',{'status':'PASS_NO_NATIVE_CALLS','five_tokens_two_snapshots':True,'snapshot_after_before_any_yield':True,'no_before_profile_instantiation':True,'no_capture_settings_flags_private_api_changes':True,'diagnostic_source_sha256':sha(HERE/'settings_probe.py'),'wrapper_sha256':sha(HERE/'run_diagnostic.py'),'qa0_helper_sha256':sha(QA0/'meta_smoke_probe.py'),'qa0_files_preserved':len(history),'candidate_unchanged':True,'frozen_gate':'PRE_QA_READY105'})
print(json.dumps({'status':'READY','scope_rows':len(rows),'qa0_files':len(history),'frozen_gate':gate['result'],'plan_sha':PLAN_SHA},indent=2))
