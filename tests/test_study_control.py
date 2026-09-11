from __future__ import annotations

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

try:
    from _bootstrap import ROOT
except ModuleNotFoundError:
    from tests._bootstrap import ROOT


CLI = ROOT / "tools" / "study_control.py"


def _sources(directory: Path):
    values = {
        "study": {
            "schema": "llm_pda_study_v1",
            "study_id": "study.alpha",
            "scenario_ids": ["scenario.alpha"],
            "condition_ids": ["condition.alpha"],
            "required_capabilities": ["gaze_2d"],
            "required_scene_roles": ["ego_vehicle"],
        },
        "scenario": {
            "schema": "llm_pda_scenario_v2",
            "scenario_name": "scenario.alpha",
            "events": [],
        },
        "condition": {
            "schema": "llm_pda_condition_v1",
            "condition_id": "condition.alpha",
            "decision": {"provider_id": "fixed"},
            "warning": {"enabled": False},
        },
        "lab-profile": {
            "schema": "llm_pda_lab_profile_v1",
            "profile_id": "lab.alpha",
            "capability_bindings": {"gaze_2d": "eye.primary"},
        },
        "scene-manifest": {
            "schema": "llm_pda_scene_interface_manifest_v1",
            "manifest_id": "scene.alpha",
            "role_paths": {"ego_vehicle": "/World/WizardVehicle1/Vehicle"},
        },
    }
    paths = {}
    for name, value in values.items():
        path = directory / f"{name}.json"
        path.write_text(json.dumps(value), encoding="utf-8")
        paths[name] = path
    return paths


def _command(action, paths, *extra):
    command = [sys.executable, str(CLI), action]
    for name, path in paths.items():
        command.extend((f"--{name}", str(path)))
    command.extend(extra)
    return subprocess.run(command, cwd=ROOT, text=True, capture_output=True)


class StudyControlCliTests(unittest.TestCase):
    def test_resolve_success_is_canonical_and_deterministic(self):
        with tempfile.TemporaryDirectory() as raw:
            paths = _sources(Path(raw))
            command_extra = (
                "--seed",
                "1001",
                "--plan-id",
                "trial.alpha.001",
                "--runtime-mode",
                "VALIDATION",
            )
            first = _command("resolve", paths, *command_extra)
            second = _command("resolve", paths, *command_extra)
        self.assertEqual(first.returncode, 0, first.stderr)
        self.assertEqual(first.stdout, second.stdout)
        self.assertEqual(first.stdout.strip(), json.dumps(
            json.loads(first.stdout), sort_keys=True, separators=(",", ":")
        ))
        payload = json.loads(first.stdout)
        self.assertTrue(payload["ok"])
        self.assertEqual(payload["status"]["state"], "resolved")
        self.assertEqual(payload["status"]["runtime_mode"], "VALIDATION")
        self.assertEqual(payload["plan"]["runtime_mode"], "VALIDATION")
        self.assertEqual(payload["plan_digest"], payload["plan_digest"].lower())

    def test_preflight_failure_is_machine_readable(self):
        with tempfile.TemporaryDirectory() as raw:
            paths = _sources(Path(raw))
            lab = json.loads(paths["lab-profile"].read_text(encoding="utf-8"))
            lab["capability_bindings"] = {}
            paths["lab-profile"].write_text(json.dumps(lab), encoding="utf-8")
            result = _command("preflight", paths)
        self.assertEqual(result.returncode, 2)
        payload = json.loads(result.stdout)
        self.assertFalse(payload["ok"])
        self.assertIn("missing", payload["error"])

    def test_status_does_not_import_or_start_kit(self):
        result = subprocess.run(
            [sys.executable, str(CLI), "status"],
            cwd=ROOT,
            text=True,
            capture_output=True,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        payload = json.loads(result.stdout)
        self.assertFalse(payload["status"]["manager_attached"])
        self.assertEqual(payload["status"]["state"], "empty")


if __name__ == "__main__":
    unittest.main()
