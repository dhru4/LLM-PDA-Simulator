"""Bounded owner snapshots, one joined off-thread writer, marker-scoped timing."""
import asyncio
from collections import deque
import hashlib
import json
import math
from pathlib import Path
import sys
import threading
import time
from types import CodeType


def primitives(value,depth=0,budget=None):
    budget=[1024] if budget is None else budget
    budget[0]-=1
    if budget[0]<0 or depth>8:raise ValueError('snapshot_bound')
    if value is None or type(value) is bool:return value
    if type(value) in (int,float):
        if not math.isfinite(value):raise ValueError('snapshot_number')
        return value
    if type(value) is str and len(value)<=256:return value
    if type(value) in (list,tuple) and len(value)<=64:return [primitives(item,depth+1,budget) for item in value]
    if type(value) is dict and len(value)<=32 and all(type(key) is str and len(key)<=64 for key in value):
        return {key:primitives(item,depth+1,budget) for key,item in value.items()}
    raise ValueError('snapshot_type')


class ProfileWindow:
    LABELS=frozenset(('gateway','dispatcher','observe','lifecycle'))

    def __init__(self,targets,clock=time.perf_counter,*,monitoring=None,verify_codes=None):
        self.targets=dict(targets);self.clock=clock;self.owner=threading.get_ident()
        self.monitoring=getattr(sys,'monitoring',None) if monitoring is None else monitoring
        self.verify_codes=verify_codes
        self.rows=deque(maxlen=512);self.stack=[];self.last={};self.counts={label:0 for label in targets.values()}
        self.histogram={label:[0,0,0] for label in targets.values()}
        self.maximum_gap={label:0.0 for label in targets.values()};self.maximum_duration=dict(self.maximum_gap)
        self.active=False;self.armed=False;self.failed=False;self.reason=None;self.start=None;self.end=None;self.arm_utc=None
        self.cost=0.0;self.maximum_handler=0.0;self.calls=0;self.partial_returns=0
        self.setup_cost=0.0;self.teardown_cost=0.0;self.teardown_after_window=0.0
        self.slot=None;self.claimed=False;self.dirty=False;self.registered=[];self.enabled=[];self.before=None
        self.name='llmpda.task32.qa13.local.'+format(id(self),'x')
        self.cleanup_complete=True;self.cleanup_attempted=False;self.foreign_unchanged=True;self.code_identity_valid=True;self.global_zero=True
        self.profile_before=None;self.start_callback=None;self.return_callback=None

    def fail(self,reason):
        self.failed=True
        if self.reason is None:self.reason=reason

    def _state(self,slot):
        m=self.monitoring
        return (m.get_tool(slot),m.get_events(slot),tuple(m.get_local_events(slot,code) for code in self.targets))

    def _codes_current(self):
        if self.verify_codes is None:return True
        current=tuple(self.verify_codes());expected=tuple(self.targets)
        return len(current)==len(expected) and all(left is right for left,right in zip(current,expected))

    def arm(self):
        if self.armed:return
        self.armed=True;began=self.clock();self.profile_before=sys.getprofile()
        try:
            if threading.get_ident()!=self.owner:raise RuntimeError('owner_thread')
            if len(self.targets)!=4 or set(self.targets.values())!=self.LABELS or any(type(code) is not CodeType or code.co_flags&(0x20|0x80|0x200) for code in self.targets):raise RuntimeError('codes')
            if not self._codes_current():raise RuntimeError('code_replaced')
            m=self.monitoring
            if m is None or any(not callable(getattr(m,name,None)) for name in ('use_tool_id','free_tool_id','get_tool','get_events','get_local_events','set_local_events','register_callback')):raise RuntimeError('api')
            self.mask=m.events.PY_START|m.events.PY_RETURN
            if m.events.NO_EVENTS!=0 or m.events.PY_START!=1 or m.events.PY_RETURN!=4:raise RuntimeError('events')
            self.before=tuple(self._state(slot) for slot in range(6))
            for slot in (3,4):
                name,global_mask,local_masks=self.before[slot]
                if name is None and global_mask==0 and all(value==0 for value in local_masks):
                    self.slot=slot;self.cleanup_complete=False
                    m.use_tool_id(slot,self.name);self.claimed=True;break
            if not self.claimed:raise RuntimeError('slot')
            if self._state(self.slot)!=(self.name,0,(0,0,0,0)):raise RuntimeError('claim')
            self.start_callback=self._on_start;self.return_callback=self._on_return
            for event,callback in ((m.events.PY_START,self.start_callback),(m.events.PY_RETURN,self.return_callback)):
                entry=[event,callback,False];self.registered.append(entry)
                previous=m.register_callback(self.slot,event,callback)
                if previous is not None:
                    m.register_callback(self.slot,event,previous);self.registered.pop();self.dirty=True
                    raise RuntimeError('callback_residue')
                entry[2]=True
            self.start=began;self.arm_utc=time.time();self.active=True
            for code in self.targets:
                self.enabled.append(code);m.set_local_events(self.slot,code,self.mask)
                if m.get_local_events(self.slot,code)!=self.mask or m.get_events(self.slot)!=0:raise RuntimeError('activation')
        except BaseException:
            self.fail('setup')
            self.stop()
        finally:
            self.setup_cost=max(0,self.clock()-began);self.cost=min(60000,self.cost+self.setup_cost)
            self.maximum_handler=max(self.maximum_handler,self.setup_cost)

    def check(self):
        if not self.active:return
        try:
            if threading.get_ident()!=self.owner:raise RuntimeError('owner_thread')
            if not self._codes_current():self.code_identity_valid=False;raise RuntimeError('code_replaced')
            if self._state(self.slot)!=(self.name,0,(self.mask,)*4):raise RuntimeError('ownership')
            if sys.getprofile() is not self.profile_before:raise RuntimeError('profile_changed')
        except BaseException:self.fail('ownership')
        if self.failed or self.clock()-self.start>=30:self.stop()

    def stop(self):
        began=self.clock()
        if self.active:self.end=began
        self.active=False
        if self.stack:
            self.partial_returns=min(65535,self.partial_returns+len(self.stack));self.stack.clear();self.fail('unmatched')
        if self.slot is None:return
        if self.cleanup_attempted:return
        self.cleanup_attempted=True
        m=self.monitoring;clean=not self.dirty
        try:
            if threading.get_ident()!=self.owner:raise RuntimeError('owner_thread')
            if m.get_tool(self.slot)!=self.name:
                # An acquisition race or foreign owner is never ours to clear.
                if not self.claimed:
                    self.foreign_unchanged=self.before is not None and all(self._state(slot)==self.before[slot] for slot in range(6))
                    self.cleanup_complete=True;self.slot=None;return
                raise RuntimeError('owner_lost')
            for code in reversed(self.enabled):
                try:
                    mask=m.get_local_events(self.slot,code)
                    if mask==self.mask:m.set_local_events(self.slot,code,0)
                    elif mask!=0:clean=False
                    if m.get_local_events(self.slot,code)!=0:clean=False
                except BaseException:clean=False
            for event,callback,confirmed in reversed(self.registered):
                try:
                    previous=m.register_callback(self.slot,event,None)
                    if previous is not callback and (confirmed or previous is not None):
                        clean=False
                        if previous is not None:m.register_callback(self.slot,event,previous)
                except BaseException:clean=False
            self.global_zero=m.get_events(self.slot)==0
            clean=clean and self.global_zero and all(m.get_local_events(self.slot,code)==0 for code in self.targets)
            if clean:
                m.free_tool_id(self.slot);clean=m.get_tool(self.slot) is None
            self.cleanup_complete=clean
            if self.before is not None:
                self.foreign_unchanged=all(self._state(slot)==self.before[slot] for slot in range(6))
            if not clean or not self.foreign_unchanged or sys.getprofile() is not self.profile_before:self.fail('cleanup')
        except BaseException:self.cleanup_complete=False;self.fail('cleanup')
        finally:
            duration=max(0,self.clock()-began);self.teardown_cost+=duration
            self.teardown_after_window+=duration
            self.maximum_handler=max(self.maximum_handler,duration)
            if self.cleanup_complete:
                self.targets.clear();self.verify_codes=None;self.enabled.clear();self.registered.clear()
                self.start_callback=self.return_callback=None;self.before=None;self.slot=None;self.profile_before=None

    def _on_start(self,code,offset):
        try:self._event(code,offset,False)
        except BaseException:self.fail('callback')
    def _on_return(self,code,offset,_ignored):
        try:self._event(code,offset,True)
        except BaseException:self.fail('callback')

    def _event(self,code,offset,is_return):
        began=self.clock()
        try:
            if threading.get_ident()!=self.owner:self.fail('thread');return
            if not self.active or self.failed:return
            label=next((label for target,label in self.targets.items() if target is code),None)
            if type(offset) is not int or label is None:self.fail('code');return
            if not is_return:
                if len(self.stack)>=8:self.fail('depth');return
                gap=max(0,began-self.last.get(label,began));self.last[label]=began
                self.stack.append((code,label,began,gap))
            else:
                if not self.stack or self.stack[-1][0] is not code:self.fail('unmatched');return
                _,label,start,gap=self.stack.pop();duration=max(0,began-start)
                self.calls=min(65535,self.calls+1);self.counts[label]=min(65535,self.counts[label]+1)
                bucket=0 if duration<=.001 else 1 if duration<=.01 else 2
                self.histogram[label][bucket]=min(65535,self.histogram[label][bucket]+1)
                self.maximum_gap[label]=max(self.maximum_gap[label],min(60000,gap*1000));self.maximum_duration[label]=max(self.maximum_duration[label],min(60000,duration*1000))
                self.rows.append(dict(label=label,start_ms=min(60000,max(0,(start-self.start)*1000)),gap_ms=min(60000,gap*1000),duration_ms=min(60000,duration*1000),overbound=gap>60 or duration>60))
        except BaseException:self.fail('callback')
        finally:
            duration=max(0,self.clock()-began);self.cost=min(60000,self.cost+duration);self.maximum_handler=max(self.maximum_handler,duration)

    def snapshot(self,owner_cost=0.0,owner_max=0.0):
        elapsed=0 if self.start is None else max(0,(self.end if self.end is not None else self.clock())-self.start)
        cost=self.cost+owner_cost
        enough=bool(self.counts) and all(count>=2 for count in self.counts.values())
        quality=self.armed and self.start is not None and not self.failed and enough and elapsed>0 and cost<=elapsed*.05 and max(self.maximum_handler,owner_max)<=.05
        return dict(armed=self.armed,active=self.active,started=self.start is not None,arm_utc=self.arm_utc,failed=self.failed,restored=not self.active and self.cleanup_complete,
          evidence_quality='usable' if quality else 'UNKNOWN',enough_observations=enough,window_ms=min(60000,elapsed*1000),instrumentation_ms=min(60000,cost*1000),
          maximum_handler_ms=min(60000,max(self.maximum_handler,owner_max)*1000),overhead_fraction=min(1,cost/elapsed) if elapsed else None,
          records=list(self.rows),counts=dict(self.counts),histogram={key:list(value) for key,value in self.histogram.items()},
          maximum_gap_ms=dict(self.maximum_gap),maximum_duration_ms=dict(self.maximum_duration),total_count=self.calls,partial_returns=self.partial_returns,
          ring_overwritten=self.calls>len(self.rows),clock='perf_counter_monotonic',no_frames_or_arguments=True,
          monitoring='local_PY_START_PY_RETURN',global_events_zero=self.global_zero,foreign_unchanged=self.foreign_unchanged,
          code_identity_valid=self.code_identity_valid,cleanup_failed=not self.cleanup_complete,failure_reason=self.reason,
          setup_ms=min(60000,self.setup_cost*1000),teardown_ms=min(60000,self.teardown_cost*1000),teardown_after_window_ms=min(60000,self.teardown_after_window*1000),
          metric_limit='Measured callback and owner work excludes unmeasured VM event delivery overhead; no empirical slowdown claim.')


class Observation:
    def __init__(self,out,targets,clock=time.perf_counter,writer=None):
        self.out=Path(out);self.clock=clock;self.profile=ProfileWindow(targets,clock)
        self.samples=deque(maxlen=512);self.pending_samples=[];self.sample_count=0;self.written_samples=0;self.sample_overflow=False
        self.task=None;self.last_flush=0;self.write=writer or self._write
        self.paths=set();self.archives=[];self.verified=set();self.pending_paths=[];self.owner_cost=0.0;self.owner_max=0.0;self.failed=False;self.first_failure=None;self.failure_receipt_written=False

    def fail(self,operation,error=None):
        self.failed=True
        if self.first_failure is not None:return
        operations={'tick','sample','archive','flush','finish'}
        names={'ValueError','TypeError','RuntimeError','OSError','PermissionError','FileNotFoundError','CancelledError','AssertionError'}
        name=type(error).__name__ if error is not None else 'BoundExceeded'
        self.first_failure={'operation':operation if operation in operations else 'OTHER',
                            'exception_name':name if name in names or name=='BoundExceeded' else 'OTHER',
                            'utc':time.time()}

    def persist_failure(self,write):
        """One finite owner-thread receipt after the final worker has joined."""
        if self.first_failure is None or self.failure_receipt_written:return
        write('observer_first_failure.json',dict(self.first_failure))
        self.failure_receipt_written=True

    def measured(self,began):
        if self.profile.start is not None and began>=self.profile.start and (self.profile.end is None or began<=self.profile.end):
            now=self.clock();cost=max(0,(now if self.profile.end is None else min(now,self.profile.end))-began)
            self.owner_cost=min(60000,self.owner_cost+cost);self.owner_max=max(self.owner_max,max(0,now-began))

    def tick(self):
        began=self.clock()
        try:
            marker=self.out/'control-profile-arm.json'
            if not self.profile.armed and marker.exists():
                if marker.stat().st_size>128:raise ValueError('marker_bound')
                if json.loads(marker.read_text(encoding='utf-8'))!={'arm':True}:raise ValueError('marker_schema')
                self.profile.arm();self.last_flush=0
            self.profile.check()
            self.flush()
        except BaseException as error:self.fail('tick',error);self.profile.stop()
        finally:self.measured(began)

    def sample(self,row,began):
        try:
            if self.sample_count>=4096 or len(self.pending_samples)>=512:
                self.fail('sample');self.sample_overflow=True;return
            copied=primitives(row);self.samples.append(copied);self.pending_samples.append(copied);self.sample_count+=1
        except (ValueError,TypeError) as error:self.fail('sample',error)
        finally:self.measured(began)

    def archive(self,paths):
        for path in paths:
            if not path or path in self.paths:continue
            if len(self.paths)>=16:self.fail('archive');continue
            self.paths.add(path);self.pending_paths.append(path)

    def payload(self):
        return dict(samples=list(self.samples),new_samples=list(self.pending_samples),sample_count=self.sample_count,
          sample_overflow=self.sample_overflow,profile=self.profile.snapshot(self.owner_cost,self.owner_max),failed=self.failed,first_failure=None if self.first_failure is None else dict(self.first_failure))

    def flush(self,force=False,final=False):
        if self.task is not None:
            if not self.task.done():return
            try:self.task.result()
            except BaseException as error:self.fail('flush',error)
            self.task=None
        if not force and self.clock()-self.last_flush<2:return
        self.last_flush=self.clock();payload=self.payload();paths=tuple(self.pending_paths);self.pending_paths.clear()
        payload['final']=final
        self.pending_samples.clear()
        self.task=asyncio.create_task(asyncio.to_thread(self.write,payload,paths))

    def _write(self,payload,paths):
        # This single owned worker owns serialization, hashing and artifact I/O.
        chunk=''.join(json.dumps(row,separators=(',',':'))+'\n' for row in payload['new_samples'])
        if self.written_samples+len(payload['new_samples'])>4096 or len(chunk.encode('utf-8'))>8*1024*1024:raise ValueError('sample_bound')
        if chunk:
            with (self.out/'native_samples.ndjson').open('a',encoding='utf-8') as stream:stream.write(chunk)
            self.written_samples+=len(payload['new_samples'])
        for source in paths:
            path=Path(source)
            if path.stat().st_size>64*1024*1024:raise ValueError('archive_bound')
            data=path.read_bytes();digest=hashlib.sha256(data).hexdigest()
            destination=self.out/('scientific_'+str(len(self.archives))+'_'+path.name)
            with destination.open('xb') as stream:stream.write(data)
            if hashlib.sha256(path.read_bytes()).hexdigest()!=digest or hashlib.sha256(destination.read_bytes()).hexdigest()!=digest:raise ValueError('archive_changed')
            self.archives.append(dict(original=str(path),copy=destination.name,sha256=digest))
        if payload['final']:
            for item in self.archives:
                if item['original'] in self.verified:continue
                for path in (Path(item['original']),self.out/item['copy']):
                    if path.stat().st_size>64*1024*1024 or hashlib.sha256(path.read_bytes()).hexdigest()!=item['sha256']:raise ValueError('final_archive_changed')
                self.verified.add(item['original'])
        values={'native_samples.json':payload['samples'],'observer_quality.json':dict(sample_count=payload['sample_count'],written_samples=self.written_samples,sample_overflow=payload['sample_overflow'],ring_overwritten=payload['sample_count']>len(payload['samples']),failed=payload['failed'],first_failure=payload['first_failure']),
                'control_profile.json':payload['profile'],'scientific_logs.json':list(self.archives)}
        if payload['samples']:values['native_current.json']=payload['samples'][-1]
        for name,value in values.items():
            text=json.dumps(value,separators=(',',':'))
            if len(text.encode('utf-8'))>8*1024*1024:raise ValueError('flush_bound')
            temporary=self.out/(name+'.tmp');temporary.write_text(text,encoding='utf-8');temporary.replace(self.out/name)
        if payload['profile']['armed'] and not (self.out/'control-profile-armed.json').exists():
            available=payload['profile']['active'] and payload['profile']['started'] and not payload['profile']['failed']
            with (self.out/'control-profile-armed.json').open('x',encoding='utf-8') as stream:json.dump(dict(armed=available,utc=time.time(),arm_utc=payload['profile']['arm_utc'],quality_pending=available),stream)

    async def finish(self):
        self.profile.stop()
        if self.task is not None:
            try:await self.task
            except BaseException as error:self.fail('finish',error)
            self.task=None
        self.flush(force=True,final=True)
        if self.task is not None:
            try:await self.task
            except BaseException as error:self.fail('finish',error)
            self.task=None
        return not self.failed and self.profile.armed and self.profile.snapshot(self.owner_cost,self.owner_max)['evidence_quality']=='usable'
