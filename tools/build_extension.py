#!/usr/bin/env python3
"""Deterministically build a direct-import Omniverse extension ZIP."""
from __future__ import annotations

import argparse
import json
import shutil
import tempfile
import tomllib
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VERSION_FILE = ROOT / "VERSION"
EXTENSION_SOURCE = ROOT / "extension" / "llm_pda.simulator"
SCENARIO_SOURCE = ROOT / "scenarios"
CONDITION_SOURCE = ROOT / "conditions"
SCENE_INTERFACE_SOURCE = ROOT / "scenes" / "highway_v4_interface.json"
DIST = ROOT / "dist"


def version() -> str:
    return VERSION_FILE.read_text(encoding="utf-8").strip()


def validate_version() -> str:
    ver = version()
    toml_path = EXTENSION_SOURCE / "config" / "extension.toml"
    with toml_path.open("rb") as f:
        data = tomllib.load(f)
    ext_ver = str(data["package"]["version"])
    if ver != ext_ver:
        raise SystemExit(f"VERSION mismatch: VERSION={ver}, extension.toml={ext_ver}")
    return ver


def stage_tree(tmp: Path) -> Path:
    stage = tmp / "extension"
    shutil.copytree(
        EXTENSION_SOURCE,
        stage,
        ignore=shutil.ignore_patterns("__pycache__", "*.pyc", "*.pyo"),
    )

    examples = stage / "examples"
    conditions = stage / "conditions"
    if examples.exists():
        shutil.rmtree(examples)
    if conditions.exists():
        shutil.rmtree(conditions)
    shutil.copytree(SCENARIO_SOURCE, examples)
    shutil.copytree(CONDITION_SOURCE, conditions)
    scene_interfaces = stage / "scenes"
    scene_interfaces.mkdir(exist_ok=True)
    shutil.copy2(SCENE_INTERFACE_SOURCE, scene_interfaces / SCENE_INTERFACE_SOURCE.name)
    return stage


def write_deterministic_zip(source: Path, output: Path) -> None:
    output.parent.mkdir(parents=True, exist_ok=True)
    if output.exists():
        output.unlink()

    # Fixed DOS epoch makes repeat builds byte-for-byte stable for identical sources.
    fixed_time = (1980, 1, 1, 0, 0, 0)
    with zipfile.ZipFile(output, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        for path in sorted(p for p in source.rglob("*") if p.is_file()):
            arc = path.relative_to(source).as_posix()
            info = zipfile.ZipInfo(arc, date_time=fixed_time)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            zf.writestr(info, path.read_bytes(), compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)


def validate_zip_layout(path: Path) -> None:
    with zipfile.ZipFile(path) as zf:
        names = set(zf.namelist())
    required = {
        "config/extension.toml",
        "llm_pda_simulator/__init__.py",
        "llm_pda_simulator/extension.py",
        "scenes/highway_v4_interface.json",
    }
    missing = sorted(required - names)
    if missing:
        raise SystemExit("Invalid extension ZIP, missing: " + ", ".join(missing))
    if any(name.startswith("extension/") for name in names):
        raise SystemExit("Invalid ZIP nesting: extension/ wrapper must not be present.")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check-only", action="store_true")
    args = parser.parse_args()

    ver = validate_version()
    if args.check_only:
        print(f"Build configuration valid for v{ver}.")
        return

    with tempfile.TemporaryDirectory(prefix="llmpda-build-") as td:
        stage = stage_tree(Path(td))
        output = DIST / f"llm_pda.simulator-{ver}.zip"
        write_deterministic_zip(stage, output)
        validate_zip_layout(output)
    print(output)


if __name__ == "__main__":
    main()
