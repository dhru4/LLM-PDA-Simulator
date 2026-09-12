import importlib.util
import json
import shutil
import subprocess
import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest import mock


ROOT = Path(__file__).resolve().parents[1]
PROBE_PATH = ROOT / "tools" / "qa" / "kit_runtime_probe.py"
WRAPPER_PATH = ROOT / "tools" / "qa" / "run_runtime_probe.ps1"


def _load_probe_module():
    fake_modules = {}
    for name in (
        "carb",
        "carb.eventdispatcher",
        "carb.settings",
        "omni",
        "omni.kit",
        "omni.kit.app",
        "omni.timeline",
        "omni.usd",
    ):
        module = types.ModuleType(name)
        if name in {"carb", "omni", "omni.kit"}:
            module.__path__ = []
        fake_modules[name] = module

    def close_scheduled(coroutine):
        coroutine.close()
        return None

    with mock.patch.dict(sys.modules, fake_modules), mock.patch(
        "asyncio.ensure_future", side_effect=close_scheduled
    ):
        spec = importlib.util.spec_from_file_location("qa_runtime_probe_offline", PROBE_PATH)
        module = importlib.util.module_from_spec(spec)
        assert spec.loader is not None
        spec.loader.exec_module(module)
    return module


class RuntimeProbeOfflineTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.probe = _load_probe_module()

    def test_canonical_subpath_check_is_boundary_safe(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary) / "extension" / "llm_pda.simulator"
            module_file = root / "llm_pda_simulator" / "__init__.py"
            module_file.parent.mkdir(parents=True)
            module_file.touch()
            lookalike = root.parent / "llm_pda.simulator-shadow" / "__init__.py"
            lookalike.parent.mkdir(parents=True)
            lookalike.touch()

            self.assertTrue(self.probe._is_at_or_beneath(root, root))
            self.assertTrue(self.probe._is_at_or_beneath(module_file, root))
            self.assertFalse(self.probe._is_at_or_beneath(lookalike, root))

    def test_file_uri_is_canonicalized(self):
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary).resolve()
            self.assertEqual(
                self.probe._canonical_path(path.as_uri()),
                self.probe._canonical_path(path),
            )

    def test_dev_paths_fail_closed_unless_array(self):
        class Settings:
            def __init__(self, value):
                self.value = value

            def get(self, _path):
                return self.value

        self.assertEqual(self.probe._configured_dev_paths(Settings(["a"])), ["a"])
        self.assertEqual(self.probe._configured_dev_paths(Settings("a")), [])

    def test_probe_has_no_bare_name_enable_call(self):
        source = PROBE_PATH.read_text(encoding="utf-8")
        self.assertNotIn("set_extension_enabled_immediate", source)
        self.assertIn('EXTENSION_ID = "llm_pda.simulator-0.8.0"', source)

    def test_wrapper_uses_streaming_bounded_log_scan(self):
        source = WRAPPER_PATH.read_text(encoding="utf-8")
        self.assertIn("[IO.FileStream]::new", source)
        self.assertIn("[IO.FileShare]::ReadWrite", source)
        self.assertIn("[IO.FileShare]::Delete", source)
        self.assertNotIn("[IO.File]::OpenText", source)
        self.assertIn("scan_limit_exceeded", source)
        self.assertNotIn("$selectedLines", source)

    def test_wrapper_offline_self_test(self):
        powershell = shutil.which("powershell.exe")
        if powershell is None:
            self.skipTest("Windows PowerShell is unavailable")
        completed = subprocess.run(
            [
                powershell,
                "-NoProfile",
                "-ExecutionPolicy",
                "Bypass",
                "-File",
                str(WRAPPER_PATH),
                "-OfflineSelfTest",
            ],
            cwd=ROOT,
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(completed.returncode, 0, completed.stderr)
        result = json.loads(completed.stdout.strip())
        self.assertTrue(result["passed"])
        for regression in (
            "streaming_log_scanner",
            "log_size_limit_fails_closed",
            "shared_writer_acquisition",
            "shared_writer_copy",
            "acquisition_deadline_fails_closed",
            "natural_terminal_finalization",
            "forced_terminal_finalization",
            "acquisition_deadline_terminal_failure",
        ):
            self.assertTrue(result["checks"][regression], regression)

    def test_wrapper_exception_path_finalizes_evidence(self):
        powershell = shutil.which("powershell.exe")
        if powershell is None:
            self.skipTest("Windows PowerShell is unavailable")
        with tempfile.TemporaryDirectory() as evidence_root:
            missing_kit = str(Path(evidence_root) / "missing-kit.exe")
            completed = subprocess.run(
                [
                    powershell,
                    "-NoProfile",
                    "-ExecutionPolicy",
                    "Bypass",
                    "-File",
                    str(WRAPPER_PATH),
                    "-KitExecutable",
                    missing_kit,
                    "-EvidenceRoot",
                    evidence_root,
                ],
                cwd=ROOT,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(completed.returncode, 1)
            evidence_files = list(Path(evidence_root).glob("*/wrapper_evidence.json"))
            self.assertEqual(len(evidence_files), 1)
            evidence = json.loads(evidence_files[0].read_text(encoding="utf-8-sig"))
            self.assertTrue(evidence["finalized"])
            self.assertEqual(evidence["status"], "FAIL")
            self.assertEqual(evidence["checkpoints"][-1]["name"], "outermost_finalized")


if __name__ == "__main__":
    unittest.main()
