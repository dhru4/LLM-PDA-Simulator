"""Targeted phase diagnosis only; no network or production patches."""
import asyncio
import hashlib
import json
import os
from pathlib import Path
import time
import traceback
import uuid
import omni.kit.app
import omni.timeline
import omni.usd
from pxr import UsdGeom

ROOT = Path('D:/ov/LLM-PDA-Simulator')
OUT = Path(os.environ['TASK29_PHASE_OUT'])
APP = omni.kit.app.get_app()
rows = []
service = None
pending = None
subscriptions = []
logs = []
completed = []

def save():
    (OUT/'native.json').write_text(json.dumps({'rows':rows,'completed':completed,'logs':logs},indent=2),encoding='utf-8')

def sample(label, event=None):
    s = service.trial_status() if service else {}
    stage = omni.usd.get_context().get_stage()
    positions = {}
    if stage and service:
        for name,path in [('ego','/World/WizardVehicle1/Vehicle'),('front','/World/DrivingDemo/CenterFrontVehicle')]:
            positions[name] = list(UsdGeom.XformCache().GetLocalToWorldTransform(stage.GetPrimAtPath(path)).ExtractTranslation())
    row = {'label':label,'frame':APP.get_update_number(),'timeline_playing':omni.timeline.get_timeline_interface().is_playing(),
           'simulation_time':s.get('time_s'),'front_gap':s.get('front_gap_m'),'events':s.get('events_fired'),
           'runtime_state':service.status().state.value if service else None,'positions':positions}
    if event is not None:
        row['dt'] = float(event.payload.get('dt',0))
    rows.append(row);save()
    return row

def reset_at(phase,event):
    global pending
    if pending != phase:
        return
    pending = None
    sample(phase+'_before_reset',event)
    service.reset()
    sample(phase+'_after_reset',event)
    completed.append(phase);save()

async def updates(n):
    for _ in range(n):
        await APP.post_update_async()

async def run():
    global service,pending
    code = 0
    try:
        await updates(10)
        context = omni.usd.get_context()
        opened = await context.open_stage_async(str(ROOT/'scenes/highway_v4_physics.usda'))
        assert opened[0]
        await updates(10)
        # The actual gateway subscribes during startup, before the editor's manager.
        subscriptions.append(APP.get_update_event_stream().create_subscription_to_pop(
            lambda e:reset_at('ordinary',e),name='TASK29 research ordinary reset'))
        subscriptions.append(APP.get_post_update_event_stream().create_subscription_to_pop(
            lambda e:reset_at('post',e),name='TASK29 research post reset'))
        from llm_pda_simulator import extension as simulator
        from llm_pda_simulator.runtime_contracts import RuntimeMode
        service = simulator._published_owner()._scenario_editor._ensure_manager()
        await updates(3)
        scenario = json.loads((ROOT/'scenarios/m8_condition_demo.json').read_text())
        condition = json.loads((ROOT/'conditions/no_warning_control.json').read_text())
        for phase in ('ordinary','post'):
            context_value = {'participant_id':'QA29_PHASE_'+uuid.uuid4().hex[:12],'session_id':'diagnostic','trial_number':1}
            ok,errors,*_ = service.prepare_trial(scenario,condition,runtime_mode=RuntimeMode.VALIDATION)
            assert ok,errors
            prep = service.prepare_warning(context_value)
            assert prep['status']=='PREPARED',prep
            await updates(3)
            sample(phase+'_prepared')
            service.start(context_value)
            await updates(8)
            sample(phase+'_running')
            pending = phase
            deadline=time.monotonic()+5
            while phase not in completed and time.monotonic()<deadline:
                await updates(1)
            assert phase in completed
            for index in range(3):
                await updates(1)
                sample(phase+'_settled_'+str(index+1))
            status=service.trial_status()['logger']
            for key in ('last_saved_csv','last_saved_events'):
                path=Path(status[key])
                data=path.read_bytes()
                logs.append({'phase':phase,'path':str(path),'sha256':hashlib.sha256(data).hexdigest(),'bytes':len(data)})
            save()
    except Exception:
        code=1
        (OUT/'failure.txt').write_text(traceback.format_exc(),encoding='utf-8')
    finally:
        for subscription in subscriptions:
            subscription.unsubscribe()
        subscriptions.clear()
        try:
            omni.timeline.get_timeline_interface().stop()
            await updates(3)
            await omni.usd.get_context().close_stage_async()
            await updates(5)
        except Exception:
            code=1
            (OUT/'cleanup_failure.txt').write_text(traceback.format_exc(),encoding='utf-8')
        save()
        (OUT/'quit.json').write_text(json.dumps({'code':code,'subscriptions':len(subscriptions),'stage_closed':omni.usd.get_context().get_stage() is None}))
        APP.post_quit(code)

asyncio.ensure_future(run())
