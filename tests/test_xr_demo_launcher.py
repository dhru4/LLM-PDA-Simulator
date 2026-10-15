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


class RestartSnapshotTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.run = Path(self.temp.name)

    @unittest.skipUnless(os.name == 'nt', 'Windows paired I/O contract')
    def test_windows_paired_status_reader_and_original_publisher_replace_held_snapshot(self):
        facts = native.empty_facts('a' * 32); native.publish(self.run, facts)
        path = self.run / 'status.json'
        with runtime.open_live_snapshot(path) as held:
            self.assertFalse(os.get_inheritable(held.fileno()))
            for index in range(12):
                current = dict(facts, observed_at=facts['observed_at'] + index / 100)
                native.publish(self.run, current)
                self.assertEqual(runtime.read_live_json(path), current)
            self.assertEqual(json.loads(held.read()), facts)
        self.assertTrue(held.closed)

    @unittest.skipUnless(os.name == 'nt', 'Windows ordinary-reader negative')
    def test_windows_ordinary_reader_blocks_replacefile_without_fallback(self):
        facts = native.empty_facts('a' * 32); native.publish(self.run, facts)
        path = self.run / 'status.json'
        for producer in ('native', 'runtime'):
            with self.subTest(producer=producer), path.open('rb') as held, patch.object(Path, 'replace', side_effect=AssertionError('fallback')):
                with self.assertRaises(OSError):
                    if producer == 'native': native.publish(self.run, dict(facts, failed=True))
                    else:
                        temporary = self.run / 'gui.tmp'; temporary.write_text('{"new":true}')
                        runtime.replace_snapshot(temporary, path)
                self.assertEqual(json.loads(held.read()), facts)
            self.assertEqual(runtime.read_live_json(path), facts)

    @unittest.skipUnless(os.name == 'nt', 'Windows no-overwrite and terminal contract')
    def test_snapshot_first_publish_is_no_overwrite_and_replacement_failure_is_terminal(self):
        for index, helper in enumerate((native.replace_snapshot, runtime.replace_snapshot)):
            source, target = self.run / f'{index}.tmp', self.run / f'{index}.json'
            source.write_text('{"first":true}'); helper(source, target)
            self.assertEqual(json.loads(target.read_text()), {'first': True})
            source.write_text('{"next":true}')
            kernel = types.SimpleNamespace(ReplaceFileW=Mock(return_value=0))
            with patch.object(runtime.ctypes, 'WinDLL', return_value=kernel), patch.object(runtime.ctypes, 'get_last_error', return_value=5), patch.object(Path, 'replace', side_effect=AssertionError('fallback')):
                with self.assertRaises(OSError): helper(source, target)
            kernel.ReplaceFileW.assert_called_once_with(str(target), str(source), None, 0, None, None)
            self.assertTrue(source.exists()); self.assertEqual(json.loads(target.read_text()), {'first': True})
            target.unlink(); rename = Path.rename
            def race(path, destination):
                destination.write_text('{"other":true}')
                return rename(path, destination)
            with patch.object(Path, 'rename', race):
                with self.assertRaises(FileExistsError): helper(source, target)
            self.assertEqual(json.loads(target.read_text()), {'other': True})

    def test_status_reader_closes_handle_and_preserves_strict_validation(self):
        facts = native.empty_facts('a' * 32); facts['observed_at'] = 1000
        native.publish(self.run, facts); path = self.run / 'status.json'
        opened = []; original = runtime.open_live_snapshot
        @contextlib.contextmanager
        def tracked(value, **kwargs):
            with original(value, **kwargs) as stream:
                opened.append(stream); yield stream
        with patch.object(runtime, 'open_live_snapshot', tracked):
            self.assertEqual(runtime.read_status(path, 'a' * 32, os.getpid(), now=lambda: 1005), facts)
            for changes in ({'observed_at': 994.99}, {'observed_at': 1000.01}, {'pid': True}, {'run_id': 'b' * 32}, {'failed': 1}):
                path.write_text(json.dumps(dict(facts, **changes)))
                self.assertIsNone(runtime.read_status(path, 'a' * 32, os.getpid(), now=lambda: 1000))
            for raw in ('{"x":1,"x":2}', '{broken', ' ' * (1024 * 1024 + 1)):
                path.write_text(raw)
                with self.assertRaises(Exception): runtime.read_live_json(path)
        self.assertTrue(opened); self.assertTrue(all(stream.closed for stream in opened))

    @unittest.skipUnless(os.name == 'nt', 'Windows actual GUI receipt producer')
    def test_gui_receipt_writer_supports_live_shared_reader(self):
        sys.path.insert(0, str(ROOT / 'tools')); import xr_demo_launcher as gui
        window = gui.DemoWindow.__new__(gui.DemoWindow)
        window.diagnostic_output = self.run / 'gui.json'; window.history = []; window.generation = 3
        window.record('checking', {})
        with runtime.open_live_snapshot(window.diagnostic_output) as held:
            window.record('stopping', {'reason': 'operator_stop', 'proof': 'SECRET'})
            self.assertEqual(len(json.loads(held.read())['events']), 1)
            current = runtime.read_live_json(window.diagnostic_output)
            self.assertEqual(current['events'][-1]['facts'], {'reason': 'operator_stop'})
            self.assertEqual(current['events'][-1]['generation'], 3)
        window.record('stopping', {'reason': {'secret': 'SECRET'}}, generation=True)
        final = runtime.read_live_json(window.diagnostic_output)
        self.assertNotIn('generation', final['events'][-1]); self.assertNotIn('SECRET', json.dumps(final))

    def test_failure_diagnostic_is_persisted_before_failed_status_publish(self):
        def failed_publish(run, facts):
            diagnostic = json.loads((run / 'bootstrap-diagnostic.json').read_text())
            self.assertTrue(diagnostic['failed']); self.assertEqual(diagnostic['phase'], 'render_timeout')
            raise PermissionError('SECRET_IO')
        with patch.object(native, 'publish', side_effect=failed_publish):
            for code in ('render_timeout', 'cleanup'):
                with self.assertRaises(PermissionError): native.report_failure(self.run, 'a' * 32, code)
        self.assertNotIn('SECRET_IO', (self.run / 'bootstrap-diagnostic.json').read_text())
        with patch.object(Path, 'write_text', side_effect=PermissionError()), patch.object(native, 'publish') as publish:
            with self.assertRaises(PermissionError): native.report_failure(self.run, 'a' * 32, 'cleanup')
            publish.assert_not_called()


class GuiRestartTests(unittest.TestCase):
    class Value:
        def __init__(self): self.value = ''
        def set(self, value): self.value = value
        def config(self, **value): self.value = value['state']
    class Root:
        def __init__(self): self.callbacks = {}; self.cancelled = []; self.next = 0; self.destroyed = False
        def after(self, delay, callback):
            self.next += 1; self.callbacks[self.next] = (delay, callback); return self.next
        def after_cancel(self, key): self.cancelled.append(key); self.callbacks.pop(key, None)
        def destroy(self): self.destroyed = True
    class Worker:
        def __init__(self, **kwargs): self.live = False
        def start(self): self.live = True
        def is_alive(self): return self.live

    def setUp(self):
        import queue
        sys.path.insert(0, str(ROOT / 'tools')); import xr_demo_launcher as gui
        self.gui = gui
        self.factory = patch.object(gui, 'DemoController', side_effect=runtime.DemoController).start()
        self.addCleanup(patch.stopall)
        patch.object(gui.threading, 'Thread', self.Worker).start()
        window = gui.DemoWindow.__new__(gui.DemoWindow)
        window.root = self.Root(); window.profile = Path('unused.json'); window.events = queue.Queue(maxsize=256)
        window.controller = window.worker = None; window.closing = False; window.expiry = None
        window.qa_stop_after = None; window.qa_timer = None; window.generation = 0; window.terminal_pending = False
        for name in ('status', 'url', 'proof', 'note', 'countdown', 'start_button', 'stop_button', 'choose_button', 'reveal_button'):
            setattr(window, name, self.Value())
        window.record = lambda *args: None
        self.w = window

    def finish(self, *, state='stopped', lease=None):
        self.w.controller.lease = lease
        self.w.controller.emit(state)
        self.w.worker.live = False; self.w.poll()

    def test_gui_three_same_window_cycles_create_fresh_controller(self):
        owners = []
        for generation in range(1, 4):
            self.w.start(); owners.append(self.w.controller)
            self.assertEqual(self.w.generation, generation); self.assertFalse(self.w.controller.cancel.is_set())
            self.w.controller.emit('waiting', url='https://example.test/participant/enroll', expires_at=1000, desktop_only=False)
            self.w.poll(); self.w.stop(); self.assertTrue(self.w.controller.cancel.is_set())
            self.finish(); self.assertEqual(self.w.start_button.value, 'normal')
        self.assertEqual(len(set(map(id, owners))), 3); self.assertEqual(self.factory.call_count, 3)

    def test_gui_terminal_event_keeps_start_disabled_until_exact_worker_exits(self):
        self.w.start(); owner, worker = self.w.controller, self.w.worker
        owner.emit('stopped'); self.w.poll()
        self.assertEqual(self.w.start_button.value, 'disabled')
        self.w.start(); self.assertIs(self.w.controller, owner); self.assertEqual(self.factory.call_count, 1)
        worker.live = False; self.w.poll(); self.assertEqual(self.w.start_button.value, 'normal')
        self.w.start(); self.assertEqual(self.factory.call_count, 2)

    def test_gui_stale_generation_events_do_not_change_current_controls(self):
        self.w.start(); old = self.w.controller; self.finish(); self.w.start()
        self.w.status.set('CURRENT'); current = self.w.controller
        old.emit('error', message='OLD'); old.emit('waiting', url='OLD', expires_at=1, desktop_only=True)
        self.w.poll()
        self.assertEqual(self.w.status.value, 'CURRENT'); self.assertEqual(self.w.stop_button.value, 'normal')
        self.assertIsNone(self.w.expiry); self.assertFalse(current.cancel.is_set())

    def test_old_qa_timer_cannot_stop_new_generation(self):
        self.w.qa_stop_after = 5; self.w.start()
        first_timer = self.w.qa_timer; old_callback = self.w.root.callbacks[first_timer][1]
        self.w.stop(); self.finish(); self.w.start(); second = self.w.controller
        old_callback(); self.assertFalse(second.cancel.is_set())
        self.assertIn(first_timer, self.w.root.cancelled)
        self.w.root.callbacks[self.w.qa_timer][1]()
        self.assertEqual(second.cancel_reason, 'qa_timer'); self.assertTrue(second.cancel.is_set())

    def test_stop_close_terminal_events_cancel_owned_qa_timer(self):
        for action in ('stop', 'terminal', 'close'):
            self.w.closing = False; self.w.qa_stop_after = 5; self.w.start(); timer = self.w.qa_timer
            if action == 'stop': self.w.stop()
            elif action == 'close': self.w.close()
            else: self.w.controller.emit('error'); self.w.poll()
            self.assertIsNone(self.w.qa_timer); self.assertIn(timer, self.w.root.cancelled)
            if action == 'close': self.assertEqual(self.w.controller.cancel_reason, 'operator_close')
            self.w.worker.live = False; self.w.controller.lease = None; self.w.closing = False
            self.w.terminal_pending = True; self.w.poll()

    def test_no_qa_timer_schedules_no_stop_callback(self):
        self.w.start(); self.w.poll()
        self.assertIsNone(self.w.qa_timer)
        self.assertTrue(all(callback.__name__ == 'poll' for _, callback in self.w.root.callbacks.values()))
        self.assertFalse(self.w.controller.cancel.is_set())

    def test_failed_cleanup_retains_current_owner_and_blocks_restart(self):
        self.w.start(); owner = self.w.controller; self.finish(state='error', lease=Path('owned-lease'))
        self.assertEqual(self.w.start_button.value, 'disabled'); self.w.start()
        self.assertIs(self.w.controller, owner); self.assertEqual(self.factory.call_count, 1)
        self.w.close(); self.assertFalse(self.w.root.destroyed); self.assertFalse(self.w.closing)


class StoppingReasonTests(unittest.TestCase):
    def branch(self, kind, *, late_stop=False):
        events = []; owner = runtime.DemoController(lambda state, facts: events.append((state, facts)), wall=lambda: 100)
        owner.run = Path('unused'); owner.run_id = 'a' * 32
        owner.control = {'grant_expires_at': 99 if kind == 'credential_expired' else 1000}
        code = 0 if kind == 'child_exit_zero' else 1 if kind == 'child_exit_nonzero' else None
        owner.child = types.SimpleNamespace(pid=1, poll=lambda: code, returncode=code)
        owner.prepare = lambda path: None; owner.wait_native = lambda: None; owner.serve = lambda original: None
        if kind == 'startup_error': owner.prepare = Mock(side_effect=ValueError('SECRET_EXCEPTION'))
        if kind in ('operator_stop', 'operator_close', 'qa_timer'): owner.stop(kind)
        status = None if kind == 'status_invalid' else {'failed': kind == 'status_failed', 'connected': True}
        if kind == 'runtime_error': status = {}
        def cleanup():
            stopping = [facts for state, facts in events if state == 'stopping']
            self.assertEqual(len(stopping), 1)
            if late_stop: owner.stop('operator_close')
            owner.emit('stopped')
        owner.cleanup = cleanup
        waits = [True] if owner.cancel.is_set() else [False, True]
        with patch.object(owner.cancel, 'wait', side_effect=waits), patch.object(runtime, 'read_status', return_value=status):
            owner.run_demo(Path('unused'))
        return events

    def test_stopping_reason_distinguishes_cancel_child_expiry_and_health(self):
        for kind in ('operator_stop', 'operator_close', 'qa_timer', 'child_exit_zero', 'child_exit_nonzero',
                     'credential_expired', 'status_invalid', 'status_failed', 'startup_error', 'runtime_error'):
            with self.subTest(kind=kind):
                events = self.branch(kind)
                self.assertEqual([facts['reason'] for state, facts in events if state == 'stopping'], [kind])
                self.assertNotIn('SECRET', json.dumps(events))

    def test_stopping_reason_is_decided_before_cleanup_and_redacts_payloads(self):
        for kind in ('child_exit_zero', 'child_exit_nonzero', 'credential_expired', 'status_invalid', 'status_failed'):
            events = self.branch(kind, late_stop=True)
            self.assertEqual([facts['reason'] for state, facts in events if state == 'stopping'], [kind])
        for value in ('SECRET_REASON', {'SECRET': 1}, ['SECRET'], True):
            invalid = runtime.DemoController(); invalid.stop(value)
            self.assertEqual(invalid.cancel_reason, 'operator_stop')
        owner = runtime.DemoController(); owner.stop('SECRET_REASON')
        self.assertEqual(owner.cancel_reason, 'operator_stop')
        owner.stop('operator_close'); self.assertEqual(owner.cancel_reason, 'operator_stop')
        events = []; owner.notify = lambda state, facts: events.append((state, facts))
        owner.prepare = Mock(side_effect=runtime.LaunchError('cancelled')); owner.cleanup = lambda: owner.emit('stopped')
        owner.run_demo(Path('unused')); self.assertNotIn('SECRET', json.dumps(events))
        self.assertEqual([facts['reason'] for state, facts in events if state == 'stopping'], ['operator_stop'])


@unittest.skipUnless(os.name == 'nt', 'Windows exact acquisition contract')
class StatusAcquisitionTests(unittest.TestCase):
    class Clock:
        def __init__(self): self.value = 0.; self.waits = []
        def __call__(self): return self.value
        def wait(self, value): self.waits.append(value); self.value += value

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(); self.addCleanup(self.temp.cleanup)
        self.run = Path(self.temp.name); self.path = self.run / 'status.json'

    def factor(self, codes, *, clock=None, wait=None, delay_success=0):
        clock = clock or self.Clock(); trace = {}; state = {'calls': 0, 'code': 0}
        def create(*args):
            code = codes[min(state['calls'], len(codes) - 1)]
            state.update(calls=state['calls'] + 1, code=code)
            if code == 0:
                clock.value += delay_success
                return 123
            return runtime.ctypes.c_void_p(-1).value
        kernel = types.SimpleNamespace(CreateFileW=Mock(side_effect=create), CloseHandle=Mock())
        def acquire():
            with patch.object(runtime.ctypes, 'get_last_error', side_effect=lambda: state['code']):
                return runtime.acquire_snapshot(self.path, kernel, trace, clock=clock, wait=wait or clock.wait)
        return acquire, kernel, trace, clock

    def test_status_open_reacquires_only_windows_missing_and_sharing_errors(self):
        for codes in ([2, 0], [32, 0], [2, 32, 0]):
            acquire, kernel, trace, clock = self.factor(codes)
            handle = acquire()
            self.assertEqual(kernel.CreateFileW.call_count, len(codes)); self.assertEqual(trace['status_attempts'], len(codes))
            self.assertEqual(trace['status_rejection'], 'accepted'); self.assertTrue(all(0 < value <= .002 for value in clock.waits))
            kernel.CloseHandle(handle)

    def test_status_open_access_denied_and_other_codes_fail_fast(self):
        for code in (5, 3, 87, 995):
            acquire, kernel, trace, clock = self.factor([code])
            with self.assertRaises(OSError): acquire()
            self.assertEqual(kernel.CreateFileW.call_count, 1); self.assertEqual(clock.waits, [])
            self.assertEqual(trace['status_open_code'], code); self.assertFalse(trace['status_exhausted'])

    def test_status_open_attempt_limit_and_monotonic_deadline_fail_closed(self):
        acquire, kernel, trace, clock = self.factor([32])
        with self.assertRaises(OSError): acquire()
        self.assertEqual(kernel.CreateFileW.call_count, 8); self.assertEqual(len(clock.waits), 7)
        self.assertEqual(trace['status_rejection'], 'attempt_limit'); self.assertTrue(trace['status_exhausted'])
        clock = self.Clock()
        def oversleep(value): clock.waits.append(value); clock.value += .026
        acquire, kernel, trace, _ = self.factor([2, 0], clock=clock, wait=oversleep)
        with self.assertRaises(OSError): acquire()
        self.assertEqual(kernel.CreateFileW.call_count, 1); self.assertEqual(trace['status_rejection'], 'deadline')
        acquire, kernel, trace, clock = self.factor([0])
        with patch.object(runtime.time, 'perf_counter', clock), patch.object(runtime.time, 'monotonic', side_effect=AssertionError('coarse clock')):
            handle = runtime.acquire_snapshot(self.path, kernel, trace)
        kernel.CloseHandle(handle)

    def test_status_open_late_success_closes_handle_and_is_rejected(self):
        acquire, kernel, trace, clock = self.factor([32, 0], delay_success=.024)
        with self.assertRaises(OSError): acquire()
        self.assertEqual(kernel.CreateFileW.call_count, 2); kernel.CloseHandle.assert_called_once_with(123)
        self.assertTrue(trace['status_exhausted']); self.assertEqual(trace['status_rejection'], 'deadline')
        # First-attempt success keeps its original semantics, even after OS delay.
        acquire, kernel, trace, _ = self.factor([0], delay_success=.030)
        self.assertEqual(acquire(), 123); kernel.CloseHandle(123)

    def test_status_post_open_read_and_parser_errors_are_not_retried(self):
        facts = native.empty_facts('a' * 32); native.publish(self.run, facts)
        original = runtime.open_live_snapshot
        for code in (2, 32):
            count = []
            @contextlib.contextmanager
            def broken(path, **kwargs):
                with original(path, **kwargs):
                    count.append(1)
                    yield types.SimpleNamespace(read=Mock(side_effect=runtime.ctypes.WinError(code)))
            trace = {}
            with patch.object(runtime, 'open_live_snapshot', broken):
                self.assertIsNone(runtime.read_status(self.path, 'a' * 32, os.getpid(), diagnostic=trace))
            self.assertEqual(count, [1]); self.assertEqual(trace['status_stage'], 'read')
        for raw, rejection in ((b'\xff', 'utf8'), (b'{', 'json'), (b'{"x":1,"x":2}', 'duplicate'),
                               (b'x' * (1024 * 1024 + 1), 'oversize')):
            self.path.write_bytes(raw); trace = {}
            self.assertIsNone(runtime.read_status(self.path, 'a' * 32, os.getpid(), diagnostic=trace))
            self.assertEqual(trace['status_attempts'], 1); self.assertEqual(trace['status_rejection'], rejection)

    def test_status_after_acquisition_keeps_five_second_freshness_and_identity(self):
        facts = dict(native.empty_facts('a' * 32), observed_at=1000)
        variants = [({'observed_at': 994.999}, 'stale'), ({'observed_at': 1000.001}, 'future'),
            ({'observed_at': float('inf')}, 'nonfinite'), ({'observed_at': float('nan')}, 'nonfinite'),
            ({'observed_at': True}, 'timestamp_type'), ({'pid': True}, 'identity'), ({'run_id': 'b' * 32}, 'identity'),
            ({'failed': 1}, 'types'), ({'service_state': 'INVALID'}, 'state'), ({'extra': 'SECRET'}, 'schema')]
        for changes, rejection in variants:
            self.path.write_text(json.dumps(dict(facts, **changes))); trace = {}
            self.assertIsNone(runtime.read_status(self.path, 'a' * 32, os.getpid(), now=lambda: 1000, diagnostic=trace))
            self.assertEqual(trace['status_rejection'], rejection); self.assertEqual(trace['status_attempts'], 1)
        self.path.write_text(json.dumps(dict(facts, failed=True)))
        self.assertTrue(runtime.read_status(self.path, 'a' * 32, os.getpid(), now=lambda: 1005)['failed'])
        self.path.write_text(json.dumps(facts)); kernel = runtime.snapshot_kernel(); create = kernel.CreateFileW
        wall = [1004.999]; attempts = [0]
        def collision(*args):
            attempts[0] += 1
            return runtime.ctypes.c_void_p(-1).value if attempts[0] == 1 else create(*args)
        kernel.CreateFileW = collision
        with patch.object(runtime, 'snapshot_kernel', return_value=kernel), patch.object(runtime.ctypes, 'get_last_error', return_value=32), patch.object(runtime.time, 'sleep', side_effect=lambda value: wall.__setitem__(0, wall[0] + .002)):
            trace = {}; self.assertIsNone(runtime.read_status(self.path, 'a' * 32, os.getpid(), now=lambda: wall[0], diagnostic=trace))
        self.assertEqual(trace['status_rejection'], 'stale'); self.assertEqual(trace['status_attempts'], 2)

    def test_status_acquisition_closes_handles_on_conversion_and_validation_failure(self):
        import msvcrt
        native.publish(self.run, native.empty_facts('a' * 32))
        kernel = runtime.snapshot_kernel(); close = kernel.CloseHandle; kernel.CloseHandle = Mock(wraps=close)
        with patch.object(runtime, 'snapshot_kernel', return_value=kernel), patch.object(msvcrt, 'open_osfhandle', side_effect=runtime.ctypes.WinError(32)):
            trace = {}; self.assertIsNone(runtime.read_status(self.path, 'a' * 32, os.getpid(), diagnostic=trace))
        kernel.CloseHandle.assert_called_once(); self.assertEqual(trace['status_stage'], 'convert'); self.assertEqual(trace['status_attempts'], 1)
        for function in ('set_inheritable', 'fdopen'):
            with patch.object(runtime.os, function, side_effect=runtime.ctypes.WinError(32)), patch.object(runtime.os, 'close', wraps=os.close) as closed:
                self.assertIsNone(runtime.read_status(self.path, 'a' * 32, os.getpid()))
                closed.assert_called_once()
        with runtime.open_live_snapshot(self.path) as stream:
            self.assertFalse(os.get_inheritable(stream.fileno()))
        self.assertTrue(stream.closed)

    def test_bounded_status_acquisition_preserves_ordinary_stop_reason(self):
        events = []; owner = runtime.DemoController(lambda state, facts: events.append((state, facts)))
        owner.run = self.run; owner.run_id = 'a' * 32; owner.control = {'grant_expires_at': runtime.time.time() + 100}
        owner.child = types.SimpleNamespace(pid=os.getpid(), poll=lambda: None)
        owner.prepare = lambda path: None; owner.wait_native = lambda: None; owner.serve = lambda original: None
        owner.cleanup = lambda: owner.emit('stopped')
        native.publish(self.run, native.empty_facts(owner.run_id))
        kernel = runtime.snapshot_kernel(); create = kernel.CreateFileW; count = [0]
        def collision(*args):
            count[0] += 1
            return runtime.ctypes.c_void_p(-1).value if count[0] == 1 else create(*args)
        kernel.CreateFileW = collision
        with patch.object(runtime, 'snapshot_kernel', return_value=kernel), patch.object(runtime.ctypes, 'get_last_error', return_value=32), patch.object(runtime.time, 'sleep', side_effect=lambda value: owner.stop()), patch.object(owner.cancel, 'wait', side_effect=[False, True]):
            self.assertTrue(owner.run_demo(Path('unused')))
        self.assertEqual(count[0], 2)
        self.assertEqual([facts['reason'] for state, facts in events if state == 'stopping'], ['operator_stop'])
        self.assertFalse(any(state == 'error' for state, facts in events))

    def test_original_snapshot_publisher_concurrent_acquisition_has_no_false_invalid(self):
        native.publish(self.run, native.empty_facts('a' * 32))
        stop = threading.Event(); failures = []; counts = {'writes': 0, 'reads': 0, 'reacquired': 0, 'max_attempts': 0}
        def writer():
            try:
                while not stop.is_set():
                    native.publish(self.run, native.empty_facts('a' * 32)); counts['writes'] += 1
            except Exception as error: failures.append(('writer', type(error).__name__))
        worker = threading.Thread(target=writer); worker.start()
        try:
            end = runtime.time.perf_counter() + 1.5
            while runtime.time.perf_counter() < end:
                trace = {}; result = runtime.read_status(self.path, 'a' * 32, os.getpid(), diagnostic=trace)
                if result is None: failures.append(('reader', runtime.finite_status_diagnostic(trace))); break
                counts['reads'] += 1; counts['reacquired'] += int(trace['status_attempts'] > 1)
                counts['max_attempts'] = max(counts['max_attempts'], trace['status_attempts'])
        finally:
            stop.set(); worker.join(timeout=3)
        self.assertFalse(worker.is_alive()); self.assertEqual(failures, [])
        self.assertGreater(counts['writes'], 10); self.assertGreater(counts['reads'], 10)
        print('candidate_concurrent_snapshot_qualification=' + json.dumps(counts, sort_keys=True))

    def test_exact_status_rejection_reaches_finite_existing_receipt_before_cleanup(self):
        sys.path.insert(0, str(ROOT / 'tools')); import xr_demo_launcher as gui
        events = []; owner = runtime.DemoController(lambda state, facts: events.append((state, facts)))
        owner.run = self.run; owner.run_id = 'a' * 32; owner.control = {'grant_expires_at': runtime.time.time() + 100}
        owner.child = types.SimpleNamespace(pid=os.getpid(), poll=lambda: None)
        owner.prepare = lambda path: None; owner.wait_native = lambda: None; owner.serve = lambda original: None
        window = gui.DemoWindow.__new__(gui.DemoWindow)
        window.diagnostic_output = self.run / 'gui.json'; window.history = []; window.generation = 4
        def cleanup():
            stopping = [(state, facts) for state, facts in events if state == 'stopping']
            self.assertEqual(len(stopping), 1); state, facts = stopping[0]
            self.assertEqual(facts['reason'], 'status_invalid'); self.assertEqual(facts['status_stage'], 'open')
            self.assertEqual(facts['status_open_code'], 2); self.assertTrue(facts['status_exhausted'])
            window.record(state, dict(facts, raw_json='SECRET', exception='SECRET'))
            owner.stop('operator_close'); owner.emit('stopped')
        owner.cleanup = cleanup
        with patch.object(owner.cancel, 'wait', side_effect=[False, True]): self.assertFalse(owner.run_demo(Path('unused')))
        receipt = runtime.read_live_json(window.diagnostic_output)
        self.assertEqual(receipt['events'][0]['facts']['reason'], 'status_invalid')
        self.assertEqual(receipt['events'][0]['generation'], 4); self.assertNotIn('SECRET', json.dumps(receipt))
        rejected = runtime.finite_status_diagnostic({'status_stage': 'SECRET', 'status_open_code': True, 'status_attempts': 9,
            'status_acquisition_ms': float('inf'), 'status_age_seconds': float('nan'), 'path': 'SECRET'})
        self.assertEqual(rejected, {})


if __name__ == "__main__": unittest.main()
