import asyncio,hashlib,importlib,json,os,pathlib,subprocess,time,traceback
import omni.kit.app,omni.usd,omni.timeline,omni.ui,omni.appwindow,omni.kit.renderer.capture
from pxr import UsdGeom
ROOT=pathlib.Path('D:/ov/LLM-PDA-Simulator');OUT=pathlib.Path(os.environ['TASK31_QA_OUT']);APP=omni.kit.app.get_app();checks=[];barriers=[];saved_logs=[];captures=[];journals=[]
def save():(OUT/'native.json').write_text(json.dumps({'checks':checks,'saved_logs':saved_logs,'captures':captures,'journals':journals},indent=2,default=str))
def check(name,ok,value=None):
 checks.append(dict(name=name,passed=bool(ok),observed=value,time=time.time()));save();assert ok,(name,value)
async def updates(n):
 for _ in range(n):await APP.next_update_async()
async def barrier(label):
 from omni.kit.viewport.utility import get_active_viewport
 from omni.kit.xr.core import XRCore
 context=omni.usd.get_context();stage=context.get_stage();viewport=get_active_viewport('');assert viewport is not None and viewport.usd_context_name=='' and stage is not None
 begin=time.monotonic();await asyncio.wait_for(context.next_frame_async(viewport=viewport,n_frames=2),timeout=30);assert context.get_stage() is stage
 barriers.append(dict(label=label,seconds=time.monotonic()-begin,frames=2,viewport_handle=viewport.frame_info.get('viewport_handle'),xr_enabled=XRCore.get_singleton().is_xr_enabled(),xr_display=XRCore.get_singleton().is_xr_display_enabled()));(OUT/'render_barriers.json').write_text(json.dumps(barriers,indent=2))
def positions(stage):return {n:list(UsdGeom.XformCache().GetLocalToWorldTransform(stage.GetPrimAtPath(p)).ExtractTranslation()) for n,p in [('ego','/World/WizardVehicle1/Vehicle'),('front','/World/DrivingDemo/CenterFrontVehicle')]}
def visible():
 w=omni.ui.Workspace.get_window('LLM-PDA Participant Warning');return w is not None and w.visible
def archive(service,label):
 row={'label':label,'files':[]}
 for key in ('last_saved_csv','last_saved_events'):
  p=pathlib.Path(service.trial_status()['logger'][key]);data=p.read_bytes();target=OUT/(label+'_'+p.name);assert not target.exists();target.write_bytes(data);row['files'].append(dict(path=str(p),copy=target.name,sha256=hashlib.sha256(data).hexdigest()))
 saved_logs.append(row);save()
def archive_journal(owner,label):
 path=pathlib.Path(owner.journal.status()['path']);data=path.read_bytes();target=OUT/(label+'_command_journal.ndjson');assert not target.exists();target.write_bytes(data)
 rows=[json.loads(line) for line in data.splitlines()];journals.append({'label':label,'file':target.name,'sha256':hashlib.sha256(data).hexdigest(),'status':{k:v for k,v in owner.journal.status().items() if k!='path'}})
 check('closed_audit_writer_'+label,not owner.journal.status()['writer_alive'] and owner.journal.status()['pending_tickets']==0)
 intents={};outcomes=[]
 exact={'schema','journal_id','audit_sequence','phase','xr_session_id','command','request_id','request_sequence','server_receive_monotonic_ns','server_receive_utc_ns','accepted','resulting_state','reason'}
 for row in rows[1:]:
  assert set(row)==exact and row['schema']=='llmpda_xr_command_audit_v1'
  assert row['server_receive_monotonic_ns'].isdigit() and row['server_receive_utc_ns'].isdigit()
  if row['phase']=='intent':intents[row['audit_sequence']]=row
  else:
   outcomes.append(row)
   if row['accepted']:assert row['audit_sequence'] in intents
   if row['audit_sequence'] in intents:
    r=intents[row['audit_sequence']];assert all(r[k]==row[k] for k in exact-{'phase','accepted','resulting_state','reason'})
 check('journal_schema_intent_outcome_'+label,True,{'intents':len(intents),'outcomes':len(outcomes)})
 save()
async def run():
 code=0;owner=None;service=None;proc=None;mark=None;initial=None;frozen=None
 try:
  await updates(10);context=omni.usd.get_context();opened=await context.open_stage_async(str(ROOT/'scenes/highway_v4_physics.usda'));check('scene_open',opened[0]);await barrier('after_open');stage=context.get_stage()
  from llm_pda_simulator import extension as simulator
  gateway=importlib.import_module('llmpda_xr_gateway.extension');owner=gateway._active;editor=simulator._published_owner()._scenario_editor
  check('initial_no_service',simulator.get_existing_study_service()[0] is None and owner.host.service is None)
  cfg=json.loads(pathlib.Path(os.environ['LLMPDA_XR_GATEWAY_CONFIG']).read_text());bundles={x['id']:x for x in cfg['catalog']};cfg.clear()
  capture=omni.kit.renderer.capture.acquire_renderer_capture_interface();appwindow=omni.appwindow.get_default_app_window()
  def shot(label):
   path=OUT/(label+'.png');assert not path.exists();capture.capture_next_frame_swapchain(str(path),appwindow);captures.append(dict(phase=label,path=str(path),visible=visible(),time_s=service.trial_status()['time_s']));save()
  with (OUT/'client.log').open('wb') as log:
   proc=subprocess.Popen(['C:/Users/Dhru/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/bin/node.exe',str(pathlib.Path(__file__).with_name('feature_client.mjs'))],env=os.environ.copy(),stdout=log,stderr=subprocess.STDOUT);deadline=time.monotonic()+210;action_id=1
   while proc.poll() is None and time.monotonic()<deadline:
    p=OUT/f'action_{action_id}.json'
    if p.exists():
     action=json.loads(p.read_text())['action'];result={}
     try:
      if action=='bind':
       service=editor._ensure_manager();await updates(5);check('same_service',owner.host.service is service is simulator.get_existing_study_service()[0]);result={'runtime':str(service.status())}
      elif action=='mark':mark=service.status().event_sequence;result={'sequence':mark}
      elif action=='unchanged':check('denied_zero_runtime_commands',service.status().event_sequence==mark,{'before':mark,'after':service.status().event_sequence})
      elif action=='repeat_once':check('repeat_one_prepare',service.status().event_sequence==mark+1 and service.prepared_warning() is None,{'before':mark,'after':service.status().event_sequence,'preparation':service.preparation_status()})
      elif action=='prepare':
       b=bundles[owner.host.selected.id];service.prepare_warning(b['context']);await updates(3);check('local_warning_prepared',service.preparation_status()['status']=='PREPARED',service.preparation_status());initial=positions(stage);frozen=service.prepared_warning().plan_copy();result={'runtime':str(service.status()),'identity_populated':service.trial_status()['participant_id']==b['context']['participant_id']}
       if b['id']=='visual':shot('BEFORE');await updates(5)
      elif action=='load_failed':check('no_false_selected_binding',owner.host.selected is None and not owner.host.snapshot['ready'] and not omni.timeline.get_timeline_interface().is_playing(),owner.host.snapshot)
      elif action=='baseline':
       samples=[];last=-1;frames=0;begin=time.monotonic();during=after=False;case=owner.host.selected.id;is_visual=case=='visual'
       while omni.timeline.get_timeline_interface().is_playing() and time.monotonic()-begin<120 and frames<3000 and service.trial_status()['time_s']<20:
        await updates(1);s=service.trial_status();frames+=1
        if s['time_s']-last>.1:last=s['time_s'];samples.append(s)
        if is_visual and visible() and not during:shot('DURING');during=True
        if is_visual and during and not visible() and not after:shot('AFTER');after=True
        if not is_visual:assert not visible()
       (OUT/('baseline_samples_'+case+'.json')).write_text(json.dumps(samples,indent=2,default=str));s=service.trial_status()
       check('native_complete_while_runtime_running',s['state']=='COMPLETE' and service.status().state.value=='running' and not s['logger']['active'] and not omni.timeline.get_timeline_interface().is_playing(),s)
       check('actual_scheduler_events',set(s['events_fired'])=={'diagnostic_early_tor','diagnostic_end'} and s['logger']['tor_time_s']==3.0,s['events_fired'])
       check('automation_manual_transition',any(x['time_s']<3 and x['automation_active'] for x in samples) and any(x['state']=='MANUAL_DRIVING' and not x['automation_active'] for x in samples))
       w=s['hmi']['last_warning'];check('frozen_plan_actual_hmi',s['hmi']['history_count']==1 and w['warning_plan']==frozen and w['presented']==is_visual and w['backend_status']==({'visual_text':True} if is_visual else {}),w)
       check('warning_cleared',not visible() and (not is_visual or during and after));check('live_perception',any(x['ego_speed_mps'] is not None for x in samples));archive(service,'complete_'+case);result={'runtime':str(service.status()),'trial':s['state']}
      elif action=='check_reset':
       await updates(3);s=service.trial_status();now=positions(stage);check('exact_reset_after_three_updates',s['time_s']==0 and not s['events_fired'] and s['hmi']['history_count']==0 and s['ego_speed_mps'] is None and not visible() and not omni.timeline.get_timeline_interface().is_playing() and all(abs(now[k][i]-initial[k][i])<1e-5 for k in now for i in range(3)),{'status':s,'prepared':initial,'after':now});archive(service,'reset_'+str(action_id))
      elif action=='running':await updates(8);check('native_running',service.status().state.value=='running' and service.trial_status()['logger']['active'])
      elif action=='check_abort':check('native_abort',service.status().state.value=='aborted' and service.trial_status()['state']=='ABORTED' and not service.trial_status()['logger']['active'] and not omni.timeline.get_timeline_interface().is_playing());archive(service,'abort')
      elif action=='different_context':
       b=bundles['demo'];changed=dict(b['context'],trial_number=2);service.prepare_warning(changed);await updates(5);check('context_changed_via_existing_preparation',service.trial_status()['trial_number']==2)
      elif action=='live_mode':service.set_warning_execution_mode('LIVE_EXTERNAL');await updates(5);check('existing_live_mode',service.warning_execution_mode=='LIVE_EXTERNAL')
      elif action in ('permissions_restrict','permissions_restore'):
       old=owner;acceptor=old.server.acceptor;em=APP.get_extension_manager();em.set_extension_enabled_immediate('llmpda.xr.gateway',False);await updates(3);archive_journal(old,'restart_'+str(action_id));check('permission_restart_old_owner_released',old.closed and old.subscription is None and not old.server.workers and not acceptor.is_alive())
       path=pathlib.Path(os.environ['LLMPDA_XR_GATEWAY_CONFIG']);value=json.loads(path.read_text());value['permissions']=['status','catalog','select','RESET','ABORT']+(['START'] if action=='permissions_restore' else []);path.write_text(json.dumps(value));value.clear();em.set_extension_enabled_immediate('llmpda.xr.gateway',True);await updates(5);gateway=importlib.import_module('llmpda_xr_gateway.extension');owner=gateway._active;check('permission_restart_same_editor_service',owner.host.service is service is simulator.get_existing_study_service()[0])
      elif action=='local_reprepare':
       b=bundles['control'];loaded=service.prepare_trial(b['scenario'],b['condition'],runtime_mode='VALIDATION');check('existing_local_source_reprepare',loaded[0]);await updates(5);check('source_change_retires_selection_session',owner.host.selected is None and owner.sessions.current is None)
      else:raise AssertionError('unknown QA action')
      (OUT/f'action_{action_id}_result.json').write_text(json.dumps({'pass':True,'result':result}))
     except Exception:
      (OUT/f'action_{action_id}_result.json').write_text(json.dumps({'pass':False,'error':traceback.format_exc()}));raise
     action_id+=1
    await updates(1)
   check('production_participant_feature_complete',proc.poll()==0,{'exit':proc.poll()});check('logs_never_overwritten',all(hashlib.sha256(pathlib.Path(f['path']).read_bytes()).hexdigest()==f['sha256'] for r in saved_logs for f in r['files']))
 except Exception:code=1;(OUT/'failure.txt').write_text(traceback.format_exc());print(traceback.format_exc())
 finally:
  if proc is not None and proc.poll() is None:proc.terminate();proc.wait(5)
  try:
   if owner:
    owner.shutdown();archive_journal(owner,'final');check('gateway_shutdown',not owner.server.workers and owner.subscription is None and not owner.journal.status()['writer_alive'])
    wire=json.loads((OUT/'client.json').read_text())['wire'];outcomes=[]
    for journal in journals:outcomes.extend(r for r in [json.loads(x) for x in (OUT/journal['file']).read_text().splitlines()][1:] if r['phase']=='outcome')
    receipts=[m for m in wire if m['type']=='result' and 'command' in m['payload']]
    for m in receipts:
     matches=[r for r in outcomes if r['request_id']==m['request_id'] and r['xr_session_id']==m['session_id']];assert len(matches)==1
     r=matches[0];assert all(r[k]==m['payload'][k] for k in ('command','accepted','resulting_state','reason'))
    check('all_lifecycle_receipts_match_durable_journal',True,{'receipts':len(receipts),'outcomes':len(outcomes)})
   omni.timeline.get_timeline_interface().stop();await updates(3);await barrier('before_close');await omni.usd.get_context().close_stage_async();await updates(5);check('stage_closed',omni.usd.get_context().get_stage() is None)
  except Exception:code=1;(OUT/'cleanup_failure.txt').write_text(traceback.format_exc())
  save();(OUT/'quit.json').write_text(json.dumps(dict(code=code,time=time.time())));APP.post_quit(code)
asyncio.ensure_future(run())
