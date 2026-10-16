"""Exact admitted saved-case desktop baseline. No XR/input/source setters."""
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
from graph_readonly import complete_enabled_graph
from callback_snapshot import snapshot as named_callback_snapshot
import carry_controls_readonly as carry
from public_exclusive_binding_r2 import PublicExclusiveBinding
from saved_case_semantics import CASES,run_case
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


def protected_iso(stage,raw):
    # Only the exact public stage session layer is the approved renderer domain.
    # Any other layer's ISO opinion remains in the strict protected comparison.
    session_id=stage.GetSessionLayer().identifier
    return {'composed':raw['composed'],'layer_specs':[row for row in raw['layer_specs'] if row['layer']!=session_id]}

def renderer_values():
    keys=('/app/hydra/renderSettings/saveUsdAttributes','/app/hydra/renderSettings/readUsdAttributes','/app/hydra/renderSettings/useFabricAttributes','/rtx/post/tonemap/filmIso')
    return {key:{'value':plain(SETTINGS.get(key)),'type':type(SETTINGS.get(key)).__name__} for key in keys}

def record_layer_domains(stage,label):
    # Full raw source texts already remain in source(); preserve every runtime
    # layer separately, without treating every anonymous layer as renderer-owned.
    session=stage.GetSessionLayer();number=len(STATE.get('layer_domain_records',[]))+1
    name='runtime_layers_'+str(number).zfill(3)+'_'+label+'.json'
    if (OUT/name).exists():raise AssertionError('Runtime layer evidence already exists')
    layers=[{'identifier':layer.identifier,'real_path':layer.realPath,'anonymous':layer.anonymous,'is_exact_session':layer.identifier==session.identifier,'text':layer.ExportToString()} for layer in stage.GetLayerStack()]
    write(name,{'label':label,'utc':utc(),'exact_session_layer':session.identifier,'layers':layers,'renderer_values':renderer_values(),
                'ownership':'Only exact stage session render opinions admitted by desktopFalse design; other runtime opinions require independent attribution, not an anonymous-layer waiver.'})
    record={'artifact':name,'sha256':hashlib.sha256((OUT/name).read_bytes()).hexdigest(),'exact_session_layer':session.identifier}
    STATE.setdefault('layer_domain_records',[]).append(record)
    return record

def source(stage,label):
    texts={}
    for layer in stage.GetLayerStack():
        if layer.realPath and not layer.anonymous:
            texts[str(Path(layer.realPath).resolve())]=layer.ExportToString()
    facts={'label':label,'utc':utc(),'source_serializations':{p:hashlib.sha256(t.encode()).hexdigest() for p,t in texts.items()},'edit_target':stage.GetEditTarget().GetLayer().identifier,'root':stage.GetRootLayer().identifier,'authored_transforms':{p:str(UsdGeom.Xformable(stage.GetPrimAtPath(p)).GetLocalTransformation()) for p in ['/World/WizardVehicle1/Vehicle','/World/WizardVehicle1/Vehicle/DriverCamera']},'timeline_playing':omni.timeline.get_timeline_interface().is_playing(),'iso':{'composed':stage.GetPrimAtPath('/World/WizardVehicle1/Vehicle/DriverCamera').GetAttribute('exposure:iso').Get(),'layer_specs':[{'layer':layer.identifier,'has_default':spec.HasInfo('default'),'default':spec.GetInfo('default')} for layer in stage.GetLayerStack() if (spec:=layer.GetAttributeAtPath('/World/WizardVehicle1/Vehicle/DriverCamera.exposure:iso')) is not None]}}
    facts['protected_iso']=protected_iso(stage,facts['iso'])
    facts['runtime_layer_record']=record_layer_domains(stage,label)
    return facts,texts
def same_source(before,current,before_texts,current_texts):
    keys=('source_serializations','edit_target','root','authored_transforms','timeline_playing','protected_iso')
    same=all(before[k]==current[k] for k in keys) and current['timeline_playing'] is False
    if not same:
        write('source_failure_'+current['label']+'.json',{'before':before,'current':current,'before_texts':before_texts,'current_texts':current_texts})
        diffs=[]
        for p in sorted(set(before_texts)|set(current_texts)):
            diffs.extend(difflib.unified_diff(before_texts.get(p,'').splitlines(True),current_texts.get(p,'').splitlines(True),fromfile='before/'+p,tofile=current['label']+'/'+p))
        (OUT/('source_failure_'+current['label']+'.diff')).write_text(''.join(diffs),encoding='utf-8')
    check('source_immutable_'+current['label'],same,current)


async def updates(n):
    for _ in range(n):await APP.next_update_async()

async def run():
    stage=binding=None;before=before_texts=closure=None;last_public_trial=None;exit_code=0
    manager=APP.get_extension_manager();context=omni.usd.get_context()
    lifecycle();save()
    def cleanup_record(name,value,passed):
        nonlocal exit_code
        STATE.setdefault('cleanup',[]).append({'name':name,'passed':passed,'observed':plain(value),'utc':utc()})
        if not passed:exit_code=1;STATE['status']='FAIL_BASELINE'
    def cleanup_read(name,action,predicate=lambda value:True):
        try:
            value=action();cleanup_record(name,value,predicate(value))
        except Exception as exc:cleanup_record(name,{'type':type(exc).__name__,'message':str(exc)},False)
    try:
        await updates(10)
        check('normal_desktop_no_XR_adapter',not manager.get_enabled_extension_id('llmpda.xr.meta_simulator') and not manager.get_enabled_extension_id('llmpda.xr.streaming'),None)
        check('desktop_effective_source_routing_false',SETTINGS.get('/app/hydra/renderSettings/saveUsdAttributes') is False,SETTINGS.get('/app/hydra/renderSettings/saveUsdAttributes'))
        check('protected_eco_true',SETTINGS.get('/rtx/ecoMode/enabled') is True,SETTINGS.get('/rtx/ecoMode/enabled'))
        STATE['runtime_identity']={'version':APP.get_kit_version(),'hash':APP.get_kit_version_hash(),'python':list(sys.version_info[:3])}
        check('same_approved1103_runtime',STATE['runtime_identity']=={'version':'110.3.0+feature.371399.00c488ae.gl','hash':'00c488ae','python':[3,12,13]},STATE['runtime_identity'])
        timeline=omni.timeline.get_timeline_interface();timeline.stop();await updates(3)
        result=await context.open_stage_async(str(ROOT/'scenes/highway_v4_physics.usda'));check('scene_open',result[0] is True,result)
        await updates(10);stage=context.get_stage()
        closure=fingerprint.freeze(ROOT/'scenes/highway_v4_physics.usda',ROOT/'scenes/highway_v4_interface.json')
        write('source_closure_before.json',closure)
        loaded=fingerprint.inspect_loaded_stage(closure,stage);write('source_loaded_before.json',loaded)
        check('source_closure_UsdUtils_agrees',loaded['closure_agrees'],loaded)
        before,before_texts=source(stage,'opened_before_factory')
        write('canonical_source_opened.json',{'facts':before,'texts':before_texts})
        check('authored_ISO100_before',before['iso']['composed']==100.0 and any(r['has_default'] and r['default']==100.0 for r in before['iso']['layer_specs']),before['iso'])
        STATE['complete_enabled_graph']=complete_enabled_graph(manager,json.loads((ROOT/'apps/kit1103/application_provenance.json').read_text()))
        write('complete_enabled_graph.json',STATE.pop('complete_enabled_graph'))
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
        other_keys=('edit_target','root','authored_transforms','timeline_playing','protected_iso')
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

        from llm_pda_simulator.condition_model import normalize_condition
        from llm_pda_simulator.scenario_model import normalize_scenario
        physx=get_physx_interface();timeline=omni.timeline.get_timeline_interface()
        fixture=json.loads((Path(__file__).parent/'saved_fixture_receipt.json').read_text())
        raw_indices=SETTINGS.get('/llmpdaTask3Qa/caseIndices')
        case_indices=json.loads(raw_indices) if type(raw_indices) is str else plain(raw_indices)
        STATE['case_index_argument']={'raw_type':type(raw_indices).__name__,'raw':plain(raw_indices)}
        check('only_exact_admitted_unique_case_indices',type(case_indices) is list and len(set(case_indices))==len(case_indices) and all(type(v) is int and 0<=v<len(CASES) for v in case_indices) and bool(case_indices),case_indices)
        STATE['case_indices']=case_indices;fixture_start=time.monotonic()
        expected_iso=copy.deepcopy(before['protected_iso']);expected_local=before['authored_transforms'][carry.DRIVER]
        expected_layers=set(before_texts);expected_edit=before['edit_target'];expected_root=before['root']
        from llm_pda_simulator.omniverse_world_adapter import load_scene_interface_manifest
        traffic_roles=[role for role in load_scene_interface_manifest(ROOT/'scenes/highway_v4_interface.json').roles if role.actor_kind=='traffic']
        expected_traffic={name:'/World/DrivingDemo/'+name for name in ('CenterFrontVehicle','CenterRearVehicle','LeftFrontVehicle','LeftRearVehicle','RightFrontVehicle','RightRearVehicle')}
        check('exact_manifest_six_traffic_roots',len(traffic_roles)==6 and {role.role_id:role.path for role in traffic_roles}==expected_traffic,expected_traffic)
        check('all_declared_traffic_roots_exist',all(stage.GetPrimAtPath(path) and stage.GetPrimAtPath(path).IsDefined() and stage.GetPrimAtPath(path).IsA(UsdGeom.Xform) for path in expected_traffic.values()),expected_traffic)
        def source_capture(label):
            check('effective_routing_false_'+label,SETTINGS.get('/app/hydra/renderSettings/saveUsdAttributes') is False,renderer_values())
            facts,texts=source(stage,label)
            # Complete raw texts precede any raising assertion; never rewrite USD.
            name='raw_source_'+str(len(STATE.get('source_boundaries',[]))+1).zfill(3)+'_'+label+'.json'
            if (OUT/name).exists():raise AssertionError('Source artifact already exists: '+name)
            write(name,{'facts':facts,'texts':texts})
            reference={'artifact':name,'sha256':hashlib.sha256((OUT/name).read_bytes()).hexdigest(),'facts':facts}
            STATE.setdefault('source_boundaries',[]).append(reference)
            check('source_protected_camera_ISO_edit_identity_'+label,facts['protected_iso']==expected_iso and facts['authored_transforms'][carry.DRIVER]==expected_local and facts['edit_target']==expected_edit and facts['root']==expected_root and set(texts)==expected_layers,reference)
            check('source_disk_exact_'+label,fingerprint.compare(closure)['ok'],None)
            return reference
        def world(playing):
            if time.monotonic()-fixture_start>=3000:raise AssertionError('fixture_native3000')
            check('effective_routing_false_bounded_world',SETTINGS.get('/app/hydra/renderSettings/saveUsdAttributes') is False,None)
            driver=stage.GetPrimAtPath(carry.DRIVER);cache=UsdGeom.XformCache()
            iso={'composed':driver.GetAttribute('exposure:iso').Get(),'layer_specs':[{'layer':layer.identifier,'has_default':spec.HasInfo('default'),'default':spec.GetInfo('default')} for layer in stage.GetLayerStack() if (spec:=layer.GetAttributeAtPath(carry.DRIVER+'.exposure:iso')) is not None]}
            local=str(UsdGeom.Xformable(driver).GetLocalTransformation())
            check('bounded_world_ISO_camera_edit_identity',protected_iso(stage,iso)==expected_iso and local==expected_local and stage.GetEditTarget().GetLayer().identifier==expected_edit and {str(Path(layer.realPath).resolve()) for layer in stage.GetLayerStack() if layer.realPath and not layer.anonymous}==expected_layers,{'iso':iso,'driver_local':local})
            row={'utc':utc(),'timeline_playing':timeline.is_playing(),'stage_mpu':stage.GetMetadata('metersPerUnit'),'iso':iso,'driver_local':local,'ego_usd_world':plain(cache.GetLocalToWorldTransform(stage.GetPrimAtPath(carry.EGO))),'driver_usd_world':plain(cache.GetLocalToWorldTransform(driver)),
                 'traffic_usd_world':{path:plain(cache.GetLocalToWorldTransform(stage.GetPrimAtPath(path))) for path in expected_traffic.values()}}
            if playing:row['actual_physx']=carry.running_body_read(timeline,physx,plain)
            else:row['actual_physx']={'status':'NOT_EXECUTED','reason':'Paused; do not initialize physics or query uninitialized body'}
            return row

        def first_boundary(label):
            driver=stage.GetPrimAtPath(carry.DRIVER)
            iso={'composed':driver.GetAttribute('exposure:iso').Get(),'layer_specs':[{'layer':layer.identifier,'has_default':spec.HasInfo('default'),'default':spec.GetInfo('default')} for layer in stage.GetLayerStack() if (spec:=layer.GetAttributeAtPath(carry.DRIVER+'.exposure:iso')) is not None]}
            STATE.setdefault('first_transition_iso',[]).append({'label':label,'utc':utc(),'monotonic':time.monotonic(),'raw_iso':iso,'protected_iso':protected_iso(stage,iso),'exact_session_layer':stage.GetSessionLayer().identifier,'trial_time_s':binding.read('trial_status')['time_s'],'timeline_playing':timeline.is_playing(),'renderer_values':renderer_values(),'driver_local':str(UsdGeom.Xformable(driver).GetLocalTransformation()),'edit_target':stage.GetEditTarget().GetLayer().identifier})
            # Primitive in-memory receipts only; no full save or serialization.
            check('first_transition_protected_ISO_'+label,protected_iso(stage,iso)==expected_iso and SETTINGS.get('/app/hydra/renderSettings/saveUsdAttributes') is False,STATE['first_transition_iso'][-1])

        async def desktop_capture():
            receipt={'request_utc':utc(),'method':'public viewport.utility.capture_viewport_to_file + wait_for_result(completion_frames=30)','status':'NOT_CAPTURED'}
            try:
                from omni.kit.viewport.utility import get_active_viewport,capture_viewport_to_file
                viewport=get_active_viewport()
                if viewport is None or viewport.stage is not stage:raise RuntimeError('No active viewport for exact current stage')
                receipt.update(render_product_path=str(viewport.render_product_path),resolution=plain(viewport.resolution),usd_context_name=viewport.usd_context_name)
                path=OUT/'ordinary_desktop_color.png'
                if path.exists():raise AssertionError('Capture output already exists')
                capture=capture_viewport_to_file(viewport,file_path=str(path))
                receipt['public_result']=plain(await asyncio.wait_for(capture.wait_for_result(completion_frames=30),timeout=8))
                receipt.update(completed_utc=utc(),file_exists=path.is_file(),path=str(path))
                if path.is_file():receipt.update(status='COLLECTED_PENDING_VISUAL_REVIEW',sha256=hashlib.sha256(path.read_bytes()).hexdigest())
            except Exception as exc:receipt['observation_error']={'type':type(exc).__name__,'message':str(exc)}
            emit('ordinary_desktop_color_capture',receipt)

        STATE['completed_cases']=[]
        for index in case_indices:
            # Each finished case owns an immutable checkpoint; raw records still
            # require independent log/source value review before case PASS.
            row=await run_case(binding,index,ROOT,OUT,RUN,fixture['input_hashes'],APP,timeline,emit,check,source_capture,world,normalize_condition,normalize_scenario,first_boundary if index==0 else None,desktop_capture if index==case_indices[0] else None)
            name='case_'+str(index+1).zfill(2)+'_collected.json'
            if (OUT/name).exists():raise AssertionError('Case checkpoint already exists')
            write(name,row);STATE['completed_cases'].append(row);save()
            print('TASK0028_SAVED_CASE_COLLECTED '+json.dumps(row),flush=True)
        STATE['status']='SAVED_CASES_COLLECTED_PENDING_VALUE_LOG_NATIVE_PROCESS_REVIEW'
    except Exception as exc:
        exit_code=1;STATE['status']='FAIL_BASELINE';STATE['exceptions'].append({'phase':'runtime','type':type(exc).__name__,'message':str(exc),'traceback':traceback.format_exc()})
    finally:
        if binding is not None and binding.service is not None:
            try:
                last_public_trial=await carry.ordinary_abort(binding,APP,emit)
                cleanup_record('ordinary_public_ABORT_logger_inactive',last_public_trial,last_public_trial['logger']['active'] is False)
                before,before_texts=source(stage,'after_case_ABORT_before_service_shutdown')
                write('canonical_source_before_service_shutdown.json',{'facts':before,'texts':before_texts})
            except Exception as exc:cleanup_record('ordinary_public_ABORT',{'type':type(exc).__name__,'message':str(exc)},False)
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
        cleanup_read('effective_routing_false_after_service',lambda:SETTINGS.get('/app/hydra/renderSettings/saveUsdAttributes'),lambda value:value is False)
        if closure is not None:cleanup_read('source_disk_frozen_closure',lambda:fingerprint.compare(closure),lambda v:v['ok'])
        if stage is not None:
            try:
                result=await asyncio.wait_for(context.close_stage_async(),timeout=30);cleanup_record('stage_close',result,context.get_stage() is None)
            except Exception as exc:cleanup_record('stage_close',{'type':type(exc).__name__,'message':str(exc)},False)

        save()  # Detached full report BEFORE actual quit marker, never in callbacks.
        receipt={'run_id':RUN,'monotonic':time.monotonic(),'utc':utc(),'requested_exit_code':exit_code}
        write('app_quit_call_begin.json',receipt)
        receipt['actual_call_before_monotonic']=time.monotonic();receipt['actual_call_before_utc']=utc()
        APP.post_quit(exit_code)
        receipt['actual_call_return_monotonic']=time.monotonic();receipt['actual_call_return_utc']=utc()
        write('app_quit_call_return.json',receipt)
asyncio.ensure_future(run())
