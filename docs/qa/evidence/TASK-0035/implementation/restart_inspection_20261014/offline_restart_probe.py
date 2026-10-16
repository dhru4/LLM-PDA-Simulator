"""Read-only source execution with finite GUI/controller doubles; no runtime QA."""
import hashlib
import json
from pathlib import Path
import queue
import sys
import types
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[6]
sys.path.insert(0, str(ROOT / 'tools'))
import xr_demo_launcher as gui
import xr_demo_runtime as runtime


class Value:
    def __init__(self): self.value = ''
    def set(self, value): self.value = value
    def config(self, **value): self.value = value['state']


class Root:
    def __init__(self): self.callbacks = []
    def after(self, delay, callback):
        self.callbacks.append((delay, callback)); return len(self.callbacks)
    def destroy(self): raise AssertionError('No close requested in this probe')


class Owner:
    def __init__(self, notify):
        self.notify = notify; self.lease = None; self.stops = 0; self.proof = ''
    def run_demo(self, profile): raise AssertionError('No actual worker executes')
    def stop(self): self.stops += 1


class Worker:
    def __init__(self, **kwargs): self.live = False
    def start(self): self.live = True
    def is_alive(self): return self.live


def window_fixture():
    window = gui.DemoWindow.__new__(gui.DemoWindow)
    window.root = Root(); window.profile = Path('unused-profile.json')
    window.events = queue.Queue(maxsize=256)
    window.controller = window.worker = None
    window.closing = False; window.expiry = None
    window.qa_stop_after = None; window.qa_timer = None
    for name in ('url', 'proof', 'note', 'countdown', 'status', 'start_button',
                 'choose_button', 'stop_button', 'reveal_button'):
        setattr(window, name, Value())
    window.record = lambda state, facts: None
    return window


def gui_probe():
    with patch.object(gui, 'DemoController', Owner), patch.object(gui.threading, 'Thread', Worker):
        window = window_fixture(); window.start(); first = window.controller
        # Actual cleanup emits stopped before run_demo returns/worker exits.
        first.notify('stopped', {})
        window.poll()
        enabled_before_exit = window.start_button.value == 'normal' and window.worker.is_alive()
        window.start()
        immediate_start_ignored = window.controller is first
        # Allow that same worker to return; the next Start gets fresh ownership.
        window.worker.live = False; window.start(); second = window.controller
        fresh_owner = second is not first and second.stops == 0
        # An old queued terminal display event has no control-stop authority.
        first.notify('error', {'message': 'finite-old-error'})
        window.poll()
        stale_display = window.start_button.value == 'normal' and window.stop_button.value == 'disabled'
        stale_did_not_stop = second.stops == 0 and window.worker.is_alive()
        window.stop(); own_stop_only = first.stops == 0 and second.stops == 1
        window.worker.live = False; window.start(); third = window.controller
        assert enabled_before_exit and immediate_start_ignored and fresh_owner
        assert stale_display and stale_did_not_stop and own_stop_only
        assert third is not first and third is not second and third.stops == 0
        assert all(callback.__name__ == 'poll' for _, callback in window.root.callbacks)
        return dict(start_enabled_before_worker_exit=enabled_before_exit,
                    immediate_start_silently_ignored=immediate_start_ignored,
                    fresh_second_and_third_owner=True, untimed_stop_callback_count=0,
                    old_error_can_overwrite_new_display=stale_display,
                    old_error_does_not_stop_current_owner=stale_did_not_stop,
                    stop_targets_current_owner_only=own_stop_only)


class Cancel:
    def __init__(self, waits): self.waits = iter(waits)
    def wait(self, timeout): return next(self.waits, True)
    def set(self): self.waits = iter([True])


def terminal_probe(kind):
    events = []
    owner = runtime.DemoController(lambda state, facts: events.append((state, facts)), wall=lambda: 100)
    owner.cancel = Cancel([True] if kind == 'operator_stop' else [False, True])
    code = 0 if kind == 'child_exit_zero' else 1 if kind == 'child_exit_nonzero' else None
    owner.child = types.SimpleNamespace(pid=1, poll=lambda: code, returncode=code)
    owner.run = Path('unused-run'); owner.run_id = 'a' * 32
    owner.control = {'grant_expires_at': 99 if kind == 'expiry' else 1000}
    owner.prepare = lambda path: None
    owner.wait_native = lambda: None
    owner.serve = lambda original: None
    owner.cleanup = lambda: owner.emit('stopped')
    status = None if kind == 'health_missing' else {'failed': kind == 'health_failed', 'connected': True}
    with patch.object(runtime, 'read_status', return_value=status):
        result = owner.run_demo(Path('unused-profile'))
    return dict(result=result, states=[state for state, _ in events],
                error_codes=[facts['code'] for state, facts in events if state == 'error'])


def main():
    fresh = [runtime.DemoController() for _ in range(3)]
    fresh[0].stop()
    assert fresh[0].cancel.is_set() and not fresh[1].cancel.is_set() and not fresh[2].cancel.is_set()
    data = dict(scope='offline original GUI/controller methods; finite fakes; not native QA',
                gui=gui_probe(), terminal={kind: terminal_probe(kind) for kind in
                ('operator_stop', 'child_exit_zero', 'child_exit_nonzero', 'expiry',
                 'health_missing', 'health_failed')},
                sources={name: hashlib.sha256((ROOT / name).read_bytes()).hexdigest() for name in
                         ('tools/xr_demo_launcher.py', 'tools/xr_demo_runtime.py')},
                native_application_started=False, production_changed=False,
                private_runtime_touched=False, actual_new_controller_cancel_events_independent=True)
    assert data['terminal']['operator_stop'] == data['terminal']['child_exit_zero']
    assert data['terminal']['health_missing']['error_codes'] == ['native']
    assert data['terminal']['health_failed']['error_codes'] == ['native']
    output = Path(__file__).with_name('offline_restart_probe.json')
    output.write_text(json.dumps(data, indent=2, sort_keys=True) + '\n', encoding='utf-8')
    print('offline original-method probes PASS; no native or shutdown-cause claim')


if __name__ == '__main__': main()
