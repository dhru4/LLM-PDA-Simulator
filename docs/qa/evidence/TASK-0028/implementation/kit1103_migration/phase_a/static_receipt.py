"""Static metadata inventory of acquired SDK; no kernel Python/Kit execution."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess
import tomllib
import xml.etree.ElementTree as ET

EVIDENCE = Path(__file__).resolve().parent
CHECKOUT = Path("D:/ov/kit-app-template-llmpda-1103")
KERNEL = Path("D:/packman-repo/chk/kit-kernel/110.3.0+feature.windows-x86_64.release")


def file_record(path):
    return {"path": str(path), "bytes": path.stat().st_size,
            "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}


def git(*args):
    return subprocess.run(["git", "-C", str(CHECKOUT), *args], check=True,
                          capture_output=True, text=True).stdout.strip()


core = json.loads((KERNEL / "kernel/config/kit-core.json").read_text())
extensions = []
for config in sorted(KERNEL.glob("exts*/**/config/extension.toml")):
    data = tomllib.loads(config.read_text())
    extensions.append({"config": file_record(config), "extension_id": config.parent.parent.name,
                       "package": data.get("package", {}), "dependencies": data.get("dependencies", {}),
                       "python_modules": data.get("python", {}).get("module", []),
                       "python_native_files": [file_record(p) for p in config.parent.parent.rglob("*.pyd")]})
dependencies = []
for dependency in ET.parse(KERNEL / "dev/all-deps.packman.xml").getroot().findall("dependency"):
    for package in dependency.findall("package"):
        dependencies.append({"dependency": dependency.get("name"), **package.attrib})
key_files = [CHECKOUT / p for p in ("tools/deps/kit-sdk.packman.xml", "tools/packman/config.packman.xml",
    "tools/packman/packman.cmd", "tools/packman/bootstrap/configure.ps1", "LICENSE")]
key_files += [KERNEL / p for p in ("kit.exe", "carb.dll", "kernel/config/kit-core.json",
    "driver-requirements.json", "dev/all-deps.packman.xml", "dev/include/carb/SdkVersion.h",
    "python/python.exe", "python/python312.dll", "PACKAGE-LICENSES/omniversekit-LICENSES.txt",
    "PACKAGE-LICENSES/omniversekit-LICENSES.zip", ".packman.sha1")]
tooling = []
for path in (Path("D:/packman-repo/packman-common/8.3.0/run.py"),
    Path("D:/packman-repo/packman-common/8.3.0/packman/version.py"),
    Path("D:/packman-repo/packman-common/8.3.0/.packman.rdy"),
    Path("D:/packman-repo/python/3.12.13-nv3-windows-x86_64/python.exe"),
    Path("D:/packman-repo/python/3.12.13-nv3-windows-x86_64/.packman.rdy")):
    row = file_record(path)
    if path.name == ".packman.rdy": row["declared_receipt"] = path.read_text()
    tooling.append(row)
record = {"recorded_utc": datetime.now(timezone.utc).isoformat(), "checkout": str(CHECKOUT),
    "official_origin": git("remote", "get-url", "origin"), "head": git("rev-parse", "HEAD"),
    "status": git("status", "--short"), "tracked_diff": git("diff", "HEAD", "--stat"),
    "kernel_link": str(CHECKOUT / "_build/windows-x86_64/release/kit"),
    "resolved_kernel": str((CHECKOUT / "_build/windows-x86_64/release/kit").resolve()),
    "build_version": core["app"]["tokens"]["kit_version"], "native_build_declaration": core["crashreporter"],
    "native_execution": "NOT_EXECUTED; declaration paired with frozen archive/all-member hashes",
    "extension_target": core["app"]["extensions"]["target"],
    "python_abi_declared": core["plugins"]["carb.scripting-python.plugin"]["pythonVersion"],
    "kernel_dependency_declarations": dependencies, "shipped_extensions": extensions,
    "critical_files": [file_record(p) for p in key_files if p.is_file()], "bootstrap_tooling": tooling,
    "driver_requirements_raw": (KERNEL / "driver-requirements.json").read_text(),
    "driver_requirements_format": "Shipped commented JSON; exact text retained without rewriting or inventing parser semantics",
    "routing_setting_search": {"needle": "/app/hydra/renderSettings/saveUsdAttributes",
        "public_source_matches": [], "scope": "Shipped kernel/dev/extscore text, headers, JSON/TOML/Python, no binaries or native probe",
        "exact_type_value_timing_cleanup_iso_edit_target_contract": "NOT_ESTABLISHED",
        "renderer_xr_physx_extensions": "NOT_RESOLVED by kernel-only acquisition",
        "potential_renderer_payload_declaration": [p for p in dependencies if p["dependency"] == "rtx_plugins.release"]},
    "archive_receipt": "archive_receipt.json", "preservation_receipt": "preservation_before.json / preservation_after.json"}
(EVIDENCE / "static_receipt.json").write_text(json.dumps(record, indent=2) + "\n")
print(json.dumps({"build": record["build_version"], "head": record["head"],
    "python_abi": record["python_abi_declared"], "shipped_extensions": len(extensions),
    "kernel_dependency_declarations": len(dependencies), "routing_contract": "NOT_ESTABLISHED"}))
