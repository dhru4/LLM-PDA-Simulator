"""Root-owned admission: exactly one approved native source may change."""
import hashlib
import json
from pathlib import Path
import subprocess
import unittest

ROOT = Path(__file__).resolve().parents[5]
BASELINE = Path('C:/Users/Dhru/.codex/visualizations/2026/10/13/01a1366c-9c03-7440-a7bb-c6c8a1fe5848/task35-restart-repair4-20261014-preservation.json')
BASELINE_SHA = 'c06a0d29ae5ef4d605fb63469bedc4fec564244083f999420dd6ac60199be246'
ALLOWED = 'app_exts/llmpda.xr.participant/llmpda_xr_participant/warning_view.py'


class Repair4ScopeTests(unittest.TestCase):
    def test_exact_native_scope_and_authenticated_preservation(self):
        raw = BASELINE.read_bytes()
        self.assertEqual(hashlib.sha256(raw).hexdigest(), BASELINE_SHA)
        expected = {p: h for p, h in json.loads(raw)['protected_files'].items()
                    if p.startswith('app_exts/')}
        self.assertIn(ALLOWED, expected)
        visible = set(subprocess.check_output(
            ['git', 'ls-files', '--cached', '--others', '--exclude-standard', '--', 'app_exts'],
            cwd=ROOT, text=True).splitlines())
        self.assertEqual(visible, set(expected), 'Native file inventory changed outside approved repair')
        for name, digest in expected.items():
            with self.subTest(path=name):
                path = ROOT / name
                self.assertTrue(path.is_file())
                if name != ALLOWED:
                    self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), digest)


if __name__ == '__main__':
    unittest.main()
