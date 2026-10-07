import asyncio, hashlib, json, os, pathlib, subprocess, time, traceback
import omni.kit.app, omni.usd, omni.timeline
ROOT=pathlib.Path('D:/ov/LLM-PDA-Simulator')
OUT=pathlib.Path(os.environ['TASK31_QA_OUT'])
APP=omni.kit.app.get_app()
checks=[]
barriers=[]
def save(): (OUT/'native.json').write_text(json.dumps({'checks':checks},indent=2),encoding='utf-8')
def check(name,ok,value=None):
    checks.append({'name':name,'passed':bool(ok),'observed':value,'time':time.time()});save()
    assert ok,(name,value)
async def updates(n):
    for _ in range(n):await APP.next_update_async()
async def rendered_barrier(label):
    from omni.kit.viewport.utility import get_active_viewport
    from omni.kit.xr.core import XRCore
    context=omni.usd.get_context()
    stage=context.get_stage()
    viewport=get_active_viewport('')
    if viewport is None or stage is None or viewport.usd_context_name != '':
        raise RuntimeError('Missing matching public viewport/stage')
    begin=time.monotonic()
    flags_before={'enabled':XRCore.get_singleton().is_xr_enabled(),'display':XRCore.get_singleton().is_xr_display_enabled()}
    await asyncio.wait_for(context.next_frame_async(viewport=viewport,n_frames=2),timeout=30)
    if context.get_stage() is not stage:
        raise RuntimeError('Stage changed during rendering barrier')
    receipt={'label':label,'api':'UsdContext.next_frame_async','n_frames':2,'seconds':time.monotonic()-begin,'viewport_handle':viewport.frame_info.get('viewport_handle'),'xr_before':flags_before,'xr_after':{'enabled':XRCore.get_singleton().is_xr_enabled(),'display':XRCore.get_singleton().is_xr_display_enabled()},'time':time.time()}
    barriers.append(receipt)
    (OUT/'render_barriers.json').write_text(json.dumps(barriers,indent=2))
    check('rendered_barrier_'+label,True,receipt)

async def run():
    code=0; service=None; owner=None
    try:
        await updates(10)
        check('native_version',APP.get_kit_version().startswith('110.3.0'),APP.get_kit_version())
        context=omni.usd.get_context()
        opened=await context.open_stage_async(str(ROOT/'scenes/highway_v4_physics.usda'))
        check('scene_open',opened[0],str(opened));await updates(10)
        await rendered_barrier('after_open')
        stage=context.get_stage()
        check('ego_prim',stage.GetPrimAtPath('/World/WizardVehicle1/Vehicle').IsValid())
        from llm_pda_simulator import extension as simulator
        from llmpda_xr_gateway import extension as gateway
        editor=simulator._published_owner()._scenario_editor
        service=editor._ensure_manager()
        await updates(5)
        owner=gateway._active
        check('gateway_started',owner is not None)
        check('explicit_v3_pin',owner.host.protocol_version==owner.sessions.protocol_version==owner.server.protocol_version==3,os.environ.get('LLMPDA_XR_CONTROL_VERSION'))
        check('audit_writer_owned',owner.journal is not None and owner.journal.status()['writer_alive'],{k:v for k,v in owner.journal.status().items() if k!='path'})
        check('same_service',owner.host.service is service is simulator.get_existing_study_service()[0],{'editor':id(service),'gateway':id(owner.host.service)})
        check('gateway_available',owner.host.snapshot['state']!='UNAVAILABLE',owner.host.snapshot)
        with (OUT/'client.log').open('wb') as log:
            client=subprocess.Popen(['C:/Users/Dhru/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/bin/node.exe',str(pathlib.Path(__file__).with_name('smoke_client.mjs'))],env=os.environ.copy(),stdout=log,stderr=subprocess.STDOUT)
            deadline=time.monotonic()+15
            while client.poll() is None and time.monotonic()<deadline:await updates(1)
            if client.poll() is None:client.terminate();client.wait(5)
            check('production_js_verified_tls',client.returncode==0,{'exit':client.returncode})
        config=json.loads(pathlib.Path(os.environ['LLMPDA_XR_GATEWAY_CONFIG']).read_text())
        bundle=config['catalog'][0]
        result=service.prepare_trial(bundle['scenario'],bundle['condition'],runtime_mode='VALIDATION')
        check('local_prepare',result[0] is True,str(result))
        service.prepare_warning(bundle['context'])
        check('local_warning_prepared',service.preparation_status()['status']=='PREPARED',service.preparation_status())
        receipt=service.start(bundle['context'])
        await updates(5)
        check('local_start',service.status().state.value=='running',str(receipt))
        service.reset();await updates(3)
        check('local_reset',service.status().state.value=='armed',str(service.status()))
    except Exception:
        code=1;(OUT/'failure.txt').write_text(traceback.format_exc());print(traceback.format_exc())
    finally:
        try:
            if owner is not None:
                begin=time.monotonic();owner.shutdown()
                check('gateway_shutdown',not owner.server.workers and owner.subscription is None and not owner.journal.status()['writer_alive'],{'seconds':time.monotonic()-begin,'workers':len(owner.server.workers)})
                if service:check('borrowed_service_alive',not service.status().closed)
                audit_path=pathlib.Path(owner.journal.status()['path'])
                (OUT/'command_journal.ndjson').write_bytes(audit_path.read_bytes())
                records=[json.loads(line) for line in audit_path.read_text().splitlines()]
                check('pretrial_rejection_durable',len(records)==3 and records[1]['phase']=='intent' and records[2]['phase']=='outcome' and records[2]['accepted'] is False,[{'phase':r.get('phase'),'accepted':r.get('accepted'),'reason':r.get('reason')} for r in records])
                check('journal_closed',not owner.journal.status()['writer_alive'],{k:v for k,v in owner.journal.status().items() if k!='path'})
        except Exception:
            code=1;(OUT/'cleanup_failure.txt').write_text(traceback.format_exc())
        try:
            omni.timeline.get_timeline_interface().stop()
            await updates(3)
            await rendered_barrier('before_close')
            await omni.usd.get_context().close_stage_async()
            await updates(5)
            check('qa_stage_closed_without_save',omni.usd.get_context().get_stage() is None)
        except Exception:
            code=1;(OUT/'stage_cleanup_failure.txt').write_text(traceback.format_exc())
        save();(OUT/'quit.json').write_text(json.dumps({'code':code,'time':time.time()}));APP.post_quit(code)
asyncio.ensure_future(run())



