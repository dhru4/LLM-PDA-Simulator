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
import carry_controls_readonly as carry
import moving_source_readonly as moving
from public_exclusive_binding_r2 import PublicExclusiveBinding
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
        write('source_failure_'+current['label']+'.json',{'before':before,'current':current,'before_texts':before_texts,'current_texts':current_texts})
        diffs=[]
        for p in sorted(set(before_texts)|set(current_texts)):
            diffs.extend(difflib.unified_diff(before_texts.get(p,'').splitlines(True),current_texts.get(p,'').splitlines(True),fromfile='before/'+p,tofile=current['label']+'/'+p))
        (OUT/('source_failure_'+current['label']+'.diff')).write_text(''.join(diffs),encoding='utf-8')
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
    owner=core=xrs=stage=binding=None;before=before_texts=closure=None;original={};exit_code=0;last_public_trial=None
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
        # Exclusive public baseline control recipe, no UI/service duplication.
        from llm_pda_simulator.scenario_editor import ScenarioEditor
        from llm_pda_simulator.study_service import StudyService
        from llm_pda_simulator.platform_runtime import PlatformRuntime
        from llm_pda_simulator.scenario_manager import ScenarioManager
        from omni.physx.scripts.ifaces import get_physx_interface
        types={'editor':ScenarioEditor,'service':StudyService,'runtime':PlatformRuntime,'manager':ScenarioManager}
        receipt=json.loads((Path(__file__).parent/'public_binding_receipt.json').read_text())
        authority=dict(receipt['authority'],run_id=RUN)
        def emit(label,value):
            # Detached complete records stay in their own artifacts; avoid copying
            # large source trees into every subsequent growing STATE save.
            started=time.monotonic()
            name='public_'+str(len(STATE.get('public_control_records',[]))+1).zfill(3)+'_'+label+'.json'
            if (OUT/name).exists(): raise AssertionError('Evidence record path already exists: '+name)
            write(name,value)
            path=OUT/name
            STATE.setdefault('public_control_records',[]).append({'label':label,
                'artifact':name,'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),
                'bytes':path.stat().st_size,'write_seconds':time.monotonic()-started,'utc':utc()})
        binding=PublicExclusiveBinding(types,receipt['sources'],context.get_stage,authority,emit)
        opened_facts,opened_texts=before,before_texts
        write('raw_opened_source_before_factory.json',{'facts':opened_facts,'texts':opened_texts})
        binding.admit()
        factory_facts,factory_texts=source(stage,'after_public_factory')
        expected_texts=dict(opened_texts)
        root_path=str(Path(stage.GetRootLayer().realPath).resolve())
        expected=expected_texts[root_path]
        additions=(('            float physxVehicleController:accelerator = 0\n',
                    '            float physxVehicleController:accelerator = 0\n            float physxVehicleController:brake = 0\n'),
                   ('            float physxVehicleController:brake1 = 0\n',
                    '            float physxVehicleController:brake1 = 0\n            float physxVehicleController:handbrake = 0\n'),
                   ('            float physxVehicleController:steer = 0\n',
                    '            float physxVehicleController:steer = 0\n            float physxVehicleController:steerLeft = 0\n            float physxVehicleController:steerRight = 0\n'))
        for prior,added in additions:
            check('factory_expected_exact_anchor_unique',expected.count(prior)==1,prior)
            expected=expected.replace(prior,added,1)
        expected_texts[root_path]=expected
        other_keys=('edit_target','root','authored_transforms','timeline_playing','iso')
        factory_ok=all(opened_facts[k]==factory_facts[k] for k in other_keys) and factory_facts['timeline_playing'] is False and factory_texts==expected_texts
        changes=[]
        for path in sorted(set(opened_texts)|set(factory_texts)):
            changes.extend(difflib.unified_diff(opened_texts.get(path,'').splitlines(True),factory_texts.get(path,'').splitlines(True),fromfile='raw_opened/'+path,tofile='normal_public_factory/'+path))
        (OUT/'exact_public_factory_source_delta.diff').write_text(''.join(changes))
        write('factory_source_attribution.json',{'raw_before':opened_facts,'raw_after':factory_facts,'only_exact_four_zero_defaults':factory_ok,'expected_comparison_texts':expected_texts,'writer':'Pinned protected StudyService -> PlatformRuntime -> ScenarioManager -> EgoController.__init__83/_zero_controls102-118','actual_USD_mutation_by_QA':'NONE; expected detached strings only, actual source never normalized or rewritten'})
        check('only_exact_public_factory_four_zero_defaults',factory_ok,factory_facts)
        check('disk_exact_after_public_factory',fingerprint.compare(closure)['ok'],fingerprint.compare(closure))
        # Freeze the entire real post-factory canonical source, including all four
        # authored aliases, for strict subsequent paused/XR comparisons.
        before,before_texts=factory_facts,factory_texts
        write('canonical_source_post_factory.json',{'facts':before,'texts':before_texts})
        # Independently bind the ONE approved manifest ego Xform, never either-anchor fallback.
        from llm_pda_simulator.omniverse_world_adapter import load_scene_interface_manifest
        contract=load_scene_interface_manifest(ROOT/'scenes/highway_v4_interface.json')
        ego_roles=[role for role in contract.roles if role.role_id=='ego']
        driver_roles=[role for role in contract.roles if role.role_id=='ego.camera']
        check('manifest_exact_ego_and_driver_roles',len(ego_roles)==len(driver_roles)==1,
              {'ego_count':len(ego_roles),'driver_count':len(driver_roles)})
        anchor_path=ego_roles[0].path;driver_path=driver_roles[0].path
        ego_prim=stage.GetPrimAtPath(anchor_path);driver_prim=stage.GetPrimAtPath(driver_path)
        check('manifest_ego_anchor_validated',ego_roles[0].actor_kind=='ego' and anchor_path==carry.EGO
              and ego_prim and ego_prim.IsActive() and ego_prim.IsDefined() and ego_prim.IsA(UsdGeom.Xform),anchor_path)
        check('manifest_driver_initial_view_validated',driver_roles[0].actor_kind=='camera' and driver_path==carry.DRIVER
              and driver_prim and driver_prim.IsActive() and driver_prim.IsDefined() and driver_prim.IsA(UsdGeom.Camera)
              and driver_prim.GetParent()==ego_prim,driver_path)
        STATE['anchor_contract']={'native_anchor':anchor_path,'initial_view_driver':driver_path,
            'driver_local':str(UsdGeom.Xformable(driver_prim).GetLocalTransformation()),
            'source':'Public pinned scene-interface manifest; no native setters/QA interception'}
        physx=get_physx_interface();timeline=omni.timeline.get_timeline_interface()
        fixture_begin=time.monotonic()
        def hard_guard():
            if time.monotonic()-fixture_begin>=240:raise AssertionError('fixture_hard240')
        def new_context(number):return {'participant_id':'QA_TASK0028_MIGRATION','session_id':RUN,'trial_number':number,'condition_id':'fixed_visual_only'}
        def observe_world(trial):
            cache=UsdGeom.XformCache();driver=stage.GetPrimAtPath(carry.DRIVER)
            iso={'composed':driver.GetAttribute('exposure:iso').Get(),'layer_specs':[{'layer':layer.identifier,'has_default':spec.HasInfo('default'),'default':spec.GetInfo('default')} for layer in stage.GetLayerStack() if (spec:=layer.GetAttributeAtPath(carry.DRIVER+'.exposure:iso')) is not None]}
            check('running_authored_camera_ISO_exact',iso==before['iso'],iso)
            row={'utc':utc(),'trial':plain(trial),'actual_physx':carry.running_body_read(timeline,physx,plain),
                 'stage_mpu':stage.GetMetadata('metersPerUnit'),
                 'iso':iso,'loaded_source_layers':[layer.identifier for layer in stage.GetLayerStack() if layer.realPath and not layer.anonymous],
                 'driver_local':str(UsdGeom.Xformable(driver).GetLocalTransformation()),
                 'driver_usd_world':plain(cache.GetLocalToWorldTransform(driver)),
                 'ego_usd_world':plain(cache.GetLocalToWorldTransform(ego_prim)),
                 'source_edit_target':stage.GetEditTarget().GetLayer().identifier}
            if core.is_xr_enabled():
                # Shipped public XRCore python_api.md172 / wrapper846: USD prim
                # world transform read only; preserve alongside ordinary USD cache.
                matrix=plain(core.get_world_transform_matrix(carry.DRIVER))
                if len(matrix)!=4 or any(len(r)!=4 for r in matrix) or not all(math.isfinite(float(v)) for r in matrix for v in r):
                    raise ValueError('Invalid public XR driver world matrix')
                row['driver_xr_public_world']=matrix
                ego_matrix=plain(core.get_world_transform_matrix(anchor_path))
                if len(ego_matrix)!=4 or any(len(r)!=4 for r in ego_matrix) or not all(math.isfinite(float(v)) for r in ego_matrix for v in r):
                    raise ValueError('Invalid public XR ego world matrix')
                row['ego_xr_public_world']=ego_matrix
                row['native']=native(owner,core,xrs,openxr)
                check('running_candidate_driver_and_anchor_receipts',row['native']['adapter']['driver_path']==driver_path and row['native']['adapter']['anchor_path']==anchor_path,row['native']['adapter'])
                row['scale']=scale_observe(core,xrs,stage,plain,utc)
                check('running_public_scale_readable',not row['scale']['errors'],row['scale']['errors'])
                check('running_manifest_ego_anchor_exact',core.get_stage_anchor_prim_path()==anchor_path,core.get_stage_anchor_prim_path())
                check('running_candidate_count1',all(row['native']['adapter'][k]==1 for k in ('initial_view_attempt_count','initial_view_count','calibration_count')) and row['native']['adapter']['output_confirmed'] is True,row['native']['adapter'])
                check('running_driver_local_exact',row['driver_local']==before['authored_transforms'][carry.DRIVER],row['driver_local'])
                check('running_source_layer_identity',set(row['loaded_source_layers'])==set(xr_pre['layers']),row['loaded_source_layers'])
            hard_guard()
            return row
        # Reuse complete immutable XR-off source/control/sample evidence, no run.
        reuse=json.loads((Path(__file__).parent/'reference_reuse_receipt.json').read_text())
        def reference_record(key):
            row=reuse[key];path=Path(row['path'])
            check('reused_reference_hash_'+key,hashlib.sha256(path.read_bytes()).hexdigest()==row['sha256'],row)
            return json.loads(path.read_text())
        ref_pre=reference_record('reference_prepared');ref_run=reference_record('reference_running')
        emit('reference_reuse',reuse)
        await carry.prepare(binding,ROOT,new_context(2),APP,emit)
        before,before_texts=source(stage,'before_xr_carry');write('canonical_source_before_carry.json',{'facts':before,'texts':before_texts})
        xr_pre=moving.opinions(stage,plain);emit('xr_source_prepared',xr_pre)
        check('same_source_reference_prepared',xr_pre['root']==ref_pre['root'] and xr_pre['edit_target']==ref_pre['edit_target'] and xr_pre['texts']==ref_pre['texts'],{'current':xr_pre['layers'],'reference':ref_pre['layers']})
        original={path:copy.deepcopy(SETTINGS.get(path)) for path in snapshot['resolved_targets']};STATE['settings_before']=plain(original)
        activation=time.monotonic();STATE['activation_request']={'monotonic':activation,'utc':utc(),'bound_seconds':50,'phase':'initial_carry_connection'};save()
        check('public_explicit_start_accepted',owner.start_viewing() is True,None)
        after=collector.snapshot(xrs,SETTINGS,'after_public_start');STATE['resolution_snapshots'].append(after)
        check('native_exact_prevention_false',not collector.native_safety_readbacks(after),after)
        check('public_owned19_locations',set(owner.get_status()['owned_settings'])==set(original),owner.get_status())
        async def output_pair(label,expected_count):
            begin=time.monotonic();requested=False;next_sample=begin
            while time.monotonic()-begin<45:
                await APP.next_update_async();hard_guard()
                now=time.monotonic()
                if now<next_sample:continue
                values=native(owner,core,xrs,openxr);values['phase']=label;STATE['samples'].append(values)
                status=values['adapter']
                check('no_candidate_runtime_error_'+label,not status['runtime_error'] and not status['cleanup_error'],status)
                check('active_native_prevention_'+label,all(values['resolved_vr'][k]['value'] is False and values['resolved_vr'][k]['type']=='bool' for k in ('matteObject/overrideStage','alphaBlend/overrideStage','alphaBlend/translucencyAsOpacityOverride')),values['resolved_vr'])
                if values['session_handle'] and values['xr_enabled'] is True and not (OUT/'native_identity_ready.json').exists():
                    write('native_identity_ready.json',{'run_id':RUN,'activation_request':STATE['activation_request'],'actual':values})
                    write('enabled_graph_actual_session.json',complete_enabled_graph(manager,json.loads((ROOT/'apps/kit1103/application_provenance.json').read_text())))
                head=values['head']
                eligible=values['display_enabled'] is True and status['output_confirmed'] is True and head is not None and head['validity_flags']&3==3 and all(status[k]==expected_count for k in ('initial_view_attempt_count','initial_view_count','calibration_count'))
                if eligible and not requested:
                    facts,texts=source(stage,label+'_paused');same_source(before,facts,before_texts,texts)
                    check('output_candidate_driver_and_anchor_receipts_'+label,status['driver_path']==driver_path and status['anchor_path']==anchor_path,status)
                    emit(label+'_native',values)
                    scale=scale_observe(core,xrs,stage,plain,utc)
                    check('output_scale_readable_'+label,not scale['errors'],scale['errors'])
                    check('output_scale_typed_true_one_'+label,scale['scale/relative']['value'] is True and scale['scale/relative']['type']=='bool' and scale['scale/factor']['value']==1.0 and scale['scale/factor']['type']=='float',scale)
                    check('output_manifest_ego_anchor_'+label,core.get_stage_anchor_prim_path()==anchor_path,core.get_stage_anchor_prim_path())
                    emit(label+'_scale',scale)
                    for eye in ('hmdLeft','hmdRight'):
                        stem=OUT/(label+'_'+eye);core.schedule_capture_display_frame(str(stem),eye,capture_output='color')
                        STATE['capture_requests'].append({'phase':label,'eye':eye,'stem':str(stem),'utc':utc()})
                    requested=True
                if requested and all((OUT/(label+'_'+eye+'.png')).is_file() for eye in ('hmdLeft','hmdRight')):return values
                next_sample=now+.5
            raise AssertionError('Actual output/both-eye pair missing within45s: '+label)
        await output_pair('carry_before',1)
        xr_first,xr_last,xr_samples=await carry.running_interval(binding,new_context(2),APP,timeline,physx,observe_world,emit,check)
        xr_run=moving.opinions(stage,plain);emit('xr_source_running_end',xr_run)
        attribution=moving.attribute(ref_pre,ref_run,xr_pre,xr_run);emit('moving_source_attribution',attribution)
        # Raw identity checks above are live; exact authored-value/writer review
        # is mandatory after exit. This collection cannot issue scoped source PASS.
        STATE['moving_source_review']='PENDING_REVIEW_AFTER_NATIVE_EXIT'
        check('driver_local_camera_unchanged',all(r['driver_local']==xr_first['driver_local'] for r in xr_samples),None)
        check('head_state_stationary_carry',all(r['scale']['head']['physical']['matrix']==xr_first['scale']['head']['physical']['matrix'] for r in xr_samples),None)
        before_eye=xr_first['scale']['left_eye']['virtual_world']['translation'];after_eye=xr_last['scale']['left_eye']['virtual_world']['translation']
        for eye in ('hmdLeft','hmdRight'):
            stem=OUT/('carry_after_'+eye);core.schedule_capture_display_frame(str(stem),eye,capture_output='color')
            STATE['capture_requests'].append({'phase':'carry_after','eye':eye,'stem':str(stem),'utc':utc()})
        capture_begin=time.monotonic()
        while not all((OUT/('carry_after_'+eye+'.png')).is_file() for eye in ('hmdLeft','hmdRight')):
            await APP.next_update_async();hard_guard()
            if time.monotonic()-capture_begin>=10:raise AssertionError('Bounded carried eye capture unavailable')
        # Capture genuine rendered evidence before retaining the unchanged failure criterion.
        check('actual_virtual_eye_travel',before_eye!=after_eye,{'before':before_eye,'after':after_eye,'actual_PhysX_before':xr_first['actual_physx'],'actual_PhysX_after':xr_last['actual_physx'],'interpretation':'Correspondence/image review required; changed values alone are not PASS'})
        STATE['actual_device_identity']=json.loads((OUT/'meta_device_identity.json').read_text()) if (OUT/'meta_device_identity.json').exists() else None
        check('actual_Meta_VR_Glasses_identity',STATE['actual_device_identity'] is not None and STATE['actual_device_identity'].get('verified') is True,STATE['actual_device_identity'])
        STATE['fixture_elapsed']=time.monotonic()-fixture_begin;hard_guard()
        # Existing reviewed explicit restart recipe, reached only after unchanged carry predicates.
        last_public_trial=await carry.ordinary_abort(binding,APP,emit)
        before,before_texts=source(stage,'after_carry_ordinary_abort_before_stop')
        write('canonical_source_after_carry_abort_before_stop.json',{'facts':before,'texts':before_texts})
        pending=owner.stop_viewing('QA ordinary public carry ABORT boundary')
        if pending is not None:await asyncio.wait_for(asyncio.shield(pending),timeout=30)
        check('inactive_after_carry_ABORT',core.is_xr_enabled() is False,core.is_xr_enabled())
        check('settings19_typed_restored_after_carry',all(SETTINGS.get(p)==original[p] and type(SETTINGS.get(p)) is type(original[p]) for p in original),None)
        check('ownership_cleared_before_reconnect',not any(owner.get_status()[key] for key in
              ('viewing','stopping','owned_anchor','owned_profile','owned_settings','cleanup_error')),owner.get_status())
        facts,texts=source(stage,'after_first_carry_stop');same_source(before,facts,before_texts,texts)
        write('canonical_source_after_first_carry_stop.json',{'facts':facts,'texts':texts})
        # Only ordinary existing simulator reset; no raw source restoration/normalization.
        binding.control('reset_trial');await updates(3)
        before,before_texts=source(stage,'before_explicit_reconnect')
        write('canonical_source_before_reconnect.json',{'facts':before,'texts':before_texts})
        activation=time.monotonic()
        STATE['activation_request']={'monotonic':activation,'utc':utc(),'bound_seconds':50,'phase':'explicit_reconnect'}
        check('explicit_reconnect_start',owner.start_viewing() is True,None)
        await output_pair('reconnect',2)
        reconnect_named=named_callback_snapshot(callback_streams,carb.events.ISubscription,utc)
        check('reconnect_same_three_named_callbacks_no_duplicates',reconnect_named['captured'] and all(row['named_count']==1 for row in reconnect_named['rows']),reconnect_named)
        STATE['fixture_elapsed']=time.monotonic()-fixture_begin;hard_guard()
        check('genuine_carry_and_reconnect_eye_files',all((OUT/(label+'_'+eye+'.png')).is_file() for label in ('carry_before','carry_after','reconnect') for eye in ('hmdLeft','hmdRight')),STATE['capture_requests'])
        STATE['status']='CARRY_RECONNECT_COLLECTED_PENDING_ATTRIBUTION_IMAGE_LOG_PROCESS_REVIEW'
    except Exception as exc:
        exit_code=1;STATE['status']='FAIL_DIAGNOSTIC';STATE['exceptions'].append({'phase':'runtime','type':type(exc).__name__,'message':str(exc),'traceback':traceback.format_exc()})
        # Record errors without delaying the ordinary native stop request.
    finally:
        if binding is not None and binding.service is not None:
            try:
                last_public_trial=await carry.ordinary_abort(binding,APP,emit)
                cleanup_record('actual_public_logger_after_abort',last_public_trial,last_public_trial['logger']['active'] is False)
                # Ordinary driving/ABORT source values remain separately reviewable.
                # Freeze correctly timed complete paused source for XR-stop-only guards.
                snap,texts=source(stage,'after_driving_abort_before_xr_stop')
                write('canonical_source_after_driving_abort.json',{'facts':snap,'texts':texts})
                emit('after_driving_abort_source',moving.opinions(stage,plain))
                check('paused_abort_protected_camera_ISO_edit',snap['timeline_playing'] is False and snap['iso']==before['iso'] and snap['edit_target']==before['edit_target'] and snap['root']==before['root'] and snap['authored_transforms'][carry.DRIVER]==before['authored_transforms'][carry.DRIVER],snap)
                before,before_texts=snap,texts
                STATE['moving_source_review']='PENDING_REVIEW_AFTER_NATIVE_EXIT'
            except Exception as exc:cleanup_record('ordinary_public_abort_observation',{'type':type(exc).__name__,'message':str(exc)},False)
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
                    snap,texts=source(stage,'after_stop');write('canonical_source_after_stop.json',{'facts':snap,'texts':texts});same_source(before,snap,before_texts,texts)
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
        if binding is not None and binding.service is None:
            cleanup_record('public_QA_service_not_created',{'factory_attempted':binding.factory_attempted,'reason':'Admission failed before factory'},not binding.factory_attempted)
            binding=None
        if binding is not None:
            try:
                manager_stream=[('update',APP.get_update_event_stream(),'LLM-PDA Scenario Manager M8')]
                before_manager=named_callback_snapshot(manager_stream,carb.events.ISubscription,utc)
                def service_release_reader():
                    return {'named':named_callback_snapshot(manager_stream,carb.events.ISubscription,utc),'logger_after_ordinary_abort_before_shutdown':last_public_trial['logger'] if last_public_trial else None,'status':binding.service.status().to_dict(),
                            'worker_scope':'Selected fixed provider; no external transport configured/created by this fixture. No general private worker-count claim.'}
                def final_source_reader():
                    facts,texts=source(stage,'after_service_shutdown')
                    write('canonical_source_after_service_shutdown.json',{'facts':facts,'texts':texts})
                    same_source(before,facts,before_texts,texts)
                    return facts
                def owner_meta_reader():
                    import subprocess
                    from owner_process_path import read_path
                    p=subprocess.run(['powershell','-NoProfile','-Command',"Get-CimInstance Win32_Process -Filter 'ProcessId=27884' | Select-Object ProcessId,ExecutablePath,@{N='CreationDate';E={$_.CreationDate.ToString('o')}} | ConvertTo-Json -Compress"],capture_output=True,text=True,timeout=5)
                    if p.returncode:raise RuntimeError(p.stderr)
                    value=json.loads(p.stdout) if p.stdout.strip() else None
                    if value and value['CreationDate']=='2026-10-03T18:34:44.0260680-07:00' and value['ExecutablePath'] is None:value['public_path_read']=read_path(27884);value['ExecutablePath']=value['public_path_read']['path']
                    return value
                records=binding.teardown({'project_callbacks_workers_logger_released':(service_release_reader,lambda v:v['named']['captured'] and v['named']['named_total']==0 and v['logger_after_ordinary_abort_before_shutdown'] is not None and v['logger_after_ordinary_abort_before_shutdown']['active'] is False and v['status']['closed'] is True and v['status']['manager_attached'] is False),'source_after_shutdown':(final_source_reader,lambda v:True),'disk_closure_after_shutdown':(lambda:fingerprint.compare(closure),lambda v:v['ok']),'owner_meta_preserved':(owner_meta_reader,lambda v:v is not None and v['ProcessId']==27884 and v['CreationDate']=='2026-10-03T18:34:44.0260680-07:00' and v['ExecutablePath'] is not None and Path(v['ExecutablePath']).resolve()==Path('D:/MetaXR/MetaXRSimulator.exe').resolve())})
                cleanup_record('public_QA_service_all_independent_cleanup_records',records,all(row['status']=='PASS' for row in records))
                after_manager=named_callback_snapshot(manager_stream,carb.events.ISubscription,utc)
                cleanup_record('public_QA_service_named_callback_release',{'before':before_manager,'after':after_manager},before_manager['captured'] and after_manager['captured'] and after_manager['named_total']==0)
            except Exception as exc:cleanup_record('public_QA_service_teardown',{'type':type(exc).__name__,'message':str(exc)},False)
        if closure is not None:cleanup_read('source_disk_frozen_closure',lambda:fingerprint.compare(closure),lambda v:v['ok'])
        if stage is not None:
            try:
                result=await asyncio.wait_for(context.close_stage_async(),timeout=30);cleanup_record('stage_close',result,context.get_stage() is None)
            except Exception as exc:cleanup_record('stage_close',{'type':type(exc).__name__,'message':str(exc)},False)
        if STATE['status']=='RUNNING':STATE['status']='SCALE_OUTPUT_SMOKE_PENDING_IMAGE_UI_LOG_AND_PROCESS_GATES'
        save()  # Full detached report before the small actual-call interval; never in shutdown callbacks.
        receipt={'run_id':RUN,'monotonic':time.monotonic(),'utc':utc(),'requested_exit_code':exit_code}
        write('app_quit_call_begin.json',receipt)
        receipt['actual_call_before_monotonic']=time.monotonic();receipt['actual_call_before_utc']=utc()
        APP.post_quit(exit_code)
        receipt['actual_call_return_monotonic']=time.monotonic();receipt['actual_call_return_utc']=utc()
        write('app_quit_call_return.json',receipt)
asyncio.ensure_future(run())
