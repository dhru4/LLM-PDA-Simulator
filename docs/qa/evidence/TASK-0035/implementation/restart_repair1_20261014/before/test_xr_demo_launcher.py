"""Deterministic launcher security, sequencing and exact-resource ownership tests."""
import copy
import asyncio
import contextlib
import dataclasses
import json
import os
from pathlib import Path
import socket
import subprocess
import sys
import tempfile
import threading
import types
import uuid
import unittest
from unittest.mock import patch, Mock

from tools import xr_demo_runtime as runtime
from tools import xr_demo_kit_bootstrap as native

try:
    from _bootstrap import import_pure
except ModuleNotFoundError:
    from tests._bootstrap import import_pure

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
        owner = runtime.DemoController(popen=Mock(return_value=child), wall=lambda: 1000,
            process_probe=lambda pid: dict(state="live", created=pid * 100), mutex_factory=lambda root: contextlib.nullcontext())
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

    def dynamic_profile(self):
        value = dict(self.profile, schema=runtime.SCHEMA_V2, network_mode="dynamic_lan_ipv4", mkcert_executable=str(self.private / "mkcert.exe"))
        self.save_profile(value)
        return value

    def test_profile_v2_dynamic_lan_is_explicit_and_v1_remains_static(self):
        with patch.object(runtime.lan, "issuer_material") as issuer:
            self.assertEqual(runtime.load_profile(self.profile_path), self.profile)
            issuer.assert_not_called()
            value = self.dynamic_profile()
            self.assertEqual(runtime.load_profile(self.profile_path), value)
            issuer.assert_called_once()
            self.save_profile(dict(value, network_mode="automatic"))
            with self.assertRaises(runtime.LaunchError): runtime.load_profile(self.profile_path)
            self.save_profile(dict(self.profile, network_mode="dynamic_lan_ipv4"))
            with self.assertRaises(runtime.LaunchError): runtime.load_profile(self.profile_path)

    def test_dynamic_lan_preparation_uses_original_validators_and_preserves_catalog(self):
        self.dynamic_profile()
        self.config.update(lan_approved=True)
        self.control.update(lan_approved=True, origins=[self.config["origin"]])
        runtime.write_exclusive(self.private / "approved-marker.json", {"fixture": True})
        self.interface_template.write_text(json.dumps(self.config)); self.control_template.write_text(json.dumps(self.control))
        templates = (self.interface_template.read_bytes(), self.control_template.read_bytes())
        owner, child = self.controller(); original = self.fake_original()
        selected = dict(ip="192.168.4.17", luid=100, name="Physical Ethernet")
        def leaf(profile, run, ip, owned, **kwargs):
            # Credentials are issued after certificate work, not before its timeout.
            self.assertEqual(owner.proof, "")
            self.assertFalse((run / "control.json").exists())
            paths = [run / name for name in runtime.lan.LEAF_NAMES]
            owned.update(runtime.lan.LEAF_NAMES)
            for path in paths: path.write_text("synthetic issued output")
            return paths
        with patch.object(runtime.lan, "issuer_material"), patch.object(runtime.lan, "native_snapshot", return_value=[]), \
                patch.object(runtime.lan, "select_lan", return_value=selected), patch.object(runtime.lan, "issue_leaf", side_effect=leaf), \
                patch.object(runtime.lan, "confirm_lan") as confirmation, patch.object(runtime, "import_originals", return_value=original), \
                patch.object(runtime, "verify_renderer", return_value=self.repo), patch.object(runtime, "validate_tls") as tls, \
                patch.object(runtime, "reserve_ports"):
            owner.prepare(self.profile_path)
        original.load_config.assert_called_once_with(owner.run / "interface.json")
        self.assertEqual(tls.call_count, 2); confirmation.assert_called_once_with(selected)
        self.assertEqual(owner.config["origin"], "https://192.168.4.17:19443")
        self.assertEqual(owner.control["authority"], "192.168.4.17:19444")
        self.assertEqual(owner.config["media"], self.config["media"])
        self.assertEqual(owner.control["catalog"], self.control["catalog"])
        self.assertEqual(owner.control["origins"], [owner.config["origin"]])
        self.assertEqual((self.interface_template.read_bytes(), self.control_template.read_bytes()), templates)
        self.assertIn("lan-leaf-key.pem", owner.owned_files)
        child.poll.return_value = 0
        owner.cleanup(); self.assertFalse(owner.run.exists())

    def test_dynamic_lan_failure_never_spawns_kit_or_https(self):
        self.dynamic_profile(); owner, child = self.controller()
        with patch.object(runtime.lan, "issuer_material"), patch.object(runtime.lan, "native_snapshot", return_value=[]):
            with self.assertRaises(runtime.LaunchError) as error: owner.prepare(self.profile_path)
        self.assertEqual(error.exception.code, "lan_unavailable")
        self.assertIsNone(owner.lease); owner.popen.assert_not_called(); self.assertIsNone(owner.server)
        owner, child = self.controller(); original = self.fake_original()
        self.config.update(lan_approved=True); self.control.update(lan_approved=True, origins=[self.config["origin"]])
        self.interface_template.write_text(json.dumps(self.config)); self.control_template.write_text(json.dumps(self.control))
        with patch.object(runtime.lan, "issuer_material"), patch.object(runtime.lan, "native_snapshot", return_value=[]), \
                patch.object(runtime.lan, "select_lan", return_value=dict(ip="192.168.4.17", luid=100, name="LAN")), \
                patch.object(runtime.lan, "issue_leaf", return_value=(self.cert, self.key)), \
                patch.object(runtime.lan, "confirm_lan", side_effect=runtime.lan.LanError("lan_changed")), \
                patch.object(runtime, "import_originals", return_value=original), patch.object(runtime, "verify_renderer", return_value=self.repo), \
                patch.object(runtime, "validate_tls"), patch.object(runtime, "reserve_ports"):
            with self.assertRaises(runtime.LaunchError) as error: owner.prepare(self.profile_path)
        self.assertEqual(error.exception.code, "lan_changed")
        owner.popen.assert_not_called(); self.assertIsNone(owner.server)
        owner.cleanup()

    def test_explicit_hotspot_routes_without_physical_lan_fallback_and_rechecks(self):
        profile = self.dynamic_profile(); profile["network_mode"] = "windows_mobile_hotspot"; self.save_profile(profile)
        self.config.update(lan_approved=True); self.control.update(lan_approved=True, origins=[self.config["origin"]])
        self.interface_template.write_text(json.dumps(self.config)); self.control_template.write_text(json.dumps(self.control))
        before = (self.interface_template.read_bytes(), self.control_template.read_bytes())
        owner, child = self.controller(); original = self.fake_original()
        selected = dict(ip="172.22.8.9", prefix=28, name="Windows Mobile Hotspot", guid="a", index=5, luid=100)
        with patch.object(runtime.lan, "issuer_material"), patch.object(runtime.hotspot, "discover", return_value=selected), \
                patch.object(runtime.hotspot, "confirm_hotspot") as confirm, patch.object(runtime.lan, "select_lan") as physical, \
                patch.object(runtime.lan, "issue_leaf", return_value=(self.cert, self.key)) as issue, \
                patch.object(runtime, "import_originals", return_value=original), patch.object(runtime, "verify_renderer", return_value=self.repo), \
                patch.object(runtime, "validate_tls") as tls, patch.object(runtime, "reserve_ports"):
            owner.prepare(self.profile_path)
        physical.assert_not_called(); confirm.assert_called_once()
        self.assertEqual(confirm.call_args.args[0], selected)
        self.assertEqual(issue.call_args.args[2], selected["ip"])
        self.assertEqual(owner.config["origin"], f'https://{selected["ip"]}:{self.config["port"]}')
        self.assertEqual(owner.control["origins"], [owner.config["origin"]])
        self.assertEqual(tls.call_count, 2)
        self.assertEqual((self.interface_template.read_bytes(), self.control_template.read_bytes()), before)
        child.poll.return_value = 0; owner.cleanup()

    def test_hotspot_absent_or_changed_blocks_kit_and_https(self):
        profile = self.dynamic_profile(); profile["network_mode"] = "windows_mobile_hotspot"; self.save_profile(profile)
        owner, child = self.controller()
        with patch.object(runtime.lan, "issuer_material"), patch.object(runtime.hotspot, "discover", side_effect=runtime.hotspot.HotspotError("hotspot_inactive")), \
                patch.object(runtime.lan, "select_lan") as physical:
            with self.assertRaises(runtime.LaunchError) as error: owner.prepare(self.profile_path)
        self.assertEqual(error.exception.code, "hotspot_inactive"); physical.assert_not_called()
        owner.popen.assert_not_called(); self.assertIsNone(owner.lease); self.assertIsNone(owner.server)
        self.config.update(lan_approved=True); self.control.update(lan_approved=True, origins=[self.config["origin"]])
        self.interface_template.write_text(json.dumps(self.config)); self.control_template.write_text(json.dumps(self.control))
        owner, child = self.controller(); original = self.fake_original()
        with patch.object(runtime.lan, "issuer_material"), \
                patch.object(runtime.hotspot, "discover", return_value=dict(ip="172.22.8.9", prefix=28, name="Windows Mobile Hotspot")), \
                patch.object(runtime.hotspot, "confirm_hotspot", side_effect=runtime.hotspot.HotspotError("hotspot_changed")), \
                patch.object(runtime.lan, "issue_leaf", return_value=(self.cert, self.key)), \
                patch.object(runtime, "import_originals", return_value=original), patch.object(runtime, "verify_renderer", return_value=self.repo), \
                patch.object(runtime, "validate_tls"), patch.object(runtime, "reserve_ports"):
            with self.assertRaises(runtime.LaunchError) as error: owner.prepare(self.profile_path)
        self.assertEqual(error.exception.code, "hotspot_changed")
        owner.popen.assert_not_called(); self.assertIsNone(owner.server); owner.cleanup()

    def test_gui_hotspot_note_and_diagnostics_preserve_static_lan_notes(self):
        sys.path.insert(0, str(ROOT / "tools"))
        import xr_demo_launcher as gui
        self.assertIn("Windows Mobile Hotspot", gui.connection_note(dict(desktop_only=False, network_mode="windows_mobile_hotspot")))
        self.assertIn("same network", gui.connection_note(dict(desktop_only=False)))
        self.assertIn("Desktop-only", gui.connection_note(dict(desktop_only=True)))
        diagnostic = self.private / "diagnostic.json"
        window = gui.DemoWindow.__new__(gui.DemoWindow)
        window.diagnostic_output = diagnostic; window.history = []
        window.record("checking", dict(network_mode="windows_mobile_hotspot", selected_ip="172.22.8.9", selected_prefix=28, proof="SECRET"))
        value = json.loads(diagnostic.read_text())
        self.assertEqual(value["events"][0]["facts"]["selected_prefix"], 28)
        self.assertNotIn("SECRET", diagnostic.read_text())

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

    def legacy_fixture(self):
        run = self.run_root / ("e" * 32); run.mkdir()
        status = native.empty_facts(run.name); status["pid"] = 200002
        runtime.write_exclusive(run / "status.json", status)
        runtime.write_exclusive(run / "bootstrap-diagnostic.json", dict(run_id=run.name, pid=200002, failed=True, phase="drain"))
        (run / "private-evidence.bin").write_bytes(b"retained private fixture\x00")
        lease = self.run_root / "launcher.lease.json"
        runtime.write_exclusive(lease, dict(run_id=run.name, launcher_pid=200001))
        return run, lease

    def dead_owner(self):
        owner, child = self.controller()
        owner.process_probe = lambda pid: dict(state="absent", created=None) if pid in (200001, 200002) else dict(state="live", created=pid * 100)
        owner.conflicts = lambda profile: False; owner.recovery_ports = lambda profile: True
        return owner, child

    def prepare_fixture(self, owner):
        with patch.object(runtime, "import_originals", return_value=self.fake_original()), patch.object(runtime, "verify_renderer", return_value=self.repo), \
                patch.object(runtime, "validate_tls"), patch.object(runtime, "reserve_ports"):
            owner.prepare(self.profile_path)

    def test_dead_legacy_lease_archived_without_changing_run(self):
        prior, lease = self.legacy_fixture(); raw = lease.read_bytes()
        before = {p.name: p.read_bytes() for p in prior.iterdir()}
        owner, child = self.dead_owner(); self.prepare_fixture(owner)
        archive = list(self.run_root.glob("archived-lease-*.json")); self.assertEqual(len(archive), 1)
        self.assertEqual(archive[0].read_bytes(), raw)
        self.assertEqual({p.name: p.read_bytes() for p in prior.iterdir()}, before)
        self.assertNotEqual(owner.run, prior)
        child.poll.return_value = 0; owner.cleanup()

    def test_live_reused_or_unqueryable_owner_blocks_recovery(self):
        prior, lease = self.legacy_fixture(); before = lease.read_bytes()
        for state in (dict(state="live", created=9), dict(state="exited", created=10), None):
            owner, child = self.dead_owner()
            def probe(pid):
                if pid == 200001:
                    if state is None: raise runtime.LaunchError("recovery_blocked")
                    return state
                return dict(state="absent", created=None)
            owner.process_probe = probe
            with self.assertRaises(runtime.LaunchError): self.prepare_fixture(owner)
            owner.popen.assert_not_called(); self.assertEqual(lease.read_bytes(), before)

    def test_ambiguous_child_or_listener_blocks_recovery(self):
        prior, lease = self.legacy_fixture(); raw = lease.read_bytes()
        owner, child = self.dead_owner(); owner.recovery_ports = lambda profile: False
        with self.assertRaises(runtime.LaunchError): self.prepare_fixture(owner)
        owner.popen.assert_not_called(); self.assertEqual(lease.read_bytes(), raw)
        (prior / "status.json").unlink(); (prior / "bootstrap-diagnostic.json").unlink()
        owner, child = self.dead_owner()
        with self.assertRaises(runtime.LaunchError): self.prepare_fixture(owner)
        self.assertEqual(lease.read_bytes(), raw)

    def test_recovery_rechecks_lease_under_os_mutex(self):
        prior, lease = self.legacy_fixture(); owner, child = self.dead_owner()
        held = [False]; calls = []
        @contextlib.contextmanager
        def mutex(root):
            held[0] = True
            try: yield
            finally: held[0] = False
        owner.mutex_factory = mutex
        def conflicts(profile):
            self.assertTrue(held[0]); calls.append(1)
            if len(calls) == 2: lease.write_bytes(lease.read_bytes() + b" ")
            return False
        owner.conflicts = conflicts
        with self.assertRaises(runtime.LaunchError): self.prepare_fixture(owner)
        self.assertEqual(len(calls), 2); self.assertFalse(held[0]); owner.popen.assert_not_called()
        self.assertEqual(list(self.run_root.glob("archived-lease-*.json")), [])

    def test_abandoned_mutex_does_not_prove_stale_lease(self):
        prior, lease = self.legacy_fixture(); raw = lease.read_bytes()
        class Kernel:
            def __init__(self): self.events = []
            def CreateMutexW(self, security, initial, name): return 42
            def WaitForSingleObject(self, handle, timeout): return 128
            def ReleaseMutex(self, handle): self.events.append("release"); return True
            def CloseHandle(self, handle): self.events.append("close"); return True
        kernel = Kernel(); owner, child = self.dead_owner(); owner.process_probe = lambda pid: dict(state="live", created=123)
        owner.mutex_factory = runtime.acquisition_mutex
        with patch.object(runtime, "kernel_api", return_value=kernel):
            with self.assertRaises(runtime.LaunchError): self.prepare_fixture(owner)
        self.assertEqual(kernel.events, ["release", "close"]); self.assertEqual(lease.read_bytes(), raw)
        owner.popen.assert_not_called()

    def test_new_lease_records_process_creation_and_child_identity(self):
        owner, child, original = self.prepared()
        value = runtime.read_json(owner.lease)
        self.assertEqual(value["schema"], "llmpda_xr_launcher_lease_v2")
        self.assertEqual(value["launcher_created"], os.getpid() * 100)
        self.assertEqual(value["child"], dict(pid=child.pid, created=child.pid * 100))
        child.poll.return_value = 0; owner.cleanup()

    @unittest.skipUnless(os.name == "nt", "Windows named mutex/process APIs")
    def test_real_windows_process_identity_and_cross_thread_mutex_are_bounded(self):
        identity = runtime.process_identity(os.getpid())
        self.assertEqual(identity["state"], "live"); self.assertTrue(runtime.valid_creation(identity["created"]))
        self.assertEqual(runtime.process_identity(os.getpid()), identity)
        self.assertEqual(runtime.process_identity(0xffffffff), dict(state="absent", created=None))
        outcomes = []
        def contender():
            try:
                with runtime.acquisition_mutex(self.run_root): outcomes.append("wrong_acquisition")
            except runtime.LaunchError as error: outcomes.append(error.code)
        with runtime.acquisition_mutex(self.run_root):
            thread = threading.Thread(target=contender); thread.start(); thread.join(2)
            self.assertFalse(thread.is_alive())
        self.assertEqual(outcomes, ["busy"])
        with runtime.acquisition_mutex(self.run_root): pass

    def test_cleanup_never_deletes_archived_lease_or_prior_run(self):
        prior, lease = self.legacy_fixture(); owner, child = self.dead_owner(); self.prepare_fixture(owner)
        retained = {p: p.read_bytes() for p in self.run_root.glob("*lease*json") if p != owner.lease}
        before = {p: p.read_bytes() for p in prior.iterdir()}
        child.poll.return_value = 0; owner.cleanup()
        for path, data in {**retained, **before}.items(): self.assertEqual(path.read_bytes(), data)

    def test_frozen_bootloader_parent_and_pinned_kit_conflict_are_exact(self):
        pid, parent = os.getpid(), os.getppid(); executable = (self.private / "LLM-PDA-XR-Demo.exe").resolve()
        rows = [dict(pid=pid, parent=parent, name="llm-pda-xr-demo.exe"), dict(pid=parent, parent=1, name="llm-pda-xr-demo.exe")]
        probe = lambda p: dict(state="live", created=200 if p == pid else 100)
        with patch.object(runtime.sys, "frozen", True, create=True), patch.object(runtime.sys, "executable", str(executable)):
            self.assertFalse(runtime.conflicting_process(self.profile, rows=rows, probe=probe, image=lambda p: executable))
            self.assertTrue(runtime.conflicting_process(self.profile, rows=rows + [dict(pid=200003, parent=1, name="llm-pda-xr-demo.exe")], probe=probe, image=lambda p: executable))
            kitrows = rows + [dict(pid=200004, parent=1, name="kit.exe")]
            image = lambda p: (self.kit / "kit/kit.exe").resolve() if p == 200004 else executable
            self.assertTrue(runtime.conflicting_process(self.profile, rows=kitrows, probe=probe, image=image))
            image = lambda p: (self.base / "unrelated/kit.exe").resolve() if p == 200004 else executable
            self.assertFalse(runtime.conflicting_process(self.profile, rows=kitrows, probe=probe, image=image))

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


class NativeItemContract:
    """Pinned Item.get requires default; indexed read never coerces Item to dict/bool."""
    def __init__(self, package):
        self.package = package

    def get(self, key, default):
        return self.package if key == "package/packageId" else default

    def __getitem__(self, key):
        return self.package if key == "package/packageId" else None

    def __bool__(self):
        raise AssertionError("Native Item truthiness is not Python dict admission")


class NativeContractFixture:
    """Only documented API shapes; unavailable APIs fail instead of permissive Mock."""
    def __init__(self):
        from llmpda_xr_gateway.session import Sessions, Enrollment
        self.audit = import_pure("xr_command_audit")
        self.platform = import_pure("platform_runtime")
        self.stage = types.SimpleNamespace(GetRootLayer=lambda: types.SimpleNamespace(realPath=str(native.approved_scene(ROOT))))
        self.events = []
        self.ticks = 0
        self.disabled = False
        self.enabled = native.PARTICIPANT_ID
        self.participant_path = ROOT / "app_exts/llmpda.xr.participant"
        self.renderer = "scene_view.exact"
        self.metadata = NativeItemContract(native.RENDERER_ID)
        self.renderer_path = ROOT / native.RENDERER_PATH
        self.state = self.platform.RuntimeStatus(self.platform.RuntimeState.EMPTY, 0, 0, None, None, True, False)
        self.service = types.SimpleNamespace(status=lambda: self.state)
        self.journal_state = dict(failed=False, writer_alive=True, pending_tickets=0)
        self.server = types.SimpleNamespace(protocol_version=4, listener=object(),
            acceptor=types.SimpleNamespace(is_alive=lambda: not self.disabled),
            stop=threading.Event(), workers={object()})
        self.sessions = Sessions("G" * 43, "xr-client", (), protocol_version=4, clock=lambda: 1)
        self.sessions.current = Enrollment("a" * 32, 1, 1, protocol_version=4)
        self.owner = types.SimpleNamespace(closed=False, subscription=object(), server=self.server,
            host=types.SimpleNamespace(service=self.service, stage=self.stage), sessions=self.sessions,
            journal=types.SimpleNamespace(status=lambda: dict(self.journal_state)))
        self.ownership = self.audit.XrAuditOwnerStatus(True, "active", self.owner)
        self.media = dict(profile_owned=True, anchor_owned=True, stopping=False, failed=False, setting_count=17, calibrations=1)
        self.diagnostic = dict(phase="anchor", failure_phase=None, failure_reason=None, scene_admitted=True, cleanup_failed=False)
        self.active = True
        self.playing = False
        self.open_result = (True, "")
        self.close_result = (True, "")
        self.open_state = "OPENED"
        self.close_removes_stage = True
        self.release_enabled = True
        self.on_update = None
        self.on_shutdown = None
        self.unsubscribed = False
        self.kit_thread = threading.get_ident()

        fixture = self
        class Manager:
            def get_enabled_extension_id(self, name):
                fixture.assert_kit_thread()
                return fixture.enabled if name == native.PARTICIPANT_NAME else fixture.renderer
            def get_extension_dict(self, enabled):
                fixture.assert_kit_thread()
                return fixture.metadata
            def get_extension_path(self, enabled):
                fixture.assert_kit_thread()
                return str(fixture.participant_path if enabled == fixture.enabled else fixture.renderer_path)
            def set_extension_enabled_immediate(self, enabled, value):
                fixture.assert_kit_thread()
                if enabled != native.PARTICIPANT_ID or value is not False:
                    raise AssertionError("Only exact owned original extension disable allowed")
                fixture.events.append("disable")
                fixture.enabled = ""
                fixture.disabled = True
                if fixture.media is not None:
                    fixture.media["stopping"] = True
        class Context:
            def get_stage_id(self):
                fixture.assert_kit_thread()
                return 1
            def get_stage(self):
                fixture.assert_kit_thread()
                return fixture.stage
            def get_stage_state(self):
                fixture.assert_kit_thread()
                return fixture.open_state
            async def open_stage_async(self, path):
                fixture.assert_kit_thread()
                if Path(path) != native.approved_scene(ROOT):
                    raise AssertionError("Only approved scene")
                fixture.events.append("open")
                return fixture.open_result
            async def close_stage_async(self):
                fixture.assert_kit_thread()
                if fixture.media is not None or fixture.active or fixture.ownership.busy:
                    raise AssertionError("Close before original release")
                fixture.events.append("close")
                if fixture.close_result[0] is True and fixture.close_removes_stage:
                    fixture.stage = None
                return fixture.close_result
        class Subscription:
            def unsubscribe(self):
                fixture.unsubscribed = True
        class Stream:
            def create_subscription_to_pop(self, callback, *, name):
                if name != "llmpda.xr.demo.bootstrap":
                    raise AssertionError("Unexpected subscription")
                fixture.on_shutdown = callback
                return Subscription()
        class App:
            def get_extension_manager(self):
                fixture.assert_kit_thread()
                return fixture.manager
            def get_shutdown_event_stream(self):
                return Stream()
            async def next_update_async(self):
                fixture.assert_kit_thread()
                fixture.ticks += 1
                if fixture.on_update:
                    fixture.on_update()
                if fixture.disabled and fixture.release_enabled and fixture.media is not None:
                    fixture.release()
                await asyncio.sleep(0)
            def post_quit(self, code):
                fixture.assert_kit_thread()
                if fixture.stage is not None or code != 0:
                    raise AssertionError("Quit with live stage")
                fixture.events.append("quit")
                if fixture.on_shutdown:
                    fixture.on_shutdown(None)
        self.manager, self.context, self.app = Manager(), Context(), App()
        async def rendered():
            await asyncio.sleep(0)
        self.viewport = types.SimpleNamespace(usd_context=self.context, usd_context_name='',
            id='fixture-viewport', frame_info={'viewport_handle': 0})
        self.bindings = types.SimpleNamespace(service=lambda: (self.service, self.owner.host.stage),
            ownership=lambda: self.ownership, media=lambda: self.media, diagnostic=lambda: self.diagnostic,
            failure_details=lambda: None, render_completion=rendered, render_viewport=lambda: self.viewport,
            native_active=lambda: self.active, playing=lambda: self.playing, opened="OPENED")

    def assert_kit_thread(self):
        if threading.get_ident() != self.kit_thread:
            raise AssertionError("Kit object crossed socket worker boundary")

    def release(self):
        self.events.append("release")
        self.media = self.diagnostic = None
        self.active = False
        self.owner.closed = True
        self.owner.subscription = None
        self.server.workers.clear()
        self.server.listener = self.server.acceptor = None
        self.journal_state.update(writer_alive=False, pending_tickets=0)
        self.ownership = self.audit.XrAuditOwnerStatus(False, "free")

    def stop_owner(self, **kwargs):
        owner = native.OwnedStop(ROOT, self.app, self.context, self.bindings, **kwargs)
        owner.stage = self.stage
        return owner


class BootstrapContracts(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        sys.path.insert(0, str(ROOT / "app_exts/llmpda.xr.gateway"))
        self.f = NativeContractFixture()

    async def observe(self, **kwargs):
        with patch.object(native, "listener_probe", return_value=True):
            return await native.observations(ROOT, "a" * 32, app=self.f.app, context=self.f.context,
                owned_stage=self.f.stage, bindings=self.f.bindings, **kwargs)

    def original_render_fixture(self):
        import importlib.util
        spec = importlib.util.spec_from_file_location("repair1_original_media", ROOT / "app_exts/llmpda.xr.participant/llmpda_xr_participant/media.py")
        module = importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
        frame = asyncio.Future(); calls = []
        context = self.f.context
        viewport = types.SimpleNamespace(usd_context=context, usd_context_name="", id='viewport-12', frame_info={"viewport_handle": 24})
        async def next_frame(target, *, n_frames):
            self.assertIs(target, viewport); self.assertEqual(n_frames, 2)
            calls.append("targeted_new_frame"); await frame
        context.next_frame_async = next_frame
        utility = types.ModuleType("omni.kit.viewport.utility")
        utility.get_active_viewport = lambda *, usd_context_name: viewport
        self.f.bindings.render_completion = module.render_completion
        self.f.bindings.render_viewport = lambda: utility.get_active_viewport(usd_context_name='')
        return frame, viewport, calls, utility

    def render_gate(self, *, deadline=20, clock=lambda: 1, samples=None):
        return native.RenderReadiness(self.f.bindings, deadline, clock=clock, root=ROOT,
            context=self.f.context, owned_stage=self.f.stage,
            diagnostic=lambda phase, facts: samples.append((phase, facts)) if samples is not None else None)

    async def test_native_readiness_waits_original_render_completion(self):
        frame, viewport, calls, utility = self.original_render_fixture()
        gate = self.render_gate()
        with patch.dict(sys.modules, {"omni.kit.viewport.utility": utility}):
            facts = await self.observe(); gate.update(facts)
            self.assertFalse(facts["media_ready"])
            await asyncio.sleep(0); self.assertEqual(calls, ["targeted_new_frame"])
            facts = await self.observe(); gate.update(facts); self.assertFalse(facts["media_ready"])
            frame.set_result(None); await asyncio.sleep(0)
            facts = await self.observe(); gate.update(facts); self.assertTrue(facts["media_ready"])
            self.assertEqual(calls, ["targeted_new_frame"])
            await gate.close()

    async def test_render_wait_timeout_or_target_change_blocks_ready(self):
        gate = self.render_gate(deadline=1, clock=lambda: 2)
        with self.assertRaises(native.BootstrapError): gate.update(await self.observe())
        frame, viewport, calls, utility = self.original_render_fixture()
        gate = self.render_gate()
        with patch.dict(sys.modules, {"omni.kit.viewport.utility": utility}):
            gate.update(await self.observe()); await asyncio.sleep(0)
            viewport.id = 'viewport-13'; frame.set_result(None); await asyncio.sleep(0)
            with self.assertRaises(native.BootstrapError) as error: gate.update(await self.observe())
            self.assertEqual(error.exception.code, "render_target_failed"); await gate.close()

    async def test_stop_cancels_only_wrapper_render_wait(self):
        frame, viewport, calls, utility = self.original_render_fixture()
        gate = self.render_gate()
        foreign = asyncio.create_task(asyncio.sleep(100))
        try:
            with patch.dict(sys.modules, {"omni.kit.viewport.utility": utility}):
                gate.update(await self.observe()); await asyncio.sleep(0); await gate.close()
                self.assertTrue(gate.task.cancelled()); self.assertFalse(foreign.cancelled())
        finally:
            foreign.cancel()
            try: await foreign
            except asyncio.CancelledError: pass

    async def test_render_initial_missing_target_waits_without_starting_task(self):
        for field in ('viewport', 'context', 'id', 'handle'):
            with self.subTest(field=field):
                frame, viewport, calls, utility = self.original_render_fixture()
                if field == 'viewport': utility.get_active_viewport = lambda **kwargs: None
                elif field == 'context': viewport.usd_context = None
                elif field == 'id': viewport.id = None
                else: viewport.frame_info = {}
                samples = []; gate = self.render_gate(samples=samples)
                with patch.dict(sys.modules, {'omni.kit.viewport.utility': utility}):
                    for _ in range(3):
                        facts = await self.observe(); gate.update(facts)
                        self.assertFalse(facts['media_ready']); self.assertIsNone(gate.task)
                    self.assertEqual(calls, [])
                    self.assertEqual(samples[-1][0], 'render_waiting_initial_target')
                    utility.get_active_viewport = lambda **kwargs: viewport
                    viewport.usd_context = self.f.context; viewport.id = 'viewport-12'
                    viewport.frame_info = {'viewport_handle': 24}
                    gate.update(await self.observe()); await asyncio.sleep(0)
                    frame.set_result(None); await asyncio.sleep(0)
                    facts = await self.observe(); gate.update(facts)
                    self.assertTrue(facts['media_ready']); self.assertEqual(len(calls), 1)
                    await gate.close()

    async def test_render_initial_handle_zero_is_valid(self):
        frame, viewport, calls, utility = self.original_render_fixture()
        viewport.frame_info = {'viewport_handle': 0}; gate = self.render_gate()
        with patch.dict(sys.modules, {'omni.kit.viewport.utility': utility}):
            gate.update(await self.observe()); await asyncio.sleep(0)
            self.assertEqual(calls, ['targeted_new_frame'])
            frame.set_result(None); await asyncio.sleep(0)
            facts = await self.observe(); gate.update(facts); self.assertTrue(facts['media_ready'])
            await gate.close()

    async def test_render_initial_target_becomes_available_starts_once(self):
        frame, viewport, calls, utility = self.original_render_fixture()
        viewport.frame_info = {}; samples = []; gate = self.render_gate(samples=samples)
        with patch.dict(sys.modules, {'omni.kit.viewport.utility': utility}):
            gate.update(await self.observe()); await asyncio.sleep(0)
            self.assertIsNone(gate.task); self.assertEqual(calls, [])
            viewport.frame_info = {'viewport_handle': 24}
            gate.update(await self.observe()); task = gate.task; await asyncio.sleep(0)
            for _ in range(3):
                facts = await self.observe(); gate.update(facts)
                self.assertFalse(facts['media_ready']); self.assertIs(gate.task, task)
            frame.set_result(None); await asyncio.sleep(0)
            facts = await self.observe(); gate.update(facts); self.assertTrue(facts['media_ready'])
            self.assertEqual(calls, ['targeted_new_frame'])
            self.assertEqual([p for p, _ in samples], ['render_waiting_initial_target', 'render_task_started', 'render_complete'])
            await gate.close()

    async def test_render_initial_target_timeout_remains_not_ready(self):
        frame, viewport, calls, utility = self.original_render_fixture()
        viewport.frame_info = {}; now = [1]; samples = []
        gate = self.render_gate(clock=lambda: now[0], deadline=2, samples=samples)
        gate.update(await self.observe()); now[0] = 2
        facts = await self.observe()
        with self.assertRaises(native.BootstrapError) as error: gate.update(facts)
        self.assertEqual(error.exception.code, 'render_timeout'); self.assertFalse(facts['media_ready'])
        self.assertIsNone(gate.task); self.assertEqual(calls, [])
        viewport.frame_info = {'viewport_handle': 24}
        with self.assertRaises(native.BootstrapError): gate.update(await self.observe())
        self.assertEqual(samples[-1][0], 'render_timeout'); await gate.close()

    async def test_render_foreign_context_or_stage_is_terminal(self):
        for field in ('name', 'context', 'stage', 'path'):
            with self.subTest(field=field):
                frame, viewport, calls, utility = self.original_render_fixture()
                if field == 'name': viewport.usd_context_name = 'foreign'
                elif field == 'context': viewport.usd_context = types.SimpleNamespace()
                old_stage = self.f.stage
                gate = self.render_gate()
                if field == 'stage': self.f.stage = types.SimpleNamespace(GetRootLayer=old_stage.GetRootLayer)
                elif field == 'path': self.f.stage.GetRootLayer = lambda: types.SimpleNamespace(realPath=str(ROOT / 'foreign.usda'))
                try:
                    with self.assertRaises(native.BootstrapError) as error: gate.update(await self.observe()) if field not in ('stage', 'path') else gate.update({'media_ready': True})
                    self.assertEqual(error.exception.code, 'render_foreign_target')
                    self.assertIsNone(gate.task); self.assertEqual(calls, [])
                finally:
                    self.f = NativeContractFixture()
                    await gate.close()

    async def test_render_target_change_after_admission_is_terminal_without_retry(self):
        for point in ('entry', 'after_frames'):
            frame, viewport, calls, utility = self.original_render_fixture(); gate = self.render_gate()
            with patch.dict(sys.modules, {'omni.kit.viewport.utility': utility}):
                gate.update(await self.observe()); task = gate.task
                if point == 'entry': viewport.frame_info = {'viewport_handle': 25}
                await asyncio.sleep(0)
                if point == 'after_frames':
                    viewport.frame_info = {}; frame.set_result(None); await asyncio.sleep(0)
                for _ in range(2):
                    with self.assertRaises(native.BootstrapError): gate.update(await self.observe())
                    self.assertIs(gate.task, task)
                self.assertEqual(len(calls), int(point == 'after_frames')); await gate.close()

    async def test_render_coroutine_failure_records_finite_target_diagnostic(self):
        frame, viewport, calls, utility = self.original_render_fixture()
        viewport.id = 'SECRET_VIEWPORT'; viewport.frame_info = {'viewport_handle': 730197}
        samples = []; gate = self.render_gate(samples=samples)
        with patch.dict(sys.modules, {'omni.kit.viewport.utility': utility}):
            gate.update(await self.observe()); await asyncio.sleep(0)
            frame.set_exception(ValueError('SECRET_NATIVE_ERROR')); await asyncio.sleep(0)
            with self.assertRaises(native.BootstrapError): gate.update(await self.observe())
            phase, sample = samples[-1]
            self.assertEqual(phase, 'render_task_failed'); self.assertEqual(sample['exception'], 'ValueError')
            self.assertEqual(sample['attempt'], 1)
            self.assertTrue(sample['before']['handle_present']); self.assertTrue(sample['after']['retained_equal'])
            text = json.dumps(samples)
            for secret in ('SECRET_VIEWPORT', '730197', 'SECRET_NATIVE_ERROR', str(ROOT)):
                self.assertNotIn(secret, text)
            await gate.close()

    async def test_render_stop_during_initial_wait_creates_no_task(self):
        frame, viewport, calls, utility = self.original_render_fixture()
        viewport.frame_info = {}; gate = self.render_gate()
        gate.update(await self.observe()); await gate.close()
        self.assertIsNone(gate.task); self.assertEqual(calls, []); self.assertFalse(gate.ready)

    async def test_render_getter_malformed_and_unexpected_return_are_terminal(self):
        for value in (True, 'handle', -1):
            frame, viewport, calls, utility = self.original_render_fixture()
            viewport.frame_info = {'viewport_handle': value}; gate = self.render_gate()
            with self.assertRaises(native.BootstrapError): gate.update(await self.observe())
            self.assertIsNone(gate.task); self.assertEqual(calls, [])
        samples = []; gate = self.render_gate(samples=samples)
        self.f.bindings.render_viewport = lambda: (_ for _ in ()).throw(KeyError('SECRET_GETTER'))
        with self.assertRaises(native.BootstrapError) as error: gate.update(await self.observe())
        self.assertEqual(error.exception.code, 'render_target_getter')
        self.assertEqual(samples[-1][1]['exception'], 'Other'); self.assertNotIn('SECRET_GETTER', json.dumps(samples))
        frame, viewport, calls, utility = self.original_render_fixture()
        original = self.f.bindings.render_completion
        async def unexpected():
            await original()
            return True
        self.f.bindings.render_completion = unexpected; gate = self.render_gate()
        with patch.dict(sys.modules, {'omni.kit.viewport.utility': utility}):
            gate.update(await self.observe()); await asyncio.sleep(0)
            frame.set_result(None); await asyncio.sleep(0)
            with self.assertRaises(native.BootstrapError): gate.update(await self.observe())
            self.assertEqual(len(calls), 1); await gate.close()

    async def test_render_failure_probe_preserves_original_class_and_consumes_task(self):
        frame, viewport, calls, utility = self.original_render_fixture()
        samples = []; gate = self.render_gate(samples=samples)
        loop = asyncio.get_running_loop(); unhandled = []
        old_handler = loop.get_exception_handler()
        loop.set_exception_handler(lambda loop, context: unhandled.append(context))
        try:
            with patch.dict(sys.modules, {'omni.kit.viewport.utility': utility}):
                gate.update(await self.observe()); await asyncio.sleep(0)
                self.f.bindings.render_viewport = lambda: (_ for _ in ()).throw(KeyError('SECRET_AFTER_GETTER'))
                frame.set_exception(ValueError('SECRET_ORIGINAL')); await asyncio.sleep(0)
                with self.assertRaises(native.BootstrapError): gate.update(await self.observe())
                self.assertEqual(samples[-1][1]['exception'], 'ValueError')
                self.assertEqual(samples[-1][0], 'render_task_failed')
                self.assertNotIn('SECRET', json.dumps(samples))
                await gate.close(); self.assertEqual(unhandled, [])
        finally:
            await gate.close(); loop.set_exception_handler(old_handler)

    async def test_drain_failure_records_bounded_original_public_facts(self):
        samples = []
        stop = self.f.stop_owner(diagnostic=lambda phase, facts: samples.append((phase, facts)))
        self.f.diagnostic.update(failure_phase="stopping", failure_reason="cleanup_operation", cleanup_failed=True)
        self.f.bindings.failure_details = lambda: dict(cleanup_phase="render_barrier", cleanup_error_name="TimeoutError", secret="DO_NOT_LOG")
        with self.assertRaises(native.BootstrapError) as error: await stop.stop()
        self.assertEqual(error.exception.code, "media_failure")
        self.assertEqual(samples[-1][0], "media_failure")
        self.assertEqual(samples[-1][1]["diagnostic"]["failure_reason"], "cleanup_operation")
        self.assertEqual(samples[-1][1]["failure_details"]["cleanup_phase"], "render_barrier")
        self.assertNotIn("DO_NOT_LOG", json.dumps(samples))
        self.assertNotIn("quit", self.f.events)

    async def test_bootstrap_accepts_native_item_indexed_renderer_metadata(self):
        facts = await self.observe()
        self.assertTrue(all(facts[k] for k in ("stage_ready", "service_ready", "gateway_ready", "media_ready", "connected")))
        self.assertFalse(facts["failed"])
        self.assertEqual(facts["service_state"], "EMPTY")

    async def test_bootstrap_renderer_failure_survives_healthy_media_and_later_good_pin(self):
        self.f.metadata = NativeItemContract("wrong renderer")
        facts = await self.observe()
        self.assertTrue(facts["failed"])
        self.assertFalse(facts["media_ready"])
        self.f.metadata = NativeItemContract(native.RENDERER_ID)
        recovered = await self.observe(prior_failed=facts["failed"])
        self.assertTrue(recovered["failed"])
        self.assertFalse(recovered["media_ready"])

    async def test_bootstrap_renderer_wrong_path_and_absent_item_fail_closed(self):
        for metadata, path in ((None, ROOT / native.RENDERER_PATH),
                               (NativeItemContract(native.RENDERER_ID), ROOT / "foreign")):
            self.f.metadata, self.f.renderer_path = metadata, path
            facts = await self.observe()
            self.assertTrue(facts["failed"])
            self.assertFalse(facts["media_ready"])
        self.f.renderer = ""
        facts = await self.observe()
        self.assertFalse(facts["failed"])
        self.assertFalse(facts["media_ready"])

    async def test_bootstrap_async_open_failure_tuple_blocks_admission(self):
        for result in ((False, "synthetic private error"), True, [True, ""], (1, ""), (True,), (True, None)):
            self.f.open_result = result
            with self.assertRaises(native.BootstrapError):
                await native.open_owned_stage(ROOT, self.f.context, "OPENED")
        self.f.open_result = (True, "")
        self.assertIs(await native.open_owned_stage(ROOT, self.f.context, "OPENED"), self.f.stage)
        self.f.open_state = "OPENING"
        with self.assertRaises(native.BootstrapError):
            await native.open_owned_stage(ROOT, self.f.context, "OPENED")
        self.f.open_state = "OPENED"
        self.f.stage = types.SimpleNamespace(GetRootLayer=lambda: types.SimpleNamespace(realPath=str(ROOT / "foreign.usda")))
        with self.assertRaises(native.BootstrapError):
            await native.open_owned_stage(ROOT, self.f.context, "OPENED")

    async def test_bootstrap_readiness_owner_dataclass_contracts(self):
        for variant in ("quarantine", "closed", "wrong_service", "wrong_stage", "version", "server", "playing", "inactive", "diagnostic", "scene"):
            with self.subTest(variant=variant):
                self.f = NativeContractFixture()
                if variant == "quarantine": self.f.ownership = self.f.audit.XrAuditOwnerStatus(True, "quarantined", self.f.owner)
                elif variant == "closed": self.f.state = dataclasses.replace(self.f.state, closed=True)
                elif variant == "wrong_service": self.f.owner.host.service = object()
                elif variant == "wrong_stage": self.f.owner.host.stage = object()
                elif variant == "version": self.f.sessions.protocol_version = 3
                elif variant == "server": self.f.server.stop.set()
                elif variant == "playing": self.f.playing = True
                elif variant == "inactive": self.f.active = False
                elif variant == "diagnostic": self.f.diagnostic["cleanup_failed"] = True
                elif variant == "scene": self.f.diagnostic["scene_admitted"] = False
                self.assertFalse((await self.observe())["media_ready"])
        self.f = NativeContractFixture()
        self.f.sessions.current.born = -1000
        self.assertFalse((await self.observe())["connected"])

    async def test_bootstrap_bad_diagnostics_are_monotonic_and_absent_getter_not_ready(self):
        for key in ("failure_phase", "failure_reason", "cleanup_failed"):
            self.f = NativeContractFixture()
            self.f.diagnostic[key] = True if key == "cleanup_failed" else "cleanup_operation"
            self.assertTrue((await self.observe())["failed"])
        self.f.media = None
        self.assertFalse((await self.observe())["media_ready"])

    async def test_bootstrap_stop_orders_original_disable_release_close_quit(self):
        stop = self.f.stop_owner()
        await stop.stop()
        self.assertEqual(self.f.events, ["disable", "release", "close", "quit"])
        self.assertTrue(stop.media_seen)
        self.assertIs(stop.gateway, self.f.owner)

    async def test_bootstrap_stop_refuses_foreign_stage_and_wrong_extension_source(self):
        stop = self.f.stop_owner()
        self.f.stage = object()
        with self.assertRaises(native.BootstrapError): await stop.stop()
        self.assertEqual(self.f.events, [])
        self.f = NativeContractFixture()
        self.f.participant_path = ROOT / "foreign"
        with self.assertRaises(native.BootstrapError): await self.f.stop_owner().stop()
        self.assertEqual(self.f.events, [])

    async def test_bootstrap_stop_false_close_and_live_stage_never_quit(self):
        for result, removes in (((False, "private error"), True), ((True, ""), False)):
            self.f = NativeContractFixture()
            self.f.close_result, self.f.close_removes_stage = result, removes
            with self.assertRaises(native.BootstrapError): await self.f.stop_owner().stop()
            self.assertNotIn("quit", self.f.events)
            self.assertIsNotNone(self.f.stage)

    async def test_bootstrap_shared_cleanup_deadline_bounds_callbacks_after_close(self):
        clock = [0]
        stop = self.f.stop_owner(timeout=43, clock=lambda: clock[0])
        original_close = self.f.context.close_stage_async
        async def close():
            result = await original_close()
            clock[0] = 42
            return result
        self.f.context.close_stage_async = close
        def update():
            if "close" in self.f.events:
                clock[0] += 2
        self.f.on_update = update
        with self.assertRaises(native.BootstrapError): await stop.stop()
        self.assertEqual(self.f.events, ["disable", "release", "close"])
        self.assertNotIn("quit", self.f.events)

    async def test_bootstrap_stop_ambiguous_media_getter_requires_independent_drain(self):
        stop = self.f.stop_owner()
        stop.capture()
        self.f.enabled = ""
        self.f.release()
        self.assertTrue(stop.drained(self.f.manager))
        for condition in ("native", "writer", "pending", "worker", "subscription", "quarantine"):
            self.f = NativeContractFixture()
            stop = self.f.stop_owner(); stop.capture()
            self.f.enabled = ""; self.f.release()
            if condition == "native": self.f.active = True
            elif condition == "writer": self.f.journal_state["writer_alive"] = True
            elif condition == "pending": self.f.journal_state["pending_tickets"] = 1
            elif condition == "worker": self.f.server.workers.add(object())
            elif condition == "subscription": self.f.owner.subscription = object()
            elif condition == "quarantine": self.f.ownership = self.f.audit.XrAuditOwnerStatus(True, "quarantined", self.f.owner)
            if condition == "quarantine":
                with self.assertRaises(native.BootstrapError): stop.drained(self.f.manager)
            else: self.assertFalse(stop.drained(self.f.manager))

    async def test_bootstrap_missing_initial_media_observation_and_timeout_retain_stage(self):
        self.f.media = self.f.diagnostic = None
        with self.assertRaises(native.BootstrapError): await self.f.stop_owner().stop()
        self.assertEqual(self.f.events, [])
        self.f = NativeContractFixture(); self.f.release_enabled = False
        clock = [0]
        def advancing_clock():
            clock[0] += 100
            return clock[0]
        with self.assertRaises(native.BootstrapError): await self.f.stop_owner(clock=advancing_clock).stop()
        self.assertEqual(self.f.events, ["disable"])
        self.assertIsNotNone(self.f.stage)

    async def test_bootstrap_listener_probe_is_pure_worker_without_native_objects(self):
        threads = []
        def connect(address, *, timeout):
            threads.append(threading.get_ident())
            self.assertEqual(address, ("127.0.0.1", 49100)); self.assertEqual(timeout, .05)
            return types.SimpleNamespace()  # explicitly provide context manager below
        class Socket:
            def __enter__(self): return self
            def __exit__(self, *args): pass
        def worker(address, *, timeout):
            connect(address, timeout=timeout)
            return Socket()
        with patch.object(native.socket, "create_connection", side_effect=worker):
            facts = await native.observations(ROOT, "a" * 32, app=self.f.app, context=self.f.context,
                                             owned_stage=self.f.stage, bindings=self.f.bindings)
        self.assertTrue(facts["media_ready"])
        self.assertEqual(len(threads), 1)
        self.assertNotEqual(threads[0], threading.get_ident())

    async def run_with_marker(self, *, validation_error=False, cancel=False):
        with tempfile.TemporaryDirectory(dir=ROOT / "build") as directory:
            run = Path(directory); run_id = "b" * 32
            runtime.write_exclusive(run / "stop.json", {"run_id": run_id, "pid": os.getpid()})
            if validation_error:
                self.f.stage = None; self.f.owner.host.stage = None
                self.f.media = self.f.diagnostic = None; self.f.active = False
                self.f.ownership = self.f.audit.XrAuditOwnerStatus(False, "free")
                self.f.owner = None
            def validate():
                if validation_error: raise RuntimeError("SECRET_GRANT_NOT_FOR_RECEIPT")
            if cancel:
                self.f.on_update = lambda: self.f.on_shutdown(None)
            await native.run_session(ROOT, run, run_id, app=self.f.app, context=self.f.context,
                                     bindings=self.f.bindings, validate=validate)
            contents = "".join(p.read_text() for p in run.iterdir())
            self.assertNotIn("SECRET_GRANT", contents)
            if validation_error:
                self.assertEqual(json.loads((run / "bootstrap-diagnostic.json").read_text())["phase"], "runtime_identity")
            self.assertTrue(self.f.unsubscribed)

    async def test_bootstrap_normal_marker_uses_shared_stop_and_unsubscribes(self):
        await self.run_with_marker()
        self.assertEqual(self.f.events, ["open", "disable", "release", "close", "quit"])

    async def test_bootstrap_failure_stop_uses_same_owned_discard_without_raw_error(self):
        await self.run_with_marker(validation_error=True)
        self.assertEqual(self.f.events, ["disable", "quit"])

    async def test_bootstrap_cancel_completes_owned_teardown_before_unsubscribe(self):
        await self.run_with_marker(cancel=True)
        self.assertEqual(self.f.events, ["open", "disable", "release", "close", "quit"])

    async def test_bootstrap_failed_stop_receipt_is_finite_and_retains_stage(self):
        with tempfile.TemporaryDirectory(dir=ROOT / "build") as directory:
            run = Path(directory); run_id = "c" * 32
            runtime.write_exclusive(run / "stop.json", {"run_id": run_id, "pid": os.getpid()})
            self.f.close_result = (False, "SECRET_ERROR_NOT_FOR_RECEIPT")
            await native.run_session(ROOT, run, run_id, app=self.f.app, context=self.f.context,
                                     bindings=self.f.bindings, validate=lambda: None)
            self.assertNotIn("quit", self.f.events)
            self.assertIsNotNone(self.f.stage)
            self.assertTrue(self.f.unsubscribed)
            diagnostic = json.loads((run / "bootstrap-diagnostic.json").read_text())
            self.assertEqual(diagnostic["phase"], "stage_close")
            self.assertNotIn("SECRET_ERROR", json.dumps(diagnostic))
            self.assertTrue(runtime.read_status(run / "status.json", run_id, os.getpid())["failed"])


if __name__ == "__main__": unittest.main()
