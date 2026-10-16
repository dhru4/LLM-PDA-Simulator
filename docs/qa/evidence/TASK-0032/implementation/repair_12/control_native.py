"""One approved diagnostic only. No lifecycle commands or browser operations."""
import asyncio
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time

import omni.kit.app
import omni.usd
import omni.timeline

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[5]
sys.path.insert(0,str(HERE))
from control_profile import Timing

OUT=Path(os.environ['TASK32_CONTROL_OUT'])
APP=omni.kit.app.get_app()
NAMES={'AssertionError','RuntimeError','ValueError','TypeError','TimeoutError','CancelledError','OSError','AttributeError'}

def write(name,value):
    text=json.dumps(value,separators=(',',':'))
    assert len(text.encode('utf-8'))<=32768
    with (OUT/name).open('x',encoding='utf-8') as stream:stream.write(text)

def failure(phase,error):
    return dict(phase=phase,code=type(error).__name__ if type(error).__name__ in NAMES else 'OTHER')

def media():
    from llmpda_xr_participant.extension import get_media_status,get_media_diagnostics,get_media_failure_details
    return dict(status=get_media_status(),diagnostics=get_media_diagnostics(),failure_details=get_media_failure_details())

def service_facts(service):
    value=service.trial_status();status=service.status()
    assert status.state.value=='empty' and value['state']=='IDLE'
    result=dict(event_sequence=status.event_sequence,time_s=value['time_s'],logger_active=value['logger']['active'],sample_count=value['logger']['sample_count'])
    assert result['time_s']==0 and result['logger_active'] is False and result['sample_count']==0
    assert not omni.timeline.get_timeline_interface().is_playing()
    return result

def listener_owned():
    command="@(Get-NetTCPConnection -State Listen -LocalPort 49100 -ErrorAction SilentlyContinue | Select-Object LocalAddress,OwningProcess) | ConvertTo-Json -Compress"
    r=subprocess.run(['powershell.exe','-NoProfile','-NonInteractive','-Command',command],capture_output=True,text=True,timeout=10,creationflags=subprocess.CREATE_NO_WINDOW)
    assert r.returncode==0 and len(r.stdout.encode('utf-8'))<=4096
    value=json.loads(r.stdout) if r.stdout.strip() else []
    rows=value if type(value) is list else [value]
    return any(row['OwningProcess']==os.getpid() and row['LocalAddress'] in ('127.0.0.1','0.0.0.0','::','::1') for row in rows)

async def barrier(context):
    from omni.kit.viewport.utility import get_active_viewport
    stage=context.get_stage();viewport=get_active_viewport('')
    assert viewport is not None and viewport.usd_context_name==''
    await asyncio.wait_for(context.next_frame_async(viewport=viewport,n_frames=2),30)
    assert context.get_stage() is stage

async def run():
    result=dict(passed=False,admitted=False,failures=[],cleanup=[],timing=None)
    phase='startup';owner=None;service=None;before=None;initial_runtime=None;runtime_captured=False
    context=omni.usd.get_context()
    try:
        from omni.kit.xr.core import XRCore,XRSettings
        import carb.settings
        settings=carb.settings.get_settings()
        runtime_path=XRSettings.get_singleton().get_setting_location('persistent/system/openxr/runtime')
        assert runtime_path=='/xr/system/openxr/runtime'
        initial_runtime=settings.get(runtime_path)
        runtime_captured=True
        for _ in range(10):await APP.next_update_async()
        assert APP.get_extension_manager().is_extension_enabled('llmpda.xr.participant')
        phase='scene'
        assert context.get_stage() is None or not context.get_stage().GetRootLayer().realPath
        opened=await context.open_stage_async(str(ROOT/'scenes/highway_v4_physics.usda'))
        assert opened[0]
        await barrier(context)
        assert context.get_stage_state()==omni.usd.StageState.OPENED
        assert Path(context.get_stage().GetRootLayer().realPath).resolve()==(ROOT/'scenes/highway_v4_physics.usda').resolve()
        from llm_pda_simulator.extension import get_existing_study_service
        from llm_pda_simulator.xr_command_audit import xr_audit_owner_status
        from omni.kit.xr.system.openxr import get_available_runtime_services
        phase='admission';deadline=time.monotonic()+30
        while True:
            value=media();status=value['status']
            if status is not None and status['failed']:raise RuntimeError('unavailable')
            if status is not None and status['profile_owned'] and status['setting_count']==17 and not status['stopping']:
                if await asyncio.to_thread(listener_owned):break
            if time.monotonic()>=deadline:raise TimeoutError()
            await APP.next_update_async()
        assert settings.get(runtime_path)=='cloudxr-webrtc'
        assert any(row['type']=='cloudxr-webrtc' for row in get_available_runtime_services())
        service,stage=get_existing_study_service();owner=xr_audit_owner_status().owner
        assert owner is not None and owner.host.service is service and owner.host.stage is stage and stage is context.get_stage()
        assert owner.host.protocol_version==owner.sessions.protocol_version==owner.server.protocol_version==4
        before=service_facts(service);result.update(admitted=True,service_before=before,media_before=value)
        from llmpda_xr_gateway.extension import GatewayOwner
        from llmpda_xr_gateway.dispatcher import Dispatcher
        from llmpda_xr_gateway.host import Host
        from llmpda_xr_gateway.lifecycle import LifecyclePipeline
        targets={}
        for label,fn in (('gateway',GatewayOwner.update),('dispatcher',Dispatcher.update),('observe',Host.observe),('lifecycle',LifecyclePipeline.update)):
            targets[(fn.__code__.co_filename,fn.__code__.co_qualname)]=label
        phase='profile'
        timing=Timing(targets)
        try:
            with timing:
                write('ready.json',dict(ready=True,pid=os.getpid()))
                deadline=time.monotonic()+25
                while not (OUT/'node-done.json').exists():
                    if time.monotonic()>=deadline:raise TimeoutError()
                    await APP.next_update_async()
        finally:result['timing']=timing.snapshot()
        assert result['timing']['restored'] and not result['timing']['failed']
        phase='unchanged';result['service_after']=service_facts(service)
        assert result['service_after']==before
        result['media_after']=media();result['passed']=True
    except BaseException as error:result['failures'].append(failure(phase,error))
    finally:
        # Each cleanup observation remains separate from process exit and control outcome.
        for cleanup_phase in ('disable','resources','stage_close'):
            try:
                if cleanup_phase=='disable':
                    APP.get_extension_manager().set_extension_enabled_immediate('llmpda.xr.participant',False)
                    from omni.kit.xr.core import XRCore
                    deadline=time.monotonic()+35
                    while XRCore.get_singleton().is_xr_enabled():
                        if time.monotonic()>=deadline:raise TimeoutError()
                        await APP.next_update_async()
                    await barrier(context)
                elif cleanup_phase=='resources':
                    assert media()['status'] is None
                    if runtime_captured:assert settings.get(runtime_path)==initial_runtime
                    if owner is not None:
                        assert owner.subscription is None and not owner.server.workers and not owner.journal.status()['writer_alive']
                        assert not xr_audit_owner_status().busy
                        path=Path(owner.journal.status()['path']);assert path.stat().st_size<=32768
                        raw=path.read_bytes();rows=raw.splitlines()
                        result['journal']=dict(lines=len(rows),sha256=hashlib.sha256(raw).hexdigest(),header_only=len(rows)==1)
                        assert len(rows)==1
                    if before is not None:assert service_facts(service)==before
                else:
                    if context.get_stage() is not None:
                        await barrier(context);await context.close_stage_async()
                    assert context.get_stage() is None
                result['cleanup'].append(dict(phase=cleanup_phase,passed=True))
            except BaseException as error:
                result['cleanup'].append(dict(phase=cleanup_phase,passed=False))
                result['failures'].append(failure(cleanup_phase,error));result['passed']=False
        write('native-result.json',result)
        APP.post_quit(0 if result['passed'] else 1)

asyncio.ensure_future(run())
