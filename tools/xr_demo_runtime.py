"""Operator-only launcher controller. Existing Task7 modules retain all XR authority."""
from __future__ import annotations

import contextlib
import ctypes
import hashlib
import importlib.util
import io
import json
import math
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
    "recovery_blocked": "A retained lease has live, ambiguous or unavailable ownership evidence. Prior private data is preserved; startup is blocked.",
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


def replace_snapshot(temporary, destination):
    """Closed same-directory snapshot; failed Windows replacement has no fallback."""
    temporary, destination = Path(temporary), Path(destination)
    if os.name != 'nt':
        temporary.replace(destination)
    elif destination.exists():
        kernel = ctypes.WinDLL('kernel32', use_last_error=True)
        kernel.ReplaceFileW.argtypes = [ctypes.c_wchar_p, ctypes.c_wchar_p, ctypes.c_wchar_p,
                                      ctypes.c_ulong, ctypes.c_void_p, ctypes.c_void_p]
        kernel.ReplaceFileW.restype = ctypes.c_int
        if not kernel.ReplaceFileW(str(destination), str(temporary), None, 0, None, None):
            raise ctypes.WinError(ctypes.get_last_error())
    else:
        # Windows rename fails if another publisher created the destination.
        temporary.rename(destination)


def snapshot_kernel():
    kernel = ctypes.WinDLL('kernel32', use_last_error=True)
    kernel.CreateFileW.argtypes = [ctypes.c_wchar_p, ctypes.c_ulong, ctypes.c_ulong,
                                  ctypes.c_void_p, ctypes.c_ulong, ctypes.c_ulong, ctypes.c_void_p]
    kernel.CreateFileW.restype = ctypes.c_void_p
    kernel.CloseHandle.argtypes = [ctypes.c_void_p]
    kernel.CloseHandle.restype = ctypes.c_int
    return kernel


def acquire_snapshot(path, kernel, diagnostic, *, clock=None, wait=None):
    """Only measured CreateFileW missing/sharing states may reacquire, inside25ms."""
    clock, wait = clock or time.perf_counter, wait or time.sleep
    began = clock(); deadline = began + .025; prior = 2
    def record(attempt, *, code=0, exhausted=False, reason='accepted'):
        diagnostic.update(status_stage='open', status_rejection=reason, status_open_code=min(65535, max(0, code)),
            status_attempts=attempt, status_exhausted=exhausted,
            status_acquisition_ms=round(min(60000., max(0., (clock() - began) * 1000)), 3))
    for attempt in range(1, 9):
        if attempt > 1 and clock() >= deadline:
            record(attempt - 1, code=prior, exhausted=True, reason='deadline')
            raise ctypes.WinError(prior)
        handle = kernel.CreateFileW(str(path), 0x80000000, 7, None, 3, 0x80, None)
        if handle != ctypes.c_void_p(-1).value:
            if attempt > 1 and clock() >= deadline:
                kernel.CloseHandle(handle)
                record(attempt, code=prior, exhausted=True, reason='deadline')
                raise ctypes.WinError(prior)
            record(attempt)
            return handle
        code = ctypes.get_last_error(); prior = code
        if code not in (2, 32):
            record(attempt, code=code, reason='open_error')
            raise ctypes.WinError(code)
        if attempt == 8:
            record(attempt, code=code, exhausted=True, reason='attempt_limit')
            raise ctypes.WinError(code)
        remaining = deadline - clock()
        if remaining <= 0:
            record(attempt, code=code, exhausted=True, reason='deadline')
            raise ctypes.WinError(code)
        wait(min(.002, remaining))


@contextlib.contextmanager
def open_live_snapshot(path, *, diagnostic=None):
    """Read-only shared snapshot; reacquisition never extends beyond native open."""
    diagnostic = diagnostic if diagnostic is not None else {}
    if os.name != 'nt':
        diagnostic.update(status_stage='open', status_rejection='open_error', status_attempts=1,
                          status_exhausted=False, status_acquisition_ms=0.)
        with Path(path).open('rb') as stream:
            diagnostic.update(status_stage='read', status_rejection='read_error')
            yield stream
        return
    import msvcrt
    kernel = snapshot_kernel()
    handle = acquire_snapshot(path, kernel, diagnostic)
    try:
        diagnostic.update(status_stage='convert', status_rejection='conversion_error')
        fd = msvcrt.open_osfhandle(handle, os.O_RDONLY | os.O_BINARY)
    except BaseException:
        kernel.CloseHandle(handle)
        raise
    try:
        diagnostic.update(status_stage='inherit', status_rejection='inherit_error')
        os.set_inheritable(fd, False)
        diagnostic.update(status_stage='fdopen', status_rejection='fdopen_error')
        stream = os.fdopen(fd, 'rb')
    except BaseException:
        os.close(fd)
        raise
    with stream:
        diagnostic.update(status_stage='read', status_rejection='read_error')
        yield stream


def read_live_json(path, *, diagnostic=None):
    trace = diagnostic if diagnostic is not None else {}
    manager = open_live_snapshot(path, diagnostic=trace) if diagnostic is not None else open_live_snapshot(path)
    with manager as stream:
        raw = stream.read(1024 * 1024 + 1)
    if len(raw) > 1024 * 1024:
        trace.update(status_stage='size', status_rejection='oversize')
        raise LaunchError('profile')
    trace.update(status_stage='decode', status_rejection='utf8')
    text = raw.decode('utf-8')
    trace.update(status_stage='json', status_rejection='json')
    try:
        return json.loads(text, object_pairs_hook=strict_object)
    except LaunchError:
        trace.update(status_rejection='duplicate')
        raise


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


def kernel_api():
    from ctypes import wintypes as w
    if os.name != "nt":
        raise LaunchError("recovery_blocked")
    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    signatures = {
        "OpenProcess": ([w.DWORD, w.BOOL, w.DWORD], w.HANDLE),
        "CloseHandle": ([w.HANDLE], w.BOOL),
        "WaitForSingleObject": ([w.HANDLE, w.DWORD], w.DWORD),
        "GetProcessTimes": ([w.HANDLE] + [ctypes.POINTER(w.FILETIME)] * 4, w.BOOL),
        "CreateMutexW": ([ctypes.c_void_p, w.BOOL, w.LPCWSTR], w.HANDLE),
        "ReleaseMutex": ([w.HANDLE], w.BOOL),
        "CreateToolhelp32Snapshot": ([w.DWORD, w.DWORD], w.HANDLE),
        "QueryFullProcessImageNameW": ([w.HANDLE, w.DWORD, w.LPWSTR, ctypes.POINTER(w.DWORD)], w.BOOL),
    }
    for name, (arguments, result) in signatures.items():
        function = getattr(kernel, name); function.argtypes = arguments; function.restype = result
    return kernel


def process_identity(pid):
    """Read-only handle-backed FILETIME/exit observation; unknown is never dead."""
    from ctypes import wintypes as w
    if type(pid) is not int or not 1 <= pid <= 0xffffffff:
        raise LaunchError("recovery_blocked")
    kernel = kernel_api()
    ctypes.set_last_error(0)
    handle = kernel.OpenProcess(0x1000 | 0x100000, False, pid)
    if not handle:
        if ctypes.get_last_error() == 87:  # ERROR_INVALID_PARAMETER: PID absent
            return {"state": "absent", "created": None}
        raise LaunchError("recovery_blocked")
    try:
        created, exited, user, system = (w.FILETIME() for _ in range(4))
        if not kernel.GetProcessTimes(handle, ctypes.byref(created), ctypes.byref(exited), ctypes.byref(user), ctypes.byref(system)):
            raise LaunchError("recovery_blocked")
        identity = (created.dwHighDateTime << 32) | created.dwLowDateTime
        state = kernel.WaitForSingleObject(handle, 0)
        if not identity or state not in (0, 258):
            raise LaunchError("recovery_blocked")
        return {"state": "exited" if state == 0 else "live", "created": identity}
    finally:
        kernel.CloseHandle(handle)


@contextlib.contextmanager
def acquisition_mutex(run_root):
    """OS ownership serializes acquisition; abandoned never proves a dead lease."""
    kernel = kernel_api()
    name = "Global\\LLMPDA-XR-Demo-" + hashlib.sha256(str(Path(run_root).resolve()).casefold().encode("utf-8")).hexdigest()
    handle = kernel.CreateMutexW(None, False, name)
    if not handle:
        raise LaunchError("recovery_blocked")
    acquired = False
    try:
        state = kernel.WaitForSingleObject(handle, 0)
        if state not in (0, 0x80):
            raise LaunchError("busy")
        acquired = True
        yield
    finally:
        if acquired:
            kernel.ReleaseMutex(handle)
        kernel.CloseHandle(handle)


def process_rows():
    """Bounded read-only process inventory. Returned scalars never enter GUI logs."""
    from ctypes import wintypes as w
    class Entry(ctypes.Structure):
        _fields_ = [("size", w.DWORD), ("usage", w.DWORD), ("pid", w.DWORD),
            ("heap", ctypes.c_size_t), ("module", w.DWORD), ("threads", w.DWORD),
            ("parent", w.DWORD), ("priority", ctypes.c_int32), ("flags", w.DWORD), ("exe", w.WCHAR * 260)]
    kernel = kernel_api()
    for name in ("Process32FirstW", "Process32NextW"):
        getattr(kernel, name).argtypes = [w.HANDLE, ctypes.POINTER(Entry)]
        getattr(kernel, name).restype = w.BOOL
    snapshot = kernel.CreateToolhelp32Snapshot(2, 0)
    if snapshot in (None, ctypes.c_void_p(-1).value):
        raise LaunchError("recovery_blocked")
    try:
        entry = Entry(); entry.size = ctypes.sizeof(Entry)
        more = kernel.Process32FirstW(snapshot, ctypes.byref(entry)); count = 0
        deadline = time.monotonic() + 2; rows = []
        while more:
            count += 1
            if count > 4096 or time.monotonic() > deadline:
                raise LaunchError("recovery_blocked")
            rows.append(dict(pid=int(entry.pid), parent=int(entry.parent), name=entry.exe.casefold()))
            ctypes.set_last_error(0)
            more = kernel.Process32NextW(snapshot, ctypes.byref(entry))
        if ctypes.get_last_error() != 18:
            raise LaunchError("recovery_blocked")
        return rows
    finally:
        kernel.CloseHandle(snapshot)


def process_image(pid):
    from ctypes import wintypes as w
    kernel = kernel_api(); handle = kernel.OpenProcess(0x1000 | 0x100000, False, pid)
    if not handle: raise LaunchError("recovery_blocked")
    try:
        buffer = ctypes.create_unicode_buffer(32768); size = w.DWORD(len(buffer))
        if not kernel.QueryFullProcessImageNameW(handle, 0, buffer, ctypes.byref(size)):
            raise LaunchError("recovery_blocked")
        return Path(buffer.value).resolve()
    finally:
        kernel.CloseHandle(handle)


def conflicting_process(profile, *, rows=None, probe=None, image=None):
    probe = probe or process_identity; image = image or process_image
    rows = process_rows() if rows is None else rows
    excluded = {os.getpid()}
    if getattr(sys, "frozen", False):
        current = [x for x in rows if x["pid"] == os.getpid()]
        parent_pid = os.getppid()
        if len(current) == 1 and current[0]["parent"] == parent_pid:
            own, parent = probe(os.getpid()), probe(parent_pid)
            executable = Path(sys.executable).resolve()
            if (own["state"] == parent["state"] == "live" and valid_creation(own["created"]) and
                    valid_creation(parent["created"]) and parent["created"] < own["created"] and
                    image(os.getpid()) == image(parent_pid) == executable and probe(parent_pid) == parent):
                excluded.add(parent_pid)  # only verified onefile bootloader ancestor
    for row in rows:
        if row["pid"] in excluded or row["name"] not in {"llm-pda-xr-demo.exe", "kit.exe"}: continue
        state = probe(row["pid"])
        if state["state"] == "absent": continue
        if state["state"] == "exited": continue
        if state["state"] != "live": raise LaunchError("recovery_blocked")
        if row["name"] == "llm-pda-xr-demo.exe": return True
        if image(row["pid"]) == (Path(profile["kit_root"]) / "kit/kit.exe").resolve(): return True
    return False


def recovery_ports_clear(profile):
    config = read_json(profile["interface_template"])
    control = read_json(physical_path(config["control_config"], Path(profile["repo_root"])))
    ports = {config["port"], control["port"], 49100}
    if any(type(port) is not int or not 1 <= port <= 65535 for port in ports):
        raise LaunchError("recovery_blocked")
    for family, address in ((socket.AF_INET, "0.0.0.0"), (socket.AF_INET6, "::")):
        for port in ports:
            with socket.socket(family, socket.SOCK_STREAM) as probe:
                if family == socket.AF_INET6:
                    probe.setsockopt(socket.IPPROTO_IPV6, socket.IPV6_V6ONLY, 1)
                if os.name == "nt": probe.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
                try: probe.bind((address, port))
                except OSError: return False
    return True


def file_identity(path):
    info = path.stat()
    return (info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns)


def valid_pid(value):
    return type(value) is int and 1 <= value <= 0xffffffff


def valid_creation(value):
    return type(value) is int and 1 <= value <= 0xffffffffffffffff


def lease_facts(path, profile):
    root = Path(profile["repo_root"])
    physical_path(path, root); private_acl(path)
    identity = file_identity(path)
    if not 0 < identity[2] <= 1024 * 1024:
        raise LaunchError("recovery_blocked")
    raw = path.read_bytes()
    value = read_json(path)
    run_id = value.get("run_id") if type(value) is dict else None
    if type(run_id) is not str or len(run_id) != 32 or any(x not in "0123456789abcdef" for x in run_id) or not valid_pid(value.get("launcher_pid")):
        raise LaunchError("recovery_blocked")
    legacy = set(value) == {"run_id", "launcher_pid"}
    if not legacy and not (set(value) == {"schema", "run_id", "launcher_pid", "launcher_created", "child"} and
                          value["schema"] == "llmpda_xr_launcher_lease_v2" and valid_creation(value["launcher_created"])):
        raise LaunchError("recovery_blocked")
    run = physical_path(path.parent / run_id, root, directory=True); private_acl(run)
    children = []
    if not legacy:
        child = value["child"]
        if type(child) is not dict or set(child) != {"pid", "created"} or not valid_pid(child["pid"]) or not valid_creation(child["created"]):
            raise LaunchError("recovery_blocked")
        children.append(child["pid"])
    for name in ("status.json", "bootstrap-diagnostic.json"):
        fact = run / name
        if fact.exists():
            physical_path(fact, root); private_acl(fact)
            evidence = read_json(fact)
            if evidence.get("run_id") != run_id or not valid_pid(evidence.get("pid")):
                raise LaunchError("recovery_blocked")
            if name == "status.json" and read_status(fact, run_id, evidence["pid"], now=lambda: evidence.get("observed_at")) is None:
                raise LaunchError("recovery_blocked")
            if name == "bootstrap-diagnostic.json" and (not {"run_id", "pid", "failed", "phase"} <= set(evidence) or
                    set(evidence) - {"run_id", "pid", "failed", "phase", "samples"} or type(evidence["failed"]) is not bool or
                    type(evidence["phase"]) is not str or len(evidence["phase"]) > 64 or
                    ("samples" in evidence and (type(evidence["samples"]) is not list or len(evidence["samples"]) > 32))):
                raise LaunchError("recovery_blocked")
            children.append(evidence["pid"])
    if not children or len(set(children)) != 1 or children[0] == value["launcher_pid"]:
        raise LaunchError("recovery_blocked")
    return value, raw, identity, children[0]


def archive_dead_lease(path, profile, *, process_probe=process_identity, conflicts=conflicting_process, ports=recovery_ports_clear):
    """Caller owns mutex. Archive exact lease only; never edit the retained run."""
    value, raw, identity, child_pid = lease_facts(path, profile)
    def qualify():
        for pid, expected in ((value["launcher_pid"], value.get("launcher_created")),
                              (child_pid, value.get("child", {}).get("created"))):
            state = process_probe(pid)
            if state["state"] not in {"absent", "exited"} or (state["state"] == "exited" and (expected is None or state["created"] != expected)):
                raise LaunchError("recovery_blocked")
        if not ports(profile) or conflicts(profile):
            raise LaunchError("recovery_blocked")
        current, current_raw, current_identity, child = lease_facts(path, profile)
        if (current, current_raw, current_identity, child) != (value, raw, identity, child_pid):
            raise LaunchError("recovery_blocked")
    qualify(); qualify()
    suffix = value["run_id"] + "-" + secrets.token_hex(8)
    archive = path.parent / ("archived-lease-" + suffix + ".json")
    receipt = path.parent / ("lease-recovery-" + suffix + ".json")
    with archive.open("xb") as stream: stream.write(raw)
    private_acl(archive)
    write_exclusive(receipt, dict(reason="confirmed_dead_owners", run_id=value["run_id"], launcher_pid=value["launcher_pid"],
        child_pid=child_pid, observed_at=time.time(), owners_dead=True, listeners_absent=True, conflicts_absent=True))
    private_acl(receipt)
    if path.read_bytes() != raw or file_identity(path) != identity:
        raise LaunchError("recovery_blocked")
    path.unlink()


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
STATUS_STAGES = frozenset(('open', 'convert', 'inherit', 'fdopen', 'read', 'size', 'decode', 'json', 'schema', 'identity', 'types', 'state', 'time', 'accepted'))
STATUS_REJECTIONS = frozenset(('accepted', 'deadline', 'attempt_limit', 'open_error', 'conversion_error', 'inherit_error',
    'fdopen_error', 'read_error', 'oversize', 'utf8', 'json', 'duplicate', 'schema', 'identity', 'types', 'state',
    'timestamp_type', 'nonfinite', 'future', 'stale', 'clock_error'))


def finite_status_diagnostic(value):
    """One read's fixed scalar facts; no file/config/exception or cached status."""
    if type(value) is not dict: return {}
    result = {}
    for key, choices in (('status_stage', STATUS_STAGES), ('status_rejection', STATUS_REJECTIONS),
                         ('status_age_category', frozenset(('fresh', 'future', 'stale', 'nonfinite')))):
        item = value.get(key)
        if type(item) is str and item in choices: result[key] = item
    for key, low, high in (('status_open_code', 0, 65535), ('status_attempts', 1, 8)):
        item = value.get(key)
        if type(item) is int and low <= item <= high: result[key] = item
    if type(value.get('status_exhausted')) is bool: result['status_exhausted'] = value['status_exhausted']
    for key, low, high in (('status_acquisition_ms', 0, 60000), ('status_age_seconds', -86400, 86400)):
        item = value.get(key)
        if type(item) in (int, float) and low <= item <= high and math.isfinite(item): result[key] = item
    return result


def read_status(path, run_id, pid, *, now=time.time, diagnostic=None):
    trace = diagnostic if diagnostic is not None else {}
    trace.clear()
    try:
        value = read_live_json(path, diagnostic=trace)
        trace.update(status_stage='schema', status_rejection='schema')
        fields = {"run_id", "pid", "observed_at", "service_state", *READINESS_BOOLS}
        if type(value) is not dict or set(value) != fields:
            return None
        trace.update(status_stage='identity', status_rejection='identity')
        if value["run_id"] != run_id or type(value["pid"]) is not int or value["pid"] != pid:
            return None
        trace.update(status_stage='types', status_rejection='types')
        if any(type(value[key]) is not bool for key in READINESS_BOOLS):
            return None
        trace.update(status_stage='time', status_rejection='timestamp_type')
        if type(value["observed_at"]) not in (int, float):
            return None
        trace.update(status_rejection='nonfinite', status_age_category='nonfinite')
        if not math.isfinite(value['observed_at']):
            return None
        trace.update(status_rejection='clock_error')
        age = now() - value['observed_at']
        if not math.isfinite(age):
            trace.update(status_rejection='nonfinite'); return None
        category = 'future' if age < 0 else 'stale' if age > 5 else 'fresh'
        trace.update(status_age_category=category, status_age_seconds=round(min(86400., max(-86400., age)), 6), status_rejection=category if category != 'fresh' else 'accepted')
        if not 0 <= age <= 5:
            return None
        trace.update(status_stage='state', status_rejection='state')
        if value["service_state"] not in {"EMPTY", "LOADED", "VALIDATED", "PREFLIGHTED", "RESOLVED", "ARMED", "RUNNING", "FINALIZED", "ABORTED", "FAULTED", "UNKNOWN"}:
            return None
        trace.update(status_stage='accepted', status_rejection='accepted')
        return value
    except Exception:
        return None


class DemoController:
    """One owned Kit Popen and original HTTPS owner. No trial-control API."""
    def __init__(self, notify=lambda state, facts: None, *, popen=subprocess.Popen, wall=time.time,
                 process_probe=None, mutex_factory=None, conflicts=None, ports=None):
        self.notify, self.popen, self.wall = notify, popen, wall
        self.process_probe = process_probe or process_identity
        self.mutex_factory = mutex_factory or acquisition_mutex
        self.conflicts = conflicts or conflicting_process
        self.recovery_ports = ports or recovery_ports_clear
        self.lease_value = None
        self.cancel = threading.Event()
        self.cancel_reason = None
        self.status_rejection = None
        self.cancel_lock = threading.Lock()
        self.child = self.server = self.run = self.lease = None
        self.profile = self.config = self.control = None
        self.proof = ""; self.run_id = None
        self.owned_files = set()
        self.cleanup_retry = None

    @property
    def cleanup_retry_available(self):
        return self.cleanup_retry is not None

    def reconcile_cleanup(self):
        """Explicit same-controller retry, called only after its first worker exits."""
        retained = self.cleanup_retry
        try:
            if retained is None or self.child is None:
                raise LaunchError("cleanup")
            child, run, lease, value, _reasons = retained
            if self.child is not child or self.run != run or self.lease != lease or self.lease_value != value:
                self.cleanup_retry = None
                raise LaunchError("cleanup")
            # No polling/adoption by PID, and no unknown/live child cleanup.
            try:
                exited = child.poll()
            except Exception:
                raise LaunchError("cleanup") from None
            if type(exited) is not int:
                raise LaunchError("cleanup")
            with self.mutex_factory(lease.parent):
                try:
                    physical_path(run, Path(self.profile["repo_root"]), directory=True)
                    physical_path(lease, Path(self.profile["repo_root"]))
                    if read_json(lease) != value:
                        raise LaunchError("cleanup")
                except Exception:
                    self.cleanup_retry = None
                    raise LaunchError("cleanup") from None
                self.emit("stopping")
                self.cleanup(_lease_locked=True)
            return True
        except Exception:
            self.emit("error", code="cleanup", message=ERRORS["cleanup"])
            return False

    def emit(self, state, **facts):
        self.notify(state, facts)

    def stop(self, reason='operator_stop'):
        if type(reason) is not str or reason not in {'operator_stop', 'operator_close', 'qa_timer'}:
            reason = 'operator_stop'
        with self.cancel_lock:
            if self.cancel_reason is None: self.cancel_reason = reason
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
        with self.mutex_factory(run_root):
            if candidate_lease.exists():
                try:
                    prior = read_json(candidate_lease)
                    if self.process_probe(prior["launcher_pid"])["state"] == "live":
                        raise LaunchError("busy")
                    archive_dead_lease(candidate_lease, p, process_probe=self.process_probe,
                                       conflicts=self.conflicts, ports=self.recovery_ports)
                except LaunchError:
                    raise
                except Exception:
                    raise LaunchError("recovery_blocked") from None
            launcher = self.process_probe(os.getpid())
            if launcher["state"] != "live" or not valid_creation(launcher["created"]):
                raise LaunchError("recovery_blocked")
            self.lease_value = dict(schema="llmpda_xr_launcher_lease_v2", run_id=self.run_id,
                launcher_pid=os.getpid(), launcher_created=launcher["created"], child=None)
            try:
                write_exclusive(candidate_lease, self.lease_value)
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
                   LLMPDA_XR_DEMO_SHUTDOWN_SECONDS=str(p["shutdown_timeout_seconds"]),
                   LLMPDA_XR_DEMO_STARTUP_SECONDS=str(p["startup_timeout_seconds"]))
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
            env["LLMPDA_XR_DEMO_STARTUP_DEADLINE"] = str(time.monotonic() + p["startup_timeout_seconds"])
            self.owned_files.update({"status.json", "status.tmp", "stop.json", "bootstrap-diagnostic.json"})
            self.child = self.popen(command, cwd=root, env=sanitized_environment(env),
                                    stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, shell=False)
        child_identity = self.process_probe(self.child.pid)
        if child_identity["state"] not in {"live", "exited"} or not valid_creation(child_identity["created"]):
            raise LaunchError("recovery_blocked")
        with self.mutex_factory(run_root):
            if read_json(self.lease) != self.lease_value:
                raise LaunchError("recovery_blocked")
            updated = dict(self.lease_value, child=dict(pid=self.child.pid, created=child_identity["created"]))
            temporary = run_root / ("launcher.lease-" + self.run_id + ".tmp")
            write_exclusive(temporary, updated)
            private_acl(temporary)
            temporary.replace(self.lease)
            self.lease_value = updated
        self.owned_files.update({"status.json", "status.tmp", "stop.json", "bootstrap-diagnostic.json"})
        self.emit("kit_started", pid=self.child.pid)
        return original

    def wait_native(self):
        end = time.monotonic() + self.profile["startup_timeout_seconds"]
        while time.monotonic() < end:
            self.check_cancel()
            if self.child.poll() is not None:
                raise LaunchError("child_exit")
            diagnosis = {}
            status = read_status(self.run / "status.json", self.run_id, self.child.pid, diagnostic=diagnosis)
            self.status_rejection = finite_status_diagnostic(diagnosis) if status is None else None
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

    def cleanup(self, *, _lease_locked=False):
        """No global kill, adoption or deletion of old runs; timeout retains ownership."""
        self.cleanup_retry = None
        failures = []
        if self.child is not None and self.child.poll() is None:
            marker = self.run / "stop.json"
            if not marker.exists():
                write_exclusive(marker, {"run_id": self.run_id, "pid": self.child.pid})
            try:
                self.child.wait(timeout=self.profile["shutdown_timeout_seconds"])
            except subprocess.TimeoutExpired:
                failures.append("child_timeout")
        if self.server is not None:
            try:
                self.server.shutdown(); self.server = None
            except Exception:
                failures.append("https_shutdown")
        self.proof = ""
        if failures:
            if self.child is not None and self.run is not None and self.lease is not None and self.lease_value is not None:
                # Only this pre-deletion resource failure is eligible. Preserve exact identity.
                self.cleanup_retry = (self.child, self.run, self.lease, json.loads(json.dumps(self.lease_value)), tuple(failures))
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
            with contextlib.nullcontext() if _lease_locked else self.mutex_factory(self.lease.parent):
                if read_json(self.lease) != self.lease_value:
                    raise LaunchError("cleanup")
                self.lease.unlink(); self.lease = None
        self.config = self.control = None
        self.emit("stopped")

    def run_demo(self, profile_path):
        error = None
        reason = None
        started = False
        self.emit("checking")
        try:
            original = self.prepare(profile_path)
            self.wait_native()
            self.serve(original)
            started = True
            connected = None
            while not self.cancel.wait(.25):
                if self.child.poll() is not None:
                    if self.child.returncode != 0:
                        reason = 'child_exit_nonzero'
                        raise LaunchError("child_exit")
                    reason = 'child_exit_zero'
                    break
                if self.wall() >= self.control["grant_expires_at"]:
                    reason = 'credential_expired'
                    self.emit("expired")
                    break
                diagnosis = {}
                status = read_status(self.run / "status.json", self.run_id, self.child.pid, diagnostic=diagnosis)
                if status is None:
                    self.status_rejection = finite_status_diagnostic(diagnosis)
                    reason = 'status_invalid'
                    raise LaunchError("native")
                self.status_rejection = None
                if status["failed"]:
                    reason = 'status_failed'
                    raise LaunchError("native")
                if status["connected"] != connected:
                    connected = status["connected"]
                    self.emit("connected" if connected else "waiting_connection")
        except LaunchError as exc:
            error = exc.code
            if reason is None:
                reason = self.cancel_reason if exc.code == 'cancelled' and self.cancel.is_set() else ('runtime_error' if started else 'startup_error')
        except Exception:
            error = "dependencies"
            if reason is None: reason = 'runtime_error' if started else 'startup_error'
        finally:
            if reason is None: reason = self.cancel_reason or 'operator_stop'
            diagnosis = finite_status_diagnostic(self.status_rejection) if reason in ('status_invalid', 'startup_error') else {}
            self.emit("stopping", reason=reason, **diagnosis)
            try:
                self.cleanup()
            except Exception:
                error = "cleanup"
            if error:
                self.emit("error", code=error, message=ERRORS[error])
        return error is None
