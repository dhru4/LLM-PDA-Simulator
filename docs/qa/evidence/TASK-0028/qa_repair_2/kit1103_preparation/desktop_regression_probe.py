"""Unexecuted preparation. Borrow an admitted sole live StudyService; never create one.

Kit/runtime identity, owner binding, numeric references and logging subtree need
Root-reviewed phaseB authority. No module-load native import or scheduled task.
"""
import asyncio,copy,hashlib,json,time,traceback
from pathlib import Path

SCENARIOS=('ego_automation_test','perception_ttc_test','example_lead_vehicle',
           'm5_event_demo','m5_event_demo_v2','m6_logging_demo','m7_hmi_demo','m8_condition_demo')
CONDITIONS=('fixed_visual_only','fixed_audio_only','fixed_visual_audio','no_warning_control')
CASES=tuple((s,'fixed_visual_only') for s in SCENARIOS)+tuple(('m8_condition_demo',c) for c in CONDITIONS[1:])
PARTICIPANT='QA_TASK0028_MIGRATION'

class RequiredEvidenceUnavailable(RuntimeError):pass

def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def load_exact(root,relative,expected):
    path=(root/relative).resolve()
    if not isinstance(expected,str) or len(expected)!=64 or sha(path)!=expected:
        raise RequiredEvidenceUnavailable('Missing/mismatched independently approved input hash: '+relative)
    return json.loads(path.read_text(encoding='utf-8'))

def plain(value):
    if value is None or type(value) in (str,bool,int,float):return value
    if isinstance(value,dict):return {str(k):plain(v) for k,v in value.items()}
    if isinstance(value,(tuple,list)):return [plain(v) for v in value]
    if hasattr(value,'to_dict'):return plain(value.to_dict())
    raise TypeError('Non-detached evidence type: '+type(value).__name__)

class Evidence:
    def __init__(self,path,writer):self.path=path;self.writer=writer;self.data={'status':'RUNNING','checks':[],'samples':[],'cleanup':[]}
    def flush(self):self.writer(self.path,self.data)
    def check(self,name,passed,observed,provenance):
        self.data['checks'].append({'name':name,'passed':bool(passed),'observed':plain(observed),'provenance':provenance})
        if not passed:self.data['status']='FAIL'
        self.flush()
        if not passed:raise AssertionError(name)
    def cleanup(self,name,action,predicate=lambda value:True):
        try:
            value=action();passed=predicate(value)
            self.data['cleanup'].append({'name':name,'status':'PASS' if passed else 'FAIL','observed':plain(value)})
            if not passed:self.data['status']='FAIL'
        except Exception as exc:
            self.data['status']='FAIL';self.data['cleanup'].append({'name':name,'status':'ERROR','type':type(exc).__name__,'message':str(exc),'traceback':traceback.format_exc()})

def assert_admission(service,admission):
    # A receipt alone does not retrieve/construct a service or prove live uniqueness.
    # The independently reviewed binding helper supplies actual owner observations.
    required=('fresh_gate_verified','phaseB_runtime_identity_verified','sole_live_service_verified',
              'normal_desktop_owner_binding_verified','no_legacy_controller_verified','logging_subtree_approved')
    if service is None or any(admission.get(k) is not True for k in required):
        raise RequiredEvidenceUnavailable('Owner/runtime/logging admission is not proved; no fallback construction')
    for name in ('prepare_trial','prepare_warning','run','reset_trial','abort_trial','trial_status','preparation_status','shutdown'):
        if not callable(getattr(service,name,None)):raise RequiredEvidenceUnavailable('Public service method unavailable: '+name)

def detached_status(service):return plain(service.trial_status())

async def run_case(service,case,admission,receipt,root,out,app,timeline,world_reader,source_reader,writer,numeric_evaluator):
    """Preparation-only callable; binding/launch entry intentionally absent pending approval.

    world_reader and source_reader must be reviewed read-only Kit/USD APIs.
    numeric_evaluator accepts frozen existing reference provenance, never default
    tolerance constants. No controller internals, pose writes or direct TOR calls.
    """
    assert_admission(service,admission)
    scenario_id,condition_id=case
    if case not in CASES:raise RequiredEvidenceUnavailable('Case outside proposed immutable matrix')
    key=scenario_id+'__'+condition_id
    evidence=Evidence(out/(key+'.json'),writer)
    policy=receipt['cases'][key]
    # Proposed finite collection limits are scheduling bounds, not scientific thresholds;
    # Root must approve the exact receipt before a run can use them.
    if policy.get('collection_bounds_approved') is not True:
        raise RequiredEvidenceUnavailable('Case observation bounds pending Root freeze')
    references=policy.get('numeric_reference_provenance')
    if not references:raise RequiredEvidenceUnavailable('Scientific reference/tolerance provenance unresolved')
    scenario=load_exact(root,'scenarios/'+scenario_id+'.json',receipt['input_hashes']['scenarios/'+scenario_id+'.json'])
    condition=load_exact(root,'conditions/'+condition_id+'.json',receipt['input_hashes']['conditions/'+condition_id+'.json'])
    context={'participant_id':PARTICIPANT,'session_id':receipt['run_id'],'trial_number':policy['trial_number'],'condition_id':condition_id}
    logroot=Path(service.configured_output_location()).resolve()
    if str(logroot)!=receipt['approved_configured_log_root']:
        raise RequiredEvidenceUnavailable('Unexpected configured logger root; no module/global path patch')
    session=logroot/PARTICIPANT/receipt['run_id']
    if not receipt.get('fresh_qa_session_reserved_by_runner'):
        raise RequiredEvidenceUnavailable('Fresh developer session has not been checked for collision')
    evidence.data.update(case=case,context=context,input_hashes=copy.deepcopy(receipt['input_hashes']))
    initial_source=source_reader('before_prepare');evidence.data['source_before']=initial_source
    initial_disk={p:sha(root/p) for p in receipt['protected_disk_paths']}
    try:
        prepared=service.prepare_trial(copy.deepcopy(scenario),copy.deepcopy(condition),runtime_mode='PARTICIPANT',warning_execution_mode='PREPARED')
        evidence.check('exact_saved_trial_prepared',prepared[0] is True and not prepared[1],prepared,'StudyService.prepare_trial public compatibility; immutable saved raw definitions')
        evidence.check('prepared_timeline_paused',timeline.is_playing() is False,timeline.is_playing(),'Existing idle preparation contract')
        ready=service.prepare_warning(context)
        preparation=service.preparation_status()
        evidence.check('warning_prepared',preparation.get('status')=='PREPARED',preparation,'Existing fixed/prepared contract; no direct provider fallback')
        before=detached_status(service);world_initial=world_reader()
        service.run(context)
        evidence.check('authoritative_run_state',service.status().to_dict()['state']=='RUNNING',service.status(),'PlatformRuntime compatibility_start public RuntimeStatus.to_dict')
        started=time.monotonic();previous_sim=None;frames=0;tor_seen=False;last_events=None;last_state=None
        while frames<policy['maximum_updates'] and time.monotonic()-started<policy['wall_seconds']:
            await app.next_update_async();frames+=1
            status=detached_status(service);sim=status['time_s']
            if previous_sim is not None and sim<previous_sim:
                evidence.check('simulation_time_monotonic',False,{'previous':previous_sim,'now':sim,'update':frames},'Existing ScenarioManager simulation_time; no wall-time substitution')
            previous_sim=sim
            if frames%policy['sample_every_updates']==0 or status['events_fired']!=last_events or status['state']!=last_state:
                if len(evidence.data['samples'])>=policy['maximum_samples']:
                    raise RequiredEvidenceUnavailable('Approved detached sample cap reached; no dropped-sample PASS')
                evidence.data['samples'].append({'update':frames,'wall_elapsed':time.monotonic()-started,'status':status,'world':world_reader(),'source':source_reader('running_'+str(frames))})
                evidence.flush()
            last_events=status['events_fired'];last_state=status['state']
            if 'tor' in status['events_fired']:
                tor_seen=True
                evidence.check('tor_releases_automation',status['automation_active'] is False,status,'Saved tor action release_automation=True; actual trial status')
            if status['state']=='COMPLETE':break
            if sim>=policy['simulation_seconds']:break
        actual=detached_status(service)
        evidence.check('simulation_time_monotonic',True,{'updates_checked':frames,'last_simulation_time':previous_sim},'Each actual update compared before replacing previous_sim; no callback/time fabrication')
        enabled={x['id'] for x in scenario.get('events',[]) if x.get('enabled') is True}
        if enabled:
            evidence.check('saved_events_executed',enabled.issubset(set(actual['events_fired'])),actual,'Exact saved enabled event IDs; no shortened triggers or direct trigger_tor')
            if any(x['action']['type']=='end_trial' for x in scenario['events'] if x.get('enabled') is True):
                evidence.check('saved_trial_completed',actual['state']=='COMPLETE',actual,'Saved enabled end_trial action')
        hmi=actual['hmi']
        if tor_seen:
            expected_count=1 if condition['warning']['enabled'] is True else 0
            evidence.check('one_or_no_selected_warning',hmi['history_count']==expected_count,hmi,'Exact saved condition warning enabled/no-warning semantics')
            if expected_count:
                evidence.check('exact_fixed_warning_text',hmi['last_warning']['warning_plan']['message']['text']==condition['warning']['message']['text'],hmi,'Condition→WarningPlan→HMI preserved fixed message')
        numeric=numeric_evaluator(evidence.data['samples'],scenario,references)
        evidence.check('approved_scientific_numeric_regression',numeric['passed'] is True,numeric,references)
        service.reset_trial()
        reset=detached_status(service)
        evidence.check('reset_clock_and_hmi',reset['time_s']==0.0 and reset['hmi']['history_count']==0,reset,'Existing reset_all public reset contract')
        evidence.data['world_after_reset']=world_reader()
        # Reset physics comparison belongs to approved numeric reference, not an
        # invented exact float or new tolerance disguised as runtime acceptance.
        reset_result=numeric_evaluator({'initial':world_initial,'reset':evidence.data['world_after_reset']},scenario,policy['reset_reference_provenance'])
        evidence.check('approved_reset_equivalence',reset_result['passed'] is True,reset_result,policy['reset_reference_provenance'])
        logger=reset['logger'];evidence.data['logger_final']=logger
        evidence.check('logger_inactive_after_reset',logger['active'] is False,logger,'Existing reset finalizes actual trial')
        for name in ('last_saved_events','last_saved_csv'):
            value=logger[name]
            path=Path(value).resolve() if value else None
            evidence.check('owned_log_'+name,path is not None and path.is_relative_to(session) and path.is_file(),value,'Public logger.status path in fresh QA-only session subtree')
            evidence.data.setdefault('log_hashes',{})[str(path)]=sha(path)
        evidence.data['status']='PASS_CASE_PENDING_FULL_MATRIX'
    except Exception as exc:
        evidence.data['status']='FAIL';evidence.data['failure']={'type':type(exc).__name__,'message':str(exc),'traceback':traceback.format_exc()}
        raise
    finally:
        # Failure-preserving independent collection; does not replace actual
        # normal extension shutdown/callback proof, owned-process checks or ISO guard.
        evidence.cleanup('ordinary_abort',service.abort_trial)
        evidence.cleanup('public_trial_status_after_abort',lambda:detached_status(service))
        evidence.cleanup('source_after_case',lambda:source_reader('after_case'))
        evidence.cleanup('protected_disk_after',lambda:{p:{'before':s,'after':sha(root/p),'match':sha(root/p)==s} for p,s in initial_disk.items()},lambda values:all(v['match'] for v in values.values()))
        evidence.flush()
    return evidence.data

async def run_suite(*args,**kwargs):
    raise RequiredEvidenceUnavailable('PREPARATION ONLY: exact live-owner binding, runtime receipt, numeric references and remaining config/provider/lifecycle fixtures await Root review')

def prepare_config_observation(api,source,expected_sha256,condition_dir,out):
    """Unexecuted public config fixture core; no native UI parity claim."""
    if sha(source)!=expected_sha256:raise RequiredEvidenceUnavailable('Config fixture authority mismatch')
    if out.exists():raise RequiredEvidenceUnavailable('Refuse overwrite of any configuration output')
    loaded=api.load_configuration(source,condition_dir=condition_dir)
    canonical=api.canonical_json(loaded,condition_dir=condition_dir)
    scenario=api.materialize_scenario(loaded,condition_dir=condition_dir)
    condition=api.materialize_condition(loaded,condition_dir=condition_dir)
    # Save-As public API signature/semantics must be rechecked against the frozen
    # source before use; stage/world is not touched by pure materialization.
    return {'source_sha256':expected_sha256,'canonical_sha256':hashlib.sha256(canonical.encode()).hexdigest(),
            'scenario':scenario,'condition':condition,'ui_draft_apply_parity':'NOT_EXECUTED',
            'save_as_nonoverwrite':'NOT_EXECUTED pending exact API-reviewed fixture output authority'}
