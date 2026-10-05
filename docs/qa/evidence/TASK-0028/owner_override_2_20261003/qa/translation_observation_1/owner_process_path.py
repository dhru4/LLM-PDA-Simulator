"""Public Windows limited-information process path query; no process mutation."""
import ctypes,json,sys
from ctypes import wintypes
def read_path(pid):
    api=ctypes.WinDLL('kernel32',use_last_error=True)
    api.OpenProcess.argtypes=[wintypes.DWORD,wintypes.BOOL,wintypes.DWORD];api.OpenProcess.restype=wintypes.HANDLE
    api.QueryFullProcessImageNameW.argtypes=[wintypes.HANDLE,wintypes.DWORD,wintypes.LPWSTR,ctypes.POINTER(wintypes.DWORD)];api.QueryFullProcessImageNameW.restype=wintypes.BOOL
    api.CloseHandle.argtypes=[wintypes.HANDLE];api.CloseHandle.restype=wintypes.BOOL
    handle=api.OpenProcess(0x1000,False,pid)
    record={'pid':pid,'api':'OpenProcess(PROCESS_QUERY_LIMITED_INFORMATION)/QueryFullProcessImageNameW','path':None,'winerror':None,'handle_closed':False}
    if not handle:record['winerror']=ctypes.get_last_error();return record
    try:
        buffer=ctypes.create_unicode_buffer(32768);length=wintypes.DWORD(len(buffer))
        if api.QueryFullProcessImageNameW(handle,0,buffer,ctypes.byref(length)):record['path']=buffer.value
        else:record['winerror']=ctypes.get_last_error()
    finally:record['handle_closed']=bool(api.CloseHandle(handle))
    return record
if __name__=='__main__':print(json.dumps(read_path(int(sys.argv[1]))))
