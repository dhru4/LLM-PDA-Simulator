"""N2B direct public QA owner: one PREPARE audit fault, no scientific trial."""
import asyncio,hashlib,importlib,json,os,pathlib,subprocess,sys,threading,time,traceback
import carb.settings,omni.kit.app,omni.usd,omni.timeline
HERE=pathlib.Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
from publication import publish
from app_identity import is_expected_desktop_app
from fault_gate import FsyncFault
ROOT=pathlib.Path(os.environ['TASK32_RESIDUAL_ROOT']);OUT=pathlib.Path(os.environ['TASK32_RESIDUAL_OUT']);MODE=os.environ['TASK32_AUDIT_MODE'];APP=omni.kit.app.get_app()
checks=[];owner=None;service=None;process=None;cleaning=False;started=time.monotonic();fault=FsyncFault(MODE);baseline=None;latched=None;replacement=None;intent_observed=False
def save(n,v):publish(OUT/n,v)
def check(n,ok,v=None):
 checks.append({'name':n,'passed':bool(ok),'observed':v,'utc':time.time()});save('native_checks.json',checks)
 if not ok:raise AssertionError(n)
async def updates(n=1):
 for _ in range(n):
  if not cleaning and time.monotonic()-started>240:raise TimeoutError('work_240s')
  await asyncio.wait_for(APP.next_update_async(),10)
async def barrier(label):
 from omni.kit.viewport.utility import get_active_viewport
 ctx=omni.usd.get_context();stage=ctx.get_stage();viewport=get_active_viewport('');check(label+'_context',stage is not None and viewport is not None and viewport.usd_context_name=='')
 await asyncio.wait_for(ctx.next_frame_async(viewport=viewport,n_frames=2),30);check(label+'_same_stage',ctx.get_stage() is stage)
def core():return importlib.import_module('llm_pda_simulator.xr_command_audit')
def snapshot():
 state=service.status();trial=service.trial_status();prep=service.preparation_status();artifact=service.prepared_warning()
 return {'state':state.state.value,'closed':state.closed,'sequence':state.event_sequence,'preparation':prep['status'],'artifact':None if artifact is None else {'generation':artifact.generation,'plan_digest':artifact.plan_digest,'inputs_digest':artifact.inputs_digest},'time_s':trial['time_s'],'events':trial['events_fired'],'logger_active':trial['logger']['active'],'hmi_history':trial['hmi']['history_count'],'timeline':omni.timeline.get_timeline_interface().is_playing()}
def no_trial(label):
 value=snapshot();check(label,value['time_s']==0 and not value['events'] and not value['logger_active'] and value['hmi_history']==0 and not value['timeline'],value)
def resources():
 return {'closed':owner.closed,'subscription_absent':owner.subscription is None,'workers':len(owner.server.workers),'sockets':len(owner.server.sockets),'acceptor_absent':owner.server.acceptor is None,'writer_alive':owner.journal.status()['writer_alive']}
def threads():return {'writers':sum(t.name=='llmpda-xr-command-audit' and t.is_alive() for t in threading.enumerate()),'acceptors':sum(t.name=='xr-wss-accept' and t.is_alive() for t in threading.enumerate())}
def journal_inventory():
 from llm_pda_simulator.paths import DIAGNOSTIC_DIR
 return sorted(p.name for p in (DIAGNOSTIC_DIR/'xr_control').glob('*.ndjson'))
def observation(label):
 c=core();state=c.xr_audit_owner_status();gateway=sys.modules.get('llmpda_xr_gateway.extension');manager=APP.get_extension_manager()
 value={'label':label,'core_module_id':id(c),'gateway_module_id':None if gateway is None else id(gateway),'core_registered':sys.modules.get(c.__name__) is c,'gateway_registered':gateway is not None,'core_enabled':manager.is_extension_enabled('llm_pda.simulator'),'gateway_enabled':manager.is_extension_enabled('llmpda.xr.gateway'),'busy':state.busy,'disposition':state.disposition,'claim':state.claim,'marker':state.marker,'settings_marker':carb.settings.get_settings().get(c.XR_AUDIT_OWNERSHIP_KEY),'same_direct_QA_owner':state.owner is owner,'resources':resources(),'threads':threads()}
 p=OUT/'ownership_observations.json';rows=json.loads(p.read_text()) if p.exists() else [];rows.append(value);save(p.name,rows);return value
async def quarantine(manager):
 before=observation('direct_QA_owner_quarantined');mark=before['marker'];files=journal_inventory();sequence=service.status().event_sequence
 check('quarantine_retained',before['busy'] and before['disposition']=='quarantined' and before['same_direct_QA_owner'] and mark==before['settings_marker'])
 manager.set_extension_enabled_immediate('llmpda.xr.gateway',True);await updates(4);after=observation('actual_managed_reenable')
 check('managed_reenable_no_replacement',after['busy'] and after['same_direct_QA_owner'] and after['marker']==mark and after['settings_marker']==mark and after['threads']=={'writers':0,'acceptors':0} and journal_inventory()==files and service.status().event_sequence==sequence,after)
 # Enabled flags are observed, not assumed false when startup safely refuses.
 manager.set_extension_enabled_immediate('llmpda.xr.gateway',False);await updates(3);old_core=core()
 manager.set_extension_enabled_immediate('llm_pda.simulator',False);await updates(3);check('core_public_disable',not manager.is_extension_enabled('llm_pda.simulator') and service.status().closed)
 check('marker_survives_disable',carb.settings.get_settings().get(old_core.XR_AUDIT_OWNERSHIP_KEY)==mark)
 manager.set_extension_enabled_immediate('llm_pda.simulator',True);await updates(5);manager.set_extension_enabled_immediate('llmpda.xr.gateway',True);await updates(4);after=observation('actual_core_and_gateway_reenable')
 check('core_module_replaced',core() is not old_core,{'old':id(old_core),'new':id(core())})
 check('orphan_quarantine_blocks_resources',after['busy'] and after['disposition'] in ('orphaned','quarantined') and after['marker']==mark and after['settings_marker']==mark and after['threads']=={'writers':0,'acceptors':0} and journal_inventory()==files,after)
 # Optional failure_code comes from an explicitly separate public instance.
 g=importlib.import_module('llmpda_xr_gateway.extension');diagnostic=g.GatewayExtension();diagnostic.on_startup('Task32-QA-separate-public-diagnostic');seen=diagnostic.failure_code;diagnostic.on_shutdown();check('separate_public_diagnostic_busy',seen=='busy' and diagnostic.owner is None,{'provenance':'separate public instance, not managed IExt','code':seen});check('diagnostic_no_new_resources',threads()=={'writers':0,'acceptors':0} and journal_inventory()==files)
 manager.set_extension_enabled_immediate('llmpda.xr.gateway',False);await updates(3)
async def run():
 global cleaning,owner,service,process,baseline,latched,replacement,intent_observed
 code=0;ctx=omni.usd.get_context();manager=APP.get_extension_manager();config_path=pathlib.Path(os.environ['LLMPDA_XR_GATEWAY_CONFIG']);original=config_path.read_bytes();marker=os.environ.get('LLMPDA_XR_CONTROL_VERSION');disk=hashlib.sha256((ROOT/'scenes/highway_v4_physics.usda').read_bytes()).hexdigest();g=None
 try:
  await updates(5);check('desktop_app',is_expected_desktop_app(APP.get_app_filename()),APP.get_app_filename())
  for name in ('llmpda.xr.participant','llmpda.xr.meta_simulator','llmpda.xr.streaming'):check('disabled_'+name,not manager.is_extension_enabled(name))
  result=await asyncio.wait_for(ctx.open_stage_async(str(ROOT/'scenes/highway_v4_physics.usda')),30);check('scene_open',result[0]);await barrier('open')
  simulator=importlib.import_module('llm_pda_simulator.extension');service,stage=simulator.ensure_existing_study_service();await updates(3);initial=core().xr_audit_owner_status().owner;check('ordinary_same_service',initial is not None and initial.host.service is service)
  g=importlib.import_module('llmpda_xr_gateway.extension');manager.set_extension_enabled_immediate('llmpda.xr.gateway',False);await updates(3);check('ordinary_owner_released',initial.closed and initial.subscription is None and not initial.server.workers and not initial.server.sockets and initial.server.acceptor is None and not initial.journal.status()['writer_alive'] and not core().xr_audit_owner_status().busy)
  cfg=g.load_config(str(config_path),expected_version=4);stream=APP.get_post_update_event_stream()
  def audit_factory(*,schema):
   check('schema_v2_injected',schema=='llmpda_xr_command_audit_v2');return core().CommandAudit.for_tests(OUT/'fault_journal',schema=schema,fsync=fault)
  owner=g.GatewayOwner(cfg,simulator.get_existing_study_service,lambda callback:stream.create_subscription_to_pop(callback,name='Task32 independent direct QA audit owner'),audit_factory=audit_factory);cfg.clear();await updates(5)
  check('direct_public_QA_owner_same_service',owner.host.service is service and owner.host.stage is stage and core().xr_audit_owner_status().owner is owner);no_trial('initial_zero_trial')
  with (OUT/'client.log').open('xb') as log:
   process=subprocess.Popen([os.environ['TASK32_NODE'],str(HERE/'client.mjs')],env=os.environ.copy(),stdout=log,stderr=subprocess.STDOUT);save('client_ownership.json',{'pid':process.pid,'parent_pid':os.getpid(),'direct_owned_child':True});deadline=time.monotonic()+150;index=1
   while process.poll() is None and time.monotonic()<deadline:
    if fault.entered.is_set() and not intent_observed:
     check('before_intent_durable_no_preparation',baseline is not None and snapshot()==baseline,snapshot());intent_observed=True;fault.release.set()
    actionpath=OUT/f'action_{index}.json'
    if actionpath.exists():
     try:
      action=json.loads(actionpath.read_text())['action'];reply={}
      if action=='selected':
       baseline=snapshot();check('selected_unprepared',owner.host.selected is not None and owner.host.selected.id=='control' and baseline['artifact'] is None and baseline['preparation'] not in ('PREPARING','PREPARED'));save('before_fault.json',baseline)
      elif action=='fault_truth':
       await updates(4);current=snapshot()
       if MODE=='pre':check('prewrite_zero_preparation',current==baseline,current)
       else:check('postwrite_actual_preparation',current['preparation'] in ('PREPARING','PREPARED') and (current['preparation']=='PREPARING' or current['artifact'] is not None),current)
       check('fatal_latch',owner.host.audit_failed and owner.dispatcher.lifecycle.failed and not owner.host.audit_ready);check('one_admitted_prepare',owner.journal.status()['attempts']==1);no_trial('fault_zero_trial')
       # Fixed local provider normally settles synchronously; if asynchronous use bounded observation only.
       end=time.monotonic()+10
       while snapshot()['preparation']=='PREPARING' and time.monotonic()<end:await updates()
       latched=snapshot();save('fault_truth.json',latched);reply={'mode':MODE,'preparation':latched['preparation']}
      elif action=='latch_unchanged':
       await updates(4);check('post_latch_no_extra_mutation',snapshot()==latched and owner.host.audit_failed,snapshot())
      elif action=='stage_replace':
       await barrier('before_replace');old=service;await asyncio.wait_for(ctx.close_stage_async(),30);await updates(4);check('latch_no_stage',old.status().closed and owner.host.audit_failed and owner.dispatcher.lifecycle.failed)
       result=await asyncio.wait_for(ctx.open_stage_async(str(ROOT/'scenes/highway_v4_physics.usda')),30);check('reopen',result[0]);await barrier('reopen');service,stage=simulator.ensure_existing_study_service();await updates(5);replacement=snapshot()
       check('latch_new_editor_service',service is not old and owner.host.service is service and simulator.get_existing_study_service()==(service,stage) and owner.host.audit_failed);no_trial('replacement_zero_trial')
      elif action=='replacement_unchanged':
       await updates(4);check('replacement_zero_mutation',snapshot()==replacement and owner.host.audit_failed and owner.host.selected is None,snapshot())
      else:raise AssertionError('unknown_action')
      save(f'action_{index}_result.json',{'pass':True,'result':reply})
     except Exception:save(f'action_{index}_result.json',{'pass':False,'error':traceback.format_exc()});raise
     index+=1
    await updates()
   check('client_completed',process.poll()==0,process.poll());check('intent_observed_within_bound',intent_observed and not fault.timed_out)
  received=owner.dispatcher.lifecycle.failed_records;check('one_failed_record',len(received)==1);work=received[0];save('failed_receipt.json',{'receipt':work.receipt,'server_receive_monotonic_ns':work.clocks.monotonic_ns,'server_receive_utc_ns':work.clocks.utc_ns,'phase':work.phase})
  first=next(x for x in fault.events if x.get('call')==2);check('receive_precedes_intent_writer',int(work.clocks.monotonic_ns)<=int(first['monotonic_ns']) and int(work.clocks.utc_ns)<=int(first['utc_ns']))
  begin=time.monotonic();failure=None
  try:owner.shutdown()
  except g.ProtocolError as exc:failure=exc.code
  check('failed_shutdown_truth',failure=='busy' and time.monotonic()-begin<10,{'failure':failure,'elapsed_s':time.monotonic()-begin});released=resources();check('failed_owner_resources_released',released=={'closed':True,'subscription_absent':True,'workers':0,'sockets':0,'acceptor_absent':True,'writer_alive':False},released)
  observation('after_failed_shutdown')
  if MODE=='post':await quarantine(manager)
  else:check('pre_quarantine_retained',core().xr_audit_owner_status().busy and core().xr_audit_owner_status().disposition=='quarantined')
 except Exception:code=1;save('failure.json',{'traceback':traceback.format_exc(),'utc':time.time()})
 finally:
  cleaning=True;fault.release.set();save('fault_io_events.json',{'mode':MODE,'events':fault.events,'gate_timed_out':fault.timed_out})
  if process is not None and process.poll() is None:process.terminate();process.wait(5)
  try:
   manager.set_extension_enabled_immediate('llmpda.xr.gateway',False);await updates(3)
   if owner is not None:
    try:owner.shutdown()
    except Exception:pass
    released=resources();check('cleanup_owned_resources_released',released=={'closed':True,'subscription_absent':True,'workers':0,'sockets':0,'acceptor_absent':True,'writer_alive':False},released);save('final_ownership.json',observation('final_process_quarantine'))
   check('cleanup_no_writer_acceptor',threads()=={'writers':0,'acceptors':0},threads())
  except Exception:code=1;save('owner_cleanup_failure.json',{'traceback':traceback.format_exc()})
  try:
   config_path.write_bytes(original)
   if marker is None:os.environ.pop('LLMPDA_XR_CONTROL_VERSION',None)
   else:os.environ['LLMPDA_XR_CONTROL_VERSION']=marker
   check('config_marker_restored',config_path.read_bytes()==original and os.environ.get('LLMPDA_XR_CONTROL_VERSION')==marker)
   omni.timeline.get_timeline_interface().stop();await updates(3)
   if ctx.get_stage() is not None:await barrier('cleanup');await asyncio.wait_for(ctx.close_stage_async(),30)
   check('stage_closed_unsaved',ctx.get_stage() is None);check('source_usd_exact',hashlib.sha256((ROOT/'scenes/highway_v4_physics.usda').read_bytes()).hexdigest()==disk)
  except Exception:code=1;save('stage_cleanup_failure.json',{'traceback':traceback.format_exc()})
  save('quit.json',{'code':code,'trial_count':0,'mode':MODE,'utc':time.time()});APP.post_quit(code)
asyncio.ensure_future(run())
