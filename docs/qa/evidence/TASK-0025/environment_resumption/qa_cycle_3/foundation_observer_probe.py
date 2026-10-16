"""Evidence-only observation hooks around the unchanged accepted runtime smoke probe."""
from pathlib import Path
import asyncio,hashlib,json,traceback,tomllib
import carb,carb.settings,omni.kit.app,omni.usd
from pxr import UsdGeom
ROOT=Path('D:/ov/LLM-PDA-Simulator')
settings=carb.settings.get_settings();app=omni.kit.app.get_app();manager=app.get_extension_manager()
OUT=Path(settings.get_as_string('/llmPdaQa/evidencePath')).parent
MODE=settings.get_as_string('/llmPdaQa/mode')
XR_NAMES=['omni.kit.xr.core','omni.kit.xr.ui.window.profile','omni.kit.xr.ui.window.viewport','omni.kit.xr.ui.stage','omni.kit.xr.cloudxr']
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
  check('all_five_genuine_xr_enabled',all(names.get(n,{}).get('enabled') is True for n in XR_NAMES),[names.get(n) for n in XR_NAMES])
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
XR_EXPECTED={"omni.kit.xr.core":"109.0.0","omni.kit.xr.ui.window.profile":"109.0.0","omni.kit.xr.ui.window.viewport":"109.0.0","omni.kit.xr.ui.stage":"109.0.0","omni.kit.xr.cloudxr":"6.0.7","omni.kit.xr.system.openxr":"109.0.0","omni.kit.xr.system.simulatedxr":"109.0.0"}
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
    if MODE=='xr':
        check('exact_genuine_xr_versions_'+label,len(selected)==7 and all('.'.join(str(x) for x in selected[n]['version'][:3])==version for n,version in XR_EXPECTED.items()),selected)
        check('one_existing_vendor_extension_owner_each_'+label,len(owners)==4 and len({o['class'] for o in owners})==4,owners)
        core_owners=[o for o in owners if o['class'].endswith('.XRCoreExtension')]
        stage_owners=[o for o in owners if o['class'].endswith('.XRUIStageCommonExtension')]
        check('single_core_component_registration_set_'+label,core_owners[0]['fields'].get('_XRCoreExtension__components',{}).get('count') in (4,5),core_owners)
        check('single_stage_tool_and_gui_set_'+label,stage_owners[0]['fields'].get('_XRUIStageCommonExtension__tools',{}).get('count')==6 and stage_owners[0]['fields'].get('_XRUIStageCommonExtension__gui_layers',{}).get('count')==3,stage_owners)
    desktop=json.loads((ROOT/'docs/qa/evidence/TASK-0025/environment_resumption/qa_cycle_1/desktop_before/20261002T195023847Z-66df420f9606408ba3fd7af1098d4bc0/extension_graph_and_settings.json').read_text())['protected_base_settings']
    differences={p:{'desktop':desktop.get(p),'observed':protected.get(p)} for p in protected if desktop.get(p)!=protected.get(p)}
    value['protected_differences_from_desktop']=differences
    check('no_unapproved_protected_base_override_'+label,set(differences)<=({'/app/window/title'} if MODE=='xr' else set()),differences)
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
