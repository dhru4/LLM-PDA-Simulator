"""Finite production-import GUI probe. No native app, filesystem cleanup or worker runs."""
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
from unittest.mock import Mock

ROOT = Path(__file__).resolve().parents[5]
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT))
spec = importlib.util.spec_from_file_location('task37_launcher_tests', ROOT / 'tests/test_xr_demo_launcher.py')
tests = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tests)

def case(retained_lease):
    fixture = tests.GuiRestartTests()
    fixture.setUp()
    try:
        window = fixture.w
        window.start()
        owner = window.controller
        owner.child = Mock()
        owner.child.poll.return_value = 0
        owner.cleanup = Mock()
        fixture.finish(state='error' if retained_lease else 'stopped',
                       lease=Path('owned-lease') if retained_lease else None)
        window.stop()
        for _ in range(3):
            window.close()
            if not window.root.destroyed:
                window.poll()
        return dict(child_exit=owner.child.poll.return_value,
                    gui_destroyed=window.root.destroyed,
                    worker_alive=window.worker.is_alive(),
                    same_controller=owner is window.controller,
                    lease_retained=owner.lease is not None,
                    cleanup_calls=owner.cleanup.call_count,
                    cancel_set=owner.cancel.is_set(),
                    closing=window.closing)
    finally:
        fixture.doCleanups()

def controller_child_first(exit_code):
    events = []
    owner = tests.runtime.DemoController(lambda state, facts: events.append((state, facts)))
    owner.prepare = Mock(return_value=object())
    owner.wait_native = Mock()
    owner.serve = Mock()
    owner.child = Mock(returncode=exit_code)
    owner.child.poll.return_value = exit_code
    owner.cleanup = Mock(side_effect=lambda: owner.emit('stopped'))
    result = owner.run_demo(Path('not-read.json'))
    return dict(child_exit=exit_code, cleanup_calls=owner.cleanup.call_count,
                result=result, events=events)

report = dict(probe='production-import GUI control flow with synthetic exact-owned child exit',
              native_runtime_launched=False,
              limitation='Does not establish why native cleanup failed or reproduce physical user sequence.',
              clean_child_first_exit=case(False),
              child_exits_after_cleanup_timeout=case(True),
              controller_zero_exit=controller_child_first(0),
              controller_nonzero_exit=controller_child_first(3),
              source_hashes={str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest()
                for p in [ROOT / 'tools/xr_demo_launcher.py', ROOT / 'tools/xr_demo_runtime.py',
                          ROOT / 'tests/test_xr_demo_launcher.py']})
assert report['clean_child_first_exit']['gui_destroyed'] is True
assert report['child_exits_after_cleanup_timeout']['gui_destroyed'] is False
assert report['child_exits_after_cleanup_timeout']['cleanup_calls'] == 0
assert report['child_exits_after_cleanup_timeout']['lease_retained'] is True
assert report['controller_zero_exit']['cleanup_calls'] == 1
assert report['controller_nonzero_exit']['cleanup_calls'] == 1
print(json.dumps(report, indent=2, sort_keys=True))
