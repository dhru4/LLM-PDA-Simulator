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
LAUNCHER_SOURCES = ("tools/xr_demo_launcher.py", "tools/xr_demo_runtime.py")
EXTERNAL_SOURCES = ("tools/xr_demo_kit_bootstrap.py", "tools/launch_xr_interface.py", "tools/launch_kit1103.py",
                    "tools/serve_xr_participant.py", "tools/fetch_xr_participant_dependencies.py")
NAME = "LLM-PDA-XR-Demo"


def build_command():
    return [sys.executable, "-m", "PyInstaller", "--noconfirm", "--clean", "--onefile", "--windowed",
            "--name", NAME, "--distpath", str(ROOT / "dist/xr-demo"), "--workpath", str(ROOT / "build/xr-demo/work"),
            "--specpath", str(ROOT / "build/xr-demo"), "--paths", str(ROOT / "tools"),
            "--exclude-module", "websockets", "--exclude-module", "tools", str(ENTRYPOINT)]


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)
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
    receipt = {"schema": "llmpda_xr_demo_build_v1", "exe": str(exe), "exe_sha256": sha256(exe),
               "exe_bytes": exe.stat().st_size, "python": sys.version, "pyinstaller": PyInstaller.__version__,
               "tcl_tk": tcl, "command": command,
               "bundled_launcher_sources": [{"path": p, "sha256": sha256(ROOT / p)} for p in LAUNCHER_SOURCES],
               "external_sources": [{"path": p, "sha256": sha256(ROOT / p)} for p in EXTERNAL_SOURCES],
               "external_dependencies": ["accepted pinned Kit110.3/CloudXR6.0.8 installation/profile", "approved repository and highway scene",
                   "original Task7 protocol/gateway/client/lifecycle/media", "pinned external websockets12.0", "verified CloudXR.js6.1.0/IWER2.2.1 bundles",
                   "private approved templates/cert/key/CA and ACL protected run root", "GPU/driver/network/Quest trust/firewall setup"],
               "credentials_bundled": False, "qr_included": False}
    (exe.parent / "build-receipt.json").write_text(json.dumps(receipt, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"exe": str(exe), "sha256": receipt["exe_sha256"]})); return 0


if __name__ == "__main__":
    raise SystemExit(main())
