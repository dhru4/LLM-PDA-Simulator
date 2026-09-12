from __future__ import annotations
import ast
import hashlib
import json
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest
try:
    from _bootstrap import ROOT, MODULE_DIR, import_pure
except ModuleNotFoundError:
    from tests._bootstrap import ROOT, MODULE_DIR, import_pure
from tests.test_study_control import _sources
from tests.test_study_service import FakeManager
w = import_pure("study_workflow")
s = import_pure("study_service")
dc = import_pure("device_contracts")
c = import_pure("platform_contracts")

def sources(folder, device=False):
    paths = {name.replace("-", "_"): path for name, path in _sources(folder).items()}
    study = json.loads(paths["study"].read_text())
    study["required_capabilities"] = []
    paths["study"].write_text(json.dumps(study))
    if device:
        channel = dc.ChannelDescriptor("gaze.x", "normalized")
        descriptor = dc.DeviceDescriptor(dc.DeviceIdentity("eye.primary", "sim", "eye", "a"*64),
            "1.0.0", dc.Direction.INPUT, (channel,))
        requirement = dc.CapabilityRequirement("gaze", True, dc.Direction.INPUT, (channel,), dc.LossPolicy.ABORT)
        binding = dc.ExplicitBinding("eye.binding", "gaze", descriptor, None, dc.LossPolicy.ABORT, 4)
        paths["lab_profile"].write_text(json.dumps(c.LabProfileV2("lab.alpha", (requirement,), (binding,)).to_dict()))
    return paths

class LiveManager(FakeManager):
    def __init__(self, stage):
        super().__init__(stage)
        self.stage = SimpleNamespace(GetPrimAtPath=lambda path: SimpleNamespace(IsValid=lambda: path == "/World/WizardVehicle1/Vehicle"))
        self._subscription = object()
        self.scene_verification = SimpleNamespace(ok=True)
        self.condition_manager = SimpleNamespace(available_provider_ids={"fixed"})

class WorkflowTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.folder = Path(self.temp.name)
        self.paths = sources(self.folder)
        self.manager = LiveManager(object())
        self.service = s.StudyService.for_stage(object(), manager_factory=lambda stage: self.manager)
        self.service.configured_output_location = lambda: self.folder
        self.workflow = w.StudyWorkflow(self.service, draft_location=self.folder, output_location=self.folder)
        self.workflow.select_sources(self.paths)

    def tearDown(self):
        self.service.shutdown()
        self.temp.cleanup()

    def test_bundle_raw_bytes_digest_roundtrip_and_no_overwrite(self):
        original = {name: path.read_bytes() for name, path in self.paths.items()}
        bundle = self.folder / "bundle.json"
        self.workflow.save_bundle(bundle)
        bundle_bytes = bundle.read_bytes()
        with self.assertRaises(FileExistsError):
            self.workflow.save_bundle(bundle)
        self.workflow.load_bundle(bundle)
        self.assertEqual(dict(self.workflow.sources), original)
        self.assertEqual(bundle.read_bytes(), bundle_bytes)
        for name, data in original.items():
            self.assertEqual(self.workflow.provenance[name]["sha256"], hashlib.sha256(data).hexdigest())
            self.assertEqual(self.paths[name].read_bytes(), data)

    def test_bundle_digest_tampering_fails_without_replacing_draft(self):
        bundle = self.folder / "bundle.json"
        self.workflow.save_bundle(bundle)
        payload = json.loads(bundle.read_text())
        payload["sources"]["study"]["raw_hex"] = b"{}".hex()
        bundle.write_text(json.dumps(payload))
        prior = dict(self.workflow.sources)
        with self.assertRaises(ValueError):
            self.workflow.load_bundle(bundle)
        self.assertEqual(dict(self.workflow.sources), prior)

    def test_bad_schema_source_is_transactional(self):
        prior = dict(self.workflow.sources)
        self.paths["study"].write_text('{"schema":"unknown"}')
        with self.assertRaises(ValueError):
            self.workflow.select_sources(self.paths)
        self.assertEqual(dict(self.workflow.sources), prior)

    def test_repeatable_definition_validation_never_claims_offline_run_ready(self):
        offline_service = s.StudyService()
        offline_service.configured_output_location = lambda: self.folder
        offline = w.StudyWorkflow(offline_service, draft_location=self.folder, output_location=self.folder)
        offline.select_sources(self.paths)
        for _ in range(2):
            self.assertTrue(offline.validate()["ok"])
            report = offline.preflight()
            self.assertTrue(report["definition"]["ok"])
            self.assertFalse(report["run_ready"])
            self.assertEqual(report["live"]["backend"]["status"], "unavailable")
        self.assertEqual(offline.service.status().state.value, "empty")

    def test_live_workflow_exact_frozen_reset_abort_and_reload(self):
        plan = self.workflow.resolve(mode="VALIDATION", seed=12, plan_id="trial.alpha")
        self.assertTrue(self.workflow.preflight()["run_ready"])
        self.workflow.arm()
        self.workflow.start({"participant_id": "P-test", "session_id": "S-test", "trial_number": 1})
        with self.assertRaises(RuntimeError):
            self.workflow.select_sources(self.paths)
        with self.assertRaises(RuntimeError):
            self.workflow.resolve(mode="PARTICIPANT", seed=1, plan_id="changed")
        self.workflow.reset()
        self.assertIs(self.service.armed_plan, plan)
        self.assertTrue(self.workflow.frozen)
        self.workflow.abort()
        self.assertFalse(self.workflow.frozen)
        self.workflow.select_sources(self.paths)
        new_plan = self.workflow.resolve(mode="PARTICIPANT", seed=13, plan_id="trial.next")
        self.assertNotEqual(plan.content_digest, new_plan.content_digest)

    def test_resolved_abort_recovers_failed_preflight_without_core_changes(self):
        self.workflow.resolve(mode="PARTICIPANT", seed=1, plan_id="trial.alpha")
        self.manager.condition_manager.available_provider_ids = set()
        with self.assertRaises(RuntimeError):
            self.workflow.arm()
        self.workflow.abort()
        self.assertEqual(self.service.status().state.value, "aborted")
        self.assertIn(("abort",), self.manager.trace)
        self.workflow.select_sources(self.paths)
        self.assertFalse(self.workflow.frozen)

    def test_invalid_resolution_arguments_do_not_poison_live_lifecycle(self):
        with self.assertRaises(ValueError):
            self.workflow.resolve(mode="unknown", seed=1, plan_id="trial.alpha")
        self.assertEqual(self.service.status().state.value, "empty")

    def test_live_provider_or_scene_failure_blocks_arm(self):
        self.workflow.resolve(mode="PARTICIPANT", seed=1, plan_id="trial.alpha")
        self.manager.condition_manager.available_provider_ids = set()
        with self.assertRaises(RuntimeError):
            self.workflow.arm()
        self.manager.condition_manager.available_provider_ids = {"fixed"}
        self.manager.scene_verification.ok = False
        self.assertFalse(self.workflow.preflight()["run_ready"])

    def test_unavailable_required_device_v2_parsing_blocks_workflow_arm(self):
        paths = sources(self.folder, device=True)
        self.workflow.select_sources(paths)
        self.assertIsInstance(w.parse_source("lab_profile", paths["lab_profile"].read_bytes()), c.LabProfileV2)
        self.workflow.resolve(mode="VALIDATION", seed=1, plan_id="trial.device")
        report = self.workflow.preflight()
        self.assertEqual(report["live"]["devices"]["status"], "unavailable")
        with self.assertRaises(RuntimeError):
            self.workflow.arm()

    def test_views_allowlist_and_reject_every_lifecycle_command(self):
        for role in ("participant", "observer"):
            workflow = w.StudyWorkflow(self.service, role=role)
            expected = {"view": "participant"} if role == "participant" else {"view": "observer", "state": "empty"}
            self.assertEqual(workflow.projection(), expected)
            for operation in (lambda: workflow.select_sources(self.paths), workflow.validate, workflow.preflight,
                lambda: workflow.resolve(mode="PARTICIPANT", seed=1, plan_id="x"),
                workflow.arm, workflow.start, workflow.reset, workflow.abort,
                lambda: workflow.save_bundle(self.folder/"secret.json"),
                lambda: workflow.load_bundle(self.folder/"secret.json")):
                with self.assertRaises(PermissionError):
                    operation()

    def test_probe_is_non_overwriting_and_missing_storage_blocks(self):
        original = self.folder / "participant.json"
        original.write_bytes(b"preserve")
        self.assertEqual(w.probe_location(self.folder)["status"], "ready")
        self.assertEqual(original.read_bytes(), b"preserve")
        self.assertFalse(any(self.folder.glob(".u2-probe-*")))
        self.workflow.output_location = self.folder / "missing"
        self.assertFalse(self.workflow.preflight()["run_ready"])

    def test_recording_actual_envelope_is_read_only_with_provenance(self):
        path = self.folder / "events.json"
        payload = {"schema": "llmpda_trial_events_v1", "condition": {"condition_id":"secret"},
            "runtime_mode":"VALIDATION", "ended_utc":"2026-09-11", "final_state":"ABORTED",
            "events":[{"event_type":"tor_triggered","time_s": 2.5}]}
        path.write_text(json.dumps(payload))
        original = path.read_bytes()
        report = w.inspect_recording(path)
        self.assertTrue(report["ok"])
        self.assertTrue(report["complete"])
        self.assertEqual(report["events"], payload["events"])
        self.assertIsNone(report["plan_digest"])
        self.assertEqual(report["control_reconstruction"], "unavailable")
        self.assertEqual(path.read_bytes(), original)
        self.assertEqual(report["sha256"], hashlib.sha256(original).hexdigest())

    def test_malformed_incomplete_and_session_recording_are_safe(self):
        path = self.folder / "events.json"
        for raw in ('{"schema":"llmpda_trial_events_v1","events":[2]}','{bad'):
            path.write_text(raw)
            self.assertFalse(w.inspect_recording(path)["ok"])
            self.assertEqual(path.read_text(), raw)
        path.write_text('{"schema":"llmpda_session_metadata_v1","trials":[]}')
        report = w.inspect_recording(path)
        self.assertEqual(report["recording_kind"], "session_inventory")
        self.assertFalse(report["complete"])

    def test_deployment_invalid_package_scene_and_storage_fail(self):
        root = ROOT / "extension/llm_pda.simulator"
        report = w.deployment_report(root, ROOT/"scenes/highway_v4_physics.usda",
            ROOT/"scenes/highway_v4_interface.json", self.folder, self.folder, "wrong")
        self.assertEqual(report["checks"]["package"]["status"], "failed")
        self.assertFalse(report["ok"])
        report = w.deployment_report(root, self.folder/"missing.usda",
            ROOT/"scenes/highway_v4_interface.json", self.folder, self.folder/"missing", "0.8.0")
        self.assertEqual(report["checks"]["saved_scene"]["status"], "failed")
        self.assertEqual(report["checks"]["output_storage"]["status"], "failed")

    def test_offline_deployment_does_not_claim_composed_interface_verified(self):
        report = w.deployment_report(ROOT/"extension/llm_pda.simulator",
            ROOT/"scenes/highway_v4_physics.usda", ROOT/"scenes/highway_v4_interface.json",
            self.folder, self.folder, "0.8.0")
        self.assertEqual(report["checks"]["package"]["status"], "ready")
        self.assertIn(report["checks"]["saved_scene"]["status"], ("ready", "unavailable"))
        if report["checks"]["saved_scene"]["status"] == "unavailable":
            self.assertFalse(report["ok"])

    def test_gui_has_real_visibility_and_guarded_legacy_callbacks(self):
        tree = ast.parse((MODULE_DIR/"scenario_editor.py").read_text())
        methods = {n.name:n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)}
        role_source = ast.unparse(methods["set_application_role"])
        self.assertIn("researcher_frame.visible", role_source)
        self.assertIn("readonly_frame.visible", role_source)
        for name in ("_on_start","_on_save","_on_load","_on_save_condition","_on_load_condition",
            "_on_preview_condition","_on_clear_hmi","_on_next_trial"):
            self.assertIn("_require_legacy_authoring", ast.unparse(methods[name]))
        self.assertIn("StudyWorkflow", ast.unparse(methods["_ensure_manager"]))

if __name__ == "__main__":
    unittest.main()
