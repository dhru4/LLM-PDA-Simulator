"""Measure original ReplaceFileW/read-open conflict, synthetic bounded data only."""
import importlib.util
import json
import os
from pathlib import Path
import sys
import threading
import time

ROOT=Path(__file__).resolve().parents[6];assert not os.environ.get('LLMPDA_XR_DEMO_RUN')
sys.path.insert(0,str(ROOT));from tools import xr_demo_runtime as runtime
spec=importlib.util.spec_from_file_location('original_bootstrap_gap_probe',ROOT/'tools/xr_demo_kit_bootstrap.py')
bootstrap=importlib.util.module_from_spec(spec);spec.loader.exec_module(bootstrap)
OUT=Path(__file__).resolve().parent;scratch=OUT/('synthetic-gap-'+str(time.time_ns()));scratch.mkdir()
facts=bootstrap.empty_facts('e'*32);bootstrap.publish(scratch,facts)
done=threading.Event();stats=dict(reads=0,sharing_errors=0,writes=0,other_errors=[],bursts=[])
def reader():
    began=None;attempts=0;deadline=time.monotonic()+12
    while time.monotonic()<deadline and not done.is_set():
        try:
            value=runtime.read_live_json(scratch/'status.json');stats['reads']+=1
            assert type(value)is dict and value['run_id']=='e'*32
            if began is not None:
                stats['bursts'].append(dict(milliseconds=(time.perf_counter()-began)*1000,failed_opens=attempts));began=None;attempts=0
        except Exception as error:
            if isinstance(error,OSError) and error.winerror==32:
                stats['sharing_errors']+=1;attempts+=1
                if began is None:began=time.perf_counter()
            else:
                stats['other_errors'].append(dict(exception_class=type(error).__name__,winerror=getattr(error,'winerror',None)));done.set()
    if began is not None:stats['unfinished_burst']=True
def writer():
    deadline=time.monotonic()+10
    for _ in range(3000):
        if time.monotonic()>deadline or done.is_set():break
        try:bootstrap.publish(scratch,dict(facts,observed_at=time.time()));stats['writes']+=1
        except Exception as error:
            stats['other_errors'].append(dict(exception_class=type(error).__name__,winerror=getattr(error,'winerror',None)));break
    time.sleep(.02);done.set()
threads=[threading.Thread(target=reader),threading.Thread(target=writer)];start=time.monotonic()
for thread in threads:thread.start()
for thread in threads:thread.join(15)
assert not any(thread.is_alive()for thread in threads)
bursts=stats.pop('bursts');durations=sorted(row['milliseconds']for row in bursts)
stats.update(seconds=time.monotonic()-start,completed_bursts=len(bursts),
    max_gap_ms=max(durations,default=0),p99_gap_ms=durations[min(len(durations)-1,int(len(durations)*.99))]if durations else None,
    first_10_bursts=bursts[:10],synthetic_original_functions_only=True)
(OUT/'measure_open_collision.json').write_text(json.dumps(stats,indent=2)+'\n',encoding='utf8');print(json.dumps(stats))
