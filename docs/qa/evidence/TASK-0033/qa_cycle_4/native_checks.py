import ctypes,hashlib,json,os,shutil,socket,ssl,subprocess,sys,time,urllib.request
from ctypes import wintypes
from pathlib import Path
import psutil
from PIL import ImageGrab
ROOT=Path('D:/ov/LLM-PDA-Simulator'); OUT=Path(__file__).resolve().parent
PRIVATE=Path('C:/Users/Dhru/AppData/Local/Packages/OpenAI.Codex_2p2nqsd0c76g0/LocalCache/Local/LLMPDA/XR-Task8')
EXE=Path('D:/ov/XR Demo/LLM-PDA-XR-Demo.exe'); RUNS=PRIVATE/'runs'; EXPECTED='148f840cffd7929962c192c3d71c19253328e5ae25a25b21af9c2c659adb98cb'
LOGS=Path('D:/ov/kit-app-template-llmpda-1103/_profiles/task3-1103/logs')
USER32=ctypes.WinDLL('user32',use_last_error=True)
USER32.GetWindowThreadProcessId.argtypes=[wintypes.HWND,ctypes.POINTER(wintypes.DWORD)]
USER32.PostMessageW.argtypes=[wintypes.HWND,wintypes.UINT,wintypes.WPARAM,wintypes.LPARAM]
USER32.SetForegroundWindow.argtypes=[wintypes.HWND]
USER32.SetWindowPos.argtypes=[wintypes.HWND,wintypes.HWND,ctypes.c_int,ctypes.c_int,ctypes.c_int,ctypes.c_int,wintypes.UINT]
CALLBACK=ctypes.WINFUNCTYPE(wintypes.BOOL,wintypes.HWND,wintypes.LPARAM)
def windows(pids,visible=True):
    found=[]
    def each(hwnd,_):
        pid=wintypes.DWORD(); USER32.GetWindowThreadProcessId(hwnd,ctypes.byref(pid))
        if pid.value in pids and (not visible or USER32.IsWindowVisible(hwnd)):
            title=ctypes.create_unicode_buffer(1024); USER32.GetWindowTextW(hwnd,title,1024)
            found.append((hwnd,pid.value,title.value))
        return True
    USER32.EnumWindows(CALLBACK(each),0); return found
def family(proc):
    ids={proc.pid}
    try: ids.update(p.pid for p in psutil.Process(proc.pid).children(recursive=True))
    except psutil.Error: pass
    return ids
def close_gui(proc):
    found=[w for w in windows(family(proc)) if w[2]=='LLM-PDA XR Demo']
    assert found,'owned launcher GUI missing'
    for hwnd,_,_ in found: USER32.PostMessageW(hwnd,0x10,0,0)
def screenshot(pids,name):
    saved=[]
    for i,(hwnd,pid,title) in enumerate(windows(pids)):
        if title=='LLM-PDA XR Demo':
            USER32.SetWindowPos(hwnd,-1,0,0,0,0,0x13); USER32.SetForegroundWindow(hwnd); time.sleep(.1)
        rect=wintypes.RECT(); USER32.GetWindowRect(hwnd,ctypes.byref(rect))
        if rect.right<=rect.left or rect.bottom<=rect.top: continue
        path=OUT/(name+'_'+str(i)+'.png')
        try: ImageGrab.grab(bbox=(rect.left,rect.top,rect.right,rect.bottom)).save(path)
        except OSError: continue
        finally:
            if title=='LLM-PDA XR Demo': USER32.SetWindowPos(hwnd,-2,0,0,0,0,0x13)
        saved.append(dict(path=str(path),pid=pid,title=title))
    return saved
def listeners():
    return [dict(port=c.laddr.port,address=c.laddr.ip,pid=c.pid) for c in psutil.net_connections(kind='tcp') if c.status=='LISTEN' and c.laddr.port in (19443,19444,49100)]
def events(receipt):
    try: return json.loads(receipt.read_text(encoding='utf8'))['events']
    except (FileNotFoundError,json.JSONDecodeError): return []
def private_run():
    try:
        lease=json.loads((RUNS/'launcher.lease.json').read_text(encoding='utf8'))
        return RUNS/lease['run_id']
    except (FileNotFoundError,json.JSONDecodeError): return None
def spawn(label,profile=None,timer=180):
    receipt=PRIVATE/('qa4-'+label+'-'+str(time.time_ns())+'.json')
    env=dict(os.environ); env.update(PATH='C:/Windows/System32',TMP=str(PRIVATE/'test-temp'),TEMP=str(PRIVATE/'test-temp'))
    args=[str(EXE),'--diagnostic-output',str(receipt),'--qa-stop-after-seconds',str(timer)]
    if profile is not None: args += ['--profile',str(profile)]
    return subprocess.Popen(args,cwd=PRIVATE/'test-temp',env=env),receipt
def copy_live(run,label):
    if run is None: return None
    for name in ('status.json','bootstrap-diagnostic.json'):
        source=run/name
        if source.exists():
            try: value=json.loads(source.read_text(encoding='utf8'))
            except json.JSONDecodeError: continue
            (OUT/(label+'_'+name)).write_text(json.dumps(value,indent=2)+'\n',encoding='utf8')
            if name=='status.json': status=value
    return locals().get('status')
def wait_ready(proc,receipt,record,label,sentinel):
    began=time.time(); last_phase=None
    while time.time()-began<205:
        current=events(receipt); run=private_run(); status=copy_live(run,label)
        if current and current[-1]['state']!=last_phase:
            last_phase=current[-1]['state']; print(label,last_phase,flush=True)
        if any(e['state']=='error' for e in current): raise AssertionError(current[-1])
        ready=[e for e in current if e['state']=='waiting']
        if ready:
            kit=next(e['facts']['pid'] for e in current if e['state']=='kit_started')
            assert status and status['pid']==kit
            assert all(status[k] for k in ('stage_ready','service_ready','gateway_ready','media_ready'))
            assert not status['failed'] and not status['timeline_playing'] and not status['connected'] and status['service_state']=='EMPTY'
            assert sentinel.poll() is None
            record.update(kit_pid=kit,run_id=run.name,native_status=status,ready_seconds=time.time()-began,participant_url=ready[-1]['facts']['url'])
            assert record['participant_url']=='https://10.31.60.196:19444/participant/enroll'
            record['screenshots_ready']=screenshot(family(proc)|{kit},label+'_ready')
            record['listeners_ready']=listeners()
            for port in (19443,49100): assert any(r['port']==port and r['pid']==kit for r in record['listeners_ready']),port
            assert any(r['port']==19444 and r['pid'] in family(proc) for r in record['listeners_ready'])
            p=json.loads((PRIVATE/'launcher.profile.json').read_text(encoding='utf8')); ca=p['ca_certificate']
            context=ssl.create_default_context(cafile=ca); context.minimum_version=ssl.TLSVersion.TLSv1_2
            opener=urllib.request.build_opener(urllib.request.ProxyHandler({}),urllib.request.HTTPSHandler(context=context))
            record['http']=[]
            for path in ('/participant/enroll','/participant/','/participant/xr_participant/enroll.js','/participant/xr_participant/app.js','/participant/xr_participant/style.css','/participant/xr_participant/vendor/cloudxr.js'):
                with opener.open('https://10.31.60.196:19444'+path,timeout=5) as response:
                    body=response.read(); assert response.status==200 and body
                    record['http'].append(dict(path=path,status=response.status,bytes=len(body),sha256=hashlib.sha256(body).hexdigest()))
            with socket.create_connection(('10.31.60.196',19443),timeout=5) as raw:
                with context.wrap_socket(raw,server_hostname='10.31.60.196') as secured: record['wss_tls']=secured.version()
            config=json.loads((run/'interface.json').read_text(encoding='utf8')); control=json.loads((run/'control.json').read_text(encoding='utf8'))
            secrets=(config['enrollment_proof'],control['grant'])
            assert all(s not in record['participant_url'] for s in secrets)
            record['credential_properties']=dict(distinct=secrets[0]!=secrets[1],proof_length=len(secrets[0]),grant_length=len(secrets[1]),not_in_url=True,expires_at=ready[-1]['facts']['expires_at'])
            assert secrets[0]!=secrets[1] and all(len(s)==43 for s in secrets)
            return kit,run,secrets
        assert proc.poll() is None,'launcher exited before readiness'
        time.sleep(.1)
    raise AssertionError('readiness timeout')
def wait_stopped(proc,receipt,record,label,kit,run,sentinel,close=True):
    began=time.time(); observations=[]; images=[]; last_sample=0
    while time.time()-began<(130 if record['mode']=='timer' else 65):
        current=events(receipt); copy_live(run,label)
        if time.time()-last_sample>=.75:
            last_sample=time.time(); observed=windows({kit})
            observations.append(dict(at=last_sample,windows=[dict(pid=p,title=t) for _,p,t in observed],kit_alive=psutil.pid_exists(kit),sentinel_alive=sentinel.poll() is None))
            if any(e['state']=='stopping' for e in current):
                images.extend(screenshot({kit},label+'_shutdown_'+str(len(observations))))
        if any(e['state']=='error' for e in current): raise AssertionError(current[-1])
        if any(e['state']=='stopped' for e in current): break
        time.sleep(.1)
    else: raise AssertionError('owned stop timeout')
    stop_event=next(e for e in current if e['state']=='stopping')
    stopped_event=next(e for e in current if e['state']=='stopped')
    record.update(shutdown_seconds=time.time()-began,cleanup_seconds=stopped_event['observed_at']-stop_event['observed_at'],shutdown_observations=observations,shutdown_images=images)
    assert record['cleanup_seconds']<=45,'owned shutdown exceeded profile bound'
    assert not psutil.pid_exists(kit),'owned Kit remains'
    assert sentinel.poll() is None,'unrelated sentinel affected'
    record['listeners_after']=listeners(); assert not record['listeners_after'],'owned listener remains'
    assert not (RUNS/'launcher.lease.json').exists() and not run.exists(),'private lease/run retained'
    if close and proc.poll() is None: close_gui(proc)
    proc.wait(timeout=8); assert proc.returncode==0
    record.update(launcher_exit_code=proc.returncode,owned_cleanup=True,human_dialog_actions=0,qa_native_window_actions=0,sentinel_alive_after=True)
def main():
    label=sys.argv[1]; mode=sys.argv[2] if len(sys.argv)>2 else 'close'
    assert hashlib.sha256(EXE.read_bytes()).hexdigest()==EXPECTED
    assert not (RUNS/'launcher.lease.json').exists()
    oldlogs={p:p.stat().st_mtime_ns for p in LOGS.rglob('*.log')}
    before_scene=hashlib.sha256((ROOT/'scenes/highway_v4_physics.usda').read_bytes()).hexdigest()
    sentinel=subprocess.Popen([sys.executable,'-c','import sys; sys.stdin.buffer.read()'],stdin=subprocess.PIPE,creationflags=subprocess.CREATE_NO_WINDOW)
    proc,receipt=spawn(label,timer=90 if mode=='timer' else 180)
    record=dict(label=label,mode=mode,started_at=time.time(),exe_sha256=EXPECTED,bootstrap_pid=proc.pid,sentinel_pid=sentinel.pid,path='C:/Windows/System32',cwd=str(PRIVATE/'test-temp'),scene_sha256_before=before_scene)
    error=None; kit=None; run=None; secret_values=()
    try:
        kit,run,secret_values=wait_ready(proc,receipt,record,label,sentinel)
        if mode=='close': close_gui(proc)
        if mode=='natural':
            with (run/'stop.json').open('x',encoding='utf8') as stream: json.dump(dict(run_id=run.name,pid=kit),stream)
        if mode=='second':
            second,second_receipt=spawn(label+'_second',timer=90)
            deadline=time.time()+55
            while time.time()<deadline:
                second_events=events(second_receipt)
                if any(e['state']=='error' for e in second_events): break
                time.sleep(.1)
            assert second_events[-1]['facts']['code']=='busy',second_events
            assert not any(e['state']=='kit_started' for e in second_events)
            (OUT/(label+'_second_gui.json')).write_text(json.dumps(dict(gui=True,events=second_events),indent=2)+'\n',encoding='utf8')
            close_gui(second); second.wait(timeout=8)
            assert psutil.pid_exists(kit) and private_run()==run and not copy_live(run,label)['failed']
            record['second_instance_rejected']=True
            with (run/'stop.json').open('x',encoding='utf8') as stream: json.dump(dict(run_id=run.name,pid=kit),stream)
            record['early_owned_exit_trigger']='exact private owned stop marker; GUI not cancelled'
        wait_stopped(proc,receipt,record,label,kit,run,sentinel,close=mode!='close')
    except Exception as exc:
        error=str(exc); record['failure']=error; copy_live(run or private_run(),label)
        if kit is None:
            found=[e['facts']['pid'] for e in events(receipt) if e['state']=='kit_started']
            kit=found[-1] if found else None
        # Let app's owned shutdown finish; never force-kill or answer native prompts.
        if proc.poll() is None:
            try: close_gui(proc)
            except Exception: pass
        until=time.time()+50
        while proc.poll() is None and time.time()<until:
            copy_live(run or private_run(),label); time.sleep(.2)
        record.update(kit_pid=kit,kit_alive_at_failure_end=psutil.pid_exists(kit) if kit else False,launcher_alive_at_failure_end=proc.poll() is None)
    finally:
        if receipt.exists(): shutil.copyfile(receipt,OUT/(label+'_gui.json'))
        record['raw_logs']=[]; record['native_log_flags']={}
        for path in LOGS.rglob('*.log'):
            if path not in oldlogs or path.stat().st_mtime_ns!=oldlogs[path]:
                target=OUT/(label+'_'+path.name); shutil.copyfile(path,target); record['raw_logs'].append(str(target))
                if path.name.startswith('kit_'):
                    text=target.read_text(encoding='utf8',errors='replace')
                    record['native_log_flags']=dict(shutdown_cancelled='Shutdown cancellation was requested' in text or 'Shutdown attempt was cancelled' in text,approved_scene_open='highway_v4_physics.usda opened successfully' in text,has_start_trial='[LLM-PDA M8] START' in text,secret_values_absent=all(s not in text for s in secret_values))
                    if record['native_log_flags']['shutdown_cancelled'] or not record['native_log_flags']['secret_values_absent']:
                        error=error or 'unexpected shutdown cancellation or secret in native log'; record['failure']=error
        record['scene_sha256_after']=hashlib.sha256((ROOT/'scenes/highway_v4_physics.usda').read_bytes()).hexdigest()
        if record['scene_sha256_after']!=before_scene: error=error or 'saved scene changed'; record['failure']=error
        record['sentinel_alive_final']=sentinel.poll() is None
        sentinel.stdin.close(); sentinel.wait(timeout=5)
        record['passed']=error is None
        (OUT/(label+'_result.json')).write_text(json.dumps(record,indent=2)+'\n',encoding='utf8')
        print(json.dumps({k:record.get(k) for k in ('label','passed','failure','participant_url','ready_seconds','shutdown_seconds','native_status','native_log_flags','owned_cleanup')}),flush=True)
    return 0 if error is None else 1
if __name__=='__main__': sys.exit(main())
