"""Joint hotspot identity/IP contracts and real standard-token TLS qualification."""
import base64
import contextlib
import copy
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import types
import unittest
import uuid
from unittest.mock import patch

from tools import xr_demo_hotspot as hotspot, xr_demo_lan as lan, xr_demo_runtime as runtime

ROOT = Path(__file__).resolve().parents[1]
HOT_GUID = "11111111-2222-3333-4444-555555555555"
UP_GUID = "aaaaaaaa-bbbb-cccc-dddd-eeeeeeeeeeee"


def fixture(ip="172.22.8.9", prefix=28):
    kernel = dict(guid=HOT_GUID, index=5, state="Up", virtual=True, hardware=False, if_type=71, medium=9,
        component=hotspot.COMPONENT, pnp=hotspot.COMPONENT + "\\test-port", provider="Microsoft", driver="vwifimp.sys",
        addresses=[dict(ip=ip, prefix=prefix, state="Preferred")])
    ethernet = dict(kernel, guid=UP_GUID, index=19, virtual=False, hardware=True, if_type=6, medium=14,
        component="physical", pnp="physical", provider="physical", driver="physical.sys")
    facts = dict(schema=hotspot.SCHEMA, tethering_state="On", upstream_guid=UP_GUID, standard_token=True,
        adapters=[ethernet, kernel], winrt=[dict(guid=HOT_GUID, ip=ip, prefix=prefix)])
    native = [dict(adapter_id="{" + HOT_GUID.upper() + "}", index=5, luid=100, if_type=71, row_type=71,
        oper=1, row_oper=1, admin=1, media_connected=1, tunnel=0, row_tunnel=0, flags=0x80, row_flags=0,
        addresses=[dict(ip=ip, prefix=prefix, dad=4, valid_lifetime=3600, preferred_lifetime=3600)])]
    return facts, native


class HotspotTests(unittest.TestCase):
    def test_selects_unique_hotspot_with_ethernet_connected(self):
        facts, native = fixture()
        selected = hotspot.select_hotspot(facts, native)
        self.assertEqual(selected["guid"], HOT_GUID); self.assertEqual(selected["ip"], "172.22.8.9")
        self.assertEqual(selected["prefix"], 28)
        self.assertEqual(selected["name"], "Windows Mobile Hotspot")

    def test_changed_ip_and_prefix_are_dynamic(self):
        for ip, prefix in (("172.22.8.9", 28), ("10.4.7.18", 27), ("192.168.50.2", 24)):
            facts, native = fixture(ip, prefix)
            selected = hotspot.select_hotspot(facts, native)
            self.assertEqual((selected["ip"], selected["prefix"]), (ip, prefix))
            config = dict(port=19444, origin="https://former:19444", lan_approved=True)
            control = dict(port=19443, origins=[config["origin"]], lan_approved=True)
            lan.rewrite_endpoints(config, control, selected["ip"], "leaf", "key")
            self.assertEqual(config["origin"], f"https://{ip}:19444")
            self.assertEqual(control["authority"], f"{ip}:19443")

    def test_display_name_and_default_subnet_do_not_select(self):
        facts, native = fixture("192.168.137.1", 24)
        facts["adapters"][1]["component"] = "named Windows Mobile Hotspot"
        with self.assertRaises(hotspot.HotspotError): hotspot.select_hotspot(facts, native)
        facts, native = fixture()
        facts["adapters"][1]["driver"] = "unrelated.sys"
        with self.assertRaises(hotspot.HotspotError): hotspot.select_hotspot(facts, native)

    def test_rejects_off_or_transitional_tethering(self):
        for state in ("Off", "InTransition", "Unknown", "", None):
            facts, native = fixture(); facts["tethering_state"] = state
            with self.assertRaises(hotspot.HotspotError): hotspot.select_hotspot(facts, native)

    def test_rejects_absent_or_multiple_wifi_direct_candidates(self):
        facts, native = fixture(); facts["adapters"] = facts["adapters"][:1]
        with self.assertRaises(hotspot.HotspotError): hotspot.select_hotspot(facts, native)
        facts, native = fixture()
        second = copy.deepcopy(facts["adapters"][1]); second["guid"] = "99999999-8888-7777-6666-555555555555"; second["index"] = 6
        facts["adapters"].append(second)
        facts["winrt"].append(dict(facts["winrt"][0], guid=second["guid"]))
        native.append(dict(native[0], adapter_id=second["guid"], index=6, luid=101))
        with self.assertRaises(hotspot.HotspotError) as error: hotspot.select_hotspot(facts, native)
        self.assertEqual(error.exception.code, "hotspot_ambiguous")

    def test_rejects_unrelated_virtual_or_physical_adapters(self):
        for key, value in (("virtual", False), ("hardware", True), ("if_type", 6), ("medium", 0),
                           ("component", "ms_ndiswanip"), ("pnp", "ROOT\\unrelated"), ("provider", "unrelated"), ("state", "Disconnected")):
            facts, native = fixture(); facts["adapters"][1][key] = value
            with self.assertRaises(hotspot.HotspotError): hotspot.select_hotspot(facts, native)
        facts, native = fixture(); facts["upstream_guid"] = HOT_GUID
        with self.assertRaises(hotspot.HotspotError): hotspot.select_hotspot(facts, native)

    def test_rejects_nonpreferred_or_duplicate_ipv4(self):
        for state in ("Tentative", "Duplicate", "Deprecated", "Invalid"):
            facts, native = fixture(); facts["adapters"][1]["addresses"][0]["state"] = state
            with self.assertRaises(hotspot.HotspotError): hotspot.select_hotspot(facts, native)
        facts, native = fixture(); facts["adapters"][1]["addresses"] *= 2
        with self.assertRaises(hotspot.HotspotError): hotspot.select_hotspot(facts, native)
        for ip, prefix in (("127.0.0.1", 8), ("169.254.1.1", 16), ("100.64.2.3", 24), ("8.8.8.8", 24), ("10.1.1.0", 24), ("10.1.1.255", 24)):
            facts, native = fixture(ip, prefix)
            with self.assertRaises(hotspot.HotspotError): hotspot.select_hotspot(facts, native)

    def test_rejects_native_winrt_disagreement(self):
        for field, value in (("ip", "172.22.8.10"), ("prefix", 27), ("guid", UP_GUID)):
            facts, native = fixture(); facts["winrt"][0][field] = value
            with self.assertRaises(hotspot.HotspotError): hotspot.select_hotspot(facts, native)
        for field, value in (("index", 6), ("row_flags", 16), ("oper", 2), ("tunnel", 1)):
            facts, native = fixture(); native[0][field] = value
            with self.assertRaises(hotspot.HotspotError): hotspot.select_hotspot(facts, native)
        for field, value in (("dad", 1), ("prefix", 27), ("valid_lifetime", 0), ("preferred_lifetime", True)):
            facts, native = fixture(); native[0]["addresses"][0][field] = value
            with self.assertRaises(hotspot.HotspotError): hotspot.select_hotspot(facts, native)

    def test_accepts_infinite_lifetime(self):
        facts, native = fixture()
        native[0]["addresses"][0].update(valid_lifetime=0xffffffff, preferred_lifetime=0xffffffff)
        self.assertEqual(hotspot.select_hotspot(facts, native)["ip"], "172.22.8.9")

    def test_probe_is_bounded_read_only_and_redacts_errors(self):
        facts, native = fixture()
        commands = []
        def runner(argv, **kwargs):
            commands.append((argv, kwargs)); kwargs["stdout"].write(json.dumps(facts).encode())
            return types.SimpleNamespace(returncode=0)
        result = hotspot.snapshot(dll_scope=contextlib.nullcontext, sanitize=lambda e: e, runner=runner)
        self.assertEqual(result, facts)
        argv, kwargs = commands[0]
        self.assertTrue(Path(argv[0]).is_absolute()); self.assertTrue(argv[0].endswith("powershell.exe"))
        self.assertFalse(kwargs["shell"]); self.assertEqual(kwargs["timeout"], 10)
        self.assertEqual(kwargs["stdin"], subprocess.DEVNULL); self.assertEqual(kwargs["stderr"], subprocess.DEVNULL)
        if os.name == "nt": self.assertEqual(kwargs["creationflags"], subprocess.CREATE_NO_WINDOW)
        script = base64.b64decode(argv[-1]).decode("utf-16-le")
        self.assertEqual(script, hotspot.SCRIPT)
        for mutator in ("StartTethering", "StopTethering", "ConfigureAccessPoint", "Set-Net", "New-Net", "RunAs", "HNetCfg", "GetTetheringAccessPointConfiguration"):
            self.assertNotIn(mutator, script)
        def timeout(argv, **kwargs): raise subprocess.TimeoutExpired("SECRET_ERROR", 10)
        with self.assertRaises(hotspot.HotspotError) as error:
            hotspot.snapshot(dll_scope=contextlib.nullcontext, sanitize=lambda e: e, runner=timeout)
        self.assertEqual(str(error.exception), "hotspot_unavailable")
        for raw in (b"[]", b"SECRET_ERROR", b"{}" * hotspot.MAX_JSON, b'{"schema":1,"schema":2}'):
            with self.assertRaises(hotspot.HotspotError): hotspot.parse_snapshot(raw)

    def test_changed_identity_ip_or_prefix_blocks_pre_spawn(self):
        facts, native = fixture(); selected = hotspot.select_hotspot(facts, native)
        for field, value in (("ip", "172.22.8.10"), ("prefix", 27), ("luid", 101), ("guid", UP_GUID)):
            with patch.object(hotspot, "discover", return_value=dict(selected, **{field: value})):
                with self.assertRaises(hotspot.HotspotError) as error:
                    hotspot.confirm_hotspot(selected, dll_scope=contextlib.nullcontext, sanitize=lambda e: e)
            self.assertEqual(error.exception.code, "hotspot_changed")


@unittest.skipUnless(os.name == "nt", "Windows hotspot qualification")
class RealHotspotTests(unittest.TestCase):
    def test_actual_normal_token_hotspot_and_tls_original_config_admission(self):
        scratch = Path(tempfile.gettempdir()).resolve()
        self.assertFalse(scratch.is_relative_to(ROOT))
        profile = runtime.read_json(scratch.parent / "launcher.profile.json")
        profile.update(schema=runtime.SCHEMA_V2, network_mode="windows_mobile_hotspot",
            mkcert_executable=str(scratch.parent.parent / "XR-Task7/mkcert-v1.4.4-windows-amd64.exe"))
        selected = hotspot.discover(dll_scope=runtime.child_dll_scope, sanitize=runtime.sanitized_environment)
        self.assertTrue(selected["standard_token"], "Delivery host probe must actually use a normal token")
        hotspot.confirm_hotspot(selected, dll_scope=runtime.child_dll_scope, sanitize=runtime.sanitized_environment)
        run = scratch / ("task35-hotspot-" + uuid.uuid4().hex)
        runtime.create_private_run(run, ROOT)
        try:
            leaf, key = lan.issue_leaf(profile, run, selected["ip"], set(), physical_path=runtime.physical_path,
                private_acl=runtime.private_acl, dll_scope=runtime.child_dll_scope, sanitize=runtime.sanitized_environment)
            for authority in (selected["ip"] + ":19444", selected["ip"] + ":19443"):
                runtime.validate_tls(dict(certificate=str(leaf), private_key=str(key), authority=authority), profile["ca_certificate"])
            runtime.private_acl(leaf); runtime.private_acl(key)
            config = runtime.read_json(profile["interface_template"]); control = runtime.read_json(config["control_config"])
            lan.rewrite_endpoints(config, control, selected["ip"], leaf, key)
            self.assertEqual(control["origins"], [config["origin"]])
            self.assertEqual(config["address"], selected["ip"])
            # Reuse original validators with newly owned finite credentials only.
            import secrets, time
            control.update(grant=secrets.token_urlsafe(32), grant_expires_at=time.time() + 900)
            config.update(enrollment_proof=secrets.token_urlsafe(32), control_config=str(run / "control.json"))
            runtime.write_exclusive(run / "control.json", control); runtime.write_exclusive(run / "interface.json", config)
            original = runtime.import_originals(profile["repo_root"], profile["websockets_path"])
            admitted, gateway = original.load_config(run / "interface.json")
            self.assertEqual(admitted["origin"], "https://" + selected["ip"] + ":" + str(config["port"]))
            self.assertEqual(gateway["address"], selected["ip"])
        finally:
            self.assertTrue(run.resolve().is_relative_to(scratch))
            shutil.rmtree(run)


if __name__ == "__main__": unittest.main()
