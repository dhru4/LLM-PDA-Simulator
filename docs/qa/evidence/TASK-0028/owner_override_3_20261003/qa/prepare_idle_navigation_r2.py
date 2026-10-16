"""File-only minimal successor: exact installed direct public pre-sync binding."""
import ast
import difflib
import hashlib
import json
from pathlib import Path
import shutil

BASE=Path(__file__).resolve().parent
OLD=BASE/'idle_navigation_diagnostic_1'
NEW=BASE/'idle_navigation_diagnostic_2'
DESIGN=BASE.parent/'research/idle-navigation-controlled-design-r3.md'
EXPECTED='9d7ff472b1cebea1de3c10faa703dad67a35c9688943b0566b29c351f76e1223'
assert hashlib.sha256(DESIGN.read_bytes()).hexdigest()==EXPECTED
NEW.mkdir(exist_ok=False)
prior=json.loads((OLD/'preparation_checkpoint.json').read_text())
for row in prior['files']:
    path=Path(row['path'])
    assert hashlib.sha256(path.read_bytes()).hexdigest()==row['sha256']
    if path.name=='meta_visible_probe.prepared_optional_residuals.py':continue
    shutil.copyfile(path,NEW/path.name)
shutil.copyfile(OLD/'reference_reuse_receipt.json',NEW/'reference_reuse_receipt.json')

probe=NEW/'meta_visible_probe.py'
text=probe.read_text()
text=text.replace('from zero_navigation_probe import ZeroNavigationProbe',
    'from zero_navigation_probe import ZeroNavigationProbe\nfrom omni.kit.xr.core import XRCoreEventType',1)
old="""        refresh=ZeroNavigationProbe(core,owner,openxr,context,stage,carry.DRIVER,
            carb.events.type_from_string('xr.pre_sync_update'),'TASK0028_QA_PRESYNC_ZERO_'+RUN,fixture_begin+240)"""
new="""        timing_members={name:getattr(XRCoreEventType,name) for name in
            ('pre_sync_update','post_sync_update','post_layer_update','post_device_events_update')}
        timing_receipt={name:{'python_type':type(value).__module__+'.'+type(value).__qualname__,
            'value':value if type(value) is int else None,'declared_int_supported':type(value) is int}
            for name,value in timing_members.items()}
        emit('current_public_timing_members',timing_receipt)
        if not all(type(value) is int for value in timing_members.values()):
            STATE['current_event_phase']='NOT_EXECUTED_UNSUPPORTED_PUBLIC_MEMBER_TYPE'
            raise RuntimeError('Current declared public timing member is not an int; no conversion/fallback')
        if any(timing_members['pre_sync_update']==value for name,value in timing_members.items()
                if name!='pre_sync_update'):
            STATE['current_event_phase']='NOT_EXECUTED_PRE_SYNC_ALIAS'
            raise RuntimeError('Current pre-sync member aliases another timing phase; no scheduling')
        refresh=ZeroNavigationProbe(core,owner,openxr,context,stage,carry.DRIVER,
            XRCoreEventType.pre_sync_update,'TASK0028_QA_PRESYNC_ZERO_'+RUN,fixture_begin+240)"""
assert text.count(old)==1
probe.write_text(text.replace(old,new),encoding='utf-8')

helper=NEW/'zero_navigation_probe.py'
text=helper.read_text().replace('Root r2 authority.','Root r3 authority.',1)
text=text.replace('        self.name,self.deadline=name,deadline',
    "        if type(event_type) is not int:raise ValueError('Public pre-sync member must be declared int; no conversion')\n"
    '        self.event_type=event_type\n'
    '        self.first_event_type=self.last_event_type=None\n'
    '        self.name,self.deadline=name,deadline',1)
text=text.replace('event_type,self.on_event,order=0,name=name','event_type,self.on_event,order=-1,name=name',1)
text=text.replace('        # Do not inspect/retain event or payload. One call per eligible delivery.',
    '        # Read only primitive public event.type; never retain event/payload.\n'
    '        # One all-zero call per eligible delivery.',1)
text=text.replace('        if not self.enabled:return',
    "        actual_type=event.type\n"
    "        receipt={'python_type':type(actual_type).__module__+'.'+type(actual_type).__qualname__,\n"
    "                 'value':actual_type if type(actual_type) is int else None}\n"
    '        if self.first_event_type is None:self.first_event_type=receipt\n'
    '        self.last_event_type=receipt\n'
    '        if not self.enabled:return\n'
    '        if type(actual_type) is not int or actual_type!=self.event_type:\n'
    "            self.enabled=False;self.error={'type':'UnsupportedEventType','message':'Delivered public type unsupported/mismatched; no conversion'};return",1)
text=text.replace("'phase_literal':'xr.pre_sync_update','order_requested':0,",
    "'phase_member':'XRCoreEventType.pre_sync_update','order_requested':-1,\n"
    "                'public_member':{'python_type':type(self.event_type).__module__+'.'+type(self.event_type).__qualname__,'value':self.event_type},\n"
    "                'first_event_type':self.first_event_type,'last_event_type':self.last_event_type,",1)
helper.write_text(text,encoding='utf-8')

for filename in ('meta_visible_probe.py','zero_navigation_probe.py','run_meta_visible.py'):
    path=NEW/filename
    ast.parse(path.read_text(),filename=str(path))
    delta=''.join(difflib.unified_diff((OLD/filename).read_text().splitlines(True),path.read_text().splitlines(True),
        fromfile='diagnostic1/'+filename,tofile='diagnostic2/'+filename))
    (NEW/(filename+'.diff')).write_text(delta,encoding='utf-8')
files=[{'path':str(path),'sha256':hashlib.sha256(path.read_bytes()).hexdigest()}
       for path in sorted(NEW.glob('*.py'))]
checkpoint={**prior,'design_sha256':EXPECTED,'files':files,
    'source_reuse_receipt':str(NEW/'reference_reuse_receipt.json'),
    'launch_command':[prior['launch_command'][0],'-B',str(NEW/'run_meta_visible.py'),prior['launch_command'][3]],
    'scope':'Unchanged failed-XR-on-only diagnostic; direct public pre-sync member/order-1/type receipt only',
    'head_relative_residuals':'Not added; existing detached matrices only',
    'predecessor_signed_result':str(OLD/'runs/20261004T043854428024Z-8d45c61d5966421d9e0a30a3669922c4/signed_diagnostic_result.json')}
(NEW/'preparation_checkpoint.json').write_text(json.dumps(checkpoint,indent=2),encoding='utf-8')
print(json.dumps({'status':'PREPARATION_ONLY_AST_PASS_NO_NATIVE','directory':str(NEW),
    'changed_files':[row for row in files if Path(row['path']).name in ('meta_visible_probe.py','zero_navigation_probe.py','run_meta_visible.py')]}))
