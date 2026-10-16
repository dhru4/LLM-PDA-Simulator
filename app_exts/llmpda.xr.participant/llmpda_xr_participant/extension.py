"""Explicit Task7 composition over the existing editor service and one update owner."""
import importlib.util
import os
from pathlib import Path
import omni.ext
from .media import MediaOwner,MANIFEST,PHASES,REASONS,FAILURE_FIELDS,SETTING_OPERATIONS,VALUE_TYPES,ITEM_TYPES,CLEANUP_PHASES,ERROR_NAMES
from .warning_view import WarningView

_active=None


class _Ownership:
    """Operational resources outlive Kit clearing the IExt instance dictionary."""
    def __init__(self):
        self.media=None;self.gateway=None;self.gateway_clean=False
        self.stop_started=False;self.stop_task=None;self.completion=None;self.completed=False
        self.failure_code=None;self.quarantined=False
        self.warning=None;self.warning_finished=False
    def fail(self):
        self.failure_code='unavailable';self.quarantined=True


def _shutdown(record):
    if record.stop_started:return
    record.stop_started=True
    try:
        if record.gateway is not None:record.gateway.shutdown()
        record.gateway_clean=True
    except BaseException:record.fail()
    if record.warning is not None:
        try:
            if record.warning.close() is not True:record.fail()
        except BaseException:record.fail()
    if record.media is None:
        record.fail();return
    try:record.stop_task=record.media.stop()
    except BaseException:record.fail();return
    def finished(result):
        global _active
        if result is not record.stop_task or record.completed:return
        record.completed=True
        try:clean=not result.cancelled() and result.result() is True
        except BaseException:clean=False
        if record.warning is not None:
            try:clean=record.warning.finish_close() is True and clean
            except BaseException:clean=False
        if clean and record.gateway_clean and not record.quarantined:
            if _active is record:_active=None
        else:record.fail()
    record.completion=finished
    try:record.stop_task.add_done_callback(finished)
    except BaseException:record.fail()


def _update_warning(record, *, accessor=None, window_getter=None, factory=WarningView):
    """Observe only after the existing media/control owner has completed its work."""
    if record.stop_started or record.warning_finished:return
    try:
        facts=record.media.status()
        available=facts['profile_owned'] and not facts['stopping'] and not facts['failed']
        if facts['failed'] or facts['stopping'] or (record.warning is not None and not facts['profile_owned']):
            record.fail();record.warning_finished=True;_shutdown(record);return
        if record.warning is None and not available:return
        if accessor is None:
            from llm_pda_simulator.extension import get_existing_study_service
            accessor=get_existing_study_service
        if window_getter is None:
            from omni.kit.viewport.utility import get_active_viewport_window
            window_getter=get_active_viewport_window
        service,stage=accessor();window=window_getter()
        available=bool(available and record.media.core.is_xr_enabled() and service is not None and
                       stage is record.media.stage and stage is record.media.stage_getter() and window is not None)
        if record.warning is None:
            if not available:return
            cameras=[role.path for role in record.media.contract.roles if role.role_id=='ego.camera' and role.actor_kind=='camera']
            if len(cameras)!=1:raise ValueError('unavailable')
            record.warning=factory(service,stage,window,cameras[0],record.media.contract.meters_per_unit)
        record.warning.update(service,stage,window,available=available)
        if record.warning.failed:record.fail()
        if record.warning.closed or record.warning.failed:
            record.warning_finished=True;_shutdown(record)
    except Exception:
        record.fail();record.warning_finished=True
        if record.warning is not None:
            try:record.warning.close()
            except BaseException:record.fail()
        _shutdown(record)


def get_warning_view_status():
    """Copied local ownership facts only; no warning text or scene identifiers."""
    if _active is None or _active.warning is None:return None
    try:
        value=_active.warning.status()
        if type(value) is not dict or set(value)!={'owned','visible','failed'}:return None
        if any(type(item) is not bool for item in value.values()):return None
        return dict(value)
    except Exception:return None


def get_media_status():
    """Copy local media ownership facts without exposing the owner or its settings."""
    if _active is None or _active.media is None:return None
    try:
        status=_active.media.status()
        fields={'profile_owned':bool,'anchor_owned':bool,'stopping':bool,'failed':bool,
                'setting_count':int,'calibrations':int}
        if type(status) is not dict or set(status)!=set(fields):return None
        if any(type(status[key]) is not kind for key,kind in fields.items()):return None
        if status['setting_count']<0 or status['calibrations']<0:return None
        return {key:status[key] for key in fields}
    except Exception:return None


def get_media_diagnostics():
    """Copy finite local observations; no object, path or error payload is exposed."""
    try:
        if _active is None or _active.media is None:return None
        value=_active.media.diagnostics()
        fields=('phase','failure_phase','failure_reason','scene_admitted','cleanup_failed')
        if type(value) is not dict or set(value)!=set(fields):return None
        if type(value['phase']) is not str or value['phase'] not in PHASES:return None
        for key,allowed in (('failure_phase',PHASES),('failure_reason',REASONS)):
            if value[key] is not None and (type(value[key]) is not str or value[key] not in allowed):return None
        if any(type(value[key]) is not bool for key in ('scene_admitted','cleanup_failed')):return None
        return {key:value[key] for key in fields}
    except Exception:return None


def get_media_failure_details():
    """Copy only bounded native failure facts; never expose settings or exceptions."""
    try:
        if _active is None or _active.media is None:return None
        value=_active.media.failure_details()
        if type(value) is not dict or set(value)!=set(FAILURE_FIELDS):return None
        for key,low,high in (('setting_ordinal',1,17),('cleanup_restore_ordinal',1,17),('child_count',0,65),('array_length',0,65)):
            if value[key] is not None and (type(value[key]) is not int or not low<=value[key]<=high):return None
        for key,allowed in (('setting_operation',SETTING_OPERATIONS),('requested_type',VALUE_TYPES),('observed_type',VALUE_TYPES),
                            ('item_type',ITEM_TYPES),('cleanup_phase',CLEANUP_PHASES),('cleanup_error_name',ERROR_NAMES)):
            if value[key] is not None and (type(value[key]) is not str or value[key] not in allowed):return None
        return {key:value[key] for key in FAILURE_FIELDS}
    except Exception:return None


def interface_config(path):
    source=Path(__file__).resolve().parents[3]/'tools/serve_xr_participant.py'
    spec=importlib.util.spec_from_file_location('llmpda_participant_local_config',source)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    return module.load_config(path)


class ParticipantExtension(omni.ext.IExt):
    def on_startup(self,ext_id):
        global _active
        self.gateway=self.media=None;self.failure_code=None;self._owner=None
        path=os.environ.get('LLMPDA_XR_INTERFACE_CONFIG')
        if not path:return
        if _active is not None or os.environ.get('LLMPDA_XR_GATEWAY_CONFIG') or os.environ.get('LLMPDA_XR_CONTROL_VERSION'):
            self.failure_code='unavailable';return
        try:
            import carb.settings
            import carb.dictionary
            import omni.kit.app
            import omni.usd
            from omni.kit.xr.core import XRCore,XRSettings
            from omni.kit.xr.system.openxr import get_available_runtime_services
            from llmpda_xr_gateway.extension import GatewayOwner
            from llm_pda_simulator.extension import ensure_existing_study_service
            from llm_pda_simulator.omniverse_world_adapter import load_scene_interface_manifest
            config,control=interface_config(path)
            if not any(service['type']=='cloudxr-webrtc' for service in get_available_runtime_services()):raise ValueError('unavailable')
            app=omni.kit.app.get_app()
            context=omni.usd.get_context()
            def opened():return context.get_stage_state()==omni.usd.StageState.OPENED
            def current_stage():return context.get_stage() if opened() else None
            record=_Ownership();self._owner=record;_active=record
            record.media=MediaOwner(XRCore.get_singleton(),XRSettings.get_singleton(),carb.settings.get_settings(),app,
                                  current_stage,load_scene_interface_manifest(MANIFEST),stage_opened=opened,
                                  dictionary=carb.dictionary.get_dictionary(),item_types=carb.dictionary.ItemType)
            self.media=record.media
            def subscribe(callback):
                media=record.media
                def update(event):
                    media.update();callback(event);_update_warning(record)
                return app.get_post_update_event_stream().create_subscription_to_pop(update,name='llmpda.xr.participant')
            record.gateway=GatewayOwner(control,ensure_existing_study_service,subscribe)
            self.gateway=record.gateway;control.clear();config.clear()
        except Exception:
            self.failure_code='unavailable'
            if self._owner is not None:self._owner.fail();_shutdown(self._owner)
    def on_shutdown(self):
        record=self._owner
        if record is not None:
            _shutdown(record)
            self.failure_code=record.failure_code
