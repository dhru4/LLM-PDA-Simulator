import ctypes,hashlib,json,os,shutil,socket,ssl,subprocess,sys,time,urllib.request
from ctypes import wintypes
from pathlib import Path
import psutil
from PIL import ImageGrab
ROOT=Path('D:/ov/LLM-PDA-Simulator'); OUT=Path(__file__).resolve().parent
PRIVATE=Path('C:/Users/Dhru/AppData/Local/Packages/OpenAI.Codex_2p2nqsd0c76g0/LocalCache/Local/LLMPDA/XR-Task8')
EXE=Path('D:/ov/XR Demo/LLM-PDA-XR-Demo.exe'); RUNS=PRIVATE/'runs'; EXPECTED='b57a2cf4dfb8f202c2f72be85ef245cd9c427dc5bbf52451b3d430b021dadf63'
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
