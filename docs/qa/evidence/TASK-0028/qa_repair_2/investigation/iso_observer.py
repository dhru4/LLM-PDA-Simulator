"""Approved passive public USD/Carb ISO observation; no control writes."""
from datetime import datetime,timezone
import threading,time,traceback
from pxr import Tf,Usd,Sdf

CAMERA='/World/WizardVehicle1/Vehicle/DriverCamera'
ISO=CAMERA+'.exposure:iso'
FILM='/rtx/post/tonemap/filmIso'
KEYS=(FILM,
 '/exts/omni.usd.schema.render_settings.rtx/carbSettings/ignoreSync',
 '/exts/omni.usd.schema.render_settings.rtx/carbSettings/clearSamples',
 '/exts/omni.usd.schema.render_settings.rtx/carbSettings/restoreFromMetadata',
 '/app/hydra/renderSettings/saveUsdAttributes',
 '/app/hydra/renderSettings/useUsdAttributes',
 '/app/hydra/renderSettings/useFabricAttributes')

def detached(value):
    if value is None or type(value) in (str,bool,int,float):return value
    return {'unsupported_type':type(value).__name__}

class ISOObserver:
    def __init__(self,stage,settings):
        self.stage=stage;self.settings=settings;self.listener=None;self.subscription=None
        self.lock=threading.Lock();self.notices=[];self.events=[]
        self.overflow={'usd':0,'carb':0};self.callback_errors=[]

    def _stamp(self):
        return {'utc':datetime.now(timezone.utc).isoformat(),'monotonic':time.monotonic(),
                'thread':threading.get_ident(),
                'python_stack':[{'filename':f.filename,'line':f.lineno,'function':f.name}
                                for f in traceback.extract_stack(limit=24)]}

    def _append(self,kind,row):
        with self.lock:
            target=self.notices if kind=='usd' else self.events
            if len(target)<16:target.append(row)
            else:self.overflow[kind]+=1

    def _usd(self,notice,sender):
        try:
            target=Sdf.Path(ISO)
            relevant=[];truncated=False;examined=0
            for kind,paths in (('resynced',notice.GetResyncedPaths()),('changed_info',notice.GetChangedInfoOnlyPaths())):
                for path in paths:
                    if examined==64:truncated=True;break
                    examined+=1
                    if path==target or (kind=='resynced' and target.HasPrefix(path)):
                        fields=list(notice.GetChangedFields(path))
                        relevant.append({'kind':kind,'path':str(path),
                                         'fields':[str(x) for x in fields[:16]],'fields_truncated':len(fields)>16})
                if truncated:break
            if relevant:
                self._append('usd',{**self._stamp(),'paths':relevant,'examined_paths':examined,'paths_truncated':truncated})
        except Exception as exc:
            with self.lock:
                if len(self.callback_errors)<16:self.callback_errors.append({'callback':'usd','type':type(exc).__name__,'message':str(exc)})

    def _carb(self,item,event_type):
        try:
            # Do not retain Item, read its payload, serialize USD or control XR.
            self._append('carb',{**self._stamp(),'event_type':str(event_type)})
        except Exception as exc:
            with self.lock:
                if len(self.callback_errors)<16:self.callback_errors.append({'callback':'carb','type':type(exc).__name__,'message':str(exc)})

    def register(self):
        self.listener=Tf.Notice.Register(Usd.Notice.ObjectsChanged,self._usd,self.stage)
        try:self.subscription=self.settings.subscribe_to_node_change_events(FILM,self._carb)
        except Exception:
            self.listener.Revoke();self.listener=None
            raise

    def main_snapshot(self,label):
        spec=self.stage.GetRootLayer().GetAttributeAtPath(ISO)
        attr=self.stage.GetAttributeAtPath(ISO)
        has_default=bool(spec is not None and spec.HasInfo('default'))
        return {'label':label,'utc':datetime.now(timezone.utc).isoformat(),'monotonic':time.monotonic(),
                'root':self.stage.GetRootLayer().identifier,'edit_target':self.stage.GetEditTarget().GetLayer().identifier,
                'spec_present':spec is not None,'has_authored_default':has_default,
                'default':detached(spec.GetInfo('default')) if has_default else None,
                'default_type':type(spec.GetInfo('default')).__name__ if has_default else 'NO_AUTHORED_DEFAULT',
                'composed':detached(attr.Get()) if attr else None,
                'composed_type':type(attr.Get()).__name__ if attr else 'ABSENT_ATTRIBUTE',
                'settings':{k:{'value':detached(self.settings.get(k)),'type':type(self.settings.get(k)).__name__} for k in KEYS}}

    def records(self):
        with self.lock:return {'usd_notices':list(self.notices),'film_iso_events':list(self.events),
                               'overflow':dict(self.overflow),'callback_errors':list(self.callback_errors)}

    def release(self):
        before=int(self.listener is not None)+int(self.subscription is not None)
        errors=[]
        if self.listener is not None:
            try:self.listener.Revoke();self.listener=None
            except Exception as exc:errors.append({'api':'Revoke','type':type(exc).__name__,'message':str(exc)})
        if self.subscription is not None:
            try:self.settings.unsubscribe_to_change_events(self.subscription);self.subscription=None
            except Exception as exc:errors.append({'api':'unsubscribe_to_change_events','type':type(exc).__name__,'message':str(exc)})
        return {'before':before,'after':int(self.listener is not None)+int(self.subscription is not None),'errors':errors}
