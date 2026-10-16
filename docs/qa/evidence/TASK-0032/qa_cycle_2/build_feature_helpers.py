"""QA-only adaptation, executed before any feature launch; old evidence remains immutable."""
from pathlib import Path
import hashlib,json
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[4]
smoke=(HERE/'native_smoke.py').read_text()
prior=(ROOT/'docs/qa/evidence/TASK-0031/qa_cycle_3/native_feature.py').read_text()
utilities=prior[prior.index('def positions('):prior.index('def archive_journal(')]
smoke=smoke.replace('import omni.kit.app,omni.usd,omni.timeline','import omni.kit.app,omni.usd,omni.timeline,omni.ui\nfrom pxr import UsdGeom\nimport hashlib')
smoke=smoke.replace('checks=[]','checks=[];saved_logs=[]')
smoke=smoke.replace("{'checks':checks}","{'checks':checks,'saved_logs':saved_logs}")
smoke=smoke.replace('async def run():',utilities+'\nasync def run():')
start=smoke.index("        with (OUT/'client.log')")
end=smoke.index('    except Exception:',start)
body='''        initial=None;frozen=None;case=None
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
'''
smoke=smoke[:start]+body+smoke[end:]
smoke=smoke.replace('    finally:\n        try:', '    finally:\n        if client is not None and client.poll() is None:client.terminate();client.wait(5)\n        try:')
(HERE/'native_feature.py').write_text(smoke)
runner=(HERE/'run_native_smoke.py').read_text().replace("'smoke_'","'feature_'").replace('native_smoke.py','native_feature.py')
needle="    path.write_text(json.dumps(config))"
replacement="""    visual=json.loads((ROOT/'conditions/fixed_visual_only.json').read_text())
    base=config['catalog'][0]
    config['catalog'].append(dict(base,id='visual',label='Fixed visual diagnostic',condition=visual,context=dict(base['context'],trial_number=2,condition_id=visual['condition_id'])))
    path.write_text(json.dumps(config))"""
assert needle in runner
runner=runner.replace(needle,replacement)
(HERE/'run_native_feature.py').write_text(runner)
files=[HERE/n for n in ('native_smoke.py','smoke_client.mjs','native_feature.py','feature_client.mjs','run_native_feature.py')]
(HERE/'feature_adaptation_receipt.json').write_text(json.dumps({'source_helpers':{str(ROOT/'docs/qa/evidence/TASK-0031/qa_cycle_3/native_feature.py'):hashlib.sha256(prior.encode()).hexdigest()},'changes':['public current-task composition owner/service instead of legacy private editor access','production v4 PREPARE replaces local prepare','same unchanged admitted inputs and scientific assertions','existing smoke public shutdown/render barrier','bounded authoritative readiness polling'],'current_files':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files}},indent=2))
