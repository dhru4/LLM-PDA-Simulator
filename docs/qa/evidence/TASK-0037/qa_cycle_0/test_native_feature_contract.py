import ast
import asyncio
import gc
import json
from pathlib import Path
import tempfile
import threading
import time
from types import SimpleNamespace
import unittest
import weakref
from evidence_writer import EvidenceWriter, detached, settle_completion
from observation import owner_facts, census

HERE = Path(__file__).resolve().parent


class ProbeContracts(unittest.IsolatedAsyncioTestCase):
    async def test_archive_is_exclusive_hashed_and_off_thread(self):
        import hashlib
        with tempfile.TemporaryDirectory() as td:
            folder=Path(td);source=folder/'trial.csv';source.write_bytes(b'qa-only\n')
            out=folder/'out';out.mkdir();writer=EvidenceWriter(out)
            writer.archive(str(source));writer.close()
            for _ in range(200):
                if writer.settled():break
                await asyncio.sleep(.01)
            self.assertTrue(writer.settled())
            row=json.loads((out/'archives.jsonl').read_text())
            self.assertEqual(row['sha256'],hashlib.sha256(source.read_bytes()).hexdigest())
            self.assertEqual((out/row['copy']).read_bytes(),source.read_bytes())
            self.assertEqual(json.loads((out/'writer-result.json').read_text())['written'],1)

    async def test_archive_error_is_not_success(self):
        with tempfile.TemporaryDirectory() as td:
            writer=EvidenceWriter(td);writer.archive(str(Path(td)/'absent.csv'));writer.close()
            for _ in range(200):
                if not writer.thread.is_alive():break
                await asyncio.sleep(.01)
            with self.assertRaises(RuntimeError):writer.settled()

    async def test_complete_requires_fresh_update_and_preserves_first_row(self):
        first = {'trial_state': 'COMPLETE', 'timeline': True, 'logger_active': False, 'warning_visible': False}
        state = dict(first)
        calls = []
        async def update():
            calls.append('update')
            state['timeline'] = False
        final, count = await settle_completion(lambda: dict(state), update, lambda: 0)
        self.assertEqual(calls, ['update'])
        self.assertEqual(count, 1)
        self.assertFalse(final['timeline'])
        self.assertTrue(first['timeline'])

    async def test_permanent_bad_terminal_flags_and_regression_fail(self):
        baseline = dict(trial_state='COMPLETE', timeline=False, logger_active=False, warning_visible=False)
        for key, value in [('timeline', True), ('logger_active', True), ('warning_visible', True), ('trial_state', 'RUNNING')]:
            row = dict(baseline, **{key: value})
            calls = []
            async def update(): calls.append(1)
            with self.assertRaises(AssertionError):
                await settle_completion(lambda: row, update, lambda: 0, updates=2)
            self.assertLessEqual(len(calls), 2)

    async def test_late_good_row_cannot_pass_deadline(self):
        clock = [0]
        async def update(): clock[0] = 4
        with self.assertRaises(AssertionError):
            await settle_completion(lambda: dict(trial_state='COMPLETE', timeline=False, logger_active=False, warning_visible=False), update, lambda: clock[0])

    async def test_update_wait_itself_is_bounded(self):
        async def update(): await asyncio.sleep(10)
        with self.assertRaises(asyncio.TimeoutError):
            await settle_completion(lambda: {}, update, time.monotonic, seconds=.02)

    async def finish(self, writer):
        writer.close()
        deadline = time.monotonic() + 2
        while not writer.settled() and time.monotonic() < deadline:
            await asyncio.sleep(.005)
        self.assertTrue(writer.settled())

    async def test_blocked_writer_never_blocks_update_and_detaches_data(self):
        blocked = threading.Event()
        entered = threading.Event()
        def hook():
            entered.set()
            if not blocked.wait(2): raise RuntimeError('test_bound')
        with tempfile.TemporaryDirectory() as directory:
            writer = EvidenceWriter(directory, write_hook=hook)
            source = {'data': [1]}
            writer.submit('events', source)
            source['data'][0] = 9
            for _ in range(100):
                if entered.is_set(): break
                await asyncio.sleep(.001)
            ticks = 0
            for _ in range(50):
                await asyncio.sleep(0)
                ticks += 1
            self.assertEqual(ticks, 50)
            self.assertEqual(writer.written, 0)
            self.assertFalse(writer.settled())
            blocked.set()
            await self.finish(writer)
            row = json.loads((Path(directory) / 'events.jsonl').read_text())
            self.assertEqual(row, {'data': [1]})

    async def test_capacity_and_io_error_fail_without_silent_drop(self):
        release = threading.Event()
        entered = threading.Event()
        def hook(): entered.set(); release.wait(2)
        with tempfile.TemporaryDirectory() as directory:
            writer = EvidenceWriter(directory, capacity=1, write_hook=hook)
            writer.submit('events', {'n': 1})
            for _ in range(100):
                if entered.is_set(): break
                await asyncio.sleep(.001)
            writer.submit('events', {'n': 2})
            with self.assertRaisesRegex(RuntimeError, 'capacity'):
                writer.submit('events', {'n': 3})
            release.set()
            await self.finish(writer)
            self.assertEqual(writer.submitted, writer.written)
            self.assertEqual(writer.written, 2)
        def fail(): raise OSError('test')
        with tempfile.TemporaryDirectory() as directory:
            writer = EvidenceWriter(directory, write_hook=fail)
            writer.submit('events', {})
            writer.close()
            for _ in range(100):
                if not writer.thread.is_alive(): break
                await asyncio.sleep(.001)
            with self.assertRaisesRegex(RuntimeError, 'writer_failed'):
                writer.settled()

    async def test_payload_bounds_reject_native_nonfinite_and_large_data(self):
        for value in (object(), float('nan'), float('inf'), 'x' * 9000, list(range(129))):
            with self.assertRaises(ValueError): detached(value)

    async def test_owner_snapshot_does_not_keep_vendor_refs_or_call_cleanup(self):
        class Vendor: pass
        vendor = Vendor()
        vendor_ref = weakref.ref(vendor)
        task = asyncio.get_running_loop().create_future()
        task.set_result(True)
        warning = SimpleNamespace(closed=True, failed=True, release_clean=True, cleanup_complete=False,
                                  claimed=True, registered=True, frame=None, view=vendor, widget=None, label=None)
        record = SimpleNamespace(stop_started=True, completed=True, gateway_clean=True, quarantined=True,
                                 failure_code='unavailable', stop_task=task, warning=warning)
        row = owner_facts(record, record)
        self.assertTrue(row['quarantined'])
        self.assertTrue(row['warning']['view_present'])
        self.assertEqual(row['task_result'], 'true')
        warning.view = None
        vendor = None
        # Offline fake only; native probe never invokes GC.
        gc.collect()
        self.assertIsNone(vendor_ref())
        detached(row)

    async def test_census_distinguishes_empty_base_from_absence_and_drawable(self):
        class Prim:
            def __init__(self, path, kind='', children=()): self.path, self.kind, self.children = path, kind, children
            def GetPath(self): return self.path
            def GetTypeName(self): return self.kind
            def HasAttribute(self, name): return False
            def GetAllChildren(self): return self.children
            def GetChildren(self, prefetch):
                self_test.assertFalse(prefetch)
                return self.children
        self_test = self
        base = '/LLMPDA_XRWarning_test'
        prim = Prim(base)
        get = lambda path: prim if path == base else None
        result = census(get, base, base + '/draw_system', fabric=True)
        self.assertTrue(result['complete'])
        self.assertTrue(result['base_present'])
        self.assertFalse(result['system_present'])
        self.assertEqual(result['drawable_nodes'], 0)
        prim.children = [Prim(base + '/mesh', 'Mesh')]
        self.assertEqual(census(get, base, base + '/draw_system')['drawable_nodes'], 1)
        self.assertFalse(census(lambda p: (_ for _ in ()).throw(RuntimeError()), base, base)['complete'])

    async def test_connection_recipe_has_only_authorized_finite_actions(self):
        source=(HERE/'native_feature.py').read_text();tree=ast.parse(source)
        calls=[n.func.attr for n in ast.walk(tree) if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute)]
        for forbidden in ('finish_close','RemovePrim','collect','set_extension_enabled_immediate'):
            self.assertNotIn(forbidden,calls)
        self.assertNotIn('early_tor',source);self.assertNotIn('await_complete',source)
        self.assertIn("request_enable_profile('vr')",source);self.assertIn('updates>=20',source)
        self.assertIn('normal_stop_has_authority',source);self.assertIn('sample_count<3000',source)
        for name in ('native_feature.py','feature_gui.py','evidence_writer.py'):
            compile((HERE/name).read_text(),name,'exec')

    async def test_projection_supervisor_retains_human_close_and_pinned_candidate(self):
        source=(HERE/'feature_gui.py').read_text();tree=ast.parse(source)
        calls=[n.func.attr for n in ast.walk(tree) if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute)]
        for forbidden in ('kill','terminate','unlink','rmtree','set_extension_enabled_immediate'):
            self.assertNotIn(forbidden,calls)
        self.assertIn("approval['production']",source)
        self.assertIn("record['ready_for_operator_child_first_close']=True",source)
        self.assertNotIn('window.close()',source)
        self.assertIn('qa_stop_after=600',source)


if __name__ == '__main__':
    unittest.main()
