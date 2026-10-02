"""Evidence-only observation hooks around the unchanged accepted runtime smoke probe."""
from pathlib import Path
import asyncio,hashlib,json,traceback,tomllib
import carb,carb.settings,omni.kit.app,omni.usd
from pxr import UsdGeom
ROOT=Path('D:/ov/LLM-PDA-Simulator')
settings=carb.settings.get_settings();app=omni.kit.app.get_app();manager=app.get_extension_manager()
OUT=Path(settings.get_as_string('/llmPdaQa/evidencePath')).parent
MODE=settings.get_as_string('/llmPdaQa/mode')
XR_NAMES=['omni.kit.xr.core','omni.kit.xr.system.openxr','omni.kit.xr.cloudxr']
GUARD_PATHS=['/app/extensions/registryEnabled','/app/settings/loadUserConfig','/app/settings/persistent','/app/extensions/generateVersionLock','/app/fastShutdown','/xr/persistence/enabled','/xr/profile/vr/enabled','/xr/profile/ar/enabled','/xr/profile/tabletar/enabled']
STATE={'schema':'llm_pda_task_0025_foundation_observer_v1','mode':MODE,'status':'RUNNING','samples':[],'checks':[],'exception':None}
SOURCE=(ROOT/'scenes/highway_v4_physics.usda').read_bytes();SOURCE_SHA=hashlib.sha256(SOURCE).hexdigest()
BASE=tomllib.loads((ROOT/'apps/llmpda.sim.kit').read_text())
def plain(v):
 if isinstance(v,(str,bool,int,float)) or v is None:return v
 if isinstance(v,(list,tuple)):return [plain(x) for x in v]
 if isinstance(v,dict):return {str(k):plain(x) for k,x in v.items()}
 return str(v)
def write(name,value):(OUT/name).write_text(json.dumps(value,indent=2,default=str),encoding='utf-8')
def check(name,passed,observed):
 STATE['checks'].append({'name':name,'passed':bool(passed),'observed':plain(observed)})
 write('foundation_observer_evidence.json',STATE)
 if not passed:raise namespace['ProbeFailure'](name+' failed: '+str(observed))
def flatten(value,prefix=''):
 result={}
 for k,v in value.items():
  path=prefix+'/'+k
  if isinstance(v,dict):result.update(flatten(v,path))
  elif k!='++':result[path]=v
 return result
PROTECTED=flatten(BASE['settings'])
def xr_state(label):
 enabled_ids={name:manager.get_enabled_extension_id(name) for name in XR_NAMES}
 value={'label':label,'mode':MODE,'vendor_enabled_ids':enabled_ids,'guards':{p:plain(settings.get(p)) for p in GUARD_PATHS}}
 if MODE=='xr':
  from omni.kit.xr.core import XRCore
  # on_startup owns this singleton; do not instantiate or create profiles in QA.
  check('existing_xr_singleton_'+label,hasattr(XRCore,'_singleton'),True)
  core=XRCore.get_singleton()
  value.update(profiles=[{'name':p.get_name(),'enabled':p.is_enabled()} for p in core.get_profile_list()],current_profile=core.get_current_profile_name(),xr_enabled=core.is_xr_enabled(),xr_display_enabled=core.is_xr_display_enabled(),xr_viewport_enabled=core.is_xr_viewport_enabled(),system_names=core.get_system_names())
  check('all_actual_profiles_disabled_'+label,bool(value['profiles']) and all(p['enabled'] is False for p in value['profiles']),value['profiles'])
  check('xr_inactive_'+label,value['current_profile']=='' and value['xr_enabled'] is False and value['xr_display_enabled'] is False and value['xr_viewport_enabled'] is False,value)
 else:check('desktop_vendor_xr_disabled_'+label,not any(enabled_ids.values()),enabled_ids)
 STATE['samples'].append(value);write('foundation_observer_evidence.json',STATE)
 return value
CAMERA_BEFORE=None
def stage_state(label):
 stage=omni.usd.get_context().get_stage()
 if stage is None:return None
 camera=stage.GetPrimAtPath('/World/WizardVehicle1/Vehicle/DriverCamera')
 value={'label':label,'root_identifier':stage.GetRootLayer().identifier,'root_dirty':stage.GetRootLayer().dirty,'layers':[{'identifier':x.identifier,'dirty':x.dirty,'anonymous':x.anonymous} for x in stage.GetLayerStack()],'camera_valid':camera.IsValid(),'camera_type':camera.GetTypeName() if camera.IsValid() else None,'camera_local_transform':str(UsdGeom.Xformable(camera).GetLocalTransformation()) if camera.IsValid() else None,'source_file_sha256':hashlib.sha256((ROOT/'scenes/highway_v4_physics.usda').read_bytes()).hexdigest()}
 STATE['samples'].append(value);write('foundation_observer_evidence.json',STATE)
 check('source_usd_unchanged_'+label,value['source_file_sha256']==SOURCE_SHA,value['source_file_sha256'])
 return value

def graph_and_settings():
 exts=list(manager.get_extensions());names={e['name']:e for e in exts}
 base=names.get('llmpda.sim');sim=names.get('llm_pda.simulator');xr=names.get('llmpda.sim.xr')
 runtime_settings={p:plain(settings.get(p)) for p in PROTECTED}
 value={'mode':MODE,'kit_version':app.get_kit_version(),'app_name':app.get_app_name(),'installed_extensions':exts,'folders':list(manager.get_folders()),'protected_base_settings':runtime_settings,'protected_source_values':PROTECTED,'guards':{p:plain(settings.get(p)) for p in GUARD_PATHS}}
 write('extension_graph_and_settings.json',value)
 check('repository_base_exact',bool(base and base['enabled'] and base['id']=='llmpda.sim-0.1.0' and Path(base['path']).resolve()==ROOT/'apps/llmpda.sim.kit'),base)
 check('repository_simulator_exact',bool(sim and sim['enabled'] and sim['id']=='llm_pda.simulator-0.8.0' and Path(sim['path']).resolve()==ROOT/'extension/llm_pda.simulator'),sim)
 check('all_guard_flags_false',all(settings.get(p) is False for p in GUARD_PATHS),value['guards'])
 check('protected_eco_mode_true',settings.get('/rtx/ecoMode/enabled') is True,settings.get('/rtx/ecoMode/enabled'))
 if MODE=='xr':
  check('repository_xr_app_selected',bool(xr and xr['enabled'] and xr['id']=='llmpda.sim.xr-0.1.0' and Path(xr['path']).resolve()==ROOT/'apps/llmpda.sim.xr.kit'),xr)
  check('all_three_minimal_genuine_xr_enabled',all(names.get(n,{}).get('enabled') is True for n in XR_NAMES),[names.get(n) for n in XR_NAMES])
 else:check('desktop_xr_app_disabled',not xr or xr['enabled'] is False,xr)
 xr_state('startup')

# Execute original definitions byte-for-byte, replacing only automatic scheduling with explicit await.
source=(ROOT/'tools/qa/kit_runtime_probe.py').read_text()
suffix='asyncio.ensure_future(_run())'
assert source.rstrip().endswith(suffix)
namespace={'__name__':'task_0025_accepted_probe','__file__':str(ROOT/'tools/qa/kit_runtime_probe.py')}
exec(compile(source[:source.rfind(suffix)],namespace['__file__'],'exec'),namespace)
original_record=namespace['_record']
def observed_record(evidence,name,passed,expected,observed):
 global CAMERA_BEFORE
 original_record(evidence,name,passed,expected,observed)
 if name=='application_identity':graph_and_settings()
 if name=='required_prims':
  CAMERA_BEFORE=stage_state('before_timeline')
  xr_state('stage_open')
 if name=='post_reset_state':
  after=stage_state('after_reset');xr_state('after_reset')
  check('camera_local_transform_preserved_reset',after['camera_local_transform']==CAMERA_BEFORE['camera_local_transform'],{'before':CAMERA_BEFORE,'after':after})
namespace['_record']=observed_record

# Cycle 2 read-only actual-registration/default snapshots; no vendor monkeypatching.
import gc
STABLE_SAMPLES=[]
XR_EXPECTED={"omni.kit.xr.core":"109.0.0","omni.kit.xr.cloudxr":"6.0.7","omni.kit.xr.system.openxr":"109.0.0"}
OMITTED=['omni.kit.xr.ui.window.profile','omni.kit.xr.ui.window.viewport','omni.kit.xr.ui.stage','omni.kit.scene_view.xr','omni.kit.scene_view.xr_utils','omni.kit.xr.system.simulatedxr']
VENDOR_SOURCE_SETTINGS={}
for package in Path('D:/ov/kit-app-template/_build/windows-x86_64/release/extscache').glob('omni.kit.xr.*/config/extension.toml'):
    parsed=tomllib.loads(package.read_text(encoding='utf-8'))
    VENDOR_SOURCE_SETTINGS[package.parent.parent.name]=flatten(parsed.get('settings',{}))
def registration_snapshot(label):
    exts=list(manager.get_extensions());names={e['name']:e for e in exts}
    selected={n:{'id':names[n]['id'],'enabled':names[n]['enabled'],'path':names[n]['path'],'version':names[n]['version']} for n in XR_EXPECTED if n in names and names[n]['enabled']}
    protected={p:plain(settings.get(p)) for p in PROTECTED}
    classes={};owners=[]
    # Only observe existing GC-tracked Python objects; store strings/counts, never references.
    for obj in gc.get_objects():
        typ=type(obj);module=typ.__module__;name=typ.__name__
        if isinstance(module, str) and module.startswith('omni.kit.xr.'):
            key=module+'.'+name;classes[key]=classes.get(key,0)+1
            if name in ('XRCoreExtension','XRUIStageCommonExtension','XRUIProfileWindowExtension','XRUIViewportWindowExtension'):
                fields={}
                for k,v in getattr(obj,'__dict__',{}).items():
                    if any(s in k.lower() for s in ('sub','components','tools','gui_layers')):
                        if isinstance(v,(list,tuple,dict)):fields[k]={'count':len(v),'types':[type(x).__name__ for x in (v.values() if isinstance(v,dict) else v)]}
                        else:fields[k]={'present':v is not None,'type':type(v).__name__}
                owners.append({'class':key,'fields':fields})
    value={'label':label,'enabled_xr_graph':selected,'protected_base_settings':protected,'existing_vendor_python_class_counts':classes,'existing_vendor_registration_owners':owners,'vendor_declared_setting_values':{pkg:{p:plain(settings.get(p)) for p in paths} for pkg,paths in VENDOR_SOURCE_SETTINGS.items()},'native_registration_observation_limit':'No native callback/handler cardinality API was used; native internals are not asserted.'}
    value['omitted_package_enabled_ids']={n:manager.get_enabled_extension_id(n) for n in OMITTED}
    check('omitted_UI_sceneview_simulated_packages_disabled_'+label,not any(value['omitted_package_enabled_ids'].values()),value['omitted_package_enabled_ids'])
    if MODE=='xr':
        check('exact_genuine_minimal_xr_versions_'+label,len(selected)==3 and all('.'.join(str(x) for x in selected[n]['version'][:3])==version for n,version in XR_EXPECTED.items()),selected)
        check('one_existing_core_owner_no_UI_owners_'+label,len(owners)==1 and owners[0]['class'].endswith('.XRCoreExtension'),owners)
        check('single_core_component_registration_set_'+label,owners[0]['fields'].get('_XRCoreExtension__components',{}).get('count') in (4,5),owners)
        from omni.kit.xr.system.openxr import get_available_runtime_services,get_instance_handle,get_session_handle
        services=plain(get_available_runtime_services())
        value['available_runtime_services']=services
        check('CloudXR_runtime_registered_'+label,isinstance(services,list) and sum(s.get('type')=='cloudxr' for s in services)==1,services)
        value['openxr_instance_handle']=get_instance_handle();value['openxr_session_handle']=get_session_handle()
        check('OpenXR_no_active_instance_or_session_'+label,value['openxr_instance_handle']==0 and value['openxr_session_handle']==0,{'instance':value['openxr_instance_handle'],'session':value['openxr_session_handle']})
    else:
        check('desktop_no_XR_python_owners_'+label,not owners,owners)
    if MODE=='desktop':
        desktop_graph=json.loads((OUT/'extension_graph_and_settings.json').read_text())
    else:
        graph_paths=list((OUT.parent.parent/'desktop_before').glob('*/extension_graph_and_settings.json'))
        check('one_fresh_cycle4_desktop_reference_'+label,len(graph_paths)==1,[str(p) for p in graph_paths])
        desktop_graph=json.loads(graph_paths[0].read_text())
    desktop=desktop_graph['protected_base_settings']
    desktop_enabled={e['name']:e for e in desktop_graph['installed_extensions'] if e['enabled']}
    check('desktop_reference_205_packages_'+label,len(desktop_enabled)==205,len(desktop_enabled))
    actual_enabled={e['name']:e for e in exts if e['enabled']}
    def selection(e):return {'id':e['id'],'package_id':e['package_id'],'path':str(Path(e['path']).resolve()).lower()}
    package_comparison={n:{'desktop':selection(e),'actual':selection(actual_enabled[n]) if n in actual_enabled else None} for n,e in desktop_enabled.items()}
    drift={n:v for n,v in package_comparison.items() if v['desktop']!=v['actual']}
    value['desktop_205_actual_selection_comparison']=package_comparison
    check('all_205_desktop_package_ID_paths_preserved_'+label,not drift,drift)
    locks=BASE['settings']['app']['exts']['enabled']
    lock_values={lock:{'actual_id':actual_enabled.get(lock.rsplit('-',1)[0],{}).get('id'),'actual_selection':selection(actual_enabled[lock.rsplit('-',1)[0]]) if lock.rsplit('-',1)[0] in actual_enabled else None} for lock in locks}
    value['locked_26_selection_comparison']=lock_values
    check('all_26_current_locked_selections_preserved_'+label,len(locks)==26 and all(v['actual_id']==lock for lock,v in lock_values.items()),lock_values)
    import carb.tokens
    tokens=carb.tokens.get_tokens_interface()
    raw_font=protected['/app/font/file'];desktop_font=desktop['/app/font/file']
    resolved_font=tokens.resolve(raw_font);resolved_desktop_font=tokens.resolve(desktop_font)
    check('real_token_resolution_readable_'+label,isinstance(resolved_font,str) and isinstance(resolved_desktop_font,str) and '${' not in resolved_font and '${' not in resolved_desktop_font,{'raw':raw_font,'resolved':resolved_font,'desktop_raw':desktop_font,'desktop_resolved':resolved_desktop_font})
    font_path=Path(resolved_font).resolve();desktop_font_path=Path(resolved_desktop_font).resolve()
    check('resolved_font_files_exist_'+label,font_path.is_file() and desktop_font_path.is_file(),{'actual':str(font_path),'desktop':str(desktop_font_path)})
    value['font_comparison']={'raw_actual':raw_font,'raw_desktop':desktop_font,'resolved_actual':str(font_path),'resolved_desktop':str(desktop_font_path),'actual_file_sha256':hashlib.sha256(font_path.read_bytes()).hexdigest(),'desktop_file_sha256':hashlib.sha256(desktop_font_path.read_bytes()).hexdigest(),'loaded_font_face_not_asserted':True}
    check('resolved_font_path_and_bytes_equal_'+label,str(font_path).lower()==str(desktop_font_path).lower() and value['font_comparison']['actual_file_sha256']==value['font_comparison']['desktop_file_sha256'],value['font_comparison'])
    differences={p:{'desktop':desktop.get(p),'observed':protected.get(p)} for p in protected if desktop.get(p)!=protected.get(p)}
    value['protected_raw_differences_from_desktop']=differences
    value['raw_enabled_arrays']={'desktop':desktop['/app/exts/enabled'],'actual':protected['/app/exts/enabled']}
    value['future_lock_enforcement_not_asserted']=True
    semantic_differences={p:v for p,v in differences.items() if p not in ('/app/font/file','/app/exts/enabled')}
    check('exact_base_environment_name_'+label,protected['/app/environment/name']==desktop['/app/environment/name']=='LLM PDA Simualator',protected['/app/environment/name'])
    check('all_other_protected_settings_equal_'+label,set(semantic_differences)<=({'/app/window/title'} if MODE=='xr' else set()),semantic_differences)
    if MODE=='xr':check('approved_XR_window_title_'+label,protected['/app/window/title']=='LLM-PDA Simulator XR',protected['/app/window/title'])
    STABLE_SAMPLES.append(value);write('stable_registration_samples.json',STABLE_SAMPLES)
    xr_state(label)
orig_updates=namespace['_updates']
async def observed_updates(app_arg,count):
    await orig_updates(app_arg,count)
    # First late-stage snapshots follow successful reset, on distinct update turns.
    if any(c['name']=='camera_local_transform_preserved_reset' and c['passed'] for c in STATE['checks']) and len(STABLE_SAMPLES)<3:
        for _ in range(3):
            await orig_updates(app_arg,1)
            registration_snapshot('stable_frame_'+str(len(STABLE_SAMPLES)+1))
namespace['_updates']=observed_updates

async def run():
 try:
  await namespace['_run']()
  STATE['status']='PASS' if all(c['passed'] for c in STATE['checks']) else 'FAIL'
 except Exception:
  STATE['status']='FAIL';STATE['exception']=traceback.format_exc();carb.log_error('TASK0025_FOUNDATION_OBSERVER_FAILURE '+STATE['exception']);app.post_uncancellable_quit(1)
 finally:
  write('foundation_observer_evidence.json',STATE)
asyncio.ensure_future(run())
