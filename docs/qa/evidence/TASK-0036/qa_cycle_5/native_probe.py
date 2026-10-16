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
            return {'at': time.time(), 'trial_state': trial['state'], 'sim_time': trial['time_s'],
                    'timeline': bool(omni.timeline.get_timeline_interface().is_playing()),
                    'logger_active': bool(trial['logger']['active']),
                    'warning_visible': bool(warning and warning['visible']),
                    'warning_failed': bool(warning and warning['failed']),
                    'audio_success': hmi.get('backend_status', {}).get('auditory_tone') is True}

        def require_action():
            assert not stopping(), 'normal_stop_has_authority'

        first = snap()
        assert service.status().state.value == 'empty' and not first['timeline'], 'empty_baseline'
        writer.submit('events', {'event': 'ready', 'snapshot': first})
        early = ROOT / 'docs/qa/evidence/TASK-0028/owner_override_5_20261004/qa/early_tor_1/early_tor_fixture.json'
        # Bounded setup reads happen before trial; supervisor also authenticates bytes.
        raw = early.read_bytes()
        assert hashlib.sha256(raw).hexdigest() == '4995f0847781c07cb4df471c636c973df63aba05ba09ada45dc8aa5ae3fd93a2'
        scenario = json.loads(raw)
        condition = json.loads((ROOT / 'conditions/fixed_visual_audio.json').read_text())
        identity = {'participant_id': 'QA36_QA5_' + run_id, 'session_id': 'qa5_native_qualification',
                    'trial_number': 1, 'condition_id': condition['condition_id']}
        require_action()
        result = service.prepare_trial(scenario, condition, runtime_mode='VALIDATION')
        assert result[0], 'prepare_trial'
        await update()
        require_action()
        assert service.prepare_warning(identity)['status'] == 'PREPARED', 'warning_prepared'
        await update()
        require_action()
        service.run(identity)
        writer.submit('events', {'event': 'explicit_run'})
        until = time.monotonic() + 90
        visible = audio = False
        # Compact samples are capped at 512: per-update witnesses retained as flags,
        # telemetry sampled at <= 5Hz plus first COMPLETE, never a full snapshot list.
        sample_count = 0
        last = 0
        while time.monotonic() < until:
            await update()
            require_action()
            row = snap()
            visible |= row['warning_visible']
            audio |= row['audio_success']
            now = time.monotonic()
            if now - last >= .2 or row['trial_state'] == 'COMPLETE':
                assert sample_count < 512, 'sample_bound'
                writer.submit('samples', row)
                last = now
                sample_count += 1
            if row['trial_state'] == 'COMPLETE':
                writer.submit('events', {'event': 'first_complete', 'snapshot': row})
                final, updates = await settle_completion(snap, update, time.monotonic)
                writer.submit('events', {'event': 'settled_complete', 'snapshot': final, 'updates': updates,
                                         'warning_seen': visible, 'audio_seen': audio})
                assert visible and audio, 'actual_warning_observed'
                logger=service.trial_status()['logger']
                for key in ('last_saved_csv','last_saved_events'):
                    assert logger[key], 'finalized_scientific_log'
                    writer.archive(str(logger[key]))
                break
        else:
            raise AssertionError('completion_timeout')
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
