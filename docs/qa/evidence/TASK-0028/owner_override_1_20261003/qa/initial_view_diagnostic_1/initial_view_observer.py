"""One approved public initial-view request; no private candidate/vendor access."""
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
        self.state=state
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
        try:
            own_order=stream.get_subscription_to_pop_order(self.name)
            candidate_order=stream.get_subscription_to_pop_order('llmpda.xr.meta.update')
            self.record['order']={'requested':-1,'own_raw':plain(own_order),
                'own_type':type(own_order).__name__,'candidate_raw':plain(candidate_order),
                'candidate_type':type(candidate_order).__name__,
                'verified':type(own_order) is int and own_order==-1 and type(candidate_order) is int and candidate_order==0}
        except Exception as exc:
            self.record['order']={'requested':-1,'verified':False,'error':{'type':type(exc).__name__,'message':str(exc)}}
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
            self.record['latest_candidate_public_status']=status
            if self.record['attempt_count']:
                if self.core.is_xr_enabled() is True and (type(handle) is not int or handle!=self.record['attempt_handle']):
                    self.record['session_identity_lost']=True
                    raise RuntimeError('Owned diagnostic session identity changed while active')
                if self.core.is_xr_display_enabled() is True and 'first_display_true' not in self.record:
                    self.record['first_display_true']={'utc':self.utc(),'monotonic':time.monotonic(),
                        'pre_candidate_status':status,'order_proven':self.record['order']['verified']}
                return
            activation=self.state.get('activation_request',{}).get('monotonic')
            if activation is None:return
            if time.monotonic()-activation>=35:
                self.record['admission_status']='NOT_ADMITTED: first call cutoff35s reached'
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
            anchor=self.core.get_stage_anchor_prim_path()
            if anchor not in ('',None):
                self.record['admission_status']='NOT_ADMITTED: unexplained existing anchor'
                self.record['existing_anchor']=self.plain(anchor)
                return
            head=self.core.get_input_device('/user/head')
            if head is None:return
            desc=head.get_pose_desc();flags=desc.validity_flags
            self.record['last_admission_head_flags']={'type':type(flags).__name__,'value':self.plain(flags)}
            # NVIDIA wrapper supplies a public integer enum; retain native type.
            if isinstance(flags,bool) or not isinstance(flags,int) or (flags & 3)!=3:return
            pose=self.helper.rigid_matrix(desc.pose_matrix)
            path,matrix=self.resolve_driver();self.helper.rigid_matrix(matrix)
            source=self.source_guard('immediately_before_QA_teleport')
            self.record['precall']={'utc':self.utc(),'monotonic':time.monotonic(),
                'session_handle':handle,'session_type':type(handle).__name__,
                'head_flags':int(flags),'head_flags_type':type(flags).__name__,'head_matrix':self.plain(pose),
                'driver_path':path,'driver_world_matrix':self.plain(matrix),'source':source,
                'anchor_path':anchor,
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
        try:
            status=self.owner.get_status()
            self.record['candidate_before_observer_release']=status
            if status['owned_anchor'] is True:self.record['candidate_adopted']=True
        finally:
            if self.holder is not None:self.holder.unsubscribe();self.holder=None
            self.record['observer_release']={'before':before,'after':int(self.holder is not None),'utc':self.utc()}
    def finish_anchor(self):
        if not self.record['owned_receipt']:return {'status':'NO_QA_ANCHOR_REQUEST'}
        if self.record.get('session_identity_lost'):raise RuntimeError('QA anchor ownership retained: session identity was lost')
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
