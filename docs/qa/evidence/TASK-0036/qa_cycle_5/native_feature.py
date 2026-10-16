"""QA5 native qualification: exact completion and automatic ownership retirement."""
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
OUT = Path(os.environ['TASK36_QA_OUT'])
sys.path.insert(0, str(HERE))
from evidence_writer import EvidenceWriter, settle_completion
from observation import owner_facts, census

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
        from llmpda_xr_participant.warning_view import _claims
        from usdrt import Usd as RtUsd, Sdf as RtSdf
        service, stage = get_existing_study_service()
        from llm_pda_simulator.xr_command_audit import xr_audit_owner_status
        gateway=xr_audit_owner_status().owner
        assert service is not None and participant._active is not None, 'original_owner_present'
        record_ref = weakref.ref(participant._active)
        fabric = RtUsd.Stage.Attach(omni.usd.get_context().get_stage_id())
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
                    'control_sequence':session.sequence if session else None,'control_requests':len(session.ids) if session else 0}

        def require_action():
            assert not stopping(), 'normal_stop_has_authority'

        first = snap()
        assert service.status().state.value == 'empty' and not first['timeline'], 'empty_baseline'
        writer.submit('events', {'event': 'ready', 'snapshot': first})
        early = ROOT / 'docs/qa/evidence/TASK-0028/owner_override_5_20261004/qa/early_tor_1/early_tor_fixture.json'
        # Bounded setup reads happen before trial; supervisor also authenticates bytes.
        raw = early.read_bytes()
        assert hashlib.sha256(raw).hexdigest() == '4995f0847781c07cb4df471c636c973df63aba05ba09ada45dc8aa5ae3fd93a2'
        scenarios={'early_tor':json.loads(raw),'motion':json.loads((ROOT/'scenarios/m8_condition_demo.json').read_text())}
        conditions={n:json.loads((ROOT/f'conditions/{n}.json').read_text()) for n in ('fixed_visual_audio','no_warning_control')}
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
            assert action in ('snapshot','select_early_tor','select_motion','prepare','start','reset','abort','await_complete','control_loss','media_loss','media_restore','finish')
            before=snap();extra={}
            if action.startswith('select_'):
                trial+=1;assert trial<=6 and not before['timeline'];kind='early_tor' if action=='select_early_tor' else 'motion';name='fixed_visual_audio' if kind=='early_tor' else 'no_warning_control'
                identity={'participant_id':'QA36_QA5_'+run_id,'session_id':'qa5_browser','trial_number':trial,'condition_id':name}
                assert service.prepare_trial(scenarios[kind],conditions[name],runtime_mode='VALIDATION')[0]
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
            elif action=='await_complete':
                until=time.monotonic()+90;visible=audio=False
                while time.monotonic()<until:
                    await update();require_action();row=snap();visible|=row['warning_visible'];audio|=row['audio_success']
                    if time.monotonic()-last>=.2:writer.submit('samples',row);last=time.monotonic()
                    if row['trial_state']=='COMPLETE':
                        writer.submit('events',{'event':'first_complete','snapshot':row});final,updates=await settle_completion(snap,update,time.monotonic)
                        writer.submit('events',{'event':'settled_complete','snapshot':final,'updates':updates,'warning_seen':visible,'audio_seen':audio})
                        assert visible and audio,'actual_warning_audio';break
                else:raise AssertionError('completion_timeout')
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
    # No finally abort: the unchanged controller/bootstrap owns normal Stop.
    try:
        if record_ref is not None:
            record = record_ref()
            if record is not None and record.warning is not None:
                namespace = str(record.warning.namespace)
                system_path = str(record.warning.view.system_path) if record.warning.view is not None else namespace
            record = None
        writer.submit('events', {'event': 'ready_for_normal_stop', 'fixture_failed': failure is not None})
        deadline = time.monotonic() + 65
        while time.monotonic() < deadline:
            await asyncio.wait_for(APP.next_update_async(), 15)
            if record_ref is None:
                break
            record = record_ref()
            facts = owner_facts(record, participant._active)
            if record is not None and record.warning is not None:
                facts['claim_matches'] = _claims.get(record.warning.namespace) is record.warning
            record = None
            facts['media'] = participant.get_media_status()
            facts['diagnostic'] = participant.get_media_diagnostics()
            if namespace is not None:
                facts['usd'] = census(stage.GetPrimAtPath, namespace, system_path)
                facts['fabric'] = census(lambda p: fabric.GetPrimAtPath(RtSdf.Path(p), False), namespace, system_path, fabric=True)
                facts['session_spec_present']=stage.GetSessionLayer().GetPrimAtPath(namespace) is not None
            if facts != previous:
                assert shutdown_rows < 128, 'shutdown_sample_bound'
                writer.submit('shutdown', {'at': time.time(), 'facts': facts})
                shutdown_rows += 1
                previous = facts
            if facts.get('stop_started') and stop_started is None:
                stop_started = time.monotonic()
            if not facts['active_present']:
                assert facts['media'] is None and facts['diagnostic'] is None, 'original_owner_getters_retired'
                assert all(facts[k]['complete'] and not facts[k]['error'] and not facts[k]['base_present'] and not facts[k]['system_present'] for k in ('usd','fabric')), 'actual_USD_Fabric_namespace_absent'
                assert not facts['session_spec_present'], 'session_namespace_spec_absent'
                writer.submit('events', {'event': 'participant_retired', 'rows': shutdown_rows})
                break
            if stop_started is not None and time.monotonic() - stop_started >= 43:
                raise AssertionError('participant_retained_at_original_stop_bound')
    except BaseException as error:
        failure=type(error).__name__+':'+str(error)[:120]
        try:
            writer.submit('events', {'event': 'diagnostic_observer_failure', 'error': type(error).__name__})
        except BaseException:
            pass
    finally:
        try:
            writer.submit('events', {'event': 'qualification_finished', 'fixture_failed': failure is not None,
                                     'shutdown_rows': shutdown_rows})
        except BaseException:
            pass
        writer.close()
        until = time.monotonic() + 2
        while not writer.settled() and time.monotonic() < until:
            await asyncio.sleep(.01)
        if not writer.settled():
            raise RuntimeError('writer_join_timeout')


asyncio.ensure_future(main())
