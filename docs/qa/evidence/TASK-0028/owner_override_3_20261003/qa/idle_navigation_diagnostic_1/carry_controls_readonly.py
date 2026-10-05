"""Prepared core only: compose existing public controls; no native import at load.

Requires Root-reviewed outer entry/source comparator. No standalone launch,
private project fields, actor writes, physics steps, QA teleport or head inputs.
"""
import copy
import hashlib
import json
import math
import time
from pathlib import Path

INPUTS = {
    'scenarios/ego_automation_test.json': 'bc06977f2f2dcff1609f5a0fb318484f0161fa0aad4e07b80bce97de404f1af8',
    'conditions/fixed_visual_only.json': '6bc38a3f67e337cd6a0f1cf726d154170497a4d1b01e42f969e8227833a7cb94',
}
EGO = '/World/WizardVehicle1/Vehicle'
DRIVER = EGO + '/DriverCamera'

def immutable_inputs(root):
    result = {}
    for relative, expected in INPUTS.items():
        data = (Path(root) / relative).read_bytes()
        if hashlib.sha256(data).hexdigest() != expected:
            raise AssertionError('Exact saved input mismatch: ' + relative)
        result[relative] = json.loads(data)
    return result

def running_body_read(timeline, physx, plain):
    """Only after ordinary public run and actual timeline playing; no init/step.

    Public PhysX.get_rigidbody_transformation returns global position/xyzw.
    Undeclared units stay raw; stage MPU is a separately recorded observation.
    No paused call, retry, substitution from USD, or synthetic zero pose.
    """
    if timeline.is_playing() is not True:
        raise AssertionError('PhysX observation requires actual playing timeline')
    value = physx.get_rigidbody_transformation(EGO)
    if type(value) is not dict or value.get('ret_val') is not True:
        raise RuntimeError('Running public PhysX pose unavailable: ' + repr(value))
    p, q = plain(value['position']), plain(value['rotation'])
    if len(p) != 3 or len(q) != 4 or not all(type(x) in (float, int) and math.isfinite(x) for x in p + q):
        raise ValueError('Invalid declared public PhysX vector shape/number')
    return {'ret_val': True, 'position': p, 'rotation_xyzw': q,
            'units': 'Raw public global components; declaration does not specify units'}

async def prepare(binding, root, context, app, emit):
    inputs = immutable_inputs(root)
    result = binding.control('prepare_trial', copy.deepcopy(inputs['scenarios/ego_automation_test.json']),
        copy.deepcopy(inputs['conditions/fixed_visual_only.json']),
        runtime_mode='PARTICIPANT', warning_execution_mode='PREPARED')
    emit('saved_prepare', {'result': result, 'context': context, 'input_hashes': INPUTS})
    if result[0] is not True or result[1]:
        raise AssertionError('Exact saved carry case not prepared')
    binding.control('prepare_warning', context)
    # Fixed provider normally prepares synchronously. Preserve actual asynchronous
    # result if needed within a bounded existing main-update interval.
    started = time.monotonic()
    for update in range(300):
        status = binding.read('preparation_status')
        if status.get('status') == 'PREPARED':
            emit('warning_prepared', status)
            return
        if time.monotonic() - started >= 30:
            break
        await app.next_update_async()
        binding.update_guard()
    raise AssertionError('Public warning preparation not ready within bound')

async def running_interval(binding, context, app, timeline, physx, observe, emit, check):
    """Same public saved-control recipe for reference and XR carry intervals.

    observe is a reviewed detached public USD/native/source reader. At most60s
    wall/5s real simulator clock/120samples; no speed accuracy tolerance invented.
    A partial carry ABORT is not a completed scientific regression case.
    """
    # All expensive paused source/evidence collection is complete in the outer.
    # Drain ordinary long-frame dt while the actual manager remains paused.
    drain=[]
    for update in range(2):
        await app.next_update_async()
        binding.update_guard()
        status=binding.read('trial_status')
        paused=timeline.is_playing() is False
        check('ordinary_pre_run_paused_time_zero',paused and status['time_s']==0.0,
              {'update':update,'paused':paused,'actual_time_s':status['time_s']})
        drain.append({'update':update,'monotonic':time.monotonic(),'actual_time_s':status['time_s'],'paused':paused})
    # Preserve complete pre-control inventory and original public run semantics.
    binding.control('run', context)
    emit('ordinary_pre_run_paused_updates',drain)
    check('public_running', binding.read('status').to_dict()['state'] == 'running', None)
    start = time.monotonic()
    first = last = None
    previous_sim = None
    samples = []
    next_sample = start
    for updates in range(18000):
        await app.next_update_async()
        binding.update_guard()
        status = binding.read('trial_status')
        sim = status['time_s']
        check('real_simulation_time_monotonic', previous_sim is None or sim >= previous_sim,
              {'previous': previous_sim, 'actual': sim})
        previous_sim = sim
        check('first_actual_sample_below_absolute5',first is not None or sim < 5,
              {'actual_time_s':sim,'bound':5,'relative_interval_substitution':False})
        now = time.monotonic()
        if now >= next_sample:
            row = observe(status)  # includes running_body_read only while playing
            row.update(wall_elapsed=now-start, actual_simulation_time=sim)
            samples.append(row)
            if first is None:
                first = row
            last = row
            next_sample = now + 0.5
        if now-start >= 60 or sim >= 5 or len(samples) >= 120:
            break
    emit('running_samples', samples)
    check('genuine_automation_interval', first is not None and last is not None
          and last['actual_simulation_time'] > first['actual_simulation_time']
          and any(row['trial']['automation_active'] is True for row in samples), None)
    p0, p1 = first['actual_physx']['position'], last['actual_physx']['position']
    check('actual_horizontal_PhysX_travel', p1[0] != p0[0] or p1[2] != p0[2], {'first': p0, 'last': p1})
    return first, last, samples

async def ordinary_abort(binding, app, emit):
    binding.control('abort_trial')
    await app.next_update_async()
    status = binding.read('trial_status')
    emit('ordinary_abort_status', status)
    if status['state'] != 'ABORTED' or status['logger']['active'] is not False:
        raise AssertionError('Actual partial-trial ABORT/logger inactive required')
    return status

if __name__ == '__main__':
    raise SystemExit('Core preparation only: Root-reviewed outer probe required; no native execution')
