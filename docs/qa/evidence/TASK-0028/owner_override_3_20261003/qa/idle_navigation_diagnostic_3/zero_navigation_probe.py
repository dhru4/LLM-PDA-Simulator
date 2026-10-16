"""Probe-owned current public pre-sync zero navigation; no native import at load.

Callback retains counters/times only: no event payload, IO, source serialization,
GC, waits, creates/destroys frames, settings or source writes. Root r3 authority.
"""
import math
import time

class ZeroNavigationProbe:
    def __init__(self,core,owner,openxr,context,stage,driver,event_type,name,deadline):
        self.core,self.owner,self.openxr=core,owner,openxr
        self.context,self.stage,self.driver=context,stage,driver
        self.edit_target=stage.GetEditTarget().GetLayer().identifier
        self.session=openxr.get_session_handle()
        if type(self.session) is not int or self.session<=0:raise ValueError('Current typed native session required')
        if type(event_type) is not int:raise ValueError('Public pre-sync member must be declared int; no conversion')
        self.event_type=event_type
        self.first_event_type=self.last_event_type=None
        self.name,self.deadline=name,deadline
        self.stream=core.get_message_bus()
        self.subscription=None
        self.enabled=False;self.in_call=False
        self.deliveries=self.attempts=self.calls=0
        self.first_delivery=self.last_delivery=self.first_call=self.last_call=None
        self.loss=self.error=self.unsubscribe_error=None
        self.guard()
        self.subscription=self.stream.create_subscription_to_pop_by_type(
            event_type,self.on_event,order=-1,name=name)
        self.enabled=True

    def guard(self):
        if time.monotonic()>=self.deadline:raise ValueError('Existing fixture deadline reached')
        if self.context.get_stage() is not self.stage:raise ValueError('Stage identity lost')
        if self.stage.GetEditTarget().GetLayer().identifier!=self.edit_target:raise ValueError('Edit target changed')
        if (not self.core.is_xr_enabled() or not self.core.is_xr_display_enabled()
                or not self.core.is_xr_viewport_enabled()):raise ValueError('Native output/viewport lost')
        actual=self.openxr.get_session_handle()
        if type(actual) is not int or actual!=self.session:raise ValueError('Native session identity lost')
        if self.core.get_stage_anchor_prim_path()!=self.driver:raise ValueError('Driver anchor changed')
        status=self.owner.get_status()
        if (not status['viewing'] or status['stopping'] or not status['owned_anchor']
                or not status['output_confirmed'] or status['runtime_error'] or status['cleanup_error']
                or any(status[k]!=1 for k in ('initial_view_attempt_count','initial_view_count','calibration_count'))):
            raise ValueError('Candidate one-initial-view ownership/output lost')
        head=self.core.get_input_device('/user/head')
        if head is None:raise ValueError('Public head unavailable')
        pose=head.get_pose_desc();flags=pose.validity_flags
        if isinstance(flags,bool) or int(flags)&3!=3:raise ValueError('Head position/orientation not valid')
        rows=list(pose.pose_matrix)
        if len(rows)!=4 or any(len(r)!=4 for r in rows) or not all(math.isfinite(float(v)) for r in rows for v in r):
            raise ValueError('Head matrix missing/nonfinite')

    def on_event(self,event):
        # Read only primitive public event.type; never retain event/payload.
        # One all-zero call per eligible delivery.
        now=time.monotonic();self.deliveries+=1
        if self.first_delivery is None:self.first_delivery=now
        self.last_delivery=now
        actual_type=event.type
        receipt={'python_type':type(actual_type).__module__+'.'+type(actual_type).__qualname__,
                 'value':actual_type if type(actual_type) is int else None}
        if self.first_event_type is None:self.first_event_type=receipt
        self.last_event_type=receipt
        if not self.enabled:return
        if type(actual_type) is not int or actual_type!=self.event_type:
            self.enabled=False;self.error={'type':'UnsupportedEventType','message':'Delivered public type unsupported/mismatched; no conversion'};return
        if self.in_call:
            self.enabled=False;self.error={'type':'ReentrantDelivery','message':'No reentrant scheduling allowed'};return
        try:self.guard()
        except Exception as exc:
            self.enabled=False;self.loss={'type':type(exc).__name__,'message':str(exc)[:512]};return
        self.in_call=True
        self.attempts+=1
        try:
            self.core.schedule_apply_viewport_navigation(0.0,0.0,0.0,0.0,0.0)
            now=time.monotonic();self.calls+=1
            if self.first_call is None:self.first_call=now
            self.last_call=now
        except Exception as exc:
            self.enabled=False;self.error={'type':type(exc).__name__,'message':str(exc)[:512]}
        finally:self.in_call=False

    def snapshot(self):
        return {'name':self.name,'phase_member':'XRCoreEventType.pre_sync_update','order_requested':-1,
                'public_member':{'python_type':type(self.event_type).__module__+'.'+type(self.event_type).__qualname__,'value':self.event_type},
                'first_event_type':self.first_event_type,'last_event_type':self.last_event_type,
                'session':self.session,'owned_handle_count':int(self.subscription is not None),
                'enabled':self.enabled,'deliveries':self.deliveries,'attempts':self.attempts,'calls':self.calls,
                'first_delivery_monotonic':self.first_delivery,'last_delivery_monotonic':self.last_delivery,
                'first_call_monotonic':self.first_call,'last_call_monotonic':self.last_call,
                'loss':self.loss,'error':self.error,'unsubscribe_error':self.unsubscribe_error,
                'arguments':[0.0,0.0,0.0,0.0,0.0]}

    def release(self):
        self.enabled=False
        try:
            if self.subscription is not None:self.subscription.unsubscribe()
        except Exception as exc:
            self.unsubscribe_error={'type':type(exc).__name__,'message':str(exc)[:512]}
            raise
        finally:
            self.subscription=None
