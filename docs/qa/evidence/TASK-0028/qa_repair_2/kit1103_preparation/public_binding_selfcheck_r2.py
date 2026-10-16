"""Isolated NEW QA-helper checks only; no production/native imports or controls."""
import hashlib
import json
import sys
import tempfile
import types
import unittest
from pathlib import Path
import public_exclusive_binding_r2 as helper

class Editor:
    def __init__(self): self.manager = self.manager_stage = None

class Status:
    def __init__(self, closed=False): self.closed = closed
    def to_dict(self): return {'closed': self.closed, 'manager_attached': not self.closed}

class Runtime:
    def __init__(self): self.closed = False
    def status(self): return Status(self.closed)

class Manager:
    def __init__(self, stage): self.stage = stage

class Service:
    objects = None
    logroot = None
    calls = None
    @classmethod
    def for_stage(cls, stage):
        cls.calls.append('factory')
        obj = cls(); obj.runtime = Runtime(); obj.manager = Manager(stage); obj.closed = False
        cls.objects.extend((obj, obj.runtime, obj.manager))
        return obj
    def configured_output_location(self): return self.logroot
    def status(self): return Status(self.closed)
    def abort_trial(self): self.calls.append('abort')
    def trial_status(self): return {'logger': {'active': False}}
    def reset_trial(self): self.calls.append('reset')
    def shutdown(self): self.calls.append('shutdown'); self.closed = self.runtime.closed = True

class BindingChecks(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix='task0028_helper_only_')
        self.addCleanup(self.tmp.cleanup)
        self.stage = object(); self.editor = Editor(); self.objects = [self.editor]; self.records = []
        Service.objects, Service.logroot, Service.calls = self.objects, self.tmp.name, []
        self.previous_gc = helper.gc
        helper.gc = types.SimpleNamespace(get_objects=lambda: list(self.objects))
        self.addCleanup(setattr, helper, 'gc', self.previous_gc)
        classes = {'editor': Editor, 'service': Service, 'runtime': Runtime, 'manager': Manager}
        source = Path(__file__).resolve()
        digest = hashlib.sha256(source.read_bytes()).hexdigest()
        sources = {r: {'module': cls.__module__, 'class': cls.__name__, 'path': str(source),
                       'sha256': digest} for r, cls in classes.items()}
        authority = {k: True for k in ('execution_dispatched', 'fresh_supplemental_gate_verified',
                    'phaseB_identity_verified', 'exclusive_no_ui_actions_approved',
                    'legacy_absence_verified', 'logging_subtree_approved')}
        authority.update(approved_configured_log_root=self.tmp.name, run_id='ISOLATED_FAKE_SESSION')
        self.binding = helper.PublicExclusiveBinding(classes, sources, lambda: self.stage, authority,
                                                      lambda name, value: self.records.append((name, value)))

    def test_zero_owner_single_default_factory_and_control(self):
        self.binding.admit(); self.binding.control('reset_trial')
        self.assertEqual(Service.calls, ['factory', 'reset'])
        with self.assertRaises(helper.AdmissionUnavailable): self.binding.admit()

    def test_missing_dispatch_never_constructs(self):
        self.binding.authority['execution_dispatched'] = False
        with self.assertRaises(helper.AdmissionUnavailable): self.binding.admit()
        self.assertEqual(Service.calls, [])

    def test_stale_runtime_still_rejects_zero_owner(self):
        stale = Runtime(); stale.closed = True; self.objects.append(stale)
        with self.assertRaises(helper.AdmissionUnavailable): self.binding.admit()
        self.assertEqual(Service.calls, [])

    def test_ambiguous_editor_rejected(self):
        self.objects.append(Editor())
        with self.assertRaises(helper.AdmissionUnavailable): self.binding.admit()
        self.assertEqual(Service.calls, [])

    def test_inventory_overflow_never_truncates(self):
        helper.gc = types.SimpleNamespace(get_objects=lambda: [None] * (helper.CAP + 1))
        with self.assertRaises(helper.AdmissionUnavailable): self.binding.admit()
        self.assertEqual(Service.calls, [])

    def test_existing_session_never_overwrites(self):
        (Path(self.tmp.name) / helper.PARTICIPANT / 'ISOLATED_FAKE_SESSION').mkdir(parents=True)
        with self.assertRaises(helper.AdmissionUnavailable): self.binding.admit()
        self.assertEqual(Service.calls, [])

    def test_foreign_owner_then_independent_cleanup(self):
        self.binding.admit(); self.editor.manager = object()
        with self.assertRaises(helper.AdmissionUnavailable): self.binding.update_guard()
        def bad_source(): raise ValueError('ISOLATED_SOURCE_OBSERVER_FAULT')
        result = self.binding.teardown({'source_after_shutdown': (bad_source, lambda value: True),
                                       'disk_closure_after_shutdown': (lambda: True, lambda value: value is True)})
        self.assertEqual(Service.calls, ['factory', 'abort', 'shutdown'])
        by_name = {r['name']: r for r in result}
        self.assertEqual(by_name['source_after_shutdown']['status'], 'ERROR')
        self.assertEqual(by_name['disk_closure_after_shutdown']['status'], 'PASS')
        self.assertEqual(by_name['project_callbacks_workers_logger_released']['status'], 'NOT_CAPTURED')
        self.assertIsNone(self.binding.service); self.assertIsNone(self.binding.editor)

    def test_duplicate_runtime_precontrol_rejected(self):
        self.binding.admit(); self.objects.append(Runtime())
        with self.assertRaises(helper.AdmissionUnavailable): self.binding.control('reset_trial')
        self.assertNotIn('reset', Service.calls)

    def test_non_detached_cleanup_field_does_not_mask_later_checks(self):
        self.binding.admit()
        result = self.binding.teardown({'source_after_shutdown': (lambda: object(), lambda value: True),
                                       'disk_closure_after_shutdown': (lambda: True, lambda value: value is True)})
        by_name = {r['name']: r for r in result}
        self.assertEqual(by_name['source_after_shutdown']['status'], 'ERROR')
        self.assertEqual(by_name['disk_closure_after_shutdown']['status'], 'PASS')
        self.assertEqual(by_name['closed_manager_detached']['status'], 'PASS')
        self.assertIsNone(self.binding.service)

if __name__ == '__main__':
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(BindingChecks)
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    target = Path(sys.argv[1]) if len(sys.argv) == 2 else Path(__file__).with_name('public_binding_selfcheck_r2_result.json')
    if target.exists(): raise SystemExit('Refuse overwriting isolated helper result evidence')
    target.write_text(json.dumps({
        'scope': 'ISOLATED_NEW_QA_HELPER_ONLY_NOT_CANDIDATE_QA', 'native_imports': False,
        'tests_run': result.testsRun, 'failures': len(result.failures), 'errors': len(result.errors),
        'result': 'PASS' if result.wasSuccessful() else 'FAIL'}, indent=2), encoding='utf-8')
    raise SystemExit(0 if result.wasSuccessful() else 1)
