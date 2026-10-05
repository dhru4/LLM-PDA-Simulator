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
    if not value:
        save()
        raise AssertionError(name)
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
        save()
    def cleanup_read(name,action,predicate=lambda value:True):
        try:
            value=action();cleanup_record(name,value,predicate(value))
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
        activation=time.monotonic();STATE['activation_request']={'monotonic':activation,'utc':utc(),'bound_seconds':300};save()
        accepted=owner.start_viewing()
        after=collector.snapshot(xrs,SETTINGS,'after_public_start');STATE['resolution_snapshots'].append(after);save()
        check('public_explicit_start_accepted',accepted is True,accepted)
        check('native_exact_prevention_false',not collector.native_safety_readbacks(after),after)
        check('public_owned19_locations',set(owner.get_status()['owned_settings'])==set(original),owner.get_status())
        # Lightweight detached public observations; expensive guards only at phases.
        phases=[];next_sample=activation;phase_data={};ready=None;ack_seen={}
        def phase_boundary(label,values):
            begin=time.monotonic()
            snap,texts=source(stage,label);same_source(before,snap,before_texts,texts)
            cache=UsdGeom.XformCache()
            world={p:plain(cache.GetLocalToWorldTransform(stage.GetPrimAtPath(p))) for p in ('/World/WizardVehicle1/Vehicle','/World/WizardVehicle1/Vehicle/DriverCamera')}
            if phases:check('head_only_world_unchanged_'+label,world==phase_data['baseline']['world'],world)
            anchor=core.get_stage_anchor_prim_path()
            transform=plain(core.get_physical_to_virtual_world_transform())
            finite=transform is not None and len(transform)==4 and all(len(row)==4 and all(math.isfinite(float(x)) for x in row) for row in transform)
            check('head_phase_driver_anchor_'+label,anchor=='/World/WizardVehicle1/Vehicle/DriverCamera',anchor)
            check('head_phase_finite_physical_to_virtual_'+label,finite,transform)
            values['public_anchor']={'path':anchor,'physical_to_virtual':transform,'finite':finite}
            phase_data[label]={'elapsed':time.monotonic()-activation,'source':snap,'native':values,'world':world}
            for eye in ('hmdLeft','hmdRight'):
                stem=OUT/(label+'_'+eye);core.schedule_capture_display_frame(str(stem),eye,capture_output='color')
                STATE['capture_requests'].append({'phase':label,'eye':eye,'stem':str(stem),'utc':utc()})
            phases.append(label)
            STATE.setdefault('probe_work',[]).append({'operation':'phase_boundary_'+label,'seconds':time.monotonic()-begin,'utc':utc()})
            STATE['head_phases']=phase_data;save()
        while time.monotonic()-activation<280:
            await APP.next_update_async();now=time.monotonic()
            if now-activation>=280 or (OUT/'external_stop.json').exists():break
            if now<next_sample:continue
            begin=time.monotonic();values=native(owner,core,xrs,openxr)
            values['elapsed_since_activation']=now-activation
            status=values['adapter']
            check('candidate_no_duplicate_initialization',all(type(status[k]) is int and 0<=status[k]<=1 for k in ('initial_view_attempt_count','initial_view_count','calibration_count')),status)
            check('no_candidate_runtime_error',not status['runtime_error'] and not status['cleanup_error'],status)
            check('active_native_prevention_false',all(values['resolved_vr'][k]['value'] is False and values['resolved_vr'][k]['type']=='bool' for k in ('matteObject/overrideStage','alphaBlend/overrideStage','alphaBlend/translucencyAsOpacityOverride')),values['resolved_vr'])
            if len(STATE['samples'])>=300:break
            STATE['samples'].append(values)
            STATE.setdefault('probe_work',[]).append({'operation':'light_native_sample','seconds':time.monotonic()-begin,'utc':utc()})
            if values['session_handle']!=0 and values['xr_enabled'] is True and not (OUT/'native_identity_ready.json').exists():
                write('native_identity_ready.json',{'run_id':RUN,'activation_request':STATE['activation_request'],'actual':values})
                write('enabled_graph_actual_session.json',complete_enabled_graph(manager,json.loads((ROOT/'apps/kit1103/application_provenance.json').read_text())))
            eligible=(values['display_enabled'] is True and values['head'] is not None and type(values['head']['validity_flags']) is int and (values['head']['validity_flags'] & 3)==3 and status['output_confirmed'] is True and all(status[k]==1 for k in ('initial_view_attempt_count','initial_view_count','calibration_count')) and (OUT/'meta_device_identity.json').exists() and json.loads((OUT/'meta_device_identity.json').read_text()).get('verified') is True)
            if eligible and not phases and now-activation<270:
                phase_boundary('baseline',values)
            if phases and ready!=phases[-1] and all((OUT/(phases[-1]+'_'+eye+'.png')).is_file() for eye in ('hmdLeft','hmdRight')):
                ready=phases[-1]
                write('head_'+ready+'_ready.json',{'run_id':RUN,'phase':ready,'native':phase_data[ready]['native'],'elapsed':time.monotonic()-activation,'utc':utc(),'next_action':'verified rotation' if ready=='baseline' else ('verified translation' if ready=='rotation' else 'none; stop'), 'remaining_budget_seconds':300-(time.monotonic()-activation)})
                if ready=='translation':break
            nextphase='rotation' if ready=='baseline' else ('translation' if ready=='rotation' else None)
            marker=OUT/('head_'+str(nextphase)+'_completed.json')
            if eligible and nextphase is not None and marker.exists() and nextphase not in phases and now-activation<270:
                ack=json.loads(marker.read_text());check('root_verified_input_'+nextphase,ack.get('phase')==nextphase and ack.get('input_verified') is True,ack)
                values['root_input_marker']=ack
                previous=phase_data['baseline']['native']['head']['matrix'];current=values['head']['matrix']
                if nextphase=='rotation':
                    changed=[row[:3] for row in current[:3]]!=[row[:3] for row in previous[:3]]
                    component='3x3 orientation vs baseline'
                else:
                    changed=values['head']['translation']!=phase_data['rotation']['native']['head']['translation']
                    component='public Gf.Matrix4d.ExtractTranslation vs prior rotation phase'
                if nextphase not in ack_seen:ack_seen[nextphase]=time.monotonic()
                if not changed and time.monotonic()-ack_seen[nextphase]<10:
                    STATE.setdefault('post_ack_wait',[]).append({'phase':nextphase,'seconds':time.monotonic()-ack_seen[nextphase],'head':values['head'],'utc':utc()})
                    next_sample=now+1.0
                    continue
                check('actual_public_head_pose_changed_'+nextphase,changed,{'baseline':previous,'current':current,'validity_flags':values['head']['validity_flags'],'component':component,'current_translation':values['head']['translation'],'previous_phase_translation':phase_data['rotation']['native']['head']['translation'] if nextphase=='translation' else phase_data['baseline']['native']['head']['translation'],'interpretation':'finite ordinary public device pose; image/UI effect separately reviewed; USD world reads do not assert actual PhysX state'})
                phase_boundary(nextphase,values)
            next_sample=now+1.0
        STATE['head_sequence_complete']=phases==['baseline','rotation','translation'] and ready=='translation'
        if not STATE['head_sequence_complete']:
            STATE['head_incomplete']={'classification':'NOT_EXECUTED_OR_PARTIAL_INTERVENTION_REQUIRED','phases':phases,'external_stop':(OUT/'external_stop.json').exists(),'budget_elapsed':time.monotonic()-activation}
            raise AssertionError('head_phases_missing_actual_verified_input_or_output')
        STATE['active_end_elapsed']=time.monotonic()-activation
        if (OUT/'meta_device_identity.json').exists():STATE['actual_device_identity']=json.loads((OUT/'meta_device_identity.json').read_text())
        if STATE['active_end_elapsed']>300:raise AssertionError('bounded_active300')
        if not STATE.get('actual_device_identity',{}).get('verified'):raise AssertionError('actual_Meta_VR_Glasses_identity')
        check('candidate_owned_initial_view_and_confirmed_output',all(owner.get_status()[k]==1 for k in ('initial_view_attempt_count','initial_view_count','calibration_count')) and owner.get_status()['output_confirmed'] is True,owner.get_status())
        if not STATE['capture_requests']:raise AssertionError('actual_native_output_and_calibration')
        if not all((OUT/(phase+'_'+eye+'.png')).is_file() for phase in ('baseline','rotation','translation') for eye in ('hmdLeft','hmdRight')):raise AssertionError('three_both_eye_png_pairs')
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
        if STATE['status']=='RUNNING':STATE['status']='HEAD_OBSERVATIONS_COLLECTED_PENDING_IMAGE_UI_REVIEW_AND_REMAINING_ACCEPTANCE'
        STATE['app_quit_request']={'monotonic':time.monotonic(),'utc':utc(),'exit_code':exit_code};save();APP.post_quit(exit_code)
asyncio.ensure_future(run())
