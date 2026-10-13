import asyncio,json,os,pathlib,subprocess,time,traceback
import omni.kit.app,omni.usd,omni.timeline,omni.ui
from pxr import UsdGeom
import hashlib
ROOT=pathlib.Path('D:/ov/LLM-PDA-Simulator');OUT=pathlib.Path(os.environ['TASK32_QA_OUT']);APP=omni.kit.app.get_app()
checks=[];saved_logs=[]
def save(): (OUT/'native.json').write_text(json.dumps({'checks':checks,'saved_logs':saved_logs},indent=2))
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
def positions(stage):return {n:list(UsdGeom.XformCache().GetLocalToWorldTransform(stage.GetPrimAtPath(p)).ExtractTranslation()) for n,p in [('ego','/World/WizardVehicle1/Vehicle'),('front','/World/DrivingDemo/CenterFrontVehicle')]}
def visible():
 w=omni.ui.Workspace.get_window('LLM-PDA Participant Warning');return w is not None and w.visible
def archive(service,label):
 row={'label':label,'files':[]}
 for key in ('last_saved_csv','last_saved_events'):
  p=pathlib.Path(service.trial_status()['logger'][key]);data=p.read_bytes();target=OUT/(label+'_'+p.name);assert not target.exists();target.write_bytes(data);row['files'].append(dict(path=str(p),copy=target.name,sha256=hashlib.sha256(data).hexdigest()))
 saved_logs.append(row);save()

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
        initial=None;frozen=None;case=None
        stage=context.get_stage()
        with (OUT/'client.log').open('wb') as log:
            client=subprocess.Popen(['C:/Users/Dhru/.cache/codex-runtimes/codex-primary-runtime/dependencies/node/bin/node.exe',str(pathlib.Path(__file__).with_name('feature_client.mjs'))],env=os.environ.copy(),stdout=log,stderr=subprocess.STDOUT)
            (OUT/'client_ownership.json').write_text(json.dumps({'pid':client.pid,'owned_direct_child':True}))
            deadline=time.monotonic()+180;action_id=1
            while client.poll() is None and time.monotonic()<deadline:
                path=OUT/f'action_{action_id}.json'
                if path.exists():
                    request=json.loads(path.read_text());action=request['action'];result={}
                    try:
                        if action=='prepared':
                            case=request['case'];initial=positions(stage);frozen=service.prepared_warning().plan_copy()
                            check('native_prepared_'+case,service.preparation_status()['status']=='PREPARED' and service.status().state.value=='armed')
                        elif action=='baseline':
                            samples=[];last=-1;frames=0;begin=time.monotonic();during=after=False;is_visual=case=='visual'
                            while omni.timeline.get_timeline_interface().is_playing() and time.monotonic()-begin<120 and frames<3000 and service.trial_status()['time_s']<20:
                                await updates(1);s=service.trial_status();frames+=1
                                if s['time_s']-last>.1:last=s['time_s'];samples.append(s)
                                if visible():during=True
                                if during and not visible():after=True
                                if not is_visual:assert not visible()
                            (OUT/('baseline_samples_'+case+'.json')).write_text(json.dumps(samples,indent=2,default=str));s=service.trial_status()
                            check('actual_natural_completion_'+case,s['state']=='COMPLETE' and service.status().state.value=='running' and not s['logger']['active'] and not omni.timeline.get_timeline_interface().is_playing(),s)
                            check('actual_scheduler_TOR_end_'+case,set(s['events_fired'])=={'diagnostic_early_tor','diagnostic_end'} and s['logger']['tor_time_s']==3.0,s['events_fired'])
                            check('automation_release_'+case,any(x['time_s']<3 and x['automation_active'] for x in samples) and any(x['state']=='MANUAL_DRIVING' and not x['automation_active'] for x in samples))
                            w=s['hmi']['last_warning'];check('frozen_plan_actual_hmi_'+case,s['hmi']['history_count']==1 and w['warning_plan']==frozen and w['presented']==is_visual and w['backend_status']==({'visual_text':True} if is_visual else {}),w)
                            check('warning_cleared_'+case,not visible() and (not is_visual or during and after))
                            check('live_perception_'+case,any(x['ego_speed_mps'] is not None for x in samples));archive(service,'complete_'+case)
                        elif action=='reset':
                            await updates(3);s=service.trial_status();now=positions(stage)
                            check('exact_reset_after_three_updates_'+case,s['time_s']==0 and not s['events_fired'] and s['hmi']['history_count']==0 and s['ego_speed_mps'] is None and not visible() and not omni.timeline.get_timeline_interface().is_playing() and all(abs(now[k][i]-initial[k][i])<1e-5 for k in now for i in range(3)),{'status':s,'prepared':initial,'after':now});archive(service,'reset_'+str(action_id))
                        elif action=='running':
                            await updates(8);check('actual_running',service.status().state.value=='running' and service.trial_status()['logger']['active'])
                        elif action=='abort':
                            check('native_abort',service.status().state.value=='aborted' and service.trial_status()['state']=='ABORTED' and not service.trial_status()['logger']['active'] and not omni.timeline.get_timeline_interface().is_playing());archive(service,'abort')
                        elif action=='desktop_reset':
                            service.reset();await updates(3);check('public_desktop_reset',service.status().state.value=='armed' and service.trial_status()['time_s']==0 and not visible())
                        else:raise AssertionError('unknown action')
                        (OUT/f'action_{action_id}_result.json').write_text(json.dumps({'pass':True,'result':result}))
                    except Exception:
                        (OUT/f'action_{action_id}_result.json').write_text(json.dumps({'pass':False,'error':traceback.format_exc()}));raise
                    action_id+=1
                await updates(1)
            if client.poll() is None:client.terminate();client.wait(5)
            check('production_v4_feature_commands',client.returncode==0,client.returncode)
        check('logs_never_overwritten',all(hashlib.sha256(pathlib.Path(f['path']).read_bytes()).hexdigest()==f['sha256'] for r in saved_logs for f in r['files']))
    except Exception:
        code=1;(OUT/'failure.txt').write_text(traceback.format_exc());print(traceback.format_exc())
    finally:
        if client is not None and client.poll() is None:client.terminate();client.wait(5)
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
