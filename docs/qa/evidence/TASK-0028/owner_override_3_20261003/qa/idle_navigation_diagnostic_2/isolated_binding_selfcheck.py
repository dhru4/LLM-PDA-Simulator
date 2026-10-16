"""Native-free check of type fail-closed receipt and exact zero arguments."""
import json
from pathlib import Path
from types import SimpleNamespace
from zero_navigation_probe import ZeroNavigationProbe

def stub():
    probe=object.__new__(ZeroNavigationProbe)
    probe.enabled=True;probe.in_call=False
    probe.deliveries=probe.attempts=probe.calls=0
    probe.first_delivery=probe.last_delivery=probe.first_call=probe.last_call=None
    probe.first_event_type=probe.last_event_type=None
    probe.event_type=73
    probe.error=probe.loss=None
    probe.guard=lambda:None
    arguments=[]
    probe.core=SimpleNamespace(schedule_apply_viewport_navigation=lambda *args:arguments.append(args))
    return probe,arguments

passed=[]
probe,args=stub();probe.on_event(SimpleNamespace(type=73))
assert args==[(0.0,0.0,0.0,0.0,0.0)] and probe.calls==probe.attempts==probe.deliveries==1
assert probe.first_event_type=={'python_type':'builtins.int','value':73}
passed.append('direct_integer_receipt_and_exact_zero_arguments')
for actual in (74,True,'73'):
    probe,args=stub();probe.on_event(SimpleNamespace(type=actual))
    assert args==[] and not probe.enabled and probe.error['type']=='UnsupportedEventType'
passed.append('mismatch_bool_and_string_no_conversion_no_call')
probe,args=stub();probe.guard=lambda:(_ for _ in ()).throw(ValueError('identity lost'))
probe.on_event(SimpleNamespace(type=73))
assert args==[] and not probe.enabled and probe.loss['type']=='ValueError'
passed.append('existing_eligibility_loss_blocks_call')
result={'status':'PASS_QA_HELPER_ONLY_NO_NATIVE','checks':passed}
Path(__file__).with_suffix('.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
print(json.dumps(result))
