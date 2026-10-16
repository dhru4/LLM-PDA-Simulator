"""Exact status replacement pair, positive/negative disposable Windows cases."""
import ctypes
from ctypes import wintypes as w
import json
from pathlib import Path

K=ctypes.WinDLL('kernel32',use_last_error=True)
K.CreateFileW.argtypes=[w.LPCWSTR,w.DWORD,w.DWORD,ctypes.c_void_p,w.DWORD,w.DWORD,w.HANDLE];K.CreateFileW.restype=w.HANDLE
K.ReplaceFileW.argtypes=[w.LPCWSTR,w.LPCWSTR,w.LPCWSTR,w.DWORD,ctypes.c_void_p,ctypes.c_void_p];K.ReplaceFileW.restype=w.BOOL
K.ReadFile.argtypes=[w.HANDLE,ctypes.c_void_p,w.DWORD,ctypes.POINTER(w.DWORD),ctypes.c_void_p];K.ReadFile.restype=w.BOOL
K.CloseHandle.argtypes=[w.HANDLE];K.CloseHandle.restype=w.BOOL
base=Path(__file__).parent/'native-share-pair';base.mkdir(exist_ok=False)
rows=[]
for index,shared in enumerate((False,True)):
    dest,source=base/f'{index}-status.json',base/f'{index}-status.tmp'
    dest.write_text('{"version":1}',encoding='utf8');source.write_text('{"version":2}',encoding='utf8')
    ordinary=None
    if shared:
        handle=K.CreateFileW(str(dest),0x80000000,7,None,3,0x80,None)
        assert handle!=ctypes.c_void_p(-1).value
    else:ordinary=dest.open('r',encoding='utf8')
    try:
        succeeded=bool(K.ReplaceFileW(str(dest),str(source),None,0,None,None))
        record=dict(reader='share7' if shared else 'ordinary_python',succeeded=succeeded,winerror=None if succeeded else ctypes.get_last_error())
        if shared:
            buffer=ctypes.create_string_buffer(1024);count=w.DWORD()
            assert K.ReadFile(handle,buffer,len(buffer),ctypes.byref(count),None)
            record['retained_reader_snapshot']=json.loads(buffer.raw[:count.value])
    finally:
        if ordinary:ordinary.close()
        else:K.CloseHandle(handle)
    record['new_reader_snapshot']=json.loads(dest.read_text(encoding='utf8'));rows.append(record)
source=base/'initial.tmp';dest=base/'initial.json';source.write_text('{"initial":true}',encoding='utf8');source.replace(dest)
result=dict(disposable_research_files_only=True,pairs=rows,initial_no_destination_publish_succeeded=json.loads(dest.read_text())=={'initial':True})
assert rows[0]['succeeded'] is False and rows[1]['succeeded'] is True
assert rows[1]['retained_reader_snapshot']=={'version':1} and rows[1]['new_reader_snapshot']=={'version':2}
Path(__file__).with_suffix('.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf8');print(json.dumps(result))
