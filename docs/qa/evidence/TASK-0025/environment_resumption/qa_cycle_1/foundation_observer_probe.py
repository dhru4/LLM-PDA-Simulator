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
async def run():
 try:
  await namespace['_run']()
  STATE['status']='PASS' if all(c['passed'] for c in STATE['checks']) else 'FAIL'
 except Exception:
  STATE['status']='FAIL';STATE['exception']=traceback.format_exc();carb.log_error('TASK0025_FOUNDATION_OBSERVER_FAILURE '+STATE['exception']);app.post_uncancellable_quit(1)
 finally:
  write('foundation_observer_evidence.json',STATE)
asyncio.ensure_future(run())
