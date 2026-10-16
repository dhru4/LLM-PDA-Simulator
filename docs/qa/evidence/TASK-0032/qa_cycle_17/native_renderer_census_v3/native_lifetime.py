"""Root-admitted zero-trial visible renderer HELD->DROPPED investigation only."""
import asyncio,hashlib,json,math,os,time,traceback,uuid
from pathlib import Path
import omni.kit.app,omni.timeline,omni.usd
import omni.ui as ui
import omni.ui.scene as sc
from omni.kit.viewport.utility import get_active_viewport,get_active_viewport_window
from omni.kit.xr.core import XRCore,XRPoseValidityFlags
from omni.kit.xr.system import openxr
from omni.kit.scene_view.xr import XRSceneView,XRPrimPathTransformBasis
from pxr import Usd,UsdGeom
from usdrt import Usd as RtUsd,Sdf as RtSdf
from lifetime import OwnedControl,Budget
from census import census,empty_structural_roots,no_prefetch_binding
OUT=Path(os.environ['TASK32_META_AUDIO_OUT']);ROOT=Path(os.environ['TASK32_META_AUDIO_ROOT'])
APP=omni.kit.app.get_app();STARTED=time.monotonic();checks=[];observations=[]


def save(name,value):
    (OUT/name).write_text(json.dumps(value,indent=2,default=str)+'\n',encoding='utf-8')


def check(name,ok,value=None):
    checks.append({'name':name,'passed':bool(ok),'observed':value,'utc':time.time()});save('native_checks.json',checks)
    if not ok:raise AssertionError(name)


async def update(budget=None):
    if time.monotonic()-STARTED>480:raise TimeoutError('native work bound')
    limit=budget.admit_update() if budget else 10
    await asyncio.wait_for(APP.next_update_async(),min(10,limit))


async def barrier(label,budget=None):
    context=omni.usd.get_context();stage=context.get_stage();viewport=get_active_viewport('')
    check(label+'_context',stage is not None and viewport is not None and viewport.usd_context_name=='')
    # Count all app updates while the public two-render-frame barrier is pending.
    task=asyncio.ensure_future(context.next_frame_async(viewport=viewport,n_frames=2))
    try:
        if budget:
            while not task.done():await update(budget)
            task.result()
        else:await asyncio.wait_for(task,30)
    finally:
        if not task.done():task.cancel()
    check(label+'_same_stage',context.get_stage() is stage)


def native(meta,core):
    device=core.get_input_device('/user/head');flags=device.get_pose_desc().validity_flags if device else None
    return {'enabled':core.is_xr_enabled(),'viewport':core.is_xr_viewport_enabled(),'display':core.is_xr_display_enabled(),'session':openxr.get_session_handle(),'head_flags':flags,'adapter':meta.get_status()}


def ready(value):
    flags=value['head_flags'];bits=XRPoseValidityFlags.ORIENTATION_VALID|XRPoseValidityFlags.POSITION_VALID
    return (value['enabled'] and value['viewport'] and value['display'] and type(value['session']) is int and value['session']>0
        and isinstance(flags,(int,XRPoseValidityFlags)) and not isinstance(flags,bool) and flags>=0 and flags&bits==bits
        and value['adapter']['cleanup_error'] is None and value['adapter']['runtime_error'] is None)


def service_facts(service):
    trial=service.trial_status()
    return {'state':service.status().state.value,'trial_state':trial['state'],'time_s':trial['time_s'],
        'events':trial['events_fired'],'logger_active':trial['logger']['active'],'hmi_history':trial['hmi']['history_count'],
        'source_visual':service.visual_presentation(),'timeline_playing':omni.timeline.get_timeline_interface().is_playing()}


def no_trial(facts):
    return (facts['state']=='empty' and facts['trial_state']=='IDLE' and facts['time_s']==0 and not facts['events']
        and facts['logger_active'] is False and facts['hmi_history']==0 and not facts['timeline_playing']
        and (facts['source_visual'] is None or facts['source_visual']['visible'] is False))


async def run():
    code=0;phase='setup';control=OwnedControl();meta=service=stage=window=None;root_before=None;release_budget=None;stage_id=None
    manager=APP.get_extension_manager();context=omni.usd.get_context();core=XRCore.get_singleton()
    namespace='/LLMPDA_QA_RendererLifetime_'+uuid.uuid4().hex;system_path=namespace
    def snapshot(label,budget=None):
        row={'phase':label,'utc':time.time(),'monotonic':time.monotonic(),'update_ordinal':budget.updates if budget else None,
            'same_stage':context.get_stage() is stage,'captured_stage_id':stage_id,'current_stage_id':context.get_stage_id(),'namespace':namespace,
            'usd':census(lambda p:stage.GetPrimAtPath(p),namespace,system_path),
            'fabric':census(lambda p:RtUsd.Stage.Attach(stage_id).GetPrimAtPath(RtSdf.Path(p),False),namespace,system_path,fabric=True),
            'weak_view_alive':control.alive(),'root_sha256':hashlib.sha256(stage.GetRootLayer().ExportToString().encode()).hexdigest(),
            'service':service_facts(service)}
        observations.append(row);save('lifetime_observations.json',observations);return row
    try:
        for name in ('llmpda.xr.participant','llmpda.xr.gateway','llmpda.xr.streaming'):check('no_competing_'+name,not manager.is_extension_enabled(name))
        check('initial_xr_inactive',not core.is_xr_enabled())
        opened=await asyncio.wait_for(context.open_stage_async(str(ROOT/'scenes/highway_v4_physics.usda')),30);check('scene_open',bool(opened[0]))
        await barrier('after_open')
        from llm_pda_simulator.extension import ensure_existing_study_service,get_existing_study_service
        from llmpda_xr_meta_simulator.extension import get_active_instance
        service,stage=ensure_existing_study_service();stage_id=context.get_stage_id();check('same_editor_service',stage is context.get_stage() and get_existing_study_service()==(service,stage))
        check('initial_service_empty_idle',no_trial(service_facts(service)),service_facts(service))
        meta=get_active_instance();check('public_meta_owner',meta is not None);check('public_view_start',meta.start_viewing() is True)
        deadline=time.monotonic()+30;observed=native(meta,core)
        while not ready(observed) and time.monotonic()<deadline:await update();observed=native(meta,core)
        check('native_ready',ready(observed),observed)
        window=get_active_viewport_window();check('same_context',window is not None and window.viewport_api.usd_context.get_stage() is stage)
        roles={x['role_id']:x['path'] for x in json.loads((ROOT/'scenes/highway_v4_interface.json').read_text())['roles']}
        camera=meta.get_status()['driver_path'];units=UsdGeom.GetStageMetersPerUnit(stage);prim=stage.GetPrimAtPath(camera)
        check('camera_contract',camera==roles['ego.camera'] and prim.IsValid() and prim.IsActive() and prim.IsDefined() and prim.IsA(UsdGeom.Camera)
            and str(prim.GetParent().GetPath())==roles['ego'] and math.isfinite(units) and units>0)
        root_before=stage.GetRootLayer().ExportToString();control.viewport=window.viewport_api;control.frame=window.get_frame(namespace[1:])
        with Usd.EditContext(stage,stage.GetSessionLayer()):
            with control.frame:control.view=XRSceneView(custom_base_path=namespace)
            system_path=control.view.system_path
            check('namespace_contract',type(system_path) is str and (system_path==namespace or system_path.startswith(namespace+'/')))
            with control.view.scene:
                with sc.Transform(basis=XRPrimPathTransformBasis(camera)):
                    with sc.Transform(transform=sc.Matrix44.get_translation_matrix(0,-.10/units,-1/units)):
                        scale=.70/(800*units)
                        with sc.Transform(transform=sc.Matrix44.get_scale_matrix(scale,scale,scale)):
                            control.widget=sc.Widget(800,160,visible=True,update_policy=sc.Widget.UpdatePolicy.ALWAYS)
                            with control.widget.frame:control.label=ui.Label('TAKE OVER NOW',alignment=ui.Alignment.CENTER,word_wrap=True,style={'color':0xff00ffff,'font_size':64})
            control.registered=True;control.viewport.add_scene_view(control.view)
        control.track();await barrier('visible_allocation')
        for _ in range(3):await update()
        # Named native binding prerequisite; public false overloads, no fallback.
        try:
            binding=no_prefetch_binding(lambda p:RtUsd.Stage.Attach(stage_id).GetPrimAtPath(RtSdf.Path(p),False),namespace,system_path)
            check('native_no_prefetch_lookup_binding',True,binding)
            save('native_binding.json',binding)
        except Exception as error:
            save('native_binding_failure.json',{'error_name':type(error).__name__,'fallback_used':False})
            raise
        created=snapshot('VISIBLE_ALLOCATED')
        check('initial_census_complete',created['usd']['complete'] and created['fabric']['complete'],created)
        check('visible_owned_drawable_allocated',any(n['drawable'] for backend in ('usd','fabric') for n in created[backend]['nodes']),created)
        check('root_unchanged_after_allocation',stage.GetRootLayer().ExportToString()==root_before)
        check('no_trial_after_allocation',no_trial(service_facts(service)),service_facts(service))
        phase='paired_release';release_budget=Budget(time.monotonic)
        control.release_once();save('release_operations.json',control.operations)
        # Same camera/session remains active across the sole HELD->DROPPED comparison.
        for _ in range(3):await update(release_budget)
        await barrier('held_release',release_budget);held=snapshot('HELD_AFTER_BARRIER',release_budget)
        check('held_census_complete',held['usd']['complete'] and held['fabric']['complete'],held)
        control.drop()
        for _ in range(3):await update(release_budget)
        await barrier('dropped_release',release_budget);dropped=snapshot('DROPPED_AFTER_BARRIER',release_budget)
        check('dropped_census_complete',dropped['usd']['complete'] and dropped['fabric']['complete'],dropped)
        empty=lambda row:empty_structural_roots(row['usd']) and empty_structural_roots(row['fabric']) and not row['weak_view_alive']
        if not empty(dropped):
            # No repeated census/prefetch: use remaining shared public update budget once.
            while release_budget.remaining()>0.25 and release_budget.updates<300:await update(release_budget)
            dropped=snapshot('DROPPED_FINAL_BOUND',release_budget)
        save('comparison.json',{'held':held,'dropped':dropped,'complete':dropped['usd']['complete'] and dropped['fabric']['complete'],
            'empty_structural_bases_only':empty(dropped),'operations':control.operations,
            'retained_type_counts':{backend:dropped[backend]['type_counts'] for backend in ('usd','fabric')},
            'interpretation':'EMPTY_STRUCTURAL_BASES_ONLY' if empty(dropped) else 'UNKNOWN_RETAINED_OWNED_SUBTREE',
            'scope':'owned base/system subtree only; no-prefetch; no original WarningView private operands or resource-wide claim'})
        check('all_public_release_calls_succeeded',all(x['success'] for x in control.operations),control.operations)
        check('final_dropped_census_complete',dropped['usd']['complete'] and dropped['fabric']['complete'],dropped)
        check('dropped_wrapper_expired',not dropped['weak_view_alive'],dropped)
        check('no_owned_drawable_remains',not any(n['drawable'] for backend in ('usd','fabric') for n in dropped[backend]['nodes']),dropped)
        check('empty_structural_bases_only',empty(dropped),{'type_counts':{backend:dropped[backend]['type_counts'] for backend in ('usd','fabric')},'scope':'sampled owned subtree only; no resource-wide PASS'})
        check('same_service_no_trial',get_existing_study_service()==(service,stage) and no_trial(service_facts(service)),service_facts(service))
        check('root_unchanged_after_release',stage.GetRootLayer().ExportToString()==root_before)
    except Exception:
        code=1;save('failure.json',{'phase':phase,'utc':time.time(),'traceback':traceback.format_exc()})
    finally:
        # Every owned cleanup stage is independent of diagnostic assertions.
        control.release_once();save('release_operations_final.json',control.operations);control.drop()
        try:
            if meta is not None:
                pending=meta.stop_viewing('Task32 zero-trial renderer lifetime diagnostic completed')
                if pending is not None:await asyncio.wait_for(asyncio.shield(pending),35)
                status=meta.get_status();check('meta_stop_completed',not status['viewing'] and not status['stopping'] and not status['owned_profile'] and not status['owned_anchor'] and not status['owned_settings'] and status['cleanup_error'] is None,status)
            check('xr_inactive',not core.is_xr_enabled() and not core.is_xr_display_enabled())
        except Exception:code=1;save('cleanup_meta_stop_failure.json',{'traceback':traceback.format_exc()})
        try:
            if stage is not None:
                await barrier('final_release');final=snapshot('FINAL_BEFORE_STAGE_CLOSE')
                check('cleanup_census_complete',final['usd']['complete'] and final['fabric']['complete'],final)
                check('cleanup_wrapper_expired',not final['weak_view_alive'],final)
                check('final_root_unchanged',root_before is None or stage.GetRootLayer().ExportToString()==root_before)
                check('final_no_trial',no_trial(service_facts(service)),service_facts(service))
        except Exception:code=1;save('cleanup_release_failure.json',{'traceback':traceback.format_exc()})
        try:
            if meta is not None:
                meta.on_shutdown();status=meta.get_status()
                check('live_shutdown_released',status['subscription_count']==0 and status['shutdown'] and status['cleanup_error'] is None,status)
        except Exception:code=1;save('cleanup_live_shutdown_failure.json',{'traceback':traceback.format_exc()})
        try:
            manager.set_extension_enabled_immediate('llmpda.xr.meta_simulator',False)
            await asyncio.wait_for(APP.next_update_async(),10)
            from llmpda_xr_meta_simulator.extension import get_active_instance
            check('managed_disabled',not manager.is_extension_enabled('llmpda.xr.meta_simulator'))
            check('global_owner_absent',get_active_instance() is None)
            check('core_inactive_after_disable',not core.is_xr_enabled() and not core.is_xr_display_enabled())
        except Exception:code=1;save('cleanup_disable_failure.json',{'traceback':traceback.format_exc()})
        try:
            manager.set_extension_enabled_immediate('llm_pda.simulator',False)
            for _ in range(3):await asyncio.wait_for(APP.next_update_async(),10)
            if context.get_stage() is not None:
                await barrier('before_close');await asyncio.wait_for(context.close_stage_async(),30)
            check('stage_closed_unsaved',context.get_stage() is None)
        except Exception:code=1;save('cleanup_stage_failure.json',{'traceback':traceback.format_exc()})
        try:save('quit.json',{'code':code,'utc':time.time(),'trial_count':0,'audio_calls':0,'source_commands':0})
        finally:APP.post_quit(code)


asyncio.ensure_future(run())
