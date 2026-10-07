"""Native bounded public audit-factory faults; no private simulator mutation."""
import asyncio,hashlib,importlib,json,os,pathlib,socket,subprocess,threading,time,traceback
import omni.kit.app,omni.usd,omni.timeline
ROOT=pathlib.Path('D:/ov/LLM-PDA-Simulator');OUT=pathlib.Path(os.environ['TASK31_QA_OUT']);APP=omni.kit.app.get_app()
MODE=os.environ['TASK31_AUDIT_FAULT'];checks=[];owner=None;service=None;guard=None
def check(name,ok,value=None):
 checks.append(dict(name=name,passed=bool(ok),observed=value,time=time.time()))
 (OUT/'native.json').write_text(json.dumps(dict(checks=checks),indent=2,default=str));assert ok,(name,value)
async def updates(n):
 for _ in range(n):await APP.next_update_async()
async def barrier(label):
 from omni.kit.viewport.utility import get_active_viewport
 ctx=omni.usd.get_context();stage=ctx.get_stage();viewport=get_active_viewport('');assert stage is not None and viewport is not None and viewport.usd_context_name==''
 begin=time.monotonic();await asyncio.wait_for(ctx.next_frame_async(viewport=viewport,n_frames=2),timeout=30);check('render_barrier_'+label,ctx.get_stage() is stage,{'seconds':time.monotonic()-begin})
class FsyncFault:
 def __init__(self):self.count=0;self.entered=threading.Event();self.release=threading.Event();self.events=[]
 def __call__(self,fd):
  self.count+=1;self.events.append({'call':self.count,'monotonic_ns':str(time.monotonic_ns())})
  if self.count==2:
   self.entered.set()
   if not self.release.wait(2):raise OSError('QA_BOUNDED_IO_WAIT')
  if self.count==(2 if MODE=='fault_pre' else 3):raise OSError('QA_PRIVATE_IO_CANARY')
  os.fsync(fd)
async def run():
 global owner,service,guard
 code=0;proc=None;fault=FsyncFault();gateway=None;seq=None;intent_proved=False;em=APP.get_extension_manager()
 try:
  await updates(10);ctx=omni.usd.get_context();opened=await ctx.open_stage_async(str(ROOT/'scenes/highway_v4_physics.usda'));check('scene_open',opened[0]);await barrier('after_open')
  from llm_pda_simulator import extension as simulator
  from llm_pda_simulator.xr_command_audit import CommandAudit
  gateway=importlib.import_module('llmpda_xr_gateway.extension');editor=simulator._published_owner()._scenario_editor;service=editor._ensure_manager();await updates(4)
  original=gateway._active;em.set_extension_enabled_immediate('llmpda.xr.gateway',False);await updates(3)
  check('ordinary_owner_released_before_injection',original.closed and original.subscription is None and not original.server.workers and not original.journal.status()['writer_alive'])
  cfg=gateway.load_config(os.environ['LLMPDA_XR_GATEWAY_CONFIG'],expected_version=3);bundles={b['id']:b for b in cfg['catalog']};stream=APP.get_post_update_event_stream()
  owner=gateway.GatewayOwner(cfg,simulator.get_existing_study_service,lambda cb:stream.create_subscription_to_pop(cb,name='Task31 QA fault owner'),audit_factory=lambda:CommandAudit.for_tests(OUT/'operational_journal',fsync=fault))
  await updates(5);check('injected_owner_same_editor_service',owner.host.service is service is simulator.get_existing_study_service()[0]);cfg.clear()
  with (OUT/'client.log').open('wb') as log:
   proc=subprocess.Popen(['C:/Users/Dhru/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/bin/node.exe',str(pathlib.Path(__file__).with_name('fault_client.mjs'))],env=os.environ.copy(),stdout=log,stderr=subprocess.STDOUT)
   deadline=time.monotonic()+130;action_id=1
   while proc.poll() is None and time.monotonic()<deadline:
    if fault.entered.is_set() and not intent_proved:
     check('durable_intent_required_before_mutation',service.status().event_sequence==seq,{'before':seq,'current':service.status().event_sequence,'fsync_call':fault.count})
     intent_proved=True;fault.release.set()
    path=OUT/f'action_{action_id}.json'
    if path.exists():
     action=json.loads(path.read_text())['action'];result={}
     try:
      if action=='prepare':
       b=bundles[owner.host.selected.id];service.prepare_warning(b['context']);await updates(3);check('local_warning_prepared',service.preparation_status()['status']=='PREPARED');seq=service.status().event_sequence;result={'sequence':seq}
      elif action=='fault_truth':
       await updates(4);expected=1 if MODE=='fault_post' else 0
       check('exact_actual_mutation_count',service.status().event_sequence==seq+expected,{'before':seq,'after':service.status().event_sequence,'expected_delta':expected,'runtime':service.status().state.value})
       check('actual_runtime_matches_receipt',(service.status().state.value=='running') if expected else (service.status().state.value=='armed'))
       check('fatal_audit_latched',owner.host.audit_failed and owner.dispatcher.lifecycle.failed and not owner.host.audit_ready)
       for _ in range(10):await updates(1)
       check('no_automatic_retry',service.status().event_sequence==seq+expected)
       result={'sequence':service.status().event_sequence,'audit':{k:v for k,v in owner.journal.status().items() if k!='path'}}
      elif action=='latch_unchanged':
       await updates(4);check('reconnect_cannot_mutate',service.status().event_sequence==seq+(1 if MODE=='fault_post' else 0) and owner.host.audit_failed and service.status().state.value==('running' if MODE=='fault_post' else 'armed') and owner.host.selected.id=='demo',{'sequence':service.status().event_sequence,'state':service.status().state.value,'selected_id':owner.host.selected.id})
      elif action=='stage_replace':
       service.reset();await updates(3);check('desktop_reset_after_remote_audit_failure',service.status().state.value=='armed' and service.trial_status()['time_s']==0)
       await barrier('before_stage_replace');old_service=service;await ctx.close_stage_async();await updates(4);check('latch_survives_no_stage',owner.dispatcher.lifecycle.failed and owner.host.audit_failed)
       opened=await ctx.open_stage_async(str(ROOT/'scenes/highway_v4_physics.usda'));check('stage_reopen',opened[0]);await barrier('after_stage_replace');service=editor._ensure_manager();await updates(5)
       check('latch_survives_editor_service_replacement',service is not old_service and old_service.status().closed and owner.host.service is service is simulator.get_existing_study_service()[0] and owner.host.audit_failed)
       seq=service.status().event_sequence;result={'new_sequence':seq}
      elif action=='replacement_unchanged':
       await updates(4);check('replacement_zero_mutation',service.status().event_sequence==seq and owner.host.selected is None and owner.host.audit_failed,{'sequence':service.status().event_sequence,'state':service.status().state.value,'selected_id':None if owner.host.selected is None else owner.host.selected.id})
      else:raise AssertionError('Unknown bounded QA action')
      (OUT/f'action_{action_id}_result.json').write_text(json.dumps({'pass':True,'result':result},indent=2))
     except Exception:
      (OUT/f'action_{action_id}_result.json').write_text(json.dumps({'pass':False,'error':traceback.format_exc()}));raise
     action_id+=1
    await updates(1)
   check('production_fault_client_completed',proc.poll()==0,{'exit':proc.poll()});check('intent_barrier_observed',intent_proved)
  started=time.monotonic();shutdown_code=None
  try:owner.shutdown()
  except gateway.ProtocolError as exc:shutdown_code=exc.code
  check('failed_audit_shutdown_truthful',shutdown_code=='busy' and time.monotonic()-started<10,{'code':shutdown_code,'seconds':time.monotonic()-started,'journal':{k:v for k,v in owner.journal.status().items() if k!='path'}})
  check('failed_owner_resources_released_not_falsely_clean',owner.closed and owner.subscription is None and not owner.server.workers and not owner.journal.status()['writer_alive'] and owner.dispatcher.lifecycle.failed_records)
  (OUT/'fault_io_events.json').write_text(json.dumps({'mode':MODE,'events':fault.events},indent=2))
  path=pathlib.Path(owner.journal.status()['path']);(OUT/'journal_after_failure.ndjson').write_bytes(path.read_bytes())
  # Public constructor error path alone registers retained failed ownership.
  # A real QA-held socket forces genuine bind failure; only audit I/O uses the admitted test seam.
  cfg=gateway.load_config(os.environ['LLMPDA_XR_GATEWAY_CONFIG'],expected_version=3)
  reservation=socket.socket();reservation.bind((cfg['address'],cfg['port']));reservation.listen(1)
  def fail_header(fd):raise OSError('QA_PRIVATE_HEADER_FAILURE')
  code_seen=None
  try:
   gateway.GatewayOwner(cfg,simulator.get_existing_study_service,lambda cb:stream.create_subscription_to_pop(cb,name='Task31 QA blocked startup'),audit_factory=lambda:CommandAudit.for_tests(OUT/'startup_fault_journal',fsync=fail_header))
  except gateway.ProtocolError as exc:code_seen=exc.code
  finally:reservation.close();cfg.clear()
  guard=gateway._active
  check('public_failed_startup_retains_owner',code_seen=='busy' and guard is not None and guard.closed and guard.journal.status()['failed'])
  existing=service.status().event_sequence;em.set_extension_enabled_immediate('llmpda.xr.gateway',True);await updates(4)
  check('native_reenable_cannot_replace_failed_ownership',gateway._active is guard and guard.closed and service.status().event_sequence==existing and sum(t.name=='llmpda-xr-command-audit' and t.is_alive() for t in threading.enumerate())==0)
  em.set_extension_enabled_immediate('llmpda.xr.gateway',False);await updates(2)
  check('failed_guard_has_no_surviving_writer_or_socket',not guard.journal.status()['writer_alive'] and not guard.server.workers and guard.subscription is None)
 except Exception:
  code=1;(OUT/'failure.txt').write_text(traceback.format_exc());print(traceback.format_exc())
 finally:
  fault.release.set()
  if proc is not None and proc.poll() is None:proc.terminate();proc.wait(5)
  try:
   if owner is not None:
    try:owner.shutdown()
    except Exception:
     if owner.journal.status()['writer_alive'] or owner.server.workers:raise
   omni.timeline.get_timeline_interface().stop();await updates(3)
   if omni.usd.get_context().get_stage() is not None:await barrier('before_close');await omni.usd.get_context().close_stage_async()
   await updates(5);check('stage_closed_without_save',omni.usd.get_context().get_stage() is None)
  except Exception:code=1;(OUT/'cleanup_failure.txt').write_text(traceback.format_exc())
  (OUT/'quit.json').write_text(json.dumps({'code':code,'time':time.time()}));APP.post_quit(code)
asyncio.ensure_future(run())
