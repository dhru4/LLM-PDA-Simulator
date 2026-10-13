import asyncio,json,os,pathlib,time,traceback,hashlib,subprocess,sys
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from residual_observation import ResidualObservation as Observation
from publication import publish
from phase_guard import PhaseGuard
import omni.kit.app,omni.usd,omni.timeline,omni.ui
ROOT=pathlib.Path('D:/ov/LLM-PDA-Simulator');OUT=pathlib.Path(os.environ['TASK32_QA_OUT']);APP=omni.kit.app.get_app();checks=[];samples=[];archives=[];trial_count=0
def write(n,x):publish(OUT/n,x)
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
async def archive_logs(service,observer):
    logger=service.trial_status()['logger']
    observer.archive(tuple(logger.get(key) for key in ('last_saved_csv','last_saved_events')))

def listener_rows():
    command="@(Get-NetTCPConnection -State Listen -ErrorAction SilentlyContinue | Where-Object {$_.LocalPort -eq 49100} | Select-Object LocalAddress,LocalPort,OwningProcess) | ConvertTo-Json -Compress"
    output=subprocess.check_output(['powershell','-NoProfile','-Command',command],text=True,timeout=10,creationflags=subprocess.CREATE_NO_WINDOW).strip()
    value=json.loads(output) if output else []
    return value if isinstance(value,list) else [value]
def media_snapshot(label):
    import carb.settings
    from llmpda_xr_participant.extension import get_media_status,get_media_diagnostics,get_media_failure_details,get_warning_view_status
    from omni.kit.xr.core import XRSettings
    path=XRSettings.get_singleton().get_setting_location('persistent/system/openxr/runtime')
    return {'label':label,'utc':time.time(),'status':get_media_status(),'diagnostics':get_media_diagnostics(),'failure_details':get_media_failure_details(),'warning_view':get_warning_view_status(),'runtime_path':path,'runtime':carb.settings.get_settings().get(path)}
def gui_shape():
    import carb.settings,carb.dictionary
    from omni.kit.xr.core import XRSettings
    path=XRSettings.get_singleton().get_setting_location(('profile/gui/layers','vr'))
    assert path=='/xr/profile/vr/gui/layers'
    settings=carb.settings.get_settings();dictionary=carb.dictionary.get_dictionary();item=None
    try:
        value=settings.get(path);item=settings.get_settings_dictionary(path)
        result={'value_type':type(value).__name__,'item_present':item is not None,'empty_dictionary_readback':type(value) is dict and not value}
        if item is not None:
            kind=dictionary.get_item_type(item);result.update(item_dictionary=kind==carb.dictionary.ItemType.DICTIONARY,child_count=dictionary.get_item_child_count(item),array_length=dictionary.get_array_length(item),string_array_accessible=dictionary.is_accessible_as_array_of(carb.dictionary.ItemType.STRING,item))
        return result
    finally:item=None
async def run():
    global trial_count
    code=0;owner=None;service=None;trial_begin=None;frames=0;initial_media=None;observer=Observation(OUT,{})
    try:
        await updates(10);em=APP.get_extension_manager();check('ordinary_participant_enabled',em.is_extension_enabled('llmpda.xr.participant'))
        initial_media=media_snapshot('before_scene_open');write('media_before_scene.json',initial_media);write('gui_shape_before_scene.json',gui_shape())
        check('media_waiting_zero_owned_before_scene',initial_media['status']=={'profile_owned':False,'anchor_owned':False,'stopping':False,'failed':False,'setting_count':0,'calibrations':0},initial_media)
        diag=initial_media['diagnostics'];check('media_pre_scene_waiting_diagnostic',diag is not None and diag['phase'] in ('waiting_open','waiting_stage','waiting_root') and diag['failure_phase'] is None and diag['failure_reason'] is None and not diag['scene_admitted'] and not diag['cleanup_failed'],diag)
        context=omni.usd.get_context();opened=await context.open_stage_async(str(ROOT/'scenes/highway_v4_physics.usda'));check('scene_open',opened[0]);await barrier('after_open')
        write('media_after_render_barrier.json',media_snapshot('after_render_barrier'))
        check('approved_stage_opened',context.get_stage_state()==omni.usd.StageState.OPENED and pathlib.Path(context.get_stage().GetRootLayer().realPath).resolve()==(ROOT/'scenes/highway_v4_physics.usda').resolve())
        from llm_pda_simulator.extension import get_existing_study_service
        from llm_pda_simulator.xr_command_audit import xr_audit_owner_status
        from omni.kit.xr.core import XRCore
        service,stage=get_existing_study_service();owner=xr_audit_owner_status().owner
        check('same_editor_service',owner is not None and owner.host.service is service and owner.host.stage is stage and stage is context.get_stage())
        check('empty_no_preseed',service.status().state.value=='empty');check('v4_gateway',owner.host.protocol_version==owner.sessions.protocol_version==owner.server.protocol_version==4)
        from omni.kit.xr.system.openxr import get_available_runtime_services
        types=[entry['type'] for entry in get_available_runtime_services()]
        check('exact_webrtc_factory_registered','cloudxr-webrtc' in types,types)
        readiness=[];bound=time.monotonic()+30
        while True:
            current=media_snapshot('native_admission');listeners=await asyncio.to_thread(listener_rows)
            current['listeners']=listeners;readiness.append(current);write('media_admission_observations.json',readiness)
            status=current['status']
            if status is not None and status['failed']:check('media_native_healthy',False,current)
            healthy=status is not None and status['profile_owned'] and not status['failed'] and not status['stopping'] and status['setting_count']==17
            owned=any(row['OwningProcess']==os.getpid() and row['LocalAddress'] in ('127.0.0.1','0.0.0.0','::','::1') for row in listeners)
            if healthy and current['runtime']=='cloudxr-webrtc' and owned:break
            if time.monotonic()>=bound:break
            await updates(1)
        check('selected_webrtc_runtime',current['runtime_path']=='/xr/system/openxr/runtime' and current['runtime']=='cloudxr-webrtc',current)
        check('media_native_healthy',healthy,current['status'])
        shape=gui_shape();write('gui_shape_admitted.json',shape);check('gui_typed_empty_existing_dictionary',shape['item_present'] and shape['item_dictionary'] and shape['empty_dictionary_readback'] and shape['child_count']==shape['array_length']==0,shape)
        diag=current['diagnostics'];check('media_approved_scene_validated',diag is not None and diag['scene_admitted'] and diag['failure_phase'] is None and diag['failure_reason'] is None and not diag['cleanup_failed'],diag)
        check('actual_signaling_listener_owned',owned,{'pid':os.getpid(),'listeners':listeners,'loopback_only_claimed':False})
        write('native_admission.json',{'passed':True,'utc':time.time(),'pid':os.getpid(),'media':current,'factory_types':types})
        write('native_ready.json',{'pid':os.getpid(),'utc':time.time(),'ready':True,'stage_id':context.get_stage_id(),'kit':APP.get_kit_version(),'public_service_health':True})
        async def boundary(label):
            state=service.status();trial=service.trial_status();current=owner.sessions.current
            row={'label':label,'utc':time.time(),'runtime_state':state.state.value,'event_sequence':state.event_sequence,'closed':state.closed,'preparation':service.preparation_status()['status'],'time_s':trial['time_s'],'events_fired':trial['events_fired'],'hmi':trial['hmi'],'logger_active':trial['logger']['active'],'timeline':omni.timeline.get_timeline_interface().is_playing(),'media':media_snapshot(label),'session_generation':None if current is None else current.generation,'trials':trial_count}
            write('boundary_'+label+'.json',row)
            journal=pathlib.Path(owner.journal.status()['path']);data=await asyncio.to_thread(journal.read_bytes)
            check('journal_bound_'+label,len(data)<=4*1024*1024)
            (OUT/('journal_'+label+'.ndjson')).write_bytes(data)
            return row
        phase=PhaseGuard()
        def guard_state(row):return {k:row[k] for k in ('runtime_state','event_sequence','closed','preparation','time_s','events_fired','hmi','logger_active','timeline','trials')}
        def journal_hash(label):return hashlib.sha256((OUT/('journal_'+label+'_before.ndjson')).read_bytes()).hexdigest()
        action_index=1;seen_actions=set();trial_count=0;was_playing=False
        deadline=time.monotonic()+780;last=0
        while not (OUT/'stop.json').exists() and time.monotonic()<deadline:
            await updates(1);observer.tick();playing=omni.timeline.get_timeline_interface().is_playing()
            if playing:
                if not was_playing:
                    trial_count+=1;phase.check_trial(trial_count);check('trial_phase_limit',True,{'phase':phase.phase,'trials':trial_count})
                if trial_begin is None:trial_begin=time.monotonic();frames=0
                frames+=1;s=service.trial_status()
                if time.monotonic()-trial_begin>120 or frames>3000 or s['time_s']>20:raise AssertionError('native_trial_bound_exceeded')
            else:trial_begin=None;frames=0
            was_playing=playing
            actionpath=OUT/f'action_{action_index}.json'
            if actionpath.exists():
                action=json.loads(actionpath.read_text(encoding='utf-8'));name=action.get('action');label=action.get('label')
                check('action_schema',set(action)=={'action','label'} and name in ('snapshot','fallback_loss','seal_reentry','acceptance','media_loss') and type(label) is str and label in ('connected','ready','completed','complete_exit','reconnected','acceptance','fallback_loss','media_loss','final_connected') and label not in seen_actions)
                seen_actions.add(label)
                before=await boundary(label+'_before')
                check('action_phase_pair', (name=='fallback_loss' and label=='fallback_loss') or (name=='seal_reentry' and label=='completed') or (name=='acceptance' and label=='acceptance') or (name=='media_loss' and label=='media_loss') or (name=='snapshot' and label not in ('fallback_loss','completed','acceptance','media_loss')))
                stopped=not playing and not service.trial_status()['logger']['active']
                journal_rows=[json.loads(line) for line in (OUT/('journal_'+label+'_before.ndjson')).read_text().splitlines()]
                starts=sum(row.get('phase')=='outcome' and row.get('command')=='START' and row.get('accepted') is True for row in journal_rows)
                aborts=sum(row.get('phase')=='outcome' and row.get('command')=='ABORT' and row.get('accepted') is True for row in journal_rows)
                status=before['media']['status'];diag=before['media']['diagnostics']
                healthy=status is not None and status['profile_owned'] and status['anchor_owned'] and not status['failed'] and not status['stopping'] and diag is not None and diag['scene_admitted'] and diag['failure_phase'] is None and not diag['cleanup_failed'] and XRCore.get_singleton().is_xr_enabled() and XRCore.get_singleton().is_xr_display_enabled()
                if name=='fallback_loss':
                    idle=service.trial_status()['state']=='IDLE' and before['time_s']==0 and not before['events_fired'] and before['runtime_state'] in ('empty','armed')
                    phase.fallback(guard_state(before),journal_hash(label),trial_count,stopped,starts,idle,bool(healthy))
                    write('fallback_loss_unlocked.json',{'phase':phase.phase,'utc':time.time(),'complete_reentry_proved':False,'browser_live_view_is_separate_QA_evidence':True})
                elif name=='seal_reentry':
                    phase.seal(guard_state(before),journal_hash(label),trial_count,service.trial_status()['state']=='COMPLETE',stopped,starts,aborts)
                    write('completed_reentry_baseline.json',{'state':phase.baseline,'journal_sha256':phase.journal_sha,'phase':phase.phase,'utc':time.time()})
                    check('completed_reentry_baseline_sealed',True)
                elif name=='acceptance':
                    phase.unlock(guard_state(before),journal_hash(label),trial_count,stopped)
                    check('completed_reentry_unchanged_before_loss',True,{'state':guard_state(before),'journal_sha256':journal_hash(label)})
                    write('acceptance_unlocked.json',{'phase':phase.phase,'utc':time.time(),'browser_pixels_are_separate_QA_evidence':True})
                elif phase.phase=='complete_reentry' and phase.baseline is not None:
                    phase.compare(guard_state(before),journal_hash(label),trial_count,stopped)
                    check('completed_reentry_boundary_unchanged_'+label,True)
                if name=='media_loss':
                    phase.take_loss(guard_state(before),journal_hash(label),trial_count,stopped,bool(healthy))
                    check('loss_only_stopped_healthy_once',True,{'branch':phase.phase})
                    XRCore.get_singleton().request_disable_profile();await updates(3)
                    after=await boundary(label+'_after')
                    check('loss_no_service_or_journal_mutation',guard_state(before)==guard_state(after) and hashlib.sha256((OUT/('journal_'+label+'_after.ndjson')).read_bytes()).hexdigest()==journal_hash(label))
                    bound=time.monotonic()+30
                    while XRCore.get_singleton().is_xr_enabled() and time.monotonic()<bound:await updates(1)
                    check('requested_native_profile_inactive',not XRCore.get_singleton().is_xr_enabled())
                write(f'action_{action_index}_result.json',{'passed':True,'action':name,'label':label,'utc':time.time()});action_index+=1
            if time.monotonic()-last>=.25:
                sample_began=time.perf_counter();last=time.monotonic();s=service.trial_status();window=omni.ui.Workspace.get_window('LLM-PDA Participant Warning');visual=service.visual_presentation()
                row={'utc':time.time(),'runtime_state':service.status().state.value,'event_sequence':service.status().event_sequence,'trial_state':s['state'],'time_s':s['time_s'],'events_fired':s['events_fired'],'automation_active':s['automation_active'],'ego_speed_mps':s['ego_speed_mps'],'hmi':s['hmi'],'warning_visible':window is not None and window.visible,'warning_source_visible':visual['visible'] if type(visual) is dict and type(visual.get('visible')) is bool else None,'logger_active':s['logger']['active'],'xr_enabled':XRCore.get_singleton().is_xr_enabled(),'xr_display':XRCore.get_singleton().is_xr_display_enabled(),'media':media_snapshot('sample')}
                observer.sample(row,sample_began)
                if not s['logger']['active']:await archive_logs(service,observer)
        if not (OUT/'stop.json').exists():raise AssertionError('bounded_browser_wait_expired')
        if phase.phase in ('complete_reentry','loss','fallback_loss') and phase.baseline is not None:
            final=await boundary('complete_reentry_final_before')
            phase.compare(guard_state(final),journal_hash('complete_reentry_final'),trial_count,not final['timeline'] and not final['logger_active'])
            check('complete_reentry_final_boundary_unchanged',True)
        write('phase_final.json',{'phase':phase.phase,'trials':trial_count,'diagnostic_baseline_exists':phase.baseline is not None,'loss_used':phase.loss_used,'complete_reentry_proved':phase.phase=='loss'})
        write('observer_stop.json',{'explicit_stop':True,'utc':time.time()})
    except Exception:
        code=1;write('native_failure.json',{'traceback':traceback.format_exc()});print(traceback.format_exc())
    finally:
        def cleanup_check(n,ok,value=None):
            nonlocal code
            checks.append({'name':n,'passed':bool(ok),'value':value,'utc':time.time()});write('native_checks.json',checks)
            if not ok:code=1
        if observer is not None:
            try:cleanup_check('observer_evidence_quality',await observer.finish())
            except Exception:cleanup_check('observer_evidence_quality',False)
            finally:
                try:observer.persist_failure(write)
                except Exception:code=1
        try:
            if service is not None and omni.timeline.get_timeline_interface().is_playing():
                service.abort();await updates(3);write('cleanup_running_abort.json',{'public_service_abort':True,'reason':'Owned teardown; not browser EXIT evidence'});await archive_logs(service,observer);await observer.finish()
            write('media_before_disable.json',media_snapshot('before_disable'))
            APP.get_extension_manager().set_extension_enabled_immediate('llmpda.xr.participant',False)
            from omni.kit.xr.core import XRCore
            from llm_pda_simulator.xr_command_audit import xr_audit_owner_status
            deadline=time.monotonic()+35
            while XRCore.get_singleton().is_xr_enabled() and time.monotonic()<deadline:await updates(1)
            cleanup_check('xr_inactive',not XRCore.get_singleton().is_xr_enabled())
            if omni.usd.get_context().get_stage() is not None:await barrier('after_disable')
            media_after=media_snapshot('after_disable');write('media_after_disable.json',media_after);write('gui_shape_after_disable.json',gui_shape())
            cleanup_check('media_owner_released',media_after['status'] is None,media_after)
            if initial_media is not None:cleanup_check('owned_runtime_restored',media_after['runtime']==initial_media['runtime'],{'before':initial_media['runtime'],'after':media_after['runtime']})
            if owner is not None:
                cleanup_check('gateway_resources_released',owner.subscription is None and not owner.server.workers and not owner.journal.status()['writer_alive'])
                cleanup_check('claim_released',not xr_audit_owner_status().busy)
                (OUT/'command_journal.ndjson').write_bytes(pathlib.Path(owner.journal.status()['path']).read_bytes())
            omni.timeline.get_timeline_interface().stop();await updates(3)
            if omni.usd.get_context().get_stage() is not None:
                await barrier('before_close');await omni.usd.get_context().close_stage_async();await updates(5)
            cleanup_check('stage_closed',omni.usd.get_context().get_stage() is None)
        except Exception:
            code=1;write('native_cleanup_failure.json',{'traceback':traceback.format_exc()});print(traceback.format_exc())
        finally:
            if observer is not None:
                try:observer.persist_failure(write)
                except Exception:code=1
        write('quit.json',{'code':code,'trials':trial_count,'utc':time.time()});APP.post_quit(code)
asyncio.ensure_future(run())
