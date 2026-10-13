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

from observation import Observation,ProfileWindow,primitives
HERE=Path(__file__).resolve().parent

def observed():return 1
def target():return {(observed.__code__.co_filename,observed.__code__.co_qualname):'observe'}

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
            self.assertTrue(profile.failed);self.assertIsNone(profile.start)
            profile.stop();self.assertIs(sys.getprofile(),previous)
        finally:sys.setprofile(None)
        now=[1.0];profile=ProfileWindow(target(),lambda:now[0])
        try:
            profile.arm();observed();observed();now[0]=31.001;observed()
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
            previous=lambda *_:None;sys.setprofile(previous)
            try:observer.tick();self.assertIs(sys.getprofile(),previous)
            finally:sys.setprofile(None)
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

if __name__=='__main__':unittest.main(verbosity=2)
