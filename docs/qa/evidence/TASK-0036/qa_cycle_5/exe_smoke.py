"""Fresh exact-candidate EXE smoke observer; normal UI owns Stop."""
from pathlib import Path
import hashlib,json,os,subprocess,sys,time,shutil,traceback
ROOT=Path(__file__).resolve().parents[5];OUT=Path(__file__).resolve().parent/'exe_smoke'
OUT.mkdir(exist_ok=False)
sys.path.insert(0,str(ROOT));sys.path.insert(0,str(ROOT/'docs/qa/evidence/TASK-0035/qa_restart_repair4_20261014'))
from shared_read import read_json
import psutil
PRIVATE=Path('C:/Users/Dhru/AppData/Local/Packages/OpenAI.Codex_2p2nqsd0c76g0/LocalCache/Local/LLMPDA/XR-Task8')
RUNS=PRIVATE/'runs';PROFILE=PRIVATE/'launcher.profile.json';EXE=ROOT/'dist/xr-demo/LLM-PDA-XR-Demo.exe'
record={'run':'task36_cycle5_exe_smoke_timer','started_at':time.time(),'checks':[]}
def save():(OUT/'result.json').write_text(json.dumps(record,indent=2)+'\n')
def check(label,value,details=None):
    record['checks'].append({'name':label,'passed':bool(value),'at':time.time(),'details':details});save()
    if not value:raise AssertionError(label)
def listeners():return [{'port':c.laddr.port,'pid':c.pid} for c in psutil.net_connections('tcp') if c.status=='LISTEN' and c.laddr.port in (19443,19444,49100)]
before={p:hashlib.sha256(p.read_bytes()).hexdigest() for p in RUNS.rglob('*') if p.is_file()}
profile_hash=hashlib.sha256(PROFILE.read_bytes()).hexdigest()
check('tier1_pass',all(x['exit_code']==0 for x in json.loads((OUT.parent/'offline-results.json').read_text())))
check('candidate_exe_hash',hashlib.sha256(EXE.read_bytes()).hexdigest()=='582bbe34810b07269409ee829b702022ef2dc29d3080388f08839278d4c426c8')
check('native_qualification_pass',json.loads((OUT.parent/'native_qualification/supervisor.json').read_text())['outcome']=='PASS')
check('initial_owned_state_clear',not (RUNS/'launcher.lease.json').exists() and not listeners())
receipt=PRIVATE/('qa-task36-cycle5-smoke-'+str(time.time_ns())+'.json')
record['diagnostic_path']=str(receipt)
env=dict(os.environ);env.update(TMP=str(PRIVATE/'test-temp'),TEMP=str(PRIVATE/'test-temp'))
with (OUT/'launcher-output.log').open('xb') as log:
    proc=subprocess.Popen([str(EXE),'--profile',str(PROFILE),'--diagnostic-output',str(receipt),'--qa-stop-after-seconds','240'],cwd=PRIVATE/'test-temp',env=env,stdout=log,stderr=subprocess.STDOUT)
record['bootstrap_pid']=proc.pid;save();print('launched',proc.pid,flush=True)
try:
    deadline=time.monotonic()+210
    with (OUT/'samples.jsonl').open('x') as stream:
        while time.monotonic()<deadline:
            events=read_json(receipt).get('events',[]) if receipt.exists() else []
            sample={'at':time.time(),'events':events}
            stream.write(json.dumps(sample)+'\n');stream.flush()
            if any(e['state']=='error' for e in events):check('launcher_no_error',False,events[-1])
            if any(e['state']=='waiting' for e in events):break
            if proc.poll() is not None:check('launcher_alive',False,proc.returncode)
            time.sleep(.5)
        else:check('native_ready_within_deadline',False)
    lease=read_json(RUNS/'launcher.lease.json');run=RUNS/lease['run_id'];status=read_json(run/'status.json')
    record['run_id']=lease['run_id'];record['kit_pid']=lease['child']['pid'];record['ready_status']=status;record['listeners_ready']=listeners();save()
    check('native_ready',all(status.get(k) for k in ('stage_ready','service_ready','gateway_ready','media_ready')),status)
    check('native_paused_no_autostart',not status['timeline_playing'] and status['service_state']=='EMPTY')
    shutil.copyfile(run/'bootstrap-diagnostic.json',OUT/'bootstrap-ready.json')
    record['gui_family']=[{'pid':p.pid,'created':p.create_time(),'exe':p.exe()} for p in [psutil.Process(proc.pid),*psutil.Process(proc.pid).children(recursive=True)] if Path(p.exe()).name=='LLM-PDA-XR-Demo.exe'];save();print('READY_AWAIT_QA_TIMER',flush=True)
    deadline=time.monotonic()+300
    while time.monotonic()<deadline:
        events=read_json(receipt).get('events',[])
        if any(e['state']=='stopped' for e in events):break
        if any(e['state']=='error' for e in events):check('normal_stop_no_error',False,events[-1])
        time.sleep(.5)
    else:check('bounded_normal_stop',False)
    record['final_events']=events
    check('normal_owned_cleanup',not (RUNS/'launcher.lease.json').exists() and not run.exists() and not listeners() and not psutil.pid_exists(record['kit_pid']))
    check('profile_unchanged',hashlib.sha256(PROFILE.read_bytes()).hexdigest()==profile_hash)
    check('existing_private_files_preserved',all(p.exists() and hashlib.sha256(p.read_bytes()).hexdigest()==h for p,h in before.items()))
    check('normal_timer_stop_reason',any(e['state']=='stopping' and e['facts'].get('reason')=='qa_timer' for e in events));record['UI_Stop']='NOT_EXECUTED';record['passed']=True
except Exception as error:
    record['passed']=False;record['failure']=str(error);record['traceback']=traceback.format_exc()
finally:
    if receipt.exists():shutil.copyfile(receipt,OUT/'gui.json')
    record['finished_at']=time.time()
    logs=Path('D:/ov/kit-app-template-llmpda-1103/_profiles/task3-1103/logs')
    record['preserved_logs']=[]
    for path in logs.rglob('*.log'):
        if path.stat().st_mtime>=record['started_at']:
            dest=OUT/('raw-'+path.name);shutil.copyfile(path,dest);record['preserved_logs'].append(str(dest))
    if record.get('passed'):
        gui=[]
        for item in record['gui_family']:
            if psutil.pid_exists(item['pid']):
                p=psutil.Process(item['pid'])
                assert p.create_time()==item['created'] and p.exe()==item['exe']
                gui.append(p)
        print('NATIVE_STOP_PASS_RESEARCHER_NORMAL_GUI_CLOSE_REQUIRED',flush=True)
        save()
        gone,alive=psutil.wait_procs(gui,timeout=300)
        record['post_stop_gui_cleanup']={'observed_exited':[p.pid for p in gone],'alive':[p.pid for p in alive],'researcher_normal_close_requested':True,'forced_termination':False}
        assert not alive
    save()
print(json.dumps({'passed':record.get('passed'),'failure':record.get('failure')}),flush=True)
