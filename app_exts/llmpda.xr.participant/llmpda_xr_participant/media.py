"""Public view ownership only. No timeline, service mutation, or USD authoring."""
import asyncio
import copy
import math
from pathlib import Path
import time

ROOT=Path(__file__).resolve().parents[3]
MANIFEST=ROOT/'scenes/highway_v4_interface.json'
PHASES=frozenset(('waiting_stage','waiting_root','waiting_open','scene_validation','plan_resolution','settings_write',
    'profile_request','owned_settings','head_read','pose_validation','anchor','stopping','closed','failed'))
REASONS=frozenset(('stage_access','stage_changed','scene_invalid','plan_path_mismatch','settings_operation','settings_readback',
    'profile_request','owned_settings_changed','device_read','pose_invalid','anchor_operation','cleanup_operation','other'))
VALUES={
    'system/display':'OpenXR','enableNavigationControls':False,'adjustForUserHeight':False,
    'controllers/visible':False,'tooltips/visible':False,'tools/layout':'','gui/layers':[],
    'alphaBlend/mode':'opaque','alphaBlend/overrideStage':False,'matteObject/overrideStage':False,
    'alphaBlend/translucencyAsOpacityOverride':False,'scale/factor':1.0,'scale/relative':True,
    'device/requestQuadviewMode':False,'device/requestARBlendMode':False,'device/requestTabletMode':False,
}
FAILURE_FIELDS=('setting_ordinal','setting_operation','requested_type','observed_type','item_type',
    'child_count','array_length','cleanup_phase','cleanup_restore_ordinal','cleanup_error_name')
SETTING_OPERATIONS=frozenset(('snapshot','write','readback','coherence','restore'))
VALUE_TYPES=frozenset(('none','bool','int','float','str','list','tuple','dict','other'))
ITEM_TYPES=frozenset(('MISSING','BOOL','INT','FLOAT','STRING','DICTIONARY','COUNT','OTHER'))
CLEANUP_PHASES=frozenset(('disable_request','inactive_wait','anchor_detach','setting_restore','render_barrier','inactive_recheck'))
ERROR_NAMES=frozenset(('TimeoutError','CancelledError','ValueError','RuntimeError','Other'))


def value_type(value):
    return {type(None):'none',bool:'bool',int:'int',float:'float',str:'str',list:'list',tuple:'tuple',dict:'dict'}.get(type(value),'other')


def bounded_count(value):
    return min(65,value) if type(value) is int and value>=0 else None


async def render_completion():
    from omni.kit.viewport.utility import get_active_viewport
    viewport=get_active_viewport(usd_context_name='')
    if viewport is None:raise ValueError('unavailable')
    context=viewport.usd_context
    context_name=viewport.usd_context_name
    viewport_id=viewport.id
    handle=viewport.frame_info.get('viewport_handle')
    if context is None or context_name!='' or viewport_id is None or handle is None:
        raise ValueError('unavailable')
    # This is the current render context, including stage ID zero after close.
    # It need not retain the original driving stage during normal teardown.
    stage_id=context.get_stage_id()

    def validate_target():
        active=get_active_viewport(usd_context_name='')
        if (active is not viewport or viewport.usd_context is not context
                or viewport.usd_context_name!=context_name or viewport.id!=viewport_id
                or viewport.frame_info.get('viewport_handle')!=handle
                or context.get_stage_id()!=stage_id):
            raise ValueError('unavailable')

    validate_target()
    # The installed public UsdContext owns this targeted NEW_FRAME wait.
    await context.next_frame_async(viewport,n_frames=2)
    validate_target()


def rigid(matrix):
    rows=tuple(tuple(float(matrix[r][c]) for c in range(4)) for r in range(4))
    if not all(math.isfinite(x) for row in rows for x in row):raise ValueError('unavailable')
    if any(abs(rows[r][3])>1e-6 for r in range(3)) or abs(rows[3][3]-1)>1e-6:raise ValueError('unavailable')
    for a in range(3):
        for b in range(3):
            if abs(sum(rows[a][k]*rows[b][k] for k in range(3))-(1 if a==b else 0))>1e-5:raise ValueError('unavailable')
    determinant=sum(rows[0][i]*(rows[1][(i+1)%3]*rows[2][(i+2)%3]-rows[1][(i+2)%3]*rows[2][(i+1)%3]) for i in range(3))
    if abs(determinant-1)>1e-5:raise ValueError('unavailable')
    return matrix


def resolve_view(stage,core,contract):
    from pxr import UsdGeom
    if stage is None:raise ValueError('unavailable')
    root=Path(stage.GetRootLayer().realPath).resolve()
    units=UsdGeom.GetStageMetersPerUnit(stage)
    if not math.isfinite(units) or units<=0 or root!= (MANIFEST.parent/contract.root_layer).resolve() or abs(units-contract.meters_per_unit)>1e-12:raise ValueError('unavailable')
    roles={}
    for name,kind in (('ego','ego'),('ego.camera','camera')):
        matches=[role for role in contract.roles if role.role_id==name and role.actor_kind==kind]
        if len(matches)!=1 or not matches[0].path:raise ValueError('unavailable')
        roles[name]=matches[0].path
    ego=stage.GetPrimAtPath(roles['ego']);camera=stage.GetPrimAtPath(roles['ego.camera'])
    if not all(prim and prim.IsActive() and prim.IsDefined() for prim in (ego,camera)):raise ValueError('unavailable')
    if not ego.IsA(UsdGeom.Xform) or not camera.IsA(UsdGeom.Camera) or str(camera.GetParent().GetPath())!=roles['ego']:raise ValueError('unavailable')
    rigid(core.get_world_transform_matrix(ego))
    return roles['ego'],rigid(core.get_world_transform_matrix(camera))


class MediaOwner:
    def __init__(self,core,xr_settings,settings,app,stage_getter,contract,*,resolver=resolve_view,render_barrier=render_completion,stage_opened=lambda:True,dictionary=None,item_types=None):
        self.core,self.xr_settings,self.settings,self.app=core,xr_settings,settings,app
        self.stage_getter,self.contract,self.resolver=stage_getter,contract,resolver
        self.render_barrier=render_barrier
        self.stage_opened=stage_opened
        self.dictionary,self.item_types=dictionary,item_types
        self.gui_path=None;self.ordinals={};self._details=dict.fromkeys(FAILURE_FIELDS)
        self.phase='waiting_stage';self.failure_phase=None;self.failure_reason=None;self.scene_admitted=False
        self.stage=None;self.previous={};self.owned={};self.profile=False;self.anchor=False
        self.stopping=False;self.failed=False;self.cleanup_failed=False;self.closed=False;self.stop_task=None;self.connection=None;self.calibrations=0
        if settings.get('/xr/persistence/enabled') is not False or core.is_xr_enabled():raise ValueError('unavailable')
    def plan(self):
        if self.settings.get('/xr/persistence/enabled') is not False:raise ValueError('unavailable')
        runtime=self.xr_settings.get_setting_location('persistent/system/openxr/runtime')
        if runtime!='/xr/system/openxr/runtime' or self.core.get_profile('vr').get_persistent_path()!='/xr/profile/vr/':raise ValueError('unavailable')
        result=[(runtime,'cloudxr-webrtc')]
        for key,value in VALUES.items():
            token=('profile/gui/layers' if key=='gui/layers' else 'profile/persistent/'+key,'vr')
            path=self.xr_settings.get_setting_location(token)
            if path not in {'/xr/'+key,'/xr/profile/vr/'+key}:raise ValueError('unavailable')
            if key=='gui/layers':self.gui_path=path
            result.append((path,value))
        if len(set(path for path,_ in result))!=len(result):raise ValueError('unavailable')
        self.ordinals={path:index for index,(path,_) in enumerate(result,1)}
        return result
    def _layers_snapshot(self,facts):
        """One trusted collection only; release the borrowed public Item on every path."""
        item=None
        try:
            value=self.settings.get(self.gui_path);facts['observed_type']=value_type(value)
            item=self.settings.get_settings_dictionary(self.gui_path)
            if item is None:
                facts['item_type']='MISSING'
                if value is not None:raise ValueError('unavailable')
                return ('missing',())
            if self.dictionary is None or self.item_types is None:raise ValueError('unavailable')
            kind=self.dictionary.get_item_type(item)
            names={getattr(self.item_types,name):name for name in ('BOOL','INT','FLOAT','STRING','DICTIONARY','COUNT')}
            facts['item_type']=names.get(kind,'OTHER')
            if kind!=self.item_types.DICTIONARY:raise ValueError('unavailable')
            children=self.dictionary.get_item_child_count(item);facts['child_count']=bounded_count(children)
            length=self.dictionary.get_array_length(item);facts['array_length']=bounded_count(length)
            accessible=self.dictionary.is_accessible_as_array_of(self.item_types.STRING,item)
            if type(children) is not int or type(length) is not int or type(accessible) is not bool:raise ValueError('unavailable')
            if children==length==0 and type(value) is dict and not value:return ('empty_dictionary',())
            if not (0<children==length<=64 and accessible and type(value) in (list,tuple) and len(value)==length):raise ValueError('unavailable')
            if any(type(entry) is not str for entry in value):raise ValueError('unavailable')
            sizes=[len(entry.encode('utf-8')) for entry in value]
            if any(size>256 for size in sizes) or sum(sizes)>16384:raise ValueError('unavailable')
            return ('string_array',tuple(value))
        finally:item=None
    def _setting_failure(self,path,operation,value,facts):
        if self._details['setting_ordinal'] is None:
            self._details.update(setting_ordinal=self.ordinals[path],setting_operation=operation,requested_type=value_type(value),
                observed_type=facts.get('observed_type'),item_type=facts.get('item_type'),
                child_count=facts.get('child_count'),array_length=facts.get('array_length'))
    def _cleanup_failure(self,phase,error,ordinal=None):
        if self._details['cleanup_phase'] is None:
            name=type(error).__name__
            self._details.update(cleanup_phase=phase,cleanup_restore_ordinal=ordinal,
                cleanup_error_name=name if name in ERROR_NAMES else 'Other')
    def _write_setting(self,path,value):
        facts={};operation='snapshot'
        try:
            if path==self.gui_path:
                self.previous[path]=self._layers_snapshot(facts)
                self.owned[path]=None  # Pending typed write: never equate an unverified/missing tree with owned empty.
                operation='write';self.settings.set_string_array(path,[])
                operation='readback';fingerprint=self._layers_snapshot(facts)
                if fingerprint!=('empty_dictionary',()):raise ValueError('unavailable')
                self.owned[path]=fingerprint
            else:
                previous=self.settings.get(path);facts['observed_type']=value_type(previous)
                self.previous[path]=copy.deepcopy(previous);self.owned[path]=copy.deepcopy(value)
                operation='write';self.settings.set(path,copy.deepcopy(value))
                operation='readback';observed=self.settings.get(path);facts['observed_type']=value_type(observed)
                if observed!=value:raise ValueError('unavailable')
        except BaseException:
            self._setting_failure(path,operation,value,facts);raise
    def _coherent(self,path,value):
        facts={}
        try:
            if path==self.gui_path:matches=self._layers_snapshot(facts)==value
            else:
                observed=self.settings.get(path);facts['observed_type']=value_type(observed);matches=observed==value
            if not matches:raise ValueError('unavailable')
        except BaseException:
            self._setting_failure(path,'coherence',[] if path==self.gui_path else value,facts);raise
    def _restore_setting(self,path,value):
        facts={}
        try:
            previous=self.previous[path]
            if path==self.gui_path:
                current=self._layers_snapshot(facts)
                if value is None:raise ValueError('unavailable')
                if current==value:
                    if previous[0]=='missing':self.settings.destroy_item(path)
                    else:self.settings.set_string_array(path,list(previous[1]))
                    if self._layers_snapshot(facts)!=previous:raise ValueError('unavailable')
            elif self.settings.get(path)==value:
                if previous is None:self.settings.destroy_item(path)
                else:self.settings.set(path,copy.deepcopy(previous))
                observed=self.settings.get(path);facts['observed_type']=value_type(observed)
                if observed!=previous:raise ValueError('unavailable')
        except BaseException:
            self._setting_failure(path,'restore',[] if path==self.gui_path else self.previous[path],facts);raise
    def update(self):
        if self.closed or self.stopping or self.failed:return
        phase='waiting_stage';reason='stage_access'
        try:
            if not self.stage_opened():
                phase=self.phase='waiting_open'
                if self.stage is not None:reason='stage_changed';raise ValueError('unavailable')
                return
            stage=self.stage_getter()
            if self.stage is not None and stage is not self.stage:reason='stage_changed';raise ValueError('unavailable')
            if stage is None:self.phase='waiting_stage';return
            if self.stage is None:
                phase=self.phase='waiting_root'
                root=stage.GetRootLayer()
                if root.anonymous or not root.realPath or Path(root.realPath).resolve()!=(MANIFEST.parent/self.contract.root_layer).resolve():return
            phase=self.phase='scene_validation';reason='scene_invalid'
            anchor,matrix=self.resolver(stage,self.core,self.contract)
            self.scene_admitted=True
            if not self.profile:
                phase=self.phase='plan_resolution';reason='plan_path_mismatch'
                plan=self.plan()
                for path,value in plan:
                    phase=self.phase='settings_write';reason='settings_operation'
                    try:self._write_setting(path,value)
                    except BaseException:
                        if self._details['setting_operation']=='readback':reason='settings_readback'
                        raise
                phase=self.phase='profile_request';reason='profile_request'
                self.stage=stage;self.profile=True;self.core.request_enable_profile('vr')
            phase=self.phase='owned_settings';reason='owned_settings_changed'
            for path,value in self.owned.items():self._coherent(path,value)
            phase=self.phase='head_read';reason='device_read'
            device=self.core.get_input_device('/user/head') if self.core.is_xr_enabled() else None
            if device is None:self.connection=None;return
            pose=device.get_pose_desc()
            phase=self.phase='pose_validation';reason='pose_invalid'
            if int(pose.validity_flags)&3!=3:return
            rigid(pose.pose_matrix)
            if self.connection is None or device!=self.connection:
                phase=self.phase='anchor';reason='anchor_operation'
                self.anchor=True;self.core.schedule_teleport_to_view(anchor,matrix);self.connection=device;self.calibrations+=1
        except Exception:self._first_failure(phase,reason);self.failed=True;self.stop()
    def _first_failure(self,phase,reason):
        if self.failure_phase is None:self.failure_phase=phase;self.failure_reason=reason
    def stop(self):
        self.closed=True
        if self.stop_task is not None:return self.stop_task
        self.stopping=True;self.phase='stopping'
        if self.profile:
            try:self.core.request_disable_profile()
            except BaseException as error:
                self._cleanup_failure('disable_request',error);self._first_failure('stopping','cleanup_operation');self.failed=True;self.cleanup_failed=True
        self.stop_task=asyncio.ensure_future(self.finish_stop());return self.stop_task
    async def finish_stop(self):
        phase='inactive_wait';ordinal=None
        try:
            deadline=time.monotonic()+30
            for _ in range(300):
                if not self.core.is_xr_enabled():break
                remaining=deadline-time.monotonic()
                if remaining<=0:break
                await asyncio.wait_for(self.app.next_update_async(),remaining)
            if self.core.is_xr_enabled():raise ValueError('unavailable')
            self.profile=False
            phase='anchor_detach'
            if self.anchor:self.core.detach_stage_anchor();self.anchor=False
            phase='setting_restore'
            for path,value in tuple(self.owned.items()):
                ordinal=self.ordinals[path];self._restore_setting(path,value)
                del self.owned[path];del self.previous[path]
            # Observe native render completion after inactivity/restoration.
            ordinal=None;phase='render_barrier';await asyncio.wait_for(self.render_barrier(),5)
            phase='inactive_recheck'
            if self.core.is_xr_enabled():raise ValueError('unavailable')
            return not self.cleanup_failed
        except BaseException as error:
            self._cleanup_failure(phase,error,ordinal);self._first_failure('stopping','cleanup_operation');self.failed=True;self.cleanup_failed=True;return False
        finally:self.stopping=False;self.phase='failed' if self.failed else 'closed'
    def status(self):
        return dict(profile_owned=self.profile,anchor_owned=self.anchor,stopping=self.stopping,failed=self.failed,
                    setting_count=len(self.owned),calibrations=self.calibrations)
    def diagnostics(self):
        return dict(phase=self.phase,failure_phase=self.failure_phase,failure_reason=self.failure_reason,
                    scene_admitted=self.scene_admitted,cleanup_failed=self.cleanup_failed)
    def failure_details(self):
        return dict(self._details)
