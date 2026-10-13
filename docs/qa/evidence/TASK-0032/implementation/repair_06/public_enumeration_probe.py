"""Approved StageB public OpenXR global enumeration only. Never creates an instance."""
from pathlib import Path
import ctypes as C
import datetime
import hashlib
import json
import os
import re
import struct
import sys
import time
import winreg

OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[5]
PRIVATE=ROOT/'logs/xr-task7-runtime-diagnostic'
TRUSTED_PYTHON=Path('C:/Users/Dhru/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe')
LOADER=PRIVATE/'extracted/native/x64/release/bin/openxr_loader.dll'
PINS={
 'OpenXR.Loader.1.1.63.nupkg':(1916162,'4e5a50a8807ef66f25180ff224e7d8150b594aa8ee4b07590f9ade55a8e98703'),
 'extracted/include/openxr/openxr.h':(694129,'17e8e334a7ad0c6933b31143330d4771010e393df5d5d9d08566eb15bb171a15'),
 'extracted/include/openxr/openxr_platform_defines.h':(4026,'7dc30ad27f1082a71f84f5f5adf10762558fc9fe57fdc7628d796d22be3b0dbe'),
 'extracted/native/x64/release/bin/openxr_loader.dll':(2671104,'66946ea6e9cc2649e299ec412521c5eafe56c635d05055097fe4db81e11932df'),
 'extracted/native/x64/release/lib/openxr_loader.lib':(14798,'18f49fd920c12020f0dfd293f1bff93cb0a9709752a67aa8bedd90bf951f0ffc')}
SOURCE_SHA='2e11b4133570e9c1d9fdfe665ef60e44bb5c0b43d626f3a993544ebe70df5ab1'
MANIFEST=Path('D:/MetaXR/meta_openxr_simulator.json')
RUNTIME=Path('D:/MetaXR/SIMULATOR.dll')
MANIFEST_SHA='cb2e72efae6cdbf8d4dff4c47d38f990d2bfb88da0d6e8c28af4bc8b50cfc52d'
RUNTIME_SHA='ee29a72c0f8ae78d0d6576b0c2409bb8ebe39832ebb7e1ad1313758c88e46891'
CAPABILITIES=('XR_EXT_win32_appcontainer_compatible','XR_EXT_hand_tracking','XR_EXT_hand_interaction','XR_MSFT_hand_interaction')

# Verbatim public field order/types from approved OpenXR1.1.63 core header.
# Default Microsoft x64 alignment; no custom packing.
class XrExtensionProperties(C.Structure):
    _fields_=[('type',C.c_int32),('next',C.c_void_p),('extensionName',C.c_char*128),('extensionVersion',C.c_uint32)]

class PreflightError(Exception): pass

def require(condition):
    if not condition: raise PreflightError()

def digest(path):
    h=hashlib.sha256()
    with path.open('rb') as stream:
        for chunk in iter(lambda:stream.read(1024*1024),b''):h.update(chunk)
    return h.hexdigest()

def emit_file(name,value):
    raw=(json.dumps(value,sort_keys=True,indent=2)+'\n').encode('ascii')
    require(len(raw)<=256*1024)
    with (OUT/name).open('xb') as output:output.write(raw);output.flush();os.fsync(output.fileno())

def pe_architecture(path):
    with path.open('rb') as source:
        start=source.read(64);require(start[:2]==b'MZ')
        offset=struct.unpack_from('<I',start,60)[0];require(64<=offset<=1024*1024)
        source.seek(offset);header=source.read(26)
    require(header[:4]==b'PE\0\0')
    machine=struct.unpack_from('<H',header,4)[0];magic=struct.unpack_from('<H',header,24)[0]
    require(machine==0x8664 and magic==0x20b)
    return dict(machine='0x8664',format='PE32+')

def environment_presence():
    keys=('XR_RUNTIME_JSON','XR_API_LAYER_PATH','XR_ENABLE_API_LAYERS','XR_DISABLE_API_LAYERS','XR_DISABLE_IMPLICIT_API_LAYERS')
    present={key:key in os.environ for key in keys}
    present['other_xr_runtime_or_layer_override']=any(key.upper().startswith('XR_') and ('RUNTIME' in key.upper() or 'LAYER' in key.upper()) and key not in keys for key in os.environ)
    return present

def runtime_identity():
    with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE,r'SOFTWARE\Khronos\OpenXR\1',0,winreg.KEY_READ|winreg.KEY_WOW64_64KEY) as key:
        value=winreg.QueryValueEx(key,'ActiveRuntime')[0]
    require(Path(value).resolve()==MANIFEST.resolve())
    manifest_hash=digest(MANIFEST);require(manifest_hash==MANIFEST_SHA)
    data=json.loads(MANIFEST.read_text(encoding='utf-8-sig'))
    library=Path(data['runtime']['library_path'])
    if not library.is_absolute():library=MANIFEST.parent/library
    require(library.resolve()==RUNTIME.resolve())
    runtime_hash=digest(RUNTIME);require(runtime_hash==RUNTIME_SHA)
    return dict(active_runtime=value,manifest_sha256=manifest_hash,dll=str(RUNTIME),dll_sha256=runtime_hash,pe=pe_architecture(RUNTIME))

def source_identity():
    path=OUT.parent/'repair_05/checkpoint-after.json';require(digest(path)==SOURCE_SHA)
    cp=json.loads(path.read_text(encoding='utf-8'));require(len(cp['files'])==51)
    require(all(digest(ROOT/name)==entry['sha256'] for name,entry in cp['files'].items()))
    return dict(files=51,checkpoint_sha256=SOURCE_SHA,unchanged=True)

def preflight():
    require(os.name=='nt' and Path(sys.executable).resolve()==TRUSTED_PYTHON.resolve())
    environment=environment_presence();require(not any(environment.values()))
    layout=dict(int32=C.sizeof(C.c_int32),uint32=C.sizeof(C.c_uint32),pointer=C.sizeof(C.c_void_p),size=C.sizeof(XrExtensionProperties),alignment=C.alignment(XrExtensionProperties),offsets={field:getattr(XrExtensionProperties,field).offset for field in ('type','next','extensionName','extensionVersion')})
    require(layout==dict(int32=4,uint32=4,pointer=8,size=152,alignment=8,offsets=dict(type=0,next=8,extensionName=16,extensionVersion=144)))
    files={}
    for name,(size,sha) in PINS.items():
        path=PRIVATE/name;require(path.stat().st_size==size and digest(path)==sha)
        files[name]=dict(bytes=size,sha256=sha)
    require(pe_architecture(LOADER)==dict(machine='0x8664',format='PE32+'))
    return dict(layout=layout,environment_override_presence=environment,files=files,runtime=runtime_identity(),source=source_identity(),python=dict(path=str(TRUSTED_PYTHON),sha256=digest(TRUSTED_PYTHON),version=sys.version.split()[0],bits=64),loader_search=dict(absolute_path=str(LOADER),flags='0x00000900',directories=['DLL load directory','System32']))

def enumerate_once():
    result=dict(status='preflight',calls=[],extensions=[],capabilities=None)
    try:
        facts=preflight()
        emit_file('stageb-child-identity.json',dict(pid=os.getpid(),parent_pid=os.getppid(),started_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),started_monotonic_ns=time.monotonic_ns(),python=facts['python'],preflight=facts))
        result['status']='loader_load'
        # Public WinDLL uses stdcall. Absolute target; dependencies search only
        # its directory and System32. No cwd/PATH/global search modification.
        library=C.WinDLL(str(LOADER),winmode=0x00000100|0x00000800)
        result['status']='public_export'
        enumerate_properties=library.xrEnumerateInstanceExtensionProperties
        enumerate_properties.argtypes=[C.c_char_p,C.c_uint32,C.POINTER(C.c_uint32),C.POINTER(XrExtensionProperties)]
        enumerate_properties.restype=C.c_int32
        count=C.c_uint32(0)
        result['status']='count_call'
        code=int(enumerate_properties(None,0,C.byref(count),None))
        result['calls'].append(dict(phase='count',result=code,count=count.value))
        if code!=0:result['status']='count_error';return result
        if not 1<=count.value<=512:result['status']='count_out_of_bounds';return result
        capacity=count.value;properties=(XrExtensionProperties*capacity)()
        for item in properties:item.type=2;item.next=None
        result['status']='array_call'
        code=int(enumerate_properties(None,capacity,C.byref(count),properties))
        result['calls'].append(dict(phase='array',result=code,count=count.value,capacity=capacity))
        if code!=0:result['status']='array_error';return result
        if count.value!=capacity:result['status']='count_changed';return result
        names=set();entries=[]
        for item in properties:
            require(item.type==2 and item.next is None)
            raw=C.string_at(C.addressof(item)+XrExtensionProperties.extensionName.offset,128)
            require(b'\0' in raw);raw=raw.split(b'\0',1)[0]
            require(0<len(raw)<=127 and re.fullmatch(rb'XR_[A-Za-z0-9_]+',raw) is not None)
            name=raw.decode('ascii');require(name not in names);names.add(name)
            entries.append(dict(name=name,version=item.extensionVersion))
        result.update(status='success',extensions=sorted(entries,key=lambda entry:entry['name']),capabilities={name:name in names for name in CAPABILITIES})
    except BaseException as error:
        # Never emit native/raw messages, stack, environment values or identity.
        kind=type(error).__name__
        result['failure_type']=kind if kind in {'PreflightError','OSError','AttributeError','ValueError','UnicodeDecodeError','MemoryError'} else 'OTHER'
        if isinstance(error,OSError) and type(error.winerror) is int:result['winerror']=error.winerror
    return result

if __name__=='__main__':
    result=enumerate_once()
    emit_file('stageb-result.json',result)
    sys.exit(0 if result['status']=='success' else 1)
