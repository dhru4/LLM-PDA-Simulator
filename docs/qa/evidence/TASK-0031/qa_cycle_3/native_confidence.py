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
 code=0;owner=None;proc=None;service=None
 try:
  await updates(10);ctx=omni.usd.get_context();r=await ctx.open_stage_async(str(ROOT/'scenes/highway_v4_physics.usda'));check('scene_open',r[0]);await barrier('after_open')
  sim=importlib.import_module('llm_pda_simulator.extension');gateway=importlib.import_module('llmpda_xr_gateway.extension');audit=importlib.import_module('llm_pda_simulator.xr_command_audit');service=sim._published_owner()._scenario_editor._ensure_manager();await updates(5);owner=gateway._active;slot=audit.xr_audit_owner_status();check('fresh_application_ordinary_owner',slot.owner is owner and slot.disposition=='active' and owner.host.service is service is sim.get_existing_study_service()[0]);cfg=json.loads(pathlib.Path(os.environ['LLMPDA_XR_GATEWAY_CONFIG']).read_text());bundle=cfg['catalog'][0];seq=0;prepared=None
  with (OUT/'client.log').open('wb') as log:
   proc=subprocess.Popen(['C:/Users/Dhru/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/bin/node.exe',str(pathlib.Path(__file__).with_name('confidence_client.mjs'))],env=os.environ.copy(),stdout=log,stderr=subprocess.STDOUT);deadline=time.monotonic()+40;action=1
   while proc.poll() is None and time.monotonic()<deadline:
    path=OUT/f'action_{action}.json'
    if path.exists():
     kind=json.loads(path.read_text())['action']
     if kind=='prepare':service.prepare_warning(bundle['context']);await updates(3);check('fresh_prepared',service.preparation_status()['status']=='PREPARED');seq=service.status().event_sequence;prepared=positions(ctx.get_stage())
     elif kind=='running':check('start_exactly_once',service.status().event_sequence==seq+1 and service.status().state.value=='running' and service.trial_status()['logger']['active'])
     elif kind=='reset':
      await updates(3);trial=service.trial_status();w=omni.ui.Workspace.get_window('LLM-PDA Participant Warning');check('reset_after3updates',trial['time_s']==0 and not trial['events_fired'] and trial['hmi']['history_count']==0 and not (w and w.visible) and trial['ego_speed_mps'] is None and all(abs(positions(ctx.get_stage())[p][i]-prepared[p][i])<1e-5 for p in prepared for i in range(3)) and service.status().state.value=='armed' and not omni.timeline.get_timeline_interface().is_playing(),trial)
     elif kind=='abort':await updates(3);check('abort_authoritative',service.status().state.value=='aborted' and not service.trial_status()['logger']['active'] and not omni.timeline.get_timeline_interface().is_playing())
     else:raise AssertionError('unknown action')
     (OUT/f'action_{action}_result.json').write_text('{"pass":true}');action+=1
    await updates(1)
   check('production_client_completed',proc.poll()==0)
  begin=time.monotonic();owner.shutdown();check('clean_shutdown_bounded',time.monotonic()-begin<10 and owner.subscription is None and not owner.server.workers and not owner.server.sockets and owner.server.acceptor is None and not owner.journal.status()['writer_alive'] and not audit.xr_audit_owner_status().busy and audit.xr_audit_owner_status().marker is None);check('borrowed_service_alive',not service.status().closed)
  raw=pathlib.Path(owner.journal.status()['path']).read_bytes();(OUT/'command_journal.ndjson').write_bytes(raw);rows=[json.loads(x) for x in raw.splitlines()][1:];outcomes=[x for x in rows if x['phase']=='outcome'];check('four_durable_actual_outcomes',len(rows)==8 and [(x['command'],x['accepted']) for x in outcomes]==[('START',True),('RESET',True),('START',True),('ABORT',True)])
 except Exception:code=1;(OUT/'failure.txt').write_text(traceback.format_exc());print(traceback.format_exc())
 finally:
  if proc is not None and proc.poll() is None:proc.terminate();proc.wait(5)
  try:
   if owner is not None:owner.shutdown()
   omni.timeline.get_timeline_interface().stop();await updates(3)
   if omni.usd.get_context().get_stage() is not None:await barrier('before_close');await omni.usd.get_context().close_stage_async()
   await updates(5);check('stage_closed_without_save',omni.usd.get_context().get_stage() is None)
  except Exception:code=1;(OUT/'cleanup_failure.txt').write_text(traceback.format_exc())
  (OUT/'quit.json').write_text(json.dumps({'code':code,'time':time.time()}));APP.post_quit(code)
asyncio.ensure_future(run())
