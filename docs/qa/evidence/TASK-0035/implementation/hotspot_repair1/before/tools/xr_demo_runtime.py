"""Operator-only launcher controller. Existing Task7 modules retain all XR authority."""
from __future__ import annotations

import contextlib
import ctypes
import hashlib
import importlib.util
import io
import json
import os
from pathlib import Path
import secrets
import socket
import ssl
import subprocess
import sys
import threading
import time
from urllib.parse import urlsplit

if __package__:
    from . import xr_demo_lan as lan
    from . import xr_demo_hotspot as hotspot
else:
    import xr_demo_lan as lan
    import xr_demo_hotspot as hotspot

SCHEMA = "llmpda_xr_demo_launcher_v1"
SCHEMA_V2 = "llmpda_xr_demo_launcher_v2"
FIELDS = {"schema", "repo_root", "kit_root", "interface_template", "run_root",
          "websockets_path", "ca_certificate", "startup_timeout_seconds",
          "shutdown_timeout_seconds", "credential_seconds"}
FIELDS_V2 = FIELDS | {"network_mode", "mkcert_executable"}
RENDERER_RECEIPT = "docs/qa/evidence/TASK-0032/qa_cycle_18_post_abort_stable_exit_v1_resume1/package_manifest.json"
RENDERER_RECEIPT_SHA = "9b5c9f6493e896305d47a40943db85dfc050f5c8f41edc960201fa1d82e1f626"
RENDERER_FOLDER = Path("D:/ov/LLM-PDA-Simulator/logs/xr-task7-warning-runtime-qa15")
RENDERER_PACKAGE = "omni.kit.scene_view.xr-1.0.4+00c488ae.wx64.r.cp312"
ERRORS = {
    "profile": "Select a valid external launcher profile. See XR_DEMO_EXE.md.",
    "private_path": "Private setup must use physical absolute paths outside the repository.",
    "private_acl": "Private setup permissions must allow only this user, Administrators and SYSTEM.",
    "dependencies": "Pinned application, source or participant dependencies failed validation.",
    "templates": "Approved Task7 configuration templates are missing or invalid.",
    "tls": "TLS certificate, key, trusted CA, expiry or hostname validation failed.",
    "ports": "A configured HTTPS, WSS or native media port is already in use.",
    "busy": "A launcher lease exists. Close its owned application before another launch.",
    "cancelled": "Startup cancelled.",
    "child_exit": "The owned Omniverse application exited before readiness.",
    "native": "Omniverse scene, service, gateway or native media did not become ready.",
    "https": "HTTPS enrollment readiness failed trusted TLS validation.",
    "cleanup": "Owned application did not shut down cleanly. Close that application normally; private run retained.",
    "lan_unavailable": "No usable physical private IPv4 LAN found. Connect Ethernet or Wi-Fi on the participant network.",
    "lan_changed": "The selected LAN address changed during preparation. Start with a stable Ethernet or Wi-Fi connection.",
    "lan_templates": "Dynamic LAN requires approved LAN templates with one coherent HTTPS origin.",
    "lan_tool": "The external mkcert executable does not match the approved version and hash.",
    "lan_ca": "An existing private rootCA.pem and rootCA-key.pem are required and must remain unchanged.",
    "lan_certificate": "Private LAN certificate issuance failed. Check the external pinned tool and existing CA setup.",
    "hotspot_inactive": "Windows Mobile Hotspot is off or transitioning. Turn it on in Windows before launching the demo.",
    "hotspot_unavailable": "Windows Mobile Hotspot endpoint could not be verified. Keep the hotspot active; no other interface will be substituted.",
    "hotspot_ambiguous": "Multiple or inconsistent hotspot endpoints were reported. A unique active Windows hotspot is required.",
    "hotspot_changed": "The hotspot endpoint changed during preparation. Start with a stable active Windows hotspot.",
}


class LaunchError(Exception):
    def __init__(self, code):
        self.code = code
        super().__init__(ERRORS[code])


def strict_object(pairs):
    value = {}
    for key, item in pairs:
        if key in value:
            raise LaunchError("profile")
        value[key] = item
    return value


def read_json(path):
    path = Path(path)
    if path.stat().st_size > 1024 * 1024:
        raise LaunchError("profile")
    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=strict_object)


def physical_path(value, repo=None, *, directory=False):
    path = Path(value)
    if not path.is_absolute():
        raise LaunchError("private_path")
    for part in (path, *path.parents):
        if part.is_symlink() or (part.exists() and getattr(part.lstat(), "st_file_attributes", 0) & 0x400):
            raise LaunchError("private_path")
    if path.resolve() != path.absolute() or (repo is not None and path.resolve().is_relative_to(repo)):
        raise LaunchError("private_path")
    if not (path.is_dir() if directory else path.is_file()):
        raise LaunchError("private_path")
    return path


def private_acl(path):
    """Reject foreign allow ACEs; never alter ACLs or install trust at launch."""
    if os.name != "nt":
        if Path(path).stat().st_mode & 0o077:
            raise LaunchError("private_acl")
        return
    from ctypes import wintypes
    adv = ctypes.WinDLL("advapi32", use_last_error=True)
    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    pointer = ctypes.c_void_p
    adv.GetNamedSecurityInfoW.argtypes = [wintypes.LPWSTR, wintypes.DWORD, wintypes.DWORD,
                                        ctypes.POINTER(pointer), pointer, ctypes.POINTER(pointer), pointer, ctypes.POINTER(pointer)]
    adv.GetAce.argtypes = [pointer, wintypes.DWORD, ctypes.POINTER(pointer)]
    adv.ConvertSidToStringSidW.argtypes = [pointer, ctypes.POINTER(wintypes.LPWSTR)]
    kernel.LocalFree.argtypes = [pointer]
    owner, dacl, descriptor = pointer(), pointer(), pointer()
    if adv.GetNamedSecurityInfoW(str(path), 1, 5, ctypes.byref(owner), None, ctypes.byref(dacl), None, ctypes.byref(descriptor)):
        raise LaunchError("private_acl")
    def sid_text(sid):
        text = wintypes.LPWSTR()
        if not adv.ConvertSidToStringSidW(sid, ctypes.byref(text)):
            raise LaunchError("private_acl")
        try:
            return text.value
        finally:
            kernel.LocalFree(ctypes.cast(text, pointer))
    try:
        if not dacl:
            raise LaunchError("private_acl")
        allowed = {sid_text(owner), "S-1-5-18", "S-1-5-32-544"}
        # ACL header: revision, padding, size, ace count, padding.
        count = ctypes.c_ushort.from_address(dacl.value + 4).value
        if count > 128:
            raise LaunchError("private_acl")
        for index in range(count):
            ace = pointer()
            if not adv.GetAce(dacl, index, ctypes.byref(ace)):
                raise LaunchError("private_acl")
            kind = ctypes.c_ubyte.from_address(ace.value).value
            if kind == 0:  # ACCESS_ALLOWED_ACE
                if sid_text(pointer(ace.value + 8)) not in allowed:
                    raise LaunchError("private_acl")
            elif kind != 1:  # reject unhandled object/callback ACEs; deny ACE harmless
                raise LaunchError("private_acl")
    finally:
        kernel.LocalFree(descriptor)


def load_profile(path):
    try:
        value = read_json(path)
        if type(value) is not dict:
            raise LaunchError("profile")
        if value.get("schema") == SCHEMA:
            if set(value) != FIELDS:
                raise LaunchError("profile")
        elif value.get("schema") == SCHEMA_V2:
            if set(value) != FIELDS_V2 or value["network_mode"] not in {"dynamic_lan_ipv4", "windows_mobile_hotspot"}:
                raise LaunchError("profile")
        else:
            raise LaunchError("profile")
        for key, low, high in (("startup_timeout_seconds", 30, 300),
                               ("shutdown_timeout_seconds", 5, 60), ("credential_seconds", 60, 900)):
            if type(value[key]) is not int or not low <= value[key] <= high:
                raise LaunchError("profile")
        root = physical_path(value["repo_root"], directory=True)
        physical_path(value["kit_root"], directory=True)
        physical_path(value["websockets_path"], directory=True)
        for key in ("interface_template", "run_root", "ca_certificate"):
            private = physical_path(value[key], root, directory=key == "run_root")
            private_acl(private)
        private = physical_path(path, root)
        private_acl(private)
        if value["schema"] == SCHEMA_V2:
            try:
                lan.issuer_material(value, physical_path=physical_path, private_acl=private_acl)
            except lan.LanError as error:
                raise LaunchError(error.code) from None
        return value
    except LaunchError:
        raise
    except Exception:
        raise LaunchError("profile") from None


def import_originals(root, websockets_path):
    """File-based imports preserve original ROOT and provenance behavior when frozen."""
    root = Path(root)
    sys.path.insert(0, str(root / "tools"))
    sys.path.insert(0, str(websockets_path))
    os.environ["XR_GATEWAY_WEBSOCKETS_PATH"] = str(websockets_path)
    spec = importlib.util.spec_from_file_location("_xr_demo_original_launch", root / "tools/launch_xr_interface.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.verify()
    import websockets
    if websockets.__version__ != "12.0" or not Path(websockets.__file__).resolve().is_relative_to(Path(websockets_path).resolve()):
        raise LaunchError("dependencies")
    return module


def verify_renderer(root):
    receipt = Path(root) / RENDERER_RECEIPT
    if hashlib.sha256(receipt.read_bytes()).hexdigest() != RENDERER_RECEIPT_SHA:
        raise LaunchError("dependencies")
    value = read_json(receipt)
    package = RENDERER_FOLDER / RENDERER_PACKAGE
    if value["id"] != RENDERER_PACKAGE or Path(value["path"]) != package or Path(value["folder"]) != RENDERER_FOLDER or len(value["files"]) != 42:
        raise LaunchError("dependencies")
    actual = {p.relative_to(package).as_posix() for p in package.rglob("*") if p.is_file() and "__pycache__" not in p.parts}
    if actual != set(value["files"]):
        raise LaunchError("dependencies")
    for relative, expected in value["files"].items():
        path = physical_path(package / relative)
        if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
            raise LaunchError("dependencies")
    return RENDERER_FOLDER


def write_exclusive(path, value):
    with Path(path).open("x", encoding="utf-8") as stream:
        json.dump(value, stream, sort_keys=True, indent=2, allow_nan=False)
        stream.write("\n")


def create_private_run(path, repo):
    """Exclusive directory inheriting an already-admitted Windows private DACL."""
    path = Path(path)
    parent = physical_path(path.parent, Path(repo), directory=True)
    private_acl(parent)
    # Windows Python's special 0700 DACL uses OWNER RIGHTS rather than the owner's
    # literal SID. Default creation inherits the admitted parent instead; validate
    # the actual new ACL unchanged. POSIX still needs an explicit private mode.
    if os.name == "nt":
        path.mkdir()
    else:
        path.mkdir(mode=0o700)
    physical_path(path, Path(repo), directory=True)
    private_acl(path)


def reserve_ports(config, control):
    sockets = []
    try:
        for address, port in ((config["address"], config["port"]), (control["address"], control["port"]), ("127.0.0.1", 49100)):
            sock = socket.socket(socket.AF_INET6 if ":" in address else socket.AF_INET, socket.SOCK_STREAM)
            sockets.append(sock)
            if os.name == "nt":
                sock.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
            sock.bind((address, port))
    except OSError:
        raise LaunchError("ports") from None
    finally:
        for sock in sockets:
            sock.close()


def validate_tls(config, ca):
    server = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    server.minimum_version = ssl.TLSVersion.TLSv1_2
    server.load_cert_chain(config["certificate"], config["private_key"])
    client = ssl.create_default_context(cafile=str(ca))
    client.minimum_version = ssl.TLSVersion.TLSv1_2
    # Explicit finite TCP pair avoids Windows socketpair's unbounded accept.
    listener = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    listener.settimeout(3)
    right = None
    try:
        listener.bind(("127.0.0.1", 0)); listener.listen(1)
        right = socket.create_connection(listener.getsockname(), timeout=3)
        left, _ = listener.accept()
    except Exception:
        if right is not None:
            right.close()
        raise
    finally:
        listener.close()
    left.settimeout(3); right.settimeout(3)
    errors = []
    def handshake():
        try:
            with server.wrap_socket(left, server_side=True) as secured:
                secured.sendall(b"1")
                if secured.recv(1) != b"1":
                    raise LaunchError("tls")
        except Exception:
            errors.append(True)
        finally:
            left.close()
    worker = threading.Thread(target=handshake, daemon=True)
    worker.start()
    try:
        with client.wrap_socket(right, server_hostname=urlsplit("https://" + config["authority"]).hostname) as secured:
            if secured.recv(1) != b"1":
                raise LaunchError("tls")
            secured.sendall(b"1")
    finally:
        right.close(); worker.join(4)
    if worker.is_alive() or errors:
        raise LaunchError("tls")


def verified_request(address, authority, ca, *, enrollment=False):
    parsed = urlsplit("https://" + authority)
    context = ssl.create_default_context(cafile=str(ca))
    context.minimum_version = ssl.TLSVersion.TLSv1_2
    target = "127.0.0.1" if address == "0.0.0.0" else "::1" if address == "::" else address
    with socket.create_connection((target, parsed.port or 443), timeout=3) as raw:
        with context.wrap_socket(raw, server_hostname=parsed.hostname) as secured:
            if enrollment:
                secured.sendall(("GET /participant/enroll HTTP/1.1\r\nHost: " + authority + "\r\nConnection: close\r\n\r\n").encode("ascii"))
                result = bytearray()
                while b"\r\n\r\n" not in result and len(result) <= 8192:
                    chunk = secured.recv(1024)
                    if not chunk:
                        break
                    result.extend(chunk)
                if not result.startswith(b"HTTP/1.1 200 OK\r\n"):
                    raise LaunchError("https")


def sanitized_environment(env):
    env = dict(env)
    extraction = getattr(sys, "_MEIPASS", None)
    if extraction:
        env["PATH"] = os.pathsep.join(part for part in env.get("PATH", "").split(os.pathsep)
                                     if part and not Path(part).resolve().is_relative_to(Path(extraction).resolve()))
    return env


@contextlib.contextmanager
def child_dll_scope():
    if os.name != "nt" or not getattr(sys, "frozen", False):
        yield
        return
    dll = ctypes.WinDLL("kernel32", use_last_error=True)
    dll.SetDllDirectoryW.argtypes = [ctypes.c_wchar_p]
    if not dll.SetDllDirectoryW(None):
        raise LaunchError("dependencies")
    try:
        yield
    finally:
        if not dll.SetDllDirectoryW(getattr(sys, "_MEIPASS", None)):
            raise LaunchError("dependencies")


READINESS_BOOLS = ("stage_ready", "service_ready", "gateway_ready", "media_ready", "connected", "failed", "timeline_playing")


def read_status(path, run_id, pid, *, now=time.time):
    try:
        value = read_json(path)
        fields = {"run_id", "pid", "observed_at", "service_state", *READINESS_BOOLS}
        if set(value) != fields or value["run_id"] != run_id or type(value["pid"]) is not int or value["pid"] != pid:
            return None
        if any(type(value[key]) is not bool for key in READINESS_BOOLS):
            return None
        if type(value["observed_at"]) not in (int, float) or not 0 <= now() - value["observed_at"] <= 5:
            return None
        if value["service_state"] not in {"EMPTY", "LOADED", "VALIDATED", "PREFLIGHTED", "RESOLVED", "ARMED", "RUNNING", "FINALIZED", "ABORTED", "FAULTED", "UNKNOWN"}:
            return None
        return value
    except Exception:
        return None


class DemoController:
    """One owned Kit Popen and original HTTPS owner. No trial-control API."""
    def __init__(self, notify=lambda state, facts: None, *, popen=subprocess.Popen, wall=time.time):
        self.notify, self.popen, self.wall = notify, popen, wall
        self.cancel = threading.Event()
        self.child = self.server = self.run = self.lease = None
        self.profile = self.config = self.control = None
        self.proof = ""; self.run_id = None
        self.owned_files = set()

    def emit(self, state, **facts):
        self.notify(state, facts)

    def stop(self):
        self.cancel.set()

    def check_cancel(self):
        if self.cancel.is_set():
            raise LaunchError("cancelled")

    def prepare(self, profile_path):
        self.profile = load_profile(profile_path)
        p = self.profile; root = Path(p["repo_root"])
        selected = None
        self.check_cancel()
        if p["schema"] == SCHEMA_V2:
            try:
                if p["network_mode"] == "windows_mobile_hotspot":
                    selected = hotspot.discover(dll_scope=child_dll_scope, sanitize=sanitized_environment)
                else:
                    selected = lan.select_lan(lan.native_snapshot())
            except (lan.LanError, hotspot.HotspotError) as error:
                raise LaunchError(error.code) from None
            name = "".join(x for x in selected["name"] if x.isprintable())[:80]
            if p["network_mode"] == "windows_mobile_hotspot":
                self.emit("checking", message=f'Selected Windows hotspot: {selected["ip"]}/{selected["prefix"]}. Validating private setup.',
                    network_mode=p["network_mode"], selected_ip=selected["ip"], selected_prefix=selected["prefix"])
            else:
                self.emit("checking", message=f'Selected LAN: {name} ({selected["ip"]}). Validating private setup.')
        try:
            original = import_originals(root, p["websockets_path"])
            command = original.build_command(Path(p["kit_root"]))
            command += ["--ext-folder", str(verify_renderer(root))]
            bootstrap = physical_path(root / "tools/xr_demo_kit_bootstrap.py")
            physical_path(root / "scenes/highway_v4_physics.usda")
        except LaunchError:
            raise
        except Exception:
            raise LaunchError("dependencies") from None
        run_root = Path(p["run_root"])
        self.run_id = secrets.token_hex(16)
        candidate_lease = run_root / "launcher.lease.json"
        try:
            write_exclusive(candidate_lease, {"run_id": self.run_id, "launcher_pid": os.getpid()})
        except FileExistsError:
            raise LaunchError("busy") from None
        self.lease = candidate_lease
        self.run = run_root / self.run_id
        create_private_run(self.run, root)
        try:
            config = read_json(p["interface_template"])
            template = physical_path(config["control_config"], root)
            private_acl(template)
            control = read_json(template)
            for obj in (config, control):
                for key in ("certificate", "private_key"):
                    private_acl(physical_path(obj[key], root))
            if selected is not None:
                # Explicit v2 only; check LAN/origin authority before invoking tool.
                if config.get("lan_approved") is not True or control.get("lan_approved") is not True or control.get("origins") != [config.get("origin")]:
                    raise LaunchError("lan_templates")
                self.check_cancel()
                certificate, key = lan.issue_leaf(p, self.run, selected["ip"], self.owned_files,
                    physical_path=physical_path, private_acl=private_acl,
                    dll_scope=child_dll_scope, sanitize=sanitized_environment)
                lan.rewrite_endpoints(config, control, selected["ip"], certificate, key)
                self.check_cancel()
            control["grant"] = secrets.token_urlsafe(32)
            control["grant_expires_at"] = self.wall() + p["credential_seconds"]
            self.proof = secrets.token_urlsafe(32)
            config["enrollment_proof"] = self.proof
            config["control_config"] = str(self.run / "control.json")
            for filename, obj in (("control.json", control), ("interface.json", config)):
                write_exclusive(self.run / filename, obj); self.owned_files.add(filename)
            self.config, self.control = original.load_config(self.run / "interface.json")
            if (urlsplit("https://" + control["authority"]).port or 443) != control["port"] or (urlsplit(config["origin"]).port or 443) != config["port"]:
                raise LaunchError("templates")
        except lan.LanError as error:
            raise LaunchError(error.code) from None
        except LaunchError:
            raise
        except Exception:
            raise LaunchError("templates") from None
        try:
            for obj in (self.config, self.control):
                validate_tls(obj, p["ca_certificate"])
        except Exception:
            raise LaunchError("tls") from None
        reserve_ports(self.config, self.control)
        self.check_cancel()
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            original.base.prepare_profile()
        env = original.build_child_environment(self.run / "interface.json")
        env.update(XR_GATEWAY_WEBSOCKETS_PATH=p["websockets_path"], LLMPDA_XR_DEMO_RUN=str(self.run),
                   LLMPDA_XR_DEMO_RUN_ID=self.run_id, LLMPDA_XR_DEMO_ROOT=str(root),
                   LLMPDA_XR_DEMO_SHUTDOWN_SECONDS=str(p["shutdown_timeout_seconds"]))
        command += ["--exec", str(bootstrap)]
        self.check_cancel()
        if selected is not None:
            try:
                if p["network_mode"] == "windows_mobile_hotspot":
                    hotspot.confirm_hotspot(selected, dll_scope=child_dll_scope, sanitize=sanitized_environment)
                else:
                    lan.confirm_lan(selected)
            except (lan.LanError, hotspot.HotspotError) as error:
                raise LaunchError(error.code) from None
        with child_dll_scope():
            self.child = self.popen(command, cwd=root, env=sanitized_environment(env),
                                    stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, shell=False)
        self.owned_files.update({"status.json", "status.tmp", "stop.json", "bootstrap-diagnostic.json"})
        self.emit("kit_started", pid=self.child.pid)
        return original

    def wait_native(self):
        end = time.monotonic() + self.profile["startup_timeout_seconds"]
        while time.monotonic() < end:
            self.check_cancel()
            if self.child.poll() is not None:
                raise LaunchError("child_exit")
            status = read_status(self.run / "status.json", self.run_id, self.child.pid)
            if status:
                if status["failed"]:
                    raise LaunchError("native")
                if all(status[key] for key in ("stage_ready", "service_ready", "gateway_ready", "media_ready")):
                    if status["timeline_playing"] or status["service_state"] != "EMPTY":
                        raise LaunchError("native")
                    try:
                        verified_request(self.control["address"], self.control["authority"], self.profile["ca_certificate"])
                    except Exception:
                        raise LaunchError("tls") from None
                    self.emit("native_ready")
                    return
            self.cancel.wait(.2)
        raise LaunchError("native")

    def serve(self, original):
        self.check_cancel()
        self.server = original.ParticipantServer(self.config, self.control)
        self.server.start()
        try:
            verified_request(self.config["address"], self.config["authority"], self.profile["ca_certificate"], enrollment=True)
        except Exception:
            raise LaunchError("https") from None
        hostname = urlsplit(self.config["origin"]).hostname
        facts = dict(url=self.config["origin"] + "/participant/enroll",
                     desktop_only=hostname in {"localhost", "127.0.0.1", "::1"}, expires_at=self.control["grant_expires_at"])
        if self.profile.get("network_mode") == "windows_mobile_hotspot":
            facts["network_mode"] = "windows_mobile_hotspot"
        self.emit("waiting", **facts)

    def cleanup(self):
        """No global kill, adoption or deletion of old runs; timeout retains ownership."""
        failure = False
        if self.child is not None and self.child.poll() is None:
            marker = self.run / "stop.json"
            if not marker.exists():
                write_exclusive(marker, {"run_id": self.run_id, "pid": self.child.pid})
            try:
                self.child.wait(timeout=self.profile["shutdown_timeout_seconds"])
            except subprocess.TimeoutExpired:
                failure = True
        if self.server is not None:
            try:
                self.server.shutdown(); self.server = None
            except Exception:
                failure = True
        self.proof = ""
        if failure:
            raise LaunchError("cleanup")
        if self.run is not None:
            physical_path(self.run, Path(self.profile["repo_root"]), directory=True)
            for filename in self.owned_files:
                location = self.run / filename
                if location.exists():
                    physical_path(location, Path(self.profile["repo_root"]))
                    location.unlink()
            if not any(self.run.iterdir()):
                self.run.rmdir()
        if self.lease is not None:
            if read_json(self.lease) != {"run_id": self.run_id, "launcher_pid": os.getpid()}:
                raise LaunchError("cleanup")
            self.lease.unlink(); self.lease = None
        self.config = self.control = None
        self.emit("stopped")

    def run_demo(self, profile_path):
        error = None
        self.emit("checking")
        try:
            original = self.prepare(profile_path)
            self.wait_native()
            self.serve(original)
            connected = None
            while not self.cancel.wait(.25):
                if self.child.poll() is not None:
                    if self.child.returncode != 0:
                        raise LaunchError("child_exit")
                    break
                if self.wall() >= self.control["grant_expires_at"]:
                    self.emit("expired")
                    break
                status = read_status(self.run / "status.json", self.run_id, self.child.pid)
                if status is None or status["failed"]:
                    raise LaunchError("native")
                if status["connected"] != connected:
                    connected = status["connected"]
                    self.emit("connected" if connected else "waiting_connection")
        except LaunchError as exc:
            error = exc.code
        except Exception:
            error = "dependencies"
        finally:
            self.emit("stopping")
            try:
                self.cleanup()
            except Exception:
                error = "cleanup"
            if error:
                self.emit("error", code=error, message=ERRORS[error])
        return error is None
