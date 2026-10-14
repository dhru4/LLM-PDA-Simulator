"""Windows x64 allowlisted onefile/windowed build. No Task7 source or secrets bundled."""
import argparse
import hashlib
import json
from pathlib import Path
import platform
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
PYINSTALLER_VERSION = "6.22.3"
ENTRYPOINT = ROOT / "tools/xr_demo_launcher.py"
LAUNCHER_SOURCES = ("tools/xr_demo_launcher.py", "tools/xr_demo_runtime.py", "tools/xr_demo_lan.py", "tools/xr_demo_hotspot.py")
EXTERNAL_SOURCES = ("tools/xr_demo_kit_bootstrap.py", "tools/launch_xr_interface.py", "tools/launch_kit1103.py",
                    "tools/serve_xr_participant.py", "tools/fetch_xr_participant_dependencies.py")
NAME = "LLM-PDA-XR-Demo"
# Accepted tools and websockets remain external, so their imports are invisible to
# static launcher analysis. Read-only AST audit covers all 52 dependency sources;
# explicitly collect their stdlib entrypoints and normal transitive hooks only.
# Windows-unused CLI readline and Python builtins are intentionally not requested.
STDLIB_HIDDEN_IMPORTS = (
    "argparse", "asyncio", "base64", "binascii", "codecs", "collections",
    "contextlib", "ctypes", "ctypes.wintypes", "dataclasses", "email.utils",
    "enum", "functools", "hashlib", "hmac", "http", "http.client",
    "importlib.metadata", "importlib.util", "inspect", "io", "ipaddress",
    "json", "logging", "math", "pathlib", "queue", "random", "re",
    "secrets", "selectors", "signal", "socket", "ssl", "stat", "struct",
    "subprocess", "tarfile", "threading", "time", "types", "typing",
    "unicodedata", "urllib.error", "urllib.parse", "urllib.request", "uuid",
    "warnings", "zlib",
)
REQUIRED_PYZ_MODULES = (
    "urllib.request", "urllib.error", "urllib.parse", "http.client",
    "asyncio", "asyncio.windows_events", "asyncio.proactor_events", "asyncio.streams",
    "dataclasses", "typing", "hmac", "ipaddress", "email.utils",
    "importlib.metadata", "inspect", "uuid", "tarfile", "ctypes.wintypes",
    "xr_demo_lan",
    "xr_demo_hotspot",
)


def build_command():
    command = [sys.executable, "-m", "PyInstaller", "--noconfirm", "--clean", "--onefile", "--windowed",
            "--name", NAME, "--distpath", str(ROOT / "dist/xr-demo"), "--workpath", str(ROOT / "build/xr-demo/work"),
            "--specpath", str(ROOT / "build/xr-demo"), "--paths", str(ROOT / "tools"),
            "--exclude-module", "websockets", "--exclude-module", "tools"]
    for module in STDLIB_HIDDEN_IMPORTS:
        command += ["--hidden-import", module]
    return command + [str(ENTRYPOINT)]


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def inspect_artifact(exe):
    """Read actual embedded module/native inventory, independently of build argv."""
    from PyInstaller.archive.readers import CArchiveReader
    archive = CArchiveReader(str(exe))
    pyz_name = next(name for name in archive.toc if name.endswith(".pyz"))
    pyz = archive.open_embedded_archive(pyz_name)
    modules = sorted(pyz.toc)
    native = sorted(name for name in archive.toc if name.endswith(".pyd"))
    absent = [name for name in REQUIRED_PYZ_MODULES if name not in pyz.toc]
    forbidden = [name for name in modules if name == "websockets" or name.startswith(("websockets.", "llmpda_xr_gateway", "llm_pda_simulator", "tools."))]
    return {"exe_sha256": sha256(exe), "embedded_archive": pyz_name,
            "pure_module_count": len(modules), "required_modules": {name: name in pyz.toc for name in REQUIRED_PYZ_MODULES},
            "missing_required_modules": absent, "forbidden_modules": forbidden,
            "modules": modules, "native_extensions": native, "archive_entries": sorted(archive.toc)}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--inspect-artifact", type=Path, help="Read existing executable module inventory; no app execution")
    args = parser.parse_args(argv)
    if args.inspect_artifact is not None:
        print(json.dumps(inspect_artifact(args.inspect_artifact), sort_keys=True)); return 0
    command = build_command()
    if args.dry_run:
        print(json.dumps(command)); return 0
    import PyInstaller
    if sys.platform != "win32" or platform.architecture()[0] != "64bit" or PyInstaller.__version__ != PYINSTALLER_VERSION:
        raise RuntimeError("Use Windows x64 and the documented isolated pinned PyInstaller build environment")
    import tkinter
    tk = tkinter.Tk(); tk.withdraw(); tcl = tk.tk.call("info", "patchlevel"); tk.destroy()
    result = subprocess.run(command, cwd=ROOT, check=False)
    if result.returncode:
        return result.returncode
    exe = ROOT / "dist/xr-demo" / (NAME + ".exe")
    collection = inspect_artifact(exe)
    if collection["missing_required_modules"] or collection["forbidden_modules"]:
        raise RuntimeError("Actual bundled module inventory violates the audited stdlib-only collection contract")
    receipt = {"schema": "llmpda_xr_demo_build_v1", "exe": str(exe), "exe_sha256": sha256(exe),
               "exe_bytes": exe.stat().st_size, "python": sys.version, "pyinstaller": PyInstaller.__version__,
               "tcl_tk": tcl, "command": command, "stdlib_hidden_imports": list(STDLIB_HIDDEN_IMPORTS),
               "actual_collection": collection,
               "bundled_launcher_sources": [{"path": p, "sha256": sha256(ROOT / p)} for p in LAUNCHER_SOURCES],
               "external_sources": [{"path": p, "sha256": sha256(ROOT / p)} for p in EXTERNAL_SOURCES],
               "external_dependencies": ["accepted pinned Kit110.3/CloudXR6.0.8 installation/profile", "approved repository and highway scene",
                   "original Task7 protocol/gateway/client/lifecycle/media", "pinned external websockets12.0", "verified CloudXR.js6.1.0/IWER2.2.1 bundles",
                   "private approved templates/cert/key/CA and ACL protected run root",
                   "Windows system32 iphlpapi / pinned external mkcert1.4.4 with preexisting private CA (dynamic profile2)",
                   "Windows system32 WindowsPowerShell5/WinRT/NetAdapter read-only hotspot snapshot (explicit hotspot mode)",
                   "GPU/driver/network/Quest trust/firewall setup"],
               "credentials_bundled": False, "qr_included": False}
    (exe.parent / "build-receipt.json").write_text(json.dumps(receipt, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"exe": str(exe), "sha256": receipt["exe_sha256"]})); return 0


if __name__ == "__main__":
    raise SystemExit(main())
