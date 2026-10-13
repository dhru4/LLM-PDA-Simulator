"""Draft native-only QA entrypoint. Execution requires separate Root admission."""
import asyncio
import hashlib
import json
import os
from pathlib import Path
import time
import traceback
import importlib.util
import math
from pxr import UsdGeom

import omni.kit.app
import omni.timeline
import omni.usd
from omni.kit.viewport.utility import get_active_viewport, get_active_viewport_window
from omni.kit.xr.core import XRCore, XRPoseValidityFlags
from omni.kit.xr.system import openxr
from audio_witness import provenance as audio_provenance, waveform, correlate as correlate_audio

OUT = Path(os.environ['TASK32_META_AUDIO_OUT'])
ROOT = Path(os.environ['TASK32_META_AUDIO_ROOT'])
APP = omni.kit.app.get_app()
STARTED = time.monotonic()
checks = []
samples = []


class CaptureWaitIncomplete(Exception):
    pass


def save(name, value):
    (OUT / name).write_text(json.dumps(value, indent=2, default=str) + '\n', encoding='utf-8')


def check(name, ok, value=None):
    checks.append({'name': name, 'passed': bool(ok), 'observed': value, 'utc': time.time()})
    save('native_checks.json', checks)
    if not ok:
        raise AssertionError(name)


async def update():
    if time.monotonic() - STARTED > 480:
        raise TimeoutError('native work budget exhausted; cleanup reserve begins')
    await asyncio.wait_for(APP.next_update_async(), timeout=10)


async def barrier(label):
    context = omni.usd.get_context()
    stage = context.get_stage()
    viewport = get_active_viewport('')
    check(label + '_context', stage is not None and viewport is not None
          and viewport.usd_context_name == '')
    await asyncio.wait_for(context.next_frame_async(viewport=viewport, n_frames=2), 30)
    check(label + '_same_stage', context.get_stage() is stage)


def xr_observation(meta, core):
    device = core.get_input_device('/user/head')
    handle = openxr.get_session_handle()
    flags = device.get_pose_desc().validity_flags if device is not None else None
    return {'utc': time.time(), 'enabled': core.is_xr_enabled(),
            'viewport': core.is_xr_viewport_enabled(), 'display': core.is_xr_display_enabled(),
            'session_handle': handle, 'head_validity': flags,
            'head_validity_type': type(flags).__module__ + '.' + type(flags).__qualname__,
            'adapter': meta.get_status()}


def xr_ready(value):
    return (value['enabled'] is True and value['viewport'] is True and value['display'] is True
            and type(value['session_handle']) is int and value['session_handle'] > 0
            and isinstance(value['head_validity'], (int, XRPoseValidityFlags))
            and not isinstance(value['head_validity'], bool) and value['head_validity'] >= 0
            and value['head_validity'] & (XRPoseValidityFlags.ORIENTATION_VALID | XRPoseValidityFlags.POSITION_VALID)
                == (XRPoseValidityFlags.ORIENTATION_VALID | XRPoseValidityFlags.POSITION_VALID)
            and value['adapter']['cleanup_error'] is None
            and value['adapter']['runtime_error'] is None)


def camera_contract(stage, window, camera, roles, units):
    if window is None or window.viewport_api.usd_context.get_stage() is not stage:
        return False
    if camera != roles['ego.camera'] or not math.isfinite(units) or units <= 0:
        return False
    prim = stage.GetPrimAtPath(camera)
    return (prim.IsValid() and prim.IsActive() and prim.IsDefined() and prim.IsA(UsdGeom.Camera)
            and str(prim.GetParent().GetPath()) == roles['ego'])


async def receipt(name, run_id, seconds):
    deadline = time.monotonic() + seconds
    while time.monotonic() < deadline:
        p = OUT / name
        if p.exists():
            value = json.loads(p.read_text(encoding='utf-8'))
            check(name + '_run', value.get('run_id') == run_id)
            check(name + '_finite_time', type(value.get('observed_utc')) in (int, float)
                  and START_UTC <= value['observed_utc'] <= time.time() + 5)
            return value
        await update()
    raise CaptureWaitIncomplete(name)


def archive_logs(service):
    result = []
    for key in ('last_saved_csv', 'last_saved_events'):
        source = Path(service.trial_status()['logger'][key])
        raw = source.read_bytes()
        destination = OUT / ('native_audio_' + source.name)
        with destination.open('xb') as stream:
            stream.write(raw)
        result.append({'source': str(source), 'copy': destination.name,
                       'sha256': hashlib.sha256(raw).hexdigest()})
    save('scientific_log_archive.json', result)
    return result


START_UTC = time.time()


async def run():
    code = 0
    phase = 'setup'
    result = 'NOT_EXECUTED'
    meta = service = None
    warning_view = warning_subscription = warning_window = None
    warning_callback = {'calls': 0, 'failed': False, 'error_name': None}
    root_before = None
    started = False
    completed = False
    logs = []
    manager = APP.get_extension_manager()
    context = omni.usd.get_context()
    core = XRCore.get_singleton()
    run_input = json.loads((OUT / 'run_input.json').read_text(encoding='utf-8'))
    try:
        for name in ('llmpda.xr.participant', 'llmpda.xr.gateway', 'llmpda.xr.streaming'):
            check('no_competing_' + name, not manager.is_extension_enabled(name))
        check('initial_xr_inactive', not core.is_xr_enabled())
        opened = await asyncio.wait_for(context.open_stage_async(str(ROOT / 'scenes/highway_v4_physics.usda')), 30)
        check('scene_open', bool(opened[0]))
        await barrier('after_open')
        from llm_pda_simulator.extension import ensure_existing_study_service, get_existing_study_service
        from llmpda_xr_meta_simulator.extension import get_active_instance
        service, stage = ensure_existing_study_service()
        check('editor_owned_service', service is not None and stage is context.get_stage()
              and get_existing_study_service() == (service, stage))
        meta = get_active_instance()
        check('existing_public_meta_owner', meta is not None)
        scenario = json.loads((ROOT / run_input['scenario']).read_text())
        condition = json.loads((ROOT / run_input['condition']).read_text())
        prepared = service.prepare_trial(scenario, condition, runtime_mode='VALIDATION', warning_execution_mode='PREPARED')
        check('prepare_trial', isinstance(prepared, tuple) and prepared[0] is True)
        service.prepare_warning(run_input['context'])
        deadline = time.monotonic() + 30
        while service.preparation_status()['status'] == 'PREPARING' and time.monotonic() < deadline:
            await update()
        check('prepared_warning', service.preparation_status()['status'] == 'PREPARED', service.preparation_status())
        frozen_plan = service.prepared_warning().plan_copy()
        import winsound
        from llm_pda_simulator import hmi as original_hmi
        HMI_DIR = original_hmi.HMI_DIR
        hmi_source = Path(original_hmi.__file__).resolve()
        check('original_hmi_backend_module', hmi_source == (ROOT / 'extension/llm_pda.simulator/llm_pda_simulator/hmi.py').resolve()
              and hashlib.sha256(hmi_source.read_bytes()).hexdigest() == 'c3b81a286a7e7f5b5277182681edd97d9dc09095a0d7e76317862aa8c16720da')
        sound_before = audio_provenance(winsound)
        wave_before = waveform(HMI_DIR, allow_absent=True)
        save('audio_before.json', {'provenance': sound_before, 'waveform': wave_before})
        check('public_view_start', meta.start_viewing() is True)
        deadline = time.monotonic() + 30
        observed = xr_observation(meta, core)
        while not xr_ready(observed) and time.monotonic() < deadline:
            await update()
            observed = xr_observation(meta, core)
        check('native_meta_connection', xr_ready(observed), observed)
        warning_window = get_active_viewport_window()
        check('warning_context', warning_window is not None
              and warning_window.viewport_api.usd_context.get_stage() is stage)
        roles = {row['role_id']: row['path'] for row in json.loads((ROOT / 'scenes/highway_v4_interface.json').read_text())['roles']}
        camera = meta.get_status()['driver_path']
        units = UsdGeom.GetStageMetersPerUnit(stage)
        check('warning_camera_contract', camera_contract(stage, warning_window, camera, roles, units),
              {'camera': camera, 'meters_per_unit': units})
        root_before = stage.GetRootLayer().ExportToString()
        spec = importlib.util.spec_from_file_location('qa_native_meta_warning', ROOT / 'app_exts/llmpda.xr.participant/llmpda_xr_participant/warning_view.py')
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        warning_view = module.WarningView(service, stage, warning_window, camera, units)
        check('warning_owned_initially_hidden', warning_view.status() == {'owned': True, 'visible': False, 'failed': False}, warning_view.status())
        def reflect_warning(_event):
            if warning_callback['failed']:
                return
            try:
                warning_callback['calls'] += 1
                warning_view.update(service, context.get_stage(), get_active_viewport_window(),
                                    available=xr_ready(xr_observation(meta, core)))
                warning_callback['failed'] = warning_view.status()['failed']
            except Exception as error:
                warning_callback['failed'] = True
                warning_callback['error_name'] = type(error).__name__
        warning_subscription = APP.get_post_update_event_stream().create_subscription_to_pop(
            reflect_warning, name='TASK32 QA17 native Meta warning reflection')
        save('capture_ready_request.json', {'run_id': run_input['run_id'], 'utc': time.time(),
             'native': observed, 'warning_view': warning_view.status(), 'requested_receipt': 'capture_ready.json', 'START_not_requested': True})
        phase = 'visual_capture_readiness'
        ready = await receipt('capture_ready.json', run_input['run_id'], 180)
        check('actual_native_view_qualified', ready.get('actual_native_cockpit_highway_seen') is True, ready)
        check('fresh_readiness', 0 <= time.time() - ready['observed_utc'] <= 120)
        check('actual_target_qualified_before_start', ready.get('native_capture_qualified') is True
              and ready.get('capture_target') == 'Meta XR Simulator native preview'
              and ready.get('native_view_identified') in ('left', 'right', 'both'))
        check('same_service_before_start', get_existing_study_service() == (service, stage))
        check('native_view_before_start', xr_ready(xr_observation(meta, core)))
        phase = 'single_trial'
        started = True
        save('start_requested.json', {'utc': time.time(), 'run_id': run_input['run_id'], 'count': 1})
        service.run(run_input['context'])
        check('actual_running', service.status().state.value == 'running')
        deadline = time.monotonic() + 120
        frames = 0
        last_sample = -1.0
        actual_warning = None
        while True:
            await update()
            frames += 1
            trial = service.trial_status()
            check_limit = time.monotonic() < deadline and frames <= 3000 and trial['time_s'] <= 20
            if not check_limit:
                raise TimeoutError('trial resource ceiling')
            native = xr_observation(meta, core)
            check_state = warning_view.status()
            if warning_callback['failed'] or check_state['failed']:
                raise RuntimeError('native warning reflection failed')
            if trial['time_s'] - last_sample >= 0.1 or trial['state'] == 'COMPLETE':
                last_sample = trial['time_s']
                samples.append({'utc': time.time(), 'trial': trial, 'xr': native,
                                'source_visual': service.visual_presentation(), 'warning_view': check_state})
            warning = trial['hmi']['last_warning']
            if warning is not None and actual_warning is None:
                actual_warning = {'run_id': run_input['run_id'], 'utc': time.time(),
                                'sim_time_s': trial['time_s'], 'warning': warning, 'native': native}
                save('actual_warning_observation.json', actual_warning)
                check('native_meta_at_warning', xr_ready(native), native)
                check('actual_audio_and_visual_backend', warning['warning_plan'] == frozen_plan
                      and warning['backend_status'].get('auditory_tone') is True
                      and warning['backend_status'].get('visual_text') is True, warning)
                sound_at_tor = audio_provenance(winsound)
                wave_at_tor = waveform(HMI_DIR)
                witness = correlate_audio(warning, frozen_plan, trial, wave_before, wave_at_tor)
                save('audio_production_witness.json', {**witness, 'run_id': run_input['run_id'],
                     'utc': time.time(), 'winsound_provenance': sound_at_tor, 'original_provenance_unchanged': sound_at_tor == sound_before})
                check('audio_platform_provenance_unchanged', sound_at_tor == sound_before)
            if trial['state'] == 'COMPLETE':
                completed = True
                break
        save('native_samples.json', samples)
        check('natural_complete', completed and not omni.timeline.get_timeline_interface().is_playing()
              and not service.trial_status()['logger']['active'])
        check('actual_tor_and_end', set(trial['events_fired']) == {'diagnostic_early_tor', 'diagnostic_end'}
              and trial['logger']['tor_time_s'] == 3.0, trial)
        check('actual_warning_observed', actual_warning is not None)
        check('native_warning_reflected', any(s['source_visual']['visible'] and s['warning_view']['visible'] for s in samples))
        check('warning_expired', not warning_view.status()['visible'] and not service.visual_presentation()['visible'])
        logs = archive_logs(service)
        phase = 'objective_audio_finalization'
        wave_after = waveform(HMI_DIR)
        sound_after = audio_provenance(winsound)
        check('audio_wave_and_platform_unchanged_after_trial', wave_after['sha256'] == wave_at_tor['sha256']
              and sound_after == sound_before)
        save('audio_after.json', {'waveform': wave_after, 'provenance': sound_after,
             'logger_finalized': not service.trial_status()['logger']['active'], 'scientific_logs': logs,
             'acoustic_output_audibility_volume_playback_completion': 'NOT_MEASURED'})
        service.reset_trial()
        for _ in range(3):
            await update()
        current = service.trial_status()
        visible = service.visual_presentation()
        check('reset_clears_warning', current['time_s'] == 0 and not current['events_fired']
              and current['hmi']['history_count'] == 0 and current['ego_speed_mps'] is None
              and visible is not None and visible['visible'] is False)
        check('warning_reset_hidden', not warning_view.status()['visible'] and not warning_view.status()['failed'])
        result = 'FOCUSED_CHECKS_COMPLETE'
    except CaptureWaitIncomplete as error:
        result = 'INCOMPLETE_CAPTURE_QUALIFICATION'
        save('capture_wait.json', {'phase': phase, 'receipt': str(error), 'utc': time.time(),
             'trial_started': started, 'trial_completed': completed, 'no_audibility_PASS': True})
    except Exception:
        code = 1
        result = 'FAIL'
        save('failure.json', {'phase': phase, 'utc': time.time(), 'traceback': traceback.format_exc()})
    finally:
        save('native_samples.json', samples)
        # Independent cleanup attempts: one error must not skip stage closure.
        if service is not None and started and not completed:
            try:
                service.abort_trial()
            except Exception:
                code = 1
                save('cleanup_abort_failure.json', {'traceback': traceback.format_exc()})
        try:
            if warning_subscription is not None:
                warning_subscription.unsubscribe()
                warning_subscription = None
            save('warning_callback_final.json', warning_callback)
            if warning_view is not None:
                check('warning_close_requested', warning_view.close())
        except Exception:
            code = 1
            save('cleanup_warning_failure.json', {'traceback': traceback.format_exc()})
        try:
            if meta is not None:
                pending = meta.stop_viewing('Task32 native auditory QA finished')
                if pending is not None:
                    await asyncio.wait_for(asyncio.shield(pending), 35)
                status = meta.get_status()
                check('meta_stop_completed', not status['viewing'] and not status['stopping']
                      and not status['owned_profile'] and not status['owned_anchor']
                      and not status['owned_settings'] and status['cleanup_error'] is None, status)
            check('xr_inactive_after_stop', not core.is_xr_enabled() and not core.is_xr_display_enabled())
            if warning_view is not None:
                await barrier('warning_release')
                check('warning_finish_close', warning_view.finish_close(), warning_view.status())
                check('warning_namespace_absent', not stage.GetPrimAtPath(warning_view.namespace))
                check('warning_root_layer_unchanged', stage.GetRootLayer().ExportToString() == root_before)
            if meta is not None:
                # Public lifecycle callback while the managed object is still live.
                # Kit clears its __dict__ after managed disable; never read it then.
                meta.on_shutdown()
                status = meta.get_status()
                check('public_meta_observers_released', status['subscription_count'] == 0
                      and status['shutdown'] and status['cleanup_error'] is None, status)
                check('public_meta_owner_released_before_disable', get_active_instance() is None)
            manager.set_extension_enabled_immediate('llmpda.xr.meta_simulator', False)
            await asyncio.wait_for(APP.next_update_async(), 10)
            check('managed_meta_disabled', not manager.is_extension_enabled('llmpda.xr.meta_simulator'))
            check('public_meta_owner_released', get_active_instance() is None)
            check('xr_inactive_after_disable', not core.is_xr_enabled() and not core.is_xr_display_enabled())
        except Exception:
            code = 1
            save('cleanup_meta_failure.json', {'traceback': traceback.format_exc()})
        try:
            manager.set_extension_enabled_immediate('llm_pda.simulator', False)
            omni.timeline.get_timeline_interface().stop()
            for _ in range(3):
                await asyncio.wait_for(APP.next_update_async(), 10)
            if context.get_stage() is not None:
                await barrier('before_close')
                await asyncio.wait_for(context.close_stage_async(), 30)
            check('stage_closed_without_save', context.get_stage() is None)
            check('scientific_logs_unchanged', all(hashlib.sha256(Path(x['source']).read_bytes()).hexdigest()
                                                 == x['sha256'] for x in logs))
        except Exception:
            code = 1
            save('cleanup_stage_failure.json', {'traceback': traceback.format_exc()})
        save('quit.json', {'code': code, 'result': result if code == 0 else 'FAIL',
             'utc': time.time(), 'started': started, 'completed': completed,
             'scope': 'Native Windows audio while installed Meta renders, not headset/CloudXR audio'})
        APP.post_quit(code)


asyncio.ensure_future(run())
