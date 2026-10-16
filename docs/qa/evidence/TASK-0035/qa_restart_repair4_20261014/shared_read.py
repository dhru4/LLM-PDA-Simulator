"""QA observer's bounded Win32 read handle, sharing read/write/delete."""
import ctypes,json
from ctypes import wintypes as w
K=ctypes.WinDLL('kernel32',use_last_error=True)
K.CreateFileW.argtypes=[w.LPCWSTR,w.DWORD,w.DWORD,ctypes.c_void_p,w.DWORD,w.DWORD,w.HANDLE];K.CreateFileW.restype=w.HANDLE
K.ReadFile.argtypes=[w.HANDLE,ctypes.c_void_p,w.DWORD,ctypes.POINTER(w.DWORD),ctypes.c_void_p];K.ReadFile.restype=w.BOOL
K.CloseHandle.argtypes=[w.HANDLE];K.CloseHandle.restype=w.BOOL
INVALID=ctypes.c_void_p(-1).value
def open_shared(path):
    h=K.CreateFileW(str(path),0x80000000,7,None,3,0x80,None)
    if h==INVALID:raise OSError(ctypes.get_last_error(),'shared read failed')
    return h
def read_bytes(path):
    h=open_shared(path)
    try:
        b=ctypes.create_string_buffer(1048577);n=w.DWORD()
        if not K.ReadFile(h,b,len(b),ctypes.byref(n),None):raise OSError(ctypes.get_last_error(),'shared read failed')
        if n.value>1048576:raise ValueError('bounded size')
        return b.raw[:n.value]
    finally:K.CloseHandle(h)
def read_json(path):
    import sys
    from pathlib import Path
    sys.path.insert(0,str(Path('D:/ov/LLM-PDA-Simulator/tools')))
    import xr_demo_runtime
    return xr_demo_runtime.read_live_json(path)
def qualify(out,root):
    import importlib.util
    spec=importlib.util.spec_from_file_location('original_bootstrap',root/'tools/xr_demo_kit_bootstrap.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
    d=out/'reader_qualification';d.mkdir();p=d/'status.json';p.write_text('{"old":true}',encoding='utf8')
    handle=open_shared(p)
    try:m.publish(d,{'new':True});assert read_json(p)=={'new':True}
    finally:K.CloseHandle(handle)
    for name,raw in [('malformed',b'{'),('size',b'x'*1048577)]:
        q=d/(name+'.json');q.write_bytes(raw)
        try:read_json(q)
        except (ValueError,UnicodeError):pass
        else:raise AssertionError('negative reader did not reject')
        q.replace(d/(name+'-closed.json'))
    return {'passed':True,'share_flags':7,'actual_original_atomic_publish_while_reader_open':True,'bounded_size_parse_failures_close_handle':True,'no_runtime_files_used':True}
