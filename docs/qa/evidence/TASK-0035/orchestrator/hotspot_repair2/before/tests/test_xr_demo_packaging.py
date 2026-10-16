"""Packaging isolation, frozen discovery and absence of trial authority."""
import ast
import json
from pathlib import Path
import sys
import subprocess
import unittest
from unittest.mock import patch

from tools import build_xr_demo_exe as build

ROOT = Path(__file__).resolve().parents[1]


class PackagingTests(unittest.TestCase):
    def inspect_actual_exe(self, path):
        build_python = ROOT / "build/xr-demo-build-env/Scripts/python.exe"
        if not build_python.is_file() or not path.is_file():
            self.skipTest("Actual Windows build/runtime unavailable; independently required for delivery")
        result = subprocess.run([str(build_python), str(ROOT / "tools/build_xr_demo_exe.py"),
                                 "--inspect-artifact", str(path)], capture_output=True, text=True, timeout=15)
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)

    def test_actual_pyz_contains_external_dynamic_stdlib_dependencies(self):
        inventory = self.inspect_actual_exe(ROOT / "dist/xr-demo/LLM-PDA-XR-Demo.exe")
        for name in ("urllib.request", "urllib.error", "http.client", "asyncio", "asyncio.windows_events", "email.utils", "importlib.metadata"):
            self.assertTrue(inventory["required_modules"][name], name)
        self.assertEqual(inventory["missing_required_modules"], [])
        self.assertEqual(inventory["forbidden_modules"], [])
        for native in ("_asyncio.pyd", "_overlapped.pyd", "_ssl.pyd"):
            self.assertIn(native, inventory["native_extensions"])

    def test_inspection_detects_prior_actual_failed_artifact(self):
        prior = ROOT / "build/xr-demo-repair1-failed.exe"
        inventory = self.inspect_actual_exe(prior)
        for missing in ("urllib.request", "urllib.error", "http.client", "asyncio"):
            self.assertIn(missing, inventory["missing_required_modules"])
        self.assertNotEqual(inventory["exe_sha256"], build.sha256(ROOT / "dist/xr-demo/LLM-PDA-XR-Demo.exe"))

    def test_onefile_windowed_explicit_entrypoint_without_data_globs(self):
        command = build.build_command()
        self.assertIn("--onefile", command); self.assertIn("--windowed", command)
        self.assertEqual(command[-1], str(ROOT / "tools/xr_demo_launcher.py"))
        self.assertEqual(command[command.index("--name") + 1], "LLM-PDA-XR-Demo")
        self.assertNotIn("--add-data", command); self.assertNotIn("--collect-all", command)
        self.assertEqual(build.LAUNCHER_SOURCES, ("tools/xr_demo_launcher.py", "tools/xr_demo_runtime.py", "tools/xr_demo_lan.py", "tools/xr_demo_hotspot.py"))
        self.assertIn("--exclude-module", command); self.assertIn("websockets", command)

    def test_launcher_never_has_trial_control_calls_or_parallel_owners(self):
        prohibited = {"start_trial", "prepare_trial", "select_trial", "prepare_warning", "reset_trial", "abort_trial",
                      "StudyService", "PlatformRuntime", "GatewayOwner", "WssServer", "MediaOwner"}
        for name in ("xr_demo_launcher.py", "xr_demo_runtime.py", "xr_demo_kit_bootstrap.py", "xr_demo_hotspot.py"):
            tree = ast.parse((ROOT / "tools" / name).read_text(encoding="utf-8"))
            for node in ast.walk(tree):
                if isinstance(node, ast.Call):
                    called = node.func.id if isinstance(node.func, ast.Name) else node.func.attr if isinstance(node.func, ast.Attribute) else ""
                    self.assertNotIn(called, prohibited, (name, called))
        runtime = (ROOT / "tools/xr_demo_runtime.py").read_text()
        self.assertNotIn("CERT_NONE", runtime); self.assertNotIn("check_hostname = False", runtime)
        self.assertNotIn("taskkill", runtime); self.assertNotIn(".kill(", runtime); self.assertNotIn(".terminate(", runtime)

    def test_no_secret_assets_in_collection_manifest_when_built(self):
        toc = ROOT / "build/xr-demo/work/LLM-PDA-XR-Demo/Analysis-00.toc"
        if not toc.exists(): self.skipTest("Actual Windows build is independently required")
        text = toc.read_text(encoding="utf-8")
        for forbidden in ("interface-template.json", "control-template.json", "launcher.profile.json", "XR-Task8/runs", ".pem", ".key", "mkcert-v1.4.4-windows-amd64.exe"):
            self.assertNotIn(forbidden, text)
        self.assertNotIn("llmpda_xr_gateway", text)
        self.assertNotIn("llm_pda_simulator", text)

    def test_actual_bundle_contains_lan_helper_without_mkcert_or_ca_material(self):
        inventory = self.inspect_actual_exe(ROOT / "dist/xr-demo/LLM-PDA-XR-Demo.exe")
        self.assertIn("xr_demo_lan", inventory["modules"])
        self.assertTrue(inventory["required_modules"]["xr_demo_lan"])
        for name in inventory["archive_entries"]:
            self.assertFalse(name.lower().endswith((".pem", ".key")), name)
            self.assertNotIn("mkcert", name.lower())
            self.assertNotIn("rootca", name.lower())

    def test_actual_bundle_contains_hotspot_helper_without_external_script_or_private_material(self):
        inventory = self.inspect_actual_exe(ROOT / "dist/xr-demo/LLM-PDA-XR-Demo.exe")
        self.assertIn("xr_demo_hotspot", inventory["modules"])
        self.assertTrue(inventory["required_modules"]["xr_demo_hotspot"])
        for name in inventory["archive_entries"]:
            self.assertFalse(name.lower().endswith((".pem", ".key", ".ps1")), name)
            self.assertNotIn("mkcert", name.lower())
            self.assertNotIn("rootca", name.lower())

    def test_artifact_receipt_hash_and_launcher_sources_when_built(self):
        receipt_path = ROOT / "dist/xr-demo/build-receipt.json"
        if not receipt_path.exists(): self.skipTest("Actual Windows build is independently required")
        receipt = json.loads(receipt_path.read_text())
        self.assertEqual(receipt["pyinstaller"], build.PYINSTALLER_VERSION)
        self.assertFalse(receipt["credentials_bundled"])
        self.assertFalse(receipt["qr_included"])
        self.assertEqual(build.sha256(receipt["exe"]), receipt["exe_sha256"])
        for entry in receipt["bundled_launcher_sources"] + receipt["external_sources"]:
            self.assertEqual(build.sha256(ROOT / entry["path"]), entry["sha256"])

    def test_frozen_profile_discovery_uses_executable_parent_not_extraction(self):
        sys.path.insert(0, str(ROOT / "tools"))
        import xr_demo_launcher as gui
        with patch.object(gui.sys, "frozen", True, create=True), patch.object(gui.sys, "executable", "D:/external/launcher folder/demo.exe"), \
                patch.object(gui.Path, "is_file", return_value=True):
            self.assertEqual(gui.discover_profile(), Path("D:/external/launcher folder/LLMPDA-XR-Demo.profile.json"))

    def test_repair_receipt_contains_current_bootstrap_and_no_lease_archive_material(self):
        receipt_path = ROOT / "dist/xr-demo/build-receipt.json"
        if not receipt_path.exists(): self.skipTest("Actual build required before delivery")
        receipt = json.loads(receipt_path.read_text())
        entry = next(x for x in receipt["external_sources"] if x["path"] == "tools/xr_demo_kit_bootstrap.py")
        self.assertEqual(entry["sha256"], build.sha256(ROOT / entry["path"]))
        inventory = self.inspect_actual_exe(ROOT / "dist/xr-demo/LLM-PDA-XR-Demo.exe")
        for name in inventory["archive_entries"]:
            self.assertNotIn("launcher.lease", name.lower()); self.assertNotIn("archived-lease", name.lower())
            self.assertNotIn("lease-recovery", name.lower())


if __name__ == "__main__": unittest.main()
