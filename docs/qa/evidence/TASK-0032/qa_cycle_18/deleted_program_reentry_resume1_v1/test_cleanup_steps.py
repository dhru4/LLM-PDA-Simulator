import unittest
from cleanup_steps import require_same_identity, run_steps

class CleanupTests(unittest.TestCase):
    def test_exact_identity(self):
        row = dict(ProcessId=2, ParentProcessId=1, CreationUtc='time', ExecutablePath='path')
        require_same_identity(row, dict(row))
        for key in row:
            changed = dict(row); changed[key] = None
            with self.assertRaises(AssertionError): require_same_identity(row, changed)
        with self.assertRaises(AssertionError): require_same_identity({}, {})

    def test_guard_failure_does_not_kill_and_finalizes_independently(self):
        events = []
        def guarded():
            require_same_identity({'ProcessId': 2}, {'ProcessId': 3})
            events.append('kill')
        def failed_writer(): raise OSError('fixture')
        errors = run_steps([('guard', guarded), ('writer', failed_writer), ('credentials', lambda: events.append('credentials')), ('facts', lambda: events.append('facts'))])
        self.assertEqual(events, ['credentials', 'facts'])
        self.assertEqual(errors, [{'step':'guard','error_name':'AssertionError'}, {'step':'writer','error_name':'OSError'}])

    def test_success(self):
        self.assertEqual(run_steps([('noop', lambda: None)]), [])

if __name__ == '__main__': unittest.main()
