"""QA-only entry: unchanged native bootstrap plus public service smoke."""
import asyncio,json,os,runpy,time,traceback,hashlib
from pathlib import Path
ROOT=Path(os.environ['LLMPDA_XR_DEMO_ROOT']);OUT=Path(os.environ['TASK36_QA_OUT'])
runpy.run_path(str(ROOT/'tools/xr_demo_kit_bootstrap.py'),run_name='__main__')
import omni.kit.app,omni.usd,omni.timeline
from pxr import UsdGeom
APP=omni.kit.app.get_app();checks=[];archives=[]
def save(name,value):(OUT/name).write_text(json.dumps(value,indent=2,default=str)+'\n')
def check(name,ok,value=None):
    checks.append({'name':name,'passed':bool(ok),'observed':value,'at':time.time()});save('native-checks.json',checks)
    if not ok:raise AssertionError(name)
async def updates(n=1):
    for _ in range(n):await asyncio.wait_for(APP.next_update_async(),15)
def positions(stage):
    cache=UsdGeom.XformCache()
    return {p:list(cache.GetLocalToWorldTransform(stage.GetPrimAtPath(p)).ExtractTranslation()) for p in ('/World/WizardVehicle1/Vehicle','/World/DrivingDemo/CenterFrontVehicle')}
def facts(service,stage):
    return {'runtime_state':service.status().state.value,'trial':service.trial_status(),'timeline':omni.timeline.get_timeline_interface().is_playing(),'positions':positions(stage)}
def archive(service):
    logger=service.trial_status()['logger']
    for key in ('last_saved_csv','last_saved_events'):
        value=logger.get(key)
        if not value or any(x['source']==value for x in archives):continue
        p=Path(value);raw=p.read_bytes();dest=OUT/('trial-'+p.name)
        with dest.open('xb') as f:f.write(raw)
        archives.append({'source':value,'copy':dest.name,'sha256':hashlib.sha256(raw).hexdigest()})
    save('scientific-logs.json',archives)
async def main():
    service=None;passed=False
    try:
        until=time.monotonic()+210
        while not (OUT/'begin.json').exists() and time.monotonic()<until:await updates()
        check('controller_ready_before_public_controls',(OUT/'begin.json').exists())
        from llm_pda_simulator.extension import get_existing_study_service
        from llmpda_xr_participant.extension import get_media_status,get_media_diagnostics
        service,stage=get_existing_study_service()
        check('existing_editor_service_and_scene',service is not None and stage is omni.usd.get_context().get_stage() and Path(stage.GetRootLayer().realPath).resolve()==(ROOT/'scenes/highway_v4_physics.usda').resolve())
        check('exact_live_kit',APP.get_kit_version().startswith('110.3.'),APP.get_kit_version())
        check('initial_empty_paused',service.status().state.value=='empty' and not omni.timeline.get_timeline_interface().is_playing(),facts(service,stage))
        media=get_media_status();check('native_media_owner_ready',media is not None and media['profile_owned'] and not media['failed'],{'status':media,'diagnostics':get_media_diagnostics()})
        scenario=json.loads((ROOT/'scenarios/m8_condition_demo.json').read_text());condition=json.loads((ROOT/'conditions/no_warning_control.json').read_text())
        context={'participant_id':'QA36_SMOKE_'+os.environ['LLMPDA_XR_DEMO_RUN_ID'],'session_id':'cycle2_native_smoke','trial_number':1,'condition_id':condition['condition_id']}
        result=service.prepare_trial(scenario,condition,runtime_mode='VALIDATION');check('pc_prepare_trial',result[0],result)
        result=service.prepare_warning(context);check('pc_prepare_warning',result['status']=='PREPARED',result)
        initial=positions(stage);save('prepared.json',facts(service,stage))
        service.run(context);await updates(3)
        check('pc_start_running',service.status().state.value=='running' and omni.timeline.get_timeline_interface().is_playing(),facts(service,stage))
        until=time.monotonic()+70
        while service.trial_status()['time_s']<1.0 and time.monotonic()<until:await updates()
        current=facts(service,stage);save('running.json',current)
        check('native_trial_time_advances',current['trial']['time_s']>=1.0,current)
        check('native_ego_and_traffic_motion',current['positions']['/World/WizardVehicle1/Vehicle'][2]>initial['/World/WizardVehicle1/Vehicle'][2]+.01 and current['positions']['/World/DrivingDemo/CenterFrontVehicle'][2]>initial['/World/DrivingDemo/CenterFrontVehicle'][2]+.01,current['positions'])
        service.reset();await updates(3);reset=facts(service,stage);save('reset.json',reset)
        check('pc_reset_deterministic',reset['trial']['time_s']==0 and not reset['timeline'] and not reset['trial']['events_fired'] and reset['trial']['hmi']['history_count']==0 and not reset['trial']['logger']['active'] and all(abs(reset['positions'][p][i]-initial[p][i])<1e-5 for p in initial for i in range(3)),reset)
        archive(service)
        service.run(context);await updates(3);service.abort();await updates(3);aborted=facts(service,stage);save('aborted.json',aborted)
        check('pc_abort_paused_finalized',not aborted['timeline'] and not aborted['trial']['logger']['active'],aborted)
        archive(service);check('preserved_prior_trial_logs',bool(archives) and all(hashlib.sha256(Path(r['source']).read_bytes()).hexdigest()==r['sha256'] for r in archives))
        passed=True
    except Exception:save('native-failure.json',{'traceback':traceback.format_exc()})
    finally:
        if service is not None and omni.timeline.get_timeline_interface().is_playing():
            try:service.abort();await updates(3);archive(service)
            except Exception:save('native-abort-failure.json',{'traceback':traceback.format_exc()})
        save('native-result.json',{'passed':passed,'at':time.time(),'checks':checks})
asyncio.ensure_future(main())
