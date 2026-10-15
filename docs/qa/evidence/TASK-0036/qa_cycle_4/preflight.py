"""Finite native-only recovery and immutable warning fixture qualification."""
from pathlib import Path
import hashlib,json,os,subprocess,sys,threading,time
ROOT=Path(__file__).resolve().parents[5];HERE=Path(__file__).resolve().parent;OUT=HERE/'preflight';OUT.mkdir(exist_ok=False)
sys.path.insert(0,str(ROOT));from tools import xr_demo_runtime as runtime
import psutil
PRIVATE=Path('C:/Users/Dhru/AppData/Local/Packages/OpenAI.Codex_2p2nqsd0c76g0/LocalCache/Local/LLMPDA/XR-Task8');RUNS=PRIVATE/'runs'
assert json.loads((HERE/'reuse-admission.json').read_text())['passed']
assert not (RUNS/'launcher.lease.json').exists()
events=[];record={'started_at':time.time(),'scope':'native-only reversible public media recovery and immutable earlyTOR fixture','events':events,'checks':[]}
def save():(OUT/'supervisor.json').write_text(json.dumps(record,indent=2)+'\n')
def notify(state,facts):events.append({'state':state,'facts':facts,'at':time.time()});save()
def popen(command,**kwargs):
    assert command[-2:]==['--exec',str(ROOT/'tools/xr_demo_kit_bootstrap.py')]
    command=list(command);command[-1]=str(HERE/'native_feature.py');command+=['--/log/file='+str(OUT/'kit.log')]
    kwargs['env']=dict(kwargs['env'],TASK36_QA_OUT=str(OUT));kwargs['stdout']=console;kwargs['stderr']=subprocess.STDOUT
    child=subprocess.Popen(command,**kwargs);record['kit_pid']=child.pid;save();return child
def wait_file(path,seconds=45):
    until=time.monotonic()+seconds
    while time.monotonic()<until:
        if (OUT/'native-failure.json').exists():raise AssertionError((OUT/'native-failure.json').read_text())
        if any(e['state']=='error' for e in events):raise AssertionError('launcher_error')
        if path.exists():return json.loads(path.read_text())
        time.sleep(.1)
    raise AssertionError('bounded_receipt_'+path.name)
def action(number,name):
    (OUT/f'action-{number:03}.json').write_text(json.dumps({'action':name,'label':'preflight_'+name}))
    result=wait_file(OUT/f'action-{number:03}-result.json',100 if name=='await_complete' else 45)
    assert result['passed'];record['checks'].append({'action':name,'passed':True,'receipt':f'action-{number:03}-result.json'});save()
    if name=='media_restore':
        sockets=[c for c in psutil.net_connections('tcp') if c.status=='LISTEN' and c.laddr.port==49100 and c.pid==record['kit_pid']]
        assert len(sockets)==1,'exact_owned_media_listener_after_restore'
        (OUT/f'listener-{number:03}.json').write_text(json.dumps({'passed':True,'port':49100,'pid':record['kit_pid'],'at':time.time()}))
with (OUT/'console.log').open('xb') as console:
    controller=runtime.DemoController(notify,popen=popen)
    worker=threading.Thread(target=controller.run_demo,args=(PRIVATE/'launcher.profile.json',));worker.start()
    timer=threading.Timer(400,lambda:controller.stop('qa_timer'));timer.start()
    try:
        until=time.monotonic()+210
        while time.monotonic()<until and worker.is_alive() and not any(e['state']=='waiting' for e in events):time.sleep(.2)
        assert any(e['state']=='waiting' for e in events),'native_readiness'
        record['run_id']=controller.run_id;save();(OUT/'begin.json').write_text('{}');wait_file(OUT/'native-ready.json')
        for i,name in enumerate(['media_loss','media_restore','select_early_tor','prepare','start','await_complete','reset','media_loss','media_restore','finish'],1):action(i,name)
        native=wait_file(OUT/'native-result.json');assert native['finished'] and not native['failed'];record['native_passed']=True
    except Exception as error:record['failure']=str(error);record['native_passed']=False;save()
    finally:
        controller.stop('qa_timer');worker.join(65);timer.cancel()
        record.update(worker_stopped=not worker.is_alive(),child_exit_code=controller.child.poll() if controller.child else None,lease_absent=not (RUNS/'launcher.lease.json').exists(),run_absent=controller.run is None or not controller.run.exists())
        record['listeners']=[{'port':c.laddr.port,'pid':c.pid} for c in psutil.net_connections('tcp') if c.status=='LISTEN' and c.laddr.port in (19443,19444,49100)]
        record['passed']=bool(record.get('native_passed') and record['worker_stopped'] and record['child_exit_code']==0 and record['lease_absent'] and record['run_absent'] and not record['listeners'])
        record['finished_at']=time.time();save()
print(json.dumps({'passed':record['passed'],'failure':record.get('failure')}),flush=True)
sys.exit(0 if record['passed'] else 1)
