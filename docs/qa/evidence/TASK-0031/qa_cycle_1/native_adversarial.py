import asyncio, importlib, json, os, pathlib, subprocess, threading, time, traceback
import carb.events, omni.kit.app, omni.usd, omni.timeline, omni.ui
ROOT=pathlib.Path('D:/ov/LLM-PDA-Simulator');OUT=pathlib.Path(os.environ['TASK31_QA_OUT']);APP=omni.kit.app.get_app()
journals=[];checks=[];stats={'max_workers':0,'max_incoming':0,'max_outgoing':0};sentinel=[];barriers=[]
def save():(OUT/'native.json').write_text(json.dumps({'checks':checks,'stats':stats,'sentinel':sentinel,'journals':journals},indent=2,default=str))
def check(name,ok,value=None):
 checks.append({'name':name,'passed':bool(ok),'observed':value,'time':time.time()});save();assert ok,(name,value)
async def updates(n):
 for _ in range(n):await APP.next_update_async()
def window_visible():
 w=omni.ui.Workspace.get_window('LLM-PDA Participant Warning');return w is not None and w.visible
async def barrier(label):
 from omni.kit.viewport.utility import get_active_viewport
 from omni.kit.xr.core import XRCore
 context=omni.usd.get_context();stage=context.get_stage();viewport=get_active_viewport('');assert viewport is not None and viewport.usd_context_name=='' and stage is not None
 begin=time.monotonic();await asyncio.wait_for(context.next_frame_async(viewport=viewport,n_frames=2),timeout=30);assert context.get_stage() is stage
 barriers.append(dict(label=label,seconds=time.monotonic()-begin,frames=2,viewport_handle=viewport.frame_info.get('viewport_handle'),xr_enabled=XRCore.get_singleton().is_xr_enabled(),xr_display=XRCore.get_singleton().is_xr_display_enabled()));(OUT/'render_barriers.json').write_text(json.dumps(barriers,indent=2))
def archive_journal(owner,label):
 path=pathlib.Path(owner.journal.status()['path']);target=OUT/(label+'_command_journal.ndjson');target.write_bytes(path.read_bytes())
 state={k:v for k,v in owner.journal.status().items() if k!='path'};journals.append({'file':target.name,'status':state})
 check('audit_writer_closed_'+label,not state['writer_alive'] and state['pending_tickets']==0,state)
 records=[json.loads(x) for x in target.read_text().splitlines()][1:];outcomes=[x for x in records if x['phase']=='outcome'];intents={x['audit_sequence']:x for x in records if x['phase']=='intent'}
 for row in outcomes:
  assert set(row)=={'schema','journal_id','audit_sequence','phase','xr_session_id','command','request_id','request_sequence','server_receive_monotonic_ns','server_receive_utc_ns','accepted','resulting_state','reason'}
  if row['accepted']:assert row['audit_sequence'] in intents
 check('audit_schema_and_truth_'+label,True,{'outcomes':len(outcomes),'accepted':sum(r['accepted'] for r in outcomes),'reasons':sorted(set(r['reason'] for r in outcomes))})
async def run():
 code=0;owner=None;proc=None;subscription=None;service=None;captured_owners=[];action_id=1;gateway=None
 try:
  await updates(10);context=omni.usd.get_context();opened=await context.open_stage_async(str(ROOT/'scenes/highway_v4_physics.usda'));check('scene_open',opened[0]);await updates(10);await barrier('after_open')
  from llm_pda_simulator import extension as simulator
  gateway=importlib.import_module('llmpda_xr_gateway.extension');editor=simulator._published_owner()._scenario_editor;service=editor._ensure_manager();await updates(5);owner=gateway._active
  check('same_authority',owner.host.service is service and owner.host.snapshot['state']=='EMPTY')
  config_path=pathlib.Path(os.environ['LLMPDA_XR_GATEWAY_CONFIG']);config=json.loads(config_path.read_text());bundles={x['id']:x for x in config['catalog']};config.clear()
  em=APP.get_extension_manager();bus=APP.get_message_bus_event_stream();event_type=carb.events.type_from_string('task31.qa.forbidden')
  subscription=bus.create_subscription_to_pop_by_type(event_type,lambda e:sentinel.append({'at':time.time(),'kind':'sentinel_received'}),name='Task31 QA sentinel')
  initial_sequence=service.status().event_sequence
  async def reenable(permissions=None):
   nonlocal owner,gateway
   old=owner;old_acceptor=old.server.acceptor;captured_owners.append(old);begin=time.monotonic()
   em.set_extension_enabled_immediate('llmpda.xr.gateway',False);await updates(3)
   archive_journal(old,'owner_'+str(len(captured_owners)));check('old_gateway_released',old.closed and old.subscription is None and not old.server.workers and old.server.acceptor is None and not old_acceptor.is_alive(),{'seconds':time.monotonic()-begin})
   check('desktop_service_survives',not service.status().closed and simulator.get_existing_study_service()[0] is service)
   if permissions is not None:
    value=json.loads(config_path.read_text());value['permissions']=permissions;config_path.write_text(json.dumps(value));value.clear()
   em.set_extension_enabled_immediate('llmpda.xr.gateway',True);await updates(5);gateway=importlib.import_module('llmpda_xr_gateway.extension');owner=gateway._active
   check('one_reenabled_owner',owner is not None and owner is not old and owner.host.service is service and owner.subscription is not None and sum(t.name=='xr-wss-accept' and t.is_alive() for t in threading.enumerate())==1 and sum(t.name=='llmpda-xr-command-audit' and t.is_alive() for t in threading.enumerate())==1)
  with (OUT/'client.log').open('wb') as log:
   proc=subprocess.Popen(['C:/Users/Dhru/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/bin/node.exe',str(pathlib.Path(__file__).with_name('adversarial_client.mjs'))],env=os.environ.copy(),stdout=log,stderr=subprocess.STDOUT)
   deadline=time.monotonic()+210
   while proc.poll() is None and time.monotonic()<deadline:
    stats['max_workers']=max(stats['max_workers'],len(owner.server.workers));stats['max_incoming']=max(stats['max_incoming'],len(owner.dispatcher.lifecycle.queue));stats['max_outgoing']=max(stats['max_outgoing'],owner.dispatcher.outgoing.qsize())
    path=OUT/f'action_{action_id}.json'
    if path.exists():
     action=json.loads(path.read_text())['action'];result={}
     try:
      if action=='sentinel_begin':
       bus.push(event_type,payload={'source':'local_positive_control'});await updates(3);check('sentinel_live_before',len(sentinel)==1);result={'sequence':initial_sequence}
      elif action=='sentinel_finish':
       check('forbidden_network_never_dispatched',len(sentinel)==1,len(sentinel));bus.push(event_type,payload={'source':'local_positive_control_after'});await updates(3);check('sentinel_live_after',len(sentinel)==2,len(sentinel))
       check('all_raw_denials_no_business_mutation',service.status().event_sequence==initial_sequence,str(service.status()));check('native_resource_bounds',stats['max_workers']<=2 and stats['max_incoming']<=32 and stats['max_outgoing']<=32,stats);result={'server_counts':owner.server.counts,'socket_buffers':owner.server.socket_buffers,'stats':stats}
      elif action=='two_slots':
       check('two_pre_tls_slots_observed',len(owner.server.workers)==2,len(owner.server.workers));result={'workers':len(owner.server.workers)}
      elif action in ('busy_ttl','busy_queue'):
       # Deliberate bounded main-thread load; monitor only pure gateway queues.
       done=threading.Event();peak=[0];sampled_owner=owner
       def monitor():
        while not done.wait(.005):peak[0]=max(peak[0],len(sampled_owner.dispatcher.lifecycle.queue))
       watcher=threading.Thread(target=monitor,name='task31-qa-queue-monitor');watcher.start()
       (OUT/f'action_{action_id}_ready.json').write_text('{}')
       begin_ns=time.monotonic_ns()
       try:time.sleep(2.4 if action=='busy_ttl' else 2.8)
       finally:done.set();watcher.join(1)
       stats['max_incoming']=max(stats['max_incoming'],peak[0]);check(action+'_bounded',1<=peak[0]<=32,{'peak':peak[0]})
       if action=='busy_queue':check('full_input_queue_observed',peak[0]==32,peak[0])
       result={'peak':peak[0],'queue_limit':32,'blocked_begin_monotonic_ns':str(begin_ns),'blocked_end_monotonic_ns':str(time.monotonic_ns())}
      elif action=='permissions_status_only':await reenable(['status'])
      elif action=='permissions_restore':await reenable(['status','catalog','select','START','RESET','ABORT'])
      elif action=='prepare':
       b=bundles[owner.host.selected.id];service.prepare_warning(b['context']);await updates(3);check('local_warning_ready',service.preparation_status()['status']=='PREPARED')
      elif action=='wait_hmi':
       begin=time.monotonic()
       while not window_visible() and time.monotonic()-begin<20:await updates(1)
       check('active_warning_before_reset',window_visible() and 'diagnostic_early_tor' in service.trial_status()['events_fired'],service.trial_status())
      elif action=='wait_lead_brake':
       begin=time.monotonic();samples=[]
       while service.trial_status()['time_s']<8 and time.monotonic()-begin<40:
        await updates(1);samples.append(service.trial_status())
       (OUT/'saved_m8_observation.json').write_text(json.dumps(samples,indent=2,default=str))
       check('saved_traffic_event_executed',service.trial_status()['time_s']>=8 and 'lead_brake' in service.trial_status()['events_fired'],service.trial_status())
      elif action in ('assert_reset','confidence'):
       await updates(3);s=service.trial_status();check(action+'_deterministic',s['time_s']==0 and not s['events_fired'] and s['hmi']['history_count']==0 and not window_visible() and not omni.timeline.get_timeline_interface().is_playing(),s)
       if action=='confidence':check('final_same_owner',simulator.get_existing_study_service()[0] is service is owner.host.service)
      elif action=='local_reset':
       service.reset();await updates(5);check('local_reset_session_rotated',owner.sessions.current is None and service.status().state.value=='armed' and service.trial_status()['time_s']==0,str(service.status()))
      elif action=='assert_abort':
       await updates(3);check('authoritative_abort',service.status().state.value=='aborted' and not omni.timeline.get_timeline_interface().is_playing() and not service.trial_status()['logger']['active'],service.trial_status())
      elif action=='reenable':
       await reenable();check('prior_generations_all_released',all(x.closed and not x.server.workers and x.subscription is None for x in captured_owners))
      elif action=='local_reprepare':
       b=bundles['demo'];r=service.prepare_trial(b['scenario'],b['condition'],runtime_mode='VALIDATION');check('local_reprepare_accepted',r[0]);await updates(5);check('local_reprepare_session_rotated',owner.sessions.current is None)
      elif action=='stage_loss':
       await barrier('before_stage_loss');await context.close_stage_async();await updates(5);check('stage_loss_closed_session',owner.sessions.current is None and owner.host.snapshot['state']=='UNAVAILABLE');check('stage_loss_service_closed',service.status().closed)
      elif action=='stage_reopen':
       old_service=service;r=await context.open_stage_async(str(ROOT/'scenes/highway_v4_physics.usda'));check('stage_reopen',r[0]);await barrier('stage_reopen');await updates(5);service=editor._ensure_manager();await updates(5);check('replacement_is_editor_owned',service is not old_service and old_service.status().closed and owner.host.service is service is simulator.get_existing_study_service()[0])
      else:raise AssertionError('unknown QA action')
      (OUT/f'action_{action_id}_result.json').write_text(json.dumps({'pass':True,'result':result},indent=2,default=str))
     except Exception:
      (OUT/f'action_{action_id}_result.json').write_text(json.dumps({'pass':False,'error':traceback.format_exc()}));raise
     action_id+=1
    await updates(1)
   check('adversarial_client_complete',proc.poll()==0,{'exit':proc.poll()})
 except Exception:
  code=1;(OUT/'failure.txt').write_text(traceback.format_exc());print(traceback.format_exc())
 finally:
  if proc is not None and proc.poll() is None:proc.terminate();proc.wait(5)
  try:
   if subscription is not None:subscription.unsubscribe();subscription=None
   if owner is not None:
    final_acceptor=owner.server.acceptor;owner.shutdown();archive_journal(owner,'final');check('final_gateway_shutdown',not owner.server.workers and owner.subscription is None and owner.server.acceptor is None and (final_acceptor is None or not final_acceptor.is_alive()))
   omni.timeline.get_timeline_interface().stop();await updates(3)
   if omni.usd.get_context().get_stage() is not None:
    await barrier('before_close');await omni.usd.get_context().close_stage_async()
   await updates(5);check('stage_closed',omni.usd.get_context().get_stage() is None)
  except Exception:code=1;(OUT/'cleanup_failure.txt').write_text(traceback.format_exc())
  save();(OUT/'quit.json').write_text(json.dumps({'code':code,'time':time.time()}));APP.post_quit(code)
asyncio.ensure_future(run())


