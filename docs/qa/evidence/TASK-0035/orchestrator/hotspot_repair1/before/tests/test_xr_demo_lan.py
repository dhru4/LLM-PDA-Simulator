"""LAN selection/ABI and existing-CA issuance tests; no native Kit or restart."""
import contextlib
import copy
import ctypes as c
import hashlib
import json
import os
from pathlib import Path
import shutil
import socket
import secrets
import subprocess
import tempfile
import time
import types
import unittest
import uuid
from unittest.mock import patch, Mock

from tools import xr_demo_lan as lan
from tools import xr_demo_runtime as runtime

ROOT = Path(__file__).resolve().parents[1]


def adapter(ip="192.168.4.17", **overrides):
    value = dict(adapter_id="adapter-a", name="USB Ethernet", description="Physical USB LAN", alias="Ethernet",
        luid=100, index=3, metric=25, if_type=6, oper=1, flags=0x80, tunnel=0,
        row_type=6, row_tunnel=0, row_flags=5, row_oper=1, admin=1, media_connected=1,
        gateways=["192.168.4.1"], addresses=[dict(ip=ip, prefix=24, dad=4, valid_lifetime=3600, preferred_lifetime=3600)])
    value.update(overrides)
    return value


def native_buffer():
    """Concrete in-buffer pointers from Microsoft Win64 structures, not mocks."""
    buffer = c.create_string_buffer(2000)
    base = c.addressof(buffer)
    a = lan.Adapter.from_buffer(buffer, 0); a.Length = c.sizeof(lan.Adapter)
    a.IfIndex = 3; a.Luid = 100; a.IfType = 6; a.OperStatus = 1; a.Flags = 0x80; a.Ipv4Metric = 25
    node = lan.Unicast.from_buffer(buffer, 448); node.Length = c.sizeof(lan.Unicast)
    a.FirstUnicastAddress = base + 448
    node.Address.pointer = base + 520; node.Address.length = 16
    node.DadState = 4; node.ValidLifetime = node.PreferredLifetime = 3600; node.OnLinkPrefixLength = 24
    c.memmove(base + 520, b"\x02\x00\x00\x00\xc0\xa8\x04\x11" + b"\0" * 8, 16)
    a.AdapterName = base + 560; c.memmove(base + 560, b"adapter-a\0", 10)
    a.FriendlyName = base + 600
    c.memmove(base + 600, "USB Ethernet\0".encode("utf-16-le"), 26)
    return buffer, a, node


def physical_if_entry(pointer):
    row = c.cast(pointer, c.POINTER(lan.IfRow)).contents
    row.Type = 6; row.InterfaceAndOperStatusFlags = 5
    row.OperStatus = row.AdminStatus = row.MediaConnectState = 1
    return 0


class LanSelectionTests(unittest.TestCase):
    def test_select_physical_rfc1918_preferred_ipv4_over_vpn_virtual_and_apipa(self):
        good = adapter()
        bad = [adapter("10.8.0.2", name="WireGuard", metric=1), adapter(name="vEthernet", metric=1),
            adapter(row_flags=0), adapter(row_flags=7), adapter(row_tunnel=1), adapter("169.254.2.3"),
            adapter("127.0.0.1"), adapter("100.64.4.17"), adapter("8.8.8.8"), adapter("0.0.0.0"), adapter("224.1.1.1"),
            adapter("192.168.4.0"), adapter("192.168.4.255"), adapter("::1"), adapter(flags=0x88), adapter(oper=2)]
        self.assertEqual(lan.select_lan(bad + [good])["ip"], "192.168.4.17")
        for flags in (2, 8, 16, 32, 64, 128):
            self.assertEqual(lan.candidates([adapter(row_flags=5 | flags)]), [])
        for key, value in (("dad", 1), ("prefix", 31), ("valid_lifetime", 0), ("preferred_lifetime", 0)):
            item = adapter(); item["addresses"][0][key] = value
            self.assertEqual(lan.candidates([item]), [])

    def test_preferred_static_ipv4_infinite_lifetimes_is_eligible(self):
        for valid, preferred in ((1, 1), (3600, 3600), (0xffffffff, 0xffffffff), (0xffffffff, 3600), (3600, 0xffffffff)):
            item = adapter()
            item["addresses"][0].update(valid_lifetime=valid, preferred_lifetime=preferred)
            self.assertEqual(lan.select_lan([item])["ip"], "192.168.4.17")
        for dad in (0, 1, 2, 3):
            item = adapter(); item["addresses"][0].update(valid_lifetime=0xffffffff, preferred_lifetime=0xffffffff, dad=dad)
            self.assertEqual(lan.candidates([item]), [])

    def test_zero_or_malformed_lifetimes_are_rejected(self):
        for key in ("valid_lifetime", "preferred_lifetime"):
            for value in (True, False, 0, -1, 0x100000000, 1.5, "3600", None):
                item = adapter(); item["addresses"][0][key] = value
                self.assertEqual(lan.candidates([item]), [], (key, value))

    def test_selection_gateway_metric_and_stable_tie_break_are_deterministic(self):
        rows = [adapter("10.1.1.3", adapter_id="z", luid=2, metric=5, gateways=[]),
                adapter("10.1.1.4", adapter_id="b", luid=3, if_type=71, row_type=71, metric=30),
                adapter("10.1.1.5", adapter_id="a", luid=4, metric=30),
                adapter("10.1.1.6", adapter_id="a", luid=5, metric=30)]
        self.assertEqual(lan.select_lan(rows)["ip"], "10.1.1.5")
        self.assertEqual(lan.select_lan(list(reversed(rows)))["ip"], "10.1.1.5")
        rows[1]["metric"] = 20
        self.assertEqual(lan.select_lan(rows)["ip"], "10.1.1.4")
        self.assertEqual(len(lan.candidates(rows + rows)), 4)
        conflict = copy.deepcopy(rows[0]); conflict["metric"] = 99
        with self.assertRaises(lan.LanError): lan.select_lan([rows[0], conflict])

    def test_single_offline_physical_lan_without_gateway_is_eligible(self):
        self.assertEqual(lan.select_lan([adapter(gateways=[])])["ip"], "192.168.4.17")

    def test_physical_wifi_only_ethernet_down_metrics_and_wifi_direct_exclusion(self):
        wifi = adapter("192.168.88.18", if_type=71, row_type=71, name="Wi-Fi", alias="Wi-Fi",
                       description="Physical IEEE802.11 Adapter", adapter_id="wifi", luid=200)
        ethernet_down = adapter(oper=2, row_oper=2, media_connected=2, row_flags=21)
        for rows in ([wifi], [ethernet_down, wifi]):
            selected = lan.select_lan(rows)
            self.assertEqual((selected["ip"], selected["if_type"]), ("192.168.88.18", 71))
        virtual = copy.deepcopy(wifi)
        virtual.update(description="Microsoft Wi-Fi Direct Virtual Adapter", row_flags=0, metric=1)
        self.assertEqual(lan.select_lan([virtual, wifi])["luid"], 200)
        wired = adapter(metric=50)
        self.assertEqual(lan.select_lan([wired, wifi])["if_type"], 71)
        wired["metric"] = 10
        self.assertEqual(lan.select_lan([wired, wifi])["if_type"], 6)
        interface = dict(port=19444, origin="https://former:19444", lan_approved=True)
        control = dict(port=19443, origins=[interface["origin"]], lan_approved=True)
        lan.rewrite_endpoints(interface, control, lan.select_lan([wifi])["ip"], "leaf", "key")
        self.assertEqual(interface["origin"], "https://192.168.88.18:19444")
        self.assertEqual(control["authority"], "192.168.88.18:19443")
        self.assertEqual(control["origins"], [interface["origin"]])

    def test_no_eligible_private_lan_fails_without_stale_ip_fallback(self):
        for rows in ([], [adapter(name="TAP VPN")], [adapter("10.2.2.2", row_flags=0)]):
            with self.assertRaises(lan.LanError) as error: lan.select_lan(rows)
            self.assertEqual(error.exception.code, "lan_unavailable")

    def test_native_adapter_buffer_bounds_cycle_and_required_length_fail_closed(self):
        buffer, a, node = native_buffer()
        self.assertEqual(lan.select_lan(lan.parse_adapters(buffer, 2000, physical_if_entry))["ip"], "192.168.4.17")
        mutations = (lambda: setattr(a, "Next", c.addressof(buffer)),
            lambda: setattr(node, "Next", c.addressof(buffer) + 448),
            lambda: setattr(a, "Length", 80),
            lambda: setattr(node, "Length", 56),
            lambda: setattr(node.Address, "pointer", c.addressof(buffer) + 1999),
            lambda: setattr(a, "AdapterName", c.addressof(buffer) + 3000))
        for mutate in mutations:
            buffer, a, node = native_buffer(); mutate()
            with self.assertRaises(lan.LanError): lan.parse_adapters(buffer, 2000, physical_if_entry)

    def test_native_api_errors_and_if_entry_failure_never_admit_virtual_fallback(self):
        buffer, _, _ = native_buffer()
        self.assertEqual(lan.parse_adapters(buffer, 2000, lambda pointer: 5), [])
        class API:
            def __init__(self, status, required): self.calls = 0; self.status = status; self.required = required
            def GetAdaptersAddresses(self, family, flags, reserved, buffer, size):
                self.calls += 1
                c.cast(size, c.POINTER(lan.U32)).contents.value = self.required
                return self.status
            GetIfEntry2 = staticmethod(physical_if_entry)
        for status, size in ((5, 15000), (111, lan.MAX_BUFFER + 1), (111, 15000)):
            api = API(status, size)
            with patch.object(lan.sys, "platform", "win32"):
                with self.assertRaises(lan.LanError): lan.native_snapshot(api=api)
            self.assertLessEqual(api.calls, 3)

    def test_win64_interface_struct_layout_and_native_snapshot(self):
        if os.name != "nt": self.skipTest("Windows native delivery check")
        self.assertEqual(c.sizeof(lan.Adapter), 448); self.assertEqual(c.sizeof(lan.Unicast), 64)
        self.assertEqual(c.sizeof(lan.Gateway), 32); self.assertEqual(c.sizeof(lan.IfRow), 1352)
        self.assertEqual(lan.Adapter.Luid.offset, 224); self.assertEqual(lan.Adapter.TunnelType.offset, 272)
        self.assertEqual(lan.IfRow.InterfaceAndOperStatusFlags.offset, 1152)
        self.assertEqual(lan.IfRow.TransmitLinkSpeed.offset, 1192); self.assertEqual(lan.IfRow.OutQLen.offset, 1344)
        rows = lan.native_snapshot()
        self.assertTrue(rows)
        selected = lan.select_lan(rows)
        lan.confirm_lan(selected)
        self.assertIsInstance(selected["luid"], int)

    def test_changed_ip_updates_only_allowed_copy_fields_and_leaves_templates_unchanged(self):
        config = dict(address="0.0.0.0", port=19444, authority="10.2.3.4:19444", origin="https://10.2.3.4:19444",
            certificate="old-cert", private_key="old-key", lan_approved=True, media={"exact": True}, enrollment_proof="old")
        control = dict(address="0.0.0.0", port=19443, authority="10.2.3.4:19443", origins=[config["origin"]],
            certificate="old-cert", private_key="old-key", lan_approved=True, catalog=[{"scenario": "approved"}], permissions=["status"], grant="old")
        before = copy.deepcopy((config, control))
        for ip in ("192.168.4.17", "10.44.3.6"):
            interface, gateway = copy.deepcopy(before)
            lan.rewrite_endpoints(interface, gateway, ip, Path("new-leaf"), Path("new-key"))
            self.assertEqual(interface["origin"], f"https://{ip}:19444")
            self.assertEqual(gateway["authority"], f"{ip}:19443")
            self.assertEqual(gateway["origins"], [interface["origin"]])
            self.assertEqual(interface["media"], before[0]["media"]); self.assertEqual(gateway["catalog"], before[1]["catalog"])
            self.assertEqual({k for k in interface if interface[k] != before[0][k]}, {"address", "authority", "origin", "certificate", "private_key"})
        self.assertEqual((config, control), before)
        for invalid in ((False, [config["origin"]]), (True, [config["origin"], "https://other"])):
            i, g = copy.deepcopy(before); g["lan_approved"], g["origins"] = invalid
            with self.assertRaises(lan.LanError): lan.rewrite_endpoints(i, g, "192.168.4.17", "leaf", "key")

    def test_selected_address_change_during_preparation_fails_before_kit(self):
        selected = lan.select_lan([adapter()])
        with self.assertRaises(lan.LanError) as error:
            lan.confirm_lan(selected, snapshot=lambda: [adapter("192.168.4.18")])
        self.assertEqual(error.exception.code, "lan_changed")
        with patch.object(lan.socket, "socket") as probe:
            probe.return_value.__enter__.return_value.bind.side_effect = OSError("private detail")
            with self.assertRaises(lan.LanError) as error: lan.confirm_lan(selected, snapshot=lambda: [adapter()])
        self.assertEqual(str(error.exception), "lan_changed")


class LeafIssuanceTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(dir=ROOT / "build")
        self.base = Path(self.temp.name); self.repo = self.base / "repo"; self.repo.mkdir()
        self.ca_dir = self.base / "ca"; self.ca_dir.mkdir()
        self.ca = self.ca_dir / "rootCA.pem"; self.ca.write_text("synthetic public CA")
        self.ca_key = self.ca_dir / "rootCA-key.pem"; self.ca_key.write_text("synthetic private CA")
        self.tool = self.base / "mkcert.exe"; self.tool.write_bytes(b"synthetic pinned tool")
        self.run = self.base / "run"; self.run.mkdir()
        self.profile = dict(repo_root=str(self.repo), ca_certificate=str(self.ca), mkcert_executable=str(self.tool))
        self.owned = set(); self.commands = []
        self.patches = [patch.object(lan, "MKCERT_BYTES", self.tool.stat().st_size),
            patch.object(lan, "MKCERT_SHA256", hashlib.sha256(self.tool.read_bytes()).hexdigest()),
            patch.object(lan.ssl, "create_default_context")]
        for p in self.patches: p.start()

    def tearDown(self):
        for p in reversed(self.patches): p.stop()
        self.temp.cleanup()

    def runner(self, command, **kwargs):
        self.commands.append((command, kwargs))
        Path(command[2]).write_text("synthetic leaf"); Path(command[4]).write_text("synthetic private key")
        return types.SimpleNamespace(returncode=0)

    def issue(self, runner=None):
        return lan.issue_leaf(self.profile, self.run, "192.168.4.17", self.owned,
            physical_path=runtime.physical_path, private_acl=lambda path: None,
            dll_scope=contextlib.nullcontext, sanitize=runtime.sanitized_environment, runner=runner or self.runner)

    def test_mkcert_pin_and_existing_ca_key_are_required_before_invocation(self):
        self.tool.write_bytes(b"wrong tool")
        with self.assertRaises(lan.LanError) as error: self.issue()
        self.assertEqual(error.exception.code, "lan_tool"); self.assertEqual(self.commands, [])
        self.tool.write_bytes(b"synthetic pinned tool"); self.ca_key.unlink()
        with self.assertRaises(lan.LanError): self.issue()
        self.assertEqual(self.commands, []); self.assertEqual(self.owned, set())

    def test_leaf_command_is_hidden_bounded_pinned_and_has_no_install_flags(self):
        leaf, key = self.issue()
        argv, kwargs = self.commands[0]
        self.assertEqual(argv, [str(self.tool), "-cert-file", str(leaf), "-key-file", str(key), "192.168.4.17"])
        self.assertEqual(kwargs["cwd"], self.run); self.assertEqual(kwargs["env"]["CAROOT"], str(self.ca_dir))
        self.assertFalse(kwargs["shell"]); self.assertEqual(kwargs["timeout"], 20)
        for stream in ("stdin", "stdout", "stderr"): self.assertEqual(kwargs[stream], subprocess.DEVNULL)
        if os.name == "nt": self.assertEqual(kwargs["creationflags"], subprocess.CREATE_NO_WINDOW)
        self.assertEqual(self.owned, set(lan.LEAF_NAMES))
        self.assertNotIn("-install", argv); self.assertNotIn("-uninstall", argv)

    def test_ca_material_replacement_and_tool_failure_are_redacted_and_fail_closed(self):
        def replacement(argv, **kwargs):
            self.ca_key.write_text("replaced synthetic private key")
            return self.runner(argv, **kwargs)
        with self.assertRaises(lan.LanError) as error: self.issue(replacement)
        self.assertEqual(str(error.exception), "lan_ca")
        for name in lan.LEAF_NAMES: (self.run / name).unlink()
        def timeout(argv, **kwargs): raise subprocess.TimeoutExpired("SECRET_EXCEPTION", 20)
        with self.assertRaises(lan.LanError) as error: self.issue(timeout)
        self.assertEqual(str(error.exception), "lan_certificate")

    def test_partial_owned_leaf_outputs_are_registered_for_existing_cleanup(self):
        def partial(argv, **kwargs):
            self.assertEqual(self.owned, set(lan.LEAF_NAMES))
            Path(argv[2]).write_text("partial leaf")
            raise RuntimeError("SECRET_ERROR")
        with self.assertRaises(lan.LanError) as error: self.issue(partial)
        self.assertEqual(str(error.exception), "lan_certificate")
        owner = runtime.DemoController(); owner.profile = dict(repo_root=str(self.repo)); owner.run = self.run
        owner.owned_files.update(self.owned)
        owner.cleanup()
        self.assertFalse(self.run.exists())


@unittest.skipUnless(os.name == "nt", "Windows external leaf delivery fixture")
class RealLeafTests(unittest.TestCase):
    def setUp(self):
        self.scratch = Path(tempfile.gettempdir()).resolve()
        self.assertFalse(self.scratch.is_relative_to(ROOT))
        self.profile_path = self.scratch.parent / "launcher.profile.json"
        self.assertTrue(self.profile_path.is_file(), "Approved host profile required; no skipped delivery fixture")
        self.profile = runtime.read_json(self.profile_path)
        self.profile.update(schema=runtime.SCHEMA_V2, network_mode="dynamic_lan_ipv4",
            mkcert_executable=str(self.scratch.parent.parent / "XR-Task7/mkcert-v1.4.4-windows-amd64.exe"))
        self.run = self.scratch / ("task34-leaf-" + uuid.uuid4().hex)
        runtime.create_private_run(self.run, ROOT)
        self.owned = set()

    def tearDown(self):
        if self.run.exists():
            self.assertTrue(self.run.resolve().is_relative_to(self.scratch))
            shutil.rmtree(self.run)

    def issue(self):
        selected = lan.select_lan(lan.native_snapshot())
        leaf, key = lan.issue_leaf(self.profile, self.run, selected["ip"], self.owned,
            physical_path=runtime.physical_path, private_acl=runtime.private_acl,
            dll_scope=runtime.child_dll_scope, sanitize=runtime.sanitized_environment)
        return selected, leaf, key

    def test_real_leaf_ip_san_chain_key_and_wrong_ip_validation(self):
        selected, leaf, key = self.issue()
        config = dict(certificate=str(leaf), private_key=str(key), authority=selected["ip"] + ":19444")
        runtime.validate_tls(config, self.profile["ca_certificate"])
        wrong = dict(config, authority="192.168.250.250:19444")
        with self.assertRaises(Exception): runtime.validate_tls(wrong, self.profile["ca_certificate"])
        with self.assertRaises(Exception): runtime.validate_tls(dict(config, private_key=str(self.run / "absent-key.pem")), self.profile["ca_certificate"])

    def test_generated_leaf_acl_and_external_paths_remain_private(self):
        selected, leaf, key = self.issue()
        for path in (leaf, key):
            self.assertEqual(runtime.physical_path(path, ROOT), path)
            runtime.private_acl(path)
            self.assertFalse(path.is_relative_to(ROOT))
        self.assertEqual(self.owned, set(lan.LEAF_NAMES))
        self.assertEqual(lan.MKCERT_BYTES, 4896256)
        self.assertEqual(lan.MKCERT_SHA256, "d2660b50a9ed59eada480750561c96abc2ed4c9a38c6a24d93e30e0977631398")

    def test_actual_original_config_validators_admit_fresh_dynamic_lan_copies(self):
        selected, leaf, key = self.issue()
        original = runtime.import_originals(self.profile["repo_root"], self.profile["websockets_path"])
        template = runtime.read_json(self.profile["interface_template"])
        control_path = Path(template["control_config"])
        before = (Path(self.profile["interface_template"]).read_bytes(), control_path.read_bytes())
        control = runtime.read_json(control_path)
        interface = copy.deepcopy(template)
        lan.rewrite_endpoints(interface, control, selected["ip"], leaf, key)
        control.update(grant=secrets.token_urlsafe(32), grant_expires_at=time.time() + 900)
        interface.update(enrollment_proof=secrets.token_urlsafe(32), control_config=str(self.run / "control.json"))
        runtime.write_exclusive(self.run / "control.json", control)
        runtime.write_exclusive(self.run / "interface.json", interface)
        admitted, gateway = original.load_config(self.run / "interface.json")
        for item in (admitted, gateway): runtime.validate_tls(item, self.profile["ca_certificate"])
        self.assertEqual(admitted["media"], template["media"])
        self.assertEqual(gateway["catalog"], runtime.read_json(control_path)["catalog"])
        self.assertEqual(admitted["authority"], selected["ip"] + ":" + str(template["port"]))
        self.assertEqual(gateway["origins"], [admitted["origin"]])
        self.assertEqual((Path(self.profile["interface_template"]).read_bytes(), control_path.read_bytes()), before)

    def test_wifi_selected_address_drives_real_leaf_ip_san_without_network_changes(self):
        wifi = adapter("192.168.88.18", if_type=71, row_type=71, name="Wi-Fi", alias="Wi-Fi", description="Physical wireless LAN")
        selected = lan.select_lan([adapter(oper=2), wifi])
        self.assertEqual(selected["if_type"], 71)
        leaf, key = lan.issue_leaf(self.profile, self.run, selected["ip"], self.owned,
            physical_path=runtime.physical_path, private_acl=runtime.private_acl,
            dll_scope=runtime.child_dll_scope, sanitize=runtime.sanitized_environment)
        config = dict(certificate=str(leaf), private_key=str(key), authority=selected["ip"] + ":19444")
        runtime.validate_tls(config, self.profile["ca_certificate"])
        with self.assertRaises(Exception):
            runtime.validate_tls(dict(config, authority="192.168.88.19:19444"), self.profile["ca_certificate"])


if __name__ == "__main__": unittest.main()
