"""Task37 finite projection observer; native closure remains normal operator action."""
import asyncio
import hashlib
import json
import os
from pathlib import Path
import runpy
import sys
import time
import weakref

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
OUT = Path(os.environ['TASK37_QA_OUT'])
sys.path.insert(0, str(HERE))
from evidence_writer import EvidenceWriter


# Reuse the exact normal bootstrap; only the --exec composition is diagnostic.
runpy.run_path(str(ROOT / 'tools/xr_demo_kit_bootstrap.py'), run_name='__main__')
import omni.kit.app
import omni.timeline
import omni.usd
from omni.kit.xr.core import XRCore
from pxr import UsdGeom

APP = omni.kit.app.get_app()


async def main():
    writer = EvidenceWriter(OUT)
    failure = None
    record_ref = None
    namespace = system_path = None
    stop_started = None
    shutdown_rows = 0
    previous = None
    try:
        async def update():
            await asyncio.wait_for(APP.next_update_async(), 15)
            if writer.error:
                raise RuntimeError('writer_failed')

        deadline = time.monotonic() + 210
        while not (OUT / 'begin.json').exists():
            if time.monotonic() >= deadline:
                raise AssertionError('ready_timeout')
            await update()
        from llm_pda_simulator.extension import get_existing_study_service
        import llmpda_xr_participant.extension as participant
        service, stage = get_existing_study_service()
        from llm_pda_simulator.xr_command_audit import xr_audit_owner_status
        gateway=xr_audit_owner_status().owner
        assert service is not None and participant._active is not None, 'original_owner_present'
        record_ref = weakref.ref(participant._active)
        run = Path(os.environ['LLMPDA_XR_DEMO_RUN'])
        run_id = os.environ['LLMPDA_XR_DEMO_RUN_ID']

        def stopping():
            # Observe only; exact stop marker validation remains bootstrap-owned.
            record = record_ref()
            return (run / 'stop.json').exists() or record is None or record.stop_started

        def snap():
            trial = service.trial_status()
            warning = participant.get_warning_view_status()
            hmi = (trial.get('hmi') or {}).get('last_warning') or {}
            cache=UsdGeom.XformCache();core=XRCore.get_singleton()
            session=gateway.sessions.current
            return {'at': time.time(), 'trial_state': trial['state'], 'sim_time': trial['time_s'],
                    'timeline': bool(omni.timeline.get_timeline_interface().is_playing()),
                    'logger_active': bool(trial['logger']['active']),
                    'warning_visible': bool(warning and warning['visible']),
                    'warning_failed': bool(warning and warning['failed']),
                    'audio_success': hmi.get('backend_status', {}).get('auditory_tone') is True,
                    'state':service.status().state.value,'event_sequence':service.status().event_sequence,
                    'ego':list(cache.GetLocalToWorldTransform(stage.GetPrimAtPath('/World/WizardVehicle1/Vehicle')).ExtractTranslation()),
                    'front':list(cache.GetLocalToWorldTransform(stage.GetPrimAtPath('/World/DrivingDemo/CenterFrontVehicle')).ExtractTranslation()),
                    'xr_enabled':core.is_xr_enabled(),'xr_display':core.is_xr_display_enabled(),
                    'control_connected':session is not None,'control_generation':gateway.sessions.generation,
                    'control_counts':dict(gateway.server.counts),
                    'control_sequence':session.sequence if session else None,'control_requests':len(session.ids) if session else 0}

        def require_action():
            assert not stopping(), 'normal_stop_has_authority'

        first = snap()
        assert service.status().state.value == 'empty' and not first['timeline'], 'empty_baseline'
        writer.submit('events', {'event': 'ready', 'snapshot': first})
        scenario=json.loads((ROOT/'scenarios/m8_condition_demo.json').read_text())
        condition=json.loads((ROOT/'conditions/no_warning_control.json').read_text())
        sequence=1;trial=0;identity=None;sample_count=0;last=0;archived=set()
        async def restore():
            from omni.kit.viewport.utility import get_active_viewport
            assert not XRCore.get_singleton().is_xr_enabled(),'restore_requires_disabled'
            XRCore.get_singleton().request_enable_profile('vr')
            until=time.monotonic()+30;updates=0
            while time.monotonic()<until:
                await update();require_action();updates+=1
                view=get_active_viewport(usd_context_name='');media=participant.get_media_status();diag=participant.get_media_diagnostics()
                target=bool(view and view.usd_context is omni.usd.get_context() and view.usd_context.get_stage() is stage and view.frame_info.get('viewport_handle') is not None)
                if updates>=20 and XRCore.get_singleton().is_xr_enabled() and target and media and media['profile_owned'] and not media['failed'] and not media['stopping'] and diag and not diag['cleanup_failed'] and participant._active is record_ref():
                    return {'passed':True,'updates':updates,'render_target':True,'xr_enabled':True}
            raise AssertionError('media_restore_ready_timeout')
        def archive():
            logger=service.trial_status()['logger']
            if not logger['active']:
                for key in ('last_saved_csv','last_saved_events'):
                    if logger[key] and logger[key] not in archived:writer.archive(str(logger[key]));archived.add(logger[key])
        while True:
            await update();require_action();row=snap();now=time.monotonic()
            if now-last>=.2:
                assert sample_count<3000,'feature_sample_bound';writer.submit('samples',row);last=now;sample_count+=1
            archive();path=OUT/f'action-{sequence:03}.json'
            if not path.exists():continue
            assert path.stat().st_size<=1024,'command_bound';command=json.loads(path.read_text())
            assert set(command)=={'action','label'};action=command['action']
            assert action in ('snapshot','select_motion','prepare','start','reset','abort','control_loss','media_loss','media_restore','finish')
            before=snap();extra={}
            if action=='select_motion':
                trial+=1;assert trial<=2 and not before['timeline']
                identity={'participant_id':'QA37_QA1R_'+run_id,'session_id':'qa1r_projection','trial_number':trial,'condition_id':'no_warning_control'}
                assert service.prepare_trial(scenario,condition,runtime_mode='VALIDATION')[0]
            elif action=='prepare':assert identity is not None and service.prepare_warning(identity)['status']=='PREPARED'
            elif action=='start':assert identity is not None;service.run(identity)
            elif action=='reset':service.reset()
            elif action=='abort':service.abort()
            elif action=='control_loss':gateway.dispatcher.invalidate()
            elif action=='media_loss':
                XRCore.get_singleton().request_disable_profile();until=time.monotonic()+30
                while XRCore.get_singleton().is_xr_enabled() and time.monotonic()<until:await update();require_action()
                assert not XRCore.get_singleton().is_xr_enabled(),'media_disable_timeout'
            elif action=='media_restore':extra=await restore()
            await update();require_action();archive()
            writer.submit('events',{'event':'action_result','sequence':sequence,'action':action,'label':command['label'],'before':before,'after':snap(),'readiness':extra})
            sequence+=1
            if action=='finish':break
    except BaseException as error:
        failure = type(error).__name__ + ':' + str(error)[:120]
        try:
            writer.submit('events', {'event': 'fixture_failure', 'error': failure})
        except BaseException:
            pass
    # No finally abort; normal operator close or existing launcher Stop owns cleanup.
    try:
        writer.submit('events',{'event':'connection_fixture_finished','failed':failure is not None})
    finally:
        writer.close()
        until=time.monotonic()+2
        while not writer.settled() and time.monotonic()<until:await asyncio.sleep(.01)
        if not writer.settled():raise RuntimeError('writer_join_timeout')

asyncio.ensure_future(main())
