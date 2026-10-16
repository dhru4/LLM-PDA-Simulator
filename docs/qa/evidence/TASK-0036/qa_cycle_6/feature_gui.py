"""QA6 unchanged GUI/controller with bounded connection observer injection."""
from pathlib import Path
import hashlib,json,os,subprocess,sys,time,tkinter as tk
import psutil
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[4];OUT=HERE/'feature'
sys.path.insert(0,str(ROOT/'tools'));import xr_demo_runtime as runtime;import xr_demo_launcher as launcher
PRIVATE=Path('C:/Users/Dhru/AppData/Local/Packages/OpenAI.Codex_2p2nqsd0c76g0/LocalCache/Local/LLMPDA/XR-Task8')
assert json.loads((HERE/'pre-qa-independent.json').read_text())['result']=='PRE_QA_READY'
assert all(r['exit_code']==0 for r in json.loads((HERE/'offline-results.json').read_text()))
approval=json.loads(Path(sys.argv[1]).read_text());assert approval['approved'] is True
assert all(hashlib.sha256((HERE/n).read_bytes()).hexdigest()==h for n,h in approval['files'].items())
assert not [c for c in psutil.net_connections('tcp') if c.status=='LISTEN' and c.laddr.port in (19443,19444,49100)]
OUT.mkdir(exist_ok=False)
record={'started_at':time.time(),'composition':'unchanged DemoWindow/DemoController, injected QA exec','timer_seconds':600,'events':[],'protected_source':[]}
for name in ('tools/xr_demo_launcher.py','tools/xr_demo_runtime.py','tools/xr_demo_kit_bootstrap.py'):
    raw=(ROOT/name).read_bytes();baseline=subprocess.check_output(['git','show','cdad92ab6631057588cf59c596640899f7fdee77:'+name],cwd=ROOT)
    assert raw==baseline
    record['protected_source'].append({'path':name,'sha256':hashlib.sha256(raw).hexdigest(),'accepted_baseline_equal':True})
profile_hash=hashlib.sha256((PRIVATE/'launcher.profile.json').read_bytes()).hexdigest()
def save():(OUT/'supervisor.json').write_text(json.dumps(record,indent=2)+'\n')
def rows():
    p=OUT/'events.jsonl'
    if not p.exists():return []
    assert p.stat().st_size<1048576
    return [json.loads(x) for x in p.read_bytes().splitlines(keepends=True) if x.endswith(b'\n')]
def popen(command,**kwargs):
    assert command[-2:]==['--exec',str(ROOT/'tools/xr_demo_kit_bootstrap.py')]
    command=list(command);command[-1]=str(HERE/'native_feature.py');command+=['--/log/file='+str(OUT/'kit.log')]
    kwargs['env']=dict(kwargs['env'],TASK36_QA_OUT=str(OUT));kwargs['stdout']=console;kwargs['stderr']=subprocess.STDOUT
    child=subprocess.Popen(command,**kwargs);record['kit_pid']=child.pid;save();return child
controllers=[]
def factory(notify):
    def observe(state,facts):
        notify(state,facts)
        safe={k:v for k,v in facts.items() if k in ('pid','url','expires_at','code','message','reason')}
        record['events'].append({'state':state,'facts':safe,'at':time.time()})
        if state=='waiting':
            record['development_enabled']=controller.config['development_enabled'];record['run_id']=controller.run_id
            (OUT/'begin.json').write_text('{}');print('READY_FOR_NORMAL_BROWSER_ENROLLMENT',flush=True)
        save()
    controller=runtime.DemoController(observe,popen=popen);controllers.append(controller);return controller
launcher.DemoController=factory
receipt=PRIVATE/('qa-task36-cycle6-feature-'+str(time.time_ns())+'.json');record['diagnostic_path']=str(receipt);save()
console=(OUT/'console.log').open('xb');root=tk.Tk()
window=launcher.DemoWindow(root,PRIVATE/'launcher.profile.json',diagnostic_output=receipt,qa_stop_after=600)
seen=set();pending={};stop_sent=False;terminal_recorded=False
def monitor():
    global stop_sent,terminal_recorded
    for r in rows():
        if r.get('event')=='action_result':
            seq=r['sequence']
            if seq in seen:continue
            seen.add(seq)
            if r['action']=='media_restore':pending[seq]=(time.monotonic(),r)
        elif r.get('event') in ('fixture_failure','connection_fixture_finished'):
            if r.get('event')=='fixture_failure' or r.get('failed'):
                record['connection_fixture_failed']=True
            if not stop_sent:window.stop('operator_stop');stop_sent=True
    for seq,(at,r) in list(pending.items()):
        sockets=[c for c in psutil.net_connections('tcp') if c.status=='LISTEN' and c.laddr.port==49100 and c.pid==record['kit_pid']]
        if sockets or time.monotonic()-at>=10:
            passed=bool(r.get('readiness',{}).get('passed') and len(sockets)==1)
            (OUT/f'restore-{seq:03}-listener.json').write_text(json.dumps({'passed':passed,'pid':record['kit_pid'],'port':49100,'at':time.time()}))
            del pending[seq]
            if not passed:
                record['connection_fixture_failed']=True;record['listener_failure']=seq
                if not stop_sent:window.stop('operator_stop');stop_sent=True
    if (OUT/'stop-feature.json').exists() and not stop_sent:window.stop('operator_stop');stop_sent=True
    if window.terminal_pending and (window.worker is None or not window.worker.is_alive()):
        if not terminal_recorded:
            record['cleanup']={'at':time.time(),'child_exit_code':controllers[-1].child.poll() if controllers[-1].child else None,'lease_absent':not (PRIVATE/'runs/launcher.lease.json').exists(),'listeners':[{'pid':c.pid,'port':c.laddr.port} for c in psutil.net_connections('tcp') if c.status=='LISTEN' and c.laddr.port in (19443,19444,49100)]}
            record['profile_unchanged']=hashlib.sha256((PRIVATE/'launcher.profile.json').read_bytes()).hexdigest()==profile_hash
            save();terminal_recorded=True;print('NORMAL_STOP_RECORDED_SEPARATELY',flush=True)
        if controllers[-1].lease is None:window.close()
    root.after(250,monitor)
root.after(250,monitor);root.mainloop();console.close();record['gui_normal_closed']=True;save()
