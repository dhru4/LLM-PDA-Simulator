"""Native Meta viewing adapter; owns no simulator commands or USD authoring."""
from __future__ import annotations

import asyncio
import copy
import hashlib
import importlib.util
from pathlib import Path
import time

import carb
import carb.settings
import omni.ext
import omni.kit.app
import omni.timeline
import omni.usd
from pxr import UsdGeom
from omni.kit.xr.core import XRCore, XRSettings
from omni.kit.xr.system import openxr

ROOT = Path(__file__).resolve().parents[3]
HELPER = ROOT / "app_exts/llmpda.xr.streaming/llmpda_xr_streaming/driver_view.py"
HELPER_SHA256 = "421ae0d60077a9a31895831b52bc981df6c25e3364bf2947f3e6791942b5203d"
OVERRIDE_KEYS = (
    "matteObject/overrideStage", "alphaBlend/overrideStage",
    "alphaBlend/translucencyAsOpacityOverride",
)
VR_VALUES = {
    "system/display": "OpenXR", "alphaBlend/mode": "opaque",
    "enableNavigationControls": False, "adjustForUserHeight": False,
    "controllers/visible": False, "tooltips/visible": False,
    "gui/layers": [], "tools/layout": "",
    "scale/value": 1.0, "scale/factor": 1.0, "scale/relative": True,
    "device/requestQuadviewMode": False, "device/requestARBlendMode": False,
    "device/requestTabletMode": False,
    **{key: False for key in OVERRIDE_KEYS},
}
MAX_STOP_UPDATES = 300
MAX_STOP_SECONDS = 30.0
_active_instance = None


def get_active_instance():
    """Read-only service lookup for local developer validation."""
    return _active_instance


def load_driver_helper(path=HELPER):
    """Private file-spec load of the pinned pure helper, without its IExt package.

    Compile the verified bytes in the file-spec module to avoid writing a bytecode
    cache inside the preserved Task2 checkout.
    """
    path = Path(path).resolve()
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != HELPER_SHA256:
        raise ValueError("Preserved Task2 driver helper changed")
    spec = importlib.util.spec_from_file_location("_llmpda_meta_driver_view", path)
    if spec is None or spec.loader is None:
        raise ValueError("Cannot load preserved driver helper")
    module = importlib.util.module_from_spec(spec)
    exec(compile(data, str(path), "exec"), module.__dict__)
    return module


def load_migration():
    """Load the pure migration contract without activating any extension."""
    path = ROOT / "tools/launch_kit1103.py"
    spec = importlib.util.spec_from_file_location("_llmpda_meta_migration", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class MetaSimulatorExtension(omni.ext.IExt):
    def get_status(self):
        """Detached adapter ownership state; no claim of rendered stereo."""
        return {
            "viewing": self._viewing, "stopping": self._stopping,
            "shutdown": self._shutdown, "cleanup_error": self._cleanup_error,
            "calibration_count": self._output_count,
            "initial_view_count": self._calibration.count,
            "initial_view_attempt_count": self._initial_view_attempt_count,
            "output_confirmed": self._output_confirmed,
            "driver_path": self._path, "anchor_path": self._anchor_path,
            "subscription_count": len(self._subscriptions),
            "owned_anchor": self._anchor_owned, "owned_profile": self._profile_owned,
            "owned_settings": copy.deepcopy(self._owned),
            "runtime_guard": copy.deepcopy(self._runtime_guard), "runtime_error": self._runtime_error,
            "status": ("failed" if self._cleanup_error else "stopping" if self._stopping
                       else ("viewing" if self._output_confirmed else "waiting_output"
                             if self._calibration.calibrated else "initializing")
                       if self._viewing else "idle"),
        }

    def on_startup(self, ext_id):
        global _active_instance
        if _active_instance is not None:
            raise RuntimeError("Previous Meta adapter still owns callbacks/teardown")
        self._subscriptions = []
        self._previous, self._owned = {}, {}
        self._viewing = self._stopping = self._shutdown = False
        self._start_requested = self._profile_owned = self._anchor_owned = False
        self._stop_task = None
        self._cleanup_error = None
        self._output_confirmed = False
        self._output_count = self._initial_view_attempt_count = 0
        self._runtime_guard, self._runtime_error = None, None
        self._stage = self._manifest = self._contract = self._path = self._anchor_path = None
        _active_instance = self
        try:
            self._helper = load_driver_helper()
            self._calibration = self._helper.Calibration()
            self._app = omni.kit.app.get_app()
            self._settings = carb.settings.get_settings()
            if self._settings.get("/xr/persistence/enabled") is not False:
                raise RuntimeError("Startup XR persistence must be exactly False before native acquisition")
            self._migration = load_migration()
            self._provenance = self._migration.load_provenance()
            self._validate_runtime(verify_configs=True)
            self._core = XRCore.get_singleton()
            self._xr_settings = XRSettings.get_singleton()
            self._subscriptions.append(omni.usd.get_context().get_stage_event_stream()
                .create_subscription_to_pop(self._on_stage, name="llmpda.xr.meta.stage"))
            self._subscriptions.append(self._app.get_update_event_stream()
                .create_subscription_to_pop(self._on_update, name="llmpda.xr.meta.update"))
            self._subscriptions.append(omni.timeline.get_timeline_interface().get_timeline_event_stream()
                .create_subscription_to_pop(self._on_timeline, name="llmpda.xr.meta.stop"))
            self._start_requested = self._settings.get("/llmpda/xr/meta/autoStart") is True
            self._log("idle", "VR off; explicit local viewing activation required")
        except Exception:
            self._shutdown = True
            self._release_observers()
            raise

    def _log(self, state, detail):
        carb.log_info(f"[LLMPDA Meta view] {state}: {detail}")

    def _failure(self, detail):
        self._cleanup_error = str(detail)
        carb.log_error(f"[LLMPDA Meta view] cleanup failure: {detail}")

    def _set(self, path, value):
        if path not in self._previous:
            self._previous[path] = copy.deepcopy(self._settings.get(path))
        self._settings.set(path, copy.deepcopy(value))
        self._owned[path] = copy.deepcopy(self._settings.get(path))

    def _validate_runtime(self, *, verify_configs=False):
        self._runtime_guard = self._migration.validate_live_runtime(
            self._app, self._settings, self._provenance, verify_configs=verify_configs)

    def _setting_plan(self):
        """Resolve every fixed native token before any control write.

        Python profile prefixes do not establish native setting locations.
        Only exact token-specific transient paths are authorized here.
        """
        if self._settings.get("/xr/persistence/enabled") is not False:
            raise RuntimeError("Startup XR persistence must remain exactly False")
        if self._core.get_profile("vr").get_persistent_path() != "/xr/profile/vr/":
            raise RuntimeError("VR settings prefix is not transient")
        runtime_path = self._xr_settings.get_setting_location("persistent/system/openxr/runtime")
        if not isinstance(runtime_path, str) or runtime_path != "/xr/system/openxr/runtime":
            raise RuntimeError(f"Unapproved native runtime location: {runtime_path!r}")
        plan = [("/xr/persistence/enabled", False), (runtime_path, "system")]
        for key, value in VR_VALUES.items():
            if key == "scale/value":
                # Retain r1's raw scale control, without inventing a native token.
                path = "/xr/profile/vr/scale/value"
            else:
                token = ("profile/gui/layers" if key == "gui/layers" else "profile/persistent/" + key, "vr")
                path = self._xr_settings.get_setting_location(token)
                allowed = {"/xr/" + key, "/xr/profile/vr/" + key}
                if not isinstance(path, str) or path not in allowed:
                    raise RuntimeError(f"Unapproved native VR location for {key}: {path!r}")
            plan.append((path, copy.deepcopy(value)))
        if len({path for path, _ in plan}) != len(plan):
            raise RuntimeError("Native settings plan contains colliding locations")
        return plan

    def _validate_stage(self, *, initial=False):
        stage = omni.usd.get_context().get_stage()
        if stage is None:
            raise ValueError("No source stage loaded")
        if initial:
            from llm_pda_simulator.omniverse_world_adapter import load_scene_interface_manifest
            value = self._settings.get("/llmpda/xr/meta/manifest")
            if not isinstance(value, str) or not value:
                raise ValueError("Explicit local scene-interface manifest required")
            manifest = Path(value).resolve()
            contract = load_scene_interface_manifest(manifest)
        else:
            manifest, contract = self._manifest, self._contract
            if stage != self._stage:
                raise ValueError("Source stage replaced during viewing")

        def camera_exists(path):
            prim = stage.GetPrimAtPath(path)
            return bool(prim and prim.IsActive() and prim.IsDefined() and prim.IsA(UsdGeom.Camera))

        path, matrix = self._helper.resolve_driver_role(
            contract, stage.GetRootLayer().realPath, UsdGeom.GetStageMetersPerUnit(stage),
            camera_exists, self._core.get_world_transform_matrix,
            manifest_directory=manifest.parent,
        )
        roles = [role for role in contract.roles if role.role_id == "ego"]
        if (len(roles) != 1 or roles[0].actor_kind != "ego"
                or not isinstance(roles[0].path, str) or not roles[0].path.startswith("/")):
            raise ValueError("Exactly one mapped ego Xform role is required")
        anchor_path = roles[0].path
        prim = stage.GetPrimAtPath(anchor_path)
        if not (prim and prim.IsActive() and prim.IsDefined() and prim.IsA(UsdGeom.Xform)):
            raise ValueError("ego anchor missing, inactive, undefined or not Xform")
        if str(stage.GetPrimAtPath(path).GetParent().GetPath()) != anchor_path:
            raise ValueError("ego.camera must be a direct child of the declared ego Xform")
        self._helper.rigid_matrix(self._core.get_world_transform_matrix(anchor_path))
        if not initial and anchor_path != self._anchor_path:
            raise ValueError("Source ego anchor role replaced during viewing")
        return stage, manifest, contract, path, matrix, anchor_path

    def start_viewing(self):
        """Local developer action; never starts/resets/aborts a trial."""
        if self._viewing or self._stopping or self._shutdown:
            return False
        if self._owned or self._anchor_owned or self._cleanup_error:
            raise RuntimeError("Previous Meta teardown failed; viewing remains blocked")
        self._validate_runtime()
        if self._core.is_xr_enabled():
            raise RuntimeError("An external XR profile is already active")
        stage, manifest, contract, path, _, anchor_path = self._validate_stage(initial=True)
        plan = self._setting_plan()
        try:
            for setting_path, value in plan:
                self._set(setting_path, value)
            if self._xr_settings.get_setting("persistent/system/openxr/runtime") != "system":
                raise RuntimeError("Native runtime getter does not resolve system")
            if self._xr_settings.get_setting(("profile/persistent/system/display", "vr")) != "OpenXR":
                raise RuntimeError("Native profile getter does not resolve OpenXR")
            for key in OVERRIDE_KEYS:
                if self._xr_settings.get_setting(("profile/persistent/" + key, "vr")) is not False:
                    raise RuntimeError(f"Native stage override is not exactly false: {key}")
            self._log("configured", repr({p: (type(v).__name__, v) for p, v in self._owned.items()}))
            self._stage, self._manifest, self._contract, self._path = stage, manifest, contract, path
            self._anchor_path = anchor_path
            self._calibration.clear()
            self._output_confirmed = False
            self._profile_owned = self._viewing = True
            self._core.request_enable_profile("vr")
            self._log("requested", f"system/OpenXR; driver={path}; waiting for native output")
            return True
        except Exception:
            self.stop_viewing("activation failed")
            raise

    def _on_stage(self, event):
        if int(event.type) in (int(omni.usd.StageEventType.CLOSING), int(omni.usd.StageEventType.CLOSED)):
            self._start_requested = False
            self.stop_viewing("source stage closed")

    def _on_timeline(self, event):
        if int(event.type) == int(omni.timeline.TimelineEventType.STOP):
            self._start_requested = False
            self.stop_viewing("local timeline STOP; fresh viewing activation required")

    def _anchor(self, path, matrix):
        # A native exception may follow partial scheduling. Keep the receipt
        # until native inactivity and detach are proved, without retrying.
        self._initial_view_attempt_count += 1
        self._anchor_owned = True
        self._core.schedule_teleport_to_view(self._anchor_path, matrix)

    def _on_update(self, event):
        if self._shutdown or self._stopping:
            return
        if self._start_requested and not self._viewing and omni.usd.get_context().get_stage() is not None:
            self._start_requested = False
            try:
                self.start_viewing()
            except Exception as exc:
                carb.log_error(f"[LLMPDA Meta view] activation rejected: {exc}")
        if not self._viewing:
            return
        try:
            self._validate_runtime()
            _, _, _, path, matrix, _ = self._validate_stage()
            device = self._core.get_input_device("/user/head")
            handle = openxr.get_session_handle()
            ready = (self._profile_owned and self._core.is_xr_enabled() is True
                     and self._core.is_xr_viewport_enabled() is True
                     and isinstance(handle, int) and not isinstance(handle, bool)
                     and handle > 0 and device is not None)
            connection = (handle, device) if ready else None
            if self._calibration.calibrated and connection != self._calibration.connection:
                self.stop_viewing("native XR/viewport/session/head lost; explicit restart required")
                return
            display = self._core.is_xr_display_enabled() is True
            if self._output_confirmed and not display:
                self.stop_viewing("native output lost; explicit restart required")
                return
            valid = False
            if connection is not None:
                pose = device.get_pose_desc()
                flags = pose.validity_flags
                valid = (isinstance(flags, int) and not isinstance(flags, bool)
                         and flags & 3 == 3)
                if valid:
                    self._helper.rigid_matrix(pose.pose_matrix)
            if self._calibration.observe(connection, valid, path, matrix, self._anchor):
                self._log("initialized", f"session={handle}; attempts={self._initial_view_attempt_count}; count={self._calibration.count}; driver={path}; anchor={self._anchor_path}")
            if self._calibration.calibrated and display and valid and not self._output_confirmed:
                self._output_confirmed = True
                self._output_count += 1
                self._log("calibrated", f"session={handle}; count={self._output_count}; driver={path}; anchor={self._anchor_path}; native output confirmed")
        except Exception as exc:
            self._runtime_error = str(exc)
            carb.log_error(f"[LLMPDA Meta view] invalid source/native view: {exc}")
            self.stop_viewing("source/native validation failed")

    def stop_viewing(self, reason="local exit"):
        """Return the single pending teardown task; completion must be observed."""
        if self._stopping:
            return self._stop_task
        self._start_requested = self._viewing = False
        self._output_confirmed = False
        if hasattr(self, "_calibration"):
            self._calibration.clear()
        if not self._owned and not self._profile_owned and not self._anchor_owned:
            if self._shutdown:
                self._release_observers()
            return None
        self._stopping = True
        self._cleanup_error = None
        if self._profile_owned:
            try:
                self._core.request_disable_profile()
            except Exception as exc:
                self._failure(f"native disable request failed: {exc}")
        self._stop_task = asyncio.ensure_future(self._finish_stop(reason))
        self._stop_task.add_done_callback(self._stop_done)
        return self._stop_task

    def _stop_done(self, task):
        # A task cancelled before its coroutine starts never reaches finally.
        if getattr(self, "_stop_task", None) is task:
            self._failure("native teardown cancelled before completion" if task.cancelled()
                          else "native teardown ended without releasing its pending state")
            self._stop_task = None
            self._stopping = False
            if self._shutdown:
                self._release_observers()

    async def _finish_stop(self, reason):
        try:
            deadline = time.monotonic() + MAX_STOP_SECONDS
            for _ in range(MAX_STOP_UPDATES):
                if not self._core.is_xr_enabled():
                    break
                remaining = deadline - time.monotonic()
                if remaining <= 0:
                    break
                await asyncio.wait_for(self._app.next_update_async(), timeout=remaining)
            if self._core.is_xr_enabled():
                raise RuntimeError("Native XR disable timeout; anchor/settings restoration withheld")
            self._profile_owned = False
            if self._anchor_owned:
                self._core.detach_stage_anchor()
                self._anchor_owned = False
            for path in list(self._owned):
                if self._settings.get(path) == self._owned[path]:
                    previous = self._previous[path]
                    if previous is None:
                        self._settings.destroy_item(path)
                    else:
                        self._settings.set(path, copy.deepcopy(previous))
                del self._owned[path]
                del self._previous[path]
            self._stage = self._contract = self._manifest = self._path = self._anchor_path = None
            if self._cleanup_error is None:
                self._log("stopped", reason)
        except asyncio.CancelledError:
            self._failure("native teardown task cancelled; completion unproven")
            raise
        except Exception as exc:
            self._failure(exc)
        finally:
            self._stopping = False
            self._stop_task = None
            if self._shutdown:
                self._release_observers()

    def _release_observers(self):
        global _active_instance
        remaining = []
        for subscription in self._subscriptions:
            try:
                subscription.unsubscribe()
            except Exception as exc:
                self._failure(f"observer release failed: {exc}")
                remaining.append(subscription)
        self._subscriptions = remaining
        # Failed native/anchor/settings ownership is an explicit guard, even
        # with zero callbacks. Only proved cleanup can permit another instance.
        if (not remaining and not self._owned and not self._profile_owned
                and not self._anchor_owned and _active_instance is self):
            _active_instance = None

    def on_shutdown(self):
        self._shutdown = True
        self.stop_viewing("extension shutdown; awaiting native inactive")
