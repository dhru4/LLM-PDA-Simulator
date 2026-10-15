"""Independent source-faithful disposable concurrent snapshot qualification."""
import importlib.util,json,os,sys,threading,time
from pathlib import Path
ROOT=Path.cwd();OUT=Path(__file__).resolve().parent;sys.path.insert(0,str(ROOT/'tools'))
import xr_demo_runtime as runtime
spec=importlib.util.spec_from_file_location('candidate_bootstrap',ROOT/'tools/xr_demo_kit_bootstrap.py');bootstrap=importlib.util.module_from_spec(spec);spec.loader.exec_module(bootstrap)
d=OUT/('concurrency_fixture_'+str(time.time_ns()));d.mkdir();status=d/'status.json';rid='a'*32;pid=os.getpid()
facts=bootstrap.empty_facts(rid);facts.update(stage_ready=True,service_ready=True,gateway_ready=True,media_ready=True,service_state='EMPTY')
bootstrap.publish(d,facts)
stats={'reads':0,'writes':0,'reacquired_reads':0,'max_attempts':0,'max_acquisition_ms':0,'invalid':[],'writer_errors':[]};lock=threading.Lock();done=threading.Event()
def writer():
    until=time.perf_counter()+5
    while time.perf_counter()<until:
        try:bootstrap.publish(d,{**facts,'observed_at':time.time()});stats['writes']+=1
        except Exception as exc:stats['writer_errors'].append({'type':type(exc).__name__,'winerror':getattr(exc,'winerror',None)});break
        time.sleep(.001)
    done.set()
def reader():
    while not done.is_set():
        trace={};value=runtime.read_status(status,rid,pid,diagnostic=trace);finite=runtime.finite_status_diagnostic(trace)
        with lock:
            if value is None:stats['invalid'].append(finite)
            else:stats['reads']+=1
            stats['reacquired_reads']+=int(trace.get('status_attempts',1)>1)
            stats['max_attempts']=max(stats['max_attempts'],trace.get('status_attempts',0));stats['max_acquisition_ms']=max(stats['max_acquisition_ms'],trace.get('status_acquisition_ms',0))
threads=[threading.Thread(target=reader) for _ in range(2)];began=time.perf_counter()
for t in threads:t.start()
w=threading.Thread(target=writer);w.start();w.join(timeout=9);done.set()
for t in threads:t.join(timeout=3)
stats.update(seconds=time.perf_counter()-began,actual_original_publisher=True,actual_candidate_status_reader=True,held_healthy_cache=False,read_threads=2,native_launches=0)
stats['passed']=stats['reads']>100 and stats['writes']>20 and not stats['invalid'] and not stats['writer_errors'] and not any(t.is_alive() for t in threads+[w])
(OUT/'concurrency_qualification.json').write_text(json.dumps(stats,indent=2)+'\n',encoding='utf8');print(json.dumps(stats));assert stats['passed']
