"""Bounded original-function Windows concurrency, synthetic research files only."""
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import sys
import threading
import time

ROOT=Path(__file__).resolve().parents[6]
assert not os.environ.get('LLMPDA_XR_DEMO_RUN')
sys.path.insert(0,str(ROOT))
from tools import xr_demo_runtime as runtime
spec=importlib.util.spec_from_file_location('original_bootstrap_research4',ROOT/'tools/xr_demo_kit_bootstrap.py')
bootstrap=importlib.util.module_from_spec(spec);spec.loader.exec_module(bootstrap)
OUT=Path(__file__).resolve().parent
scratch=OUT/('synthetic-concurrency-'+str(time.time_ns()));scratch.mkdir()
RUN='d'*32
PID=os.getpid()
initial=bootstrap.empty_facts(RUN)
initial.update(stage_ready=True,service_ready=True,gateway_ready=True,media_ready=True,connected=True,service_state='EMPTY')
bootstrap.publish(scratch,initial)
stop=threading.Event();result=dict(duration_limit_seconds=20,reads=0,writes=0,invalid=[],writer_errors=[],source_sha256={})
for name in ('xr_demo_runtime.py','xr_demo_kit_bootstrap.py'):
    result['source_sha256'][name]=hashlib.sha256((ROOT/'tools'/name).read_bytes()).hexdigest()
local=threading.local()

def trace(frame,event,arg):
    if frame.f_code.co_filename!=runtime.__file__ or frame.f_code.co_name not in {'read_status','read_live_json','open_live_snapshot'}:
        return trace
    if event=='exception':
        kind,value,_=arg
        if kind not in {GeneratorExit,StopIteration}:
            local.exceptions.append(dict(function=frame.f_code.co_name,exception_class=kind.__name__,
                winerror=getattr(value,'winerror',None),errno=getattr(value,'errno',None),line=frame.f_lineno))
    if event=='return' and frame.f_code.co_name=='read_status' and arg is None:
        value=frame.f_locals.get('value')
        flags=dict(parsed_dict=type(value)is dict)
        if type(value)is dict:
            fields={'run_id','pid','observed_at','service_state',*runtime.READINESS_BOOLS}
            observed=value.get('observed_at')
            flags.update(fields_match=set(value)==fields,run_match=value.get('run_id')==RUN,
                pid_match=type(value.get('pid'))is int and value['pid']==PID,
                boolean_types=all(type(value.get(key))is bool for key in runtime.READINESS_BOOLS),
                observed_type=type(observed).__name__,
                observed_age=time.time()-observed if type(observed)in(int,float)else None,
                service_state_allowed=value.get('service_state')in{'EMPTY','LOADED','VALIDATED','PREFLIGHTED','RESOLVED','ARMED','RUNNING','FINALIZED','ABORTED','FAULTED','UNKNOWN'})
        local.flags=flags
    return trace

def reader():
    local.exceptions=[];local.flags={}
    sys.settrace(trace)
    until=time.monotonic()+20
    while not stop.is_set() and time.monotonic()<until:
        local.exceptions=[];local.flags={}
        value=runtime.read_status(scratch/'status.json',RUN,PID)
        result['reads']+=1
        if value is None:
            result['invalid'].append(dict(at=time.time(),exceptions=local.exceptions[-8:],validation=local.flags))
            stop.set()
    sys.settrace(None)

def writer():
    until=time.monotonic()+20
    while not stop.is_set() and time.monotonic()<until and result['writes']<50000:
        value=dict(initial,observed_at=time.time())
        try:bootstrap.publish(scratch,value);result['writes']+=1
        except Exception as error:
            result['writer_errors'].append(dict(exception_class=type(error).__name__,winerror=getattr(error,'winerror',None),errno=getattr(error,'errno',None)))
            stop.set()
    stop.set()

began=time.monotonic();threads=[threading.Thread(target=reader),threading.Thread(target=writer)]
for thread in threads:thread.start()
for thread in threads:thread.join(25)
assert not any(thread.is_alive()for thread in threads)
result.update(seconds=time.monotonic()-began,synthetic_data_only=True,no_native_or_private_actions=True)
target=OUT/'concurrent_snapshot_probe.json';target.write_text(json.dumps(result,indent=2)+'\n',encoding='utf8')
print(json.dumps(result))
