"""File-only composition of previously reviewed QA helpers. Never launches Kit."""
import ast, difflib, hashlib, json, shutil
from pathlib import Path

ROOT=Path('D:/ov/LLM-PDA-Simulator')
HERE=Path(__file__).resolve().parent
OLD=HERE.parent/'moving_ego_acceptance_4'
text=(OLD/'meta_visible_probe.py').read_text(encoding='utf-8')
if (HERE/'prepared_checkpoint.json').exists():
    backup=HERE/('preparation_predecessor_'+str(1+len(list(HERE.glob('preparation_predecessor_*')))))
    backup.mkdir(exist_ok=False)
    for name in ('saved_cases_probe.py','run_saved_cases.py','prepared_checkpoint.json','saved_fixture_receipt.json','saved_cases_probe.diff','run_saved_cases.diff'):
        shutil.copyfile(HERE/name,backup/name)
prefix=text[:text.index('def native(')]
for line in ('import collector\n','from scale_readonly import observe as scale_observe\n','import moving_source_readonly as moving\n'):
    prefix=prefix.replace(line,'')
prefix=prefix.replace('"""Bounded public native Task3 smoke. No source authoring or vendor control."""','"""Exact admitted saved-case desktop baseline. No XR/input/source setters."""')
prefix=prefix.replace('from public_exclusive_binding_r2 import PublicExclusiveBinding','from public_exclusive_binding_r2 import PublicExclusiveBinding\nfrom saved_case_semantics import CASES,run_case')
factory=text[text.index('        # Exclusive public baseline control recipe'):text.index('        # Independently bind the ONE approved manifest ego Xform')]
cleanup=text[text.index('        if binding is not None and binding.service is None:'):text.index("        if STATE['status']=='RUNNING':")]
cleanup=cleanup.replace("                emit('after_driving_abort_source',moving.opinions(stage,plain))\n",'')
outer=r'''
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
        check('desktop_original_source_routing_true',SETTINGS.get('/app/hydra/renderSettings/saveUsdAttributes') is True,SETTINGS.get('/app/hydra/renderSettings/saveUsdAttributes'))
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
'''
body=r'''
        from llm_pda_simulator.condition_model import normalize_condition
        from llm_pda_simulator.scenario_model import normalize_scenario
        physx=get_physx_interface();timeline=omni.timeline.get_timeline_interface()
        fixture=json.loads((Path(__file__).parent/'saved_fixture_receipt.json').read_text())
        raw_indices=SETTINGS.get('/llmpdaTask3Qa/caseIndices')
        case_indices=json.loads(raw_indices) if type(raw_indices) is str else plain(raw_indices)
        STATE['case_index_argument']={'raw_type':type(raw_indices).__name__,'raw':plain(raw_indices)}
        check('only_exact_admitted_unique_case_indices',type(case_indices) is list and len(set(case_indices))==len(case_indices) and all(type(v) is int and 0<=v<len(CASES) for v in case_indices) and bool(case_indices),case_indices)
        STATE['case_indices']=case_indices;fixture_start=time.monotonic()
        expected_iso=copy.deepcopy(before['iso']);expected_local=before['authored_transforms'][carry.DRIVER]
        expected_layers=set(before_texts);expected_edit=before['edit_target'];expected_root=before['root']
        from llm_pda_simulator.omniverse_world_adapter import load_scene_interface_manifest
        traffic_roles=[role for role in load_scene_interface_manifest(ROOT/'scenes/highway_v4_interface.json').roles if role.actor_kind=='traffic']
        expected_traffic={name:'/World/DrivingDemo/'+name for name in ('CenterFrontVehicle','CenterRearVehicle','LeftFrontVehicle','LeftRearVehicle','RightFrontVehicle','RightRearVehicle')}
        check('exact_manifest_six_traffic_roots',len(traffic_roles)==6 and {role.role_id:role.path for role in traffic_roles}==expected_traffic,expected_traffic)
        check('all_declared_traffic_roots_exist',all(stage.GetPrimAtPath(path) and stage.GetPrimAtPath(path).IsDefined() and stage.GetPrimAtPath(path).IsA(UsdGeom.Xform) for path in expected_traffic.values()),expected_traffic)
        def source_capture(label):
            facts,texts=source(stage,label)
            # Complete raw texts precede any raising assertion; never rewrite USD.
            name='raw_source_'+str(len(STATE.get('source_boundaries',[]))+1).zfill(3)+'_'+label+'.json'
            if (OUT/name).exists():raise AssertionError('Source artifact already exists: '+name)
            write(name,{'facts':facts,'texts':texts})
            reference={'artifact':name,'sha256':hashlib.sha256((OUT/name).read_bytes()).hexdigest(),'facts':facts}
            STATE.setdefault('source_boundaries',[]).append(reference)
            check('source_protected_camera_ISO_edit_identity_'+label,facts['iso']==expected_iso and facts['authored_transforms'][carry.DRIVER]==expected_local and facts['edit_target']==expected_edit and facts['root']==expected_root and set(texts)==expected_layers,reference)
            check('source_disk_exact_'+label,fingerprint.compare(closure)['ok'],None)
            return reference
        def world(playing):
            if time.monotonic()-fixture_start>=3000:raise AssertionError('fixture_native3000')
            driver=stage.GetPrimAtPath(carry.DRIVER);cache=UsdGeom.XformCache()
            iso={'composed':driver.GetAttribute('exposure:iso').Get(),'layer_specs':[{'layer':layer.identifier,'has_default':spec.HasInfo('default'),'default':spec.GetInfo('default')} for layer in stage.GetLayerStack() if (spec:=layer.GetAttributeAtPath(carry.DRIVER+'.exposure:iso')) is not None]}
            local=str(UsdGeom.Xformable(driver).GetLocalTransformation())
            check('bounded_world_ISO_camera_edit_identity',iso==expected_iso and local==expected_local and stage.GetEditTarget().GetLayer().identifier==expected_edit and {str(Path(layer.realPath).resolve()) for layer in stage.GetLayerStack() if layer.realPath and not layer.anonymous}==expected_layers,{'iso':iso,'driver_local':local})
            row={'utc':utc(),'timeline_playing':timeline.is_playing(),'stage_mpu':stage.GetMetadata('metersPerUnit'),'iso':iso,'driver_local':local,'ego_usd_world':plain(cache.GetLocalToWorldTransform(stage.GetPrimAtPath(carry.EGO))),'driver_usd_world':plain(cache.GetLocalToWorldTransform(driver)),
                 'traffic_usd_world':{path:plain(cache.GetLocalToWorldTransform(stage.GetPrimAtPath(path))) for path in expected_traffic.values()}}
            if playing:row['actual_physx']=carry.running_body_read(timeline,physx,plain)
            else:row['actual_physx']={'status':'NOT_EXECUTED','reason':'Paused; do not initialize physics or query uninitialized body'}
            return row
        STATE['completed_cases']=[]
        for index in case_indices:
            # Each finished case owns an immutable checkpoint; raw records still
            # require independent log/source value review before case PASS.
            row=await run_case(binding,index,ROOT,OUT,RUN,fixture['input_hashes'],APP,timeline,emit,check,source_capture,world,normalize_condition,normalize_scenario)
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
'''
tail=r'''
        save()  # Detached full report BEFORE actual quit marker, never in callbacks.
        receipt={'run_id':RUN,'monotonic':time.monotonic(),'utc':utc(),'requested_exit_code':exit_code}
        write('app_quit_call_begin.json',receipt)
        receipt['actual_call_before_monotonic']=time.monotonic();receipt['actual_call_before_utc']=utc()
        APP.post_quit(exit_code)
        receipt['actual_call_return_monotonic']=time.monotonic();receipt['actual_call_return_utc']=utc()
        write('app_quit_call_return.json',receipt)
asyncio.ensure_future(run())
'''
probe=prefix+outer+factory+body+cleanup+tail
(HERE/'saved_cases_probe.py').write_text(probe,encoding='utf-8')
for name in ('carry_controls_readonly.py','callback_snapshot.py','graph_readonly.py','public_exclusive_binding_r2.py','public_binding_receipt.json','owner_process_path.py'):
    shutil.copyfile(OLD/name,HERE/name)
# Explicit read-only input list includes only the previously admitted cases.
scenarios=('ego_automation_test','perception_ttc_test','example_lead_vehicle','m5_event_demo','m5_event_demo_v2','m6_logging_demo','m7_hmi_demo','m8_condition_demo')
paths=['scenarios/'+s+'.json' for s in scenarios]+['conditions/'+s+'.json' for s in ('fixed_visual_only','fixed_audio_only','fixed_visual_audio','no_warning_control')]
hashes={p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in paths}
prior_inputs=json.loads((ROOT/'docs/qa/evidence/TASK-0028/qa_repair_3/preparation/fixture_input_hashes.json').read_text())
prior_hashes={row['path']:row['sha256'] for row in prior_inputs['rows']}
assert all(prior_hashes[path]==value for path,value in hashes.items()),'Previously admitted saved input changed'
fixture={'status':'PREPARATION_ONLY_NOT_EXECUTION_AUTHORITY','input_hashes':hashes,'case_indices':list(range(12)),
 'controls':['prepare_trial','prepare_warning','run','complete_trial','reset_trial','abort_trial'],
 'readers':['status','trial_status','preparation_status','warning_preparation_sources'],
 'authority':'Root admitted exact11 saved cases +m7 explicitly selected Condition retained by subsequent rawNone; no C/P/L',
 'bounds':{'per_case_run_wall':180,'per_case_simulation':120,'per_case_updates':18000,'per_case_samples':2048,'warning_preparation_wall':30,'warning_preparation_updates':300,'native_proposal':3000,'wrapper_proposal':3060},
 'assertion_provenance':{'conditions':'condition_model.normalize_condition +public warning_preparation_sources','scenario':'scenario_model.normalize_scenario +public warning_preparation_sources','scheduler':'event_scheduler trigger predicates and one-shot logger scheduler_event records','HMI':'hmi.py192-275 actual execution fields; backend success distinct from intended WarningPlan','reset':'ScenarioManager.reset_all +public trial_status','shutdown':'public StudyService.shutdown/status +exact named callback absence +source after shutdown +natural exit0/owned endpoints absent30s'},
 'numeric_equivalence':'No exact historical matched-frame trajectory available; do not invent tolerance or assert full numerical equivalence','audio':'Actual backend result only; no heard-audio claim'}
(HERE/'saved_fixture_receipt.json').write_text(json.dumps(fixture,indent=2),encoding='utf-8')
wrapper=(OLD/'run_meta_visible.py').read_text(encoding='utf-8')
wrapper=wrapper.replace('import threading\n','').replace('from collect_identity import collect_identity\n','').replace('from collect_layer import collect_layer\n','')
wrapper=wrapper.replace('from tools import launch_kit1103 as migration, launch_meta_xr_simulator as launcher','from tools import launch_kit1103 as launcher\nmigration=launcher')
wrapper=wrapper.replace("if len(sys.argv)!=2:raise RuntimeError('Fresh Root161 readiness receipt required; no historical154 admission')","if len(sys.argv)!=3:raise RuntimeError('Root161 receipt +explicit admitted case-index JSON required')\n    indices=json.loads(sys.argv[2]);assert type(indices) is list and indices and len(set(indices))==len(indices) and all(type(v) is int and 0<=v<12 for v in indices)")
a=wrapper.index('    expected_local=');b=wrapper.index('    root_gate_sha256=',a)
local_names=('saved_cases_probe.py','saved_case_semantics.py','saved_fixture_receipt.json','carry_controls_readonly.py','callback_snapshot.py','graph_readonly.py','public_exclusive_binding_r2.py','public_binding_receipt.json','owner_process_path.py')
local={name:hashlib.sha256((HERE/name).read_bytes()).hexdigest() for name in local_names}
wrapper=wrapper[:a]+'    expected_local='+repr(local)+"\n    assert all((HERE/name).is_file() and hashlib.sha256((HERE/name).read_bytes()).hexdigest()==expected for name,expected in expected_local.items())\n"+wrapper[b:]
a=wrapper.index('    runtime=launcher.validate_inputs(');b=wrapper.index('    shared_before=',a)
wrapper=wrapper[:a]+"    command=launcher.build_command(KIT)\n    command.extend(['--/log/file='+str(out/'kit_run.log'),'--/llmpdaTask3Qa/out='+str(out),'--/llmpdaTask3Qa/caseIndices='+json.dumps(indices),'--exec',str(HERE/'saved_cases_probe.py')])\n"+wrapper[b:]
wrapper=wrapper.replace('env=launcher.build_child_environment(runtime,parent_env)','env=launcher.build_child_environment(parent_env)')
wrapper=wrapper.replace("for k in ('OMNICLIENT_HUB_MODE','XR_RUNTIME_JSON')","for k in ('OMNICLIENT_HUB_MODE',)")
wrapper=wrapper.replace('MOVING_EGO_ANCHOR_CANDIDATE_ACCEPTANCE; actual Root161 readiness and independent affected QA','CURRENT_DESKTOP_SAVED_MIGRATION_CASES; actual Root161 readiness and independent affected QA; prior completed cases not replayed')
wrapper=wrapper.replace('last_inventory=0;observed=set();meta_thread=None;identity_thread=None;layer_thread=None','last_inventory=0;observed=set()')
wrapper=wrapper.replace('time.monotonic()-start<420','time.monotonic()-start<3060')
a=wrapper.index('            if identity_thread is None');b=wrapper.index("            marker=out/'app_quit_call_begin.json'",a);wrapper=wrapper[:a]+wrapper[b:]
a=wrapper.index('        if identity_thread is not None:');b=wrapper.index('        print(json.dumps({k:wrapper[k]',a);wrapper=wrapper[:a]+wrapper[b:]
(HERE/'run_saved_cases.py').write_text(wrapper,encoding='utf-8')
for name in ('saved_cases_probe.py','run_saved_cases.py','saved_case_semantics.py'):
    ast.parse((HERE/name).read_text(encoding='utf-8'));compile((HERE/name).read_text(encoding='utf-8'),str(HERE/name),'exec')
(HERE/'saved_cases_probe.diff').write_text(''.join(difflib.unified_diff(text.splitlines(True),probe.splitlines(True),fromfile='reviewed_carry_probe',tofile='saved_case_desktop_only_probe')),encoding='utf-8')
(HERE/'run_saved_cases.diff').write_text(''.join(difflib.unified_diff((OLD/'run_meta_visible.py').read_text().splitlines(True),wrapper.splitlines(True),fromfile='reviewed_carry_wrapper',tofile='saved_case_desktop_only_wrapper')),encoding='utf-8')
checkpoint={name:hashlib.sha256((HERE/name).read_bytes()).hexdigest() for name in (*local_names,'run_saved_cases.py')}
(HERE/'prepared_checkpoint.json').write_text(json.dumps({'status':'PREPARED_NOT_LAUNCHED','files':checkpoint,'static_parse':'PASS','launch_proposal':'Python312 -B run_saved_cases.py <actual Root161 pre_qa_moving_anchor_1.json> "[0,1,2,3,4,5,6,7,8,9,10,11]"','bounds_require_Root_review':fixture['bounds']},indent=2),encoding='utf-8')
print(json.dumps(checkpoint,indent=2))
