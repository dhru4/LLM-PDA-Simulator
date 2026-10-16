import ast,ctypes,hashlib,importlib.util,json,sys,time
from pathlib import Path
from unittest import mock
from watcher_contract import qualify
from shared_read import open_shared,read_json,K
from ctypes import wintypes as w
ROOT=Path.cwd();OUT=Path(__file__).resolve().parent;sys.path.insert(0,str(ROOT/'tools'))
import xr_demo_runtime as runtime,xr_demo_launcher as gui
spec=importlib.util.spec_from_file_location('candidate_bootstrap',ROOT/'tools/xr_demo_kit_bootstrap.py');bootstrap=importlib.util.module_from_spec(spec);spec.loader.exec_module(bootstrap)
d=OUT/('observer_fixtures_'+str(time.time_ns()));d.mkdir()
def old_handle_json(handle):
    buf=ctypes.create_string_buffer(65536);count=w.DWORD();assert K.ReadFile(handle,buf,len(buf),ctypes.byref(count),None)
    return json.loads(buf.raw[:count.value])
bootstrap.publish(d,{'old':True});h=open_shared(d/'status.json')
try:
    bootstrap.publish(d,{'new':True})
    assert old_handle_json(h)=={'old':True} and read_json(d/'status.json')=={'new':True} and runtime.read_live_json(d/'status.json')=={'new':True}
finally:K.CloseHandle(h)
window=gui.DemoWindow.__new__(gui.DemoWindow);window.diagnostic_output=d/'gui.json';window.history=[];window.generation=1
window.record('waiting',{'url':'https://192.168.137.1:19444/participant/enroll'})
h=open_shared(d/'gui.json')
try:
    window.record('stopping',{'reason':'operator_stop','grant':'S'*43,'proof':'P'*43},1)
    assert old_handle_json(h)['events'][-1]['state']=='waiting'
    actual=read_json(d/'gui.json');assert actual['events'][-1]['facts']=={'reason':'operator_stop'} and actual['events'][-1]['generation']==1
    assert 'S'*43 not in json.dumps(actual) and 'P'*43 not in json.dumps(actual)
finally:K.CloseHandle(h)
negative=d/'ordinary.json';negative.write_text('{}',encoding='utf8');temp=d/'ordinary.tmp';temp.write_text('{"new":true}',encoding='utf8')
with negative.open('rb'):
    try:runtime.replace_snapshot(temp,negative)
    except OSError as error:assert error.winerror in (5,32)
    else:raise AssertionError('ordinary reader must deny candidate replacement')
assert temp.exists() and json.loads(negative.read_text())=={}
with mock.patch.object(bootstrap,'publish',side_effect=OSError('fixed fixture')):
    try:bootstrap.report_failure(d,'a'*32,'observations')
    except OSError:pass
    else:raise AssertionError('failed publication must remain terminal')
assert read_json(d/'bootstrap-diagnostic.json')['failed'] is True and read_json(d/'bootstrap-diagnostic.json')['phase']=='observations'
for name,raw in [('malformed',b'{'),('size',b'x'*1048577)]:
    p=d/(name+'.json');p.write_bytes(raw)
    try:read_json(p)
    except (ValueError,UnicodeError,runtime.LaunchError):pass
    else:raise AssertionError('reader negative failed')
    p.replace(d/(name+'-closed.json'))
for p in OUT.glob('*.py'):ast.parse(p.read_text(encoding='utf8'))
value={'passed':True,'watcher':qualify(),'candidate_bootstrap_publish_held_share7_old_or_new':True,'actual_GUI_record_held_share7_old_or_new':True,'candidate_runtime_reader_new_snapshot':True,'ordinary_reader_denied_no_fallback':True,'failure_diagnostic_precedes_failed_publish':True,'observer_bounded_close_failure_negatives':True,'all_harness_files_parse':True,'native_launches':0,'reader_sharing_flags':7,'candidate_source_hashes':{n:hashlib.sha256((ROOT/'tools'/n).read_bytes()).hexdigest() for n in ('xr_demo_runtime.py','xr_demo_launcher.py','xr_demo_kit_bootstrap.py')}}
(OUT/'watcher_qualification.json').write_text(json.dumps(value,indent=2)+'\n',encoding='utf8')
print('Actual candidate bootstrap.publish + GUI.record under held share7, old/new completeness, original runtime reader, denied ordinary reader, failure-first and observer negatives PASS')
