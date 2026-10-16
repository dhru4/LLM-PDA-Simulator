"""Native-free guard checks on the QA observer only; no candidate test execution."""
import ast, json, time
from pathlib import Path
from types import SimpleNamespace as N
HERE=Path(__file__).resolve().parent
tree=ast.parse((HERE/'initial_view_observer.py').read_text())
cls=next(n for n in tree.body if isinstance(n,ast.ClassDef))
ns={'time':time};exec(compile(ast.Module(body=[cls],type_ignores=[]),'isolated_QA_class','exec'),ns)
C=ns['InitialViewObserver'];checks=[]
def fixture(handle=65537):
    o=C.__new__(C);o.closed=False;o.path='/mapped/camera';o.previous_handle=None
    o.state={'activation_request':{'monotonic':time.monotonic()}}
    status={'viewing':True,'stopping':False,'shutdown':False,'cleanup_error':None,
        'runtime_error':None,'calibration_count':0,'owned_anchor':False,'driver_path':o.path}
    o.owner=N(get_status=lambda:status);o.openxr=N(get_session_handle=lambda:handle)
    eye=N(get_pose_desc=lambda:N(validity_flags=3,pose_matrix=[[1,0,0,0],[0,1,0,0],[0,0,1,0],[0,0,0,1]]))
    calls=[];o.core=N(is_xr_enabled=lambda:True,is_xr_viewport_enabled=lambda:True,
        is_xr_display_enabled=lambda:False,get_current_profile_name=lambda:'vr',
        get_input_device=lambda path:eye,get_stage_anchor_prim_path=lambda:'',
        get_physical_to_virtual_world_transform=lambda:None)
    def schedule(path,matrix):
        assert o.record['attempt_count']==1 and o.record['owned_receipt'] is True
        calls.append((path,matrix))
    o.core.schedule_teleport_to_view=schedule
    o.record={'attempt_count':0,'owned_receipt':False,'candidate_adopted':False,'errors':[],
        'order':{'verified':True}}
    o.helper=N(rigid_matrix=lambda m:m);o.resolve_driver=lambda:(o.path,eye.get_pose_desc().pose_matrix)
    o.exclusive_source=lambda:True;o.source_guard=lambda label:{'label':label}
    o.plain=lambda v:v;o.utc=lambda:'fixture';o.save=lambda:None
    return o,status,calls
o,status,calls=fixture();o.on_update(None);assert not calls;checks.append('requires_previous_stable_handle')
o.on_update(None);o.on_update(None);assert len(calls)==1 and not o.record['errors'];checks.append('receipt_before_exactly_one_attempt')
for handle in (True,0,-1,None):
    x,_,c=fixture(handle);x.on_update(None);x.on_update(None);assert not c
checks.append('bool_zero_negative_missing_handle_rejected')
x,_,c=fixture();x.state['activation_request']['monotonic']-=35;x.on_update(None);x.on_update(None)
assert not c and x.record['admission_status'].startswith('NOT_ADMITTED');checks.append('no_first_call_at35s')
x,_,c=fixture();x.core.get_stage_anchor_prim_path=lambda:'/unexplained';x.on_update(None);x.on_update(None)
assert not c;checks.append('unexplained_existing_anchor_rejected')
lost,_,_=fixture();lost.on_update(None);lost.on_update(None);lost.openxr.get_session_handle=lambda:777
lost.on_update(None);assert lost.record['session_identity_lost'] is True
lost.core.is_xr_enabled=lambda:False;lost.openxr.get_session_handle=lambda:0
try:lost.finish_anchor();raise AssertionError('Lost identity detach accepted')
except RuntimeError:checks.append('lost_identity_not_cured_by_later_zero_handle')
o.core.is_xr_display_enabled=lambda:True;o.on_update(None)
assert o.record['first_display_true']['pre_candidate_status']['calibration_count']==0
checks.append('first_output_retains_precandidate_status')
o.core.is_xr_enabled=lambda:False;o.openxr.get_session_handle=lambda:0;detaches=[]
o.core.detach_stage_anchor=lambda:detaches.append(1)
o.finish_anchor();assert detaches==[1] and not o.record['owned_receipt'];checks.append('inactive_only_single_owned_detach')
x,_,_=fixture();x.record['owned_receipt']=True;x.record['attempt_handle']=65537
try:x.finish_anchor();raise AssertionError('Active detach accepted')
except RuntimeError:checks.append('active_detach_rejected')
released=[];x.holder=N(unsubscribe=lambda:released.append(1))
def bad_status():raise RuntimeError('fixture public status unavailable')
x.owner.get_status=bad_status
try:x.release()
except RuntimeError:pass
assert released==[1] and x.holder is None;checks.append('observer_release_even_status_error')
(HERE/'preflight_isolated.json').write_text(json.dumps({'status':'PASS','checks':checks,
    'native_calls':0,'candidate_tests':0,'limitations':'Fixtures check QA guards only; installed runtime semantics remain unexecuted.'},indent=2))
print(json.dumps({'status':'PASS','checks':checks}))
