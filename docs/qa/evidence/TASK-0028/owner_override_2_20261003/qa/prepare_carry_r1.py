"""QA-file-only composition of reviewed carry readers and current native entry."""
from pathlib import Path
import ast,difflib,hashlib,json,shutil
ROOT=Path('D:/ov/LLM-PDA-Simulator')
BASE=ROOT/'docs/qa/evidence/TASK-0028/owner_override_2_20261003/qa'
OLD=BASE/'scale_shutdown_smoke_1';NEW=BASE/'carry_reconnect_1'
for name in ('run_meta_visible.py','collector.py','scale_readonly.py','callback_snapshot.py','collect_identity.py','collect_layer.py','graph_readonly.py','owner_process_path.py'):
    shutil.copyfile(OLD/name,NEW/name)
shutil.copyfile(ROOT/'docs/qa/evidence/TASK-0028/qa_repair_2/kit1103_preparation/public_exclusive_binding_r2.py',NEW/'public_exclusive_binding_r2.py')
source=(OLD/'meta_visible_probe.py').read_text()
source=source.replace('from scale_readonly import observe as scale_observe','from scale_readonly import observe as scale_observe\nimport carry_controls_readonly as carry\nimport moving_source_readonly as moving\nfrom public_exclusive_binding_r2 import PublicExclusiveBinding')
source=source.replace('owner=core=xrs=stage=None;before=before_texts=closure=None;original={};exit_code=0','owner=core=xrs=stage=binding=None;before=before_texts=closure=None;original={};exit_code=0')
start=source.index('        activation=time.monotonic();')
end=source.index('    except Exception as exc:\n        exit_code=1;',start)
block=r'''        # Exclusive public baseline control recipe, no UI/service duplication.
        from llm_pda_simulator.scenario_editor import ScenarioEditor
        from llm_pda_simulator.study_service import StudyService
        from llm_pda_simulator.platform_runtime import PlatformRuntime
        from llm_pda_simulator.scenario_manager import ScenarioManager
        from omni.physx.scripts.ifaces import get_physx_interface
        types={'editor':ScenarioEditor,'service':StudyService,'runtime':PlatformRuntime,'manager':ScenarioManager}
        receipt=json.loads((Path(__file__).parent/'public_binding_receipt.json').read_text())
        authority=dict(receipt['authority'],run_id=RUN)
        def emit(label,value):
            STATE.setdefault('public_control_records',[]).append({'label':label,'value':plain(value),'utc':utc()})
            write(label+'.json',value)
        binding=PublicExclusiveBinding(types,receipt['sources'],context.get_stage,authority,emit)
        binding.admit()
        factory_facts,factory_texts=source(stage,'after_public_factory')
        same_source(before,factory_facts,before_texts,factory_texts)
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
                 'source_edit_target':stage.GetEditTarget().GetLayer().identifier}
            if core.is_xr_enabled():
                row['native']=native(owner,core,xrs,openxr)
                row['scale']=scale_observe(core,xrs,stage,plain,utc)
                check('running_public_scale_readable',not row['scale']['errors'],row['scale']['errors'])
                check('running_driver_anchor_exact',core.get_stage_anchor_prim_path()==carry.DRIVER,core.get_stage_anchor_prim_path())
                check('running_candidate_count1',all(row['native']['adapter'][k]==1 for k in ('initial_view_attempt_count','initial_view_count','calibration_count')) and row['native']['adapter']['output_confirmed'] is True,row['native']['adapter'])
                check('running_driver_local_exact',row['driver_local']==before['authored_transforms'][carry.DRIVER],row['driver_local'])
                check('running_source_layer_identity',set(row['loaded_source_layers'])==set(xr_pre['layers']),row['loaded_source_layers'])
            hard_guard()
            return row
        await carry.prepare(binding,ROOT,new_context(1),APP,emit)
        ref_pre=moving.opinions(stage,plain);emit('reference_source_prepared',ref_pre)
        ref_first,ref_last,ref_samples=await carry.running_interval(binding,new_context(1),APP,timeline,physx,observe_world,emit,check)
        ref_run=moving.opinions(stage,plain);emit('reference_source_running_end',ref_run)
        ref_abort=await carry.ordinary_abort(binding,APP,emit)
        binding.control('reset_trial');await updates(3)
        emit('reference_reset_source',moving.opinions(stage,plain))
        check('reference_clock_reset',binding.read('trial_status')['time_s']==0.0,binding.read('trial_status'))
        # Same saved definitions and ordinary control provenance, fresh trial2.
        await carry.prepare(binding,ROOT,new_context(2),APP,emit)
        before,before_texts=source(stage,'before_xr_carry');write('canonical_source_before_carry.json',{'facts':before,'texts':before_texts})
        xr_pre=moving.opinions(stage,plain);emit('xr_source_prepared',xr_pre)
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
                    emit(label+'_native',values)
                    scale=scale_observe(core,xrs,stage,plain,utc)
                    check('output_scale_readable_'+label,not scale['errors'],scale['errors'])
                    check('output_scale_typed_true_one_'+label,scale['scale/relative']['value'] is True and scale['scale/relative']['type']=='bool' and scale['scale/factor']['value']==1.0 and scale['scale/factor']['type']=='float',scale)
                    check('output_driver_anchor_'+label,core.get_stage_anchor_prim_path()==carry.DRIVER,core.get_stage_anchor_prim_path())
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
        check('no_new_xr_only_source_opinions',attribution['no_new_xr_only_fields'],attribution)
        check('driver_local_camera_unchanged',all(r['driver_local']==xr_first['driver_local'] for r in xr_samples),None)
        check('head_state_stationary_carry',all(r['scale']['head']['physical']['matrix']==xr_first['scale']['head']['physical']['matrix'] for r in xr_samples),None)
        before_eye=xr_first['scale']['left_eye']['virtual_world']['translation'];after_eye=xr_last['scale']['left_eye']['virtual_world']['translation']
        check('actual_virtual_eye_travel',before_eye!=after_eye,{'before':before_eye,'after':after_eye,'actual_PhysX_before':xr_first['actual_physx'],'actual_PhysX_after':xr_last['actual_physx'],'interpretation':'Correspondence/image review required; changed values alone are not PASS'})
        for eye in ('hmdLeft','hmdRight'):
            stem=OUT/('carry_after_'+eye);core.schedule_capture_display_frame(str(stem),eye,capture_output='color')
            STATE['capture_requests'].append({'phase':'carry_after','eye':eye,'stem':str(stem),'utc':utc()})
        capture_begin=time.monotonic()
        while not all((OUT/('carry_after_'+eye+'.png')).is_file() for eye in ('hmdLeft','hmdRight')):
            await APP.next_update_async();hard_guard()
            if time.monotonic()-capture_begin>=10:raise AssertionError('Bounded carried eye capture unavailable')
        emit('xr_abort',await carry.ordinary_abort(binding,APP,emit))
        pending=owner.stop_viewing('QA ordinary public carry ABORT boundary')
        if pending is not None:await asyncio.wait_for(asyncio.shield(pending),timeout=30)
        check('inactive_after_carry_ABORT',core.is_xr_enabled() is False,core.is_xr_enabled())
        check('settings19_restored_after_carry',{p:SETTINGS.get(p) for p in original}==original,None)
        # Normal reset provides paused reconnect guard; never rewrite source directly.
        binding.control('reset_trial');await updates(3)
        before,before_texts=source(stage,'before_explicit_reconnect');write('canonical_source_before_reconnect.json',{'facts':before,'texts':before_texts})
        activation=time.monotonic();check('explicit_reconnect_start',owner.start_viewing() is True,None)
        await output_pair('reconnect',2)
        STATE['fixture_elapsed']=time.monotonic()-fixture_begin;hard_guard()
        check('genuine_carry_and_reconnect_eye_files',all((OUT/(label+'_'+eye+'.png')).is_file() for label in ('carry_before','carry_after','reconnect') for eye in ('hmdLeft','hmdRight')),STATE['capture_requests'])
        STATE['actual_device_identity']=json.loads((OUT/'meta_device_identity.json').read_text()) if (OUT/'meta_device_identity.json').exists() else None
        check('actual_Meta_VR_Glasses_identity',STATE['actual_device_identity'] is not None and STATE['actual_device_identity'].get('verified') is True,STATE['actual_device_identity'])
        STATE['status']='CARRY_RECONNECT_COLLECTED_PENDING_ATTRIBUTION_IMAGE_LOG_PROCESS_REVIEW'
'''
source=source[:start]+block+source[end:]
# Native stop remains before QA-created service release; collect independent actual
# public manager status/named callback/logger evidence without private introspection.
needle="        if closure is not None:cleanup_read('source_disk_frozen_closure'"
pos=source.index(needle)
service_cleanup=r'''        if binding is not None:
            try:
                manager_stream=[('update',APP.get_update_event_stream(),'LLM-PDA Scenario Manager M8')]
                before_manager=named_callback_snapshot(manager_stream,carb.events.ISubscription,utc)
                last_public_trial=binding.service.trial_status() if binding.service is not None else None
                def service_release_reader():
                    return {'named':named_callback_snapshot(manager_stream,carb.events.ISubscription,utc),'logger_after_ordinary_abort_before_shutdown':last_public_trial['logger'] if last_public_trial else None,'status':binding.service.status().to_dict(),
                            'worker_scope':'Selected fixed provider; no external transport configured/created by this fixture. No general private worker-count claim.'}
                def final_source_reader():
                    facts,texts=source(stage,'after_service_shutdown');same_source(before,facts,before_texts,texts)
                    write('canonical_source_after_service_shutdown.json',{'facts':facts,'texts':texts})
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
'''
source=source[:pos]+service_cleanup+source[pos:]
(NEW/'meta_visible_probe.py').write_text(source)
(NEW/'meta_visible_probe.py.diff').write_text(''.join(difflib.unified_diff((OLD/'meta_visible_probe.py').read_text().splitlines(True),source.splitlines(True),fromfile='reviewed_smoke',tofile='carry_r1')))
classes={'editor':('scenario_editor','ScenarioEditor'),'service':('study_service','StudyService'),'runtime':('platform_runtime','PlatformRuntime'),'manager':('scenario_manager','ScenarioManager')}
sources={}
for role,(module,cls) in classes.items():
    path=ROOT/'extension/llm_pda.simulator/llm_pda_simulator'/(module+'.py')
    sources[role]={'module':'llm_pda_simulator.'+module,'class':cls,'path':str(path),'sha256':hashlib.sha256(path.read_bytes()).hexdigest()}
authority={key:True for key in ('execution_dispatched','fresh_supplemental_gate_verified','phaseB_identity_verified','exclusive_no_ui_actions_approved','legacy_absence_verified','logging_subtree_approved')}
# Boolean receipt records approved Root plan only after actual outer dispatch;
# standalone core cannot cause runtime execution. Wrapper separately checks154.
authority['approved_configured_log_root']='C:/Users/Dhru/LLM_PDA_Simulator_Data/experiments'
(NEW/'public_binding_receipt.json').write_text(json.dumps({'authority':authority,'sources':sources,'execution':'PREPARED_NO_LAUNCH; final Root approval and wrapper admission required'},indent=2))
rows=[]
for path in NEW.glob('*.py'):
    ast.parse(path.read_text(),filename=str(path))
    rows.append({'path':str(path),'sha256':hashlib.sha256(path.read_bytes()).hexdigest()})
(NEW/'preparation_checkpoint.json').write_text(json.dumps({'status':'PREPARED_NO_NATIVE_EXECUTION','syntax_only':True,'files':rows},indent=2))
print(json.dumps({'status':'PREPARED_NO_EXECUTION','probe_sha256':hashlib.sha256(source.encode()).hexdigest(),'files':len(rows)}))
