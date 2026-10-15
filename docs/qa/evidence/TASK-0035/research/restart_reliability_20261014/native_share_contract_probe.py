"""Qualify actual Windows file replacement only in new disposable research files."""
import ctypes
from ctypes import wintypes as w
import json
from pathlib import Path

K = ctypes.WinDLL('kernel32', use_last_error=True)
K.CreateFileW.argtypes = [w.LPCWSTR,w.DWORD,w.DWORD,ctypes.c_void_p,w.DWORD,w.DWORD,w.HANDLE]
K.CreateFileW.restype = w.HANDLE
K.CloseHandle.argtypes = [w.HANDLE]; K.CloseHandle.restype = w.BOOL
K.MoveFileExW.argtypes = [w.LPCWSTR,w.LPCWSTR,w.DWORD]; K.MoveFileExW.restype = w.BOOL
K.ReplaceFileW.argtypes = [w.LPCWSTR,w.LPCWSTR,w.LPCWSTR,w.DWORD,ctypes.c_void_p,ctypes.c_void_p]
K.ReplaceFileW.restype = w.BOOL
INVALID = ctypes.c_void_p(-1).value
base = Path(__file__).parent / 'native-share-contract'
base.mkdir(exist_ok=False)
rows = []
for index, (kind, access) in enumerate((('path_replace',0x80000000), ('MoveFileExW',0x80000000),
        ('ReplaceFileW',0x80000000), ('path_replace_read_delete',0x80010000))):
    dest, source = base/f'{index}-dest.json', base/f'{index}-source.json'
    dest.write_text('{"old":true}',encoding='utf8'); source.write_text('{"new":true}',encoding='utf8')
    handle = K.CreateFileW(str(dest),access,7,None,3,0x80,None)
    assert handle != INVALID, ctypes.get_last_error()
    record = dict(kind=kind,access=access,share=7)
    try:
        try:
            if kind.startswith('path_replace'):
                source.replace(dest); ok = True
            elif kind == 'MoveFileExW':
                ok = bool(K.MoveFileExW(str(source),str(dest),1))
            else:
                ok = bool(K.ReplaceFileW(str(dest),str(source),None,0,None,None))
            record.update(succeeded=ok,winerror=None if ok else ctypes.get_last_error())
        except OSError as error:
            record.update(succeeded=False,winerror=error.winerror,exception_class=type(error).__name__)
    finally:
        K.CloseHandle(handle)
    record['destination_complete_json'] = json.loads(dest.read_text(encoding='utf8'))
    rows.append(record)
result=dict(no_native_app_or_runtime_actions=True,rows=rows)
Path(__file__).with_suffix('.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf8')
print(json.dumps(result))
