"""Finite public package admission evidence; no extension or settings mutation."""
import hashlib
import json
from pathlib import Path
import re
import time
import tomllib

RENDERER='omni.kit.scene_view.xr'
ARCHIVE_ID='omni.kit.scene_view.xr-1.0.4+00c488ae.wx64.r.cp312'
RUNTIME_ID='omni.kit.scene_view.xr-1.0.4+wx64.r.cp312'
PEERS=('omni.hydra.usdrt_delegate','omni.kit.viewport.registry','omni.kit.viewport.utility','omni.ui','omni.ui.scene','omni.usd','usdrt.scenegraph')
ERRORS={'AssertionError','KeyError','TypeError','ValueError','RuntimeError','OSError','PermissionError','FileNotFoundError'}
PROFILE_RULES={
 '/app/hydra/renderSettings/saveUsdAttributes':{'required':False,'source':'launch_xr_interface CLI and pinned XR app'},
 '/xr/persistence/enabled':{'required':False,'source':'launch_xr_interface CLI'},
 '/xr/system/openxr/runtime':{'required':None,'source':'existing MediaOwner sets cloudxr-webrtc after scene admission; observer verifies'},
}

class AdmissionError(RuntimeError):pass

def digest(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def atomic(path,value):
    data=json.dumps(value,ensure_ascii=True,separators=(',',':')).encode('utf-8')
    if len(data)>128*1024:raise AdmissionError('receipt_bound')
    temporary=path.with_suffix(path.suffix+'.tmp');temporary.write_bytes(data)
    deadline=time.monotonic()+.5
    for attempt in range(6):
        try:temporary.replace(path);return
        except PermissionError:
            if attempt==5 or time.monotonic()+.05>deadline:raise
            time.sleep(.05)

def read_completion(out):
    """Do not open the progress receipt before the writer's completion marker."""
    marker=out/'package_admission_complete.json'
    if not marker.exists():return None
    try:
        if marker.stat().st_size>1024:raise ValueError('marker_bound')
        value=json.loads(marker.read_text())
        if type(value) is not dict or value.get('complete') is not True or type(value.get('passed')) is not bool or type(value.get('receipt_written')) is not bool:
            raise ValueError('marker_schema')
        if not value['passed']:return {'passed':False}
        receipt=out/'native_package_admission.json'
        if not value['receipt_written'] or receipt.stat().st_size>128*1024:raise ValueError('receipt_bound')
        recorded=json.loads(receipt.read_text())
        if type(recorded) is not dict or recorded.get('passed') is not True:raise ValueError('receipt_schema')
        return {'passed':True}
    except (OSError,ValueError,TypeError):return {'passed':False}

def operand(value,kind):
    if kind=='bool':return value if type(value) is bool else None
    if type(value) is not str or not value or any(ord(c)<32 for c in value):return None
    limit={'id':192,'path':1024,'file':256,'sha':64}[kind]
    if len(value)>limit:return None
    if kind=='sha' and re.fullmatch('[0-9a-f]{64}',value) is None:return None
    if kind=='file' and (Path(value).is_absolute() or '..' in Path(value).parts):return None
    if kind=='path' and (not Path(value).is_absolute() or '://' in value):return None
    return value

class Checks:
    def __init__(self,path):self.path=Path(path);self.rows=[];self.failed=False
    def save(self,passed=None):atomic(self.path,{'passed':False if self.failed else passed,'utc':time.time(),'checks':self.rows})
    def check(self,package,operation,expected,actual,kind,*,predicate=None,error=None):
        if self.failed:raise AdmissionError('prior_failure')
        if len(self.rows)>=95:
            package=RENDERER;operation='receipt_bound';expected=actual=None;error='ValueError'
        safe=operand(actual,kind) if error is None else None
        wanted=operand(expected,kind)
        valid=error is None and safe is not None and wanted is not None
        passed=valid and (predicate(safe) if predicate else type(safe) is type(wanted) and safe==wanted)
        self.rows.append({'ordinal':len(self.rows)+1,'package':package,'operation':operation,
                          'expected':wanted,'actual':safe,'passed':bool(passed),
                          'failure':None if passed else ('api_error' if error else 'mismatch' if valid else 'invalid_operand'),
                          'error_name':error if error in ERRORS else 'OTHER' if error else None})
        self.failed=not passed;self.save()
        if not passed:raise AdmissionError('admission_failed')
        return safe
    def call(self,package,operation,expected,kind,read,**kwargs):
        try:actual=read()
        except Exception as error:return self.check(package,operation,expected,None,kind,error=type(error).__name__)
        return self.check(package,operation,expected,actual,kind,**kwargs)
    def failure(self,operation,error):
        if self.failed:
            self.save();return
        if not self.failed:
            try:self.check(RENDERER,operation,None,None,'id',error=type(error).__name__)
            except AdmissionError:pass

def package_checks(manager,renderer,packages,checks):
    def identity(name,expected):
        eid=checks.call(name,'enabled_id','nonempty_public_enabled_id','id',lambda:manager.get_enabled_extension_id(name),predicate=lambda value:bool(value))
        checks.call(name,'package_id',expected['id'],'id',lambda:manager.get_extension_dict(eid)['package/packageId'])
        expected_path=Path(expected['path']).resolve()
        path=checks.call(name,'resolved_path',str(expected_path),'path',lambda:resolved(manager.get_extension_path(eid)),predicate=lambda value:Path(value)==expected_path)
        return Path(path)
    if renderer['id']!=ARCHIVE_ID or renderer['registry_id']!=ARCHIVE_ID or renderer['runtime_id']!=RUNTIME_ID:
        raise AdmissionError('manual_archive_identity')
    path=identity(RENDERER,{'id':renderer['runtime_id'],'path':renderer['path']})
    if type(renderer['files']) is not dict or len(renderer['files'])!=42:raise AdmissionError('manifest_files')
    for relative,expected in renderer['files'].items():
        if operand(relative,'file') is None:raise AdmissionError('manifest_file')
        checks.call(RENDERER,'file:'+relative,expected,'sha',lambda p=path/relative:digest(p))
    def target():return tomllib.loads((path/'config/extension.gen.toml').read_text())['package']['target']
    for name,expected in (('config','release'),('python','cp312'),('platform','windows-x86_64')):
        checks.call(RENDERER,'archive_target:'+name,expected,'id',lambda key=name:target()[key]['0'])
    checks.call(RENDERER,'archive_target:kitHash_present',False,'bool',lambda:'kitHash' in target())
    for name in PEERS:
        expected=packages[name];path=identity(name,{'id':expected['id'],'path':expected['target']})
        checks.call(name,'config_sha256',expected['config_sha256'],'sha',lambda:digest(path/'config/extension.toml'))

def resolved(value):
    if operand(value,'path') is None:raise ValueError('invalid_operand')
    return str(Path(value).resolve())

def profile_snapshot(path):
    raw=Path(path).read_bytes()
    if len(raw)>4*1024*1024:raise AdmissionError('profile_bound')
    parsed=json.loads(raw);rows={}
    for key,rule in PROFILE_RULES.items():
        value=parsed
        for part in key.strip('/').split('/'):
            value=value.get(part) if type(value) is dict else None
        safe=value if type(value) is bool or value in ('cloudxr','cloudxr-webrtc','openxr') else None
        rows[key]={'present':value is not None,'value':safe,'valid_type':value is None or safe is not None,**rule}
    return {'raw_sha256':hashlib.sha256(raw).hexdigest(),'settings':rows,'historical_drift':'UNKNOWN','native_reuse_valid':False}

def effective_settings(settings,checks):
    result={}
    for key,rule in PROFILE_RULES.items():
        if rule['required'] is not None:
            result[key]=checks.call('launcher','effective:'+key,rule['required'],'bool',lambda:settings.get(key))
        else:
            value=settings.get(key);result[key]=value if value in ('cloudxr','cloudxr-webrtc','openxr',None) else 'OTHER'
    return result

class FailureDeadline:
    def __init__(self):self.first=None
    def observe(self,receipt,now):
        if type(receipt) is dict and receipt.get('passed') is False and self.first is None:self.first=now
        return self.first is not None and now-self.first>=30
    def terminate(self,process,identity,current,save):
        if current is None or any(current.get(key)!=identity.get(key) for key in ('ProcessId','CreationDate','ExecutablePath')) or identity.get('ProcessId')!=process.pid:
            save('failure_cleanup.json',{'identity_verified':False,'forced':False,'cleanup_pass':False});raise AdmissionError('identity')
        save('failure_cleanup.json',{'identity_verified':True,'forced':True,'cleanup_pass':False,'reason':'failed_admission_30s'})
        process.terminate();return process.wait(15)
