"""File-only preparation. Never import native APIs or execute a probe."""
import difflib,hashlib,json
from pathlib import Path
ROOT=Path('D:/ov/LLM-PDA-Simulator')
BASE=ROOT/'docs/qa/evidence/TASK-0028'
OLD=BASE/'owner_override_1_20261003/qa/manual_normal_owner_1'
NEW=Path(__file__).resolve().parent/'scale_shutdown_smoke_1'
NEW.mkdir(exist_ok=True)
def change(text,old,new):
    assert text.count(old)==1,(old[:80],text.count(old))
    return text.replace(old,new,1)
def emit(name,text):
    (NEW/name).write_text(text,encoding='utf-8')
    if (OLD/name).exists():
        prior=(OLD/name).read_text(encoding='utf-8-sig')
        (NEW/(name+'.diff')).write_text(''.join(difflib.unified_diff(prior.splitlines(True),text.splitlines(True),fromfile='preserved/'+name,tofile='new/'+name)),encoding='utf-8')
for name in ('collector.py','graph_readonly.py','callback_snapshot.py','collect_layer.py','collect_identity.py','owner_process_path.py'):
    (NEW/name).write_bytes((OLD/name).read_bytes())
(NEW/'scale_readonly.py').write_bytes((Path(__file__).resolve().parent/'scale_readonly_prepared.py').read_bytes())
p=(OLD/'meta_visible_probe.py').read_text(encoding='utf-8-sig')
p=change(p,'from callback_snapshot import snapshot as named_callback_snapshot','from callback_snapshot import snapshot as named_callback_snapshot\nfrom scale_readonly import observe as scale_observe')
p=change(p,"def save(): write('native_evidence.json',STATE)","def save():\n    begin=time.monotonic();write('native_evidence.json',STATE)\n    STATE.setdefault('evidence_write_timing',[]).append({'seconds':time.monotonic()-begin,'utc':utc()})")
p=change(p,"STATE['post_quit']={'utc':utc(),'observed':True};save()","write('post_quit_receipt.json',{'run_id':RUN,'utc':utc(),'monotonic':time.monotonic(),'observed':True})")
p=change(p,"STATE['qa_release']={'before':count,'after':len(OBSERVERS),'utc':utc()};save()","write('qa_release_receipt.json',{'run_id':RUN,'before':count,'after':len(OBSERVERS),'utc':utc(),'monotonic':time.monotonic()})")
p=change(p,"        save()\n    def cleanup_read", "        # Detached report is flushed once before quit, not after every cleanup read.\n    def cleanup_read")
p=change(p,"value=action();cleanup_record(name,value,predicate(value))","begin=time.monotonic()\n            value=action();cleanup_record(name,value,predicate(value))\n            STATE.setdefault('cleanup_operation_timing',[]).append({'name':name,'seconds':time.monotonic()-begin,'utc':utc()})")
p=change(p,"'bound_seconds':300","'bound_seconds':50")
start=p.index('        # Lightweight detached public observations;')
end=p.index('    except Exception as exc:\n        exit_code=1;',start)
p=p[:start]+'''        # Initial scale/output smoke only; no manual input, trial motion or QA setters.
        snapshots=0;next_sample=activation;output_recorded=False
        while time.monotonic()-activation<45:
            await APP.next_update_async();now=time.monotonic()
            if now-activation>=45 or (OUT/'external_stop.json').exists():break
            if now<next_sample:continue
            begin=time.monotonic();values=native(owner,core,xrs,openxr)
            values['elapsed_since_activation']=now-activation;status=values['adapter']
            check('candidate_no_duplicate_initialization',all(type(status[k]) is int and 0<=status[k]<=1 for k in ('initial_view_attempt_count','initial_view_count','calibration_count')),status)
            check('no_candidate_runtime_error',not status['runtime_error'] and not status['cleanup_error'],status)
            check('active_native_prevention_false',all(values['resolved_vr'][k]['value'] is False and values['resolved_vr'][k]['type']=='bool' for k in ('matteObject/overrideStage','alphaBlend/overrideStage','alphaBlend/translucencyAsOpacityOverride')),values['resolved_vr'])
            check('active_scale_true_one',xrs.get_setting(('profile/persistent/scale/relative','vr')) is True and type(xrs.get_setting(('profile/persistent/scale/factor','vr'))) is float and xrs.get_setting(('profile/persistent/scale/factor','vr'))==1.0,{'relative':plain(xrs.get_setting(('profile/persistent/scale/relative','vr'))),'factor':plain(xrs.get_setting(('profile/persistent/scale/factor','vr')))})
            if len(STATE['samples'])>=50:break
            STATE['samples'].append(values)
            STATE.setdefault('probe_work',[]).append({'operation':'light_native_sample','seconds':time.monotonic()-begin,'utc':utc()})
            if values['session_handle']!=0 and values['xr_enabled'] is True and not (OUT/'native_identity_ready.json').exists():
                write('native_identity_ready.json',{'run_id':RUN,'activation_request':STATE['activation_request'],'actual':values})
                write('enabled_graph_actual_session.json',complete_enabled_graph(manager,json.loads((ROOT/'apps/kit1103/application_provenance.json').read_text())))
            eligible=values['display_enabled'] is True and values['head'] is not None and type(values['head']['validity_flags']) is int and values['head']['validity_flags']&3==3 and status['output_confirmed'] is True
            if eligible and snapshots<3:
                observation=scale_observe(core,xrs,stage,plain,utc)
                STATE.setdefault('scale_observations',[]).append(observation)
                write('scale_observation_'+str(snapshots)+'.json',observation);snapshots+=1
                check('public_scale_observation_supported_'+str(snapshots),not observation['errors'],observation)
                snap,texts=source(stage,'active_scale_'+str(snapshots));same_source(before,snap,before_texts,texts)
            if eligible and not output_recorded:
                check('candidate_once_initialization_and_output',all(status[k]==1 for k in ('initial_view_attempt_count','initial_view_count','calibration_count')),status)
                check('actual_driver_anchor',core.get_stage_anchor_prim_path()=='/World/WizardVehicle1/Vehicle/DriverCamera',core.get_stage_anchor_prim_path())
                for eye in ('hmdLeft','hmdRight'):
                    stem=OUT/('baseline_'+eye);core.schedule_capture_display_frame(str(stem),eye,capture_output='color')
                    STATE['capture_requests'].append({'phase':'baseline','eye':eye,'stem':str(stem),'utc':utc()})
                output_recorded=True
            next_sample=now+1
        STATE['active_end_elapsed']=time.monotonic()-activation
        if STATE['active_end_elapsed']>50:raise AssertionError('bounded_active50')
        check('actual_output_and_public_scale',output_recorded and snapshots==3,{'output':output_recorded,'scale_snapshots':snapshots})
        check('actual_both_eye_files',all((OUT/('baseline_'+eye+'.png')).is_file() for eye in ('hmdLeft','hmdRight')),STATE['capture_requests'])
        identity=json.loads((OUT/'meta_device_identity.json').read_text()) if (OUT/'meta_device_identity.json').exists() else None
        STATE['actual_device_identity']=identity
        check('actual_Meta_VR_Glasses_identity',identity is not None and identity.get('verified') is True,identity)
''' +p[end:]
p=change(p,"if STATE['status']=='RUNNING':STATE['status']='HEAD_OBSERVATIONS_COLLECTED_PENDING_IMAGE_UI_REVIEW_AND_REMAINING_ACCEPTANCE'","if STATE['status']=='RUNNING':STATE['status']='SCALE_OUTPUT_SMOKE_PENDING_IMAGE_UI_LOG_AND_PROCESS_GATES'")
p=change(p,"STATE['app_quit_request']={'monotonic':time.monotonic(),'utc':utc(),'exit_code':exit_code};save();APP.post_quit(exit_code)","save()  # Full detached report before the small actual-call interval; never in shutdown callbacks.\n        receipt={'run_id':RUN,'monotonic':time.monotonic(),'utc':utc(),'requested_exit_code':exit_code}\n        write('app_quit_call_begin.json',receipt)\n        receipt['actual_call_before_monotonic']=time.monotonic();receipt['actual_call_before_utc']=utc()\n        APP.post_quit(exit_code)\n        receipt['actual_call_return_monotonic']=time.monotonic();receipt['actual_call_return_utc']=utc()\n        write('app_quit_call_return.json',receipt)")
emit('meta_visible_probe.py',p)
w=(OLD/'run_meta_visible.py').read_text(encoding='utf-8-sig')
w=w.replace('c202882adeec130ad6b02f6e88067199b8dd1846884281a9156be2d8146068aa','91ca90c1b20b2b3e69569e022e0de908edf3742c228fec33bf0531bbaf350bf5').replace('xr-task-03-initial-view-pin1-preqa-anchor.json','xr-task-03-scale-override2-preqa-anchor.json')
w=w.replace("HERE.parent/'candidate_initial_view_acceptance_1/tier1_initial_view_pin1_summary.json'","HERE.parent/'tier1_scale_override2_summary.json'")
w=w.replace("==151","==154").replace("len(root_gate['evidence'])==151","len(root_gate['evidence'])==154")
# Move existing identity/endpoint predicate into a helper, unchanged; call in parent-poll path.
a=w.index('                now=time.monotonic()\n                remaining=')
b=w.index("                wrapper['owned_shutdown_samples'].append(sample);",a)
body=w[a:b]
body=body.replace('                ','    ')
helper="\ndef shutdown_sample(proc,rows,identities_for_deadline,quit_request):\n"+body+"    return sample\n"
w=change(w,'\ndef main():',helper+'\ndef main():')
w=change(w,"start=time.monotonic();last_inventory=0;observed=set();meta_thread=None;identity_thread=None;layer_thread=None","start=time.monotonic();last_inventory=0;observed=set();meta_thread=None;identity_thread=None;layer_thread=None\n        wrapper['owned_shutdown_samples']=[];quit_request=None;last_shutdown_sample=0;rows=before")
old="""            evidence_path=out/'native_evidence.json'
            if evidence_path.exists():
                evidence=json.loads(evidence_path.read_text())
                quit_request=evidence.get('app_quit_request')
                if quit_request and time.monotonic()-quit_request['monotonic']>30:
                    wrapper['shutdown_timeout']=True;break
"""
new="""            marker=out/'app_quit_call_begin.json'
            if quit_request is None and marker.exists():quit_request=json.loads(marker.read_text())
            if quit_request:
                # Conservative deadline starts at the tiny BEFORE-call marker; never extended.
                identities_for_deadline={(r['ProcessId'],r['CreationDate'],r['ExecutablePath']) for r in wrapper['process_history']}
                if time.monotonic()-last_shutdown_sample>=.5:
                    rows=inventory();sample=shutdown_sample(proc,rows,identities_for_deadline,quit_request)
                    wrapper['owned_shutdown_samples'].append(sample);last_shutdown_sample=time.monotonic()
                    wrapper['all_owned_absent_within_30s']=sample['actual_poll']==0 and not sample['remaining_owned'] and not sample['owned_endpoints'] and not sample['ambiguous_endpoints'] and sample['quit_elapsed_seconds']<=30
                    write(out/'wrapper.json',wrapper)
                if time.monotonic()-quit_request['monotonic']>=30:
                    wrapper['shutdown_timeout']=not wrapper.get('all_owned_absent_within_30s',False);break
"""
w=change(w,old,new)
# Final parent exit can precede descendants: finish the same deadline before hashing or joins.
start=w.index('        try:\n            shared_after=shared_profiles()')
stop=w.index("        write(out/'processes_after.json',rows)",start)
w=w[:start]+'''        if quit_request is None and (out/'app_quit_call_begin.json').exists():quit_request=json.loads((out/'app_quit_call_begin.json').read_text())
        identities_for_deadline={(r['ProcessId'],r['CreationDate'],r['ExecutablePath']) for r in wrapper['process_history']}
        if quit_request:
            while not wrapper.get('all_owned_absent_within_30s',False):
                rows=inventory();sample=shutdown_sample(proc,rows,identities_for_deadline,quit_request)
                wrapper['owned_shutdown_samples'].append(sample)
                wrapper['all_owned_absent_within_30s']=sample['actual_poll']==0 and not sample['remaining_owned'] and not sample['owned_endpoints'] and not sample['ambiguous_endpoints'] and sample['quit_elapsed_seconds']<=30
                write(out/'wrapper.json',wrapper)
                if wrapper['all_owned_absent_within_30s'] or sample['quit_elapsed_seconds']>=30:break
                time.sleep(min(.5,max(0,30-sample['quit_elapsed_seconds'])))
            wrapper['shutdown_timeout']=not wrapper['all_owned_absent_within_30s']
        else:
            wrapper['all_owned_absent_within_30s']=False
            wrapper['shutdown_deadline_observation']='NOT_CAPTURED: no actual-quit marker'
            rows=inventory()
        # Refresh actual poll after independent deadline observation; no inferred exit code.
        wrapper.update(has_exited=proc.poll() is not None,process_exit_code=proc.poll(),termination_kind='NATURAL' if proc.poll() is not None else 'UNRESOLVED')
        write(out/'wrapper.json',wrapper)
        try:
            shared_after=shared_profiles();write(out/'shared_profiles_after.json',shared_after)
            wrapper['shared_profile_rows_match']=all(row['scope_valid'] for row in shared_after)
        except Exception as exc:
            wrapper['shared_profile_rows_match']=False
            wrapper['shared_profile_collection_error']={'type':type(exc).__name__,'message':str(exc)}
''' +w[stop:]
emit('run_meta_visible.py',w)
rows=[]
for path in sorted(NEW.glob('*.py')):
    rows.append({'path':str(path),'sha256':hashlib.sha256(path.read_bytes()).hexdigest()})
(NEW/'preparation_checkpoint.json').write_text(json.dumps({'status':'PREPARATION_ONLY_NOT_EXECUTED','files':rows,'predecessor':str(OLD),'expected_anchor_digest':'91ca90c1b20b2b3e69569e022e0de908edf3742c228fec33bf0531bbaf350bf5','required_count':154,'launch_hold':'Root successor readiness and probe review required'},indent=2),encoding='utf-8')
print(json.dumps(rows))
