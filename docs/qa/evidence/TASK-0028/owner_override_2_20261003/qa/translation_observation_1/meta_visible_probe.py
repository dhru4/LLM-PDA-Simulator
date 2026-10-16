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
import carb.events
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
from graph_readonly import complete_enabled_graph
from callback_snapshot import snapshot as named_callback_snapshot
from scale_readonly import observe as scale_observe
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
def save():
    begin=time.monotonic();write('native_evidence.json',STATE)
    STATE.setdefault('evidence_write_timing',[]).append({'seconds':time.monotonic()-begin,'utc':utc()})
def check(name,value,observed=None):
    STATE['checks'].append({'name':name,'passed':bool(value),'observed':plain(observed),'utc':utc()})
    if not value:
        save()
        raise AssertionError(name)
def lifecycle():
    dispatcher=carb.eventdispatcher.get_eventdispatcher()
    def post(event):
        write('post_quit_receipt.json',{'run_id':RUN,'utc':utc(),'monotonic':time.monotonic(),'observed':True})
        carb.log_info(f'LLMPDA_TASK3_QA POST_QUIT run_id={RUN}')
    def pre(event):
        count=len(OBSERVERS)
        OBSERVERS.clear()
        write('qa_release_receipt.json',{'run_id':RUN,'before':count,'after':len(OBSERVERS),'utc':utc(),'monotonic':time.monotonic()})
        carb.log_info(f'LLMPDA_TASK3_QA PRE_SHUTDOWN run_id={RUN}')
    OBSERVERS.extend([dispatcher.observe_event(event_name=omni.kit.app.GLOBAL_EVENT_POST_QUIT,on_event=post),dispatcher.observe_event(event_name=omni.kit.app.GLOBAL_EVENT_PRE_SHUTDOWN,on_event=pre)])

def source(stage,label):
    texts={}
    for layer in stage.GetLayerStack():
        if layer.realPath and not layer.anonymous:
            texts[str(Path(layer.realPath).resolve())]=layer.ExportToString()
    facts={'label':label,'utc':utc(),'source_serializations':{p:hashlib.sha256(t.encode()).hexdigest() for p,t in texts.items()},'edit_target':stage.GetEditTarget().GetLayer().identifier,'root':stage.GetRootLayer().identifier,'authored_transforms':{p:str(UsdGeom.Xformable(stage.GetPrimAtPath(p)).GetLocalTransformation()) for p in ['/World/WizardVehicle1/Vehicle','/World/WizardVehicle1/Vehicle/DriverCamera']},'timeline_playing':omni.timeline.get_timeline_interface().is_playing(),'iso':{'composed':stage.GetPrimAtPath('/World/WizardVehicle1/Vehicle/DriverCamera').GetAttribute('exposure:iso').Get(),'layer_specs':[{'layer':layer.identifier,'has_default':spec.HasInfo('default'),'default':spec.GetInfo('default')} for layer in stage.GetLayerStack() if (spec:=layer.GetAttributeAtPath('/World/WizardVehicle1/Vehicle/DriverCamera.exposure:iso')) is not None]}}
    return facts,texts
def same_source(before,current,before_texts,current_texts):
    keys=('source_serializations','edit_target','root','authored_transforms','timeline_playing','iso')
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
        pose={'validity_flags':int(desc.validity_flags),'matrix':matrix,'translation':plain(desc.pose_matrix.ExtractTranslation()),'kind':'public ordinary potentially filtered device pose, no world/gaze attribution'}
        if not all(math.isfinite(float(x)) for row in matrix for x in row): raise ValueError('Nonfinite public head matrix')
    keys=['system/display','matteObject/overrideStage','alphaBlend/overrideStage','alphaBlend/translucencyAsOpacityOverride','disableDisplayOutput']
    status=['status/message','status/error','status/renderResolution','status/outputResolution','status/fps']
    return {'utc':utc(),'xr_enabled':core.is_xr_enabled(),'display_enabled':core.is_xr_display_enabled(),'viewport_enabled':core.is_xr_viewport_enabled(),'profile':core.get_current_profile_name(),'view_config':str(core.get_current_view_config()),'blend_mode':str(core.get_current_blend_mode()),'session_handle':int(openxr.get_session_handle()),'head':pose,'adapter':owner.get_status(),'resolved_vr':{k:{'value':plain(xrs.get_setting(('profile/persistent/'+k,'vr'))),'type':type(xrs.get_setting(('profile/persistent/'+k,'vr'))).__name__} for k in keys},'resolved_runtime':xrs.get_setting('persistent/system/openxr/runtime'),'status':{k:plain(xrs.get_setting(k)) for k in status},'runtime_env':os.environ.get('XR_RUNTIME_JSON'),'hub_env':os.environ.get('OMNICLIENT_HUB_MODE')}

async def updates(n):
    for _ in range(n): await APP.next_update_async()

async def run():
    owner=core=xrs=stage=None;before=before_texts=closure=None;original={};exit_code=0
    manager=APP.get_extension_manager();context=omni.usd.get_context()
    callback_streams=[('stage',context.get_stage_event_stream(),'llmpda.xr.meta.stage'),('update',APP.get_update_event_stream(),'llmpda.xr.meta.update'),('timeline',omni.timeline.get_timeline_interface().get_timeline_event_stream(),'llmpda.xr.meta.stop')]
    lifecycle();save();carb.log_info('TASK0028_META_VISIBLE_DIAGNOSTIC_START '+RUN)
    def cleanup_record(name,value,passed):
        nonlocal exit_code
        STATE.setdefault('cleanup',[]).append({'name':name,'passed':passed,'observed':plain(value),'utc':utc()})
        if not passed:exit_code=1;STATE['status']='FAIL_DIAGNOSTIC'
        # Detached report is flushed once before quit, not after every cleanup read.
    def cleanup_read(name,action,predicate=lambda value:True):
        try:
            begin=time.monotonic()
            value=action();cleanup_record(name,value,predicate(value))
            STATE.setdefault('cleanup_operation_timing',[]).append({'name':name,'seconds':time.monotonic()-begin,'utc':utc()})
        except Exception as exc:cleanup_record(name,{'type':type(exc).__name__,'message':str(exc)},False)
    try:
        await updates(10)
        import llmpda_xr_meta_simulator.extension as candidate
        from omni.kit.xr.core import XRCore,XRSettings
        from omni.kit.xr.system import openxr
        core=XRCore.get_singleton();xrs=XRSettings.get_singleton();owner=candidate.get_active_instance()
        check('idle_public_candidate_three_callbacks',owner is not None and owner.get_status()['subscription_count']==3 and not owner.get_status()['viewing'],owner.get_status() if owner else None)
        check('fresh_candidate_initial_counts_zero',all(owner.get_status()[k]==0 for k in ('initial_view_attempt_count','initial_view_count','calibration_count')) and owner.get_status()['output_confirmed'] is False,owner.get_status())
        STATE['named_callbacks_at_start']=named_callback_snapshot(callback_streams,carb.events.ISubscription,utc)
        check('task2_not_enabled',not manager.get_enabled_extension_id('llmpda.xr.streaming'),None)
        check('startup_exact_routing_false',SETTINGS.get('/app/hydra/renderSettings/saveUsdAttributes') is False,SETTINGS.get('/app/hydra/renderSettings/saveUsdAttributes'))
        check('native_inactive_before',core.is_xr_enabled() is False,core.is_xr_enabled())
        check('protected_eco_true',SETTINGS.get('/rtx/ecoMode/enabled') is True,SETTINGS.get('/rtx/ecoMode/enabled'))
        STATE['runtime_identity']={'version':APP.get_kit_version(),'hash':APP.get_kit_version_hash(),'python':list(sys.version_info[:3])}
        check('same_approved1103_runtime',STATE['runtime_identity']['version']=='110.3.0+feature.371399.00c488ae.gl' and STATE['runtime_identity']['hash']=='00c488ae' and STATE['runtime_identity']['python']==[3,12,13],STATE['runtime_identity'])
        omni.timeline.get_timeline_interface().stop();await updates(3)
        result=await context.open_stage_async(str(ROOT/'scenes/highway_v4_physics.usda'));check('scene_open',result[0] is True,result)
        await updates(10);stage=context.get_stage()
        closure=fingerprint.freeze(ROOT/'scenes/highway_v4_physics.usda',ROOT/'scenes/highway_v4_interface.json')
        write('source_closure_before.json',closure);write('source_loaded_before.json',fingerprint.inspect_loaded_stage(closure,stage))
        before,before_texts=source(stage,'before_activation');write('canonical_source_before.json',{'facts':before,'texts':before_texts})
        snapshot=collector.snapshot(xrs,SETTINGS,'before');STATE['resolution_snapshots']=[snapshot]
        check('independent19_transient_target_mapping',snapshot['unique_nineteen_targets'] and not snapshot['mapping_errors'],snapshot)
        original={path:copy.deepcopy(SETTINGS.get(path)) for path in snapshot['resolved_targets']};STATE['settings_before']=plain(original)
        write('enabled_graph_before_activation.json',complete_enabled_graph(manager,json.loads((ROOT/'apps/kit1103/application_provenance.json').read_text())))
        activation=time.monotonic();STATE['activation_request']={'monotonic':activation,'utc':utc(),'bound_seconds':180};save()
        accepted=owner.start_viewing()
        after=collector.snapshot(xrs,SETTINGS,'after_public_start');STATE['resolution_snapshots'].append(after);save()
        check('public_explicit_start_accepted',accepted is True,accepted)
        check('native_exact_prevention_false',not collector.native_safety_readbacks(after),after)
        check('public_owned19_locations',set(owner.get_status()['owned_settings'])==set(original),owner.get_status())
        # One owner-approved translation phase, no keyboard automation or physics start.
        next_sample=activation;phases={};ack_seen=None;ready=False
        def body_read():
            try:
                from omni.physx.scripts.ifaces import get_physx_interface
                value=get_physx_interface().get_rigidbody_transformation('/World/WizardVehicle1/Vehicle')
                if type(value) is not dict or value.get('ret_val') is not True:
                    return {'status':'NOT_CAPTURED','raw':plain(value),'reason':'Paused physics not initialized/valid; no start/step/fallback'}
                position=plain(value['position']);rotation=plain(value['rotation'])
                if len(position)!=3 or len(rotation)!=4 or not all(type(x) in (float,int) and math.isfinite(x) for x in position+rotation):raise ValueError('Invalid declared public PhysX shape/numbers')
                return {'status':'CAPTURED','ret_val':True,'position':position,'rotation_xyzw':rotation,'units':'Raw public global components; stage MPU recorded separately'}
            except Exception as exc:return {'status':'NOT_CAPTURED','type':type(exc).__name__,'reason':str(exc)[:512]}
        def boundary(label,values):
            begin=time.monotonic();snap,texts=source(stage,label);same_source(before,snap,before_texts,texts)
            cache=UsdGeom.XformCache()
            world={path:plain(cache.GetLocalToWorldTransform(stage.GetPrimAtPath(path))) for path in ('/World/WizardVehicle1/Vehicle','/World/WizardVehicle1/Vehicle/DriverCamera')}
            scale=scale_observe(core,xrs,stage,plain,utc)
            check('public_scale_observation_supported_'+label,not scale['errors'],scale)
            check('head_phase_driver_anchor_'+label,core.get_stage_anchor_prim_path()=='/World/WizardVehicle1/Vehicle/DriverCamera',core.get_stage_anchor_prim_path())
            record={'elapsed':time.monotonic()-activation,'utc':utc(),'native':values,'scale':scale,'world':world,'source':snap,'actual_physx':body_read()}
            if phases:
                check('head_only_world_unchanged_'+label,world==phases['baseline']['world'],world)
                oldbody=phases['baseline']['actual_physx'];newbody=record['actual_physx']
                if oldbody['status']=='CAPTURED' and newbody['status']=='CAPTURED':check('head_only_actual_physx_unchanged',oldbody['position']==newbody['position'] and oldbody['rotation_xyzw']==newbody['rotation_xyzw'],{'before':oldbody,'after':newbody})
                else:record['actual_physx_isolation']='NOT_CAPTURED: paused reader unavailable; dynamic controlled-trial proof remains separate'
            for eye in ('hmdLeft','hmdRight'):
                stem=OUT/(label+'_'+eye);core.schedule_capture_display_frame(str(stem),eye,capture_output='color')
                STATE['capture_requests'].append({'phase':label,'eye':eye,'stem':str(stem),'utc':utc()})
            phases[label]=record;STATE['translation_phases']=phases
            write(label+'_phase.json',record);save()
            STATE.setdefault('probe_work',[]).append({'operation':'translation_boundary_'+label,'seconds':time.monotonic()-begin,'utc':utc()})
        while time.monotonic()-activation<160:
            await APP.next_update_async();now=time.monotonic()
            if now-activation>=160 or (OUT/'external_stop.json').exists():break
            if now<next_sample:continue
            values=native(owner,core,xrs,openxr);status=values['adapter'];values['elapsed_since_activation']=now-activation
            check('candidate_no_duplicate_initialization',all(type(status[k]) is int and 0<=status[k]<=1 for k in ('initial_view_attempt_count','initial_view_count','calibration_count')),status)
            check('no_candidate_runtime_error',not status['runtime_error'] and not status['cleanup_error'],status)
            check('active_native_prevention_false',all(values['resolved_vr'][k]['value'] is False and values['resolved_vr'][k]['type']=='bool' for k in ('matteObject/overrideStage','alphaBlend/overrideStage','alphaBlend/translucencyAsOpacityOverride')),values['resolved_vr'])
            check('active_scale_true_one',xrs.get_setting(('profile/persistent/scale/relative','vr')) is True and type(xrs.get_setting(('profile/persistent/scale/factor','vr'))) is float and xrs.get_setting(('profile/persistent/scale/factor','vr'))==1.0,None)
            if len(STATE['samples'])>=180:break
            STATE['samples'].append(values)
            if values['session_handle']!=0 and values['xr_enabled'] is True and not (OUT/'native_identity_ready.json').exists():
                write('native_identity_ready.json',{'run_id':RUN,'activation_request':STATE['activation_request'],'actual':values})
                write('enabled_graph_actual_session.json',complete_enabled_graph(manager,json.loads((ROOT/'apps/kit1103/application_provenance.json').read_text())))
            eligible=values['display_enabled'] is True and values['head'] is not None and type(values['head']['validity_flags']) is int and values['head']['validity_flags']&3==3 and status['output_confirmed'] is True and all(status[k]==1 for k in ('initial_view_attempt_count','initial_view_count','calibration_count'))
            if eligible and not phases and now-activation<150:
                boundary('baseline',values)
            if 'baseline' in phases and not ready and all((OUT/('baseline_'+eye+'.png')).is_file() for eye in ('hmdLeft','hmdRight')):
                write('translation_baseline_ready.json',{'run_id':RUN,'utc':utc(),'elapsed':now-activation,'baseline':phases['baseline'],'root_action':'Verify actual frontend scene before user W prompt; no arrow/mouse rotation','remaining_seconds':180-(now-activation)})
                ready=True
            marker=OUT/'translation_completed.json'
            if eligible and ready and marker.exists() and 'translation' not in phases and now-activation<150:
                ack=json.loads(marker.read_text());check('owner_translation_ack',ack.get('phase')=='translation' and ack.get('input_verified') is True,ack)
                if ack_seen is None:ack_seen=time.monotonic()
                old=phases['baseline']['native']['head'];current=values['head']
                changed=current['translation']!=old['translation']
                if not changed and time.monotonic()-ack_seen<10:
                    next_sample=now+1;continue
                check('actual_translation_pose_changed',changed,{'before':old,'after':current,'owner_ack':ack})
                orientation_same=[r[:3] for r in current['matrix'][:3]]==[r[:3] for r in old['matrix'][:3]]
                check('translation_orientation_unconfounded',orientation_same,{'before':old['matrix'],'after':current['matrix'],'interpretation':'An extra user rotation is an observation confound, not inferred production defect'})
                values['owner_ack']=ack;boundary('translation',values)
            if 'translation' in phases and all((OUT/('translation_'+eye+'.png')).is_file() for eye in ('hmdLeft','hmdRight')):
                write('translation_ready.json',{'run_id':RUN,'utc':utc(),'elapsed':time.monotonic()-activation,'observation':phases['translation'],'root_action':'Input complete; preserve owner report and release keys'})
                break
            next_sample=now+1
        STATE['active_end_elapsed']=time.monotonic()-activation
        if STATE['active_end_elapsed']>180:raise AssertionError('bounded_active180')
        check('translation_phase_complete',set(phases)=={'baseline','translation'},list(phases))
        check('actual_before_after_both_eye_files',all((OUT/(label+'_'+eye+'.png')).is_file() for label in ('baseline','translation') for eye in ('hmdLeft','hmdRight')),STATE['capture_requests'])
        STATE['actual_device_identity']=json.loads((OUT/'meta_device_identity.json').read_text()) if (OUT/'meta_device_identity.json').exists() else None
        check('actual_Meta_VR_Glasses_identity',STATE['actual_device_identity'] is not None and STATE['actual_device_identity'].get('verified') is True,STATE['actual_device_identity'])
    except Exception as exc:
        exit_code=1;STATE['status']='FAIL_DIAGNOSTIC';STATE['exceptions'].append({'phase':'runtime','type':type(exc).__name__,'message':str(exc),'traceback':traceback.format_exc()})
        # Record errors without delaying the ordinary native stop request.
    finally:
        if owner is not None:
            try:
                STATE['native_disable_request']={'utc':utc(),'monotonic':time.monotonic()}
                pending=owner.stop_viewing('QA bounded candidate initial-view smoke end')
                save()
                if pending is not None:await asyncio.wait_for(asyncio.shield(pending),timeout=30)
                cleanup_read('native_inactive',core.is_xr_enabled,lambda value:value is False)
            except Exception as exc:cleanup_record('ordinary_native_stop',{'type':type(exc).__name__,'message':str(exc)},False)
            cleanup_read('public_after_stop',owner.get_status,lambda v:not any(v[k] for k in ('viewing','stopping','owned_anchor','owned_profile','owned_settings','cleanup_error')))
            cleanup_read('actual19_settings_restore',lambda:{p:copy.deepcopy(SETTINGS.get(p)) for p in original},lambda v:v==original and all(type(v[p]) is type(original[p]) for p in original))
            if stage is not None and before is not None:
                try:
                    snap,texts=source(stage,'after_stop');same_source(before,snap,before_texts,texts);write('canonical_source_after_stop.json',{'facts':snap,'texts':texts})
                except Exception as exc:cleanup_record('strict_source_after_stop',{'type':type(exc).__name__,'message':str(exc)},False)
            try:
                prior=owner.get_status()['subscription_count']
                named_before=named_callback_snapshot(callback_streams,carb.events.ISubscription,utc)
                manager.set_extension_enabled_immediate(manager.get_enabled_extension_id('llmpda.xr.meta_simulator'),False)
                named_after=named_callback_snapshot(callback_streams,carb.events.ISubscription,utc)
                cleanup_record('public_named_candidate_callbacks_three_to_zero',{'before':named_before,'after':named_after},named_before['captured'] and all(r['named_count']==1 and r['matches'][0]['enabled'] is True for r in named_before['rows']) and named_after['captured'] and all(r['named_count']==0 for r in named_after['rows']))
                STATE['candidate_release']={'before_count':prior,'after_named_callback_count':named_after['named_total'],'after_count_basis':'Exact public named subscriptions; no post-destruction candidate status read','named_capture_status':'CAPTURED' if named_after['captured'] else 'NOT_CAPTURED','singleton_none':candidate.get_active_instance() is None,'enabled_after':manager.get_enabled_extension_id('llmpda.xr.meta_simulator')}
                cleanup_record('public_candidate_disabled',STATE['candidate_release'],candidate.get_active_instance() is None and not manager.get_enabled_extension_id('llmpda.xr.meta_simulator'))
            except Exception as exc:cleanup_record('candidate_disable',{'type':type(exc).__name__,'message':str(exc)},False)
        if closure is not None:cleanup_read('source_disk_frozen_closure',lambda:fingerprint.compare(closure),lambda v:v['ok'])
        if stage is not None:
            try:
                result=await asyncio.wait_for(context.close_stage_async(),timeout=30);cleanup_record('stage_close',result,context.get_stage() is None)
            except Exception as exc:cleanup_record('stage_close',{'type':type(exc).__name__,'message':str(exc)},False)
        if STATE['status']=='RUNNING':STATE['status']='TRANSLATION_OBSERVED_PENDING_IMAGE_UI_GAIN_REVIEW_AND_PROCESS_GATES'
        save()  # Full detached report before the small actual-call interval; never in shutdown callbacks.
        receipt={'run_id':RUN,'monotonic':time.monotonic(),'utc':utc(),'requested_exit_code':exit_code}
        write('app_quit_call_begin.json',receipt)
        receipt['actual_call_before_monotonic']=time.monotonic();receipt['actual_call_before_utc']=utc()
        APP.post_quit(exit_code)
        receipt['actual_call_return_monotonic']=time.monotonic();receipt['actual_call_return_utc']=utc()
        write('app_quit_call_return.json',receipt)
asyncio.ensure_future(run())
