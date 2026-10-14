import ctypes, hashlib, json, os, shutil, socket, ssl, subprocess, sys, time, urllib.request
from ctypes import wintypes
from pathlib import Path
import psutil
from PIL import ImageGrab
ROOT=Path('D:/ov/LLM-PDA-Simulator'); OUT=Path(__file__).resolve().parent
PRIVATE=Path('C:/Users/Dhru/AppData/Local/Packages/OpenAI.Codex_2p2nqsd0c76g0/LocalCache/Local/LLMPDA/XR-Task8')
EXE=Path('D:/ov/XR Demo/LLM-PDA-XR-Demo.exe'); RUNS=PRIVATE/'runs'
LOGS=Path('D:/ov/kit-app-template-llmpda-1103/_profiles/task3-1103/logs')
USER32=ctypes.WinDLL('user32',use_last_error=True)
USER32.GetWindowThreadProcessId.argtypes=[wintypes.HWND,ctypes.POINTER(wintypes.DWORD)]
USER32.PostMessageW.argtypes=[wintypes.HWND,wintypes.UINT,wintypes.WPARAM,wintypes.LPARAM]
CALLBACK=ctypes.WINFUNCTYPE(wintypes.BOOL,wintypes.HWND,wintypes.LPARAM)
def windows(process):
    pids={process.pid}
    try: pids.update(p.pid for p in psutil.Process(process.pid).children(recursive=True))
    except psutil.Error: pass
    found=[]
    def each(hwnd,_):
        pid=wintypes.DWORD(); USER32.GetWindowThreadProcessId(hwnd,ctypes.byref(pid))
        title=ctypes.create_unicode_buffer(1024); USER32.GetWindowTextW(hwnd,title,1024)
        if pid.value in pids and title.value=='LLM-PDA XR Demo': found.append((hwnd,pid.value))
        return True
    USER32.EnumWindows(CALLBACK(each),0)
    return found
def close(process):
    owned=windows(process)
    assert owned,'owned GUI window not found'
    for hwnd,_ in owned: USER32.PostMessageW(hwnd,0x10,0,0)
def screenshot(process,name):
    hwnd,pid=windows(process)[0]; rect=wintypes.RECT()
    USER32.GetWindowRect(hwnd,ctypes.byref(rect))
    ImageGrab.grab(bbox=(rect.left,rect.top,rect.right,rect.bottom)).save(OUT/(name+'.png'))
    return pid
def main():
    label=sys.argv[1] if len(sys.argv)>1 else 'smoke'
    receipt=PRIVATE/('qa-'+label+'-'+str(time.time_ns())+'.json')
    env=dict(os.environ); env['PATH']='C:/Windows/System32'; env['TMP']=env['TEMP']=str(PRIVATE/'test-temp')
    assert not (RUNS/'launcher.lease.json').exists(),'preexisting lease'
    oldlogs={p:p.stat().st_mtime_ns for p in LOGS.rglob('*.log')}
    t=time.time(); proc=subprocess.Popen([str(EXE),'--diagnostic-output',str(receipt),'--qa-stop-after-seconds','180'],cwd=PRIVATE/'test-temp',env=env)
    record=dict(label=label,started_at=t,exe_sha256=hashlib.sha256(EXE.read_bytes()).hexdigest(),bootstrap_pid=proc.pid,path=env['PATH'],unrelated_cwd=str(PRIVATE/'test-temp'),http=[])
    error=None; observed=False; native_pid=None; run=None
    try:
        while time.time()-t<230:
            events=json.loads(receipt.read_text())['events'] if receipt.exists() else []
            if any(e['state']=='error' for e in events): raise AssertionError(events[-1])
            ready=[e for e in events if e['state']=='waiting']
            if ready:
                record['events']=events; record['gui_pid']=screenshot(proc,label+'_ready')
                native_pid=next(e['facts']['pid'] for e in events if e['state']=='kit_started')
                lease=json.loads((RUNS/'launcher.lease.json').read_text()); run=RUNS/lease['run_id']
                status=json.loads((run/'status.json').read_text()); record['native_status']=status
                assert status['pid']==native_pid and all(status[k] for k in ('stage_ready','service_ready','gateway_ready','media_ready'))
                assert status['service_state']=='EMPTY' and not status['timeline_playing'] and not status['connected'] and not status['failed']
                url=ready[-1]['facts']['url']; record['participant_url']=url
                assert url=='https://10.31.60.196:19444/participant/enroll'
                config=json.loads((run/'interface.json').read_text()); control=json.loads((run/'control.json').read_text())
                ca=json.loads((PRIVATE/'launcher.profile.json').read_text())['ca_certificate']
                context=ssl.create_default_context(cafile=ca); context.minimum_version=ssl.TLSVersion.TLSv1_2
                opener=urllib.request.build_opener(urllib.request.ProxyHandler({}),urllib.request.HTTPSHandler(context=context))
                for path in ['/participant/enroll','/participant/','/participant/xr_participant/enroll.js','/participant/xr_participant/app.js','/participant/xr_participant/style.css','/participant/xr_participant/vendor/cloudxr.js']:
                    with opener.open('https://10.31.60.196:19444'+path,timeout=5) as response:
                        body=response.read(); record['http'].append(dict(path=path,status=response.status,bytes=len(body),sha256=hashlib.sha256(body).hexdigest()))
                        assert response.status==200 and body
                with socket.create_connection(('10.31.60.196',19443),timeout=5) as raw:
                    with context.wrap_socket(raw,server_hostname='10.31.60.196') as secured: record['wss_trusted_tls']=secured.version()
                # Read only observation and static GETs never enroll or consume participant credentials.
                record['secret_free_url']=control['grant'] not in url and config['enrollment_proof'] not in url
                assert record['secret_free_url']
                (OUT/(label+'_status.json')).write_text(json.dumps(status,indent=2)+'\n')
                record['ready_seconds']=time.time()-t; observed=True
                close(proc); break
            if proc.poll() is not None: raise AssertionError('GUI exited before readiness')
            time.sleep(.25)
        assert observed,'readiness timeout'
        proc.wait(timeout=65)
        record['exit_code']=proc.returncode; assert proc.returncode==0
        assert not psutil.pid_exists(native_pid),'owned Kit survived close'
        assert not (RUNS/'launcher.lease.json').exists(),'lease retained'
        assert not run.exists(),'owned private run retained'
        record['cleanup_seconds']=time.time()-t-record['ready_seconds']; record['owned_cleanup']=True
    except Exception as exc:
        error=str(exc); record['failure']=error
        try:
            if proc.poll() is None: close(proc); proc.wait(timeout=65)
        except Exception as cleanup: record['qa_cleanup_error']=str(cleanup)
    finally:
        if receipt.exists():
            shutil.copyfile(receipt,OUT/(label+'_gui.json'))
            record['events']=json.loads(receipt.read_text())['events']
        record['raw_logs']=[]
        for path in LOGS.rglob('*.log'):
            if path not in oldlogs or path.stat().st_mtime_ns!=oldlogs[path]:
                target=OUT/(label+'_'+path.name); shutil.copyfile(path,target); record['raw_logs'].append(str(target))
        record['passed']=error is None
        (OUT/(label+'_result.json')).write_text(json.dumps(record,indent=2)+'\n')
        print(json.dumps({k:record.get(k) for k in ('label','passed','failure','participant_url','ready_seconds','cleanup_seconds','native_status','raw_logs')}),flush=True)
    return 0 if error is None else 1
if __name__=='__main__': sys.exit(main())
