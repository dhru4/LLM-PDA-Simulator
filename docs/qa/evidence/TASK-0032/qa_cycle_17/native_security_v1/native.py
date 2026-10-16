"""N2A: zero-trial live Kit isolation, stage retirement and three managed owners."""
import asyncio,hashlib,json,os,pathlib,subprocess,sys,threading,time,traceback
import carb.events,omni.kit.app,omni.usd,omni.timeline
HERE=pathlib.Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
from publication import publish
from app_identity import is_expected_desktop_app
ROOT=pathlib.Path(os.environ['TASK32_RESIDUAL_ROOT']);OUT=pathlib.Path(os.environ['TASK32_RESIDUAL_OUT']);APP=omni.kit.app.get_app()
checks=[];sentinel=[];started=time.monotonic();cleaning=False;owner=None;service=None;stage=None;subscription=None;process=None;old_owners=[];initial_seq=None
def save(name,value):publish(OUT/name,value)
def check(name,passed,observed=None):
 checks.append({'name':name,'passed':bool(passed),'observed':observed,'utc':time.time()});save('native_checks.json',checks)
 if not passed:raise AssertionError(name)
async def updates(n=1):
 for _ in range(n):
  if not cleaning and time.monotonic()-started>240:raise TimeoutError('native_work_240s')
  await asyncio.wait_for(APP.next_update_async(),10)
async def barrier(label):
 from omni.kit.viewport.utility import get_active_viewport
 ctx=omni.usd.get_context();current=ctx.get_stage();viewport=get_active_viewport('');check(label+'_context',current is not None and viewport is not None and viewport.usd_context_name=='')
 await asyncio.wait_for(ctx.next_frame_async(viewport=viewport,n_frames=2),30);check(label+'_same_stage',ctx.get_stage() is current)
def slot():
 from llm_pda_simulator.xr_command_audit import xr_audit_owner_status
 return xr_audit_owner_status()
def facts():
 state=service.status();trial=service.trial_status()
 return {'state':state.state.value,'closed':state.closed,'sequence':state.event_sequence,'trial_state':trial['state'],'time_s':trial['time_s'],'events':trial['events_fired'],'logger_active':trial['logger']['active'],'hmi_history':trial['hmi']['history_count'],'timeline':omni.timeline.get_timeline_interface().is_playing()}
def quiescent(label):
 value=facts();check(label,value['state']=='empty' and not value['closed'] and value['time_s']==0 and not value['events'] and not value['logger_active'] and value['hmi_history']==0 and not value['timeline'],value)
async def disable(manager,label):
 global owner
 previous=owner;manager.set_extension_enabled_immediate('llmpda.xr.gateway',False);await updates(3)
 check(label+'_disabled',not manager.is_extension_enabled('llmpda.xr.gateway'));check(label+'_claim_released',not slot().busy)
 check(label+'_writer_absent',not any(t.name=='llmpda-xr-command-audit' and t.is_alive() for t in threading.enumerate()))
 if previous is not None:
  check(label+'_owned_resources_released',previous.closed and previous.subscription is None and not previous.server.workers and not previous.server.sockets and previous.server.acceptor is None and not previous.journal.status()['writer_alive'])
  path=pathlib.Path(previous.journal.status()['path']);target=OUT/(label+'_journal.ndjson');target.write_bytes(path.read_bytes());old_owners.append(previous)
 owner=None
async def run():
 global cleaning,owner,service,stage,subscription,process,initial_seq
 code=0;ctx=omni.usd.get_context();manager=APP.get_extension_manager();path=pathlib.Path(os.environ['LLMPDA_XR_GATEWAY_CONFIG']);original=path.read_bytes();config=json.loads(original);marker=os.environ.get('LLMPDA_XR_CONTROL_VERSION');disk_before=hashlib.sha256((ROOT/'scenes/highway_v4_physics.usda').read_bytes()).hexdigest()
 try:
  await updates(5);check('desktop_app',is_expected_desktop_app(APP.get_app_filename()),APP.get_app_filename())
  for name in ('llmpda.xr.participant','llmpda.xr.meta_simulator','llmpda.xr.streaming'):check('disabled_'+name,not manager.is_extension_enabled(name))
  result=await asyncio.wait_for(ctx.open_stage_async(str(ROOT/'scenes/highway_v4_physics.usda')),30);check('scene_open',result[0]);await barrier('open')
  from llm_pda_simulator.extension import ensure_existing_study_service,get_existing_study_service
  service,stage=ensure_existing_study_service();await updates(3);owner=slot().owner;check('same_editor_service',owner is not None and owner.host.service is service and owner.host.stage is stage and get_existing_study_service()==(service,stage));quiescent('initial_no_trial');initial_seq=service.status().event_sequence
  root_initial=stage.GetRootLayer().ExportToString();bus=APP.get_message_bus_event_stream();event_type=carb.events.type_from_string('task32.qa.forbidden')
  subscription=bus.create_subscription_to_pop_by_type(event_type,lambda event:sentinel.append({'utc':time.time(),'received':True}),name='Task32 independent forbidden event sentinel')
  with (OUT/'client.log').open('xb') as log:
   process=subprocess.Popen([os.environ['TASK32_NODE'],str(HERE/'client.mjs')],env=os.environ.copy(),stdout=log,stderr=subprocess.STDOUT);save('client_ownership.json',{'pid':process.pid,'parent_pid':os.getpid(),'direct_owned_child':True});deadline=time.monotonic()+180;index=1;cycle=0
   while process.poll() is None and time.monotonic()<deadline:
    actionpath=OUT/f'action_{index}.json'
    if actionpath.exists():
     try:
      action=json.loads(actionpath.read_text())['action'];reply={}
      if action=='sentinel_begin':
       bus.push(event_type,payload={'source':'local_positive_control_before'});await updates(3);check('sentinel_positive_before',len(sentinel)==1)
      elif action=='sentinel_finish':
       check('network_forbidden_dispatch_zero',len(sentinel)==1,len(sentinel));quiescent('hostile_no_trial');check('hostile_no_service_transition',service.status().event_sequence==initial_seq);check('hostile_root_unchanged',stage.GetRootLayer().ExportToString()==root_initial)
       bus.push(event_type,payload={'source':'local_positive_control_after'});await updates(3);check('sentinel_positive_after',len(sentinel)==2)
      elif action=='stage_close':
       await barrier('before_stage_close');await asyncio.wait_for(ctx.close_stage_async(),30);await updates(5)
       check('stage_closed',ctx.get_stage() is None);check('old_service_closed',service.status().closed);check('stage_loss_session_retired',owner.sessions.current is None and owner.host.snapshot['state']=='UNAVAILABLE')
      elif action=='stage_reopen':
       old_service=service;result=await asyncio.wait_for(ctx.open_stage_async(str(ROOT/'scenes/highway_v4_physics.usda')),30);check('reopened',result[0]);await barrier('reopen');service,stage=ensure_existing_study_service();await updates(5)
       check('replacement_editor_owned',service is not old_service and old_service.status().closed and get_existing_study_service()==(service,stage) and owner.host.service is service and owner.host.stage is stage);quiescent('replacement_no_autostart')
      elif action=='cycle':
       cycle+=1;check('three_cycles_max',cycle<=3);seq=service.status().event_sequence;old=owner;await disable(manager,'cycle'+str(cycle))
       manager.set_extension_enabled_immediate('llmpda.xr.gateway',True);await updates(5);owner=slot().owner
       check('cycle'+str(cycle)+'_new_owned',owner is not None and owner is not old and owner.host.service is service and owner.host.stage is stage and owner.subscription is not None)
       check('cycle'+str(cycle)+'_single_writer_acceptor',sum(t.name=='llmpda-xr-command-audit' and t.is_alive() for t in threading.enumerate())==1 and sum(t.name=='xr-wss-accept' and t.is_alive() for t in threading.enumerate())==1)
       check('cycle'+str(cycle)+'_no_mutation',service.status().event_sequence==seq);quiescent('cycle'+str(cycle)+'_quiescent');reply={'cycle':cycle}
      elif action=='final':
       check('exact_three_cycles',cycle==3);check('all_retired_resources_released',all(p.closed and p.subscription is None and not p.server.workers and not p.server.sockets and p.server.acceptor is None and not p.journal.status()['writer_alive'] for p in old_owners));quiescent('final_no_trial');check('sentinel_remains_two',len(sentinel)==2);check('source_usd_exact',hashlib.sha256((ROOT/'scenes/highway_v4_physics.usda').read_bytes()).hexdigest()==disk_before)
      else:raise AssertionError('unknown_action')
      save(f'action_{index}_result.json',{'pass':True,'result':reply})
     except Exception:save(f'action_{index}_result.json',{'pass':False,'error':traceback.format_exc()});raise
     index+=1
    await updates()
   check('client_complete',process.poll()==0,process.poll())
 except Exception:code=1;save('failure.json',{'traceback':traceback.format_exc(),'utc':time.time()})
 finally:
  cleaning=True
  if process is not None and process.poll() is None:process.terminate();process.wait(5)
  try:
   if subscription is not None:subscription.unsubscribe();subscription=None
   check('qa_sentinel_released',subscription is None);save('sentinel.json',sentinel)
  except Exception:code=1;save('sentinel_cleanup_failure.json',{'traceback':traceback.format_exc()})
  try:await disable(manager,'final')
  except Exception:code=1;save('gateway_cleanup_failure.json',{'traceback':traceback.format_exc()})
  try:
   path.write_bytes(original)
   if marker is None:os.environ.pop('LLMPDA_XR_CONTROL_VERSION',None)
   else:os.environ['LLMPDA_XR_CONTROL_VERSION']=marker
   check('config_marker_restored',path.read_bytes()==original and os.environ.get('LLMPDA_XR_CONTROL_VERSION')==marker);omni.timeline.get_timeline_interface().stop();await updates(3)
   if ctx.get_stage() is not None:await barrier('cleanup');await asyncio.wait_for(ctx.close_stage_async(),30)
   check('stage_closed_unsaved',ctx.get_stage() is None)
  except Exception:code=1;save('stage_cleanup_failure.json',{'traceback':traceback.format_exc()})
  save('quit.json',{'code':code,'trial_count':0,'utc':time.time()});APP.post_quit(code)
asyncio.ensure_future(run())
