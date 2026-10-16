"""Native bounded public audit-factory faults; no private simulator mutation."""
import asyncio,hashlib,importlib,json,os,pathlib,socket,subprocess,threading,time,traceback,sys
import carb.settings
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
def ownership_observation(label,retained,saved_gateway):
 core=importlib.import_module('llm_pda_simulator.xr_command_audit');current=importlib.import_module('llmpda_xr_gateway.extension');state=core.xr_audit_owner_status()
 simulator=importlib.import_module('llm_pda_simulator.extension');live,stage=simulator.get_existing_study_service()
 observed={'label':label,'current_gateway_module_id':id(current),'saved_gateway_module_id':id(saved_gateway),'gateway_registered':sys.modules.get(current.__name__) is current,'gateway_file':current.__file__,'core_module_id':id(core),'core_registered':sys.modules.get(core.__name__) is core,'core_file':core.__file__,'core_enabled':APP.get_extension_manager().is_extension_enabled('llm_pda.simulator'),'gateway_enabled':APP.get_extension_manager().is_extension_enabled('llmpda.xr.gateway'),'busy':state.busy,'disposition':state.disposition,'claim':state.claim,'marker':state.marker,'settings_marker':carb.settings.get_settings().get(core.XR_AUDIT_OWNERSHIP_KEY),'retained_owner_id':id(retained),'status_owner_id':None if state.owner is None else id(state.owner),'same_retained_owner':state.owner is retained,'retained_closed':retained.closed,'retained_subscription_absent':retained.subscription is None,'retained_workers':len(retained.server.workers) if retained.server else 0,'retained_acceptor_absent':retained.server is None or retained.server.acceptor is None,'retained_sockets':len(retained.server.sockets) if retained.server else 0,'writer_threads':[t.ident for t in threading.enumerate() if t.name=='llmpda-xr-command-audit' and t.is_alive()],'acceptor_threads':[t.ident for t in threading.enumerate() if t.name=='xr-wss-accept' and t.is_alive()],'service_id':None if live is None else id(live),'service_sequence':None if live is None else live.status().event_sequence,'service_closed':None if live is None else live.status().closed,'stage_id':None if stage is None else id(stage),'current_module_active_owner_id':None if current._active is None else id(current._active)}
 target=OUT/'ownership_observations.json';rows=json.loads(target.read_text()) if target.exists() else [];rows.append(observed);target.write_text(json.dumps(rows,indent=2));return observed

def journal_inventory():
 from llm_pda_simulator.paths import DIAGNOSTIC_DIR
 path=DIAGNOSTIC_DIR/'xr_control';return sorted(p.name for p in path.glob('*.ndjson'))

async def prove_quarantine(retained,service,saved_gateway,em,core_reload=False):
 before=ownership_observation('failed_owner_before_enable',retained,saved_gateway);files=journal_inventory();mark=before['marker'];claim=before['claim'];seq=service.status().event_sequence
 check('public_slot_retains_failed_owner',before['busy'] and before['same_retained_owner'],before)
 check('failed_disposition_and_marker_match',before['disposition']=='quarantined' and mark==before['settings_marker'] and mark=='xr-audit-v1:'+claim+':quarantined',{'marker':mark,'claim':claim})
 em.set_extension_enabled_immediate('llmpda.xr.gateway',True);await updates(4)
 after=ownership_observation('actual_managed_gateway_reenabled',retained,saved_gateway)
 check('current_gateway_module_registered',after['gateway_registered'],after['current_gateway_module_id'])
 check('current_slot_owner_unchanged',after['same_retained_owner'],after['status_owner_id'])
 check('claim_marker_disposition_unchanged',after['claim']==claim and after['marker']==mark and after['settings_marker']==mark and after['disposition']=='quarantined',after)
 check('retained_shutdown_resources_stay_released',after['retained_closed'] and after['retained_subscription_absent'] and after['retained_workers']==0 and after['retained_acceptor_absent'] and after['retained_sockets']==0,after)
 check('no_new_writer_or_acceptor_on_managed_reenable',not after['writer_threads'] and not after['acceptor_threads'],{'writers':after['writer_threads'],'acceptors':after['acceptor_threads']})
 check('no_new_journal_on_managed_reenable',journal_inventory()==files,{'before':len(files),'after':len(journal_inventory())})
 check('managed_reenable_no_service_mutation',service.status().event_sequence==seq,{'before':seq,'after':service.status().event_sequence})
 current=importlib.import_module('llmpda_xr_gateway.extension');diagnostic=current.GatewayExtension();diagnostic.on_startup('Task31-independent-public-diagnostic');failure=diagnostic.failure_code;diagnostic.on_shutdown()
 check('separate_public_startup_diagnostic_busy',failure=='busy' and diagnostic.owner is None,{'provenance':'Separate public instance, not the managed IExt instance','failure_code':failure})
 diagnostic_after=ownership_observation('after_separate_diagnostic',retained,saved_gateway)
 check('diagnostic_created_zero_resources',not diagnostic_after['writer_threads'] and not diagnostic_after['acceptor_threads'] and journal_inventory()==files and service.status().event_sequence==seq,diagnostic_after)
 em.set_extension_enabled_immediate('llmpda.xr.gateway',False);await updates(3)
 config_path=pathlib.Path(os.environ['LLMPDA_XR_GATEWAY_CONFIG']);config_bytes=config_path.read_bytes();previous_marker=os.environ.get('LLMPDA_XR_CONTROL_VERSION')
 try:
  legacy=json.loads(config_bytes);legacy['protocol_version']=2;config_path.write_text(json.dumps(legacy));legacy.clear();os.environ.pop('LLMPDA_XR_CONTROL_VERSION',None)
  em.set_extension_enabled_immediate('llmpda.xr.gateway',True);await updates(4)
  legacy_state=ownership_observation('managed_v2_profile_switch_refused',retained,saved_gateway)
  check('quarantine_blocks_legacy_profile_switch',legacy_state['busy'] and legacy_state['settings_marker']==mark and not legacy_state['writer_threads'] and not legacy_state['acceptor_threads'] and journal_inventory()==files and service.status().event_sequence==seq,legacy_state)
 finally:
  em.set_extension_enabled_immediate('llmpda.xr.gateway',False);await updates(3);config_path.write_bytes(config_bytes)
  if previous_marker is None:os.environ.pop('LLMPDA_XR_CONTROL_VERSION',None)
  else:os.environ['LLMPDA_XR_CONTROL_VERSION']=previous_marker
 if core_reload:
  core_before=importlib.import_module('llm_pda_simulator.xr_command_audit');em.set_extension_enabled_immediate('llm_pda.simulator',False);await updates(3)
  check('public_core_dependency_disabled',not em.is_extension_enabled('llm_pda.simulator'))
  check('marker_survives_core_disable',carb.settings.get_settings().get(core_before.XR_AUDIT_OWNERSHIP_KEY)==mark)
  check('old_service_closed_by_public_core_lifecycle',service.status().closed)
  em.set_extension_enabled_immediate('llm_pda.simulator',True);await updates(5)
  em.set_extension_enabled_immediate('llmpda.xr.gateway',True);await updates(4)
  replaced=ownership_observation('after_public_core_and_gateway_reenable',retained,saved_gateway)
  check('marker_survives_core_reenable',replaced['settings_marker']==mark and replaced['marker']==mark,replaced)
  check('current_registry_fails_closed',replaced['busy'] and replaced['disposition'] in ('orphaned','quarantined'),replaced)
  check('core_reload_created_zero_gateway_resources',not replaced['writer_threads'] and not replaced['acceptor_threads'] and journal_inventory()==files,replaced)
  new_gateway=importlib.import_module('llmpda_xr_gateway.extension');diagnostic=new_gateway.GatewayExtension();diagnostic.on_startup('Task31-orphan-diagnostic');failure=diagnostic.failure_code;diagnostic.on_shutdown();check('orphan_public_startup_diagnostic_busy',failure=='busy' and diagnostic.owner is None,{'failure_code':failure,'provenance':'Separate public instance'})
  em.set_extension_enabled_immediate('llmpda.xr.gateway',False);await updates(3)

async def run():
 global owner,service,guard
 code=0;proc=None;fault=FsyncFault();gateway=None;seq=None;intent_proved=False;em=APP.get_extension_manager()
 try:
  await updates(10);ctx=omni.usd.get_context();opened=await ctx.open_stage_async(str(ROOT/'scenes/highway_v4_physics.usda'));check('scene_open',opened[0]);await barrier('after_open')
  from llm_pda_simulator import extension as simulator
  from llm_pda_simulator.xr_command_audit import CommandAudit
  gateway=importlib.import_module('llmpda_xr_gateway.extension');editor=simulator._published_owner()._scenario_editor;service=editor._ensure_manager();await updates(4)
  original=gateway._active
  initial_core=importlib.import_module('llm_pda_simulator.xr_command_audit');initial=initial_core.xr_audit_owner_status()
  check('fresh_application_claim_active',initial.busy and initial.disposition=='active' and initial.owner is original and initial.marker=='xr-audit-v1:'+initial.claim+':active',{'claim':initial.claim,'marker':initial.marker,'owner_id':id(initial.owner)})
  em.set_extension_enabled_immediate('llmpda.xr.gateway',False);await updates(3)
  free=initial_core.xr_audit_owner_status();check('clean_ordinary_owner_releases_marker',not free.busy and free.marker is None and free.owner is None)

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
  await prove_quarantine(owner,service,gateway,em,core_reload=True)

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
