"""Independent native real-WSS admission/cancellation; public audit test seam only."""
import asyncio,importlib,json,os,pathlib,subprocess,threading,time,traceback
import omni.kit.app,omni.usd,omni.timeline
ROOT=pathlib.Path(__file__).resolve().parents[5];OUT=pathlib.Path(os.environ['TASK31_QA_OUT']);APP=omni.kit.app.get_app();checks=[];owner=None;control=None;proc=None
def check(name,ok,observed=None):
 checks.append({'name':name,'passed':bool(ok),'observed':observed,'time':time.time()});(OUT/'native.json').write_text(json.dumps({'checks':checks},indent=2,default=str));assert ok,(name,observed)
async def updates(n=1):
 for _ in range(n):await APP.next_update_async()
async def until(fn,seconds=12):
 end=time.monotonic()+seconds
 while time.monotonic()<end:
  value=fn()
  if value:return value
  await updates()
 raise AssertionError('bounded_native_wait')
async def barrier(label):
 from omni.kit.viewport.utility import get_active_viewport
 ctx=omni.usd.get_context();stage=ctx.get_stage();v=get_active_viewport('');assert stage is not None and v is not None and v.usd_context_name==''
 await asyncio.wait_for(ctx.next_frame_async(viewport=v,n_frames=2),30);check('render_barrier_'+label,ctx.get_stage() is stage)
class Block:
 def __init__(self,target):self.target=target;self.count=0;self.entered=threading.Event();self.release=threading.Event();self.events=[]
 def __call__(self,fd):
  self.count+=1;self.events.append({'call':self.count,'monotonic_ns':str(time.monotonic_ns())})
  if self.count==self.target:
   self.entered.set()
   if not self.release.wait(15):raise OSError('QA_BOUNDED_WRITER_WAIT')
  os.fsync(fd)
def records(j):return [json.loads(x) for x in pathlib.Path(j.status()['path']).read_text().splitlines()][1:]
async def run():
 global owner,control,proc
 code=0;em=APP.get_extension_manager();ctx=omni.usd.get_context()
 try:
  await updates(10);r=await ctx.open_stage_async(str(ROOT/'scenes/highway_v4_physics.usda'));check('scene_open',r[0]);await barrier('after_open')
  simulator=importlib.import_module('llm_pda_simulator.extension');gateway=importlib.import_module('llmpda_xr_gateway.extension');audit=importlib.import_module('llm_pda_simulator.xr_command_audit');editor=simulator._published_owner()._scenario_editor;service=editor._ensure_manager();await updates(4)
  original=gateway._active;initial=audit.xr_audit_owner_status();check('fresh_application_marker_active',initial.owner is original and initial.disposition=='active');em.set_extension_enabled_immediate('llmpda.xr.gateway',False);await updates(3);check('ordinary_owner_clean_release',not audit.xr_audit_owner_status().busy)
  cfg=gateway.load_config(os.environ['LLMPDA_XR_GATEWAY_CONFIG'],expected_version=3);bundle=cfg['catalog'][0];stream=APP.get_post_update_event_stream()
  modes=['disconnect','ttl','revision','stage_loss','shutdown','outcome_disconnect','RESET_pending','ABORT_pending','overload']
  for mode in modes:
   case=OUT/mode;case.mkdir();control=Block(3 if mode=='outcome_disconnect' else 4 if mode.endswith('_pending') else None if mode=='overload' else 2)
   owner=gateway.GatewayOwner(cfg,simulator.get_existing_study_service,lambda cb:stream.create_subscription_to_pop(cb,name='Task31 independent cancellation'),audit_factory=lambda:audit.CommandAudit.for_tests(case/'journal',fsync=control))
   await until(lambda:owner.host.audit_ready);check(mode+'_same_editor_owner',owner.host.service is service is simulator.get_existing_study_service()[0]);env=os.environ.copy();env.update(TASK31_QA_CASE=mode,TASK31_QA_CASE_OUT=str(case))
   log=(case/'client.log').open('wb');proc=subprocess.Popen(['C:/Users/Dhru/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/bin/node.exe',str(pathlib.Path(__file__).with_name('bounds_client.mjs'))],env=env,stdout=log,stderr=subprocess.STDOUT)
   await until(lambda:(case/'prepare.json').exists());service.prepare_warning(bundle['context']);await updates(3);check(mode+'_prepared',service.preparation_status()['status']=='PREPARED');(case/'prepare_done.json').write_text('{}')
   await until(lambda:(case/'armed.json').exists());seq=service.status().event_sequence;state=service.status().state.value;(case/'armed_done.json').write_text('{}');start=time.monotonic()
   if mode=='overload':
    await until(lambda:(case/'freeze.json').exists());(case/'freeze_ready.json').write_text('{}');deadline=time.monotonic()+9;peak=0;reserved=0
    while not (case/'freeze_complete.json').exists() and time.monotonic()<deadline:
     with owner.dispatcher.lock:peak=max(peak,len(owner.dispatcher.lifecycle.queue));reserved=max(reserved,owner.dispatcher.lifecycle.reserved)
     # Bounded owner-load stimulus; network and journal threads keep running.
     threading.Event().wait(.005)
    check('overload_client_completed_during_owner_delay',(case/'freeze_complete.json').exists())
    pipe=owner.dispatcher.lifecycle;check('native34_retained_two_reserved',len(pipe.queue)==34 and peak==34 and reserved==2 and pipe.attempts==34,{'queue':len(pipe.queue),'peak':peak,'reserved':reserved,'attempts':pipe.attempts,'dropped':pipe.dropped});check('unadmitted_overflow_counter_redacted',pipe.dropped>=1 and len(pipe.failed_records)==0)
    await until(lambda:not pipe.queue);rows=records(owner.journal);outcomes=[x for x in rows if x['phase']=='outcome'];check('all34_admitted_denials_durable',len(outcomes)==34 and all(not x['accepted'] for x in outcomes) and not owner.journal.status()['failed'],{'outcomes':len(outcomes),'reasons':sorted(set(x['reason'] for x in outcomes))});check('overload_zero_service_mutation',service.status().event_sequence==seq and service.status().state.value==state)
   else:
    await until(control.entered.is_set);(case/'blocked.json').write_text('{}');executed=mode=='outcome_disconnect';check(mode+'_intent_or_outcome_barrier_truth',service.status().event_sequence==seq+int(executed),{'before':seq,'current':service.status().event_sequence,'fsync':control.count})
    if mode in ('disconnect','outcome_disconnect'):
     await until(lambda:(case/'disconnected.json').exists());await until(lambda:owner.sessions.current is None)
    elif mode=='ttl':
     held=time.monotonic()
     while time.monotonic()-held<2.15:await updates()
    elif mode=='revision':
     changed=dict(bundle['context'],trial_number=2);service.prepare_warning(changed);await updates(3);check('revision_changed_before_durable_intent_release',service.status().event_sequence==seq)
    elif mode=='stage_loss':
     omni.timeline.get_timeline_interface().stop();await updates(3);await barrier('pending_stage_loss');await ctx.close_stage_async();await updates(4);check('pending_stage_loss_closes_old_service',service.status().closed)
    elif mode.endswith('_pending'):
     await until(lambda:len(owner.dispatcher.lifecycle.queue)>=2);check(mode+'_second_attempt_admitted_before_close',owner.dispatcher.lifecycle.attempts==3)
    if mode=='shutdown':
     # Owned releaser unblocks public journal fsync while public shutdown drains.
     releaser=threading.Thread(target=lambda:(control.release.wait(.05),control.release.set()),name='qa31-bounded-release');releaser.start();begin=time.monotonic();owner.shutdown();releaser.join(1);check('pending_shutdown_drained_under10s',time.monotonic()-begin<10 and not releaser.is_alive())
    else:control.release.set();await until(lambda:not owner.dispatcher.lifecycle.queue)
    rows=records(owner.journal);outcomes=[x for x in rows if x['phase']=='outcome'];expected=3 if mode.endswith('_pending') else 1
    check(mode+'_all_outcomes_retained',len(outcomes)==expected and not owner.journal.status()['failed'],outcomes)
    if mode.endswith('_pending'):
     check(mode+'_close_cancels_following_start',[(x['command'],x['accepted']) for x in outcomes]==[('START',True),(mode.split('_')[0],True),('START',False)] and outcomes[-1]['reason']=='cancelled',outcomes)
     check(mode+'_one_closing_mutation',service.status().event_sequence==seq+1,{'before':seq,'after':service.status().event_sequence})
    elif executed:check('executed_outcome_survives_disconnect',outcomes[0]['accepted'] and outcomes[0]['reason']=='none' and service.status().event_sequence==seq+1,outcomes)
    else:
     expected_reason='expired' if mode=='ttl' else 'cancelled' if mode in ('disconnect','stage_loss','shutdown') else 'stale'
     check(mode+'_known_rejection_zero_execution',outcomes[0]['accepted'] is False and outcomes[0]['reason']==expected_reason and service.status().event_sequence==seq,outcomes)
   (case/'case_done.json').write_text('{}');await until(lambda:proc.poll() is not None);check(mode+'_client_passed',proc.returncode==0);log.close();proc=None
   begin=time.monotonic();owner.shutdown();check(mode+'_clean_bounded_shutdown',time.monotonic()-begin<10 and owner.closed and owner.subscription is None and not owner.server.workers and not owner.server.sockets and owner.server.acceptor is None and not owner.journal.status()['writer_alive'] and not audit.xr_audit_owner_status().busy,{'seconds':time.monotonic()-begin});(case/'fsync_events.json').write_text(json.dumps(control.events,indent=2));owner=None
   if ctx.get_stage() is None:
    r=await ctx.open_stage_async(str(ROOT/'scenes/highway_v4_physics.usda'));check('reopen_after_pending_stage_loss',r[0]);await barrier('reopen');service=editor._ensure_manager();await updates(4);check('recovery_same_editor_replacement',service is simulator.get_existing_study_service()[0])
   elif service.status().state.value in ('running','aborted'):service.reset();await updates(3)
  cfg.clear()
 except Exception:
  code=1;(OUT/'failure.txt').write_text(traceback.format_exc());print(traceback.format_exc())
 finally:
  if control is not None:control.release.set()
  if proc is not None and proc.poll() is None:proc.terminate();proc.wait(5)
  try:
   if owner is not None:owner.shutdown()
   omni.timeline.get_timeline_interface().stop();await updates(3)
   if ctx.get_stage() is not None:await barrier('before_close');await ctx.close_stage_async()
   await updates(5);check('stage_closed_without_save',ctx.get_stage() is None)
  except Exception:code=1;(OUT/'cleanup_failure.txt').write_text(traceback.format_exc())
  (OUT/'quit.json').write_text(json.dumps({'code':code,'time':time.time()}));APP.post_quit(code)
asyncio.ensure_future(run())
