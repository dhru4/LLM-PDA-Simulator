"""Pure offline checks. Local files/mocks are never XR runtime evidence."""
from __future__ import annotations

import ast
import contextlib
import io
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import tomllib
import unittest
from unittest.mock import Mock, patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import launch_simulator as launcher
from tools import validate_applications as validator


class ApplicationFoundationTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="LLM PDA source ")
        self.addCleanup(self.temp.cleanup)
        self.repo = Path(self.temp.name) / "Répository with spaces"
        self.repo.mkdir()
        shutil.copytree(ROOT / "apps", self.repo / "apps")
        config = self.repo / "extension" / "llm_pda.simulator" / "config" / "extension.toml"
        config.parent.mkdir(parents=True)
        config.write_text('[package]\nversion="0.8.0"\n[dependencies]\n', encoding="utf-8")
        self.runtime = Path(self.temp.name) / "Kit release with spaces"
        for name in ("exts", "extscache", "kit"):
            (self.runtime / name).mkdir(parents=True, exist_ok=True)
        # A path-check fixture, never executed or treated as a Kit runtime.
        (self.runtime / "kit" / "kit.exe").write_bytes(b"offline path fixture")

    def change_xr(self, old, new):
        path = self.repo / "apps" / "llmpda.sim.xr.kit"
        path.write_text(path.read_text(encoding="utf-8").replace(old, new), encoding="utf-8")

    def test_observed_desktop_hash_and_locks(self):
        result = validator.validate_applications(ROOT)
        self.assertEqual(result["base_effective_sha256"], "6c91532c1b9380d39ca90f5e632435807b99041dda6b0a4982714a7a4bf20c9a")
        base = tomllib.loads((ROOT / "apps" / "llmpda.sim.kit").read_text(encoding="utf-8"))
        self.assertEqual(len(base["dependencies"]), 50)
        self.assertEqual(len(base["settings"]["app"]["exts"]["enabled"]), 26)
        self.assertIn("omni.physx-110.1.1", base["settings"]["app"]["exts"]["enabled"])
        self.assertTrue(base["settings"]["rtx"]["ecoMode"]["enabled"])
        self.assertIn("SPDX-License-Identifier: LicenseRef-NvidiaProprietary", (ROOT / "apps" / "llmpda.sim.kit").read_text(encoding="utf-8"))

    def test_base_is_xr_independent(self):
        base = tomllib.loads((ROOT / "apps" / "llmpda.sim.kit").read_text(encoding="utf-8"))
        self.assertFalse(any("xr" in name.lower() or "cloudxr" in name.lower() for name in base["dependencies"]))
        (self.repo / "apps" / "llmpda.sim.xr.kit").unlink()
        launcher.validate_paths(self.runtime, "desktop", repo_root=self.repo)

    def test_xr_exact_base_and_metadata_settings(self):
        xr = tomllib.loads((ROOT / "apps" / "llmpda.sim.xr.kit").read_text(encoding="utf-8"))
        expected_dependencies = {
            "llmpda.sim": {"version": "=0.1.0"},
            "omni.kit.xr.core": {},
            "omni.kit.xr.cloudxr": {},
        }
        self.assertEqual(xr["dependencies"], expected_dependencies)
        self.assertEqual(validator.XR_DEPENDENCIES, expected_dependencies)
        self.assertEqual(xr["dependencies"]["llmpda.sim"], {"version": "=0.1.0"})
        self.assertEqual(xr["settings"], {"app": {
            "window": {"title": "LLM-PDA Simulator XR"},
            "environment": {"name": "LLM PDA Simualator"},
        }})
        base = tomllib.loads((ROOT / "apps" / "llmpda.sim.kit").read_text(encoding="utf-8"))
        self.assertEqual(xr["settings"]["app"]["environment"]["name"], base["settings"]["app"]["environment"]["name"])

    def test_provenance_cannot_authorize_base_drift(self):
        path = self.repo / "apps" / "llmpda.sim.kit"
        path.write_text(path.read_text(encoding="utf-8").replace("rtx.ecoMode.enabled = true", "rtx.ecoMode.enabled = false"), encoding="utf-8")
        provenance_path = self.repo / "apps" / "application_provenance.json"
        provenance = json.loads(provenance_path.read_text(encoding="utf-8"))
        provenance["effective_toml_sha256"] = validator.effective_hash(tomllib.loads(path.read_text(encoding="utf-8")))
        provenance_path.write_text(json.dumps(provenance), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "Base app bytes"):
            validator.validate_applications(self.repo)

    def test_provenance_drift_rejected(self):
        path = self.repo / "apps" / "application_provenance.json"
        data = json.loads(path.read_text(encoding="utf-8"))
        data["enabled_lock_count"] = 25
        path.write_text(json.dumps(data), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "Provenance mismatch"):
            validator.validate_applications(self.repo)

    def test_xr_dependency_changes_fail_closed(self):
        mutations = [
            ('"=0.1.0"', '"0.1.0"'),
            ('"omni.kit.xr.core" = {}', '"omni.kit.xr.core" = {optional=true}'),
            ('"omni.kit.xr.cloudxr" = {}', '"omni.kit.xr.cloudxr" = {optional=true}'),
            ('"omni.kit.xr.core" = {}\n', ''),
            ('"omni.kit.xr.cloudxr" = {}\n', ''),
            ('"omni.kit.xr.core" = {}', '"omni.kit.xr.bundle" = {}'),
        ]
        for extra in ("omni.kit.xr.ui.window.profile", "omni.kit.xr.ui.window.viewport", "omni.kit.xr.ui.stage", "omni.kit.xr.system.simulatedxr", "omni.kit.xr.system.openxr", "omni.kit.livestream.webrtc", "unapproved.extension"):
            mutations.append(('"omni.kit.xr.core" = {}', '"omni.kit.xr.core" = {}\n"' + extra + '" = {}'))
        for old, new in mutations:
            with self.subTest(new=new):
                shutil.copyfile(ROOT / "apps" / "llmpda.sim.xr.kit", self.repo / "apps" / "llmpda.sim.xr.kit")
                self.change_xr(old, new)
                with self.assertRaisesRegex(ValueError, "approved minimal"):
                    validator.validate_applications(self.repo)

    def test_xr_science_start_and_world_settings_rejected(self):
        for addition in ('\n[settings.physics]\nenabled=false\n', '\n[settings.app]\nautoStart=true\n', '\n[settings.exts."omni.kit.xr.core"]\nprofile="cloudxr"\n', '\n[settings.llmPda]\nscenario="external.usd"\n'):
            with self.subTest(addition=addition):
                shutil.copyfile(ROOT / "apps" / "llmpda.sim.xr.kit", self.repo / "apps" / "llmpda.sim.xr.kit")
                with (self.repo / "apps" / "llmpda.sim.xr.kit").open("a", encoding="utf-8") as stream:
                    stream.write(addition)
                with self.assertRaisesRegex(ValueError, "settings may only"):
                    validator.validate_applications(self.repo)
        for old, new in [('name = "LLM PDA Simualator"', 'name = "default"'), ('name = "LLM PDA Simualator"', 'name = ""'), ('[settings.app.environment]\nname = "LLM PDA Simualator"', ''), ('title = "LLM-PDA Simulator XR"', 'title = "Unapproved title"')]:
            with self.subTest(metadata=new):
                shutil.copyfile(ROOT / "apps" / "llmpda.sim.xr.kit", self.repo / "apps" / "llmpda.sim.xr.kit")
                self.change_xr(old, new)
                with self.assertRaisesRegex(ValueError, "settings may only|package metadata"):
                    validator.validate_applications(self.repo)

    def test_core_xr_dependency_and_import_rejected(self):
        config = self.repo / "extension" / "llm_pda.simulator" / "config" / "extension.toml"
        with config.open("a", encoding="utf-8") as stream:
            stream.write('"omni.kit.xr.core" = {}\n')
        with self.assertRaisesRegex(ValueError, "core config"):
            validator.validate_applications(self.repo)
        config.write_text('[package]\nversion="0.8.0"\n', encoding="utf-8")
        module = self.repo / "extension" / "llm_pda.simulator" / "llm_pda_simulator" / "bad.py"
        module.parent.mkdir()
        module.write_text("import omni.kit.xr.core\n", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "XR reference"):
            validator.validate_applications(self.repo)

    def test_tools_do_not_import_simulator_or_kit(self):
        for file in ("launch_simulator.py", "validate_applications.py"):
            tree = ast.parse((ROOT / "tools" / file).read_text(encoding="utf-8"))
            names = [node.module for node in ast.walk(tree) if isinstance(node, ast.ImportFrom)]
            names += [alias.name for node in ast.walk(tree) if isinstance(node, ast.Import) for alias in node.names]
            self.assertFalse(any(name and (name.startswith("omni") or name.startswith("llm_pda_simulator")) for name in names))

    def test_pure_command_paths_source_and_search_dirs(self):
        for mode, app in launcher.APP_FILES.items():
            with self.subTest(mode=mode):
                argv = launcher.build_command(self.runtime, mode, repo_root=self.repo)
                self.assertEqual(argv[:2], [str(self.runtime / "kit" / "kit.exe"), str(self.repo / "apps" / app)])
                self.assertEqual(argv[2:8], ["--ext-folder", str(self.runtime / "exts"), "--ext-folder", str(self.runtime / "extscache"), "--ext-folder", str(self.repo / "apps")])
                self.assertFalse(any(arg.startswith("--/app/exts/folders") for arg in argv))
                self.assertEqual(json.loads(argv[8].split("=", 1)[1]), [str(self.repo / "extension" / "llm_pda.simulator")])
                self.assertEqual(argv[9:], ["--enable", "llm_pda.simulator"])
                self.assertNotIn("--exec", argv)
        with patch.object(subprocess, "Popen", side_effect=AssertionError("builder must be pure")):
            launcher.build_command(self.runtime / "does not exist", repo_root=self.repo)

    def test_unknown_mode_rejected(self):
        with self.assertRaisesRegex(ValueError, "Unsupported mode"):
            launcher.build_command(self.runtime, "unknown", repo_root=self.repo)

    def test_missing_inputs_rejected(self):
        paths = [self.runtime / "kit" / "kit.exe", self.runtime / "exts", self.runtime / "extscache", self.repo / "apps" / "llmpda.sim.kit", self.repo / "apps" / "llmpda.sim.xr.kit", self.repo / "extension" / "llm_pda.simulator" / "config" / "extension.toml"]
        for path in paths:
            with self.subTest(path=path):
                renamed = path.with_name(path.name + ".held")
                path.rename(renamed)
                try:
                    with self.assertRaisesRegex(ValueError, "missing"):
                        launcher.validate_paths(self.runtime, "xr", repo_root=self.repo)
                finally:
                    renamed.rename(path)

    def test_dry_run_prints_argv_without_process(self):
        for mode in ("desktop", "xr"):
            with self.subTest(mode=mode), patch.object(launcher, "ROOT", self.repo), patch.object(subprocess, "Popen") as popen, contextlib.redirect_stdout(io.StringIO()) as output:
                self.assertEqual(launcher.main(["--kit-root", str(self.runtime), "--mode", mode, "--dry-run"]), 0)
                self.assertEqual(json.loads(output.getvalue()), launcher.build_command(self.runtime, mode, repo_root=self.repo))
                popen.assert_not_called()

    def test_default_is_desktop_and_dry_run_errors_do_not_launch(self):
        with patch.object(launcher, "ROOT", self.repo), patch.object(subprocess, "Popen") as popen, contextlib.redirect_stdout(io.StringIO()) as output, contextlib.redirect_stderr(io.StringIO()) as errors:
            self.assertEqual(launcher.main(["--kit-root", str(self.runtime), "--dry-run"]), 0)
            self.assertTrue(json.loads(output.getvalue())[1].endswith("llmpda.sim.kit"))
            self.assertEqual(launcher.main(["--kit-root", str(self.runtime / "absent"), "--mode", "xr", "--dry-run"]), 1)
            self.assertIn("missing", errors.getvalue())
            popen.assert_not_called()

    def test_launch_argument_list_and_no_xr_fallback(self):
        argv = launcher.build_command(self.runtime, "xr", repo_root=self.repo)
        child = Mock()
        child.wait.return_value = 17
        with patch.object(subprocess, "Popen", return_value=child) as popen:
            self.assertEqual(launcher.launch(argv, repo_root=self.repo), 17)
            popen.assert_called_once_with(argv, cwd=str(self.repo), shell=False)
            child.wait.assert_called_once_with()

    def test_interrupt_preserves_normal_kit_shutdown(self):
        child = Mock()
        child.wait.side_effect = KeyboardInterrupt()
        with patch.object(subprocess, "Popen", return_value=child) as popen, contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(launcher.launch(["offline command"], repo_root=self.repo), 130)
            popen.assert_called_once()
            child.terminate.assert_not_called()
            child.kill.assert_not_called()
            child.wait.assert_called_once_with()

    def test_kit_checkout_preserves_observed_lf_bytes(self):
        self.assertIn("*.kit text eol=lf", (ROOT / ".gitattributes").read_text(encoding="utf-8").splitlines())


if __name__ == "__main__":
    unittest.main()
