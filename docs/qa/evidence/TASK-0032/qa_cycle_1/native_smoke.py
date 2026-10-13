import asyncio,json,os,pathlib,subprocess,time,traceback
import omni.kit.app,omni.usd,omni.timeline
ROOT=pathlib.Path('D:/ov/LLM-PDA-Simulator');OUT=pathlib.Path(os.environ['TASK32_QA_OUT']);APP=omni.kit.app.get_app()
checks=[]
def save(): (OUT/'native.json').write_text(json.dumps({'checks':checks},indent=2))
def check(name,ok,value=None):
    checks.append({'name':name,'passed':bool(ok),'observed':value,'time':time.time()});save();assert ok,(name,value)
async def updates(n):
    for _ in range(n):await APP.next_update_async()
async def barrier(label):
    from omni.kit.viewport.utility import get_active_viewport
    context=omni.usd.get_context();stage_id=context.get_stage_id();viewport=get_active_viewport('')
    check(label+'_matching_viewport',viewport is not None and viewport.usd_context_name=='')
    await asyncio.wait_for(context.next_frame_async(viewport=viewport,n_frames=2),30)
    check(label+'_rendered_frames',context.get_stage_id()==stage_id)
async def run():
    code=0;owner=None;client=None
    manager=APP.get_extension_manager()
    try:
        await updates(10)
        check('kit_version',APP.get_kit_version().startswith('110.3.0'),APP.get_kit_version())
        check('ordinary_participant_enabled',manager.is_extension_enabled('llmpda.xr.participant'))
        context=omni.usd.get_context();opened=await context.open_stage_async(str(ROOT/'scenes/highway_v4_physics.usda'))
        check('scene_open',opened[0],str(opened));await barrier('after_open');await updates(5)
        from llmpda_xr_participant.media import render_completion
        begin=time.monotonic();await asyncio.wait_for(render_completion(),5)
        check('repaired_default_barrier_actual_frames',True,{'seconds':time.monotonic()-begin,'stage_id':context.get_stage_id()})
        from llm_pda_simulator.extension import get_existing_study_service
        from llm_pda_simulator.xr_command_audit import xr_audit_owner_status
        status=xr_audit_owner_status();owner=status.owner
        check('ordinary_gateway_claimed',status.busy and owner is not None,status.disposition)
        service,stage=get_existing_study_service()
        check('same_editor_service_no_panel_no_preseed',owner.host.service is service and owner.host.stage is stage and stage is context.get_stage())
        check('explicit_v4',owner.host.protocol_version==owner.sessions.protocol_version==owner.server.protocol_version==4)
        check('initial_native_empty',service.status().state.value=='empty',service.status().state.value)
        with (OUT/'client.log').open('wb') as log:
            client=subprocess.Popen(['C:/Users/Dhru/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/bin/node.exe',str(pathlib.Path(__file__).with_name('smoke_client.mjs'))],env=os.environ.copy(),stdout=log,stderr=subprocess.STDOUT)
            (OUT/'client_ownership.json').write_text(json.dumps({'pid':client.pid,'owned_direct_child':True}))
            deadline=time.monotonic()+25
            while client.poll() is None and time.monotonic()<deadline:await updates(1)
            if client.poll() is None:client.terminate();client.wait(5)
            check('production_v4_tls_commands',client.returncode==0,client.returncode)
        await updates(3)
        check('native_reset_after_three_updates',service.status().state.value=='armed' and omni.timeline.get_timeline_interface().get_current_time()==0,{'state':service.status().state.value,'time':omni.timeline.get_timeline_interface().get_current_time()})
    except Exception:
        code=1;(OUT/'failure.txt').write_text(traceback.format_exc());print(traceback.format_exc())
    finally:
        try:
            manager.set_extension_enabled_immediate('llmpda.xr.participant',False)
            from omni.kit.xr.core import XRCore
            from llm_pda_simulator.xr_command_audit import xr_audit_owner_status
            core=XRCore.get_singleton();deadline=time.monotonic()+35
            while core.is_xr_enabled() and time.monotonic()<deadline:await updates(1)
            check('native_xr_inactive',not core.is_xr_enabled())
            await barrier('after_owned_disable')
            if owner is not None:
                check('gateway_resources_released',owner.subscription is None and not owner.server.workers and not owner.journal.status()['writer_alive'])
                check('ownership_claim_released',not xr_audit_owner_status().busy)
                journal=pathlib.Path(owner.journal.status()['path']);(OUT/'command_journal.ndjson').write_bytes(journal.read_bytes())
        except Exception:
            code=1;(OUT/'cleanup_failure.txt').write_text(traceback.format_exc());print(traceback.format_exc())
        try:
            omni.timeline.get_timeline_interface().stop();await updates(3);await barrier('before_close')
            await omni.usd.get_context().close_stage_async();await updates(5)
            check('stage_closed_without_save',omni.usd.get_context().get_stage() is None)
        except Exception:
            code=1;(OUT/'stage_cleanup_failure.txt').write_text(traceback.format_exc());print(traceback.format_exc())
        save();(OUT/'quit.json').write_text(json.dumps({'code':code,'time':time.time()}));APP.post_quit(code)
asyncio.ensure_future(run())
