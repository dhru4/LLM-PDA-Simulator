import asyncio, hashlib, json, os, pathlib, subprocess, time, traceback
import omni.kit.app, omni.usd, omni.timeline, omni.ui, omni.appwindow, omni.kit.renderer.capture
from pxr import UsdGeom
ROOT=pathlib.Path('D:/ov/LLM-PDA-Simulator');OUT=pathlib.Path(os.environ['TASK29_QA_OUT']);APP=omni.kit.app.get_app()
checks=[];samples=[];saved_logs=[];captures=[]
def save(): (OUT/'native.json').write_text(json.dumps({'checks':checks,'saved_logs':saved_logs,'captures':captures},indent=2,default=str),encoding='utf-8')
def check(name,ok,value=None):
 checks.append({'name':name,'passed':bool(ok),'observed':value,'time':time.time()});save();assert ok,(name,value)
async def updates(n):
 for _ in range(n):await APP.next_update_async()
def status(service):return service.trial_status()
def positions(stage):
 return {name:list(UsdGeom.XformCache().GetLocalToWorldTransform(stage.GetPrimAtPath(path)).ExtractTranslation()) for name,path in [('ego','/World/WizardVehicle1/Vehicle'),('front','/World/DrivingDemo/CenterFrontVehicle')]}
def archive_logs(service,label):
 logger=status(service)['logger'];row={'label':label,'status':logger,'files':[]}
 for key in ('last_saved_csv','last_saved_events'):
  p=pathlib.Path(logger[key]);assert p.is_file();data=p.read_bytes();target=OUT/(label+'_'+p.name);target.write_bytes(data);row['files'].append({'path':str(p),'sha256':hashlib.sha256(data).hexdigest(),'bytes':len(data),'copy':target.name})
 saved_logs.append(row);save()
async def run():
 code=0;service=None;owner=None;proc=None
 try:
  await updates(10);context=omni.usd.get_context();r=await context.open_stage_async(str(ROOT/'scenes/highway_v4_physics.usda'));check('scene_open',r[0]);await updates(10);stage=context.get_stage()
  from llm_pda_simulator import extension as simulator
  from llmpda_xr_gateway import extension as gateway
  service=simulator._published_owner()._scenario_editor._ensure_manager();await updates(5);owner=gateway._active
  check('same_live_service',owner.host.service is service and owner.host.snapshot['state']=='EMPTY',owner.host.snapshot)
  config=json.loads(pathlib.Path(os.environ['LLMPDA_XR_GATEWAY_CONFIG']).read_text());context_value=config['catalog'][0]['context'];config.clear()
  action_id=1;initial=None;frozen_plan=None
  check('capture_existing_enabled',APP.get_extension_manager().get_enabled_extension_id('omni.kit.renderer.capture')=='omni.kit.renderer.capture-2.0.1')
  capture=omni.kit.renderer.capture.acquire_renderer_capture_interface();app_window=omni.appwindow.get_default_app_window()
  def visible():
   window=omni.ui.Workspace.get_window('LLM-PDA Participant Warning');return window is not None and window.visible
  def capture_ui(label):
   path=OUT/(label+'.png');assert not path.exists();capture.capture_next_frame_swapchain(str(path),app_window);captures.append({'phase':label,'time_s':status(service)['time_s'],'visible':visible(),'path':str(path)});save()
  with (OUT/'client.log').open('wb') as log:
   proc=subprocess.Popen(['C:/Users/Dhru/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/bin/node.exe',str(pathlib.Path(__file__).with_name('feature_client.mjs'))],env=os.environ.copy(),stdout=log,stderr=subprocess.STDOUT)
   deadline=time.monotonic()+150
   while proc.poll() is None and time.monotonic()<deadline:
    path=OUT/f'action_{action_id}.json'
    if path.exists():
     action=json.loads(path.read_text())['action'];result={}
     try:
      if action=='prepare':
       service.prepare_warning(context_value);await updates(3)
       check('local_prepare_warning',service.preparation_status()['status']=='PREPARED',service.preparation_status())
       initial=positions(stage);frozen_plan=service.prepared_warning().plan_copy();result={'preparation':service.preparation_status(),'positions':initial,'gateway':owner.host.snapshot}
       (OUT/('sources_'+str(action_id)+'.json')).write_text(json.dumps(service.warning_preparation_sources(),indent=2))
       if owner.host.selected.id=='visual':capture_ui('BEFORE');await updates(8)
      elif action=='observe_running':
       await updates(15);s=status(service);check('authoritative_running',service.status().state.value=='running' and omni.timeline.get_timeline_interface().is_playing(),s);result=s
      elif action=='check_reset':
       await updates(3);s=status(service);now=positions(stage)
       check('reset_runtime',service.status().state.value=='armed' and not omni.timeline.get_timeline_interface().is_playing(),s)
       check('reset_events',not s['events_fired'] and s['time_s']==0,s)
       check('reset_positions',all(abs(now[k][i]-initial[k][i])<1e-5 for k in now for i in range(3)),{'initial':initial,'reset':now})
       archive_logs(service,'reset_'+str(action_id));result=s
      elif action=='check_abort':
       s=status(service);check('abort_runtime',service.status().state.value=='aborted' and not omni.timeline.get_timeline_interface().is_playing(),s);archive_logs(service,'abort');result=s
      elif action=='run_baseline':
       samples.clear();last=-1;begin=time.monotonic();during=False;after=False;frames=0;is_visual=owner.host.selected.id=='visual';case_id=owner.host.selected.id
       while omni.timeline.get_timeline_interface().is_playing() and time.monotonic()-begin<120 and frames<3000 and status(service)['time_s']<20:
        await updates(1);s=status(service)
        frames+=1
        if s['time_s']-last>.1:last=s['time_s'];samples.append(s)
        if is_visual and visible() and not during:capture_ui('DURING');during=True
        if is_visual and during and not visible() and not after:capture_ui('AFTER');after=True
        if not is_visual:assert not visible(),'No-warning condition became visible'
       (OUT/('baseline_samples_'+case_id+'.json')).write_text(json.dumps(samples,indent=2,default=str))
       final=status(service);check('baseline_completed',not omni.timeline.get_timeline_interface().is_playing() and final['state']=='COMPLETE' and set(final['events_fired'])=={'diagnostic_early_tor','diagnostic_end'},final)
       check('baseline_automation_released',not final['automation_active'],final)
       check('pretor_automation',any(x['time_s']<3 and x['automation_active'] for x in samples))
       check('posttor_manual',any(x['time_s']>=3 and x['state']=='MANUAL_DRIVING' and not x['automation_active'] for x in samples))
       warning=final['hmi']['last_warning'];check('one_exact_frozen_plan',final['hmi']['history_count']==1 and warning['warning_plan']==frozen_plan,final['hmi'])
       channels=['visual_text'] if is_visual else []
       check('actual_backend_executed',warning['modalities']==channels and warning['backend_status']==({"visual_text":True} if is_visual else {}) and warning['presented']==is_visual and warning['message_text_rendered']==is_visual,warning)
       check('warning_cleared',((during and after) if is_visual else True) and not visible())
       await updates(5)
       check('native_ui_files',all(pathlib.Path(x['path']).is_file() and pathlib.Path(x['path']).stat().st_size>20 for x in captures),captures)
       check('baseline_live_perception',any(x['ego_speed_mps'] is not None for x in samples))
       archive_logs(service,'complete_'+case_id);result=final
      else:raise AssertionError('unknown QA action')
      (OUT/f'action_{action_id}_result.json').write_text(json.dumps({'pass':True,'result':result},indent=2,default=str))
     except Exception:
      (OUT/f'action_{action_id}_result.json').write_text(json.dumps({'pass':False,'error':traceback.format_exc()}));raise
     action_id+=1
    await updates(1)
   check('native_js_feature_client',proc.poll()==0,{'exit':proc.poll()})
   check('prior_logs_never_overwritten',all(hashlib.sha256(pathlib.Path(f['path']).read_bytes()).hexdigest()==f['sha256'] for r in saved_logs for f in r['files']))
 except Exception:
  code=1;(OUT/'failure.txt').write_text(traceback.format_exc());print(traceback.format_exc())
 finally:
  if proc is not None and proc.poll() is None:proc.terminate();proc.wait(5)
  try:
   if owner:owner.shutdown();check('gateway_shutdown',not owner.server.workers and owner.subscription is None)
   omni.timeline.get_timeline_interface().stop();await updates(3);await omni.usd.get_context().close_stage_async();await updates(5);check('stage_closed',omni.usd.get_context().get_stage() is None)
  except Exception:code=1;(OUT/'cleanup_failure.txt').write_text(traceback.format_exc())
  save();(OUT/'quit.json').write_text(json.dumps({'code':code,'time':time.time()}));APP.post_quit(code)
asyncio.ensure_future(run())
