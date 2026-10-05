"""Reuse public reader/media helpers; remove retired/private observer assumptions."""
from pathlib import Path
import ast,json,hashlib
HERE=Path(__file__).resolve().parent;ROOT=Path('D:/ov/LLM-PDA-Simulator')
OLD=ROOT/'docs/qa/evidence/TASK-0028/qa_repair_1/acceptance'
OUT=HERE/'meta_visible_diagnostic_1';OUT.mkdir(exist_ok=True)
for name in ('collector.py','collect_meta.py'):(OUT/name).write_bytes((OLD/name).read_bytes())
prefix=(OLD/'meta_smoke_probe.py').read_text().split('async def run():',1)[0]
prefix=prefix.replace("'timeline_playing':omni.timeline.get_timeline_interface().is_playing()}", "'timeline_playing':omni.timeline.get_timeline_interface().is_playing(),'iso':{'composed':stage.GetPrimAtPath('/World/WizardVehicle1/Vehicle/DriverCamera').GetAttribute('exposure:iso').Get(),'layer_specs':[{'layer':layer.identifier,'has_default':spec.HasInfo('default'),'default':spec.GetInfo('default')} for layer in stage.GetLayerStack() if (spec:=layer.GetAttributeAtPath('/World/WizardVehicle1/Vehicle/DriverCamera.exposure:iso')) is not None]}}")
prefix=prefix.replace("keys=('source_serializations','edit_target','root','authored_transforms','timeline_playing')", "keys=('source_serializations','edit_target','root','authored_transforms','timeline_playing','iso')")
body='''async def run():
    owner=core=xrs=stage=None;before=before_texts=closure=None;original={};exit_code=0
    manager=APP.get_extension_manager();context=omni.usd.get_context()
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
        activation=time.monotonic();STATE['activation_request']={'monotonic':activation,'utc':utc(),'bound_seconds':50};save()
        accepted=owner.start_viewing()
        after=collector.snapshot(xrs,SETTINGS,'after_public_start');STATE['resolution_snapshots'].append(after);save()
        check('public_explicit_start_accepted',accepted is True,accepted)
        check('native_exact_prevention_false',not collector.native_safety_readbacks(after),after)
        check('public_owned19_locations',set(owner.get_status()['owned_settings'])==set(original),owner.get_status())
        next_sample=activation
        while time.monotonic()-activation<49:
            await APP.next_update_async();now=time.monotonic()
            if now<next_sample:continue
            snap,texts=source(stage,'active_'+str(len(STATE['samples'])));same_source(before,snap,before_texts,texts)
            values=native(owner,core,xrs,openxr);values.update(source=snap,elapsed_since_activation=now-activation)
            STATE['samples'].append(values);save()
            check('active_native_override_false',all(values['resolved_vr'][k]['value'] is False and values['resolved_vr'][k]['type']=='bool' for k in ('matteObject/overrideStage','alphaBlend/overrideStage','alphaBlend/translucencyAsOpacityOverride')),values['resolved_vr'])
            check('public_candidate_no_runtime_cleanup_error',not owner.get_status()['runtime_error'] and not owner.get_status()['cleanup_error'],owner.get_status())
            if values['display_enabled'] is True and values['session_handle']!=0 and owner.get_status()['calibration_count']==1 and not STATE['capture_requests']:
                for eye in ('hmdLeft','hmdRight'):
                    path=OUT/eye;core.schedule_capture_display_frame(str(path),eye,capture_output='color')
                    STATE['capture_requests'].append({'eye':eye,'stem':str(path),'utc':utc()})
                write('native_display_ready.json',{'run_id':RUN,'activation_request':STATE['activation_request'],'actual':values});save()
            next_sample=now+0.5
            if (OUT/'external_stop.json').exists():break
        STATE['active_end_elapsed']=time.monotonic()-activation;save()
        check('bounded_active50',STATE['active_end_elapsed']<=50,STATE['active_end_elapsed'])
        check('actual_native_output_and_calibration',bool(STATE['capture_requests']),STATE['samples'][-1] if STATE['samples'] else None)
        check('both_eye_png_files',all((OUT/(eye+'.png')).is_file() for eye in ('hmdLeft','hmdRight')),[p.name for p in OUT.glob('*.png')])
    except Exception as exc:
        exit_code=1;STATE['status']='FAIL_DIAGNOSTIC';STATE['exceptions'].append({'phase':'runtime','type':type(exc).__name__,'message':str(exc),'traceback':traceback.format_exc()});save()
        carb.log_error('TASK0028_META_VISIBLE_DIAGNOSTIC_FAILURE '+traceback.format_exc())
    finally:
        if owner is not None:
            try:
                STATE['native_disable_request']={'utc':utc(),'monotonic':time.monotonic()};save()
                pending=owner.stop_viewing('QA bounded visible-output diagnostic end')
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
                manager.set_extension_enabled_immediate(manager.get_enabled_extension_id('llmpda.xr.meta_simulator'),False)
                public=owner.get_status();STATE['candidate_release']={'before_count':prior,'after_count':public['subscription_count'],'singleton_none':candidate.get_active_instance() is None}
                cleanup_record('public_candidate_callbacks_release',STATE['candidate_release'],prior==3 and public['subscription_count']==0 and candidate.get_active_instance() is None)
            except Exception as exc:cleanup_record('candidate_disable',{'type':type(exc).__name__,'message':str(exc)},False)
        if closure is not None:cleanup_read('source_disk_frozen_closure',lambda:fingerprint.compare(closure),lambda v:v['ok'])
        if stage is not None:
            try:
                result=await asyncio.wait_for(context.close_stage_async(),timeout=30);cleanup_record('stage_close',result,context.get_stage() is None)
            except Exception as exc:cleanup_record('stage_close',{'type':type(exc).__name__,'message':str(exc)},False)
        if STATE['status']=='RUNNING':STATE['status']='PASS_DIAGNOSTIC_NATIVE_PENDING_REAL_MEDIA_REVIEW'
        STATE['app_quit_request']={'monotonic':time.monotonic(),'utc':utc(),'exit_code':exit_code};save();APP.post_quit(exit_code)
asyncio.ensure_future(run())
'''
probe=prefix+body;ast.parse(probe);(OUT/'meta_visible_probe.py').write_text(probe,encoding='utf-8')
wrapper=(HERE/'run_desktop_smoke_owner_r8.py').read_text(encoding='utf-8')
wrapper=wrapper.replace('import uuid','import uuid\nimport threading\nfrom collect_meta import collect')
wrapper=wrapper.replace('from tools import launch_kit1103 as launcher','from tools import launch_kit1103 as migration, launch_meta_xr_simulator as launcher')
wrapper=wrapper.replace("tier1_path=HERE/'tier1_profile1_summary.json'","tier1_path=HERE.parent/'tier1_profile1_summary.json'")
wrapper=wrapper.replace("out=HERE/'desktop_smoke'/run","out=HERE/'runs'/run")
wrapper=wrapper.replace("    launcher.validate_receipt(KIT)\n    command=launcher.build_command(KIT,'desktop')", "    runtime=launcher.validate_inputs(KIT,launcher.DEFAULT_RUNTIME_MANIFEST,ROOT/'scenes/highway_v4_interface.json')\n    command=launcher.build_command(KIT,ROOT/'scenes/highway_v4_interface.json',migration_receipt=migration.DEFAULT_RECEIPT)")
wrapper=wrapper.replace("HERE/'desktop_smoke_probe_owner_r5.py'","HERE/'meta_visible_probe.py'")
wrapper=wrapper.replace('env=launcher.build_child_environment(parent_env)','env=launcher.build_child_environment(runtime,parent_env)').replace('profile=launcher.prepare_profile()','profile=migration.prepare_profile()').replace('profile/launcher.PROFILE_MARKER','profile/migration.PROFILE_MARKER')
wrapper=wrapper.replace("'environment_overrides':{'OMNICLIENT_HUB_MODE':'disabled'}","'environment_overrides':{k:env[k] for k in ('OMNICLIENT_HUB_MODE','XR_RUNTIME_JSON')}")
wrapper=wrapper.replace("start=time.monotonic();last_inventory=0;observed=set()", "start=time.monotonic();last_inventory=0;observed=set();meta_thread=None")
wrapper=wrapper.replace("            evidence_path=out/'native_evidence.json'", "            if meta_thread is None and (out/'native_display_ready.json').exists():\n                meta_thread=threading.Thread(target=collect,args=(out,),daemon=True);meta_thread.start()\n            evidence_path=out/'native_evidence.json'")
ast.parse(wrapper);(OUT/'run_meta_visible.py').write_text(wrapper,encoding='utf-8')
(OUT/'diagnostic_preparation.json').write_text(json.dumps({'scope':'Owner-approved early visible-output diagnostic, not final acceptance; full scientific/head/driver/edge regression remains pending','public_only':'current get_active_instance/get_status/start_viewing/stop_viewing/XRCore/XRSettings/OpenXR public wrapper; no profiler/private release fields/retired constants','bounds':'native50s, one actualdisplayTrue eye pair, public correlated Meta10s30fps record, stop300updates30s, all owned quit+30s','source':'strict full source serialization/ISO/editTarget/ego-camera across XR; no desktop presentation exception','probe_sha256':hashlib.sha256(probe.encode()).hexdigest(),'wrapper_sha256':hashlib.sha256(wrapper.encode()).hexdigest(),'native_launched':False},indent=2),encoding='utf-8')
