"""File-only successor composition. No tests, gate or native launch."""
import ast,difflib,hashlib,json,shutil
from pathlib import Path
ROOT=Path('D:/ov/LLM-PDA-Simulator');BASE=Path(__file__).resolve().parent
HERE=BASE/'saved_migration_cases_1';HERE.mkdir(exist_ok=False)
OLD=ROOT/'docs/qa/evidence/TASK-0028/owner_override_3_20261003/qa/saved_migration_cases_1'
checkpoint=json.loads((OLD/'prepared_checkpoint.json').read_text())
for name,expected in checkpoint['files'].items():
    assert hashlib.sha256((OLD/name).read_bytes()).hexdigest()==expected
    shutil.copyfile(OLD/name,HERE/name)

old_probe=(OLD/'saved_cases_probe.py').read_text();probe=old_probe
probe=probe.replace("check('desktop_original_source_routing_true',SETTINGS.get('/app/hydra/renderSettings/saveUsdAttributes') is True,SETTINGS.get('/app/hydra/renderSettings/saveUsdAttributes'))", "check('desktop_effective_source_routing_false',SETTINGS.get('/app/hydra/renderSettings/saveUsdAttributes') is False,SETTINGS.get('/app/hydra/renderSettings/saveUsdAttributes'))")
insert=r'''
def protected_iso(stage,raw):
    # Only the exact public stage session layer is the approved renderer domain.
    # Any other layer's ISO opinion remains in the strict protected comparison.
    session_id=stage.GetSessionLayer().identifier
    return {'composed':raw['composed'],'layer_specs':[row for row in raw['layer_specs'] if row['layer']!=session_id]}

def renderer_values():
    keys=('/app/hydra/renderSettings/saveUsdAttributes','/app/hydra/renderSettings/readUsdAttributes','/app/hydra/renderSettings/useFabricAttributes','/rtx/post/tonemap/filmIso')
    return {key:{'value':plain(SETTINGS.get(key)),'type':type(SETTINGS.get(key)).__name__} for key in keys}

def record_layer_domains(stage,label):
    # Full raw source texts already remain in source(); preserve every runtime
    # layer separately, without treating every anonymous layer as renderer-owned.
    session=stage.GetSessionLayer();number=len(STATE.get('layer_domain_records',[]))+1
    name='runtime_layers_'+str(number).zfill(3)+'_'+label+'.json'
    if (OUT/name).exists():raise AssertionError('Runtime layer evidence already exists')
    layers=[{'identifier':layer.identifier,'real_path':layer.realPath,'anonymous':layer.anonymous,'is_exact_session':layer.identifier==session.identifier,'text':layer.ExportToString()} for layer in stage.GetLayerStack()]
    write(name,{'label':label,'utc':utc(),'exact_session_layer':session.identifier,'layers':layers,'renderer_values':renderer_values(),
                'ownership':'Only exact stage session render opinions admitted by desktopFalse design; other runtime opinions require independent attribution, not an anonymous-layer waiver.'})
    record={'artifact':name,'sha256':hashlib.sha256((OUT/name).read_bytes()).hexdigest(),'exact_session_layer':session.identifier}
    STATE.setdefault('layer_domain_records',[]).append(record)
    return record

'''
probe=probe.replace('def source(stage,label):',insert+'def source(stage,label):')
probe=probe.replace('    return facts,texts\n',"    facts['protected_iso']=protected_iso(stage,facts['iso'])\n    facts['runtime_layer_record']=record_layer_domains(stage,label)\n    return facts,texts\n",1)
probe=probe.replace("keys=('source_serializations','edit_target','root','authored_transforms','timeline_playing','iso')", "keys=('source_serializations','edit_target','root','authored_transforms','timeline_playing','protected_iso')")
probe=probe.replace("other_keys=('edit_target','root','authored_transforms','timeline_playing','iso')", "other_keys=('edit_target','root','authored_transforms','timeline_playing','protected_iso')")
probe=probe.replace("expected_iso=copy.deepcopy(before['iso'])", "expected_iso=copy.deepcopy(before['protected_iso'])")
probe=probe.replace("facts['iso']==expected_iso", "facts['protected_iso']==expected_iso")
probe=probe.replace("check('bounded_world_ISO_camera_edit_identity',iso==expected_iso", "check('bounded_world_ISO_camera_edit_identity',protected_iso(stage,iso)==expected_iso")
probe=probe.replace("            facts,texts=source(stage,label)\n", "            check('effective_routing_false_'+label,SETTINGS.get('/app/hydra/renderSettings/saveUsdAttributes') is False,renderer_values())\n            facts,texts=source(stage,label)\n",1)
probe=probe.replace("            driver=stage.GetPrimAtPath(carry.DRIVER);cache=UsdGeom.XformCache()", "            check('effective_routing_false_bounded_world',SETTINGS.get('/app/hydra/renderSettings/saveUsdAttributes') is False,None)\n            driver=stage.GetPrimAtPath(carry.DRIVER);cache=UsdGeom.XformCache()")
boundary=r'''
        def first_boundary(label):
            driver=stage.GetPrimAtPath(carry.DRIVER)
            iso={'composed':driver.GetAttribute('exposure:iso').Get(),'layer_specs':[{'layer':layer.identifier,'has_default':spec.HasInfo('default'),'default':spec.GetInfo('default')} for layer in stage.GetLayerStack() if (spec:=layer.GetAttributeAtPath(carry.DRIVER+'.exposure:iso')) is not None]}
            STATE.setdefault('first_transition_iso',[]).append({'label':label,'utc':utc(),'monotonic':time.monotonic(),'raw_iso':iso,'protected_iso':protected_iso(stage,iso),'exact_session_layer':stage.GetSessionLayer().identifier,'trial_time_s':binding.read('trial_status')['time_s'],'timeline_playing':timeline.is_playing(),'renderer_values':renderer_values(),'driver_local':str(UsdGeom.Xformable(driver).GetLocalTransformation()),'edit_target':stage.GetEditTarget().GetLayer().identifier})
            # Primitive in-memory receipts only; no full save or serialization.
            check('first_transition_protected_ISO_'+label,protected_iso(stage,iso)==expected_iso and SETTINGS.get('/app/hydra/renderSettings/saveUsdAttributes') is False,STATE['first_transition_iso'][-1])
'''
probe=probe.replace("        STATE['completed_cases']=[]",boundary+"\n        STATE['completed_cases']=[]")
probe=probe.replace('normalize_condition,normalize_scenario)\n', 'normalize_condition,normalize_scenario,first_boundary if index==0 else None)\n')
probe=probe.replace("cleanup_read('source_disk_frozen_closure'", "cleanup_read('effective_routing_false_after_service',lambda:SETTINGS.get('/app/hydra/renderSettings/saveUsdAttributes'),lambda value:value is False)\n        if closure is not None:cleanup_read('source_disk_frozen_closure'")
# The preceding replacement adds a duplicated conditional; keep one exact branch.
probe=probe.replace('if closure is not None:cleanup_read(\'effective_routing_false_after_service\'',"cleanup_read('effective_routing_false_after_service'")
(HERE/'saved_cases_probe.py').write_text(probe,encoding='utf-8')

old_core=(OLD/'saved_case_semantics.py').read_text();core=old_core
core=core.replace('normalize_condition,normalize_scenario):','normalize_condition,normalize_scenario,boundary=None):')
core=core.replace('    for _ in range(2):\n','    if boundary is not None:boundary(\'prepared_before_drain\')\n    for drain_index in range(2):\n',1)
core=core.replace("        check(label+'_paused_zero_before_run',not timeline.is_playing() and paused['time_s']==0.0,paused['time_s'])", "        check(label+'_paused_zero_before_run',not timeline.is_playing() and paused['time_s']==0.0,paused['time_s'])\n        if boundary is not None:boundary('paused_drain_'+str(drain_index+1))")
core=core.replace("    binding.control('run',ctx)","    if boundary is not None:boundary('before_guarded_control_request_not_method_entry')\n    binding.control('run',ctx)\n    if boundary is not None:boundary('guarded_control_return')",1)
core=core.replace('            first=sim\n',"            first=sim\n            if boundary is not None:boundary('first_playing_update')\n",1)
(HERE/'saved_case_semantics.py').write_text(core,encoding='utf-8')

old_wrapper=(OLD/'run_saved_cases.py').read_text();wrapper=old_wrapper
wrapper=wrapper.replace('def main():',"def main():\n    raise RuntimeError('PREPARATION_ONLY: successor Root readiness, trusted digest and exact candidate pins not yet supplied; no native dispatch')",1)
# Old161/pins remain historical text only behind explicit fail-closed preparation.
names=tuple(checkpoint['files'])
local={name:hashlib.sha256((HERE/name).read_bytes()).hexdigest() for name in names if name!='run_saved_cases.py'}
a=wrapper.index('    expected_local=');b=wrapper.index('    assert all((HERE/name)',a)
wrapper=wrapper[:a]+'    expected_local='+repr(local)+'\n'+wrapper[b:]
(HERE/'run_saved_cases.py').write_text(wrapper,encoding='utf-8')
for name,new,old in (('saved_cases_probe.py',probe,old_probe),('saved_case_semantics.py',core,old_core),('run_saved_cases.py',wrapper,old_wrapper)):
    ast.parse(new)
    (HERE/(name+'.diff')).write_text(''.join(difflib.unified_diff(old.splitlines(True),new.splitlines(True),fromfile='immutable_extra3/'+name,tofile='prepared_extra4/'+name)),encoding='utf-8')
result={'state':'PREPARATION_ONLY_NO_QA_VERDICT_NO_LAUNCH','prior_source':str(OLD),'prior_checkpoint_sha256':hashlib.sha256((OLD/'prepared_checkpoint.json').read_bytes()).hexdigest(),
 'files':{name:hashlib.sha256((HERE/name).read_bytes()).hexdigest() for name in names},
 'cases_and_bounds':'Same original12 saved cases and180wall/120sim/18000updates/2048samples;3000native/3060wrapper; postquit30s unchanged',
 'successor_root_authority':'NOT_SUPPLIED; wrapper explicitly failclosed before admission/launch',
 'owner_readonly_preparation':{'ProcessId':27884,'ExecutablePath':'D:/MetaXR/MetaXRSimulator.exe','CreationDate':'2026-10-03T18:34:44.0260680-07:00','fresh_actual_launch_recheck_required':True},
 'session_comparison':'Exact public stage session layer only excluded from protected ISO list; fullraw layers/session/source retained; other runtime ISO specs remain strict and unexplained runtime deltas block independent review',
 'static_syntax':'PARSED; no code/test/native execution'}
(HERE/'prepared_checkpoint.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
print(json.dumps(result['files'],indent=2))
