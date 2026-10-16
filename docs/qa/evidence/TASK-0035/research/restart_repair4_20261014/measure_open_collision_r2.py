"""Tagged read/write qualification; no product change or live/native data."""
import importlib.util,json,os
from pathlib import Path
import sys,threading,time,traceback
ROOT=Path(__file__).resolve().parents[6];assert not os.environ.get('LLMPDA_XR_DEMO_RUN')
sys.path.insert(0,str(ROOT));from tools import xr_demo_runtime as runtime
spec=importlib.util.spec_from_file_location('original_bootstrap_gap_probe_r2',ROOT/'tools/xr_demo_kit_bootstrap.py')
bootstrap=importlib.util.module_from_spec(spec);spec.loader.exec_module(bootstrap)
OUT=Path(__file__).resolve().parent;scratch=OUT/('synthetic-gap-r2-'+str(time.time_ns()));scratch.mkdir()
facts=bootstrap.empty_facts('f'*32);bootstrap.publish(scratch,facts)
done=threading.Event();stats=dict(reads=0,writes=0,reader_errors={},reader_examples=[],writer_errors=[],bursts=[])
def finite(error):
    return dict(exception_class=type(error).__name__,winerror=getattr(error,'winerror',None),
                frames=[dict(function=frame.name,line=frame.lineno)for frame in traceback.extract_tb(error.__traceback__)[-4:]])
def reader():
    began=None;codes=set();deadline=time.monotonic()+12
    while time.monotonic()<deadline and not done.is_set():
        try:
            value=runtime.read_live_json(scratch/'status.json');stats['reads']+=1
            assert value['run_id']=='f'*32
            if began is not None:
                stats['bursts'].append(dict(milliseconds=(time.perf_counter()-began)*1000,codes=sorted(codes)));began=None;codes=set()
        except Exception as error:
            code=getattr(error,'winerror',None);key=type(error).__name__+':'+str(code)
            stats['reader_errors'][key]=stats['reader_errors'].get(key,0)+1
            if not any(item['winerror']==code for item in stats['reader_examples']):stats['reader_examples'].append(finite(error))
            if isinstance(error,OSError)and code in{2,32}:
                if began is None:began=time.perf_counter()
                codes.add(code)
            else:done.set()
def writer():
    deadline=time.monotonic()+10
    for _ in range(3000):
        if time.monotonic()>deadline or done.is_set():break
        try:bootstrap.publish(scratch,dict(facts,observed_at=time.time()));stats['writes']+=1
        except Exception as error:stats['writer_errors'].append(finite(error));break
    time.sleep(.02);done.set()
threads=[threading.Thread(target=reader),threading.Thread(target=writer)];start=time.monotonic()
for thread in threads:thread.start()
for thread in threads:thread.join(15)
assert not any(thread.is_alive()for thread in threads)
bursts=stats.pop('bursts');durations=sorted(row['milliseconds']for row in bursts)
stats.update(seconds=time.monotonic()-start,completed_bursts=len(bursts),max_gap_ms=max(durations,default=0),
    p99_gap_ms=durations[min(len(durations)-1,int(len(durations)*.99))]if durations else None,first_10_bursts=bursts[:10],
    original_functions_only=True,research_continuation_after_errors_not_product_retry=True)
(OUT/'measure_open_collision_r2.json').write_text(json.dumps(stats,indent=2)+'\n',encoding='utf8');print(json.dumps(stats))
