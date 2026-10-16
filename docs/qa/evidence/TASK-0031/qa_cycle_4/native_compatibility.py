import asyncio,importlib,json,os,pathlib,subprocess,time,traceback
import omni.kit.app,omni.usd,omni.timeline,omni.ui
from pxr import UsdGeom
ROOT=pathlib.Path(__file__).resolve().parents[5];OUT=pathlib.Path(os.environ['TASK31_QA_OUT']);APP=omni.kit.app.get_app();checks=[]
def check(name,ok,value=None):
 checks.append({'name':name,'passed':bool(ok),'observed':value});(OUT/'native.json').write_text(json.dumps({'checks':checks},indent=2,default=str));assert ok,(name,value)
async def updates(n):
 for _ in range(n):await APP.next_update_async()
async def barrier(label):
 from omni.kit.viewport.utility import get_active_viewport
 ctx=omni.usd.get_context();stage=ctx.get_stage();v=get_active_viewport('');assert v is not None and v.usd_context_name=='' and stage is not None
 await asyncio.wait_for(ctx.next_frame_async(viewport=v,n_frames=2),30);check('render_barrier_'+label,ctx.get_stage() is stage)
def positions(stage):return {p:list(UsdGeom.XformCache().GetLocalToWorldTransform(stage.GetPrimAtPath(p)).ExtractTranslation()) for p in ['/World/WizardVehicle1/Vehicle','/World/DrivingDemo/CenterFrontVehicle']}
async def run():
 import threading
 code=0;owner=None;proc=None;config_path=pathlib.Path(os.environ['LLMPDA_XR_GATEWAY_CONFIG']);config_bytes=config_path.read_bytes();original_env=os.environ.get('LLMPDA_XR_CONTROL_VERSION');em=APP.get_extension_manager();ctx=omni.usd.get_context()
 try:
  await updates(10);r=await ctx.open_stage_async(str(ROOT/'scenes/highway_v4_physics.usda'));check('scene_open',r[0]);await barrier('after_open')
  sim=importlib.import_module('llm_pda_simulator.extension');gateway=importlib.import_module('llmpda_xr_gateway.extension');audit=importlib.import_module('llm_pda_simulator.xr_command_audit');service=sim._published_owner()._scenario_editor._ensure_manager();await updates(5);owner=gateway._active;check('initial_explicit_v3_active',owner is not None and owner.host.protocol_version==3 and audit.xr_audit_owner_status().owner is owner)
  check('fresh_environment_authoritative_owner_status',owner.host.service is service is sim.get_existing_study_service()[0] and not service.status().closed and owner.host.snapshot['state']=='EMPTY',{'state':owner.host.snapshot['state'],'same_service':owner.host.service is service,'sequence':service.status().event_sequence})
  rejected=None
  try:gateway.load_config(config_path)
  except gateway.ProtocolError as exc:rejected=exc.code
  check('actual_default_loader_rejects_v3',rejected=='invalid',{'code':rejected});check('actual_explicit_loader_accepts_v3',gateway.load_config(config_path,expected_version=3)['protocol_version']==3)
  em.set_extension_enabled_immediate('llmpda.xr.gateway',False);await updates(3);check('initial_v3_cleanly_released',owner.closed and not owner.journal.status()['writer_alive'] and not audit.xr_audit_owner_status().busy);owner=None
  for version in (1,2):
   cfg=json.loads(config_bytes);cfg['protocol_version']=version;config_path.write_text(json.dumps(cfg));cfg.clear();os.environ.pop('LLMPDA_XR_CONTROL_VERSION',None);em.set_extension_enabled_immediate('llmpda.xr.gateway',True);await updates(5);gateway=importlib.import_module('llmpda_xr_gateway.extension');owner=gateway._active
   check(f'v{version}_default_native_startup',owner is not None and owner.host.protocol_version==owner.sessions.protocol_version==owner.server.protocol_version==version and owner.host.service is service)
   check(f'v{version}_no_audit_writer_or_claim',owner.journal is None and owner.dispatcher.lifecycle is None and not audit.xr_audit_owner_status().busy and not [t for t in threading.enumerate() if t.name=='llmpda-xr-command-audit' and t.is_alive()])
   with (OUT/f'compatibility_v{version}_client.log').open('wb') as log:
    proc=subprocess.Popen(['C:/Users/Dhru/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/bin/node.exe',str(pathlib.Path(__file__).with_name('compatibility_client.mjs'))],env=os.environ.copy(),stdout=log,stderr=subprocess.STDOUT);deadline=time.monotonic()+12
    while proc.poll() is None and time.monotonic()<deadline:await updates(1)
    check(f'v{version}_production_client_tls_status',proc.poll()==0)
   em.set_extension_enabled_immediate('llmpda.xr.gateway',False);await updates(3);check(f'v{version}_clean_shutdown',owner.closed and owner.subscription is None and not owner.server.workers and not owner.server.sockets and owner.server.acceptor is None and not service.status().closed);owner=None
  config_path.write_bytes(config_bytes);os.environ['LLMPDA_XR_CONTROL_VERSION']='3';em.set_extension_enabled_immediate('llmpda.xr.gateway',True);await updates(5);gateway=importlib.import_module('llmpda_xr_gateway.extension');owner=gateway._active;slot=audit.xr_audit_owner_status();check('explicit_v3_restored',owner is not None and owner.host.protocol_version==3 and owner.journal.status()['ready'] and slot.owner is owner and slot.disposition=='active' and owner.host.service is service)
  with (OUT/'restored_v3_client.log').open('wb') as log:
   proc=subprocess.Popen(['C:/Users/Dhru/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/bin/node.exe',str(pathlib.Path(__file__).with_name('smoke_client.mjs'))],env=os.environ.copy(),stdout=log,stderr=subprocess.STDOUT);deadline=time.monotonic()+12
   while proc.poll() is None and time.monotonic()<deadline:await updates(1)
   check('restored_v3_production_client_status_and_safe_rejection',proc.poll()==0)
  em.set_extension_enabled_immediate('llmpda.xr.gateway',False);await updates(3);check('restored_v3_clean_release',owner.closed and not owner.journal.status()['writer_alive'] and owner.subscription is None and not owner.server.workers and not audit.xr_audit_owner_status().busy and audit.xr_audit_owner_status().marker is None);owner=None
 except Exception:code=1;(OUT/'failure.txt').write_text(traceback.format_exc());print(traceback.format_exc())
 finally:
  config_path.write_bytes(config_bytes)
  if original_env is None:os.environ.pop('LLMPDA_XR_CONTROL_VERSION',None)
  else:os.environ['LLMPDA_XR_CONTROL_VERSION']=original_env
  if proc is not None and proc.poll() is None:proc.terminate();proc.wait(5)
  try:
   if owner is not None:owner.shutdown()
   omni.timeline.get_timeline_interface().stop();await updates(3)
   if ctx.get_stage() is not None:await barrier('before_close');await ctx.close_stage_async()
   await updates(5);check('stage_closed_without_save',ctx.get_stage() is None);check('private_config_and_environment_restored',config_path.read_bytes()==config_bytes and os.environ.get('LLMPDA_XR_CONTROL_VERSION')==original_env)
  except Exception:code=1;(OUT/'cleanup_failure.txt').write_text(traceback.format_exc())
  (OUT/'quit.json').write_text(json.dumps({'code':code,'time':time.time()}));APP.post_quit(code)
asyncio.ensure_future(run())
