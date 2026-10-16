"""Task10 exact-controller cleanup recovery; no native processes are launched."""
import contextlib
import json
from pathlib import Path
import queue
import subprocess
import sys
import threading
import types
import unittest
from unittest.mock import Mock, patch

import test_xr_demo_launcher as baseline
from tools import xr_demo_runtime as runtime

sys.path.insert(0, str(baseline.ROOT / 'tools'))
import xr_demo_launcher as gui


class CloseRecoveryTests(unittest.TestCase):
    # Reuse only the isolated temp fixture helpers, never inherit unrelated tests.
    setUp = baseline.LauncherTests.setUp
    tearDown = baseline.LauncherTests.tearDown
    controller = baseline.LauncherTests.controller
    fake_original = baseline.LauncherTests.fake_original
    prepared = baseline.LauncherTests.prepared

    class Worker:
        def __init__(self, target, **kwargs): self.target, self.live = target, False
        def start(self): self.live = True
        def is_alive(self): return self.live
        def finish(self):
            try: self.target()
            finally: self.live = False

    def window(self, owner):
        window = gui.DemoWindow.__new__(gui.DemoWindow)
        window.root = baseline.GuiRestartTests.Root(); window.events = queue.Queue(maxsize=256)
        window.profile = Path('never-opened'); window.controller = owner
        window.worker = self.Worker(lambda: None); window.closing = False; window.expiry = None
        window.qa_stop_after = None; window.qa_timer = None; window.generation = 1; window.terminal_pending = True
        window.history = []; window.record = lambda state, facts, generation=None: window.history.append((state, facts))
        for name in ('status', 'url', 'proof', 'note', 'countdown', 'start_button', 'stop_button', 'choose_button', 'reveal_button'):
            setattr(window, name, baseline.GuiRestartTests.Value())
        generation = window.generation
        owner.notify = lambda state, facts: window.events.put_nowait((generation, state, facts))
        return window

    def retained(self):
        owner, child, original = self.prepared()
        child.wait.side_effect = subprocess.TimeoutExpired('owned child', 5)
        server = Mock(); owner.server = server
        with self.assertRaises(runtime.LaunchError): owner.cleanup()
        self.assertTrue(owner.cleanup_retry_available)
        self.assertTrue(owner.lease.exists()); self.assertTrue(owner.run.exists())
        server.shutdown.assert_called_once()
        return owner, child, original

    def assert_no_restart(self, owner, child):
        owner.popen.assert_called_once()
        child.terminate.assert_not_called(); child.kill.assert_not_called()

    def test_child_first_zero_and_nonzero_exit_use_existing_cleanup(self):
        for code in (0, 3):
            owner, child, _ = self.prepared(); events = []
            owner.notify = lambda state, facts: events.append((state, facts))
            child.poll.return_value = code; child.returncode = code
            with patch.object(owner, 'prepare'), patch.object(owner, 'wait_native'), patch.object(owner, 'serve'), patch.object(owner.cancel, 'wait', return_value=False):
                result = owner.run_demo(self.profile_path)
            self.assertEqual(result, code == 0); self.assertIsNone(owner.lease)
            self.assertEqual(events[1], ('stopping', {'reason': 'child_exit_zero' if code == 0 else 'child_exit_nonzero'}))
            self.assertEqual(events[2][0], 'stopped')
            if code: self.assertEqual(events[3][1]['code'], 'child_exit')
            self.assert_no_restart(owner, child)

    def test_close_after_clean_child_exit_destroys_only_after_worker_exit(self):
        owner, child, _ = self.prepared(); child.poll.return_value = 0
        window = self.window(owner); window.worker.live = True
        owner.cleanup(); window.close(); window.poll(); self.assertFalse(window.root.destroyed)
        window.worker.live = False; window.poll(); self.assertTrue(window.root.destroyed)

    def test_retained_timeout_then_owned_child_exit_reconciles_same_controller(self):
        owner, child, _ = self.retained(); window = self.window(owner); owner.emit('error', code='cleanup', message=runtime.ERRORS['cleanup']); window.poll()
        self.assertEqual(window.stop_button.value, 'normal'); child.poll.return_value = 0
        with patch.object(gui.threading, 'Thread', self.Worker), patch.object(gui, 'DemoController') as factory:
            window.close(); worker = window.worker; self.assertTrue(worker.is_alive()); self.assertFalse(window.root.destroyed)
            self.assertIs(window.controller, owner); worker.finish(); window.poll(); factory.assert_not_called()
        self.assertTrue(window.root.destroyed); self.assertIsNone(owner.lease); self.assertFalse(owner.run.exists())
        self.assertEqual([state for state, _ in window.history], ['error', 'stopping', 'stopped'])
        self.assert_no_restart(owner, child)

    def test_stop_after_retained_timeout_reconciles_without_starting_demo(self):
        owner, child, _ = self.retained(); child.poll.return_value = 0; window = self.window(owner)
        with patch.object(gui.threading, 'Thread', self.Worker), patch.object(owner, 'prepare') as prepare:
            window.stop(); window.worker.finish(); window.poll(); prepare.assert_not_called()
        self.assertIsNone(owner.lease); self.assertFalse(window.root.destroyed); self.assertEqual(window.start_button.value, 'normal')
        self.assert_no_restart(owner, child)

    def test_repeated_stop_and_close_create_one_recovery_worker(self):
        owner, child, _ = self.retained(); child.poll.return_value = 0; window = self.window(owner)
        with patch.object(gui.threading, 'Thread', side_effect=self.Worker) as factory:
            window.stop(); first = window.worker
            for _ in range(3): window.stop(); window.close(); window.poll()
            self.assertIs(window.worker, first); self.assertEqual(factory.call_count, 1)
            first.finish(); window.poll(); self.assertTrue(window.root.destroyed)

    def test_live_or_unknown_child_retains_owner_and_never_deletes_or_closes(self):
        for state in (None, 'unknown', True, OSError('unknown')):
            owner, child, _ = self.retained(); window = self.window(owner)
            before = {p.name: p.read_bytes() for p in owner.run.iterdir()}; lease = owner.lease.read_bytes()
            if isinstance(state, Exception): child.poll.side_effect = state
            else: child.poll.return_value = state
            with patch.object(gui.threading, 'Thread', self.Worker):
                window.close(); window.worker.finish(); window.poll()
            self.assertFalse(window.root.destroyed); self.assertIs(window.controller, owner); self.assertTrue(owner.cleanup_retry_available)
            self.assertEqual(owner.lease.read_bytes(), lease); self.assertEqual({p.name: p.read_bytes() for p in owner.run.iterdir()}, before)
            self.assert_no_restart(owner, child)
            # This isolated case retains ownership; remove only its fixture lease to prepare the next.
            child.poll.side_effect = None; child.poll.return_value = 0; self.assertTrue(owner.reconcile_cleanup())

    def test_partial_file_cleanup_or_changed_lease_is_not_retry_eligible(self):
        owner, child, _ = self.prepared(); child.poll.return_value = 0
        first = owner.run / 'control.json'
        unlink = Path.unlink
        def fail_later(path, *args, **kwargs):
            if path == first: unlink(path); raise OSError('after deletion')
            return unlink(path, *args, **kwargs)
        with patch.object(Path, 'unlink', fail_later):
            with self.assertRaises(OSError): owner.cleanup()
        self.assertFalse(owner.cleanup_retry_available); self.assertFalse(owner.reconcile_cleanup()); self.assertTrue(owner.lease.exists())
        # A new isolated fixture establishes changed ownership, independently of partial cleanup.
        owner.lease.unlink()
        owner, child, _ = self.retained(); child.poll.return_value = 0
        changed = dict(owner.lease_value, run_id='foreign'); owner.lease.write_text(json.dumps(changed))
        self.assertFalse(owner.reconcile_cleanup()); self.assertFalse(owner.cleanup_retry_available)
        self.assertEqual(runtime.read_json(owner.lease), changed); self.assertTrue((owner.run / 'control.json').exists())

    def test_retry_revalidates_lease_before_deleting_owned_files(self):
        owner, child, _ = self.retained(); child.poll.return_value = 0; before = {p.name: p.read_bytes() for p in owner.run.iterdir()}
        calls = []
        @contextlib.contextmanager
        def race(_root):
            calls.append('mutex'); owner.lease.write_text(json.dumps({'foreign': True})); yield
        owner.mutex_factory = race
        self.assertFalse(owner.reconcile_cleanup()); self.assertEqual(calls, ['mutex'])
        self.assertEqual({p.name: p.read_bytes() for p in owner.run.iterdir()}, before); self.assertEqual(runtime.read_json(owner.lease), {'foreign': True})
        self.assertFalse(owner.cleanup_retry_available); self.assert_no_restart(owner, child)

    def test_failed_reconciliation_retains_original_error_owner_and_lease(self):
        owner, child, _ = self.retained(); child.poll.return_value = 0; owner.server = Mock(); owner.server.shutdown.side_effect = OSError('SECRET-exception')
        window = self.window(owner); owner.emit('error', code='cleanup', message='initial error'); window.poll()
        lease = owner.lease
        with patch.object(gui.threading, 'Thread', self.Worker):
            window.close(); window.worker.finish(); window.poll()
        self.assertFalse(window.root.destroyed); self.assertIs(window.controller, owner); self.assertEqual(owner.lease, lease); self.assertTrue(lease.exists())
        self.assertTrue(owner.cleanup_retry_available); self.assertEqual(window.history[0][1]['message'], 'initial error'); self.assertEqual(window.history[-1][0], 'error')
        self.assertNotIn('SECRET-exception', json.dumps(window.history)); self.assertEqual(owner.server.shutdown.call_count, 1)
        # Polling never retries; only a later explicit Stop can do so.
        for _ in range(4): window.poll()
        self.assertEqual(owner.server.shutdown.call_count, 1)

    def test_stale_recovery_completion_cannot_close_new_generation(self):
        owner, child, _ = self.retained(); child.poll.return_value = 0; window = self.window(owner)
        with patch.object(gui.threading, 'Thread', self.Worker):
            window.stop(); stale = window.worker
            replacement = runtime.DemoController(); replacement.lease = Path('new-owner')
            window.controller = replacement; window.generation += 1; window.worker = self.Worker(lambda: None); window.worker.start()
            window.status.set('CURRENT'); stale.finish(); owner.emit('stopped'); owner.emit('error', message='OLD'); window.poll()
        self.assertEqual(window.status.value, 'CURRENT'); self.assertIs(window.controller, replacement); self.assertFalse(window.root.destroyed)
        self.assertTrue(owner.lease.exists()); self.assert_no_restart(owner, child)

    def test_recovery_preserves_unknown_files_prior_runs_and_participant_data(self):
        owner, child, _ = self.retained(); child.poll.return_value = 0
        paths = [owner.run / 'participant.ndjson', self.run_root / 'archived-lease-prior.json', self.private / 'participant-data.ndjson']
        prior = self.run_root / 'older-run'; prior.mkdir(); paths.append(prior / 'status.json')
        for index, path in enumerate(paths): path.write_bytes(('preserve-' + str(index)).encode())
        before = {path: path.read_bytes() for path in paths}
        self.assertTrue(owner.reconcile_cleanup()); self.assertIsNone(owner.lease); self.assertTrue(owner.run.exists())
        self.assertEqual({path: path.read_bytes() for path in paths}, before); self.assertFalse((owner.run / 'control.json').exists())
        self.assert_no_restart(owner, child)

    def test_reconciliation_keeps_tk_poll_responsive_without_native_restart(self):
        owner, child, _ = self.retained(); child.poll.return_value = 0; window = self.window(owner)
        entered, release = threading.Event(), threading.Event(); server = Mock(); owner.server = server
        def shutdown():
            entered.set()
            if not release.wait(3): raise RuntimeError('test barrier deadline')
        server.shutdown.side_effect = shutdown
        try:
            window.close(); self.assertTrue(entered.wait(2)); worker = window.worker
            for _ in range(3): window.poll(); window.stop()
            self.assertIs(window.worker, worker); self.assertTrue(worker.is_alive()); self.assertFalse(window.root.destroyed)
            self.assertTrue(window.root.callbacks); self.assertEqual(window.start_button.value, 'disabled')
        finally:
            release.set(); window.worker.join(3)
        window.poll(); self.assertTrue(window.root.destroyed); self.assert_no_restart(owner, child)
