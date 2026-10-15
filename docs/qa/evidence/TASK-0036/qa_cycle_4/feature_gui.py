"""Authorized source-composed original GUI with injectable QA-only --exec."""
from pathlib import Path
import hashlib,json,os,subprocess,sys,time,threading,tkinter as tk
ROOT=Path(__file__).resolve().parents[5];HERE=Path(__file__).resolve().parent;OUT=HERE/'feature';OUT.mkdir(exist_ok=False)
sys.path.insert(0,str(ROOT/'tools'));import xr_demo_runtime as runtime;import xr_demo_launcher as launcher
import psutil
PRIVATE=Path('C:/Users/Dhru/AppData/Local/Packages/OpenAI.Codex_2p2nqsd0c76g0/LocalCache/Local/LLMPDA/XR-Task8')
assert json.loads((HERE/'reuse-admission.json').read_text())['passed']
assert json.loads((HERE/'reuse-admission.json').read_text())['status']=='PASS_REUSED'
assert json.loads((HERE/'preflight/supervisor.json').read_text())['passed']
assert not (PRIVATE/'runs/launcher.lease.json').exists()
assert not [c for c in psutil.net_connections('tcp') if c.status=='LISTEN' and c.laddr.port in (19443,19444,49100)]
record={'started_at':time.time(),'composition':'unchanged DemoWindow/DemoController with injected popen QA wrapper','timer_seconds':600,'events':[],'protected_source':[]}
for name in ('tools/xr_demo_launcher.py','tools/xr_demo_runtime.py','tools/xr_demo_kit_bootstrap.py'):
    raw=(ROOT/name).read_bytes();baseline=subprocess.check_output(['git','show','cdad92ab6631057588cf59c596640899f7fdee77:'+name],cwd=ROOT)
    assert raw==baseline
    record['protected_source'].append({'path':name,'sha256':hashlib.sha256(raw).hexdigest(),'accepted_baseline_equal':True})
def save():(OUT/'supervisor.json').write_text(json.dumps(record,indent=2)+'\n')
def popen(command,**kwargs):
    assert command[-2:]==['--exec',str(ROOT/'tools/xr_demo_kit_bootstrap.py')]
    command=list(command);command[-1]=str(HERE/'native_feature.py');command+=['--/log/file='+str(OUT/'kit.log')]
    kwargs['env']=dict(kwargs['env'],TASK36_QA_OUT=str(OUT));kwargs['stdout']=console;kwargs['stderr']=subprocess.STDOUT
    child=subprocess.Popen(command,**kwargs);record['kit_pid']=child.pid;save();return child
controllers=[]
def factory(notify):
    def observe(state,facts):
        notify(state,facts);record['events'].append({'state':state,'facts':facts,'at':time.time()})
        if state=='waiting':
            record['development_enabled']=controller.config['development_enabled'];record['run_id']=controller.run_id
            (OUT/'begin.json').write_text(json.dumps({'at':time.time()}));print('READY_FOR_NORMAL_BROWSER_ENROLLMENT',flush=True)
        save()
    controller=runtime.DemoController(observe,popen=popen);controllers.append(controller);return controller
launcher.DemoController=factory # QA-only composition adapter, source file unchanged.
receipt=PRIVATE/('qa-task36-cycle4-feature-'+str(time.time_ns())+'.json');record['diagnostic_path']=str(receipt);save()
console=(OUT/'console.log').open('xb')
root=tk.Tk();window=launcher.DemoWindow(root,PRIVATE/'launcher.profile.json',diagnostic_output=receipt,qa_stop_after=600)
def monitor():
    # Independent listener witness for every successful native restore, before browser reentry.
    for path in OUT.glob('action-*-result.json'):
        receipt=OUT/(path.stem+'-listener.json')
        if receipt.exists():continue
        result=json.loads(path.read_text())
        if result['action']!='media_restore':continue
        sockets=[c for c in psutil.net_connections('tcp') if c.status=='LISTEN' and c.laddr.port==49100 and c.pid==record['kit_pid']]
        passed=bool(result['passed'] and result.get('readiness',{}).get('passed') and len(sockets)==1)
        receipt.write_text(json.dumps({'passed':passed,'pid':record['kit_pid'],'port':49100,'at':time.time()}))
        if not passed:(OUT/'native-failure.json').write_text(json.dumps({'failure':'owned_media_listener_after_restore'}))
    if (OUT/'stop-feature.json').exists() or (OUT/'native-failure.json').exists():window.stop('operator_stop')
    if window.terminal_pending and (window.worker is None or not window.worker.is_alive()):window.close()
    else:root.after(250,monitor)
root.after(250,monitor)
root.mainloop();console.close()
record['finished_at']=time.time();record['lease_absent']=not (PRIVATE/'runs/launcher.lease.json').exists()
record['reserved_listeners']=[{'port':c.laddr.port,'pid':c.pid} for c in psutil.net_connections('tcp') if c.status=='LISTEN' and c.laddr.port in (19443,19444,49100)]
record['child_exit_code']=controllers[-1].child.poll() if controllers and controllers[-1].child else None
record['gui_normal_closed']=True;save()
print(json.dumps({'native_exit':record['child_exit_code'],'lease_absent':record['lease_absent'],'listeners':record['reserved_listeners']}),flush=True)


