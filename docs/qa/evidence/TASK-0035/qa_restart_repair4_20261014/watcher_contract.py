"""QA-only finite observer. No mutation of product/private runtime files."""
import json, math, re
BOOLEANS={'stage_ready','service_ready','gateway_ready','media_ready','connected','failed','timeline_playing'}
STATES={'EMPTY','LOADED','VALIDATED','PREFLIGHTED','RESOLVED','ARMED','RUNNING','FINALIZED','ABORTED','FAULTED','UNKNOWN'}
def status_observation(value,run_id,pid,now):
    if type(value) is not dict:return {'valid':False,'reason':'schema'}
    if set(value)!={'run_id','pid','observed_at','service_state',*BOOLEANS}:return {'valid':False,'reason':'schema'}
    if value['run_id']!=run_id or type(value['pid']) is not int or value['pid']!=pid:return {'valid':False,'reason':'identity'}
    if any(type(value[k]) is not bool for k in BOOLEANS) or value['service_state'] not in STATES:return {'valid':False,'reason':'schema'}
    stamp=value['observed_at']
    if type(stamp) not in (int,float) or not math.isfinite(stamp):return {'valid':False,'reason':'timestamp'}
    age=now-stamp
    return {'valid':0<=age<=5,'reason':'accepted' if 0<=age<=5 else 'age','age_seconds':age,'observed_at':stamp,'service_state':value['service_state'],**{k:value[k] for k in sorted(BOOLEANS)}}
def finite_diagnostic(value):
    assert type(value) is dict and not set(value)-{'run_id','pid','failed','phase','samples'}
    assert re.fullmatch('[a-f0-9]{32}',value['run_id']) and type(value['pid']) is int and type(value['failed']) is bool
    assert re.fullmatch('[a-z_]{1,64}',value['phase'])
    samples=value.get('samples',[]);assert type(samples) is list and len(samples)<=32
    def facts(v):
        if type(v) is dict:
            assert len(v)<=32 and all(re.fullmatch('[a-z_]{1,64}',k) for k in v)
            return {k:facts(x) for k,x in v.items()}
        if type(v) is bool or v is None:return v
        if type(v) is int:assert -1<=v<=1000000;return v
        assert v in ('ValueError','TimeoutError','RuntimeError','CancelledError','Other','active','free','quarantined','unknown','orphaned','unavailable','stopped','stopping','ready','running','idle','STOPPED','STARTED','NONE','None','set','restore','bool','int','float','str','missing')
        return v
    clean=[]
    for s in samples:
        assert set(s)=={'phase','facts'} and re.fullmatch('[a-z_]{1,64}',s['phase'])
        clean.append({'phase':s['phase'],'facts':facts(s['facts'])})
    return {**{k:value[k] for k in ('run_id','pid','failed','phase')},'samples':clean}
def qualify():
    base=dict(run_id='a'*32,pid=123,observed_at=100,service_state='EMPTY',**{k:False for k in BOOLEANS})
    checks=[]
    for name,delta,run,pid,now,reason in [('happy',{},'a'*32,123,102,'accepted'),('stale',{},'a'*32,123,106,'age'),('future',{},'a'*32,123,99,'age'),('identity',{},'b'*32,123,102,'identity'),('pid',{},'a'*32,124,102,'identity'),('wrong_bool',{'failed':1},'a'*32,123,102,'schema'),('extra_secret',{'grant':'S'*43},'a'*32,123,102,'schema'),('bad_time',{'observed_at':float('nan')},'a'*32,123,102,'timestamp')]:
        observed=status_observation({**base,**delta},run,pid,now);assert observed['reason']==reason
        assert 'S'*43 not in json.dumps(observed);checks.append({'case':name,'passed':True})
    valid=dict(run_id='a'*32,pid=123,failed=False,phase='render_complete',samples=[dict(phase='render_task_started',facts={'attempt':1,'before':{'owned_stage':True}})])
    assert finite_diagnostic(valid)==valid
    for bad in ({**valid,'grant':'S'*43},{**valid,'samples':[dict(phase='render_complete',facts={'grant':'S'*43})]}):
        try:finite_diagnostic(bad)
        except AssertionError:pass
        else:raise AssertionError('diagnostic redaction failed')
    return {'passed':True,'status_cases':checks,'diagnostic_happy_and_secret_negatives':True,'observer_mutates_runtime':False}
if __name__=='__main__':
    from pathlib import Path
    Path(__file__).with_name('watcher_qualification.json').write_text(json.dumps(qualify(),indent=2)+'\n',encoding='utf8')
    print('Watcher actual serializer happy/identity/schema/age/timestamp/redaction negatives PASS')


def post_ready_sample(sample,ready_at):
    status=sample.get('status',{})
    return bool(sample.get('at',0)>=ready_at and status.get('observed_at',0)>=ready_at and status.get('valid'))
