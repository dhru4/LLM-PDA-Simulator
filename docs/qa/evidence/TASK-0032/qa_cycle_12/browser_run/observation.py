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
    def __init__(self,targets,clock=time.perf_counter):
        self.targets=dict(targets);self.clock=clock;self.owner=threading.get_ident()
        self.rows=deque(maxlen=512);self.stack=[];self.last={};self.counts={label:0 for label in targets.values()}
        self.histogram={label:[0,0,0] for label in targets.values()}
        self.maximum_gap={label:0.0 for label in targets.values()};self.maximum_duration=dict(self.maximum_gap)
        self.active=False;self.armed=False;self.failed=False;self.start=None;self.end=None;self.arm_utc=None
        self.cost=0.0;self.maximum_handler=0.0;self.calls=0;self.partial_returns=0

    def arm(self):
        if self.armed:return
        self.armed=True
        if sys.getprofile() is not None:self.failed=True;return
        self.start=self.clock();self.arm_utc=time.time();self.active=True;sys.setprofile(self.callback)

    def stop(self):
        if self.active:
            sys.setprofile(None);self.active=False;self.end=self.clock()
            self.partial_returns=min(65535,self.partial_returns+len(self.stack));self.stack.clear()

    def callback(self,frame,event,_ignored):
        began=self.clock()
        try:
            if threading.get_ident()!=self.owner:return
            if began-self.start>=30:self.stop();return
            if event not in ('call','return'):return
            label=self.targets.get((frame.f_code.co_filename,frame.f_code.co_qualname))
            if label is None:return
            if event=='call':
                if len(self.stack)>=8:self.failed=True;self.stop();return
                gap=max(0.0,began-self.last.get(label,began));self.last[label]=began
                self.stack.append((label,began,gap))
            else:
                if not self.stack or self.stack[-1][0]!=label:self.failed=True;self.stop();return
                label,start,gap=self.stack.pop();duration=max(0.0,began-start)
                self.calls=min(65535,self.calls+1);self.counts[label]=min(65535,self.counts[label]+1)
                bucket=0 if duration<=.001 else 1 if duration<=.01 else 2
                self.histogram[label][bucket]=min(65535,self.histogram[label][bucket]+1)
                self.maximum_gap[label]=max(self.maximum_gap[label],min(60000,gap*1000))
                self.maximum_duration[label]=max(self.maximum_duration[label],min(60000,duration*1000))
                self.rows.append(dict(label=label,start_ms=min(60000,max(0,(start-self.start)*1000)),gap_ms=min(60000,gap*1000),duration_ms=min(60000,duration*1000),overbound=gap>60 or duration>60))
        except BaseException:self.failed=True;self.stop()
        finally:
            cost=max(0.0,self.clock()-began);self.cost=min(60000,self.cost+cost);self.maximum_handler=max(self.maximum_handler,cost)

    def snapshot(self,owner_cost=0.0,owner_max=0.0):
        elapsed=0 if self.start is None else max(0,(self.end if self.end is not None else self.clock())-self.start)
        cost=self.cost+owner_cost
        enough=bool(self.counts) and all(count>=2 for count in self.counts.values())
        quality=self.armed and self.start is not None and not self.failed and enough and elapsed>0 and cost<=elapsed*.05 and max(self.maximum_handler,owner_max)<=.05
        return dict(armed=self.armed,active=self.active,started=self.start is not None,arm_utc=self.arm_utc,failed=self.failed,restored=not self.active,
          evidence_quality='usable' if quality else 'UNKNOWN',enough_observations=enough,window_ms=min(60000,elapsed*1000),instrumentation_ms=min(60000,cost*1000),
          maximum_handler_ms=min(60000,max(self.maximum_handler,owner_max)*1000),overhead_fraction=min(1,cost/elapsed) if elapsed else None,
          records=list(self.rows),counts=dict(self.counts),histogram={key:list(value) for key,value in self.histogram.items()},
          maximum_gap_ms=dict(self.maximum_gap),maximum_duration_ms=dict(self.maximum_duration),total_count=self.calls,partial_returns=self.partial_returns,
          ring_overwritten=self.calls>len(self.rows),clock='perf_counter_monotonic',no_frames_or_arguments=True)


class Observation:
    def __init__(self,out,targets,clock=time.perf_counter,writer=None):
        self.out=Path(out);self.clock=clock;self.profile=ProfileWindow(targets,clock)
        self.samples=deque(maxlen=512);self.pending_samples=[];self.sample_count=0;self.written_samples=0;self.sample_overflow=False
        self.task=None;self.last_flush=0;self.write=writer or self._write
        self.paths=set();self.archives=[];self.verified=set();self.pending_paths=[];self.owner_cost=0.0;self.owner_max=0.0;self.failed=False

    def measured(self,began):
        if self.profile.start is not None and began>=self.profile.start and (self.profile.end is None or began<=self.profile.end):
            cost=max(0,self.clock()-began);self.owner_cost=min(60000,self.owner_cost+cost);self.owner_max=max(self.owner_max,cost)

    def tick(self):
        began=self.clock()
        try:
            marker=self.out/'control-profile-arm.json'
            if not self.profile.armed and marker.exists():
                if marker.stat().st_size>128:raise ValueError('marker_bound')
                if json.loads(marker.read_text(encoding='utf-8'))!={'arm':True}:raise ValueError('marker_schema')
                self.profile.arm();self.last_flush=0
            if self.profile.active and self.clock()-self.profile.start>=30:self.profile.stop()
            self.flush()
        except BaseException:self.failed=True;self.profile.stop()
        finally:self.measured(began)

    def sample(self,row,began):
        try:
            if self.sample_count>=4096 or len(self.pending_samples)>=512:
                self.failed=True;self.sample_overflow=True;return
            copied=primitives(row);self.samples.append(copied);self.pending_samples.append(copied);self.sample_count+=1
        except (ValueError,TypeError):self.failed=True
        finally:self.measured(began)

    def archive(self,paths):
        for path in paths:
            if not path or path in self.paths:continue
            if len(self.paths)>=16:self.failed=True;continue
            self.paths.add(path);self.pending_paths.append(path)

    def payload(self):
        return dict(samples=list(self.samples),new_samples=list(self.pending_samples),sample_count=self.sample_count,
          sample_overflow=self.sample_overflow,profile=self.profile.snapshot(self.owner_cost,self.owner_max),failed=self.failed)

    def flush(self,force=False,final=False):
        if self.task is not None:
            if not self.task.done():return
            try:self.task.result()
            except BaseException:self.failed=True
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
        values={'native_samples.json':payload['samples'],'observer_quality.json':dict(sample_count=payload['sample_count'],written_samples=self.written_samples,sample_overflow=payload['sample_overflow'],ring_overwritten=payload['sample_count']>len(payload['samples']),failed=payload['failed']),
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
            except BaseException:self.failed=True
            self.task=None
        self.flush(force=True,final=True)
        if self.task is not None:
            try:await self.task
            except BaseException:self.failed=True
            self.task=None
        return not self.failed and self.profile.armed and self.profile.snapshot(self.owner_cost,self.owner_max)['evidence_quality']=='usable'
