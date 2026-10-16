"""Native desktop/service/managed protocol residuals; one no-warning trial only."""
import asyncio,hashlib,importlib,json,os,pathlib,subprocess,sys,threading,time,traceback
import omni.kit.app,omni.usd,omni.timeline,omni.ui
from pxr import UsdGeom
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from publication import publish
from app_identity import is_expected_desktop_app
ROOT=pathlib.Path(os.environ['TASK32_RESIDUAL_ROOT']);OUT=pathlib.Path(os.environ['TASK32_RESIDUAL_OUT']);HERE=pathlib.Path(__file__).resolve().parent
APP=omni.kit.app.get_app();checks=[];started=time.monotonic();owner=None;process=None;archives=[];prepared=None;baseline=None;selected_event=None;run_event=None;run_begin=None;trial_active=False;trial_updates=0;cleaning=False
def save(name,value):publish(OUT/name,value)
def check(name,ok,value=None):
 checks.append({'name':name,'passed':bool(ok),'observed':value,'utc':time.time()});save('native_checks.json',checks)
 if not ok:raise AssertionError(name)
async def updates(n=1):
 global trial_updates
 for _ in range(n):
  if not cleaning and time.monotonic()-started>240:raise TimeoutError('native_work_240s')
  if trial_active and not cleaning:
   trial_updates+=1
   if trial_updates>3000 or time.monotonic()-run_begin>=120:raise TimeoutError('trial_bound')
  await asyncio.wait_for(APP.next_update_async(),10)
async def barrier(label):
 from omni.kit.viewport.utility import get_active_viewport
 c=omni.usd.get_context();s=c.get_stage();v=get_active_viewport('');check(label+'_context',s is not None and v is not None and v.usd_context_name=='')
 await asyncio.wait_for(c.next_frame_async(viewport=v,n_frames=2),30);check(label+'_same_stage',c.get_stage() is s)
def positions(stage):
 cache=UsdGeom.XformCache();return {p:list(cache.GetLocalToWorldTransform(stage.GetPrimAtPath(p)).ExtractTranslation()) for p in ('/World/WizardVehicle1/Vehicle','/World/DrivingDemo/CenterFrontVehicle')}
def facts(service):
 s=service.trial_status();return {'event_sequence':service.status().event_sequence,'state':service.status().state.value,'trial':s,'source':service.visual_presentation(),'timeline':omni.timeline.get_timeline_interface().is_playing()}
def archive(service):
 for key in ('last_saved_csv','last_saved_events'):
  value=service.trial_status()['logger'][key]
  if not value:continue
  path=pathlib.Path(value);data=path.read_bytes();target=OUT/('trial_'+path.name);assert not target.exists();target.write_bytes(data);archives.append({'path':str(path),'copy':target.name,'sha256':hashlib.sha256(data).hexdigest()})
 save('saved_logs.json',archives)
async def run_client(mode,version,service,stage,config):
 global process,prepared,baseline,selected_event,run_event,run_begin,trial_active
 with (OUT/f'client_{mode}_v{version}.log').open('xb') as log:
  process=subprocess.Popen([os.environ['TASK32_NODE'],str(HERE/'client.mjs'),mode],env=os.environ.copy(),stdout=log,stderr=subprocess.STDOUT)
  save(f'client_{mode}_v{version}_ownership.json',{'pid':process.pid,'direct_owned_child':True,'parent_pid':os.getpid()})
  deadline=time.monotonic()+90;index=1
  while process.poll() is None and time.monotonic()<deadline:
   actionpath=OUT/f'action_{mode}_{index}.json'
   if actionpath.exists():
    try:
     action=json.loads(actionpath.read_text())['action'];s=facts(service)
     if action=='baseline':baseline=s;check('initial_EMPTY',s['state']=='empty' and s['trial']['time_s']==0 and not s['timeline'])
     elif action=='unchanged':check('unknown_selection_no_mutation',s['event_sequence']==baseline['event_sequence'] and s['state']==baseline['state'])
     elif action=='invalid_bundle_no_execution':check('invalid_bundle_no_execution',s['trial']['time_s']==0 and not s['timeline'] and not s['trial']['logger']['active'])
     elif action=='selected':selected_event=s['event_sequence'];check('selected_armed',s['state']=='armed' and s['trial']['time_s']==0)
     elif action=='reselected':check('same_selection_reprepared',s['state']=='armed' and s['event_sequence']>selected_event)
     elif action=='not_running':check('unprepared_START_no_execution',s['trial']['time_s']==0 and not s['timeline'] and not s['trial']['logger']['active'])
     elif action=='prepared':prepared=positions(stage);check('prepared_no_warning',service.preparation_status()['status']=='PREPARED' and not s['source']['visible'])
     elif action=='desktop_start':
      context=config['catalog'][0]['context'];run_begin=time.monotonic();service.run(context);trial_active=True;await updates(3);s=facts(service);run_event=s['event_sequence'];check('desktop_public_run',s['state']=='running' and s['timeline'] and s['trial']['logger']['active'])
     elif action=='running_unchanged':check('running_select_rejected_no_transition',s['event_sequence']==run_event and s['state']=='running' and s['trial']['logger']['active'])
     elif action=='desktop_reset_three_updates':
      check('trial_bounds_before_reset',time.monotonic()-run_begin<120 and s['trial']['time_s']<20)
      check('desktop_reset_returns',service.reset() is not False);trial_active=False;await updates(3);s=facts(service);now=positions(stage)
      check('reset_exact_three_updates',s['trial']['time_s']==0 and not s['trial']['events_fired'] and s['trial']['hmi']['history_count']==0 and s['trial']['hmi']['last_warning'] is None and all(s['trial'][key] is None for key in ('ego_speed_mps','ego_lane','front_gap_m','front_ttc_s')) and not s['source']['visible'] and not s['timeline'] and not s['trial']['logger']['active'] and all(abs(now[p][i]-prepared[p][i])<1e-5 for p in now for i in range(3)),{'facts':s,'prepared':prepared,'positions':now,'updates':3})
      archive(service)
     elif action=='no_overwrite':check('trial_logs_not_overwritten',bool(archives) and all(hashlib.sha256(pathlib.Path(r['path']).read_bytes()).hexdigest()==r['sha256'] for r in archives))
     else:raise AssertionError('unknown_action')
     save(f'action_{mode}_{index}_result.json',{'pass':True})
    except Exception:
     save(f'action_{mode}_{index}_result.json',{'pass':False,'error':traceback.format_exc()});raise
    index+=1
   await updates()
  check(f'v{version}_{mode}_production_client',process.poll()==0,process.poll())
def audit_owner():
 from llm_pda_simulator.xr_command_audit import xr_audit_owner_status
 return xr_audit_owner_status()
async def disable_gateway(manager,version):
 global owner
 manager.set_extension_enabled_immediate('llmpda.xr.gateway',False);await updates(3)
 check(f'v{version}_managed_disabled',not manager.is_extension_enabled('llmpda.xr.gateway'))
 check(f'v{version}_audit_claim_released',not audit_owner().busy)
 check(f'v{version}_no_audit_writer',not any(t.name=='llmpda-xr-command-audit' and t.is_alive() for t in threading.enumerate()))
 if owner is not None:
  check(f'v{version}_public_owner_released',owner.closed and owner.subscription is None and not owner.server.workers and not owner.server.sockets and owner.server.acceptor is None and not owner.journal.status()['writer_alive'])
  journal=pathlib.Path(owner.journal.status()['path']);(OUT/f'journal_v{version}_{time.time_ns()}.ndjson').write_bytes(journal.read_bytes())
 owner=None
async def run():
 global owner,process,cleaning
 code=0;ctx=omni.usd.get_context();manager=APP.get_extension_manager();path=pathlib.Path(os.environ['LLMPDA_XR_GATEWAY_CONFIG']);original=path.read_bytes();marker=os.environ.get('LLMPDA_XR_CONTROL_VERSION');config=json.loads(original)
 try:
  await updates(5)
  for name in ('llmpda.xr.participant','llmpda.xr.meta_simulator','llmpda.xr.streaming'):check('desktop_no_'+name,not manager.is_extension_enabled(name))
  check('desktop_app',is_expected_desktop_app(APP.get_app_filename()),str(APP.get_app_filename()))
  opened=await asyncio.wait_for(ctx.open_stage_async(str(ROOT/'scenes/highway_v4_physics.usda')),30);check('scene_open',opened[0]);await barrier('open')
  from llm_pda_simulator.extension import ensure_existing_study_service,get_existing_study_service
  service,stage=ensure_existing_study_service();await updates(3);owner=audit_owner().owner
  check('v4_same_editor_service',owner is not None and owner.host.service is service and owner.host.stage is stage and get_existing_study_service()==(service,stage))
  root=stage.GetRootLayer().ExportToString();source_usd=hashlib.sha256((ROOT/'scenes/highway_v4_physics.usda').read_bytes()).hexdigest();await run_client('feature',4,service,stage,config);await disable_gateway(manager,4)
  for version in (1,2,3,4):
   cfg=dict(config,protocol_version=version,permissions=[c for c in config['permissions'] if version==4 or c!='PREPARE']);path.write_text(json.dumps(cfg))
   if version<3:os.environ.pop('LLMPDA_XR_CONTROL_VERSION',None)
   else:os.environ['LLMPDA_XR_CONTROL_VERSION']=str(version)
   manager.set_extension_enabled_immediate('llmpda.xr.gateway',True);await updates(5)
   from llmpda_xr_gateway.extension import load_config,ProtocolError
   if version>=3:
    error=None
    try:load_config(path)
    except ProtocolError as e:error=e.code
    check(f'v{version}_default_loader_rejects',error=='invalid');check(f'v{version}_explicit_loader',load_config(path,expected_version=version)['protocol_version']==version)
    owner=audit_owner().owner;check(f'v{version}_actual_managed_owner',owner is not None and owner.host.protocol_version==version and owner.host.service is service and owner.host.stage is stage)
   else:
    check(f'v{version}_default_loader',load_config(path)['protocol_version']==version);check(f'v{version}_no_audit_owner',not audit_owner().busy and not any(t.name=='llmpda-xr-command-audit' and t.is_alive() for t in threading.enumerate()))
   await run_client('compat',version,service,stage,cfg);await disable_gateway(manager,version)
  save('root_layer_diagnostic.json',{'initial_sha256':hashlib.sha256(root.encode()).hexdigest(),'after_sha256':hashlib.sha256(stage.GetRootLayer().ExportToString().encode()).hexdigest(),'equal':stage.GetRootLayer().ExportToString()==root,'interpretation':'diagnostic only after legitimate runtime world mutations'});check('disk_source_usd_unchanged',hashlib.sha256((ROOT/'scenes/highway_v4_physics.usda').read_bytes()).hexdigest()==source_usd);check('same_live_service',get_existing_study_service()==(service,stage) and not service.status().closed)
 except Exception:code=1;save('failure.json',{'traceback':traceback.format_exc(),'utc':time.time()})
 finally:
  cleaning=True
  if process is not None and process.poll() is None:process.terminate();process.wait(5)
  try:await disable_gateway(manager,'final')
  except Exception:code=1;save('gateway_cleanup_failure.json',{'traceback':traceback.format_exc()})
  try:
   path.write_bytes(original)
   if marker is None:os.environ.pop('LLMPDA_XR_CONTROL_VERSION',None)
   else:os.environ['LLMPDA_XR_CONTROL_VERSION']=marker
   check('config_marker_restored',path.read_bytes()==original and os.environ.get('LLMPDA_XR_CONTROL_VERSION')==marker)
   omni.timeline.get_timeline_interface().stop();await updates(3)
   if ctx.get_stage() is not None:await barrier('cleanup');await asyncio.wait_for(ctx.close_stage_async(),30)
   check('stage_closed_unsaved',ctx.get_stage() is None)
  except Exception:code=1;save('stage_cleanup_failure.json',{'traceback':traceback.format_exc()})
  save('quit.json',{'code':code,'trial_count':1 if run_begin else 0,'utc':time.time()});APP.post_quit(code)
asyncio.ensure_future(run())

