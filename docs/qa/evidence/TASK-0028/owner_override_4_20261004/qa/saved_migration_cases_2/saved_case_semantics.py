"""Only the eleven admitted saved cases plus corrected m7 rawNone retention.

Public facade controls, unchanged app dt/scenario timing, no numerical tolerance,
provider fixture, native setter or manual input. Native imports belong to outer.
"""
import copy,hashlib,json,time
from pathlib import Path

SCENARIOS=('ego_automation_test','perception_ttc_test','example_lead_vehicle',
           'm5_event_demo','m5_event_demo_v2','m6_logging_demo','m7_hmi_demo','m8_condition_demo')
CASES=tuple((s,'fixed_visual_only',False) for s in SCENARIOS)+tuple(
    ('m8_condition_demo',c,False) for c in ('fixed_audio_only','fixed_visual_audio','no_warning_control'))+(
    ('m7_hmi_demo','fixed_visual_only',True),)

def exact(root,relative,hashes):
    data=(root/relative).read_bytes()
    if hashlib.sha256(data).hexdigest()!=hashes[relative]:raise AssertionError('Saved input hash mismatch: '+relative)
    return json.loads(data)

async def run_case(binding,index,root,out,run_id,hashes,app,timeline,emit,check,source_capture,world,normalize_condition,normalize_scenario,boundary=None,desktop_capture=None):
    scenario_id,condition_id,legacy=CASES[index]
    label=str(index+1).zfill(2)+'_'+scenario_id+'_'+condition_id+('_rawNone' if legacy else '')
    scenario=exact(root,'scenarios/'+scenario_id+'.json',hashes)
    condition=exact(root,'conditions/'+condition_id+'.json',hashes)
    expected_condition=normalize_condition(copy.deepcopy(condition))
    ctx={'participant_id':'QA_TASK0028_MIGRATION','session_id':run_id,'trial_number':index+1,'condition_id':condition_id}
    prepared=binding.control('prepare_trial',copy.deepcopy(scenario),copy.deepcopy(condition),runtime_mode='PARTICIPANT',warning_execution_mode='PREPARED')
    check(label+'_saved_prepare',prepared[0] is True and not prepared[1],prepared)
    selected=binding.read('warning_preparation_sources')
    check(label+'_selected_condition_exact',selected['condition']==expected_condition,selected['condition'])
    check(label+'_selected_scenario_exact',selected['scenario']==normalize_scenario(copy.deepcopy(scenario)),selected['scenario'])
    emit(label+'_saved_preparation',{'context':ctx,'result':prepared,'public_sources':selected,'legacy':legacy})
    if legacy:
        # Explicit saved selection immediately precedes rawNone; no inferred DEFAULT.
        again=binding.control('prepare_trial',copy.deepcopy(scenario),None,runtime_mode='PARTICIPANT',warning_execution_mode='PREPARED')
        retained=binding.read('warning_preparation_sources')
        check(label+'_rawNone_retains_selected',again[0] is True and not again[1] and retained['condition']==selected['condition'],retained)
    binding.control('prepare_warning',ctx)
    started=time.monotonic()
    for update in range(300):
        prep=binding.read('preparation_status')
        if prep.get('status')=='PREPARED':break
        if time.monotonic()-started>=30:raise AssertionError(label+'_preparation30s')
        await app.next_update_async();binding.update_guard()
    check(label+'_warning_prepared',prep.get('status')=='PREPARED',prep)
    # All heavy full-source collection finishes before ordinary update drain/run.
    initial=source_capture(label+'_prepared')
    initial_world=world(False)
    emit(label+'_prepared_boundary',{'source':initial,'world':initial_world,'preparation':prep})
    if desktop_capture is not None:await desktop_capture()
    if boundary is not None:boundary('prepared_before_drain')
    for drain_index in range(2):
        await app.next_update_async();binding.update_guard()
        paused=binding.read('trial_status')
        check(label+'_paused_zero_before_run',not timeline.is_playing() and paused['time_s']==0.0,paused['time_s'])
        if boundary is not None:boundary('paused_drain_'+str(drain_index+1))
    if boundary is not None:boundary('before_guarded_control_request_not_method_entry')
    binding.control('run',ctx)
    if boundary is not None:boundary('guarded_control_return')
    check(label+'_public_running',binding.read('status').to_dict()['state']=='running',None)
    started=time.monotonic();previous=None;first=None;samples=[];events=[];hmi_records=[]
    next_sample=started;last_fired=[];completed=False;first_world=None;last_world=None;monotonic_checked=0
    enabled=[e for e in selected['scenario'].get('events',[]) if e.get('enabled',True)]
    eligible={};fire_times={};event_by_id={e['id']:e for e in enabled}
    for updates in range(18000):
        await app.next_update_async();binding.update_guard()
        actual=binding.read('trial_status');sim=actual['time_s'];now=time.monotonic()
        if previous is not None and sim<previous:
            check(label+'_clock_monotonic',False,{'previous':previous,'actual':sim})
        monotonic_checked+=1
        previous=sim
        if first is None:
            first=sim
            if boundary is not None:boundary('first_playing_update')
            # Retain actual first dt; no synthetic time/relative interval substitution.
            emit(label+'_first_app_time',{'time_s':sim,'wall_elapsed':now-started})
        fired=actual['events_fired']
        for event_id in fired:
            if event_id not in fire_times:
                event=event_by_id[event_id];trigger=event['trigger']
                fire_times[event_id]=(float(trigger['value']) if trigger['type']=='time' else
                    fire_times[trigger['event_id']]+float(trigger['value']) if trigger['type']=='after_event' else sim)
        # Exact protected EventScheduler17-43 predicates; enabled is not triggered.
        for event in enabled:
            t=event['trigger'];kind=t['type'];threshold=float(t['value']);value=None
            if kind=='time':value=sim;hit=sim>=threshold
            elif kind=='after_event':
                source_time=fire_times.get(t['event_id']);value=source_time
                hit=source_time is not None and sim>=source_time+threshold
            elif kind in ('front_ttc_below','front_gap_below'):
                value=actual['front_ttc_s' if kind=='front_ttc_below' else 'front_gap_m']
                hit=value is not None and value<=threshold
            else:raise AssertionError('Unsupported saved trigger: '+kind)
            if hit and event['id'] not in eligible:
                eligible[event['id']]={'time_s':sim,'trigger':t,'observed_value':value}
        if fired!=last_fired:
            events.append({'time_s':sim,'prior':last_fired,'fired':fired,'automation_active':actual['automation_active'],'front_ttc_s':actual['front_ttc_s'],'front_gap_m':actual['front_gap_m']})
            last_fired=list(fired)
        if actual['hmi']['last_warning'] is not None and actual['hmi']['last_warning'] not in hmi_records:hmi_records.append(copy.deepcopy(actual['hmi']['last_warning']))
        if timeline.is_playing() and now>=next_sample:
            observed=world(True)
            if first_world is None:first_world=observed
            last_world=observed
            if len(samples)>=2048:raise AssertionError(label+'_sample_cap2048')
            samples.append({'time_s':sim,'wall_elapsed':now-started,'trial':copy.deepcopy(actual),'world':observed})
            next_sample=now+.5
        if actual['state']=='COMPLETE':completed=True;break
        if sim>=120 or now-started>=180:break
    final=binding.read('trial_status')
    check(label+'_clock_monotonic',True,{'every_update_compared':monotonic_checked,'first':first,'last':previous})
    emit(label+'_observed_events_before_assertions',{'final':final,'samples':samples,'event_observations':events,'eligible':eligible,'fire_times':fire_times,'first_world':first_world,'last_world':last_world})
    has_end=any(e['action']['type']=='end_trial' and e['id'] in eligible for e in enabled)
    check(label+'_saved_eligible_events',set(eligible).issubset(set(final['events_fired'])) and set(final['events_fired']).issubset(event_by_id),{'enabled':enabled,'eligible':eligible,'observed':events,'final':final['events_fired']})
    if has_end:check(label+'_saved_end_trial',completed and final['state']=='COMPLETE',final)
    else:
        check(label+'_bounded_no_end_observation',previous is not None and previous>=120,{'simulation':previous,'wall':time.monotonic()-started})
        # Ordinary public finalization, no fabricated scheduled event.
        binding.control('complete_trial',stop_timeline=True,reason='QA exact saved no-end observation boundary')
        await app.next_update_async();binding.update_guard();final=binding.read('trial_status')
    tor=any(e['action']['type']=='tor' and e['id'] in final['events_fired'] for e in enabled)
    hmi_execution=('OBSERVED' if tor else 'NOT_EXECUTED_TRIGGER_NOT_MET' if any(e['action']['type']=='tor' for e in enabled) else 'NOT_APPLICABLE_NO_TOR')
    if not tor:check(label+'_no_unscheduled_HMI',final['hmi']['history_count']==0,{'actual':final['hmi'],'execution':hmi_execution})
    if tor:
        check(label+'_TOR_releases_automation',final['automation_active'] is False,final['automation_active'])
        # HMI192-278 records execution even for disabled plans; it presents no
        # modality then. History is audit count, not number of visible warnings.
        expected_count=1
        check(label+'_selected_HMI_count',final['hmi']['history_count']==expected_count,final['hmi'])
        if expected_count:
            warning=final['hmi']['last_warning'];plan=warning['warning_plan']
            check(label+'_condition_to_HMI_identity',warning['condition_id']==condition_id and plan['condition_id']==condition_id,warning)
            check(label+'_fixed_message_exact',plan['message']['text']==expected_condition['warning']['message']['text'],plan)
            check(label+'_modalities_exact',plan['modalities']==expected_condition['warning']['modalities'],plan)
            check(label+'_plan_enabled_exact',plan['enabled'] is expected_condition['warning']['enabled'],plan['enabled'])
            if expected_condition['warning']['enabled'] is False:
                check(label+'_disabled_no_output',warning['presented'] is False and warning['modalities']==[],warning)
            else:
                configured=expected_condition['warning']['modalities']
                channels=[name for name in ('visual_text','auditory_tone','tactile') if configured.get(name,{}).get('enabled')]
                if not expected_condition['warning']['message']['enabled']:
                    channels=[name for name in channels if name!='visual_text']
                check(label+'_actual_HMI_modalities',warning['modalities']==channels,warning)
                check(label+'_actual_HMI_backend',set(warning['backend_status'])==set(channels) and all(warning['backend_status'][name] is True for name in channels),warning['backend_status'])
                check(label+'_actual_HMI_presented',warning['presented'] is bool(channels),warning)
                check(label+'_actual_visual_text_rendered',warning['message_text_rendered'] is ('visual_text' in channels),warning)
    running_source=source_capture(label+'_finished_before_reset')
    emit(label+'_run_result',{'final':final,'samples':samples,'event_observations':events,'trigger_eligibility':eligible,'HMI_execution':hmi_execution,'HMI_records':hmi_records,'source':running_source,'first_world':first_world,'last_world':last_world,
        'numeric_equivalence':'NOT_ESTABLISHED; exact historical matched-frame PhysX trajectory is unavailable; no tolerance introduced',
        'audio':'Backend request/actual HMI record only, not heard-audio claim'})
    logger=final['logger']
    check(label+'_logger_finalized',logger['active'] is False,logger)
    owned=binding.session.resolve()
    logs={}
    for key in ('last_saved_events','last_saved_csv'):
        path=Path(logger[key]).resolve() if logger.get(key) else None
        check(label+'_'+key+'_owned',path is not None and path.is_relative_to(owned) and path.is_file(),str(path))
        logs[key]={'path':str(path),'sha256':hashlib.sha256(path.read_bytes()).hexdigest()}
    event_log=json.loads(Path(logs['last_saved_events']['path']).read_text(encoding='utf-8'))
    scheduled=[v for v in event_log['events'] if v['event_type']=='scheduler_event']
    by_id={v['details']['event_id']:v for v in scheduled}
    check(label+'_logger_scheduler_one_shot',len(by_id)==len(scheduled) and set(by_id)==set(final['events_fired']),scheduled)
    for event in enabled:
        if event['id'] not in by_id:continue  # No fabricated conditional execution.
        logged=by_id[event['id']];trigger=event['trigger'];kind=trigger['type']
        check(label+'_logged_action_'+event['id'],logged['details']['action_type']==event['action']['type'],logged)
        if kind=='time':
            check(label+'_saved_time_'+event['id'],logged['trial_time_s']==round(float(trigger['value']),4),logged)
        elif kind=='after_event':
            expected=round(by_id[trigger['event_id']]['trial_time_s']+float(trigger['value']),4)
            check(label+'_saved_after_event_'+event['id'],logged['trial_time_s']==expected,logged)
        elif kind in ('front_ttc_below','front_gap_below'):
            hit=next(v for v in events if event['id'] in v['fired'] and event['id'] not in v['prior'])
            field='front_ttc_s' if kind=='front_ttc_below' else 'front_gap_m'
            check(label+'_saved_perception_trigger_'+event['id'],hit[field] is not None and hit[field]<=float(trigger['value']),hit)
    emit(label+'_actual_final_logs',logs)
    binding.control('reset_trial');await app.next_update_async();binding.update_guard()
    reset=binding.read('trial_status')
    check(label+'_reset_transients',reset['time_s']==0.0 and not reset['events_fired'] and reset['hmi']['history_count']==0 and reset['logger']['active'] is False,reset)
    reset_source=source_capture(label+'_after_reset');reset_world=world(False)
    emit(label+'_reset_result',{'trial':reset,'source':reset_source,'world':reset_world,'comparison':'Whole values retained for independent source/normal-writer review; no key-based equivalence or raw source rewriting.'})
    return {'case':label,'status':'COLLECTED_PENDING_SOURCE_LOG_REVIEW','completed':completed,'last_simulation_time':previous,'updates':updates+1,'samples':len(samples),'logs':logs,'trigger_eligibility':eligible,'HMI_execution':hmi_execution}
