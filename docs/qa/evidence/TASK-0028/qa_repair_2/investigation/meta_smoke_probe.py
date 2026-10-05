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
from iso_observer import ISOObserver
from cleanup_collector import collect_cleanup
from evidence_writer import write_evidence
WRITE_RETRIES=[]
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
    write_evidence(OUT/name,plain(value),WRITE_RETRIES)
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
        write('source_failure_'+current['label']+'.json',{'before':before,'current':current,'before_texts':before_texts,'current_texts':current_texts})
        diffs=[]
        for p in sorted(set(before_texts)|set(current_texts)):
            diffs.extend(difflib.unified_diff(before_texts.get(p,'').splitlines(True),current_texts.get(p,'').splitlines(True),fromfile='before/'+p,tofile=current['label']+'/'+p))
        (OUT/('source_failure_'+current['label']+'.diff')).write_text(''.join(diffs),encoding='utf-8')
    if not same and 'first_source_failure' not in STATE: STATE['first_source_failure']=current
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
    owner=None;stage=None;before=None;before_texts=None;closure=None;original={};iso=None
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
        iso=ISOObserver(stage,SETTINGS)
        STATE['iso_before']=iso.main_snapshot('before')
        check('initial_authored_iso100',STATE['iso_before']['has_authored_default'] and STATE['iso_before']['default']==100,STATE['iso_before'])
        iso.register();STATE['diagnostic_registration_count']=2;save()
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
                if len(set_receipts)>=19: raise RuntimeError('QA set-return observation exceeded19')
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
            STATE['set_return_observer']={'count':len(set_receipts),'profiler_restored':sys.getprofile() is previous_profile}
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
        while time.monotonic()-activation<49:
            await APP.next_update_async()
            now=time.monotonic()
            iso_values=iso.main_snapshot('main_update')
            lost=not iso_values['has_authored_default'] or iso_values['default']!=100
            if lost or now>=next_sample:
                snap,texts=source(stage,'iso_loss' if lost else 'active_'+str(len(STATE['samples'])))
                values=native(owner,core,xrs,openxr)
                values.update(elapsed_since_activation=now-activation,source=snap,iso=iso_values)
                STATE['samples'].append(values)
                STATE['iso_events']=iso.records();save()
                if lost:STATE['first_iso_loss']=iso_values;save()
                same_source(before,snap,before_texts,texts)
                check('native_exact_source_prevention_'+str(len(STATE['samples'])),all(values['resolved_vr'][key]['value'] is False for key in candidate.OVERRIDE_KEYS),values['resolved_vr'])
                if owner.get_status()['cleanup_error']: raise RuntimeError(owner.get_status()['cleanup_error'])
                next_sample=now+0.5
        STATE['active_end_elapsed']=time.monotonic()-activation;save()
        check('active_observation_within_bound',STATE['active_end_elapsed']<=50,STATE['active_end_elapsed'])
    except Exception as exc:
        exit_code=1
        STATE['status']='FAIL'
        STATE['exceptions'].append({'phase':'runtime','type':type(exc).__name__,'message':str(exc),'traceback':traceback.format_exc(),'utc':utc()});save()
        carb.log_error(f'LLMPDA_TASK3_QA failure run_id={RUN}: {traceback.format_exc()}')
    finally:
        # On first source loss stop on the NEXT main update, not from callback.
        if STATE.get('first_iso_loss') is not None:
            await APP.next_update_async()
        def source_check(label):
            snap,texts=source(stage,label)
            same_source(before,snap,before_texts,texts)
            return snap
        def restore_check():
            after={p:copy.deepcopy(SETTINGS.get(p)) for p in original}
            STATE['settings_after']=plain(after)
            return {'count':len(original),'match':after==original,'before':plain(original),'after':plain(after)}
        def clean_check():
            STATE['after_stop']=owner.get_status()
            return not any(STATE['after_stop'][key] for key in ('viewing','stopping','cleanup_error','owned_anchor','owned_profile','owned_settings'))
        def release_candidate():
            release={};previous_profile=sys.getprofile()
            def observe_release(frame,event,arg):
                if event=='return' and frame.f_code.co_name=='_release_observers' and frame.f_code.co_filename.replace('\\','/').endswith('/llmpda_xr_meta_simulator/extension.py'):
                    service=frame.f_locals['self']
                    release.update(after_count=len(service._subscriptions),singleton_released=candidate.get_active_instance() is None)
            try:
                sys.setprofile(observe_release)
                manager.set_extension_enabled_immediate(manager.get_enabled_extension_id('llmpda.xr.meta_simulator'),False)
            finally:
                sys.setprofile(previous_profile)
                release['profiler_restored']=sys.getprofile() is previous_profile
                STATE['candidate_release']={'before_count':3,**release}
            return release
        def inactive_check():
            inactive=core.is_xr_enabled() is False
            STATE['actual_native_inactive']=inactive
            try:STATE['native_after_stop']=native(owner,core,xrs,openxr)
            except Exception as exc:
                STATE['status']='FAIL'
                STATE['native_after_stop_collection_error']={'type':type(exc).__name__,'message':str(exc)}
            try:
                if iso is not None:STATE['iso_after_inactive']=iso.main_snapshot('after_native_stop')
            except Exception as exc:
                STATE['status']='FAIL'
                STATE['iso_after_inactive_collection_error']={'type':type(exc).__name__,'message':str(exc)}
            return inactive
        try:
            if owner is not None:
                await collect_cleanup(STATE,{'stop':lambda:owner.stop_viewing('QA passive ISO diagnostic end'),
                    'source_after_disable':lambda:source_check('after_disable_request'),
                    'inactive':inactive_check,'settings_restored':restore_check,'ownership_clean':clean_check,
                    'source_after_stop':lambda:source_check('after_native_stop'),
                    'disk_closure':lambda:fingerprint.compare(closure),
                    'loaded_source':lambda:fingerprint.inspect_loaded_stage(closure,stage),
                    'release_candidate':release_candidate,'close_stage':omni.usd.get_context().close_stage_async,
                    'stage_closed':lambda:omni.usd.get_context().get_stage() is None})
        except Exception as exc:
            STATE['status']='FAIL'
            STATE['exceptions'].append({'phase':'cleanup_coordinator','type':type(exc).__name__,'message':str(exc),'traceback':traceback.format_exc()})
        finally:
            if iso is not None:
                STATE['iso_events']=iso.records()
                STATE['diagnostic_release']=iso.release()
                if STATE['diagnostic_release']['after']!=0 or STATE['diagnostic_release']['errors']:STATE['status']='FAIL'
            if STATE['status']=='RUNNING':STATE['status']='PASS_DIAGNOSTIC_NO_SOURCE_LOSS'
            exit_code=1 if STATE['status']=='FAIL' else 0
            STATE['app_quit_request']={'utc':utc(),'monotonic':time.monotonic(),'exit_code':exit_code}
            try:
                save();write('evidence_write_receipts.json',WRITE_RETRIES[:])
            finally:
                carb.log_info(f'LLMPDA_TASK3_QA RUN_END run_id={RUN} status={STATE["status"]}')
                APP.post_uncancellable_quit(exit_code)

asyncio.ensure_future(run())
