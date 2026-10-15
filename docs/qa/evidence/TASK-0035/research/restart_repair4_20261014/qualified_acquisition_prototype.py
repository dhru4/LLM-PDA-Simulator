"""Research-process wrapper ONLY; original publisher/reader validation unchanged."""
import contextlib,importlib.util,json,os
from pathlib import Path
import sys,threading,time,traceback
ROOT=Path(__file__).resolve().parents[6];assert not os.environ.get('LLMPDA_XR_DEMO_RUN')
sys.path.insert(0,str(ROOT));from tools import xr_demo_runtime as runtime
spec=importlib.util.spec_from_file_location('original_bootstrap_prototype4',ROOT/'tools/xr_demo_kit_bootstrap.py')
bootstrap=importlib.util.module_from_spec(spec);spec.loader.exec_module(bootstrap)
OUT=Path(__file__).resolve().parent;scratch=OUT/('synthetic-qualified-'+str(time.time_ns()));scratch.mkdir()
RUN='a'*32;PID=os.getpid();facts=bootstrap.empty_facts(RUN)
facts.update(stage_ready=True,service_ready=True,gateway_ready=True,media_ready=True,connected=True,service_state='EMPTY')
bootstrap.publish(scratch,facts)
original_open=runtime.open_live_snapshot
stats=dict(reads=0,writes=0,invalid=0,writer_errors=[],transient_codes={},acquisitions_with_collision=0,
    exhausted=0,max_attempts_observed=1,max_acquisition_ms=0,budget_ms=25,attempt_limit=8,wait_ms=2)
@contextlib.contextmanager
def qualified_open(path):
    begin=time.monotonic();deadline=begin+.025;attempts=0;last=None
    while True:
        if last is not None and (attempts>=8 or time.monotonic()>=deadline):
            stats['exhausted']+=1;raise last
        attempts+=1;manager=original_open(path)
        try:stream=manager.__enter__()
        except OSError as error:
            frames=traceback.extract_tb(error.__traceback__)
            # Original source raise immediately after CreateFileW; no read/parse retry.
            native_open=frames[-1].name=='open_live_snapshot' and frames[-1].lineno==121
            if error.winerror not in{2,32}or not native_open:raise
            key=str(error.winerror);stats['transient_codes'][key]=stats['transient_codes'].get(key,0)+1
            if last is None:stats['acquisitions_with_collision']+=1
            last=error
            if attempts>=8 or time.monotonic()>=deadline:continue
            time.sleep(min(.002,max(0,deadline-time.monotonic())));continue
        if last is not None and time.monotonic()>deadline:
            manager.__exit__(None,None,None);stats['exhausted']+=1;raise last
        stats['max_attempts_observed']=max(stats['max_attempts_observed'],attempts)
        if last is not None:stats['max_acquisition_ms']=max(stats['max_acquisition_ms'],(time.monotonic()-begin)*1000)
        try:yield stream
        finally:manager.__exit__(None,None,None)
        return
runtime.open_live_snapshot=qualified_open
done=threading.Event()
def reader():
    until=time.monotonic()+9
    while time.monotonic()<until and not done.is_set():
        value=runtime.read_status(scratch/'status.json',RUN,PID);stats['reads']+=1
        if value is None:stats['invalid']+=1;done.set()
def writer():
    until=time.monotonic()+7
    for _ in range(1500):
        if time.monotonic()>until or done.is_set():break
        try:bootstrap.publish(scratch,dict(facts,observed_at=time.time()));stats['writes']+=1
        except Exception as error:
            stats['writer_errors'].append(dict(exception_class=type(error).__name__,winerror=getattr(error,'winerror',None)));break
    time.sleep(.02);done.set()
threads=[threading.Thread(target=reader),threading.Thread(target=writer)];start=time.monotonic()
for thread in threads:thread.start()
for thread in threads:thread.join(12)
assert not any(thread.is_alive()for thread in threads)
runtime.open_live_snapshot=original_open
stats.update(seconds=time.monotonic()-start,original_remaining_functions=True,production_files_changed=False,
    qualification_only_not_native_QA=True)
(OUT/'qualified_acquisition_prototype.json').write_text(json.dumps(stats,indent=2)+'\n',encoding='utf8');print(json.dumps(stats))
