"""Deterministic launcher security, sequencing and exact-resource ownership tests."""
import copy
import json
import os
from pathlib import Path
import socket
import subprocess
import sys
import tempfile
import types
import uuid
import unittest
from unittest.mock import patch, Mock

from tools import xr_demo_runtime as runtime

ROOT = Path(__file__).resolve().parents[1]


class LauncherTests(unittest.TestCase):
    def setUp(self):
        (ROOT / "build").mkdir(exist_ok=True)
        self.temp = tempfile.TemporaryDirectory(dir=ROOT / "build")
        self.base = Path(self.temp.name)
        self.repo = self.base / "repo"; self.repo.mkdir()
        self.private = self.base / "private"; self.private.mkdir()
        self.run_root = self.private / "runs"; self.run_root.mkdir()
        self.kit = self.base / "kit"; self.kit.mkdir()
        self.websockets = self.base / "websockets"; self.websockets.mkdir()
        self.ca = self.private / "ca.pem"; self.ca.write_text("not a certificate")
        self.cert = self.private / "cert.pem"; self.cert.write_text("certificate")
        self.key = self.private / "key.pem"; self.key.write_text("key")
        self.control_template = self.private / "control-template.json"
        self.interface_template = self.private / "interface-template.json"
        self.profile_path = self.private / "profile.json"
        self.profile = dict(schema=runtime.SCHEMA, repo_root=str(self.repo), kit_root=str(self.kit),
                            interface_template=str(self.interface_template), run_root=str(self.run_root),
                            websockets_path=str(self.websockets), ca_certificate=str(self.ca),
                            startup_timeout_seconds=30, shutdown_timeout_seconds=5, credential_seconds=900)
        self.control = dict(certificate=str(self.cert), private_key=str(self.key), grant="template grant",
                            grant_expires_at=1, address="127.0.0.1", port=19444, authority="localhost:19444",
                            protocol_version=4, catalog=[{"approved": "unchanged"}])
        self.config = dict(certificate=str(self.cert), private_key=str(self.key), enrollment_proof="template proof",
                           control_config=str(self.control_template), address="127.0.0.1", port=19443,
                           origin="https://localhost:19443", authority="localhost:19443", media={"approved": True})
        for path, value in ((self.profile_path, self.profile), (self.interface_template, self.config), (self.control_template, self.control)):
            runtime.write_exclusive(path, value)
        (self.repo / "tools").mkdir(); (self.repo / "scenes").mkdir()
        (self.repo / "tools/xr_demo_kit_bootstrap.py").touch(); (self.repo / "scenes/highway_v4_physics.usda").touch()
        self.acl = patch.object(runtime, "private_acl"); self.acl.start()

    def tearDown(self):
        self.acl.stop(); self.temp.cleanup()

    def save_profile(self, value):
        self.profile_path.write_text(json.dumps(value))

    def fake_original(self):
        def load(path):
            config = runtime.read_json(path)
            return config, runtime.read_json(config["control_config"])
        return types.SimpleNamespace(build_command=Mock(return_value=["kit.exe", "approved.kit"]),
            load_config=Mock(side_effect=load), base=types.SimpleNamespace(prepare_profile=Mock()),
            build_child_environment=Mock(return_value={"PATH": "native", "OMNICLIENT_HUB_MODE": "disabled"}),
            ParticipantServer=Mock())

    def controller(self):
        child = Mock(pid=4242); child.poll.return_value = None
        owner = runtime.DemoController(popen=Mock(return_value=child), wall=lambda: 1000)
        return owner, child

    def prepared(self):
        owner, child = self.controller(); original = self.fake_original()
        with patch.object(runtime, "import_originals", return_value=original), patch.object(runtime, "verify_renderer", return_value=self.repo), \
                patch.object(runtime, "validate_tls"), patch.object(runtime, "reserve_ports"):
            owner.prepare(self.profile_path)
        return owner, child, original

    def snapshot(self, owner, **changes):
        value = dict(run_id=owner.run_id, pid=owner.child.pid, observed_at=1000, service_state="EMPTY",
                     stage_ready=True, service_ready=True, gateway_ready=True, media_ready=True,
                     connected=False, failed=False, timeline_playing=False)
        value.update(changes)
        (owner.run / "status.json").write_text(json.dumps(value))
        return value

    def test_valid_profile_and_unknown_or_duplicate_fields(self):
        self.assertEqual(runtime.load_profile(self.profile_path), self.profile)
        self.save_profile(dict(self.profile, unknown=True))
        with self.assertRaises(runtime.LaunchError): runtime.load_profile(self.profile_path)
        self.profile_path.write_text('{"schema":1,"schema":2}')
        with self.assertRaises(runtime.LaunchError): runtime.load_profile(self.profile_path)

    def test_boolean_timeout_is_not_integer(self):
        self.save_profile(dict(self.profile, credential_seconds=True))
        with self.assertRaises(runtime.LaunchError): runtime.load_profile(self.profile_path)

    def test_rejects_relative_and_repository_private_inputs(self):
        for field, value in (("run_root", "relative"), ("run_root", str(self.repo)), ("interface_template", str(self.repo / "tools/xr_demo_kit_bootstrap.py"))):
            self.save_profile(dict(self.profile, **{field: value}))
            with self.assertRaises(runtime.LaunchError): runtime.load_profile(self.profile_path)

    def test_rejects_reparse_ancestor(self):
        real_stat = Path.lstat
        def redirect(path):
            value = real_stat(path)
            if path == self.private:
                return types.SimpleNamespace(st_file_attributes=0x400, st_mode=value.st_mode)
            return value
        with patch.object(Path, "lstat", redirect):
            with self.assertRaises(runtime.LaunchError): runtime.physical_path(self.profile_path, self.repo)

    def test_private_acl_rejection_propagates(self):
        with patch.object(runtime, "private_acl", side_effect=runtime.LaunchError("private_acl")):
            with self.assertRaisesRegex(runtime.LaunchError, "permissions"): runtime.load_profile(self.profile_path)

    def test_fresh_config_only_changes_authorized_fields_and_never_overwrites(self):
        old = (self.interface_template.read_bytes(), self.control_template.read_bytes())
        owner, child, original = self.prepared()
        generated_control = dict(owner.control); generated_config = dict(owner.config)
        self.assertRegex(generated_control.pop("grant"), r"^[A-Za-z0-9_-]{43}$")
        self.assertRegex(generated_config.pop("enrollment_proof"), r"^[A-Za-z0-9_-]{43}$")
        self.assertNotEqual(owner.proof, owner.control["grant"])
        self.assertEqual(generated_control.pop("grant_expires_at"), 1900)
        self.assertEqual(generated_config.pop("control_config"), str(owner.run / "control.json"))
        expected_control = dict(self.control); expected_control.pop("grant"); expected_control.pop("grant_expires_at")
        expected_config = dict(self.config); expected_config.pop("enrollment_proof"); expected_config.pop("control_config")
        self.assertEqual(generated_control, expected_control); self.assertEqual(generated_config, expected_config)
        self.assertEqual(old, (self.interface_template.read_bytes(), self.control_template.read_bytes()))
        command = owner.popen.call_args.args[0]
        self.assertIn("--exec", command)
        self.assertFalse(owner.popen.call_args.kwargs["shell"])
        self.assertNotIn(str(sys.executable), command)
        child.poll.return_value = 0; owner.cleanup()
        owner2, child2, _ = self.prepared()
        self.assertNotEqual(owner.run_id, owner2.run_id)
        child2.poll.return_value = 0; owner2.cleanup()

    def test_second_instance_does_not_delete_first_lease(self):
        owner, child, original = self.prepared()
        before = owner.lease.read_bytes()
        second, _ = self.controller()
        with patch.object(runtime, "import_originals", return_value=original), patch.object(runtime, "verify_renderer", return_value=self.repo):
            with self.assertRaisesRegex(runtime.LaunchError, "lease"): second.prepare(self.profile_path)
        second.cleanup()
        self.assertEqual(owner.lease.read_bytes(), before)
        child.poll.return_value = 0; owner.cleanup()

    def test_stop_only_waits_owned_child_and_preserves_unrelated_files(self):
        owner, child, _ = self.prepared()
        sentinel = self.run_root / "unrelated.txt"; sentinel.write_text("preserve")
        owner.cleanup()
        child.wait.assert_called_once_with(timeout=5)
        child.kill.assert_not_called(); child.terminate.assert_not_called()
        self.assertFalse(owner.run.exists()); self.assertEqual(sentinel.read_text(), "preserve")

    def test_timeout_retains_run_and_lease_and_stops_https(self):
        owner, child, _ = self.prepared()
        child.wait.side_effect = subprocess.TimeoutExpired("owned kit", 5)
        server = Mock(); owner.server = server
        with self.assertRaisesRegex(runtime.LaunchError, "did not shut down"): owner.cleanup()
        self.assertTrue(owner.lease.exists()); self.assertTrue(owner.run.exists()); server.shutdown.assert_called_once()
        self.assertEqual(runtime.read_json(owner.run / "stop.json"), {"run_id": owner.run_id, "pid": child.pid})
        child.poll.return_value = 0; owner.cleanup()

    def test_cleanup_never_deletes_unknown_run_file(self):
        owner, child, _ = self.prepared()
        unknown = owner.run / "unrelated.txt"; unknown.write_text("retain")
        child.poll.return_value = 0; owner.cleanup()
        self.assertEqual(unknown.read_text(), "retain")

    def test_startup_failure_unwinds_without_spawning(self):
        owner, child = self.controller(); events = []; owner.notify = lambda state, facts: events.append((state, facts))
        original = self.fake_original()
        with patch.object(runtime, "import_originals", return_value=original), patch.object(runtime, "verify_renderer", return_value=self.repo), \
                patch.object(runtime, "validate_tls", side_effect=ValueError("secret that must not leak")):
            self.assertFalse(owner.run_demo(self.profile_path))
        owner.popen.assert_not_called(); self.assertFalse(any(self.run_root.iterdir()))
        self.assertEqual(events[-1][1]["code"], "tls"); self.assertNotIn("secret", json.dumps(events))

    def test_cancellation_before_prerequisites_never_spawns(self):
        owner, _ = self.controller(); owner.stop()
        self.assertFalse(owner.run_demo(self.profile_path)); owner.popen.assert_not_called()

    def test_status_rejects_stale_wrong_identity_nonfinite_and_type(self):
        owner, child, _ = self.prepared()
        for changes in ({"pid": 42}, {"run_id": "wrong"}, {"observed_at": 994}, {"observed_at": float("nan")}, {"connected": 1}):
            self.snapshot(owner, **changes)
            self.assertIsNone(runtime.read_status(owner.run / "status.json", owner.run_id, child.pid, now=lambda:1000))
        self.snapshot(owner)
        self.assertIsNotNone(runtime.read_status(owner.run / "status.json", owner.run_id, child.pid, now=lambda:1000))
        for state in ("EMPTY", "LOADED", "VALIDATED", "PREFLIGHTED", "RESOLVED", "ARMED", "RUNNING", "FINALIZED", "ABORTED", "FAULTED"):
            self.snapshot(owner, service_state=state)
            self.assertIsNotNone(runtime.read_status(owner.run / "status.json", owner.run_id, child.pid, now=lambda:1000))
        child.poll.return_value = 0; owner.cleanup()

    def test_native_must_be_empty_paused_and_fully_ready(self):
        owner, child, _ = self.prepared()
        status = self.snapshot(owner)
        with patch.object(runtime, "read_status", return_value=status), patch.object(runtime, "verified_request") as probe:
            owner.wait_native(); probe.assert_called_once()
        for changes in ({"timeline_playing": True}, {"service_state": "RUNNING"}, {"failed": True}):
            status = dict(status, **changes)
            with patch.object(runtime, "read_status", return_value=status):
                with self.assertRaises(runtime.LaunchError): owner.wait_native()
        child.poll.return_value = 0; owner.cleanup()

    def test_early_child_exit_blocks_https(self):
        owner, child, original = self.prepared(); child.poll.return_value = 4
        with self.assertRaisesRegex(runtime.LaunchError, "exited"): owner.wait_native()
        original.ParticipantServer.assert_not_called(); owner.cleanup()

    def test_native_timeout_and_incomplete_status_do_not_start_https(self):
        owner, child, original = self.prepared()
        with patch.object(runtime.time, "monotonic", side_effect=[0, 31]):
            with self.assertRaises(runtime.LaunchError): owner.wait_native()
        original.ParticipantServer.assert_not_called(); child.poll.return_value = 0; owner.cleanup()

    def test_https_uses_original_server_and_url_never_contains_proof(self):
        owner, child, original = self.prepared(); events=[]; owner.notify=lambda state,facts:events.append((state,facts))
        with patch.object(runtime, "verified_request") as probe:
            owner.serve(original)
        original.ParticipantServer.assert_called_once_with(owner.config, owner.control)
        original.ParticipantServer.return_value.start.assert_called_once()
        self.assertTrue(probe.call_args.kwargs["enrollment"])
        self.assertEqual(events[-1][1]["url"], "https://localhost:19443/participant/enroll")
        self.assertTrue(events[-1][1]["desktop_only"])
        self.assertNotIn(owner.proof, json.dumps(events)); self.assertNotIn(owner.control["grant"], json.dumps(events))
        child.poll.return_value = 0; owner.cleanup()

    def test_occupied_port_preflight(self):
        with socket.socket() as owned:
            owned.bind(("127.0.0.1", 0)); port = owned.getsockname()[1]
            with self.assertRaisesRegex(runtime.LaunchError, "port"):
                runtime.reserve_ports(dict(address="127.0.0.1", port=port), self.control)

    def test_tls_invalid_cert_never_falls_back(self):
        with self.assertRaises(ssl_error_types()): runtime.validate_tls(self.config, self.ca)

    def test_frozen_path_sanitization_removes_only_extraction_children(self):
        extraction = self.base / "one file"; extraction.mkdir()
        with patch.object(runtime.sys, "_MEIPASS", str(extraction), create=True):
            env = runtime.sanitized_environment({"PATH": os.pathsep.join([str(extraction), str(extraction / "bin"), str(self.kit)]), "SAFE": "yes"})
        self.assertEqual(env, {"PATH": str(self.kit), "SAFE": "yes"})

    def test_frozen_windows_dll_directory_is_restored_on_failure(self):
        dll = Mock(); dll.SetDllDirectoryW.return_value = True
        with patch.object(runtime.os, "name", "nt"), patch.object(runtime.sys, "frozen", True, create=True), \
                patch.object(runtime.sys, "_MEIPASS", "extraction", create=True), patch.object(runtime.ctypes, "WinDLL", return_value=dll):
            with self.assertRaises(ValueError):
                with runtime.child_dll_scope(): raise ValueError("child creation failed")
        self.assertEqual([call.args for call in dll.SetDllDirectoryW.call_args_list], [(None,), ("extraction",)])


def ssl_error_types():
    import ssl
    return (ssl.SSLError, OSError)


class TrustedTlsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Reuse existing isolated offline credential fixture; no simulator owner.
        from test_xr_gateway_wss import WssTests
        WssTests.setUpClass.__func__(cls)

    @classmethod
    def tearDownClass(cls):
        from test_xr_gateway_wss import WssTests
        WssTests.tearDownClass.__func__(cls)

    def config(self, authority="localhost:19444"):
        return dict(certificate=str(self.private / "server.pem"), private_key=str(self.private / "server-key.pem"), authority=authority)

    def test_trusted_tls_peer_completion_and_hostname_verification(self):
        for _ in range(3):
            runtime.validate_tls(self.config(), self.private / "ca.pem")
        with self.assertRaises(ssl_error_types()):
            runtime.validate_tls(self.config("wrong-host.invalid:19444"), self.private / "ca.pem")

    def test_untrusted_ca_is_rejected(self):
        import ssl
        with patch.object(runtime.ssl, "create_default_context", side_effect=lambda **kw: ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)):
            with self.assertRaises(ssl_error_types()):
                runtime.validate_tls(self.config(), self.private / "ca.pem")


@unittest.skipUnless(os.name == "nt", "Actual Windows ACL regression")
class WindowsPrivateRunTests(unittest.TestCase):
    def setUp(self):
        # Host validation supplies an external private scratch; never adjust an
        # existing setup ACL. Own just this newly created empty test parent.
        scratch = Path(tempfile.gettempdir()).resolve()
        runtime.physical_path(scratch, ROOT, directory=True)
        runtime.private_acl(scratch)
        self.parent = scratch / ("xr8-acl-test-" + uuid.uuid4().hex)
        self.parent.mkdir()  # inherit existing admitted private ACL
        runtime.private_acl(self.parent)

    def tearDown(self):
        for child in self.parent.iterdir():
            for item in child.iterdir():
                item.unlink()
            child.rmdir()
        self.parent.rmdir()

    def test_real_windows_run_and_config_inherit_strict_private_acl(self):
        run = self.parent / "run"
        runtime.create_private_run(run, ROOT)
        runtime.private_acl(run)
        runtime.write_exclusive(run / "control.json", {"test": "nonsecret"})
        runtime.private_acl(run / "control.json")
        with self.assertRaises(FileExistsError):
            runtime.create_private_run(run, ROOT)
        self.assertEqual(runtime.read_json(run / "control.json"), {"test": "nonsecret"})

    def test_real_foreign_read_ace_rejected_for_parent_and_run(self):
        run = self.parent / "foreign"
        runtime.create_private_run(run, ROOT)
        result = subprocess.run([str(Path(os.environ.get("SystemRoot", "C:/Windows")) / "System32/icacls.exe"),
                                 str(run), "/grant", "*S-1-5-32-545:(OI)(CI)(R)"],
                                capture_output=True, text=True, timeout=10)
        self.assertEqual(result.returncode, 0, "Unable to install test-only foreign ACE on new empty test directory")
        with self.assertRaises(runtime.LaunchError) as error:
            runtime.private_acl(run)
        self.assertEqual(error.exception.code, "private_acl")
        with self.assertRaises(runtime.LaunchError):
            runtime.create_private_run(run / "nested", ROOT)
        self.assertFalse((run / "nested").exists())


if __name__ == "__main__": unittest.main()
