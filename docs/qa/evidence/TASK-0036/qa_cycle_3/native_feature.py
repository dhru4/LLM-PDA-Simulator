"""Task9 QA-only native observer and finite public PC action driver."""
import asyncio,hashlib,json,os,runpy,time,traceback
from pathlib import Path
ROOT=Path(os.environ['LLMPDA_XR_DEMO_ROOT']);OUT=Path(os.environ['TASK36_QA_OUT'])
runpy.run_path(str(ROOT/'tools/xr_demo_kit_bootstrap.py'),run_name='__main__')
import omni.kit.app,omni.usd,omni.timeline
from pxr import UsdGeom
from omni.kit.xr.core import XRCore
APP=omni.kit.app.get_app();archives=[];actions=[]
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
        'control_connected':owner.sessions.current is not None,'control_generation':owner.sessions.generation,'control_counts':dict(owner.server.counts)}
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
                action=command['action'];assert action in ('snapshot','select_no_warning','select_visual_audio','prepare','start','reset','abort','control_loss','media_loss','finish')
                before=snapshot(service,stage,owner);result={'sequence':sequence,**command,'before':before}
                if action.startswith('select_'):
                    trial_index+=1;assert trial_index<=6 and not before['timeline']
                    name='no_warning_control' if action=='select_no_warning' else 'fixed_visual_audio'
                    scenario=json.loads((ROOT/'scenarios/m8_condition_demo.json').read_text());condition=json.loads((ROOT/f'conditions/{name}.json').read_text())
                    context={'participant_id':'QA36_FEATURE_'+os.environ['LLMPDA_XR_DEMO_RUN_ID'],'session_id':'cycle3_native_media','trial_number':trial_index,'condition_id':condition['condition_id']}
                    prepared=service.prepare_trial(scenario,condition,runtime_mode='VALIDATION');assert prepared[0],prepared
                elif action=='prepare':
                    assert context is not None;value=service.prepare_warning(context);assert value['status']=='PREPARED',value
                elif action=='start':service.run(context)
                elif action=='reset':service.reset()
                elif action=='abort':service.abort()
                elif action=='control_loss':
                    # Existing gateway public invalidation path; no service/trial mutation.
                    owner.dispatcher.invalidate()
                elif action=='media_loss':XRCore.get_singleton().request_disable_profile()
                elif action=='finish':finished=True
                await update(3);result['after']=snapshot(service,stage,owner);result['passed']=True
                if action in ('control_loss','media_loss','snapshot'):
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

