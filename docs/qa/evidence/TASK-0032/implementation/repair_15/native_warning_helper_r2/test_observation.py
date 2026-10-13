import asyncio
import ast
import json
from pathlib import Path
import sys
import tempfile
import threading
import time
import unittest
from unittest.mock import patch

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from observation import Observation,ProfileWindow,primitives

RETURN_VALUE=1
RAISE=None
def observed(depth=0):
    if RAISE is not None:raise RAISE
    if depth:return observed(depth-1)
    return RETURN_VALUE
def lifecycle():return observed()
def dispatcher():return lifecycle()
def gateway():return dispatcher()
def unrelated():return 11
def target():return dict(zip((fn.__code__ for fn in (gateway,dispatcher,observed,lifecycle)),('gateway','dispatcher','observe','lifecycle')))

class FakeMonitoring:
    class events:
        PY_START=1;PY_RETURN=4;NO_EVENTS=0
    def __init__(self,occupied=False,fail=None,after=False,race=False):
        self.owners=[None]*6;self.globals=[0]*6;self.locals={};self.callbacks={};self.history=[]
        self.fail=fail;self.after=after;self.race=race;self.calls={}
        if occupied:self.owners[3]=self.owners[4]='foreign'
    def invoke(self,name,operation):
        self.calls[name]=self.calls.get(name,0)+1;self.history.append(name)
        fault=self.fail==(name,self.calls[name])
        if fault and not self.after:raise RuntimeError('injected')
        result=operation()
        if fault:raise RuntimeError('injected')
        return result
    def get_tool(self,slot):return self.owners[slot]
    def get_events(self,slot):return self.globals[slot]
    def get_local_events(self,slot,code):return self.locals.get((slot,code),0)
    def use_tool_id(self,slot,name):
        if self.race:self.owners[slot]='racing_foreign';raise ValueError('race')
        if self.owners[slot] is not None:raise ValueError('occupied')
        self.invoke('use_tool_id',lambda:self.owners.__setitem__(slot,name))
    def free_tool_id(self,slot):self.invoke('free_tool_id',lambda:self.owners.__setitem__(slot,None))
    def set_local_events(self,slot,code,mask):self.invoke('set_local_events',lambda:self.locals.__setitem__((slot,code),mask))
    def register_callback(self,slot,event,callback):
        def replace():
            prior=self.callbacks.get((slot,event));self.callbacks[(slot,event)]=callback;return prior
        return self.invoke('register_callback',replace)

INTEGRATION={}

class LocalMonitoringTests(unittest.TestCase):
    def test_local_monitoring_exact_codes_exclude_unrelated_activity(self):
        self.assertEqual(sys.version_info[:3],(3,12,13))
        profile=ProfileWindow(target());before=[sys.monitoring.get_tool(i) for i in range(6)]
        try:
            profile.arm();self.assertTrue(profile.active)
            for _ in range(200):gateway()
            counts=dict(profile.counts);cost=profile.cost
            for _ in range(2000):unrelated()
            self.assertEqual(profile.counts,counts);self.assertEqual(profile.cost,cost)
            self.assertEqual(set(counts.values()),{200});self.assertEqual(sys.monitoring.get_events(profile.slot),0)
            self.assertTrue(all(sys.monitoring.get_local_events(profile.slot,code)==5 for code in target()))
        finally:profile.stop()
        self.assertTrue(profile.cleanup_complete);self.assertTrue(profile.foreign_unchanged)
        self.assertEqual([sys.monitoring.get_tool(i) for i in range(6)],before)
        self.assertEqual(profile.targets,{});self.assertIsNone(profile.start_callback);self.assertIsNone(profile.return_callback)
        INTEGRATION['exact_codes']=profile.snapshot()

    def test_local_monitoring_respects_foreign_tools_and_dirty_slots(self):
        api=FakeMonitoring(occupied=True);profile=ProfileWindow(target(),monitoring=api);profile.arm()
        self.assertTrue(profile.failed);self.assertEqual(api.owners[3:5],['foreign','foreign']);self.assertEqual(api.history,[])
        api=FakeMonitoring();api.globals[3]=8
        profile=ProfileWindow(target(),monitoring=api);profile.arm();self.assertEqual(profile.slot,4);profile.stop()
        self.assertEqual(api.globals[3],8);self.assertTrue(profile.foreign_unchanged)
        api=FakeMonitoring();api.locals[(3,observed.__code__)]=8
        profile=ProfileWindow(target(),monitoring=api);profile.arm();self.assertEqual(profile.slot,4);profile.stop();self.assertEqual(api.locals[(3,observed.__code__)],8)
        api=FakeMonitoring(race=True);profile=ProfileWindow(target(),monitoring=api);profile.arm()
        self.assertTrue(profile.failed);self.assertEqual(api.owners[3],'racing_foreign');self.assertFalse(profile.foreign_unchanged)
        foreign=lambda *_:None;api=FakeMonitoring();api.callbacks[(3,1)]=foreign
        profile=ProfileWindow(target(),monitoring=api);profile.arm()
        self.assertTrue(profile.failed);self.assertFalse(profile.cleanup_complete);self.assertIs(api.callbacks[(3,1)],foreign);self.assertEqual(api.owners[3],profile.name)
        api=FakeMonitoring();profile=ProfileWindow(target(),monitoring=api);profile.arm();slot=profile.slot
        api.callbacks[(slot,4)]=foreign;profile.stop()
        self.assertFalse(profile.cleanup_complete);self.assertIs(api.callbacks[(slot,4)],foreign);self.assertEqual(api.owners[slot],profile.name)

    def test_local_monitoring_cleans_partial_setup_stop_and_cancel(self):
        for method,count in [('register_callback',1),('register_callback',2),*[("set_local_events",n) for n in range(1,5)]]:
            for after in (False,True):
                with self.subTest(method=method,count=count,after=after):
                    api=FakeMonitoring(fail=(method,count),after=after);profile=ProfileWindow(target(),monitoring=api)
                    profile.arm();self.assertTrue(profile.failed);self.assertTrue(profile.cleanup_complete)
                    self.assertEqual(api.owners,[None]*6);self.assertTrue(all(value==0 for value in api.locals.values()));self.assertTrue(all(value is None for value in api.callbacks.values()))
        profile=ProfileWindow(target())
        try:
            profile.arm();gateway();raise asyncio.CancelledError()
        except asyncio.CancelledError:pass
        finally:profile.stop()
        count=profile.calls;gateway();self.assertEqual(profile.calls,count);self.assertTrue(profile.cleanup_complete)
        for method in ('register_callback','set_local_events','free_tool_id'):
            api=FakeMonitoring();profile=ProfileWindow(target(),monitoring=api);profile.arm()
            api.fail=(method,api.calls.get(method,0)+1);profile.stop()
            self.assertTrue(profile.failed);self.assertFalse(profile.cleanup_complete)
            history=list(api.history);profile.stop();self.assertEqual(api.history,history,'no automatic cleanup retry')

    def test_local_monitoring_exception_unmatched_and_wrong_thread_fail_closed(self):
        global RAISE
        error=ValueError('synthetic-primary');profile=ProfileWindow(target())
        try:
            profile.arm();RAISE=error
            try:gateway()
            except ValueError as caught:self.assertIs(caught,error)
        finally:RAISE=None;profile.stop()
        self.assertTrue(profile.failed);self.assertGreater(profile.partial_returns,0);self.assertEqual(profile.calls,0);self.assertTrue(profile.cleanup_complete)
        profile=ProfileWindow(target())
        try:profile.arm();worker=threading.Thread(target=gateway);worker.start();worker.join()
        finally:profile.stop()
        self.assertTrue(profile.failed);self.assertEqual(profile.reason,'thread')
        profile=ProfileWindow(target())
        try:profile.arm();observed(10)
        finally:profile.stop()
        self.assertTrue(profile.failed);self.assertEqual(profile.reason,'depth')
        codes=list(target());profile=ProfileWindow(target(),verify_codes=lambda:tuple(codes))
        replacement=codes[0].replace();self.assertEqual(replacement,codes[0]);self.assertIsNot(replacement,codes[0])
        try:profile.arm();codes[0]=replacement;profile.check()
        finally:profile.stop()
        self.assertFalse(profile.code_identity_valid);self.assertTrue(profile.failed);self.assertTrue(profile.cleanup_complete)
        profile=ProfileWindow(target(),monitoring=FakeMonitoring())
        try:profile.arm();profile.start_callback(gateway.__code__.replace(),0)
        finally:profile.stop()
        self.assertEqual(profile.reason,'code');self.assertEqual(profile.calls,0)

    def test_local_monitoring_preserves_quality_budgets_redaction_and_worker_join(self):
        global RETURN_VALUE,RAISE
        class Hostile:
            def __getattribute__(self,_):raise AssertionError('return inspected')
            def __repr__(self):raise AssertionError('return represented')
        value=Hostile();RETURN_VALUE=value;profile=ProfileWindow(target())
        try:profile.arm();self.assertIs(gateway(),value)
        finally:RETURN_VALUE=1;profile.stop()
        self.assertFalse(profile.failed);self.assertNotIn('Hostile',json.dumps(profile.snapshot()))
        for fail_at in (1,2):
            class Clock:
                countdown=None
                def __call__(self):
                    if self.countdown is not None:
                        self.countdown-=1
                        if self.countdown==0:self.countdown=None;raise ValueError('clock')
                    return time.perf_counter()
            for throws in (False,True):
                clock=Clock();profile=ProfileWindow(target(),clock);primary=ValueError('primary')
                try:
                    profile.arm();clock.countdown=fail_at
                    if throws:
                        RAISE=primary
                        try:gateway()
                        except ValueError as caught:self.assertIs(caught,primary)
                    else:self.assertEqual(gateway(),1)
                finally:RAISE=None;profile.stop()
                self.assertTrue(profile.failed);self.assertEqual(profile.reason,'callback');self.assertTrue(profile.cleanup_complete)
        now=[1.0];profile=ProfileWindow(target(),lambda:now[0])
        try:
            profile.arm();gateway();gateway();now[0]=31.001;profile.check()
        finally:profile.stop()
        self.assertEqual(profile.snapshot(owner_cost=1.5,owner_max=.05)['evidence_quality'],'usable')
        self.assertEqual(profile.snapshot(owner_cost=1.501,owner_max=.05)['evidence_quality'],'UNKNOWN')
        self.assertEqual(profile.snapshot(owner_cost=1,owner_max=.05001)['evidence_quality'],'UNKNOWN')

    def test_local_monitoring_overhead_accounting_in_exact_interpreter(self):
        self.assertEqual(sys.version_info[:3],(3,12,13));profile=ProfileWindow(target());began=time.perf_counter()
        try:
            profile.arm()
            for _ in range(1000):gateway();unrelated()
            profile.check()
        finally:profile.stop()
        elapsed=time.perf_counter()-began;receipt=profile.snapshot(owner_cost=.001,owner_max=.001)
        self.assertTrue(profile.cleanup_complete);self.assertTrue(profile.foreign_unchanged)
        self.assertGreater(receipt['setup_ms'],0);self.assertGreater(receipt['teardown_ms'],0)
        self.assertGreaterEqual(receipt['instrumentation_ms'],1);self.assertLessEqual(receipt['instrumentation_ms'],elapsed*1000+1)
        self.assertEqual(len(receipt['records']),512);self.assertEqual(set(receipt['counts'].values()),{1000})
        self.assertIn('VM event delivery',receipt['metric_limit']);self.assertNotIn('setprofile',Path(HERE/'observation.py').read_text())
        INTEGRATION['accounting']=dict(receipt=receipt,synthetic_workload_ms=elapsed*1000,empirical_slowdown=None,no_benchmark_gate=True)

class ProfileTests(unittest.TestCase):
    def test_real_profiler_ring_and_finally_restoration(self):
        profile=ProfileWindow(target())
        try:
            profile.arm()
            for _ in range(600):observed()
        finally:profile.stop()
        result=profile.snapshot()
        self.assertEqual(len(result['records']),512);self.assertEqual(result['counts']['observe'],600)
        self.assertTrue(result['ring_overwritten']);self.assertIsNone(sys.getprofile())
        self.assertTrue(result['restored']);self.assertFalse(result['failed'])
        self.assertEqual(sum(result['histogram']['observe']),600)

    def test_deadline_preexisting_profiler_and_quality_limits(self):
        previous=lambda *_:None
        sys.setprofile(previous)
        try:
            profile=ProfileWindow(target());profile.arm()
            self.assertFalse(profile.failed);self.assertTrue(profile.active)
            profile.stop();self.assertIs(sys.getprofile(),previous)
        finally:sys.setprofile(None)
        now=[1.0];profile=ProfileWindow(target(),lambda:now[0])
        try:
            profile.arm();gateway();gateway();now[0]=31.001;profile.check()
            self.assertFalse(profile.active);self.assertIsNone(sys.getprofile())
        finally:profile.stop()
        self.assertEqual(profile.snapshot()['evidence_quality'],'usable')
        self.assertEqual(profile.snapshot(owner_cost=2)['evidence_quality'],'UNKNOWN')
        self.assertEqual(profile.snapshot(owner_max=.051)['evidence_quality'],'UNKNOWN')
        profile.counts['observe']=65535;profile.calls=65535
        self.assertEqual(profile.snapshot()['total_count'],65535)

    def test_snapshots_reject_objects_and_copy_primitives(self):
        source={'nested':[{'v':1}]};copy=primitives(source);source['nested'][0]['v']=2
        self.assertEqual(copy,{'nested':[{'v':1}]})
        for value in (object(),float('nan'),['x']*65,{'x':'a'*257}):
            with self.assertRaises(ValueError):primitives(value)

    def test_original_admission_lifecycle_and_shutdown_assertions_preserved(self):
        # Resolve the task evidence directory explicitly; no native imports.
        original=HERE.parents[2]/'qa_cycle_11/browser_run/native_observer.py'
        old=ast.parse(original.read_text(encoding='utf-8'))
        new=ast.parse((HERE/'native_observer.py').read_text(encoding='utf-8'))
        def assertions(tree):
            return {ast.dump(node,include_attributes=False) for node in ast.walk(tree) if isinstance(node,ast.Call) and isinstance(node.func,ast.Name) and node.func.id in ('check','cleanup_check')}
        self.assertTrue(assertions(old)<=assertions(new))
        source=(HERE/'native_observer.py').read_text(encoding='utf-8')
        for term in ('time.monotonic()+780','time.monotonic()-trial_begin>120','frames>3000',"s['time_s']>20"):
            self.assertIn(term,source)
        self.assertLess(source.index("cleanup_check('observer_evidence_quality',await observer.finish())"),source.index("write('media_before_disable.json'"))

class WorkerTests(unittest.IsolatedAsyncioTestCase):
    async def test_one_worker_bounded_pending_and_final_join(self):
        release=threading.Event();started=threading.Event();active=0;maximum=0;calls=[]
        def writer(payload,paths):
            nonlocal active,maximum
            active+=1;maximum=max(maximum,active);started.set();release.wait(2);calls.append(payload);active-=1
        with tempfile.TemporaryDirectory() as folder:
            observer=Observation(folder,{},writer=writer)
            observer.sample({'v':1},time.perf_counter());observer.flush(force=True)
            deadline=time.monotonic()+1
            while not started.is_set() and time.monotonic()<deadline:await asyncio.sleep(.001)
            self.assertTrue(started.is_set())
            for n in range(600):observer.sample({'v':n},time.perf_counter());observer.flush(force=True)
            self.assertEqual(len(observer.pending_samples),512);self.assertTrue(observer.sample_overflow)
            self.assertEqual(maximum,1);release.set();quality=await observer.finish()
            self.assertFalse(quality);self.assertIsNone(observer.task);self.assertEqual(active,0);self.assertEqual(maximum,1)
            self.assertEqual(sum(len(value['new_samples']) for value in calls),513)

    async def test_complete_samples_append_once_and_archive_dedup(self):
        with tempfile.TemporaryDirectory() as folder:
            out=Path(folder)/'out';out.mkdir();artifact=Path(folder)/'trial.csv';artifact.write_bytes(b'approved,fixture\n')
            observer=Observation(out,{})
            for start in (0,300,600):
                for n in range(start,start+300):observer.sample({'n':n},time.perf_counter())
                observer.archive((str(artifact),));await observer.finish()
            rows=[json.loads(line) for line in (out/'native_samples.ndjson').read_text().splitlines()]
            self.assertEqual([row['n'] for row in rows],list(range(900)))
            self.assertEqual(len(json.loads((out/'native_samples.json').read_text())),512)
            self.assertEqual(len(observer.archives),1);self.assertEqual(len(list(out.glob('scientific_*trial.csv'))),1)
            quality=json.loads((out/'observer_quality.json').read_text());self.assertEqual(quality['written_samples'],900);self.assertTrue(quality['ring_overwritten']);self.assertFalse(quality['sample_overflow'])

    async def test_arm_failure_never_emits_ready_and_write_failure_marks_unknown(self):
        with tempfile.TemporaryDirectory() as folder:
            out=Path(folder);observer=Observation(out,target())
            (out/'control-profile-arm.json').write_text('{"arm":true}')
            observer.profile=ProfileWindow(target(),monitoring=FakeMonitoring(occupied=True))
            observer.tick()
            self.assertFalse(await observer.finish())
            self.assertFalse(json.loads((out/'control-profile-armed.json').read_text())['armed'])
        def fail(*_):raise OSError('test-only')
        observer=Observation('.',{},writer=fail);observer.flush(force=True)
        self.assertFalse(await observer.finish());self.assertTrue(observer.failed);self.assertIsNone(observer.task)

    async def test_final_archive_integrity_rechecked_after_deduplicated_run(self):
        with tempfile.TemporaryDirectory() as folder:
            out=Path(folder)/'out';out.mkdir();source=Path(folder)/'trial.csv';source.write_bytes(b'one')
            observer=Observation(out,{})
            observer.archive((str(source),));observer.flush(force=True);await observer.task
            source.write_bytes(b'two')
            self.assertFalse(await observer.finish());self.assertTrue(observer.failed)
            self.assertEqual(len(observer.archives),1);self.assertEqual(observer.verified,set())


class FailureMetadataTests(unittest.IsolatedAsyncioTestCase):
    async def test_final_writer_failure_receipt_survives_snapshot_and_writes_once(self):
        with tempfile.TemporaryDirectory() as folder:
            snapshots=[];receipts=[]
            def final_writer(payload,paths):
                snapshots.append(payload)
                raise OSError('SECRET final archive path /private')
            observer=Observation(folder,{},writer=final_writer)
            self.assertFalse(await observer.finish());self.assertIsNone(observer.task)
            self.assertIsNone(snapshots[0]['first_failure'])
            def write(name,value):
                receipts.append((name,value))
                (Path(folder)/name).write_text(json.dumps(value))
            observer.persist_failure(write);observer.persist_failure(write)
            self.assertEqual(len(receipts),1)
            saved=json.loads((Path(folder)/'observer_first_failure.json').read_text())
            self.assertEqual(saved,observer.first_failure)
            self.assertEqual(set(saved),{'operation','exception_name','utc'})
            self.assertEqual(saved['operation'],'finish');self.assertEqual(saved['exception_name'],'OSError')
            self.assertIs(type(saved['utc']),float)
            self.assertNotIn('SECRET',json.dumps(saved));self.assertNotIn('private',json.dumps(saved))
            receipts[0][1]['operation']='foreign';self.assertEqual(observer.first_failure['operation'],'finish')
            healthy=Observation(folder,{})
            healthy.persist_failure(write);self.assertEqual(len(receipts),1)

    async def test_first_failure_metadata_is_finite_copied_and_preserves_failure(self):
        with tempfile.TemporaryDirectory() as folder:
            observer=Observation(folder,{})
            observer.sample({'private':object()},time.perf_counter())
            first=dict(observer.first_failure)
            self.assertEqual(set(first),{'operation','exception_name','utc'})
            self.assertEqual(first['operation'],'sample');self.assertEqual(first['exception_name'],'ValueError')
            self.assertIs(type(first['utc']),float)
            observer.fail('finish',OSError('SECRET /private/path payload'))
            self.assertEqual(observer.first_failure,first)
            payload=observer.payload();payload['first_failure']['operation']='foreign'
            self.assertEqual(observer.first_failure,first)
            self.assertFalse(await observer.finish())
            saved=json.loads((Path(folder)/'observer_quality.json').read_text())
            self.assertTrue(saved['failed']);self.assertEqual(saved['first_failure'],first)
            self.assertNotIn('SECRET',json.dumps(saved));self.assertNotIn('private',json.dumps(saved))

if __name__=='__main__':unittest.main(verbosity=2)
