"""Four owner-approved diagnostic time-TOR trials, no saved-study changes."""
import copy
import hashlib
import json
from pathlib import Path
import time
from datetime import datetime, timezone

CASES = ('fixed_visual_only', 'fixed_audio_only', 'fixed_visual_audio', 'no_warning_control')
def utc(): return datetime.now(timezone.utc).isoformat()
def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()

async def run_case(binding,index,root,out,run_id,hashes,app,timeline,emit,check,source_capture,world,normalize_condition,normalize_scenario,boundary=None,desktop_capture=None):
    condition_id=CASES[index];label=str(index+1).zfill(2)+'_early_TOR_'+condition_id
    here=Path(__file__).resolve().parent
    fixture_path=here/'early_tor_fixture.json'
    check(label+'_diagnostic_fixture_hash',sha(fixture_path)==hashes['early_tor_fixture.json'],None)
    scenario=json.loads(fixture_path.read_text(encoding='utf-8'))
    condition_path=root/'conditions'/f'{condition_id}.json'
    check(label+'_unchanged_condition_hash',sha(condition_path)==hashes['conditions/'+condition_id+'.json'],None)
    condition=json.loads(condition_path.read_text(encoding='utf-8'))
    expected=normalize_condition(copy.deepcopy(condition))
    ctx={'participant_id':'QA_TASK0028_EARLY_TOR','session_id':run_id,'trial_number':index+1,'condition_id':condition_id}
    result=binding.control('prepare_trial',copy.deepcopy(scenario),copy.deepcopy(condition),runtime_mode='PARTICIPANT',warning_execution_mode='PREPARED')
    check(label+'_diagnostic_prepare',result[0] is True and not result[1],result)
    selected=binding.read('warning_preparation_sources')
    check(label+'_selected_condition_exact',selected['condition']==expected,selected['condition'])
    check(label+'_selected_diagnostic_exact',selected['scenario']==normalize_scenario(copy.deepcopy(scenario)),selected['scenario'])
    binding.control('prepare_warning',ctx)
    prep_start=time.monotonic()
    for _ in range(300):
        prep=binding.read('preparation_status')
        if prep.get('status')=='PREPARED':break
        if time.monotonic()-prep_start>=30:raise AssertionError(label+'_preparation30s')
        await app.next_update_async();binding.update_guard()
    check(label+'_frozen_warning_prepared',prep.get('status')=='PREPARED',prep)
    initial=source_capture(label+'_prepared')
    emit(label+'_preparation',{'context':ctx,'preparation':prep,'selected':selected,'source':initial,'world':world(False)})

    # These public APIs are only used after actual enabled-version admission.
    import omni.ui as ui
    import omni.appwindow
    import omni.kit.renderer.capture
    interface=omni.kit.renderer.capture.acquire_renderer_capture_interface()
    app_window=omni.appwindow.get_default_app_window()
    check(label+'_existing_main_window',app_window is not None,None)
    def window_read():
        handle=ui.Workspace.get_window('LLM-PDA Participant Warning')
        if handle is None:return {'found':False,'visible':None,'title':None}
        value={'found':True,'visible':handle.visible,'title':handle.title}
        handle=None
        return value
    captures=[]
    def request_capture(phase,trial,window):
        path=out/(label+'_'+phase+'_KitUI.png')
        if path.exists():raise AssertionError('Capture path already exists: '+str(path))
        record={'phase':phase,'path':str(path),'request_utc':utc(),'request_monotonic':time.monotonic(),'trial_time_s':trial['time_s'],'window':window,'method':'public capture_next_frame_swapchain(existing main app window)','status':'PENDING'}
        captures.append(record)  # retain attempted request before public call
        interface.capture_next_frame_swapchain(str(path),app_window)
        return record
    def poll_captures():
        for record in captures:
            if record['status']!='PENDING':continue
            path=Path(record['path'])
            if path.is_file() and path.stat().st_size>=20:
                with path.open('rb') as stream:
                    signature=stream.read(8);stream.seek(-12,2);tail=stream.read(12)
                if signature==b'\x89PNG\r\n\x1a\n' and tail[4:8]==b'IEND':
                    record.update(status='COLLECTED_PENDING_PIXEL_REVIEW',completed_utc=utc(),completed_monotonic=time.monotonic(),bytes=path.stat().st_size)
    visual=expected['warning']['enabled'] and expected['warning']['message']['enabled'] and expected['warning']['modalities']['visual_text']['enabled']
    baseline_window=window_read()
    check(label+'_warning_hidden_before',baseline_window['found'] and baseline_window['visible'] is False,baseline_window)
    if visual:
        before=request_capture('BEFORE',binding.read('trial_status'),baseline_window)
        start=time.monotonic()
        for _ in range(300):
            await app.next_update_async();binding.update_guard();poll_captures()
            check(label+'_paused_before_capture',not timeline.is_playing() and binding.read('trial_status')['time_s']==0,None)
            if before['status']!='PENDING':break
            if time.monotonic()-start>=8:break
        check(label+'_before_capture_completed',before['status']!='PENDING',before)
    if boundary is not None:boundary(label+'_prepared')
    # Drain heavy boundary collection/capture work on ordinary paused updates.
    for _ in range(2):
        await app.next_update_async();binding.update_guard()
        check(label+'_paused_zero_drain',not timeline.is_playing() and binding.read('trial_status')['time_s']==0,None)
    binding.control('run',ctx)
    started=time.monotonic();previous=None;samples=[];auto=None;tor=None;post=None;during=None;after=None
    for updates in range(3000):
        await app.next_update_async();binding.update_guard()
        trial=binding.read('trial_status');now=time.monotonic();sim=trial['time_s'];window=window_read()
        if previous is not None and sim<previous:check(label+'_monotonic_time',False,{'previous':previous,'actual':sim})
        previous=sim
        if len(samples)>=3000:raise AssertionError(label+'_sample_cap3000')
        samples.append({'utc':utc(),'monotonic':now,'time_s':sim,'state':trial['state'],'automation_active':trial['automation_active'],'authority_source':trial['ego_authority_source'],'authority_epoch':trial['ego_authority_epoch'],'events_fired':list(trial['events_fired']),'hmi':copy.deepcopy(trial['hmi']),'window':window})
        if auto is None and sim<3 and trial['automation_active'] is True:
            auto=copy.deepcopy(trial)
            if boundary is not None:boundary(label+'_AUTO_before_TOR')
        if tor is None and 'diagnostic_early_tor' in trial['events_fired']:
            tor=copy.deepcopy(trial)
            if visual and window['visible'] is True and trial['hmi']['last_warning'] is not None:during=request_capture('DURING',trial,window)
            if boundary is not None:boundary(label+'_first_actual_TOR')
        if tor is not None and trial['state']=='MANUAL_DRIVING':post=copy.deepcopy(trial)
        if visual and during is not None and after is None and window['visible'] is False:
            after=request_capture('AFTER',trial,window)
        if not visual and window['visible'] is not False:check(label+'_disabled_visual_window_hidden',False,window)
        poll_captures()
        if trial['state']=='COMPLETE':break
        if sim>=20 or now-started>=120:break
    final=binding.read('trial_status')
    # Preserve actual samples before raising any acceptance assertion.
    emit(label+'_actual_TOR_observations',{'AUTO':auto,'TOR':tor,'MANUAL':post,'final':final,'samples':samples,'captures':captures,'scheduled_TOR_s':3,'clock_note':'Actual sampled/app/logged simulation time and UTC are distinct; no exact wall onset or heard-audio claim.'})
    check(label+'_AUTO_observed_before_TOR',auto is not None,auto)
    check(label+'_actual_TOR_releases_automation',tor is not None and tor['automation_active'] is False and tor['ego_authority_source']!=auto['ego_authority_source'],tor)
    check(label+'_manual_state_after_TOR',post is not None and post['automation_active'] is False,post)
    check(label+'_ordinary_scheduled_end',final['state']=='COMPLETE' and set(final['events_fired'])=={'diagnostic_early_tor','diagnostic_end'},final)
    warning=final['hmi']['last_warning'];channels=[name for name in ('visual_text','auditory_tone','tactile') if expected['warning']['enabled'] and expected['warning']['modalities'][name]['enabled'] and (name!='visual_text' or expected['warning']['message']['enabled'])]
    check(label+'_one_actual_HMI_execution',final['hmi']['history_count']==1 and warning is not None,final['hmi'])
    check(label+'_actual_Condition_plan_identity',warning['condition_id']==condition_id and warning['warning_plan']['condition_id']==condition_id,warning)
    check(label+'_unchanged_plan',warning['warning_plan']['modalities']==expected['warning']['modalities'] and warning['warning_plan']['message']==expected['warning']['message'] and warning['warning_plan']['enabled'] is expected['warning']['enabled'],warning['warning_plan'])
    check(label+'_actual_backend_modalities',warning['modalities']==channels and set(warning['backend_status'])==set(channels) and all(value is True for value in warning['backend_status'].values()),warning)
    check(label+'_actual_presentation',warning['presented'] is bool(channels) and warning['message_text_rendered'] is visual,warning)
    check(label+'_window_cleared_at_end',window_read()['visible'] is False,window_read())
    if visual:
        check(label+'_during_and_after_requests',during is not None and after is not None,captures)
        start=time.monotonic()
        for _ in range(300):
            poll_captures()
            if all(c['status']!='PENDING' for c in captures):break
            if time.monotonic()-start>=8:break
            await app.next_update_async();binding.update_guard()
        check(label+'_all_UI_files_completed',all(c['status']!='PENDING' for c in captures),captures)
    for capture in captures:capture['sha256']=sha(capture['path'])
    emit(label+'_capture_receipts',captures)
    finished=source_capture(label+'_finished_before_reset')
    emit(label+'_finished_source_world',{'source':finished,'world':world(False)})
    logger=final['logger'];check(label+'_logger_finalized',logger['active'] is False,logger)
    logs={}
    for key in ('last_saved_events','last_saved_csv'):
        path=Path(logger[key]).resolve();check(label+'_owned_'+key,path.is_relative_to(binding.session.resolve()) and path.is_file(),str(path));logs[key]={'path':str(path),'sha256':sha(path)}
    event_log=json.loads(Path(logs['last_saved_events']['path']).read_text(encoding='utf-8'))
    events=event_log['events'];scheduled=[x for x in events if x['event_type']=='scheduler_event'];plans=[x for x in events if x['event_type']=='warning_plan'];takeovers=[x for x in events if x['event_type']=='takeover_request_issued']
    check(label+'_one_scheduled_TOR_end',len(scheduled)==2 and [(x['details']['event_id'],x['trial_time_s']) for x in scheduled]==[('diagnostic_early_tor',3.0),('diagnostic_end',11.0)],scheduled)
    check(label+'_one_logged_takeover',len(takeovers)==1 and takeovers[0]['trial_time_s']==3.0,takeovers)
    check(label+'_one_logged_frozen_HMI',len(plans)==1 and plans[0]['trial_time_s']==3.0 and plans[0]['details']['hmi_execution']==warning and plans[0]['details']['warning_plan']==warning['warning_plan'] and bool(plans[0]['details']['preparation']),plans)
    execution=plans[0]['details']['execution']
    check(label+'_actual_frozen_plan_seal',execution['input_digest_matches_seal'] is True and execution['returned_plan_matches_input'] is True and execution['execution_outcome']==('execution_complete' if channels else 'not_applicable'),execution)
    emit(label+'_actual_logs',{'paths':logs,'scheduled':scheduled,'takeover':takeovers,'warning_execution':plans,'authority_events':[x for x in events if x['event_type']=='authority_transition']})
    binding.control('reset_trial');await app.next_update_async();binding.update_guard()
    reset=binding.read('trial_status')
    check(label+'_reset_clears_all',reset['time_s']==0 and not reset['events_fired'] and reset['hmi']['history_count']==0 and reset['logger']['active'] is False and window_read()['visible'] is False,reset)
    emit(label+'_reset',{'trial':reset,'source':source_capture(label+'_after_reset'),'world':world(False),'window':window_read()})
    interface=None;app_window=None
    return {'case':label,'condition_id':condition_id,'completed':True,'status':'COLLECTED_PENDING_PIXELS_SOURCE_LOG_PROCESS_REVIEW','last_simulation_time':previous,'HMI_execution':'OBSERVED_NATIVE_BACKEND','logs':logs,'captures':captures,'scheduled_TOR_s':3.0,'actual_first_TOR_sample_s':tor['time_s']}
