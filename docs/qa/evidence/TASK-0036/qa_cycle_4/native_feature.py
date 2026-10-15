"""Task9 QA-only native observer and finite public PC action driver."""
import asyncio,hashlib,json,os,runpy,time,traceback
from pathlib import Path
ROOT=Path(os.environ['LLMPDA_XR_DEMO_ROOT']);OUT=Path(os.environ['TASK36_QA_OUT'])
runpy.run_path(str(ROOT/'tools/xr_demo_kit_bootstrap.py'),run_name='__main__')
import omni.kit.app,omni.usd,omni.timeline
from pxr import UsdGeom
from omni.kit.xr.core import XRCore
APP=omni.kit.app.get_app();archives=[];actions=[]
EARLY=ROOT/'docs/qa/evidence/TASK-0028/owner_override_5_20261004/qa/early_tor_1/early_tor_fixture.json'
EARLY_SHA='4995f0847781c07cb4df471c636c973df63aba05ba09ada45dc8aa5ae3fd93a2'
assert hashlib.sha256(EARLY.read_bytes()).hexdigest()==EARLY_SHA
def save(name,value):(OUT/name).write_text(json.dumps(value,indent=2,default=str)+'\n')
async def update(n=1):
    for _ in range(n):await asyncio.wait_for(APP.next_update_async(),15)
def snapshot(service,stage,owner):
    from llmpda_xr_participant.extension import get_media_status,get_media_diagnostics,get_warning_view_status
    cache=UsdGeom.XformCache();core=XRCore.get_singleton();head=core.get_input_device('/user/head')
    return {'at':time.time(),'state':service.status().state.value,'event_sequence':service.status().event_sequence,
        'trial':service.trial_status(),'preparation':service.preparation_status(),'timeline':omni.timeline.get_timeline_interface().is_playing(),
        'positions':{p:list(cache.GetLocalToWorldTransform(stage.GetPrimAtPath(p)).ExtractTranslation()) for p in ('/World/WizardVehicle1/Vehicle','/World/DrivingDemo/CenterFrontVehicle')},
        'xr_enabled':core.is_xr_enabled(),'xr_display':core.is_xr_display_enabled(),'head_validity':int(head.get_pose_desc().validity_flags) if head else None,
        'media':get_media_status(),'media_diagnostics':get_media_diagnostics(),'warning_view':get_warning_view_status(),'visual':service.visual_presentation(),
        'control_connected':owner.sessions.current is not None,'control_generation':owner.sessions.generation,
        'control_sequence':owner.sessions.current.sequence if owner.sessions.current is not None else None,
        'control_request_count':len(owner.sessions.current.ids) if owner.sessions.current is not None else 0,
        'control_counts':dict(owner.server.counts)}
async def media_ready(service,stage,owner):
    from omni.kit.viewport.utility import get_active_viewport
    from llmpda_xr_participant.extension import get_media_status,get_media_diagnostics
    until=time.monotonic()+30;updates=0
    while time.monotonic()<until:
        await update();updates+=1
        core=XRCore.get_singleton();view=get_active_viewport(usd_context_name='')
        status=get_media_status();diagnostic=get_media_diagnostics()
        target=bool(view and view.usd_context is omni.usd.get_context() and view.usd_context.get_stage() is stage and view.frame_info.get('viewport_handle') is not None)
        if updates>=20 and core.is_xr_enabled() and target and status['profile_owned'] and not status['failed'] and not status['stopping'] and not diagnostic['cleanup_failed'] and diagnostic['scene_admitted']:
            return {'passed':True,'updates':updates,'xr_enabled':True,'render_target_valid':True,'media':status,'diagnostic':diagnostic,'state':service.status().state.value,'at':time.time()}
    raise AssertionError('bounded_actual_native_media_ready')
async def media_disabled():
    until=time.monotonic()+30
    while time.monotonic()<until:
        await update()
        if not XRCore.get_singleton().is_xr_enabled():return
    raise AssertionError('bounded_native_media_disable')
def archive(service):
    for key in ('last_saved_csv','last_saved_events'):
        value=service.trial_status()['logger'].get(key)
        if not value or any(r['source']==value for r in archives):continue
        p=Path(value);raw=p.read_bytes();dest=OUT/('trial-'+p.name)
        with dest.open('xb') as f:f.write(raw)
        archives.append({'source':value,'copy':dest.name,'sha256':hashlib.sha256(raw).hexdigest()})
    save('scientific-logs.json',archives)
async def main():
    service=None;failed=False;finished=False;trial_index=0;context=None
    try:
        until=time.monotonic()+330
        while not (OUT/'begin.json').exists() and time.monotonic()<until:await update()
        assert (OUT/'begin.json').exists(),'ready_before_browser'
        from llm_pda_simulator.extension import get_existing_study_service
        from llm_pda_simulator.xr_command_audit import xr_audit_owner_status
        service,stage=get_existing_study_service();owner=xr_audit_owner_status().owner
        assert service is not None and owner is not None and owner.host.service is service
        baseline=snapshot(service,stage,owner);assert baseline['state']=='empty' and not baseline['timeline']
        save('native-ready.json',baseline)
        sequence=1;last=0;playing_since=None
        with (OUT/'samples.jsonl').open('x') as f:
            while not finished:
                await update()
                if omni.timeline.get_timeline_interface().is_playing():
                    if playing_since is None:playing_since=time.monotonic()
                    assert time.monotonic()-playing_since<140 and service.trial_status()['time_s']<60,'bounded_trial'
                else:playing_since=None
                now=time.monotonic()
                if now-last>=.25:
                    row=snapshot(service,stage,owner);f.write(json.dumps(row,default=str)+'\n');f.flush();save('current.json',row);last=now
                    if not row['trial']['logger']['active']:archive(service)
                path=OUT/f'action-{sequence:03}.json'
                if not path.exists():continue
                command=json.loads(path.read_text());assert set(command)=={'action','label'}
                action=command['action'];assert action in ('snapshot','select_no_warning','select_visual_audio','select_early_tor','prepare','start','reset','abort','control_loss','media_loss','media_restore','await_complete','finish')
                before=snapshot(service,stage,owner);result={'sequence':sequence,**command,'before':before}
                if action.startswith('select_'):
                    trial_index+=1;assert trial_index<=6 and not before['timeline']
                    name='no_warning_control' if action=='select_no_warning' else 'fixed_visual_audio'
                    scenario=json.loads((EARLY if action=='select_early_tor' else ROOT/'scenarios/m8_condition_demo.json').read_text());condition=json.loads((ROOT/f'conditions/{name}.json').read_text())
                    context={'participant_id':'QA36_FEATURE_'+os.environ['LLMPDA_XR_DEMO_RUN_ID'],'session_id':'cycle4_native_media','trial_number':trial_index,'condition_id':condition['condition_id']}
                    prepared=service.prepare_trial(scenario,condition,runtime_mode='VALIDATION');assert prepared[0],prepared
                elif action=='prepare':
                    assert context is not None;value=service.prepare_warning(context);assert value['status']=='PREPARED',value
                elif action=='start':service.run(context)
                elif action=='reset':service.reset()
                elif action=='abort':service.abort()
                elif action=='control_loss':
                    # Existing gateway public invalidation path; no service/trial mutation.
                    owner.dispatcher.invalidate()
                elif action=='media_loss':
                    XRCore.get_singleton().request_disable_profile();await media_disabled()
                elif action=='media_restore':
                    assert not XRCore.get_singleton().is_xr_enabled(),'restore_requires_disabled_profile'
                    XRCore.get_singleton().request_enable_profile('vr')
                    result['readiness']=await media_ready(service,stage,owner)
                elif action=='await_complete':
                    samples=[];until=time.monotonic()+90
                    while time.monotonic()<until:
                        await update();row=snapshot(service,stage,owner);samples.append(row)
                        if row['trial']['state']=='COMPLETE':break
                    save(f'completion-{sequence:03}.json',samples)
                    assert samples and samples[-1]['trial']['state']=='COMPLETE','early_tor_natural_completion'
                    assert not samples[-1]['timeline'] and not samples[-1]['trial']['logger']['active'],'completion_stops_and_finalizes'
                    assert any(s['visual'] and s['visual']['visible'] and s['warning_view']['visible'] for s in samples),'native_warning_visible'
                    assert any((s['trial']['hmi'].get('last_warning') or {}).get('backend_status',{}).get('auditory_tone') is True for s in samples),'actual_audio_backend_success'
                    assert not samples[-1]['warning_view']['visible'],'completed_warning_cleared'
                elif action=='finish':finished=True
                await update(3);result['after']=snapshot(service,stage,owner);result['passed']=True
                if action in ('control_loss','media_loss','media_restore','snapshot'):
                    assert result['after']['state']==before['state'],'loss_no_trial_transition'
                archive(service);actions.append(result);save(f'action-{sequence:03}-result.json',result);sequence+=1
        assert all(hashlib.sha256(Path(r['source']).read_bytes()).hexdigest()==r['sha256'] for r in archives),'saved_logs_preserved'
    except asyncio.CancelledError:
        save('observer-cancelled.json',{'at':time.time(),'expected_during_owned_shutdown':True});raise
    except Exception:
        failed=True;save('native-failure.json',{'traceback':traceback.format_exc(),'at':time.time()})
    finally:
        if service is not None:
            try:
                if omni.timeline.get_timeline_interface().is_playing():service.abort();await update(3)
                archive(service)
            except Exception:failed=True;save('observer-cleanup-failure.json',{'traceback':traceback.format_exc()})
        save('native-result.json',{'failed':failed,'finished':finished,'at':time.time(),'actions_executed':len(actions)})
asyncio.ensure_future(main())

