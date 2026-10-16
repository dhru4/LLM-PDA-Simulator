"""File-only preparation; no native execution or candidate changes."""
from pathlib import Path
import ast, hashlib, json, shutil

ROOT=Path('D:/ov/LLM-PDA-Simulator')
QA=ROOT/'docs/qa/evidence/TASK-0028/owner_override_1_20261003/qa'
OLD=QA/'submission_diagnostic_1'
NEW=QA/'initial_view_diagnostic_1'
NEW.mkdir(exist_ok=False)
for name in ('meta_visible_probe.py','run_meta_visible.py','collector.py','graph_readonly.py','collect_meta.py'):
    shutil.copyfile(OLD/name,NEW/name)
shutil.copyfile(ROOT/'docs/qa/evidence/TASK-0028/qa_repair_3/acceptance/meta_vr_glasses_comparison_1/comparison/collect_identity.py',NEW/'collect_identity.py')
helper='''"""One approved public initial-view request; no private candidate/vendor access."""
import hashlib, importlib.util, time
from pathlib import Path
from pxr import UsdGeom
from llm_pda_simulator.omniverse_world_adapter import load_scene_interface_manifest

HELPER_SHA='421ae0d60077a9a31895831b52bc981df6c25e3364bf2947f3e6791942b5203d'

class InitialViewObserver:
    def __init__(self, app, owner, core, openxr, context, stage, root, state,
                 plain, save, source_guard, utc):
        self.app,self.owner,self.core,self.openxr=app,owner,core,openxr
        self.context,self.stage,self.root=context,stage,root
        self.plain,self.save,self.source_guard,self.utc=plain,save,source_guard,utc
        self.record=state['initial_view']={'attempt_count':0,'owned_receipt':False,
            'candidate_adopted':False,'postcall_snapshots':[], 'errors':[]}
        self.stage_root=stage.GetRootLayer().identifier
        self.edit_target=stage.GetEditTarget().GetLayer().identifier
        self.previous_handle=None;self.holder=None;self.closed=False
        path=root/'app_exts/llmpda.xr.streaming/llmpda_xr_streaming/driver_view.py'
        data=path.read_bytes()
        if hashlib.sha256(data).hexdigest()!=HELPER_SHA:raise RuntimeError('Pinned pure helper hash mismatch')
        spec=importlib.util.spec_from_file_location('task0028_qa_pinned_driver_view',path)
        self.helper=importlib.util.module_from_spec(spec)
        exec(compile(data,str(path),'exec'),self.helper.__dict__)
        self.manifest=root/'scenes/highway_v4_interface.json'
        self.contract=load_scene_interface_manifest(self.manifest)
        self.path,_=self.resolve_driver()
        self.name='TASK0028_initial_view_'+state['run_id']
        stream=app.get_update_event_stream()
        self.holder=stream.create_subscription_to_pop(self.on_update,order=-1,name=self.name)
        own_order=stream.get_subscription_to_pop_order(self.name)
        candidate_order=stream.get_subscription_to_pop_order('llmpda.xr.meta.update')
        self.record['order']={'requested':-1,'own_raw':plain(own_order),
            'own_type':type(own_order).__name__,'candidate_raw':plain(candidate_order),
            'candidate_type':type(candidate_order).__name__,
            'verified':type(own_order) is int and own_order==-1 and type(candidate_order) is int and candidate_order==0}
        self.record['helper_sha256']=HELPER_SHA
    def resolve_driver(self):
        def camera_exists(path):
            prim=self.stage.GetPrimAtPath(path)
            return bool(prim and prim.IsActive() and prim.IsDefined() and prim.IsA(UsdGeom.Camera))
        return self.helper.resolve_driver_role(self.contract,self.stage.GetRootLayer().realPath,
            UsdGeom.GetStageMetersPerUnit(self.stage),camera_exists,
            self.core.get_world_transform_matrix,manifest_directory=self.manifest.parent)
    def exclusive_source(self):
        return (self.context.get_stage()==self.stage and self.stage.GetRootLayer().identifier==self.stage_root
            and self.stage.GetEditTarget().GetLayer().identifier==self.edit_target)
    def on_update(self, event):
        if self.closed or self.record['errors']:return
        try:
            status=self.owner.get_status();handle=self.openxr.get_session_handle()
            if status['owned_anchor'] is True:self.record['candidate_adopted']=True
            if self.record['attempt_count']:
                if self.core.is_xr_display_enabled() is True and 'first_display_true' not in self.record:
                    self.record['first_display_true']={'utc':self.utc(),'monotonic':time.monotonic(),
                        'pre_candidate_status':status,'order_proven':self.record['order']['verified']}
                return
            eligible=(type(handle) is int and handle>0 and handle==self.previous_handle
                and self.exclusive_source() and status['viewing'] is True
                and status['stopping'] is False and status['shutdown'] is False
                and status['cleanup_error'] is None and not status['runtime_error']
                and status['calibration_count']==0 and status['owned_anchor'] is False
                and status['driver_path']==self.path and self.core.is_xr_enabled() is True
                and self.core.is_xr_viewport_enabled() is True
                and self.core.get_current_profile_name()=='vr'
                and self.core.is_xr_display_enabled() is False)
            self.previous_handle=handle
            if not eligible:return
            head=self.core.get_input_device('/user/head')
            if head is None:return
            desc=head.get_pose_desc();flags=desc.validity_flags
            # NVIDIA wrapper supplies a public integer enum; retain native type.
            if isinstance(flags,bool) or not isinstance(flags,int) or (flags & 3)!=3:return
            pose=self.helper.rigid_matrix(desc.pose_matrix)
            path,matrix=self.resolve_driver();self.helper.rigid_matrix(matrix)
            source=self.source_guard('immediately_before_QA_teleport')
            self.record['precall']={'utc':self.utc(),'monotonic':time.monotonic(),
                'session_handle':handle,'session_type':type(handle).__name__,
                'head_flags':int(flags),'head_flags_type':type(flags).__name__,'head_matrix':self.plain(pose),
                'driver_path':path,'driver_world_matrix':self.plain(matrix),'source':source,
                'anchor_path':self.core.get_stage_anchor_prim_path(),
                'physical_to_virtual':self.plain(self.core.get_physical_to_virtual_world_transform()),
                'display':self.core.is_xr_display_enabled(),'candidate':status}
            self.record['attempt_count']=1;self.record['owned_receipt']=True
            self.record['attempt_handle']=handle;self.record['attempt_monotonic']=time.monotonic()
            self.save() # receipt exists even if public scheduling partly succeeds then raises
            self.core.schedule_teleport_to_view(path,matrix)
            self.record['call_returned']={'utc':self.utc(),'monotonic':time.monotonic()}
        except Exception as exc:
            self.record['errors'].append({'type':type(exc).__name__,'message':str(exc),'utc':self.utc()})
    def release(self):
        self.closed=True
        before=int(self.holder is not None)
        if self.holder is not None:self.holder.unsubscribe();self.holder=None
        self.record['observer_release']={'before':before,'after':int(self.holder is not None),'utc':self.utc()}
    def finish_anchor(self):
        if not self.record['owned_receipt']:return {'status':'NO_QA_ANCHOR_REQUEST'}
        if self.core.is_xr_enabled() is not False:raise RuntimeError('QA anchor ownership retained: native still active')
        if not self.exclusive_source():raise RuntimeError('QA anchor ownership retained: source identity changed')
        handle=self.openxr.get_session_handle()
        if type(handle) is not int or handle not in (0,self.record['attempt_handle']):
            raise RuntimeError('QA anchor ownership retained: unexpected session identity')
        status=self.owner.get_status()
        if self.record['candidate_adopted']:
            if status['owned_anchor'] is not False or self.core.get_stage_anchor_prim_path() not in ('',None):
                raise RuntimeError('Candidate anchor detach not observed')
            action='candidate_public_ownership_and_shared_anchor_cleared'
        else:
            if status['owned_anchor'] is not False:raise RuntimeError('Unexpected candidate ownership transition')
            self.record['detach_attempt_count']=1
            self.save()
            self.core.detach_stage_anchor()
            if self.core.get_stage_anchor_prim_path() not in ('',None):raise RuntimeError('QA anchor detach not observed')
            action='one_public_QA_detach_after_native_inactive'
        self.record['owned_receipt']=False
        return {'action':action,'utc':self.utc(),'session_handle_after':handle,'anchor_path':self.core.get_stage_anchor_prim_path()}
'''
(NEW/'initial_view_observer.py').write_text(helper,encoding='utf-8')
p=NEW/'meta_visible_probe.py';s=p.read_text()
s=s.replace('from graph_readonly import complete_enabled_graph','from graph_readonly import complete_enabled_graph\nfrom initial_view_observer import InitialViewObserver')
s=s.replace('original={};exit_code=0','original={};exit_code=0;initial_view=None')
needle="        activation=time.monotonic();STATE['activation_request']"
s=s.replace(needle,"        def initial_source_guard(label):\n            facts,texts=source(stage,label);same_source(before,facts,before_texts,texts)\n            loaded=fingerprint.inspect_loaded_stage(closure,stage)\n            if not loaded['closure_agrees']:raise AssertionError('Loaded source closure changed')\n            return facts\n        initial_view=InitialViewObserver(APP,owner,core,openxr,context,stage,ROOT,STATE,plain,save,initial_source_guard,utc)\n"+needle)
s=s.replace("            snap,texts=source(stage,'active_'+str(len(STATE['samples'])));same_source(before,snap,before_texts,texts)","            snap=None\n            if initial_view.record['attempt_count'] and len(initial_view.record['postcall_snapshots'])<3:\n                due=(0.5,5,10)[len(initial_view.record['postcall_snapshots'])]\n                if now-initial_view.record['attempt_monotonic']>=due:\n                    snap,texts=source(stage,'post_QA_call_'+str(len(initial_view.record['postcall_snapshots'])))\n                    same_source(before,snap,before_texts,texts)\n                    initial_view.record['postcall_snapshots'].append({'elapsed_after_QA_call':now-initial_view.record['attempt_monotonic'],'source':snap})\n            if initial_view.record['errors']:raise RuntimeError('QA initial view observer: '+repr(initial_view.record['errors']))")
s=s.replace("            values.update(source=snap,elapsed_since_activation=now-activation)","            values.update(source=snap,elapsed_since_activation=now-activation)\n            if snap is not None:initial_view.record['postcall_snapshots'][-1]['native']=values")
s=s.replace("        if owner is not None:\n            try:","        if initial_view is not None:cleanup_read('QA_initial_view_observer_release',initial_view.release,lambda v:initial_view.record.get('observer_release',{}).get('after')==0)\n        if owner is not None:\n            try:",1)
s=s.replace("            cleanup_read('public_after_stop'", "            if initial_view is not None:cleanup_read('QA_initial_anchor_cleanup',initial_view.finish_anchor,lambda v:initial_view.record['owned_receipt'] is False)\n            cleanup_read('public_after_stop'",1)
p.write_text(s,encoding='utf-8')
p=NEW/'collect_meta.py';s=p.read_text().replace("        command('meta_layer_list',prefix+['layer','list'])\n",'');p.write_text(s,encoding='utf-8')
p=NEW/'run_meta_visible.py';s=p.read_text().replace('identity_thread.join(timeout=50)','identity_thread.join(timeout=10)');p.write_text(s,encoding='utf-8')
rows=[]
for p in NEW.glob('*.py'):
    ast.parse(p.read_text());rows.append({'path':str(p),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
(NEW/'preparation.json').write_text(json.dumps({'status':'PREPARED_NOT_EXECUTED','plan_sha256':'35ad31e011de13b940048dd4c85ebdcba49cac61b414aa41c0ab47249d7fed73','files':rows,'limits':{'QA_teleport':1,'postcall_source_snapshots':3,'stop_seconds':45,'max_seconds':50},'launch_command':['C:/Users/Dhru/AppData/Local/Programs/Python/Python312/python.exe','-B',str(NEW/'run_meta_visible.py')],'production_changed':False},indent=2),encoding='utf-8')
print(json.dumps(rows,indent=2))
