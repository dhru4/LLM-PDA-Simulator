"""Bounded public native Task3 smoke. No source authoring or vendor control."""
import asyncio
import copy
from datetime import datetime, timezone
import difflib
import hashlib
import json
import math
import os
from pathlib import Path
import sys
import time
import traceback
import carb
import carb.eventdispatcher
import carb.settings
import omni.kit.app
import omni.timeline
import omni.usd
from pxr import UsdGeom

ROOT=Path('D:/ov/LLM-PDA-Simulator')
sys.path.insert(0,str(ROOT))
from tools import usd_source_fingerprint as fingerprint
sys.path.insert(0,str(Path(__file__).resolve().parent))
import collector
OUT=Path(carb.settings.get_settings().get('/llmpdaTask3Qa/out'))
RUN=OUT.name
STATE={'run_id':RUN,'status':'RUNNING','checks':[],'samples':[],'exceptions':[],'capture_requests':[]}
OBSERVERS=[]
APP=omni.kit.app.get_app()
SETTINGS=carb.settings.get_settings()

def utc(): return datetime.now(timezone.utc).isoformat()
def plain(v):
    if v is None or isinstance(v,(str,bool,int,float)): return v
    if isinstance(v,dict): return {str(k):plain(x) for k,x in v.items()}
    if isinstance(v,(tuple,list)): return [plain(x) for x in v]
    try: return [plain(x) for x in v]
    except TypeError: return str(v)
def write(name,value):
    target=OUT/name
    temp=target.with_suffix(target.suffix+'.tmp')
    temp.write_text(json.dumps(plain(value),indent=2),encoding='utf-8')
    # Windows readers may briefly deny atomic replacement. Retry only this
    # evidence-write operation, never a native operation or an assertion.
    for attempt in range(20):
        try:
            temp.replace(target)
            break
        except PermissionError:
            if attempt == 19:
                raise
            time.sleep(0.01)
def save(): write('native_evidence.json',STATE)
def check(name,value,observed=None):
    STATE['checks'].append({'name':name,'passed':bool(value),'observed':plain(observed),'utc':utc()})
    save()
    if not value: raise AssertionError(name)
def lifecycle():
    dispatcher=carb.eventdispatcher.get_eventdispatcher()
    def post(event):
        STATE['post_quit']={'utc':utc(),'observed':True};save()
        carb.log_info(f'LLMPDA_TASK3_QA POST_QUIT run_id={RUN}')
    def pre(event):
        count=len(OBSERVERS)
        OBSERVERS.clear()
        STATE['qa_release']={'before':count,'after':len(OBSERVERS),'utc':utc()};save()
        carb.log_info(f'LLMPDA_TASK3_QA PRE_SHUTDOWN run_id={RUN}')
    OBSERVERS.extend([dispatcher.observe_event(event_name=omni.kit.app.GLOBAL_EVENT_POST_QUIT,on_event=post),dispatcher.observe_event(event_name=omni.kit.app.GLOBAL_EVENT_PRE_SHUTDOWN,on_event=pre)])

def source(stage,label):
    texts={}
    for layer in stage.GetLayerStack():
        if layer.realPath and not layer.anonymous:
            texts[str(Path(layer.realPath).resolve())]=layer.ExportToString()
    facts={'label':label,'utc':utc(),'source_serializations':{p:hashlib.sha256(t.encode()).hexdigest() for p,t in texts.items()},'edit_target':stage.GetEditTarget().GetLayer().identifier,'root':stage.GetRootLayer().identifier,'authored_transforms':{p:str(UsdGeom.Xformable(stage.GetPrimAtPath(p)).GetLocalTransformation()) for p in ['/World/WizardVehicle1/Vehicle','/World/WizardVehicle1/Vehicle/DriverCamera']},'timeline_playing':omni.timeline.get_timeline_interface().is_playing()}
    return facts,texts
def same_source(before,current,before_texts,current_texts):
    keys=('source_serializations','edit_target','root','authored_transforms','timeline_playing')
    same=all(before[k]==current[k] for k in keys) and current['timeline_playing'] is False
    if not same:
        write('source_failure.json',{'before':before,'current':current,'before_texts':before_texts,'current_texts':current_texts})
        diffs=[]
        for p in sorted(set(before_texts)|set(current_texts)):
            diffs.extend(difflib.unified_diff(before_texts.get(p,'').splitlines(True),current_texts.get(p,'').splitlines(True),fromfile='before/'+p,tofile=current['label']+'/'+p))
        (OUT/'source_failure.diff').write_text(''.join(diffs),encoding='utf-8')
    check('source_immutable_'+current['label'],same,current)

def native(owner,core,xrs,openxr):
    head=core.get_input_device('/user/head')
    pose=None
    if head is not None:
        desc=head.get_pose_desc()
        matrix=plain(desc.pose_matrix)
        pose={'validity_flags':int(desc.validity_flags),'matrix':matrix,'kind':'public ordinary potentially filtered device pose, no world/gaze attribution'}
        if not all(math.isfinite(float(x)) for row in matrix for x in row): raise ValueError('Nonfinite public head matrix')
    keys=['system/display','matteObject/overrideStage','alphaBlend/overrideStage','alphaBlend/translucencyAsOpacityOverride','disableDisplayOutput']
    status=['status/message','status/error','status/renderResolution','status/outputResolution','status/fps']
    return {'utc':utc(),'xr_enabled':core.is_xr_enabled(),'display_enabled':core.is_xr_display_enabled(),'viewport_enabled':core.is_xr_viewport_enabled(),'profile':core.get_current_profile_name(),'view_config':str(core.get_current_view_config()),'blend_mode':str(core.get_current_blend_mode()),'session_handle':int(openxr.get_session_handle()),'head':pose,'adapter':owner.get_status(),'resolved_vr':{k:{'value':plain(xrs.get_setting(('profile/persistent/'+k,'vr'))),'type':type(xrs.get_setting(('profile/persistent/'+k,'vr'))).__name__} for k in keys},'resolved_runtime':xrs.get_setting('persistent/system/openxr/runtime'),'status':{k:plain(xrs.get_setting(k)) for k in status},'runtime_env':os.environ.get('XR_RUNTIME_JSON'),'hub_env':os.environ.get('OMNICLIENT_HUB_MODE')}

async def updates(n):
    for _ in range(n): await APP.next_update_async()

async def run():
    owner=None;stage=None;before=None;before_texts=None;closure=None;original={}
    exit_code=0
    lifecycle();save()
    carb.log_info(f'LLMPDA_TASK3_QA RUN_START run_id={RUN}')
    try:
        await updates(15)
        import llmpda_xr_meta_simulator.extension as candidate
        from omni.kit.xr.core import XRCore,XRSettings
        from omni.kit.xr.system import openxr
        core=XRCore.get_singleton();xrs=XRSettings.get_singleton()
        owner=candidate.get_active_instance()
        manager=APP.get_extension_manager()
        check('candidate_exact_source',manager.get_enabled_extension_id('llmpda.xr.meta_simulator')=='llmpda.xr.meta_simulator-0.1.0',manager.get_enabled_extension_id('llmpda.xr.meta_simulator'))
        check('three_idle_candidate_callbacks',owner is not None and owner.get_status()['subscription_count']==3 and owner.get_status()['viewing'] is False,owner.get_status() if owner else None)
        check('protected_task2_not_enabled',not manager.get_enabled_extension_id('llmpda.xr.streaming'),manager.get_enabled_extension_id('llmpda.xr.streaming'))
        check('native_inactive_before',core.is_xr_enabled() is False,core.is_xr_enabled())
        STATE['protected_runtime_settings']={p:{'value':plain(SETTINGS.get(p)),'type':type(SETTINGS.get(p)).__name__} for p in ('/rtx/ecoMode/enabled','/app/renderer/skipWhileMinimized','/app/window/minimized')}
        check('protected_eco_mode_true',SETTINGS.get('/rtx/ecoMode/enabled') is True,STATE['protected_runtime_settings'])
        timeline=omni.timeline.get_timeline_interface()
        timeline.stop();await updates(3)
        context=omni.usd.get_context()
        result=await context.open_stage_async(str(ROOT/'scenes/highway_v4_physics.usda'))
        check('source_stage_open',result[0] is True,result)
        await updates(15)
        stage=context.get_stage()
        closure=fingerprint.freeze(ROOT/'scenes/highway_v4_physics.usda',ROOT/'scenes/highway_v4_interface.json')
        write('source_closure_before.json',closure)
        loaded=fingerprint.inspect_loaded_stage(closure,stage)
        write('loaded_source_before.json',loaded)
        before,before_texts=source(stage,'just_before_activation')
        write('canonical_source_before.json',{'facts':before,'texts':before_texts})
        check('paused_source_before',before['timeline_playing'] is False,before)
        before_settings=collector.snapshot(xrs,SETTINGS,'before')
        STATE['resolution_snapshots']=[before_settings];save()
        check('startup_persistence_false_bool',before_settings['persistence'].get('value') is False and before_settings['persistence'].get('type')=='bool',before_settings['persistence'])
        check('independent_nineteen_safe_unique_locations',not before_settings['mapping_errors'] and before_settings['unique_nineteen_targets'],before_settings)
        original={path:copy.deepcopy(SETTINGS.get(path)) for path in before_settings['resolved_targets']}
        STATE['settings_before']=plain(original)
        STATE['native_before']=native(owner,core,xrs,openxr)
        activation=time.monotonic()
        STATE['activation_request']={'monotonic':activation,'utc':utc(),'bound_seconds':50}
        save()
        set_receipts=[]
        previous_profile=sys.getprofile()
        def observe_set_return(frame,event,arg):
            if event=='return' and frame.f_code.co_name=='_set' and frame.f_code.co_filename.replace('\\','/').endswith('/llmpda_xr_meta_simulator/extension.py'):
                path=frame.f_locals['path']
                actual=copy.deepcopy(SETTINGS.get(path))
                owned_value=owner.get_status()['owned_settings'].get(path)
                set_receipts.append({'path':path,'actual':plain(actual),'actual_type':type(actual).__name__,'owned':plain(owned_value),'owned_type':type(owned_value).__name__,'matches':actual==owned_value and type(actual) is type(owned_value),'utc':utc()})
        try:
            sys.setprofile(observe_set_return)
            accepted=owner.start_viewing()
        except Exception:
            STATE['resolution_snapshots'].append(collector.snapshot(xrs,SETTINGS,'synchronous_catch'))
            STATE['immediate_owned_settings']=owner.get_status();save()
            raise
        finally:
            sys.setprofile(previous_profile)
            STATE['post_set_receipts']=set_receipts
        STATE['resolution_snapshots'].append(collector.snapshot(xrs,SETTINGS,'synchronous_after'))
        STATE['immediate_owned_settings']=owner.get_status();save()
        check('native_configured_safety_readbacks',not collector.native_safety_readbacks(STATE['resolution_snapshots'][-1]),STATE['resolution_snapshots'][-1])
        owned=owner.get_status()['owned_settings']
        check('exact_nineteen_actual_owned_locations',len(owned)==19 and set(owned)==set(original),owned)
        check('owned_snapshots_match_exact_post_set_readback',len(set_receipts)==19 and {r['path'] for r in set_receipts}==set(original) and all(r['matches'] for r in set_receipts),set_receipts)
        STATE['post_enable_native_setting_changes']={p:{'owned':plain(v),'actual':plain(SETTINGS.get(p))} for p,v in owned.items() if v!=SETTINGS.get(p) or type(v) is not type(SETTINGS.get(p))}
        check('explicit_activation_accepted',accepted is True,accepted)
        STATE['settings_owned_actual']=owner.get_status()['owned_settings'];save()
        next_sample=activation
        # Reserve one second for the final check/write and disable request.
        while time.monotonic()-activation<49:
            await APP.next_update_async()
            now=time.monotonic()
            if now>=next_sample:
                snap,texts=source(stage,'active_'+str(len(STATE['samples'])))
                same_source(before,snap,before_texts,texts)
                values=native(owner,core,xrs,openxr)
                values.update(elapsed_since_activation=now-activation,source=snap)
                STATE['samples'].append(values);save()
                check('native_exact_source_prevention_'+str(len(STATE['samples'])),all(values['resolved_vr'][key]['value'] is False for key in candidate.OVERRIDE_KEYS),values['resolved_vr'])
                if owner.get_status()['cleanup_error']: raise RuntimeError(owner.get_status()['cleanup_error'])
                if values['display_enabled'] is True and values['session_handle']!=0 and owner.get_status()['calibration_count']==1 and not STATE['capture_requests']:
                    check('genuine_meta_calibration',values['xr_enabled'] is True and values['session_handle']!=0 and owner.get_status()['calibration_count']==1,values)
                    for eye in ('hmdLeft','hmdRight'):
                        path=OUT/eye
                        core.schedule_capture_display_frame(str(path),eye,capture_output='color')
                        STATE['capture_requests'].append({'eye':eye,'stem':str(path),'utc':utc()})
                    write('native_display_ready.json',{'run_id':RUN,'activation_request':STATE['activation_request'],'actual':values})
                    save()
                next_sample=now+0.5
                if (OUT/'external_stop.json').exists(): break
        STATE['active_end_elapsed']=time.monotonic()-activation;save()
        check('active_observation_within_bound',STATE['active_end_elapsed']<=50,STATE['active_end_elapsed'])
        check('native_display_output_observed',bool(STATE['capture_requests']),STATE['samples'][-1] if STATE['samples'] else None)
        check('both_eye_image_files_created',all((OUT/(eye+'.png')).is_file() for eye in ('hmdLeft','hmdRight')),[p.name for p in OUT.glob('*.png')])
    except Exception as exc:
        exit_code=1
        STATE['status']='FAIL'
        STATE['exceptions'].append({'phase':'runtime','type':type(exc).__name__,'message':str(exc),'traceback':traceback.format_exc(),'utc':utc()});save()
        carb.log_error(f'LLMPDA_TASK3_QA failure run_id={RUN}: {traceback.format_exc()}')
    finally:
        try:
            if owner is not None:
                STATE['native_disable_request']={'utc':utc(),'monotonic':time.monotonic()}
                pending=owner.stop_viewing('QA initial smoke end')
                if before is not None:
                    snap,texts=source(stage,'after_disable_request')
                    same_source(before,snap,before_texts,texts)
                if pending is not None: await asyncio.wait_for(asyncio.shield(pending),timeout=31)
                STATE['after_stop']=owner.get_status()
                check('native_disabled_before_restore',core.is_xr_enabled() is False,core.is_xr_enabled())
                after={p:copy.deepcopy(SETTINGS.get(p)) for p in original}
                STATE['settings_after']=plain(after)
                check('all_nineteen_owned_settings_restored',after==original,{'before':original,'after':after})
                check('candidate_ownership_clean',not any(owner.get_status()[key] for key in ('viewing','stopping','cleanup_error','owned_anchor','owned_profile','owned_settings')),owner.get_status())
                if before is not None:
                    snap,texts=source(stage,'after_native_stop')
                    same_source(before,snap,before_texts,texts)
                    check('same_frozen_source_disk_closure',fingerprint.compare(closure)['ok'],fingerprint.compare(closure))
                    write('loaded_source_after.json',fingerprint.inspect_loaded_stage(closure,stage))
                release={}
                previous_profile=sys.getprofile()
                def observe_release(frame,event,arg):
                    if event=='return' and frame.f_code.co_name=='_release_observers' and frame.f_code.co_filename.replace('\\','/').endswith('/llmpda_xr_meta_simulator/extension.py'):
                        service=frame.f_locals['self']
                        release.update(after_count=len(service._subscriptions),singleton_released=candidate.get_active_instance() is None)
                try:
                    sys.setprofile(observe_release)
                    manager.set_extension_enabled_immediate(manager.get_enabled_extension_id('llmpda.xr.meta_simulator'),False)
                finally: sys.setprofile(previous_profile)
                STATE['candidate_release']={'before_count':3,**release};save()
                check('candidate_callbacks_released',release.get('after_count')==0 and release.get('singleton_released') is True,release)
            if stage is not None:
                result=await omni.usd.get_context().close_stage_async()
                check('source_stage_closed',omni.usd.get_context().get_stage() is None,result)
        except Exception as exc:
            exit_code=1;STATE['status']='FAIL'
            STATE['exceptions'].append({'phase':'cleanup','type':type(exc).__name__,'message':str(exc),'traceback':traceback.format_exc(),'utc':utc()})
            carb.log_error(f'LLMPDA_TASK3_QA cleanup failure run_id={RUN}: {traceback.format_exc()}')
        if STATE['status']=='RUNNING': STATE['status']='PASS_NATIVE_PENDING_MEDIA_REVIEW'
        STATE['app_quit_request']={'utc':utc(),'monotonic':time.monotonic(),'exit_code':exit_code}
        save()
        carb.log_info(f'LLMPDA_TASK3_QA RUN_END run_id={RUN} status={STATE["status"]}')
        APP.post_uncancellable_quit(exit_code)

asyncio.ensure_future(run())
