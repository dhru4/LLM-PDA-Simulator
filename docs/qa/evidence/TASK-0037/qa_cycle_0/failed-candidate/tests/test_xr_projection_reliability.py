"""Task10 production browser lifecycle regressions, without hardware claims."""
from pathlib import Path
import shutil
import subprocess
import unittest

ROOT = Path(__file__).resolve().parents[1]


class ProjectionReliabilityTests(unittest.TestCase):
    def run_node(self, names):
        node = shutil.which('node')
        self.assertIsNotNone(node, 'Node is required for participant JS validation')
        result = subprocess.run([node, '--test', '--test-reporter=tap', *[
            str(ROOT / 'clients/xr_participant/tests' / name) for name in names]],
            cwd=ROOT, capture_output=True, text=True, timeout=120, check=False)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_projection_reliability_js(self):
        self.run_node(['projection_reliability.test.mjs'])

    def test_existing_participant_js_regressions(self):
        self.run_node(['app.test.mjs', 'media.test.mjs', 'input.test.mjs',
                       'security.test.mjs', 'simulation_only.test.mjs'])
