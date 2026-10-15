"""Existing controller with explicit QA-only --exec wrapper; no source patch."""
from pathlib import Path
import hashlib,json,os,subprocess,sys,threading,time,shutil
ROOT=Path(__file__).resolve().parents[5];HERE=Path(__file__).resolve().parent;OUT=HERE/'service_smoke';OUT.mkdir(exist_ok=False)
sys.path.insert(0,str(ROOT));from tools import xr_demo_runtime as runtime
import psutil
PRIVATE=Path('C:/Users/Dhru/AppData/Local/Packages/OpenAI.Codex_2p2nqsd0c76g0/LocalCache/Local/LLMPDA/XR-Task8');RUNS=PRIVATE/'runs'
assert json.loads((HERE/'exe_smoke/result.json').read_text())['passed']
assert not (RUNS/'launcher.lease.json').exists()
events=[];started=time.time();controller=None;record={'started_at':started,'scenario':'native public service smoke','source_patch':False}
def save():(OUT/'supervisor.json').write_text(json.dumps(record,indent=2)+'\n')
def notify(state,facts):
    events.append({'state':state,'facts':facts,'at':time.time()});record['events']=events;save()
def popen(command,**kwargs):
    assert command[-2:]==['--exec',str(ROOT/'tools/xr_demo_kit_bootstrap.py')]
    command=list(command);command[-1]=str(HERE/'native_smoke.py');command+=['--/log/file='+str(OUT/'kit.log')]
    kwargs['env']=dict(kwargs['env'],TASK36_QA_OUT=str(OUT));kwargs['stdout']=console;kwargs['stderr']=subprocess.STDOUT
    record['wrapper_sha256']=hashlib.sha256((HERE/'native_smoke.py').read_bytes()).hexdigest()
    child=subprocess.Popen(command,**kwargs);record['kit_pid']=child.pid;save();return child
with (OUT/'console.log').open('xb') as console:
    controller=runtime.DemoController(notify,popen=popen)
    worker=threading.Thread(target=controller.run_demo,args=(PRIVATE/'launcher.profile.json',));worker.start()
    timer=threading.Timer(400,lambda:controller.stop('qa_timer'));timer.start()
    try:
        until=time.monotonic()+210
        while time.monotonic()<until and worker.is_alive() and not any(e['state']=='waiting' for e in events):time.sleep(.2)
        assert any(e['state']=='waiting' for e in events),'controller_readiness'
        record['run_id']=controller.run_id;save()
        (OUT/'begin.json').write_text(json.dumps({'at':time.time()}))
        print('NATIVE_SMOKE_BEGIN',flush=True)
        until=time.monotonic()+150
        while time.monotonic()<until and worker.is_alive() and not (OUT/'native-result.json').exists():time.sleep(.2)
        assert (OUT/'native-result.json').exists(),'bounded_native_probe'
        record['native_passed']=json.loads((OUT/'native-result.json').read_text())['passed']
    except Exception as error:record['failure']=str(error);record['native_passed']=False
    finally:
        controller.stop('qa_timer');worker.join(65);timer.cancel()
        record['worker_stopped']=not worker.is_alive()
        record['child_exit_code']=controller.child.poll() if controller.child else None
        record['lease_absent']=not (RUNS/'launcher.lease.json').exists()
        record['run_absent']=controller.run is None or not controller.run.exists()
        record['reserved_listeners']=[{'pid':c.pid,'port':c.laddr.port} for c in psutil.net_connections('tcp') if c.status=='LISTEN' and c.laddr.port in (19443,19444,49100)]
        record['passed']=record.get('native_passed') and record['worker_stopped'] and record['child_exit_code']==0 and record['lease_absent'] and record['run_absent'] and not record['reserved_listeners'] and not any(e['state']=='error' for e in events)
        record['finished_at']=time.time();save()
print(json.dumps({'passed':record['passed'],'failure':record.get('failure'),'out':str(OUT)}),flush=True)
sys.exit(0 if record['passed'] else 1)
