"""Generate new evidence-local observer from immutable prior QA tooling."""
import hashlib,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=Path('D:/ov/LLM-PDA-Simulator')
OLD=HERE.parent.parent/'qa_repair_1/acceptance'
PREP=HERE.parent/'preparation'
for name in ('collector.py',): (HERE/name).write_bytes((OLD/name).read_bytes())
for name in ('cleanup_collector.py','evidence_writer.py'): (HERE/name).write_bytes((PREP/name).read_bytes())
probe=(OLD/'meta_smoke_probe.py').read_text()
probe=probe.replace('import collector','import collector\nfrom iso_observer import ISOObserver\nfrom cleanup_collector import collect_cleanup\nfrom evidence_writer import write_evidence\nWRITE_RETRIES=[]')
start=probe.index('def write(name,value):');end=probe.index('def save():',start)
probe=probe[:start]+"def write(name,value):\n    write_evidence(OUT/name,plain(value),WRITE_RETRIES)\n"+probe[end:]
probe=probe.replace("write('source_failure.json'", "write('source_failure_'+current['label']+'.json'")
probe=probe.replace("(OUT/'source_failure.diff')", "(OUT/('source_failure_'+current['label']+'.diff'))")
probe=probe.replace("    check('source_immutable_'+current['label'],same,current)","    if not same and 'first_source_failure' not in STATE: STATE['first_source_failure']=current\n    check('source_immutable_'+current['label'],same,current)")
probe=probe.replace('owner=None;stage=None;before=None;before_texts=None;closure=None;original={}','owner=None;stage=None;before=None;before_texts=None;closure=None;original={};iso=None')
needle="        activation=time.monotonic()"
probe=probe.replace(needle,"        iso=ISOObserver(stage,SETTINGS)\n        STATE['iso_before']=iso.main_snapshot('before')\n        check('initial_authored_iso100',STATE['iso_before']['has_authored_default'] and STATE['iso_before']['default']==100,STATE['iso_before'])\n        iso.register();STATE['diagnostic_registration_count']=2;save()\n"+needle)
probe=probe.replace("                set_receipts.append(","                if len(set_receipts)>=19: raise RuntimeError('QA set-return observation exceeded19')\n                set_receipts.append(")
probe=probe.replace("            STATE['post_set_receipts']=set_receipts", "            STATE['post_set_receipts']=set_receipts\n            STATE['set_return_observer']={'count':len(set_receipts),'profiler_restored':sys.getprofile() is previous_profile}")
start=probe.index('        next_sample=activation');end=probe.index('    except Exception as exc:',start)
probe=probe[:start]+'''        next_sample=activation
        while time.monotonic()-activation<49:
            await APP.next_update_async()
            now=time.monotonic()
            iso_values=iso.main_snapshot('main_update')
            lost=not iso_values['has_authored_default'] or iso_values['default']!=100
            if lost or now>=next_sample:
                snap,texts=source(stage,'iso_loss' if lost else 'active_'+str(len(STATE['samples'])))
                values=native(owner,core,xrs,openxr)
                values.update(elapsed_since_activation=now-activation,source=snap,iso=iso_values)
                STATE['samples'].append(values)
                STATE['iso_events']=iso.records();save()
                if lost:STATE['first_iso_loss']=iso_values;save()
                same_source(before,snap,before_texts,texts)
                check('native_exact_source_prevention_'+str(len(STATE['samples'])),all(values['resolved_vr'][key]['value'] is False for key in candidate.OVERRIDE_KEYS),values['resolved_vr'])
                if owner.get_status()['cleanup_error']: raise RuntimeError(owner.get_status()['cleanup_error'])
                next_sample=now+0.5
        STATE['active_end_elapsed']=time.monotonic()-activation;save()
        check('active_observation_within_bound',STATE['active_end_elapsed']<=50,STATE['active_end_elapsed'])
''' +probe[end:]
start=probe.index('    finally:\n        try:\n            if owner is not None:',probe.index('    except Exception as exc:',probe.index('async def run():')))
probe=probe[:start]+'''    finally:
        # On first source loss stop on the NEXT main update, not from callback.
        if STATE.get('first_iso_loss') is not None:
            await APP.next_update_async()
        def source_check(label):
            snap,texts=source(stage,label)
            same_source(before,snap,before_texts,texts)
            return snap
        def restore_check():
            after={p:copy.deepcopy(SETTINGS.get(p)) for p in original}
            STATE['settings_after']=plain(after)
            return {'count':len(original),'match':after==original,'before':plain(original),'after':plain(after)}
        def clean_check():
            STATE['after_stop']=owner.get_status()
            return not any(STATE['after_stop'][key] for key in ('viewing','stopping','cleanup_error','owned_anchor','owned_profile','owned_settings'))
        def release_candidate():
            release={};previous_profile=sys.getprofile()
            def observe_release(frame,event,arg):
                if event=='return' and frame.f_code.co_name=='_release_observers' and frame.f_code.co_filename.replace('\\\\','/').endswith('/llmpda_xr_meta_simulator/extension.py'):
                    service=frame.f_locals['self']
                    release.update(after_count=len(service._subscriptions),singleton_released=candidate.get_active_instance() is None)
            try:
                sys.setprofile(observe_release)
                manager.set_extension_enabled_immediate(manager.get_enabled_extension_id('llmpda.xr.meta_simulator'),False)
            finally:
                sys.setprofile(previous_profile)
                release['profiler_restored']=sys.getprofile() is previous_profile
                STATE['candidate_release']={'before_count':3,**release}
            return release
        def inactive_check():
            STATE['native_after_stop']=native(owner,core,xrs,openxr)
            if iso is not None:STATE['iso_after_inactive']=iso.main_snapshot('after_native_stop')
            return core.is_xr_enabled() is False
        try:
            if owner is not None:
                await collect_cleanup(STATE,{'stop':lambda:owner.stop_viewing('QA passive ISO diagnostic end'),
                    'source_after_disable':lambda:source_check('after_disable_request'),
                    'inactive':inactive_check,'settings_restored':restore_check,'ownership_clean':clean_check,
                    'source_after_stop':lambda:source_check('after_native_stop'),
                    'disk_closure':lambda:fingerprint.compare(closure),
                    'loaded_source':lambda:fingerprint.inspect_loaded_stage(closure,stage),
                    'release_candidate':release_candidate,'close_stage':omni.usd.get_context().close_stage_async,
                    'stage_closed':lambda:omni.usd.get_context().get_stage() is None})
        except Exception as exc:
            STATE['status']='FAIL'
            STATE['exceptions'].append({'phase':'cleanup_coordinator','type':type(exc).__name__,'message':str(exc),'traceback':traceback.format_exc()})
        finally:
            if iso is not None:
                STATE['iso_events']=iso.records()
                STATE['diagnostic_release']=iso.release()
                if STATE['diagnostic_release']['after']!=0 or STATE['diagnostic_release']['errors']:STATE['status']='FAIL'
            if STATE['status']=='RUNNING':STATE['status']='PASS_DIAGNOSTIC_NO_SOURCE_LOSS'
            exit_code=1 if STATE['status']=='FAIL' else 0
            STATE['app_quit_request']={'utc':utc(),'monotonic':time.monotonic(),'exit_code':exit_code}
            try:
                save();write('evidence_write_receipts.json',WRITE_RETRIES[:])
            finally:
                carb.log_info(f'LLMPDA_TASK3_QA RUN_END run_id={RUN} status={STATE["status"]}')
                APP.post_uncancellable_quit(exit_code)

asyncio.ensure_future(run())
'''
(HERE/'meta_smoke_probe.py').write_text(probe)
wrapper=(OLD/'run_native_smoke.py').read_text().replace('import threading\nfrom collect_meta import collect\n','')
start=wrapper.index('            if meta_thread is None and');end=wrapper.index('            evidence_path=',start)
wrapper=wrapper[:start]+wrapper[end:]
wrapper=wrapper.replace(';meta_thread=None','')
(HERE/'run_native_smoke.py').write_text(wrapper)
(HERE/'tier1_summary.json').write_bytes((OLD/'tier1_summary.json').read_bytes())
cleanup=(OLD/'check_cleanup.ps1').read_text().replace('qa_repair_1/acceptance/native_smoke','qa_repair_2/investigation/native_smoke')
(HERE/'check_cleanup.ps1').write_text(cleanup)
print('New diagnostic collector generated; no native calls')
