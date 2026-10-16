import asyncio,json,os,pathlib,time,traceback,hashlib
import omni.kit.app,omni.usd,omni.timeline,omni.ui
ROOT=pathlib.Path('D:/ov/LLM-PDA-Simulator');OUT=pathlib.Path(os.environ['TASK32_QA_OUT']);APP=omni.kit.app.get_app();checks=[];samples=[];archives=[]
def write(n,x):(OUT/n).write_text(json.dumps(x,indent=2,default=str))
def check(n,ok,value=None):
    checks.append({'name':n,'passed':bool(ok),'value':value,'utc':time.time()});write('native_checks.json',checks);assert ok,(n,value)
async def updates(n):
    for _ in range(n):await APP.next_update_async()
async def barrier(label):
    from omni.kit.viewport.utility import get_active_viewport
    context=omni.usd.get_context();stage=context.get_stage();viewport=get_active_viewport('')
    check(label+'_viewport',viewport is not None and viewport.usd_context_name=='')
    await asyncio.wait_for(context.next_frame_async(viewport=viewport,n_frames=2),30)
    check(label+'_frames',context.get_stage() is stage)
def archive_logs(service):
    logger=service.trial_status()['logger']
    for key in ('last_saved_csv','last_saved_events'):
        if not logger.get(key):continue
        p=pathlib.Path(logger[key]);h=hashlib.sha256(p.read_bytes()).hexdigest()
        if any(x['original']==str(p) for x in archives):
            assert next(x for x in archives if x['original']==str(p))['sha256']==h;continue
        dest=OUT/('scientific_'+str(len(archives))+'_'+p.name);dest.write_bytes(p.read_bytes());archives.append({'original':str(p),'copy':dest.name,'sha256':h});write('scientific_logs.json',archives)
async def run():
    code=0;owner=None;service=None;trial_begin=None;frames=0
    try:
        await updates(10);em=APP.get_extension_manager();check('ordinary_participant_enabled',em.is_extension_enabled('llmpda.xr.participant'))
        context=omni.usd.get_context();opened=await context.open_stage_async(str(ROOT/'scenes/highway_v4_physics.usda'));check('scene_open',opened[0]);await barrier('after_open')
        from llm_pda_simulator.extension import get_existing_study_service
        from llm_pda_simulator.xr_command_audit import xr_audit_owner_status
        from omni.kit.xr.core import XRCore
        service,stage=get_existing_study_service();owner=xr_audit_owner_status().owner
        check('same_editor_service',owner is not None and owner.host.service is service and owner.host.stage is stage and stage is context.get_stage())
        check('empty_no_preseed',service.status().state.value=='empty');check('v4_gateway',owner.host.protocol_version==owner.sessions.protocol_version==owner.server.protocol_version==4)
        write('native_ready.json',{'pid':os.getpid(),'utc':time.time(),'ready':True,'stage_id':context.get_stage_id(),'kit':APP.get_kit_version(),'public_service_health':True})
        deadline=time.monotonic()+780;last=0
        while not (OUT/'stop.json').exists() and time.monotonic()<deadline:
            await updates(1);playing=omni.timeline.get_timeline_interface().is_playing()
            if playing:
                if trial_begin is None:trial_begin=time.monotonic();frames=0
                frames+=1;s=service.trial_status()
                if time.monotonic()-trial_begin>120 or frames>3000 or s['time_s']>20:raise AssertionError('native_trial_bound_exceeded')
            else:trial_begin=None;frames=0
            if time.monotonic()-last>=.25:
                last=time.monotonic();s=service.trial_status();window=omni.ui.Workspace.get_window('LLM-PDA Participant Warning')
                row={'utc':time.time(),'runtime_state':service.status().state.value,'event_sequence':service.status().event_sequence,'trial_state':s['state'],'time_s':s['time_s'],'events_fired':s['events_fired'],'automation_active':s['automation_active'],'ego_speed_mps':s['ego_speed_mps'],'hmi':s['hmi'],'warning_visible':window is not None and window.visible,'logger_active':s['logger']['active'],'xr_enabled':XRCore.get_singleton().is_xr_enabled(),'xr_display':XRCore.get_singleton().is_xr_display_enabled()}
                samples.append(row);write('native_samples.json',samples);write('native_current.json',row)
                if not s['logger']['active']:archive_logs(service)
        if not (OUT/'stop.json').exists():raise AssertionError('bounded_browser_wait_expired')
        write('observer_stop.json',{'explicit_stop':True,'utc':time.time()})
    except Exception:
        code=1;write('native_failure.json',{'traceback':traceback.format_exc()});print(traceback.format_exc())
    finally:
        try:
            if service is not None and omni.timeline.get_timeline_interface().is_playing():
                service.abort();await updates(3);write('cleanup_running_abort.json',{'public_service_abort':True,'reason':'Owned teardown; not browser EXIT evidence'});archive_logs(service)
            APP.get_extension_manager().set_extension_enabled_immediate('llmpda.xr.participant',False)
            from omni.kit.xr.core import XRCore
            from llm_pda_simulator.xr_command_audit import xr_audit_owner_status
            deadline=time.monotonic()+35
            while XRCore.get_singleton().is_xr_enabled() and time.monotonic()<deadline:await updates(1)
            check('xr_inactive',not XRCore.get_singleton().is_xr_enabled());await barrier('after_disable')
            if owner is not None:
                check('gateway_resources_released',owner.subscription is None and not owner.server.workers and not owner.journal.status()['writer_alive'])
                check('claim_released',not xr_audit_owner_status().busy)
                (OUT/'command_journal.ndjson').write_bytes(pathlib.Path(owner.journal.status()['path']).read_bytes())
            omni.timeline.get_timeline_interface().stop();await updates(3);await barrier('before_close');await omni.usd.get_context().close_stage_async();await updates(5);check('stage_closed',omni.usd.get_context().get_stage() is None)
        except Exception:
            code=1;write('native_cleanup_failure.json',{'traceback':traceback.format_exc()});print(traceback.format_exc())
        write('quit.json',{'code':code,'utc':time.time()});APP.post_quit(code)
asyncio.ensure_future(run())
