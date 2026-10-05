"""Task3 offline ownership tests. Fake native APIs are never stereo evidence."""
from __future__ import annotations

import ast
import asyncio
from contextlib import contextmanager
import copy
import hashlib
import importlib.util
import io
import json
import os
from pathlib import Path
import sys
import tempfile
import types
import unittest
from unittest.mock import patch

from tools import launch_meta_xr_simulator as launcher, launch_simulator

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "app_exts/llmpda.xr.meta_simulator/llmpda_xr_meta_simulator/extension.py"
MANIFEST = ROOT / "scenes/highway_v4_interface.json"
GUI = "/xr/profile/vr/gui/layers"
GUI_TOKEN = ("profile/gui/layers", "vr")
RUNTIME_TOKEN = "persistent/system/openxr/runtime"
# Test-side native mapping is supplied independently of production VR_VALUES
# and independently of the paths passed to the candidate's raw setter.
NATIVE_VR_KEYS = (
    "system/display", "alphaBlend/mode", "enableNavigationControls",
    "adjustForUserHeight", "controllers/visible", "tooltips/visible",
    "gui/layers", "tools/layout", "scale/factor", "scale/relative",
    "device/requestQuadviewMode", "device/requestARBlendMode",
    "device/requestTabletMode", "matteObject/overrideStage",
    "alphaBlend/overrideStage", "alphaBlend/translucencyAsOpacityOverride",
)
IDENTITY = tuple(tuple(float(i == j) for j in range(4)) for i in range(4))


def translated(x):
    matrix = [list(row) for row in IDENTITY]
    matrix[3][0] = x
    return matrix


class Subscription:
    def __init__(self, harness, callback):
        self.harness, self.callback, self.releases = harness, callback, 0
        harness.subscriptions.append(self)

    def unsubscribe(self):
        self.releases += 1
        self.harness.order.append("unsubscribe")


class Stream:
    def __init__(self, harness):
        self.harness, self.fail = harness, False

    def create_subscription_to_pop(self, callback, **kwargs):
        if self.fail:
            raise RuntimeError("partial subscription failure")
        return Subscription(self.harness, callback)


class Settings:
    def __init__(self, harness):
        self.harness = harness
        self.values = {"/llmpda/xr/meta/manifest": str(MANIFEST), "/xr/persistence/enabled": False,
                       "/app/hydra/renderSettings/saveUsdAttributes": False}

    def get(self, path):
        return self.values.get(path)  # Deliberately aliases mutable native storage.

    def set(self, path, value):
        self.values[path] = None if isinstance(value, list) and not value else value
        self.harness.order.append("set:" + path)

    def destroy_item(self, path):
        self.values.pop(path, None)
        self.harness.order.append("destroy:" + path)


class Core:
    def __init__(self, harness):
        self.h = harness
        self.enabled = self.display = self.viewport = False
        self.enables = self.disables = self.detachments = 0
        self.teleports = []
        self.head = types.SimpleNamespace(get_pose_desc=lambda: self.h.pose)
        self.prefix = "/xr/profile/vr/"
        self.enable_error = self.disable_error = self.detach_error = False
        self.schedule_error = False
        self.schedule_check = lambda: None

    def is_xr_enabled(self): return self.enabled
    def is_xr_display_enabled(self): return self.display
    def is_xr_viewport_enabled(self): return self.viewport
    def get_input_device(self, path):
        assert path == "/user/head"
        return self.head
    def get_world_transform_matrix(self, path):
        if path == self.h.ego_path:
            return self.h.ego_matrix
        assert path == self.h.driver_path
        return self.h.driver_matrix
    def get_profile(self, name):
        assert name == "vr"
        self.h.profile_acquisitions += 1
        return types.SimpleNamespace(get_persistent_path=lambda: self.prefix)

    def request_enable_profile(self, name):
        assert name == "vr"
        self.h.order.append("enable")
        self.enables += 1
        self.enabled = True
        self.viewport = True
        if self.enable_error:
            raise RuntimeError("native enable failed after partial activation")

    def request_disable_profile(self):
        self.h.order.append("disable")
        self.disables += 1
        if self.disable_error:
            raise RuntimeError("native disable failed")

    def schedule_teleport_to_view(self, path, matrix):
        self.schedule_check()
        self.teleports.append((path, copy.deepcopy(matrix)))
        self.h.order.append("anchor")
        if self.schedule_error:
            raise RuntimeError("native teleport failed after partial scheduling")

    def detach_stage_anchor(self):
        assert not self.enabled, "Cannot detach while native XR active"
        self.h.order.append("detach")
        if self.detach_error:
            raise RuntimeError("native detach failed")
        self.detachments += 1


class Harness:
    def __init__(self, layout="profile"):
        self.order, self.logs, self.subscriptions = [], [], []
        self.settings = Settings(self)
        self.stage_stream, self.update_stream, self.timeline_stream = [Stream(self) for _ in range(3)]
        raw = json.loads(MANIFEST.read_text(encoding="utf-8"))
        self.contract = types.SimpleNamespace(
            roles=tuple(types.SimpleNamespace(**item) for item in raw["roles"]),
            root_layer=raw["root_layer"], meters_per_unit=raw["meters_per_unit"],
        )
        self.driver_path = next(r.path for r in self.contract.roles if r.role_id == "ego.camera")
        self.ego_path = next(r.path for r in self.contract.roles if r.role_id == "ego")
        self.camera_parent = self.ego_path
        self.ego_matrix = IDENTITY
        self.driver_matrix = IDENTITY
        self.pose = types.SimpleNamespace(validity_flags=3, pose_matrix=IDENTITY)
        self.handle = 10
        self.units = .01
        self.camera = types.SimpleNamespace(IsActive=lambda: True, IsDefined=lambda: True, IsA=lambda t: t is object,
            GetParent=lambda: types.SimpleNamespace(GetPath=lambda: self.camera_parent))
        self.ego = types.SimpleNamespace(IsActive=lambda: True, IsDefined=lambda: True, IsA=lambda t: t is type)
        # Native stage equality represents shared stage identity, not equal
        # dictionaries. A replacement must compare distinct even at same root.
        class Stage:
            def GetRootLayer(stage):
                return types.SimpleNamespace(realPath=str(ROOT / "scenes" / self.contract.root_layer))
            def GetPrimAtPath(stage, path):
                if path == self.driver_path: return self.camera
                return self.ego if path == self.ego_path else None
        self.stage = Stage()
        self.context = types.SimpleNamespace(get_stage_event_stream=lambda: self.stage_stream, get_stage=lambda: self.stage)
        self.core = Core(self)
        self.getter_overrides = {}
        prefix = "/xr/profile/vr/" if layout == "profile" else "/xr/"
        self.native_locations = {RUNTIME_TOKEN: "/xr/system/openxr/runtime"}
        self.native_locations.update({
            ("profile/gui/layers" if key == "gui/layers" else "profile/persistent/" + key, "vr"): prefix + key
            for key in NATIVE_VR_KEYS
        })
        self.core_acquisitions = self.settings_acquisitions = self.profile_acquisitions = 0
        self.updates = self.loader_calls = 0
        self.disable_after, self.never_disable = 3, False
        self.pending_checks = []
        self.app = types.SimpleNamespace(get_update_event_stream=lambda: self.update_stream, next_update_async=self.next_update)
        self.kit_version = "110.3.0+feature.371399.00c488ae.gl"
        self.kit_hash = "00c488ae"
        self.runtime_identity = ("win32", 8, (3, 12, 13))
        # Native dictionary shape is independent: the shipped public omni.ext
        # packing code uses package/packageId. Frozen external paths supply
        # static fixtures only; these doubles never invoke native rendering.
        frozen = json.loads((ROOT / "docs/qa/evidence/TASK-0028/implementation/kit1103_migration/phase_a2/resolution_receipt.json").read_text())
        ids = ("omni.usd.schema.render_settings.rtx-1.0.3+00c488ae", "omni.kit.viewport.utility-2.1.0+00c488ae",
               "omni.kit.xr.core-109.1.0+00c488ae.wx64.r.cp312", "omni.kit.xr.system.openxr-109.1.0+00c488ae.wx64.r.cp312",
               "omni.physx.vehicle-110.3.2+110.3.0.wx64.r.cp312.u7f4")
        self.peer_ids = {value.split("-", 1)[0]: value for value in ids}
        self.peer_paths = {p["id"]: p["target"] for p in frozen["new_complete_resolved_cache"] if p["id"] in ids}
        self.peer_paths["omni.physx.vehicle-110.3.2+110.3.0.wx64.r.cp312.u7f4"] = "C:/Users/Dhru/AppData/Local/ov/data/exts/v2/omni.physx.vehicle-110.3.2+110.3.0.wx64.r.cp312.u7f4"
        self.peer_dicts = {value: {"package/packageId": value} for value in ids}
        self.app.get_kit_version = lambda: self.kit_version
        self.app.get_kit_version_hash = lambda: self.kit_hash
        self.app.get_extension_manager = lambda: types.SimpleNamespace(
            get_enabled_extension_id=lambda name: self.peer_ids.get(name),
            get_extension_dict=lambda value: self.peer_dicts.get(value),
            get_extension_path=lambda value: self.peer_paths.get(value))

    async def next_update(self):
        for check in self.pending_checks:
            check()
        self.order.append("update")
        self.updates += 1
        await asyncio.sleep(0)
        if not self.never_disable and self.updates >= self.disable_after:
            self.core.enabled = False

    def native_getter(self, token):
        self.order.append("read:" + repr(token))
        if token in self.getter_overrides:
            return self.getter_overrides[token]
        return self.settings.get(self.native_locations[token])

    def native_location(self, token):
        self.order.append("location:" + repr(token))
        return self.native_locations[token]

    def acquire_core(self):
        self.core_acquisitions += 1
        self.order.append("singleton:core")
        return self.core

    def acquire_settings(self):
        self.settings_acquisitions += 1
        self.order.append("singleton:settings")
        def forbidden_setter(*args): raise AssertionError("Native setter fallback forbidden")
        return types.SimpleNamespace(get_setting=self.native_getter,
            get_setting_location=self.native_location, set_setting=forbidden_setter)

    def load_contract(self, path):
        assert Path(path) == MANIFEST.resolve()
        self.loader_calls += 1
        return self.contract

    @contextmanager
    def loaded(self):
        modules = {}
        def module(name, **attrs):
            value = types.ModuleType(name)
            value.__dict__.update(attrs)
            modules[name] = value
            return value
        carb = module("carb", log_info=self.logs.append, log_error=self.logs.append)
        carb.settings = module("carb.settings", get_settings=lambda: self.settings)
        omni = module("omni"); omni.__path__ = []
        omni.ext = module("omni.ext", IExt=object)
        omni.usd = module("omni.usd", get_context=lambda: self.context, StageEventType=types.SimpleNamespace(CLOSING=1, CLOSED=2))
        omni.timeline = module("omni.timeline", TimelineEventType=types.SimpleNamespace(STOP=3),
            get_timeline_interface=lambda: types.SimpleNamespace(get_timeline_event_stream=lambda: self.timeline_stream))
        omni.kit = module("omni.kit"); omni.kit.__path__ = []
        omni.kit.app = module("omni.kit.app", get_app=lambda: self.app)
        xr = module("omni.kit.xr"); xr.__path__ = []
        module("omni.kit.xr.core", XRCore=types.SimpleNamespace(get_singleton=self.acquire_core),
            XRSettings=types.SimpleNamespace(get_singleton=self.acquire_settings))
        system = module("omni.kit.xr.system", openxr=types.SimpleNamespace(get_session_handle=lambda: self.handle))
        xr.system = system
        module("pxr", UsdGeom=types.SimpleNamespace(Camera=object, Xform=type, GetStageMetersPerUnit=lambda stage: self.units))
        module("llm_pda_simulator.omniverse_world_adapter", load_scene_interface_manifest=self.load_contract)
        with patch.dict(sys.modules, modules):
            spec = importlib.util.spec_from_file_location("task28_meta_adapter", SOURCE)
            extension = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(extension)
            real_loader = extension.load_migration
            def fake_runtime_loader():
                contract = real_loader()
                contract.runtime_identity = lambda: self.runtime_identity
                return contract
            extension.load_migration = fake_runtime_loader
            yield extension

    def activate_output(self, instance):
        instance.start_viewing()
        self.core.display = True
        instance._on_update(None)


class MetaXRSimulatorTests(unittest.TestCase):
    @contextmanager
    def launch_fixture(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            kit = root / "release"
            for name in ("kit", "exts", "extscache"):
                (kit / name).mkdir(parents=True)
            (kit / "kit/kit.exe").write_bytes(b"not executable")
            meta = root / "meta"
            meta.mkdir()
            (meta / "SIMULATOR.dll").write_bytes(b"not a runtime")
            manifest = meta / "meta_openxr_simulator.json"
            manifest.write_text(json.dumps({"file_format_version": "1.0.0", "runtime": {
                "name": "Meta OpenXR Simulator", "library_path": "SIMULATOR.dll"}}))
            yield kit, manifest

    def test_launcher_reuses_protected_xr_prefix(self):
        kit = Path("unused-release")
        baseline = launch_simulator.build_command(kit, "xr")
        desktop = launch_simulator.build_command(kit, "desktop")
        command = launcher.build_command(kit, MANIFEST)
        self.assertEqual(command[:len(baseline)], baseline)
        self.assertEqual([command[i + 1] for i, arg in enumerate(command) if arg == "--enable"],
                         ["llm_pda.simulator", "llmpda.xr.meta_simulator"])
        self.assertIn("--/llmpda/xr/meta/autoStart=false", command)
        explicit = launcher.build_command(kit, MANIFEST, start_viewing=True)
        self.assertIn("--/llmpda/xr/meta/autoStart=true", explicit)
        self.assertEqual(command.count("--/xr/persistence/enabled=false"), 1)
        self.assertEqual(explicit.count("--/xr/persistence/enabled=false"), 1)
        self.assertFalse(any(arg.startswith("--/xr/persistence/") for arg in desktop))
        self.assertEqual(launch_simulator.build_command(kit, "desktop"), desktop)
        for word in ("cloudxr-webrtc", "llmpda.xr.streaming", "asyncInit", "ecoMode", "renderer", "force"):
            self.assertFalse(any(word in arg for arg in command[len(baseline):]), word)

    def test_child_environment_isolation(self):
        parent = {"PATH": "existing", "SECRET": "hidden", "XR_RUNTIME_JSON": "prior-runtime",
                  "OMNICLIENT_HUB_MODE": "prior-hub"}
        before = dict(parent)
        env = launcher.build_child_environment(Path("D:/MetaXR/meta_openxr_simulator.json"), parent)
        self.assertEqual(parent, before)
        self.assertEqual({key for key in env if env[key] != parent[key]}, {"XR_RUNTIME_JSON", "OMNICLIENT_HUB_MODE"})
        self.assertEqual(env["XR_RUNTIME_JSON"], str(Path("D:/MetaXR/meta_openxr_simulator.json").resolve()))
        self.assertEqual(env["OMNICLIENT_HUB_MODE"], "disabled")
        for result, expected in ((7, 7), (KeyboardInterrupt(), 130)):
            process = types.SimpleNamespace(wait=lambda: result)
            if isinstance(result, BaseException):
                def interrupted(): raise KeyboardInterrupt()
                process.wait = interrupted
            with patch.object(launcher.subprocess, "Popen", return_value=process) as popen, patch("sys.stderr", new_callable=io.StringIO):
                self.assertEqual(launcher.launch(["fake-kit"], env), expected)
                self.assertEqual(popen.call_args.kwargs, {"cwd": str(ROOT.resolve()), "env": env, "shell": False})
            self.assertEqual(parent, before)
        with patch.object(launcher.subprocess, "Popen", side_effect=OSError("start failed")):
            with self.assertRaises(OSError): launcher.launch(["fake-kit"], env)
        self.assertEqual(parent, before)
        self.assertNotIn("kill", inspect_names(launcher.__file__))
        self.assertNotIn("terminate", inspect_names(launcher.__file__))

    def test_dry_run_and_missing_runtime_fail_closed(self):
        with self.launch_fixture() as (kit, manifest):
            args = ["--kit-root", str(kit), "--runtime-manifest", str(manifest), "--dry-run"]
            with patch.object(launcher.subprocess, "Popen", side_effect=AssertionError("process forbidden")), \
                    patch("sys.stdout", new_callable=io.StringIO) as output:
                self.assertEqual(launcher.main(args), 0)
                dry = json.loads(output.getvalue())
                self.assertEqual(set(dry["environment_overrides"]), {"XR_RUNTIME_JSON", "OMNICLIENT_HUB_MODE"})
                self.assertIn("--/llmpda/xr/meta/autoStart=false", dry["argv"])
                self.assertEqual(dry["argv"].count("--/xr/persistence/enabled=false"), 1)
                output.seek(0); output.truncate()
                self.assertEqual(launcher.main(args + ["--start-viewing"]), 0)
                explicit = json.loads(output.getvalue())
                self.assertEqual(explicit["argv"].count("--/xr/persistence/enabled=false"), 1)
                valid = manifest.read_text()
                for text in ("{broken", "[]", '{"file_format_version":"wrong"}',
                             valid.replace("Meta OpenXR Simulator", "Different runtime"),
                             valid.replace("SIMULATOR.dll", "missing.dll")):
                    manifest.write_text(text)
                    with patch("sys.stderr", new_callable=io.StringIO):
                        self.assertEqual(launcher.main(args), 1)
                manifest.unlink()
                with patch("sys.stderr", new_callable=io.StringIO): self.assertEqual(launcher.main(args), 1)
            # Missing or changed helper fails before Popen; all other inputs pass.
            with patch.object(launcher.launch_simulator, "validate_paths"), \
                    patch.object(launcher, "validate_runtime_manifest", return_value=manifest), \
                    patch.object(Path, "is_file", return_value=True):
                with self.assertRaises(OSError): launcher.validate_inputs(kit, manifest, MANIFEST, repo_root=kit)
                helper = kit / launcher.HELPER_RELATIVE
                helper.parent.mkdir(parents=True)
                helper.write_text("changed helper")
                with self.assertRaisesRegex(ValueError, "helper changed"):
                    launcher.validate_inputs(kit, manifest, MANIFEST, repo_root=kit)

    def test_helper_reuse_without_streaming_activation(self):
        h = Harness()
        before = {name for name in sys.modules if name.startswith("llmpda_xr_streaming")}
        with h.loaded() as extension:
            helper = extension.load_driver_helper()
            self.assertEqual(Path(helper.__file__), ROOT / launcher.HELPER_RELATIVE)
            self.assertEqual(helper.__name__, "_llmpda_meta_driver_view")
            self.assertEqual(before, {name for name in sys.modules if name.startswith("llmpda_xr_streaming")})
            role = types.SimpleNamespace(role_id="ego.camera", actor_kind="camera", path="/Driver")
            contract = types.SimpleNamespace(roles=(role,), root_layer="source.usda", meters_per_unit=.01)
            source_root = ROOT / "scenes/source.usda"
            call = lambda c=contract, root=source_root, units=.01, exists=True, matrix=IDENTITY: helper.resolve_driver_role(
                c, str(root), units, lambda path: exists, lambda path: matrix, manifest_directory=ROOT / "scenes")
            self.assertEqual(call()[0], "/Driver")
            invalid_roles = ((), (role, role), (types.SimpleNamespace(role_id="ego.camera", actor_kind="ego", path="/Ego"),))
            for roles in invalid_roles:
                with self.assertRaises(ValueError): call(c=types.SimpleNamespace(roles=roles, root_layer="source.usda", meters_per_unit=.01))
            for kwargs in ({"root": ROOT / "different.usda"}, {"units": 1.}, {"units": float("nan")},
                           {"exists": False}, {"matrix": translated(float("inf"))}):
                with self.assertRaises(ValueError): call(**kwargs)
            with self.assertRaises(OSError): extension.load_driver_helper(ROOT / "absent-task3-helper.py")
            with tempfile.TemporaryDirectory() as directory:
                changed = Path(directory) / "driver_view.py"
                changed.write_text("raise AssertionError('must not execute')")
                with self.assertRaisesRegex(ValueError, "helper changed"): extension.load_driver_helper(changed)

    def test_transient_profile_settings_and_native_readbacks(self):
        async def run(layout):
            h = Harness(layout)
            with h.loaded() as extension:
                instance = extension.MetaSimulatorExtension(); instance.on_startup("settings")
                self.assertTrue(instance.start_viewing())
                expected = {"/xr/persistence/enabled": False, "/xr/system/openxr/runtime": "system"}
                for key, value in extension.VR_VALUES.items():
                    token = GUI_TOKEN if key == "gui/layers" else ("profile/persistent/" + key, "vr")
                    path = "/xr/profile/vr/scale/value" if key == "scale/value" else h.native_locations[token]
                    expected[path] = value
                self.assertEqual(len(expected), 19)
                self.assertEqual(set(instance._owned), set(expected))
                locations = [event for event in h.order if event.startswith("location:")]
                self.assertEqual(len(locations), 17)
                self.assertIn("location:" + repr(GUI_TOKEN), locations)
                self.assertNotIn("location:" + repr(("profile/persistent/gui/layers", "vr")), locations)
                self.assertNotIn("location:" + repr(("profile/persistent/scale/value", "vr")), locations)
                first_write = next(i for i, value in enumerate(h.order) if value.startswith("set:"))
                self.assertTrue(all(i < first_write for i, value in enumerate(h.order) if value.startswith("location:")))
                for path, value in expected.items():
                    self.assertEqual(h.settings.get(path), None if value == [] else value, path)
                for key in extension.OVERRIDE_KEYS:
                    token = ("profile/persistent/" + key, "vr")
                    self.assertLess(h.order.index("set:" + h.native_locations[token]), h.order.index("read:" + repr(token)))
                    self.assertLess(h.order.index("read:" + repr(token)), h.order.index("enable"))
                self.assertFalse(any("renderer" in path or "async" in path or "eco" in path for path in instance._owned))
                await instance.stop_viewing()
                tokens = ["persistent/system/openxr/runtime", ("profile/persistent/system/display", "vr")]
                tokens += [("profile/persistent/" + key, "vr") for key in extension.OVERRIDE_KEYS]
                for token in tokens:
                    for wrong in (None, True, 0, "False"):
                        h.getter_overrides[token] = wrong
                        count = h.core.enables
                        with self.assertRaises(RuntimeError): instance.start_viewing()
                        self.assertEqual(h.core.enables, count, "Getter disagreement must precede enable")
                        await instance._stop_task
                        self.assertEqual(instance._owned, {})
                    h.getter_overrides.clear()
                h.core.prefix = "/persistent/xr/profile/vr/"
                before = copy.deepcopy(h.settings.values)
                with self.assertRaisesRegex(RuntimeError, "transient"): instance.start_viewing()
                self.assertIsNone(instance._stop_task)
                self.assertEqual(h.settings.values, before)
                h.core.prefix = "/xr/profile/vr/"
                # Every fixed token has its own exact finite path whitelist.
                # The persistent-flat layout reproduces the independently
                # observed lateFalse defect and must not be written.
                original_locations = dict(h.native_locations)
                for token, location in original_locations.items():
                    key = "system/openxr/runtime" if token == RUNTIME_TOKEN else (
                        "gui/layers" if token == GUI_TOKEN else token[0].removeprefix("profile/persistent/"))
                    invalid = [None, True, 0, [], {}, "", "/persistent/xr/" + key,
                               "/defaults/xr/" + key, "/World/" + key, "/user/xr/" + key,
                               "/xr/profile/ar/" + key, "/xr//" + key,
                               "/xr/../" + key, "/xr/" + key + "/", "/xr/other/" + key]
                    if token == RUNTIME_TOKEN: invalid.append("/xr/profile/vr/system/openxr/runtime")
                    for wrong in invalid:
                        h.native_locations[token] = wrong
                        before = copy.deepcopy(h.settings.values)
                        enable_count, start = h.core.enables, len(h.order)
                        with self.assertRaisesRegex(RuntimeError, "Unapproved native"): instance.start_viewing()
                        self.assertEqual(h.settings.values, before)
                        self.assertEqual(instance._owned, {})
                        self.assertEqual(h.core.enables, enable_count)
                        self.assertFalse(any(v.startswith("set:") for v in h.order[start:]))
                        self.assertIsNone(instance._stop_task)
                    h.native_locations[token] = location
                # An alias/collision to another fixed control is rejected even
                # when the other target is itself a valid transient location.
                token = ("profile/persistent/alphaBlend/mode", "vr")
                h.native_locations[token] = h.native_locations[("profile/persistent/system/display", "vr")]
                before = copy.deepcopy(h.settings.values)
                with self.assertRaises(RuntimeError): instance.start_viewing()
                self.assertEqual(h.settings.values, before)
                h.native_locations = dict(original_locations)
                # If another owner changes persistence after startup, refuse
                # before constructing a new profile or doing control writes.
                h.settings.values["/xr/persistence/enabled"] = True
                profile_count = h.profile_acquisitions
                with self.assertRaisesRegex(RuntimeError, "exactly False"): instance.start_viewing()
                self.assertEqual(h.profile_acquisitions, profile_count)
                self.assertEqual(instance._owned, {})
                h.settings.values["/xr/persistence/enabled"] = False
                h.core.enabled = True
                count = h.core.enables
                with self.assertRaisesRegex(RuntimeError, "external"): instance.start_viewing()
                self.assertEqual(count, h.core.enables)
                self.assertEqual(instance._owned, {})
                h.core.enabled = False
                instance.on_shutdown()
                self.assertIsNone(extension.get_active_instance())
        for layout in ("profile", "flat"):
            asyncio.run(run(layout))
        # Exact startupFalse must precede acquisition, not just profile writes.
        for wrong in (True, None, 0, 1, "False", []):
            h = Harness()
            h.settings.values["/xr/persistence/enabled"] = wrong
            with h.loaded() as extension:
                with self.assertRaisesRegex(RuntimeError, "before native acquisition"):
                    extension.MetaSimulatorExtension().on_startup("bad startup persistence")
                self.assertEqual((h.core_acquisitions, h.settings_acquisitions, h.profile_acquisitions), (0, 0, 0))
                self.assertEqual(h.subscriptions, [])
                self.assertFalse(any(v.startswith("set:") for v in h.order))
                self.assertIsNone(extension.get_active_instance())

    def test_native_calibration_and_driver_isolation(self):
        async def run():
            h = Harness()
            with h.loaded() as extension:
                instance = extension.MetaSimulatorExtension(); instance.on_startup("calibration")
                instance.start_viewing()
                h.handle = 0
                instance._on_update(None)  # Profile enabled alone is not native readiness.
                self.assertEqual(h.core.teleports, [])
                h.core.display = True; h.handle = 0; instance._on_update(None)
                self.assertEqual(h.core.teleports, [])
                h.handle = 10; head = h.core.head; h.core.head = None; instance._on_update(None)
                self.assertEqual(h.core.teleports, [])
                h.core.head = head; h.pose.validity_flags = 1; instance._on_update(None)
                self.assertEqual(h.core.teleports, [])
                h.core.display = False
                h.pose.validity_flags = 3; instance._on_update(None)
                self.assertEqual(h.core.teleports, [(h.ego_path, IDENTITY)])
                self.assertEqual(instance.get_status()["calibration_count"], 0,
                                 "Initialization before display is not output confirmation")
                h.core.display = True; instance._on_update(None)
                self.assertEqual(h.core.teleports, [(h.ego_path, IDENTITY)])
                h.driver_matrix = translated(500)
                h.pose.pose_matrix = translated(.2); instance._on_update(None)
                h.pose.validity_flags = 0; instance._on_update(None)
                h.pose.validity_flags = 3; instance._on_update(None)
                self.assertEqual(len(h.core.teleports), 1, "Head/driver change or validity loss must not recenter")
                self.assertEqual(instance.get_status()["calibration_count"], 1)
                self.assertEqual(h.loader_calls, 1, "No manifest filesystem reread per frame")
                status = instance.get_status(); status["owned_settings"].clear()
                self.assertEqual(len(instance._owned), 19)
                instance.on_shutdown(); await instance._stop_task
            names = inspect_names(SOURCE)
            for forbidden in ("Set", "SetEditTarget", "RemovePrim", "Save", "Export", "start_trial", "reset_trial", "abort_trial", "SetPositionCommand"):
                self.assertNotIn(forbidden, names)
            tree = ast.parse(SOURCE.read_text())
            imports = [node.module for node in ast.walk(tree) if isinstance(node, ast.ImportFrom)]
            self.assertNotIn("llmpda_xr_streaming", imports)
        asyncio.run(run())

    def test_initial_driver_view_precedes_output_readiness_once(self):
        async def run():
            h = Harness()
            with h.loaded() as extension:
                instance = extension.MetaSimulatorExtension(); instance.on_startup("initial readiness")
                instance.start_viewing()
                self.assertEqual(instance.get_status()["status"], "initializing")
                head = h.core.head
                for field, value in (("enabled", False), ("viewport", False),
                                     ("handle", 0), ("handle", -1), ("handle", True),
                                     ("handle", 10.0), ("handle", "10"), ("head", None),
                                     ("flags", 0), ("flags", 1), ("flags", True),
                                     ("flags", 3.0), ("flags", "3"), ("flags", None)):
                    h.core.enabled = h.core.viewport = True
                    h.handle, h.core.head, h.pose.validity_flags = 10, head, 3
                    if field == "handle": h.handle = value
                    elif field == "flags": h.pose.validity_flags = value
                    else: setattr(h.core, field, value)
                    instance._on_update(None)
                    self.assertEqual(h.core.teleports, [], (field, value))
                    self.assertEqual(instance.get_status()["initial_view_attempt_count"], 0)
                    self.assertEqual(instance.get_status()["calibration_count"], 0)
                    self.assertIsNone(instance._stop_task)
                h.handle, h.core.head, h.pose.validity_flags = 10, head, 3
                h.core.schedule_check = lambda: self.assertEqual(
                    (instance.get_status()["owned_anchor"], instance.get_status()["initial_view_attempt_count"]),
                    (True, 1), "Ownership receipt must precede the native call")
                instance._on_update(None)
                status = instance.get_status()
                self.assertEqual((status["initial_view_count"], status["initial_view_attempt_count"],
                                  status["calibration_count"], status["output_confirmed"], status["status"]),
                                 (1, 1, 0, False, "waiting_output"))
                self.assertFalse(h.core.display, "Mock scheduling never proves output")
                for offset in (1., 50., 500.):
                    h.driver_matrix, h.pose.pose_matrix = translated(offset), translated(offset / 100)
                    instance._on_update(None)
                self.assertEqual(h.core.teleports, [(h.ego_path, IDENTITY)])
                self.assertEqual(h.loader_calls, 1)
                instance.on_shutdown(); await instance._stop_task
                self.assertIsNone(extension.get_active_instance())
        asyncio.run(run())

    def test_output_readiness_is_separate_from_initialization(self):
        async def run():
            h = Harness()
            with h.loaded() as extension:
                instance = extension.MetaSimulatorExtension(); instance.on_startup("independent output")
                instance.start_viewing(); instance._on_update(None)
                for flags in (0, 1, 3):
                    h.pose.validity_flags = flags; instance._on_update(None)
                    status = instance.get_status()
                    self.assertEqual((status["status"], status["calibration_count"], status["output_confirmed"]),
                                     ("waiting_output", 0, False))
                    self.assertEqual(len(h.core.teleports), 1)
                h.core.display = True; h.pose.validity_flags = 1; instance._on_update(None)
                self.assertFalse(instance.get_status()["output_confirmed"], "Output alone cannot invent valid head pose")
                h.pose.validity_flags = 3; instance._on_update(None)
                self.assertEqual((instance.get_status()["status"], instance.get_status()["calibration_count"]),
                                 ("viewing", 1))
                for flags in (0, 3, 1, 3):
                    h.pose.validity_flags = flags; h.pose.pose_matrix = translated(.3)
                    instance._on_update(None)
                self.assertEqual(len(h.core.teleports), 1)
                self.assertEqual(instance.get_status()["calibration_count"], 1)
                # Invalid current numeric pose still stops after initialization.
                h.pose.pose_matrix = translated(float("inf")); instance._on_update(None)
                self.assertTrue(instance.get_status()["runtime_error"])
                self.assertFalse(instance.get_status()["output_confirmed"])
                await instance._stop_task
                self.assertEqual(instance.get_status()["calibration_count"], 1)
                instance.on_shutdown()
        asyncio.run(run())

    def test_initialized_view_connection_loss_requires_explicit_restart(self):
        async def run():
            for loss in ("session", "zero", "head", "head replacement", "xr", "viewport", "output"):
                h = Harness()
                with h.loaded() as extension:
                    instance = extension.MetaSimulatorExtension(); instance.on_startup(loss)
                    instance.start_viewing(); instance._on_update(None)
                    head = h.core.head
                    confirmed = loss == "output"
                    if confirmed:
                        h.core.display = True; instance._on_update(None)
                    if loss == "session": h.handle = 11
                    elif loss == "zero": h.handle = 0
                    elif loss == "head": h.core.head = None
                    elif loss == "head replacement": h.core.head = types.SimpleNamespace(get_pose_desc=lambda: h.pose)
                    elif loss == "xr": h.core.enabled = False
                    elif loss == "viewport": h.core.viewport = False
                    else: h.core.display = False
                    instance._on_update(None)
                    pending = instance._stop_task
                    self.assertIsNotNone(pending, loss)
                    self.assertFalse(instance.get_status()["output_confirmed"])
                    self.assertFalse(instance.start_viewing())
                    await pending
                    self.assertEqual(len(h.core.teleports), 1)
                    self.assertEqual(h.core.detachments, 1)
                    h.handle, h.core.head, h.updates = 12, head, 0
                    h.core.display = True
                    instance._on_update(None)
                    self.assertEqual(h.core.enables, 1, "Loss must not auto-restart")
                    self.assertTrue(instance.start_viewing()); instance._on_update(None)
                    status = instance.get_status()
                    self.assertEqual((status["initial_view_attempt_count"], status["initial_view_count"],
                                      status["calibration_count"]), (2, 2, 2 if confirmed else 1))
                    self.assertEqual(len(h.core.teleports), 2)
                    instance.on_shutdown(); await instance._stop_task
                    self.assertTrue(all(s.releases == 1 for s in h.subscriptions))
        asyncio.run(run())

    def test_initial_view_failure_and_disable_clear_owned_anchor(self):
        async def run():
            for failure in ("partial schedule", "no output", "timeout", "disable", "detach", "cancel", "cancel-before-start"):
                h = Harness()
                with h.loaded() as extension:
                    h.settings.set(GUI, ["prior-gui"])
                    previous = copy.deepcopy(h.settings.values)
                    instance = extension.MetaSimulatorExtension(); instance.on_startup(failure)
                    instance.start_viewing()
                    h.core.schedule_error = failure == "partial schedule"
                    h.core.schedule_check = lambda: self.assertTrue(instance.get_status()["owned_anchor"])
                    instance._on_update(None)
                    status = instance.get_status()
                    self.assertEqual((status["initial_view_attempt_count"], status["initial_view_count"],
                                      status["calibration_count"]), (1, 0 if h.core.schedule_error else 1, 0))
                    self.assertTrue(status["owned_anchor"])
                    if h.core.schedule_error:
                        self.assertIn("partial scheduling", status["runtime_error"])
                        self.assertIsNotNone(instance._stop_task)
                    h.never_disable = failure in ("timeout", "disable", "cancel", "cancel-before-start")
                    h.core.disable_error = failure == "disable"
                    h.core.detach_error = failure == "detach"
                    # External settings changes must survive both ordinary and
                    # failed teardown. Other owned values remain until inactive.
                    external_path = "/xr/profile/vr/tooltips/visible"
                    h.settings.set(external_path, "external-owner")
                    instance.on_shutdown(); pending = instance._stop_task
                    if failure.startswith("cancel"):
                        if failure == "cancel": await asyncio.sleep(0)
                        pending.cancel()
                        with self.assertRaises(asyncio.CancelledError): await pending
                    else: await pending
                    if failure in ("timeout", "disable", "detach", "cancel", "cancel-before-start"):
                        self.assertEqual(instance.get_status()["status"], "failed")
                        self.assertTrue(instance.get_status()["owned_anchor"])
                        self.assertEqual(len(instance.get_status()["owned_settings"]), 19)
                        self.assertEqual(h.core.detachments, 0)
                        self.assertIs(extension.get_active_instance(), instance)
                        self.assertIsNone(h.settings.get(GUI))
                        with self.assertRaises(RuntimeError): extension.MetaSimulatorExtension().on_startup("retained guard")
                        h.never_disable = h.core.disable_error = h.core.detach_error = False
                        h.updates = 0
                        await instance.stop_viewing("explicit failed-initialization cleanup retry")
                    self.assertEqual(h.core.detachments, 1)
                    self.assertLess(h.order.index("disable"), h.order.index("detach"))
                    self.assertEqual(instance.get_status()["owned_settings"], {})
                    self.assertFalse(instance.get_status()["owned_anchor"])
                    self.assertFalse(instance.get_status()["output_confirmed"])
                    self.assertEqual(h.settings.get(external_path), "external-owner")
                    for path, value in previous.items():
                        if path != external_path: self.assertEqual(h.settings.get(path), value)
                    expected = {**previous, external_path: "external-owner"}
                    self.assertEqual(h.settings.values, expected, "All nineteen owned controls must restore or preserve external ownership")
                    self.assertIsNone(extension.get_active_instance())
                    self.assertTrue(all(s.releases == 1 for s in h.subscriptions))
                    self.assertEqual(len(h.core.teleports), 1, "Partial scheduling never retries")
        asyncio.run(run())

    def test_loss_stage_stop_and_reenable(self):
        async def run():
            for loss in ("display", "session", "head", "replacement", "role", "units", "closing", "closed", "timeline"):
                h = Harness()
                with h.loaded() as extension:
                    instance = extension.MetaSimulatorExtension(); instance.on_startup(loss)
                    h.activate_output(instance)
                    self.assertFalse(instance.start_viewing())
                    old_stage, old_head, old_camera = h.stage, h.core.head, h.camera
                    if loss == "display": h.core.display = False
                    elif loss == "session": h.handle = 11
                    elif loss == "head": h.core.head = None
                    elif loss == "replacement": h.stage = copy.copy(h.stage)
                    elif loss == "role": h.camera = None
                    elif loss == "units": h.units = 1.
                    if loss in ("closing", "closed"):
                        instance._on_stage(types.SimpleNamespace(type=1 if loss == "closing" else 2))
                    elif loss == "timeline": instance._on_timeline(types.SimpleNamespace(type=3))
                    else: instance._on_update(None)
                    pending = instance._stop_task
                    self.assertIsNotNone(pending, loss)
                    self.assertIs(instance.stop_viewing(), pending)
                    self.assertFalse(instance.start_viewing())
                    self.assertEqual(h.core.disables, 1)
                    await pending
                    h.stage, h.core.head, h.camera, h.units, h.handle = old_stage, old_head, old_camera, .01, 12
                    h.core.display = True; h.updates = 0
                    instance._on_update(None)
                    self.assertEqual(h.core.enables, 1, "Loss must never auto-restart")
                    self.assertTrue(instance.start_viewing()); instance._on_update(None)
                    self.assertEqual(len(h.core.teleports), 2)
                    self.assertEqual(instance.get_status()["calibration_count"], 2)
                    instance.on_shutdown(); pending = instance._stop_task
                    instance.on_shutdown(); self.assertIs(instance._stop_task, pending)
                    await pending
                    self.assertIsNone(extension.get_active_instance())
                    self.assertTrue(all(s.releases == 1 for s in h.subscriptions))
            # Invalid rigid head data stops safely; zero native calibration.
            h = Harness()
            with h.loaded() as extension:
                instance = extension.MetaSimulatorExtension(); instance.on_startup("invalid head")
                instance.start_viewing(); h.core.display = True
                h.pose.pose_matrix = translated(float("nan")); instance._on_update(None)
                await instance._stop_task
                self.assertEqual(h.core.teleports, [])
                instance.on_shutdown()
        asyncio.run(run())

    def test_teardown_ownership_and_startup_failure(self):
        async def run(layout):
            h = Harness(layout)
            with h.loaded() as extension:
                gui_path = h.native_locations[GUI_TOKEN]
                for stream in (h.update_stream, h.timeline_stream):
                    stream.fail = True
                    with self.assertRaisesRegex(RuntimeError, "partial subscription"):
                        extension.MetaSimulatorExtension().on_startup("partial startup")
                    self.assertIsNone(extension.get_active_instance())
                    self.assertTrue(all(s.releases == 1 for s in h.subscriptions))
                    stream.fail = False
                instance = extension.MetaSimulatorExtension(); instance.on_startup("ownership")
                self.assertEqual(len(instance._subscriptions), 3)
                with self.assertRaises(RuntimeError): extension.MetaSimulatorExtension().on_startup("duplicate")
                override_paths = [h.native_locations[("profile/persistent/" + key, "vr")] for key in extension.OVERRIDE_KEYS]
                for prior in (None, [], ["controllers", "tooltips"]):
                    for path, value in zip(override_paths, (True, False, None)):
                        if value is None: h.settings.values.pop(path, None)
                        else: h.settings.set(path, value)
                    if prior is None: h.settings.values.pop(gui_path, None)
                    else: h.settings.set(gui_path, copy.deepcopy(prior))
                    previous_gui = copy.deepcopy(h.settings.get(gui_path))
                    h.updates = 0
                    h.activate_output(instance)
                    self.assertIsNone(instance._owned[gui_path], "Native empty-array normalization must be owned")
                    self.assertEqual(instance._previous[gui_path], previous_gui)
                    h.pending_checks = [lambda: self.assertIsNone(h.settings.get(gui_path)),
                                        lambda: [self.assertIs(h.settings.get(p), False) for p in override_paths]]
                    start = len(h.order)
                    pending = instance.stop_viewing()
                    self.assertIs(instance.stop_viewing("concurrent"), pending)
                    self.assertFalse(instance.start_viewing())
                    await pending
                    h.pending_checks.clear()
                    self.assertEqual(h.settings.get(gui_path), previous_gui)
                    self.assertIs(h.settings.get("/xr/persistence/enabled"), False, "Restore actual child priorFalse, never host/defaultTrue")
                    self.assertIs(h.settings.get(override_paths[0]), True)
                    self.assertIs(h.settings.get(override_paths[1]), False)
                    self.assertNotIn(override_paths[2], h.settings.values)
                    order = h.order[start:]
                    self.assertLess(order.index("disable"), order.index("detach"))
                    restoration = [i for i, value in enumerate(order) if value.startswith(("set:", "destroy:"))]
                    self.assertTrue(all(i > order.index("detach") for i in restoration))
                    self.assertEqual(instance._owned, {})
                # Snapshots cannot alias prior/requested/readback arrays; external owners win.
                h.settings.set(gui_path, ["prior-controller"])
                prior_reference = h.settings.get(gui_path)
                h.updates = 0; h.activate_output(instance)
                prior_reference.append("mutated-old-storage")
                self.assertEqual(instance._previous[gui_path], ["prior-controller"])
                h.settings.set(gui_path, ["external-ui"])
                mutable = h.native_locations[("profile/persistent/tools/layout", "vr")]
                requested = ["temporary"]
                instance._set(mutable, requested)
                requested.append("caller-edit")
                self.assertEqual(h.settings.get(mutable), ["temporary"])
                h.settings.get(mutable).append("external-owner")
                self.assertEqual(instance._owned[mutable], ["temporary"])
                locations = dict(h.native_locations)
                # After activation native mapping can change independently.
                # Teardown must restore exact originally owned raw paths, with
                # no recomputation or write into a newly persistent location.
                h.native_locations = {token: "/persistent/changed/" + str(i) for i, token in enumerate(locations)}
                location_queries = sum(v.startswith("location:") for v in h.order)
                await instance.stop_viewing()
                self.assertEqual(sum(v.startswith("location:") for v in h.order), location_queries)
                self.assertFalse(any(path.startswith("/persistent/changed/") for path in h.settings.values))
                h.native_locations = locations
                self.assertEqual(h.settings.get(gui_path), ["external-ui"])
                self.assertEqual(h.settings.get(mutable), ["temporary", "external-owner"])
                # Activation can fail after native enable; still disable before restoring.
                h.core.enable_error = True; h.updates = 0
                with self.assertRaisesRegex(RuntimeError, "partial activation"): instance.start_viewing()
                await instance._stop_task
                self.assertFalse(h.core.enabled); self.assertEqual(instance._owned, {})
                h.core.enable_error = False
                # A strict native getter failure after all raw writes must
                # restore the actual flat/profile target, including GUI list.
                h.settings.set(gui_path, ["prior-gui"])
                rejected_token = ("profile/persistent/alphaBlend/overrideStage", "vr")
                h.getter_overrides[rejected_token] = True
                count = h.core.enables
                with self.assertRaisesRegex(RuntimeError, "exactly false"): instance.start_viewing()
                self.assertEqual(h.core.enables, count)
                self.assertEqual(len(instance._owned), 19)
                await instance._stop_task
                self.assertEqual(h.settings.get(gui_path), ["prior-gui"])
                self.assertEqual(instance._owned, {})
                h.getter_overrides.clear()
                # Pending active shutdown holds singleton until all observers release.
                h.updates = 0; h.activate_output(instance)
                instance.on_shutdown(); pending = instance._stop_task
                instance.on_shutdown(); self.assertIs(instance._stop_task, pending)
                self.assertIs(extension.get_active_instance(), instance)
                self.assertTrue(all(s.releases == 0 for s in instance._subscriptions))
                with self.assertRaises(RuntimeError): extension.MetaSimulatorExtension().on_startup("pending shutdown")
                await pending
                self.assertIsNone(extension.get_active_instance())
                self.assertTrue(all(s.releases == 1 for s in h.subscriptions))
                replacement = extension.MetaSimulatorExtension(); replacement.on_startup("rerun")
                replacement.on_shutdown(); self.assertIsNone(extension.get_active_instance())
            # Bounded failure remains explicit, with anchor/settings retained while active.
            for failure in ("timeout", "disable", "detach", "cancel", "cancel-before-start"):
                h = Harness(layout)
                with h.loaded() as extension:
                    instance = extension.MetaSimulatorExtension(); instance.on_startup(failure)
                    h.activate_output(instance)
                    h.never_disable = failure in ("timeout", "disable", "cancel", "cancel-before-start")
                    h.core.disable_error = failure == "disable"
                    h.core.detach_error = failure == "detach"
                    instance.on_shutdown(); pending = instance._stop_task
                    if failure in ("cancel", "cancel-before-start"):
                        if failure == "cancel":
                            await asyncio.sleep(0)  # Enter finally-protected body.
                        pending.cancel()
                        with self.assertRaises(asyncio.CancelledError): await pending
                    else: await pending
                    self.assertEqual(instance.get_status()["status"], "failed")
                    self.assertTrue(instance._cleanup_error)
                    self.assertEqual(len(instance._owned), 19)
                    self.assertTrue(instance._anchor_owned)
                    self.assertEqual(h.core.detachments, 0)
                    self.assertIs(extension.get_active_instance(), instance, "Retained ownership blocks another adapter")
                    self.assertTrue(all(s.releases == 1 for s in h.subscriptions))
                    self.assertIsNone(instance._stop_task)
                    if failure in ("timeout", "disable"): self.assertEqual(h.updates, 300)
                    with self.assertRaisesRegex(RuntimeError, "owns"):
                        extension.MetaSimulatorExtension().on_startup("after failed teardown")
                    # Explicit retry, after the failed native boundary is resolved,
                    # can finish and release the ownership guard without callbacks.
                    h.never_disable = h.core.disable_error = h.core.detach_error = False
                    h.updates = 0
                    await instance.stop_viewing("explicit cleanup retry")
                    self.assertIsNone(extension.get_active_instance())
                    self.assertEqual(instance._owned, {})
                    self.assertFalse(instance._anchor_owned)
                    self.assertIsNone(instance._cleanup_error)
                    replacement = extension.MetaSimulatorExtension(); replacement.on_startup("after completed retry")
                    replacement.on_shutdown()
        for layout in ("profile", "flat"):
            asyncio.run(run(layout))

    def test_metric_stage_relative_scale_and_restoration(self):
        async def run(layout):
            h = Harness(layout)
            with h.loaded() as extension:
                instance = extension.MetaSimulatorExtension(); instance.on_startup("metric scale")
                relative_token = ("profile/persistent/scale/relative", "vr")
                factor_token = ("profile/persistent/scale/factor", "vr")
                relative_path = h.native_locations[relative_token]
                factor_path = h.native_locations[factor_token]
                value_path = "/xr/profile/vr/scale/value"
                for prior_kind in ("present", "absent", "external"):
                    h.updates = 0
                    previous_values = {relative_path: prior_kind == "external",
                                       factor_path: 2.75, value_path: 3.25}
                    for path, value in previous_values.items():
                        if prior_kind == "absent": h.settings.values.pop(path, None)
                        else: h.settings.set(path, value)
                    previous = copy.deepcopy(h.settings.values)
                    order_start = len(h.order)
                    h.activate_output(instance)
                    # Expectations are independent of production VR_VALUES.
                    self.assertIs(h.native_getter(relative_token), True)
                    self.assertIs(type(h.native_getter(relative_token)), bool)
                    self.assertEqual(h.native_getter(factor_token), 1.0)
                    self.assertIs(type(h.native_getter(factor_token)), float)
                    self.assertEqual(h.settings.get(value_path), 1.0)
                    self.assertIs(type(h.settings.get(value_path)), float)
                    self.assertEqual(len(instance.get_status()["owned_settings"]), 19)
                    order = h.order[order_start:]
                    for path in (relative_path, factor_path, value_path):
                        self.assertLess(order.index("set:" + path), order.index("enable"))
                    self.assertEqual(h.units, .01, "View scaling never changes source metres/unit")
                    expected = copy.deepcopy(previous)
                    if prior_kind == "external":
                        intervening = {relative_path: False, factor_path: 4.25, value_path: 5.5}
                        for path, value in intervening.items(): h.settings.set(path, value)
                        expected.update(intervening)
                    active = {p: copy.deepcopy(h.settings.get(p)) for p in (relative_path, factor_path, value_path)}
                    h.pending_checks = [lambda: self.assertEqual(
                        {p: h.settings.get(p) for p in active}, active,
                        "Owned or external scale values must remain through pending native disable")]
                    await instance.stop_viewing()
                    h.pending_checks.clear()
                    self.assertEqual(h.settings.values, expected,
                                     "Restore exact prior values/absence while preserving external changes")
                    self.assertEqual(instance.get_status()["owned_settings"], {})
                    self.assertFalse(instance.get_status()["owned_anchor"])
                self.assertEqual(len(h.core.teleports), 3, "Exactly one initial view per explicit activation")
                self.assertEqual(instance.get_status()["calibration_count"], 3)
                instance.on_shutdown()
                self.assertIsNone(extension.get_active_instance())
                self.assertTrue(all(s.releases == 1 for s in h.subscriptions))
        for layout in ("profile", "flat"):
            asyncio.run(run(layout))

    def test_moving_ego_anchor_retains_driver_camera_initial_view(self):
        async def run():
            h = Harness()
            h.ego_matrix, h.driver_matrix = translated(20.), translated(25.)
            initial_view = copy.deepcopy(h.driver_matrix)
            with h.loaded() as extension:
                instance = extension.MetaSimulatorExtension(); instance.on_startup("separate moving anchor")
                h.activate_output(instance)
                self.assertEqual(h.core.teleports, [(h.ego_path, initial_view)],
                                 "Native anchor is the declared ego Xform; initial view remains DriverCamera world")
                status = instance.get_status()
                self.assertEqual((status["driver_path"], status["anchor_path"]), (h.driver_path, h.ego_path))
                self.assertNotEqual(status["driver_path"], status["anchor_path"])
                for offset in (30., 50., 500.):
                    h.ego_matrix, h.driver_matrix = translated(offset), translated(offset + 5.)
                    h.pose.pose_matrix = translated(offset / 1000.)
                    ego_before, driver_before = copy.deepcopy(h.ego_matrix), copy.deepcopy(h.driver_matrix)
                    instance._on_update(None)
                    self.assertEqual((h.ego_matrix, h.driver_matrix), (ego_before, driver_before),
                                     "Head readiness must never write ego or Camera")
                self.assertEqual(h.core.teleports, [(h.ego_path, initial_view)])
                status = instance.get_status()
                self.assertEqual((status["initial_view_attempt_count"], status["initial_view_count"],
                                  status["calibration_count"]), (1, 1, 1))
                self.assertEqual(h.loader_calls, 1, "Resolve anchor in the existing stage-validation path")
                for forbidden in ("Set", "SetEditTarget", "RemovePrim", "Save", "Export",
                                  "apply_navigation_transform", "schedule_set_stage_anchor",
                                  "set_physical_to_virtual_world_transform", "set_world_transform"):
                    self.assertNotIn(forbidden, inspect_names(SOURCE))
                instance.on_shutdown(); await instance._stop_task
                self.assertIsNone(instance.get_status()["anchor_path"])
                self.assertIsNone(instance.get_status()["driver_path"])
                self.assertIsNone(extension.get_active_instance())
        asyncio.run(run())

    def test_moving_ego_anchor_rejects_invalid_role_or_hierarchy(self):
        async def run():
            for fault in ("duplicate", "missing role", "wrong kind", "missing path", "missing prim",
                          "inactive", "undefined", "non-Xform", "outside Camera", "nested Camera",
                          "nonfinite", "nonrigid"):
                h = Harness()
                ego_role = next(role for role in h.contract.roles if role.role_id == "ego")
                camera_role = next(role for role in h.contract.roles if role.role_id == "ego.camera")
                if fault == "duplicate": h.contract.roles += (copy.copy(ego_role),)
                elif fault == "missing role": h.contract.roles = tuple(r for r in h.contract.roles if r.role_id != "ego")
                elif fault == "wrong kind": ego_role.actor_kind = "camera"
                elif fault == "missing path": ego_role.path = None
                elif fault == "missing prim": h.ego = None
                elif fault == "inactive": h.ego.IsActive = lambda: False
                elif fault == "undefined": h.ego.IsDefined = lambda: False
                elif fault == "non-Xform": h.ego.IsA = lambda kind: False
                elif fault in ("outside Camera", "nested Camera"):
                    h.camera_parent = "/World" if fault == "outside Camera" else h.ego_path + "/Seat"
                    camera_role.path = h.driver_path = h.camera_parent + "/DriverCamera"
                elif fault == "nonfinite": h.ego_matrix = translated(float("nan"))
                else:
                    h.ego_matrix = [list(row) for row in IDENTITY]; h.ego_matrix[0][0] = 2.
                with h.loaded() as extension:
                    instance = extension.MetaSimulatorExtension(); instance.on_startup(fault)
                    previous = copy.deepcopy(h.settings.values)
                    with self.assertRaises(ValueError, msg=fault): instance.start_viewing()
                    self.assertEqual(h.core.enables, 0, fault)
                    self.assertEqual(h.core.teleports, [], fault)
                    self.assertEqual(h.settings.values, previous, fault)
                    self.assertEqual(instance.get_status()["owned_settings"], {})
                    self.assertIsNone(instance.get_status()["anchor_path"])
                    instance.on_shutdown()
                    self.assertIsNone(extension.get_active_instance())
                    self.assertTrue(all(s.releases == 1 for s in h.subscriptions))
            for fault in ("replaced source", "invalid live ego"):
                h = Harness()
                with h.loaded() as extension:
                    instance = extension.MetaSimulatorExtension(); instance.on_startup(fault)
                    h.activate_output(instance)
                    if fault == "replaced source": h.stage = copy.copy(h.stage)
                    else: h.ego_matrix = translated(float("inf"))
                    instance._on_update(None)
                    self.assertIsNotNone(instance._stop_task)
                    self.assertTrue(instance.get_status()["owned_anchor"])
                    self.assertEqual(len(instance.get_status()["owned_settings"]), 19)
                    self.assertEqual(h.core.detachments, 0, "Partial validation failure retains ownership until inactive")
                    await instance._stop_task
                    self.assertEqual(h.core.detachments, 1)
                    self.assertEqual(len(h.core.teleports), 1)
                    self.assertIsNone(instance.get_status()["anchor_path"])
                    instance.on_shutdown()
                    self.assertIsNone(extension.get_active_instance())
        asyncio.run(run())

    def test_late_stop_done_ignores_untracked_task_preserves_owned_failure(self):
        async def run():
            stale = types.SimpleNamespace(cancelled=lambda: True)
            # Actual teardown may already have removed all instance state.
            h = Harness()
            with h.loaded() as extension:
                bare = extension.MetaSimulatorExtension.__new__(extension.MetaSimulatorExtension)
                bare._stop_done(stale)
                self.assertEqual(vars(bare), {}, "Untracked callback must read no removed teardown fields")
                instance = extension.MetaSimulatorExtension(); instance.on_startup("late stale callback")
                h.activate_output(instance)
                for state in ("cleared", "removed", "different"):
                    if state == "removed": del instance._stop_task
                    else: instance._stop_task = None if state == "cleared" else types.SimpleNamespace(cancelled=lambda: False)
                    before = instance.get_status()
                    instance._stop_done(stale)
                    self.assertEqual(instance.get_status(), before)
                    self.assertEqual(h.core.detachments, 0)
                    self.assertTrue(all(s.releases == 0 for s in h.subscriptions))
                instance._stop_task = None
                instance.on_shutdown(); await instance._stop_task
                self.assertIsNone(extension.get_active_instance())
            for cancelled in (True, False):
                h = Harness()
                with h.loaded() as extension:
                    instance = extension.MetaSimulatorExtension(); instance.on_startup("owned unfinished callback")
                    h.activate_output(instance)
                    tracked = types.SimpleNamespace(cancelled=lambda: cancelled)
                    instance._stop_task, instance._stopping, instance._shutdown = tracked, True, True
                    instance._viewing = False
                    instance._stop_done(tracked)
                    self.assertIn("cancelled" if cancelled else "without releasing", instance.get_status()["cleanup_error"])
                    self.assertIsNone(instance._stop_task)
                    self.assertFalse(instance._stopping)
                    self.assertTrue(instance.get_status()["owned_anchor"])
                    self.assertEqual(len(instance.get_status()["owned_settings"]), 19)
                    self.assertEqual(h.core.detachments, 0)
                    self.assertIs(extension.get_active_instance(), instance)
                    self.assertFalse(instance.start_viewing())
                    with self.assertRaises(RuntimeError): extension.MetaSimulatorExtension().on_startup("owned failure guard")
                    self.assertTrue(all(s.releases == 1 for s in h.subscriptions))
                    h.updates = 0
                    await instance.stop_viewing("explicit owned cleanup retry")
                    self.assertEqual(h.core.detachments, 1)
                    self.assertEqual(instance.get_status()["owned_settings"], {})
                    self.assertIsNone(extension.get_active_instance())
        asyncio.run(run())

    def test_task2_entry_preservation(self):
        authority_path = ROOT / "docs/qa/evidence/TASK-0028/orchestrator/preservation_authority.json"
        authority = json.loads(authority_path.read_text(encoding="utf-8"))
        self.assertEqual(authority["task_id"], "TASK-0028")
        self.assertEqual(authority["expected_files"], 896)
        self.assertEqual(authority["snapshot_sha256"], "8bb3302b851fdd2362ba0b4b4afa755eb740d868663179236d2a2e024dfd5a02")
        raw = (ROOT / authority["snapshot_path"]).read_bytes()
        self.assertEqual(hashlib.sha256(raw).hexdigest(), authority["snapshot_sha256"])
        entries = json.loads(raw)
        self.assertEqual(len(entries), 896)
        self.assertEqual(len({str((ROOT / row["path"]).resolve()) for row in entries}), 896)
        for entry in entries:
            with self.subTest(path=entry["path"]):
                self.assertEqual(hashlib.sha256((ROOT / entry["path"]).read_bytes()).hexdigest(), entry["sha256"])


def inspect_names(path):
    return {node.attr for node in ast.walk(ast.parse(Path(path).read_text())) if isinstance(node, ast.Attribute)} | {
        node.id for node in ast.walk(ast.parse(Path(path).read_text())) if isinstance(node, ast.Name)}


if __name__ == "__main__":
    unittest.main()
