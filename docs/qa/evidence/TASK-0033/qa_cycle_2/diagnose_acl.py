import json,os,sys,uuid,subprocess,ctypes
from ctypes import wintypes
from pathlib import Path
ROOT=Path.cwd(); OUT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'tools'))
import xr_demo_runtime as rt
private=Path('C:/Users/Dhru/AppData/Local/Packages/OpenAI.Codex_2p2nqsd0c76g0/LocalCache/Local/LLMPDA/XR-Task8')
facts=[]
def inspect(path):
    try: rt.private_acl(path); outcome='PASS'
    except rt.LaunchError as e: outcome=e.code
    adv=ctypes.WinDLL('advapi32'); kernel=ctypes.WinDLL('kernel32'); pointer=ctypes.c_void_p
    adv.GetNamedSecurityInfoW.argtypes=[wintypes.LPWSTR,wintypes.DWORD,wintypes.DWORD,ctypes.POINTER(pointer),pointer,ctypes.POINTER(pointer),pointer,ctypes.POINTER(pointer)]
    adv.ConvertSidToStringSidW.argtypes=[pointer,ctypes.POINTER(wintypes.LPWSTR)]
    adv.GetAce.argtypes=[pointer,wintypes.DWORD,ctypes.POINTER(pointer)]; kernel.LocalFree.argtypes=[pointer]
    def sid(value):
        text=wintypes.LPWSTR(); assert adv.ConvertSidToStringSidW(value,ctypes.byref(text))
        result=text.value; kernel.LocalFree(ctypes.cast(text,pointer)); return result
    owner,dacl,descriptor=pointer(),pointer(),pointer()
    assert adv.GetNamedSecurityInfoW(str(path),1,5,ctypes.byref(owner),None,ctypes.byref(dacl),None,ctypes.byref(descriptor))==0
    entries=[]
    for i in range(ctypes.c_ushort.from_address(dacl.value+4).value):
        ace=pointer(); assert adv.GetAce(dacl,i,ctypes.byref(ace))
        kind=ctypes.c_ubyte.from_address(ace.value).value
        entries.append(dict(kind=kind,flags=ctypes.c_ubyte.from_address(ace.value+1).value,sid=sid(pointer(ace.value+8)) if kind in (0,1) else None))
    facts.append(dict(path=str(path),private_acl=outcome,owner_sid=sid(owner),aces=entries)); kernel.LocalFree(descriptor)
p=rt.load_profile('D:/ov/XR Demo/LLMPDA-XR-Demo.profile.json')
config=rt.read_json(p['interface_template']); control=rt.read_json(config['control_config'])
for path in [private,Path(p['run_root']),Path(p['interface_template']),Path(config['control_config']),*[Path(obj[key]) for obj in (config,control) for key in ('certificate','private_key')]]: inspect(path)
probe=Path(p['run_root'])/('qa-acl-probe-'+uuid.uuid4().hex)
try: probe.mkdir(mode=0o700); inspect(probe)
finally: probe.rmdir()
(OUT/'acl_diagnosis.json').write_text(json.dumps(facts,indent=2)+'\n')
print(json.dumps([dict(path=row['path'],private_acl=row['private_acl']) for row in facts]))
